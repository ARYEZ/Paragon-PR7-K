#include "PluginProcessor.h"

#include <cstring>
#include "dsp/synth/Mimic.h"

#include "ModDestinations.h"

#include "Parameters.h"
#include "PluginEditor.h"

namespace
{
    // TRANCE GATE's step levels' IDs (1.7.0), made once: building them on the audio thread would allocate memory.
    const std::array<std::array<juce::String, effects::TranceGate::maxSteps>, 2> tgStepIds = []
    {
        std::array<std::array<juce::String, effects::TranceGate::maxSteps>, 2> ids;
        for (int side = 0; side < 2; ++side)
            for (int step = 0; step < effects::TranceGate::maxSteps; ++step)
                ids[(size_t) side][(size_t) step] = ParamIDs::tgStep (side, step);
        return ids;
    }();
    constexpr double gainRampSeconds = 0.02;

    // Extra settings kept in the saved state (DAW project).
    const juce::Identifier rigNameKey { "rigName" };
    const juce::Identifier rigFileKey { "rigFile" };
    const juce::Identifier rigFactoryKey { "rigFactory" };
    const juce::Identifier rigModifiedKey { "rigModified" };
    // Which version's parameters a project was saved with, as for presets (see Rig.cpp).
    const juce::Identifier parameterVersionKey { "parameterVersion" };
    // Wavetables loaded from files, kept in the project as presets keep them.
    const juce::Identifier wavetablesKey { "Wavetables" };
    // SFZ instruments (0.71.0): where each oscillator's file is (the samples stay on disk).
    const juce::Identifier sfzKey { "SfzInstruments" };
    const juce::Identifier drumSamplesKey { "DrumSamples" };   // only to drop it from old projects (0.54.0)
    const juce::Identifier wavetableKey { "Wavetable" };
    constexpr double retiredTableMs = 2000.0;   // how long a replaced table is kept, in case a block is still playing it
    const juce::Identifier spectraKey { "Spectra" };
    const juce::Identifier spectrumKey { "Spectrum" };
    const juce::Identifier drawingsKey { "Drawings" };
    const juce::Identifier drawingKey { "Drawing" };
    const juce::Identifier modulationKey { "Modulation" };
    const juce::Identifier midiLinksKey { "MidiLinks" };
    constexpr int parameterVersion = 1;
}

//==============================================================================
// FFT: builds edited copies of the oscillators' waves on a thread of its own
// (a wavetable's take tens of milliseconds; the window shouldn't wait).
// Only the latest request for each oscillator is built.
class ParagonX1AudioProcessor::SpectralBuilder final : private juce::Thread
{
public:
    struct Job
    {
        int osc = 0;
        SpectralKey key;
        synth::WavetableSource source;
        bool normalise = true;
    };
    struct Result
    {
        int osc = 0;
        SpectralKey key;
        std::shared_ptr<const synth::Wavetable> table, pulse;
    };

    SpectralBuilder() : juce::Thread ("PR7-K table builder") { startThread (juce::Thread::Priority::low); }
    ~SpectralBuilder() override { stopThread (4000); }

    void submit (Job job)
    {
        {
            const std::scoped_lock lock (mutex);
            auto& slot = jobs[(size_t) job.osc];
            if (! slot.has_value())
                ++pending;   // a waiting request for the same oscillator is just replaced
            slot = std::move (job);
        }
        notify();
    }

    std::vector<Result> collect()
    {
        const std::scoped_lock lock (mutex);
        return std::exchange (results, {});
    }

    bool isIdle()
    {
        const std::scoped_lock lock (mutex);
        return pending == 0;
    }

private:
    void run() override
    {
        while (! threadShouldExit())
        {
            std::optional<Job> job;
            {
                const std::scoped_lock lock (mutex);
                for (auto& slot : jobs)
                    if (slot.has_value())
                    {
                        job = std::move (slot);
                        slot.reset();
                        break;
                    }
            }
            if (! job.has_value())
            {
                wait (200);
                continue;
            }
            Result result { job->osc, job->key, nullptr, nullptr };
            const auto& key = job->key;
            const auto strength = juce::jlimit (0.0f, 1.0f, key.vStrength);
            // VSTRENGTH: this copy with each band pushed one way, the other copy the other way.
            result.table = synth::Wavetable::build (job->source, [&key, strength] (int h)
            {
                return synth::spectrum::gainFor (key.edit, h, key.sweep, key.flip) * (1.0f + strength * synth::spectrum::pulsePattern (h));
            }, job->normalise);
            if (strength > 0.0f)
                result.pulse = synth::Wavetable::build (job->source, [&key, strength] (int h)
                {
                    return synth::spectrum::gainFor (key.edit, h, key.sweep, key.flip) * (1.0f - strength * synth::spectrum::pulsePattern (h));
                }, job->normalise);
            const std::scoped_lock lock (mutex);
            results.push_back (std::move (result));
            --pending;
        }
    }

    std::mutex mutex;
    std::array<std::optional<Job>, ParamIDs::numOscillators> jobs;
    std::vector<Result> results;
    int pending = 0;
};

//==============================================================================
ParagonX1AudioProcessor::ParagonX1AudioProcessor()
    : AudioProcessor (BusesProperties().withOutput ("Output", juce::AudioChannelSet::stereo(), true)),
      parameters (*this, nullptr, "ParagonX1", createParameterLayout())
{
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        for (size_t s = 0; s < std::size (ParamIDs::oscSettings); ++s)
        {
            oscParameters[(size_t) i].values[s] = parameters.getRawParameterValue (ParamIDs::osc (i, ParamIDs::oscSettings[s]));
            jassert (oscParameters[(size_t) i].values[s] != nullptr);
        }
    for (int b = 0; b < ParamIDs::numInsertBuses; ++b)
    {
        auto& bus = rack->buses[(size_t) b];
        const auto find = [this, b] (const char* what)
        {
            auto* value = parameters.getRawParameterValue (ParamIDs::ins (b, what));
            jassert (value != nullptr);
            return value;
        };
        for (size_t s = 0; s < bus.drive_.size(); ++s) bus.drive_[s] = find (ParamIDs::insDriveSettings[s]);
        for (size_t s = 0; s < bus.glitch_.size(); ++s) bus.glitch_[s] = find (ParamIDs::insGlitchSettings[s]);
        for (size_t s = 0; s < bus.lofi_.size(); ++s) bus.lofi_[s] = find (ParamIDs::insLofiSettings[s]);
        for (size_t s = 0; s < bus.wah_.size(); ++s) bus.wah_[s] = find (ParamIDs::insWahSettings[s]);
        bus.sends_ = { find ("SendDelay"), find ("SendReverb") };
    }
    for (int k = 0; k < ParamIDs::numLfos; ++k)
        for (size_t s = 0; s < std::size (ParamIDs::lfoSettings); ++s)
        {
            lfoParameters[(size_t) k].values[s] = parameters.getRawParameterValue (ParamIDs::lfo (k, ParamIDs::lfoSettings[s]));
            jassert (lfoParameters[(size_t) k].values[s] != nullptr);
        }
    for (int k = 0; k < ParamIDs::numArps; ++k)
        for (size_t s = 0; s < std::size (ParamIDs::arpSettings); ++s)
        {
            arpParameters[(size_t) k].values[s] = parameters.getRawParameterValue (ParamIDs::arp (k, ParamIDs::arpSettings[s]));
            jassert (arpParameters[(size_t) k].values[s] != nullptr);
        }
    for (int k = 0; k < ParamIDs::numEnvelopes; ++k)
        for (size_t s = 0; s < std::size (ParamIDs::envelopeSettings); ++s)
        {
            envelopeParameters[(size_t) k].values[s] = parameters.getRawParameterValue (ParamIDs::env (k, ParamIDs::envelopeSettings[s]));
            jassert (envelopeParameters[(size_t) k].values[s] != nullptr);
        }
    for (int k = 0; k < ParamIDs::numShapers; ++k)
        for (size_t s = 0; s < std::size (ParamIDs::shaperSettings); ++s)
        {
            shaperParameters[(size_t) k].values[s] = parameters.getRawParameterValue (ParamIDs::shp (k, ParamIDs::shaperSettings[s]));
            jassert (shaperParameters[(size_t) k].values[s] != nullptr);
        }
    for (auto& position : effectPositions)
        position = std::numeric_limits<float>::quiet_NaN();   // no route moves an effect yet
    // The parameters' hash table (findParam): open addressing, at most half full.
    {
        for (auto* p : juce::AudioProcessor::getParameters())
            if (auto* withId = dynamic_cast<juce::AudioProcessorParameterWithID*> (p))
                paramIds.push_back (withId->paramID);
        std::uint32_t size = 1;
        while (size < (std::uint32_t) paramIds.size() * 2u)
            size <<= 1;
        paramTable.assign (size, {});
        paramMask = size - 1;
        for (const auto& id : paramIds)
        {
            const auto* key = id.toRawUTF8();
            auto h = 2166136261u;
            for (const auto* c = key; *c != 0; ++c)
                h = (h ^ (std::uint8_t) *c) * 16777619u;
            while (paramTable[h & paramMask].id != nullptr)
                ++h;
            paramTable[h & paramMask] = { key, parameters.getRawParameterValue (id), parameters.getParameter (id) };
        }
    }
    compileMatrix();   // the PITCH envelope's points, ready from the start

    playingFactoryTable.fill (-1);
    for (auto& table : tablesForAudio)
        table = nullptr;
    for (auto& instrument : sfzForAudio)
        instrument = nullptr;
    for (auto& progress : sfzProgress)
        progress = std::make_shared<std::atomic<float>> (0.0f);
    for (auto* list : { &spectralForAudio, &spectralPulseForAudio })
        for (auto& table : *list)
            table = nullptr;
    spectralBuilder = std::make_unique<SpectralBuilder>();
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        buildFreeform (i);

    // THE RACK: each band's parameters, read every block.
    for (int band = 0; band < ParamIDs::eqNumBands; ++band)
        for (size_t i = 0; i < std::size (ParamIDs::eqBandSettings); ++i)
            rack->eqBandParameters[(size_t) band].values[i] = parameters.getRawParameterValue (ParamIDs::eqBand (band, ParamIDs::eqBandSettings[i]));
    for (int band = 0; band < ParamIDs::domNumBands; ++band)
        for (size_t i = 0; i < std::size (ParamIDs::domBandSettings); ++i)
            rack->dominionBandParameters[(size_t) band].values[i] = parameters.getRawParameterValue (ParamIDs::domBand (band, ParamIDs::domBandSettings[i]));
    for (int band = 0; band < ParamIDs::mbNumBands; ++band)
        for (size_t i = 0; i < std::size (ParamIDs::mbBandSettings); ++i)
            rack->multibandBandParameters[(size_t) band].values[i] = parameters.getRawParameterValue (ParamIDs::mbBand (band, ParamIDs::mbBandSettings[i]));

    rigLibrary = std::make_unique<RigLibrary>();
    rack->setFolder (rigLibrary->getFolder());
    // MIDI LEARN: a new instance starts with the default links, if some were saved.
    if (midiLinksDefaultFile().existsAsFile())
        importMidiLinks (midiLinksDefaultFile());
    // A new PR7-K is the Init preset (every parameter at its default), so the
    // header names it and < > step on from there.
    currentRig = { "Init", {}, "Init" };

    // Any change to a parameter that presets store marks the preset as
    // modified, and finishing an edit to one records an undo step.
    for (auto* parameter : AudioProcessor::getParameters())
        if (auto* withId = dynamic_cast<juce::AudioProcessorParameterWithID*> (parameter))
            if (! ParamIDs::notInRigs.contains (withId->paramID))
            {
                parameters.addParameterListener (withId->paramID, this);
                parameter->addListener (this);
            }

    // Housekeeping off the audio thread: record undo steps.
    startTimerHz (30);

    // The starting point, so the first edit can be undone.
    history.record (takeSnapshot());
    checkpointWanted = false;
}

ParagonX1AudioProcessor::~ParagonX1AudioProcessor()
{
    sfzCancel->store (true);
    for (auto& stop : sfzJobCancel)
        if (stop != nullptr)
            stop->store (true);
    sfzPool.reset();   // waits for a load under way (it stops at the next sample)
    spectralBuilder.reset();
    for (auto* parameter : AudioProcessor::getParameters())
        if (auto* withId = dynamic_cast<juce::AudioProcessorParameterWithID*> (parameter))
        {
            parameters.removeParameterListener (withId->paramID, this);
            parameter->removeListener (this);
        }

    stopTimer();
}

void ParagonX1AudioProcessor::prepareToPlay (double sampleRate, int samplesPerBlock)
{
    preparedBlockSize = juce::jmax (1, samplesPerBlock);
    engine.prepare (sampleRate);
    for (auto& position : effectPositions)
        position = std::numeric_limits<float>::quiet_NaN();   // effects moved by the matrix: straight to their values
    if (juce::MessageManager::existsAndIsCurrentThread())
        updateWavetables();
    keyboardMidi.ensureSize (2048);
    onScreenMidi.ensureSize (512);
    keyboardState.reset();

    outputGain.reset (sampleRate, gainRampSeconds);
    expressionGain.reset (sampleRate, 0.03);
    expressionGain.setCurrentAndTargetValue (expressionGain.getTargetValue());
    outputGain.setCurrentAndTargetValue (juce::Decibels::decibelsToGain (param (ParamIDs::outputGain) + param (ParamIDs::patchLevel)));
    bypassAmount.reset (sampleRate, gainRampSeconds);
    bypassAmount.setCurrentAndTargetValue (isOn (ParamIDs::bypass) ? 1.0f : 0.0f);

    // THE RACK.
    rack->sampleRate = sampleRate;
    rack->parametricEq.prepare (sampleRate, preparedBlockSize);
    rack->dominionProcessor.prepare (sampleRate, preparedBlockSize);
    rack->compressor.prepare (sampleRate, preparedBlockSize);
    rack->multiband.prepare (sampleRate, preparedBlockSize);
    rack->compSidechain.setSize (2, preparedBlockSize);
    rack->limiter.prepare (sampleRate, preparedBlockSize);
    rack->eqInputTap.setSampleRate (sampleRate);
    rack->delay.prepare (sampleRate, preparedBlockSize);
    rack->reverb.prepare (sampleRate, preparedBlockSize);
    for (auto& block : rack->modulation)
        block.prepare (sampleRate, preparedBlockSize);
    rack->echoes.prepare (sampleRate, preparedBlockSize);
    rack->crackle.prepare (sampleRate, preparedBlockSize);
    rack->downpour.prepare (sampleRate, preparedBlockSize);
    rack->infernal.prepare (sampleRate, preparedBlockSize);
    rack->afterglow.prepare (sampleRate, preparedBlockSize);
    rack->lightTrail.prepare (sampleRate, preparedBlockSize);
    rack->blackHole.prepare (sampleRate, preparedBlockSize);
    rack->dilation.prepare (sampleRate, preparedBlockSize);
    rack->remnant.prepare (sampleRate, preparedBlockSize);
    rack->proximity.prepare (sampleRate, preparedBlockSize);
    rack->haze.prepare (sampleRate, preparedBlockSize);
    rack->spectre.prepare (sampleRate, preparedBlockSize);
    rack->leviathan.prepare (sampleRate, preparedBlockSize);
    rack->nuclearSpring.prepare (sampleRate, preparedBlockSize);
    rack->bloom.prepare (sampleRate, preparedBlockSize);
    rack->legion.prepare (sampleRate, preparedBlockSize);
    rack->overcharge.prepare (sampleRate, preparedBlockSize);
    rack->aftermath.prepare (sampleRate, preparedBlockSize);
    rack->submerge.prepare (sampleRate, preparedBlockSize);
    rack->lockstep.prepare (sampleRate, preparedBlockSize);
    rack->colossus.prepare (sampleRate, preparedBlockSize);
    rack->canyon.prepare (sampleRate, preparedBlockSize);
    rack->jackIn.prepare (sampleRate, preparedBlockSize);
    rack->sweep.prepare (sampleRate, preparedBlockSize);
    rack->redline.prepare (sampleRate, preparedBlockSize);
    rack->freezeTag.prepare (sampleRate, preparedBlockSize);
    rack->crossroads.prepare (sampleRate, preparedBlockSize);
    rack->gearworks.prepare (sampleRate, preparedBlockSize);
    rack->sort.prepare (sampleRate, preparedBlockSize);
    rack->wobble.prepare (sampleRate, preparedBlockSize);
    rack->tranceGate.prepare (sampleRate, preparedBlockSize);
    rack->talkBack.prepare (sampleRate, preparedBlockSize);
    rack->cartridge.prepare (sampleRate, preparedBlockSize);
    rack->scratch.prepare (sampleRate, preparedBlockSize);
    rack->flip.prepare (sampleRate, preparedBlockSize);
    rack->closingIn.prepare (sampleRate, preparedBlockSize);
    rack->dust.prepare (sampleRate, preparedBlockSize);
    rack->sevenSeals.prepare (sampleRate, preparedBlockSize);
    rack->sidekick.prepare (sampleRate, preparedBlockSize);
    rack->warDrums.prepare (sampleRate, preparedBlockSize);
    rack->iceFire.prepare (sampleRate, preparedBlockSize);
    rack->zeroG.prepare (sampleRate, preparedBlockSize);
    rack->resleeve.prepare (sampleRate, preparedBlockSize);
    rack->infernalBefore.setSize (2, preparedBlockSize);
    for (auto& bus : rack->buses)
    {
        for (int c = 0; c < 2; ++c)
        {
            bus.drive[(size_t) c].prepare (sampleRate, preparedBlockSize);
            bus.glitch[(size_t) c].prepare (sampleRate, preparedBlockSize);
        }
        bus.modulation.prepare (sampleRate, preparedBlockSize);
        bus.loFi.prepare (sampleRate, preparedBlockSize);
        bus.wah.prepare (sampleRate, preparedBlockSize);
        bus.buffer.setSize (2, preparedBlockSize);
    }
    rack->loFi.prepare (sampleRate, preparedBlockSize);
    for (auto& send : rack->sends)
        send.setSize (2, preparedBlockSize);
    rack->eqOutputTap.setSampleRate (sampleRate);
    updateLatency();
}

effects::MasterLimiter::Settings ParagonX1AudioProcessor::getLimiterSettings() const
{
    effects::MasterLimiter::Settings s;
    s.on = isOn (ParamIDs::limitOn);
    s.style = (effects::limiter::Style) juce::jlimit (0, ParamRanges::limitModes.size() - 1, juce::roundToInt (param (ParamIDs::limitMode)));
    s.gainDb = param (ParamIDs::limitGain);
    s.ceilingDb = param (ParamIDs::limitCeiling);
    s.lookaheadMs = param (ParamIDs::limitLookahead);
    s.attackMs = param (ParamIDs::limitAttack);
    s.releaseMs = param (ParamIDs::limitRelease);
    s.transientLink = param (ParamIDs::limitLinkTransient) / 100.0f;
    s.releaseLink = param (ParamIDs::limitLinkRelease) / 100.0f;
    s.truePeak = isOn (ParamIDs::limitTruePeak);
    s.oversampling = juce::roundToInt (param (ParamIDs::limitOversampling));
    s.dither = juce::roundToInt (param (ParamIDs::limitDither));
    s.shaping = juce::roundToInt (param (ParamIDs::limitShaping));
    s.unity = isOn (ParamIDs::limitUnity);
    s.delta = isOn (ParamIDs::limitDelta);
    s.dcFilter = isOn (ParamIDs::limitDcFilter);
    s.trimDb = param (ParamIDs::limitTrim);
    s.mix = param (ParamIDs::limitMix) / 100.0f;
    s.link = isOn (ParamIDs::limitLink);
    return s;
}

void ParagonX1AudioProcessor::updateLatency()
{
    // CONSTRICTOR's LOOK-AHEAD, and the LIMITER's (with its oversampling and true peak): the synth itself adds none.
    const auto latency = (isOn (ParamIDs::mbLookahead) ? (int) std::lround (effects::multiband::lookaheadSeconds * rack->sampleRate) : 0)
                         + rack->limiter.getLatencySamples (getLimiterSettings());
    if (latency != getLatencySamples())
        setLatencySamples (latency);
}

effects::multiband::Settings ParagonX1AudioProcessor::getMultibandSettings() const noexcept
{
    namespace mb = effects::multiband;
    mb::Settings settings;
    settings.lookahead = isOn (ParamIDs::mbLookahead);
    settings.mix = param (ParamIDs::mbMix) / 100.0f;
    settings.soloBand = rack->multibandSolo.load();
    for (size_t i = 0; i < settings.bands.size(); ++i)
    {
        const auto& v = rack->multibandBandParameters[i].values;   // in mbBandSettings' order
        auto& band = settings.bands[i];
        band.used = v[0]->load() > 0.5f;
        band.on = v[1]->load() > 0.5f;
        band.lowHz = v[2]->load();
        band.highHz = v[3]->load();
        band.slope = juce::jlimit (0, mb::numSlopes - 1, juce::roundToInt (v[4]->load()));
        band.thresholdDb = v[5]->load();
        band.rangeDb = v[6]->load();
        band.mode = (mb::Mode) juce::jlimit (0, 1, juce::roundToInt (v[7]->load()));
        band.ratio = v[8]->load();
        band.kneeDb = v[9]->load();
        band.attackMs = v[10]->load();
        band.releaseMs = v[11]->load();
        band.character = (effects::Compressor::Character) juce::jlimit (0, 2, juce::roundToInt (v[12]->load()));
        band.stereo = (mb::Stereo) juce::jlimit (0, 2, juce::roundToInt (v[13]->load()));
        band.link = v[14]->load() / 100.0f;
        band.outputDb = v[15]->load();
        band.lookaheadMs = v[16]->load();
    }
    return settings;
}

eq::ParametricEq::Settings ParagonX1AudioProcessor::getEqSettings() const noexcept
{
    eq::ParametricEq::Settings settings;
    settings.on = isOn (ParamIDs::eqOn);
    settings.outputDb = param (ParamIDs::eqOutput);
    settings.gainScale = param (ParamIDs::eqGainScale);
    settings.autoGain = isOn (ParamIDs::eqAutoGain);
    settings.soloBand = rack->eqSoloBand.load();
    for (size_t i = 0; i < settings.bands.size(); ++i)
    {
        const auto& values = rack->eqBandParameters[i].values;   // in eqBandSettings' order
        auto& band = settings.bands[i];
        band.used = values[0]->load() > 0.5f;
        band.on = values[1]->load() > 0.5f;
        band.shape = (eq::Shape) juce::roundToInt (values[2]->load());
        band.frequency = values[3]->load();
        band.gainDb = values[4]->load();
        band.q = values[5]->load();
        band.slope = juce::roundToInt (values[6]->load());
        band.placement = (eq::Placement) juce::roundToInt (values[7]->load());
        band.dynamicRangeDb = values[8]->load();
        band.autoThreshold = values[9]->load() > 0.5f;
        band.thresholdDb = values[10]->load();
        band.attack = values[11]->load();
        band.release = values[12]->load();
    }
    return settings;
}

dominion::Settings ParagonX1AudioProcessor::getDominionSettings() const noexcept
{
    dominion::Settings s;
    s.on = isOn (ParamIDs::domOn);
    s.mode = (dominion::Mode) juce::jlimit (0, 1, juce::roundToInt (param (ParamIDs::domMode)));
    s.depth = param (ParamIDs::domDepth);
    s.detail = param (ParamIDs::domDetail);
    s.attack = param (ParamIDs::domAttack);
    s.release = param (ParamIDs::domRelease);
    s.stereo = (dominion::StereoMode) juce::jlimit (0, 1, juce::roundToInt (param (ParamIDs::domStereo)));
    s.link = param (ParamIDs::domLink);
    s.focus = param (ParamIDs::domFocus);
    s.detailTiltLow = param (ParamIDs::domDetailLow);
    s.detailTiltHigh = param (ParamIDs::domDetailHigh);
    s.attackTiltLow = param (ParamIDs::domAttackLow);
    s.attackTiltHigh = param (ParamIDs::domAttackHigh);
    s.releaseTiltLow = param (ParamIDs::domReleaseLow);
    s.releaseTiltHigh = param (ParamIDs::domReleaseHigh);
    s.maxCutDb = param (ParamIDs::domMaxCut);
    s.wetTrimDb = param (ParamIDs::domWetTrim);
    s.mix = param (ParamIDs::domMix);
    s.outDb = param (ParamIDs::domOut);
    s.delta = isOn (ParamIDs::domDelta);
    for (size_t i = 0; i < s.bands.size(); ++i)
    {
        const auto& values = rack->dominionBandParameters[i].values;   // in domBandSettings' order
        auto& band = s.bands[i];
        band.used = values[0]->load() > 0.5f;
        band.on = values[1]->load() > 0.5f;
        band.shape = (dominion::Shape) juce::jlimit (0, dominion::shapeNames.size() - 1, juce::roundToInt (values[2]->load()));
        band.frequency = values[3]->load();
        band.depthDb = values[4]->load();
        band.q = values[5]->load();
        band.slope = juce::roundToInt (values[6]->load());
        band.focus = values[7]->load();
    }
    s.listenBand = rack->dominionListen.load();
    return s;
}

effects::Delay::Settings ParagonX1AudioProcessor::getDelaySettings() const noexcept
{
    effects::Delay::Settings s;
    s.on = isOn (ParamIDs::delayOn);
    s.timeMs = param (ParamIDs::delayTime);
    s.syncIndex = juce::jlimit (0, effects::Delay::syncNames.size() - 1, juce::roundToInt (param (ParamIDs::delaySync)));
    s.feedback = effectParam (ModDestinations::effect ("delayFeedback"), ParamIDs::delayFeedback);
    s.tone = effectParam (ModDestinations::effect ("delayTone"), ParamIDs::delayTone);
    s.mix = effectParam (ModDestinations::effect ("delayMix"), ParamIDs::delayMix);
    s.pingPong = isOn (ParamIDs::delayPingPong);
    s.type = (effects::Delay::Type) juce::jlimit (0, effects::Delay::typeNames.size() - 1, juce::roundToInt (param (ParamIDs::delayType)));
    s.duck = param (ParamIDs::delayDuck);
    s.returnOnly = true;
    return s;
}

effects::Reverb::Settings ParagonX1AudioProcessor::getReverbSettings() const noexcept
{
    effects::Reverb::Settings s;
    s.on = isOn (ParamIDs::reverbOn);
    s.type = (effects::Reverb::Type) juce::jlimit (0, effects::Reverb::typeNames.size() - 1, juce::roundToInt (param (ParamIDs::reverbType)));
    s.size = effectParam (ModDestinations::effect ("reverbSize"), ParamIDs::reverbSize);
    s.tone = effectParam (ModDestinations::effect ("reverbTone"), ParamIDs::reverbTone);
    s.mix = effectParam (ModDestinations::effect ("reverbMix"), ParamIDs::reverbMix);
    s.preDelayMs = effectParam (ModDestinations::effect ("reverbPreDelay"), ParamIDs::reverbPreDelay);
    s.duck = param (ParamIDs::reverbDuck);
    s.returnOnly = true;
    return s;
}

void ParagonX1AudioProcessor::processSends (juce::dsp::AudioBlock<float> block)
{
    // DELAY on its send (giving back just its echoes), then REVERB on its own send plus DELAY > REVERB's share of
    // those echoes; both returns join the synth before ECHELON. Each does nothing once it's off and its tail is gone.
    auto& r = *rack;
    const auto numSamples = (int) block.getNumSamples();
    juce::dsp::AudioBlock<float> delayReturn (r.sends[0].getArrayOfWritePointers(), 2, (size_t) numSamples);
    juce::dsp::AudioBlock<float> reverbReturn (r.sends[1].getArrayOfWritePointers(), 2, (size_t) numSamples);
    r.delay.process (delayReturn, getDelaySettings(), juce::jmax (1.0, hostBpm.load()));
    if (const auto feed = effectParam (ModDestinations::effect ("delayToReverb"), ParamIDs::delayToReverb); feed > 0.0f)
        for (int c = 0; c < 2; ++c)
            r.sends[1].addFrom (c, 0, r.sends[0], c, 0, numSamples, feed);
    r.reverb.process (reverbReturn, getReverbSettings());
    for (int s = 0; s < synth::numSends; ++s)
        r.returnPeak[(size_t) s] = juce::jmax (r.sends[(size_t) s].getMagnitude (0, 0, numSamples), r.sends[(size_t) s].getMagnitude (1, 0, numSamples));
    const auto numChannels = (int) block.getNumChannels();
    for (int c = 0; c < numChannels; ++c)
    {
        auto* out = block.getChannelPointer ((size_t) c);
        for (int i = 0; i < numSamples; ++i)
            out[i] += numChannels == 1 ? 0.5f * (r.sends[0].getSample (0, i) + r.sends[0].getSample (1, i) + r.sends[1].getSample (0, i) + r.sends[1].getSample (1, i))
                                       : r.sends[0].getSample (c, i) + r.sends[1].getSample (c, i);
    }
}

effects::Modulation::Settings ParagonX1AudioProcessor::getModSettings (int which) const noexcept
{
    return modSettingsFor (which == 0 ? ParamIDs::modIds : ParamIDs::mod2Ids);
}

effects::Modulation::Settings ParagonX1AudioProcessor::modSettingsFor (const ParamIDs::ModIds& ids) const noexcept
{
    // As PR7-G's modSettingsFor, without its expression pedal and POSITION.
    effects::Modulation::Settings s;
    s.on = isOn (ids.on);
    s.type = (effects::Modulation::Type) juce::jlimit (0, effects::Modulation::typeNames.size() - 1, juce::roundToInt (param (ids.type)));
    // SYNC: one LFO cycle per note length at the song's tempo.
    // 0.25.0: MOD's and MOD 2's (not a bus's) RATE, DEPTH and MIX as the matrix moves them.
    const auto first = &ids == &ParamIDs::modIds ? ModDestinations::effect ("modMix") : &ids == &ParamIDs::mod2Ids ? ModDestinations::effect ("mod2Mix") : -1;
    const auto value = [&] (int offset, const char* id) { return first >= 0 ? effectParam (first + offset, id) : param (id); };
    s.rateHz = value (2, ids.rate);
    if (const auto sync = juce::roundToInt (param (ids.sync)); sync > 0 && sync < (int) std::size (effects::Delay::syncBeats))
        s.rateHz = juce::jlimit (0.02f, 40.0f, (float) (juce::jmax (1.0, hostBpm.load()) / 60.0) / effects::Delay::syncBeats[sync]);   // 1/32 at 300 BPM
    s.depth = value (1, ids.depth);
    s.mix = value (0, ids.mix);
    s.eq = param (ids.eq);
    s.stereoOutputs = isOn (ids.stereo);
    s.manual = param (ids.manual);
    s.resonance = param (ids.res);
    s.hadronBlock = isOn (ids.hadron);
    s.wave = param (ids.wave);
    return s;
}

effects::LoFi::Settings ParagonX1AudioProcessor::getLoFiSettings() const noexcept { return loFiSettingsFor (-1); }

effects::Echoes::Settings ParagonX1AudioProcessor::getEchoesSettings() const noexcept
{
    effects::Echoes::Settings s;
    s.on = isOn (ParamIDs::echoOn);
    s.mode = (effects::Echoes::Mode) juce::jlimit (0, effects::Echoes::modeNames.size() - 1, juce::roundToInt (param (ParamIDs::echoMode)));
    s.distance = juce::roundToInt (param (ParamIDs::echoDistance));
    s.mix = effectParam (ModDestinations::effect ("echoMix"), ParamIDs::echoMix);
    s.feedback = effectParam (ModDestinations::effect ("echoFeedback"), ParamIDs::echoFeedback);
    s.age = effectParam (ModDestinations::effect ("echoAge"), ParamIDs::echoAge);
    return s;
}

effects::Crackle::Settings ParagonX1AudioProcessor::getCrackleSettings() const noexcept
{
    effects::Crackle::Settings s;
    s.on = isOn (ParamIDs::crackleOn);
    s.rate = effectParam (ModDestinations::effect ("crackleRate"), ParamIDs::crackleRate);
    s.cluster = effectParam (ModDestinations::effect ("crackleCluster"), ParamIDs::crackleCluster);
    s.toneHz = param (ParamIDs::crackleTone);
    s.width = param (ParamIDs::crackleWidth);
    s.follow = param (ParamIDs::crackleFollow);
    s.levelDb = effectParam (ModDestinations::effect ("crackleLevel"), ParamIDs::crackleLevel);
    return s;
}

effects::LoFi::Settings ParagonX1AudioProcessor::getInsertLoFiSettings (int bus) const noexcept { return loFiSettingsFor (bus); }

effects::LoFi::Settings ParagonX1AudioProcessor::loFiSettingsFor (int bus) const noexcept
{
    // The whole sound's lofi* (bus -1), or a bus's "ins<n>Lofi*": the same settings in the same order.
    const auto value = [this, bus] (const char* whole, int index)
    {
        if (bus >= 0)
            return rack->buses[(size_t) bus].lofi_[(size_t) index]->load();
        if (index == 2 || index == 4)   // 0.25.0: AMOUNT and MIX as the matrix moves them
            return effectParam (index == 2 ? ModDestinations::effect ("lofiAmount") : ModDestinations::effect ("lofiMix"), whole);
        return param (whole);
    };
    effects::LoFi::Settings s;
    s.on = value (ParamIDs::lofiOn, 0) > 0.5f;
    s.type = (effects::LoFi::Type) juce::jlimit (0, effects::LoFi::typeNames.size() - 1, juce::roundToInt (value (ParamIDs::lofiType, 1)));
    s.amount = value (ParamIDs::lofiAmount, 2);
    // (1.24.0) Off, it adds no hiss while it fades out: a preset that leaves LO-FI off sets NOISE back to its default
    // (3) at the same moment, and the fade-out hissed for a moment (Detuned Upright, NOISE 0, into any preset).
    s.noise = s.on ? value (ParamIDs::lofiNoise, 3) : 0.0f;
    s.mix = value (ParamIDs::lofiMix, 4);
    s.levelDb = value (ParamIDs::lofiLevel, 5);
    return s;
}

effects::Drive::Settings ParagonX1AudioProcessor::getInsertDriveSettings (int bus) const noexcept
{
    const auto& v = rack->buses[(size_t) juce::jlimit (0, synth::numInsertBuses - 1, bus)].drive_;   // insDriveSettings' order
    const auto value = [&v] (int index) { return v[(size_t) index]->load(); };
    effects::Drive::Settings s;
    s.on = value (0) > 0.5f;
    s.model = (effects::Drive::Model) juce::jlimit (0, effects::Drive::modelNames.size() - 1, juce::roundToInt (value (1)));
    s.drive = value (2);
    s.tone = value (3);
    s.levelDb = value (4);
    s.attack = juce::jlimit (0, effects::Drive::skylineAttackNames.size() - 1, juce::roundToInt (value (5)));
    s.gate = value (6);
    s.high = value (7);
    s.low = value (8);
    s.middle = value (9);
    s.midFreq = value (10);
    return s;
}

effects::Glitch::Settings ParagonX1AudioProcessor::getInsertGlitchSettings (int bus) const noexcept
{
    const auto& v = rack->buses[(size_t) juce::jlimit (0, synth::numInsertBuses - 1, bus)].glitch_;   // insGlitchSettings' order
    const auto value = [&v] (int index) { return v[(size_t) index]->load(); };
    effects::Glitch::Settings s;
    s.on = value (0) > 0.5f;
    s.mode = (effects::Glitch::Mode) juce::jlimit (0, effects::Glitch::modeNames.size() - 1, juce::roundToInt (value (1)));
    s.sync = value (2) > 0.5f;
    s.lengthMs = value (3);
    s.division = juce::jlimit (0, effects::Glitch::syncNames.size() - 1, juce::roundToInt (value (4)));
    s.density = value (5);
    s.pitch = value (6);
    s.chaos = value (7);
    s.mix = value (8);
    return s;
}

effects::Wah::Settings ParagonX1AudioProcessor::getInsertWahSettings (int bus) const noexcept
{
    bus = juce::jlimit (0, synth::numInsertBuses - 1, bus);
    const auto& v = rack->buses[(size_t) bus].wah_;   // insWahSettings' order
    const auto value = [&v] (int index) { return v[(size_t) index]->load(); };
    effects::Wah::Settings s;
    s.on = value (0) > 0.5f;
    s.mode = (effects::Wah::Mode) juce::jlimit (0, effects::Wah::modeNames.size() - 1, juce::roundToInt (value (1)));
    s.range = (effects::Wah::Range) juce::jlimit (0, effects::Wah::rangeNames.size() - 1, juce::roundToInt (value (2)));
    // The pedal, or where the mod matrix has moved it (the EXPR wheel, routed): its range is 0 to 1, so the matrix's
    // position is the value itself.
    const auto moved = effectPositions[(size_t) (ModDestinations::effect ("ins1WahPosition") + bus)].load (std::memory_order_relaxed);
    s.position = std::isnan (moved) ? value (3) : moved;
    s.resonance = value (4);
    s.sensitivity = value (5);
    s.speed = value (6);
    s.depth = value (7);
    s.rateHz = value (8);
    s.sync = juce::roundToInt (value (9));
    // (1.15.0) MIX too: its range is 0 to 1, so the matrix's position is the value itself.
    const auto mixed = effectPositions[(size_t) (ModDestinations::effect ("ins1WahMix") + bus)].load (std::memory_order_relaxed);
    s.mix = std::isnan (mixed) ? value (10) : mixed;
    s.levelDb = value (11);
    return s;
}

float ParagonX1AudioProcessor::getInsertWahSweep (int bus) const noexcept
{
    return rack->buses[(size_t) juce::jlimit (0, synth::numInsertBuses - 1, bus)].wah.getSweep();
}

std::array<float, synth::numSends> ParagonX1AudioProcessor::getInsertSends (int bus) const noexcept
{
    const auto& v = rack->buses[(size_t) juce::jlimit (0, synth::numInsertBuses - 1, bus)].sends_;
    return { v[0]->load(), v[1]->load() };
}

void ParagonX1AudioProcessor::processInsertBuses (juce::dsp::AudioBlock<float> block, bool sendsReady, double ppq)
{
    // Each bus an oscillator plays into: the WAH (0.51.0: before the drive, as on a pedalboard), DRIVE and GLITCH (one
    // a side: PR7-G's are mono), MOD, LO-FI, as on PR7-G's chain (GLITCH POST, after the drive); then into the mix, and
    // into the sends at the bus's amounts.
    const auto numSamples = (int) block.getNumSamples();
    const auto bpm = juce::jmax (1.0, hostBpm.load());
    for (int b = 0; b < synth::numInsertBuses; ++b)
    {
        auto& bus = rack->buses[(size_t) b];
        if (! bus.used)
        {
            bus.peak = 0.0f;
            continue;
        }
        auto busBlock = juce::dsp::AudioBlock<float> (bus.buffer).getSubBlock (0, (size_t) numSamples);
        bus.wah.process (busBlock, getInsertWahSettings (b), bpm, ppq);
        const auto drive = getInsertDriveSettings (b);
        const auto glitch = getInsertGlitchSettings (b);
        // After the DRIVE, a DC blocker (5 Hz): RABID's circuit can leave its coupling capacitor charged, a steady
        // offset after loud playing. On PR7-G the amp after the pedal blocks it; here nothing would. Only while the
        // drive is on; switched off, what it was taking off fades out over about 50 ms, then the bus is untouched.
        const auto dcCoefficient = 1.0f - std::exp (-juce::MathConstants<float>::twoPi * 5.0f / (float) getSampleRate());
        const auto dcFade = std::exp (-1.0f / (0.01f * (float) getSampleRate()));
        for (size_t c = 0; c < 2; ++c)
        {
            bus.drive[c].process (busBlock.getSingleChannelBlock (c), drive);
            auto& dc = bus.driveDc[c];
            auto* x = busBlock.getChannelPointer (c);
            if (drive.on)
                for (int i = 0; i < numSamples; ++i)
                {
                    dc += (x[i] - dc) * dcCoefficient;
                    x[i] -= dc;
                }
            else if (dc != 0.0f)
            {
                for (int i = 0; i < numSamples; ++i)
                {
                    dc *= dcFade;
                    x[i] -= dc;
                }
                if (std::abs (dc) < 1.0e-9f)
                    dc = 0.0f;
            }
            bus.glitch[c].process (busBlock.getSingleChannelBlock (c), glitch, bpm, hostPpq);
        }
        bus.modulation.process (busBlock, getInsertModSettings (b));
        bus.loFi.process (busBlock, getInsertLoFiSettings (b));
        bus.peak = juce::jmax (bus.buffer.getMagnitude (0, 0, numSamples), bus.buffer.getMagnitude (1, 0, numSamples));

        const auto numChannels = (int) block.getNumChannels();
        for (int c = 0; c < numChannels; ++c)
        {
            auto* out = block.getChannelPointer ((size_t) c);
            if (numChannels == 1)
                for (int i = 0; i < numSamples; ++i)
                    out[i] += 0.5f * (bus.buffer.getSample (0, i) + bus.buffer.getSample (1, i));
            else
                juce::FloatVectorOperations::add (out, bus.buffer.getReadPointer (c), numSamples);
        }
        if (sendsReady)
        {
            const auto sends = getInsertSends (b);
            const auto on = std::array<bool, synth::numSends> { isOn (ParamIDs::delayOn), isOn (ParamIDs::reverbOn) };
            for (int s = 0; s < synth::numSends; ++s)
                if (on[(size_t) s] && sends[(size_t) s] > 0.0f)
                    for (int c = 0; c < 2; ++c)
                        rack->sends[(size_t) s].addFrom (c, 0, bus.buffer, c, 0, numSamples, sends[(size_t) s]);
        }
    }
}

void ParagonX1AudioProcessor::processModFx (juce::dsp::AudioBlock<float> block)
{
    // MOD, then MOD 2, then LO-FI, as on PR7-G (where LO-FI comes after the reverb too, so the echoes go "through
    // the phone" with the rest). Each passes the sound untouched while off.
    rack->modulation[0].process (block, getModSettings (0));
    rack->modulation[1].process (block, getModSettings (1));
    const auto loFi = getLoFiSettings();
    rack->loFi.process (block, loFi);
    auto peak = 0.0f;
    if (loFi.on)
        for (size_t c = 0; c < block.getNumChannels(); ++c)
            peak = juce::jmax (peak, juce::FloatVectorOperations::findMaximum (block.getChannelPointer (c), (int) block.getNumSamples()),
                               -juce::FloatVectorOperations::findMinimum (block.getChannelPointer (c), (int) block.getNumSamples()));
    rack->loFiPeak = peak;
}

void ParagonX1AudioProcessor::processRack (juce::dsp::AudioBlock<float> block)
{
    // As PR7-E 0.18.1's processChunk, from its EQ to its COMP: ECHELON, with what goes in and comes out kept for its
    // analyser (and EQ Match); DOMINION after it (so it hears what the EQ made); CONSTRICTOR's bands, then its full band
    // (PR7-C's compressor, which takes whole buffers and the same audio to listen to). Each does nothing while off.
    auto& r = *rack;
    const auto numChannels = (int) block.getNumChannels();
    const auto numSamples = (int) block.getNumSamples();
    if (r.compSidechain.getNumSamples() < numSamples)
        return;   // not prepared (prepareToPlay sizes everything): pass the synth through rather than read past a buffer
    const auto writeTap = [&] (InputTap& tap)
    {
        if (numChannels > 1)
            tap.write (block.getChannelPointer (0), block.getChannelPointer (1), numSamples);
        else
            tap.write (block.getChannelPointer (0), numSamples);
    };
    writeTap (r.eqInputTap);
    r.parametricEq.process (block, getEqSettings());
    writeTap (r.eqOutputTap);

    r.dominionProcessor.process (block, getDominionSettings());

    r.multiband.process (block, getMultibandSettings(), isOn (ParamIDs::compOn));
    float* channels[effects::maxChannels] {};
    for (int channel = 0; channel < numChannels; ++channel)
    {
        channels[channel] = block.getChannelPointer ((size_t) channel);
        r.compSidechain.copyFrom (channel, 0, channels[channel], numSamples);
    }
    juce::AudioBuffer<float> audio (channels, numChannels, numSamples);
    const juce::AudioBuffer<float> detector (r.compSidechain.getArrayOfWritePointers(), numChannels, numSamples);
    r.compressor.process (audio, detector, numSamples,
                          { isOn (ParamIDs::compOn) && isOn (ParamIDs::compWide), param (ParamIDs::compThreshold), param (ParamIDs::compRatio),
                            param (ParamIDs::compAttack), param (ParamIDs::compRelease), isOn (ParamIDs::compAuto),
                            param (ParamIDs::compMakeUp),
                            (effects::Compressor::Character) juce::jlimit (0, 2, juce::roundToInt (param (ParamIDs::compCharacter))),
                            isOn (ParamIDs::compLink) });
}

juce::AudioProcessorParameter* ParagonX1AudioProcessor::getBypassParameter() const
{
    return parameters.getParameter (ParamIDs::bypass);
}

const ParagonX1AudioProcessor::ParamSlot* ParagonX1AudioProcessor::findParam (const char* id) const noexcept
{
    const auto address = reinterpret_cast<std::uintptr_t> (id);
    auto& cached = paramCache[(size_t) ((address >> 3) ^ (address >> 13)) & (paramCache.size() - 1)];
    if (cached.key.load (std::memory_order_relaxed) == id)
        if (const auto* slot = cached.slot.load (std::memory_order_relaxed); slot != nullptr && std::strcmp (slot->id, id) == 0)
            return slot;
    const auto* found = findParamUncached (id);
    if (found != nullptr)
    {
        cached.slot.store (found, std::memory_order_relaxed);
        cached.key.store (id, std::memory_order_relaxed);
    }
    return found;
}

const ParagonX1AudioProcessor::ParamSlot* ParagonX1AudioProcessor::findParamUncached (const char* id) const noexcept
{
    auto h = 2166136261u;
    for (const auto* c = id; *c != 0; ++c)
        h = (h ^ (std::uint8_t) *c) * 16777619u;
    for (;; ++h)
    {
        const auto& slot = paramTable[h & paramMask];
        if (slot.id == nullptr)
            return nullptr;
        if (std::strcmp (slot.id, id) == 0)
            return &slot;
    }
}

float ParagonX1AudioProcessor::param (const char* id) const
{
    // Looked up by ID each block, through the hash table made at the start (0.68.0; it was the parameter tree's
    // sorted map: about 300 lookups a block, each a dozen string compares). Never allocates.
    if (const auto* slot = findParam (id))
        return slot->value->load();
    jassertfalse;   // an ID the plugin doesn't have
    return parameters.getRawParameterValue (id)->load();
}

synth::Settings ParagonX1AudioProcessor::getSynthSettings() const noexcept
{
    using namespace ParamIDs;
    synth::Settings s;
    const auto choice = [] (float value, int count) { return juce::jlimit (0, count - 1, juce::roundToInt (value)); };

    for (size_t i = 0; i < s.oscillators.size(); ++i)
    {
        const auto& v = oscParameters[i].values;   // in oscSettings' order
        const auto get = [&v] (int index) { return v[(size_t) index]->load(); };
        using ParamIDs::oscSetting;
        auto& o = s.oscillators[i];
        o.on = get (oscSetting ("On")) > 0.5f;
        o.wave = (synth::OscWave) choice (get (oscSetting ("Wave")), synth::oscWaveNames.size());
        o.volume = get (oscSetting ("Volume"));
        o.pan = get (oscSetting ("Pan"));
        o.transpose = get (oscSetting ("Transpose"));
        o.fineCents = get (oscSetting ("Fine"));
        o.randomPitch = get (oscSetting ("Random"));
        o.randomPhase = get (oscSetting ("PhaseRand")) > 0.5f;
        o.phase = get (oscSetting ("Phase"));
        o.gain = get (oscSetting ("Gain"));
        o.pulseWidth = get (oscSetting ("Width"));
        o.fadeInMs = get (oscSetting ("FadeIn"));
        o.invert = get (oscSetting ("Invert")) > 0.5f;
        o.noise = get (oscSetting ("Noise"));
        o.noiseColour = get (oscSetting ("NoiseColour"));
        o.noiseWidth = (synth::NoiseWidth) choice (get (oscSetting ("NoiseWidth")), synth::noiseWidthNames.size());
        o.sub = get (oscSetting ("Sub"));
        o.subWave = (synth::SubWave) choice (get (oscSetting ("SubWave")), synth::subWaveNames.size());
        o.subOctave = choice (get (oscSetting ("SubOct")), synth::subOctaveNames.size());
        o.subInvert = get (oscSetting ("SubInvert")) > 0.5f;
        o.toFilter = get (oscSetting ("Filter")) > 0.5f;
        o.toVoice = get (oscSetting ("Voice")) > 0.5f;
        o.sfzKey = juce::roundToInt (get (oscSetting ("SfzKey"))) - 1;
        o.sfzKeyTrack = get (oscSetting ("SfzKeyTrack")) > 0.5f;
        o.toFilter2 = get (oscSetting ("Filter2")) > 0.5f;
        o.voiceLimit = juce::jlimit (1, synth::maxVoices, juce::roundToInt (get (oscSetting ("Voices"))));
        for (int k = 0; k < synth::numShapers; ++k)
            o.toShaper[(size_t) k] = get (oscSetting ("Shp1") + k) > 0.5f;
        o.pitchEnvelope = get (oscSetting ("PitchEnv")) > 0.5f;
        auto& tr = o.travel;   // TRAVEL (its envelope and steps are added per block)
        tr.on = get (oscSetting ("TrOn")) > 0.5f;
        tr.editors = (synth::travel::Editors) choice (get (oscSetting ("TrEditors")), synth::travel::editorNames.size());
        tr.trigger = (synth::travel::Trigger) choice (get (oscSetting ("TrTrigger")), synth::travel::triggerNames.size());
        tr.mode = (synth::travel::Mode) choice (get (oscSetting ("TrMode")), synth::travel::modeNames.size());
        tr.patternMode = (synth::travel::Mode) choice (get (oscSetting ("TrPatternMode")), synth::travel::modeNames.size());
        tr.steps = juce::roundToInt (get (oscSetting ("TrSteps")));
        tr.strength = get (oscSetting ("TrStrength"));
        tr.strengthVelocity = get (oscSetting ("TrVelocity"));
        tr.velocityCurve = get (oscSetting ("TrVelCurve"));
        tr.smooth = get (oscSetting ("TrSmooth"));
        tr.phase = get (oscSetting ("TrPhase"));
        tr.flip = get (oscSetting ("TrFlip")) > 0.5f;
        tr.rateHz = get (oscSetting ("TrRate"));
        tr.sync = (synth::mod::LfoSync) choice (get (oscSetting ("TrSync")), synth::mod::lfoSyncNames.size());
        tr.division = choice (get (oscSetting ("TrDivision")), synth::mod::lfoDivisionNames.size());
        o.arp = choice (get (oscSetting ("Arp")), synth::arp::routeNames.size());
        o.send = { get (oscSetting ("SendDelay")), get (oscSetting ("SendReverb")) };
        o.insertBus = choice (get (oscSetting ("Insert")), ParamIDs::insertBusNames.size());

        o.table = tablesForAudio[i].load();
        o.instrument = sfzForAudio[i].load();
        o.spectral = spectralForAudio[i].load();
        o.spectralPulse = spectralPulseForAudio[i].load();
        o.fftSweep = get (oscSetting ("FftSweep"));
        o.fftFlip = get (oscSetting ("FftFlip")) > 0.5f;
        o.fftVSpeedHz = get (oscSetting ("FftVSpeed"));
        o.fftVStrength = get (oscSetting ("FftVStrength"));
        o.fftLp = get (oscSetting ("FftLp"));
        o.fftHp = get (oscSetting ("FftHp"));
        o.fftSlope = get (oscSetting ("FftSlope"));
        o.tableIndex = get (oscSetting ("WtIndex"));
        o.tableSteppy = choice (get (oscSetting ("WtMode")), synth::wavetableModeNames.size()) == 1;
        o.tableFrames = juce::jlimit (2, synth::maxWavetableFrames, juce::roundToInt (get (oscSetting ("WtFrames"))));

        o.skew = get (oscSetting ("Skew"));
        o.pinch = get (oscSetting ("Pinch"));
        o.formant = get (oscSetting ("Formant"));
        o.formantMode = (synth::FormantMode) choice (get (oscSetting ("FormantMode")), synth::formantModeNames.size());
        o.crush = get (oscSetting ("Crush"));
        o.crushMode = (synth::CrushMode) choice (get (oscSetting ("CrushMode")), synth::crushModeNames.size());

        o.syncAmount = get (oscSetting ("SyncAmount"));
        o.syncMode = (synth::SyncMode) choice (get (oscSetting ("SyncMode")), synth::syncModeNames.size());
        o.syncEnvAmount = get (oscSetting ("SyncEnv"));
        o.syncEnvMs = get (oscSetting ("SyncEnvTime"));
        o.syncEnvCurve = get (oscSetting ("SyncEnvCurve"));
        o.fmAmount = get (oscSetting ("FmAmount"));
        o.fmSource = choice (get (oscSetting ("FmSource")), synth::fmSourceNames.size());
        o.amAmount = get (oscSetting ("AmAmount"));
        o.amShape = (synth::ModShape) choice (get (oscSetting ("AmShape")), synth::modShapeNames.size());
        o.modRate = get (oscSetting ("ModRate"));
        o.modGrid = (synth::ModGrid) choice (get (oscSetting ("ModGrid")), synth::modGridNames.size());
        o.modPhaseLock = get (oscSetting ("ModLock")) > 0.5f;

        o.unisonVoices = juce::jlimit (2, synth::maxUnison, juce::roundToInt (get (oscSetting ("UniVoices"))));
        o.unisonMix = get (oscSetting ("UniMix"));
        o.unisonDetune = get (oscSetting ("UniDetune"));
        o.unisonSpread = get (oscSetting ("UniSpread"));
        o.unisonOctaves = juce::jlimit (0, 3, juce::roundToInt (get (oscSetting ("UniOctaves"))));
        o.vibratoMode = (synth::VibratoMode) choice (get (oscSetting ("VibMode")), synth::vibratoModeNames.size());
        o.vibratoWave = (synth::VibratoWave) choice (get (oscSetting ("VibWave")), synth::vibratoWaveNames.size());
        o.vibratoRateHz = get (oscSetting ("VibRate"));
        o.vibratoCents = get (oscSetting ("VibAmount"));
        o.vibratoFadeMs = get (oscSetting ("VibFade"));
        o.vibratoCurve = get (oscSetting ("VibCurve"));
        constexpr int firstChord = oscSetting ("Ch1On");
        for (int k = 0; k < synth::numChordVoices; ++k)
        {
            auto& chord = o.chord[(size_t) k];
            const auto at = firstChord + k * 5;   // On, Coarse, Fine, Pan, Vol
            chord.on = get (at) > 0.5f;
            chord.coarse = get (at + 1);
            chord.fineCents = get (at + 2);
            chord.pan = get (at + 3);
            chord.volume = get (at + 4);
        }
    }
    static_assert (ParamIDs::oscSetting ("Ch4Vol") == ParamIDs::oscSetting ("Ch1On") + 19);


    const auto envelope = [this] (const char* a, const char* h, const char* d, const char* su, const char* r,
                                  const char* ac, const char* dc, const char* rc)
    {
        return synth::EnvelopeSettings { param (a), param (h), param (d), param (su), param (r), param (ac), param (dc), param (rc) };
    };

    for (int which = 0; which < 2; ++which)   // the FILTER and FILTER 2 (0.96.0), alike
    {
        const auto& ids = filterIds[which];
        auto& f = which == 0 ? s.filter : s.filter2;
        f.on = isOn (ids.on);
        f.type = (synth::FilterType) choice (param (ids.type), synth::filterTypeNames.size());
        f.cutoffHz = param (ids.cutoff);
        f.resonance = param (ids.res);
        f.drive = param (ids.drive);
        f.keytrack = param (ids.key);
        f.velocity = param (ids.vel);
        f.resonanceVelocity = param (ids.resVel);
        f.envelopeAmount = param (ids.env);
        f.envelopeVelocity = param (ids.envVel);
        f.envelope = envelope (ids.attack, ids.hold, ids.decay, ids.sustain, ids.release, ids.attackCurve, ids.decayCurve, ids.releaseCurve);
        f.lowCutHz = param (ids.lowCut);
        f.lowCutResonance = param (ids.lowCutRes);
    }

    auto& v = s.voice;
    v.on = isOn (voiceOn);
    v.vowel = param (voiceVowel);
    v.size = param (voiceSize);
    v.sharp = param (voiceSharp);
    v.mix = param (voiceMix);

    static_assert (synth::numShapers == ParamIDs::numShapers);
    for (size_t k = 0; k < s.shapers.size(); ++k)
    {
        const auto& v = shaperParameters[k].values;   // in shaperSettings' order
        const auto get = [&v] (int index) { return v[(size_t) index]->load(); };
        using ParamIDs::shaperSetting;
        auto& sh = s.shapers[k];
        sh.on = get (shaperSetting ("On")) > 0.5f;
        sh.model = (synth::ShaperModel) choice (get (shaperSetting ("Model")), synth::shaperModelNames.size());
        sh.drive = get (shaperSetting ("Drive"));
        sh.driveVelocity = get (shaperSetting ("DriveVel"));
        sh.eqGainDb = { get (shaperSetting ("Eq1Gain")), get (shaperSetting ("Eq2Gain")) };
        sh.eqFreqHz = { get (shaperSetting ("Eq1Freq")), get (shaperSetting ("Eq2Freq")) };
        sh.eqQ = { get (shaperSetting ("Eq1Q")), get (shaperSetting ("Eq2Q")) };
        sh.eqSplit = get (shaperSetting ("EqSplit")) > 0.5f;
        sh.afterFilter = choice (get (shaperSetting ("Place")), synth::shaperPlaceNames.size()) == 1;
        sh.mix = get (shaperSetting ("Mix"));
        sh.outputDb = get (shaperSetting ("Output"));
    }

    // MODULATION: the LFOs and macros (the routes are added per block).
    for (size_t k = 0; k < s.modulation.lfos.size(); ++k)
    {
        const auto& v = lfoParameters[k].values;   // in lfoSettings' order
        const auto get = [&v] (int index) { return v[(size_t) index]->load(); };
        using ParamIDs::lfoSetting;
        auto& l = s.modulation.lfos[k];
        l.wave = (synth::mod::LfoWave) choice (get (lfoSetting ("Wave")), synth::mod::lfoWaveNames.size());
        l.rateHz = get (lfoSetting ("Rate"));
        l.sync = (synth::mod::LfoSync) choice (get (lfoSetting ("Sync")), synth::mod::lfoSyncNames.size());
        l.division = choice (get (lfoSetting ("Division")), synth::mod::lfoDivisionNames.size());
        l.trigger = (synth::mod::LfoTrigger) choice (get (lfoSetting ("Trigger")), synth::mod::lfoTriggerNames.size());
        l.phase = get (lfoSetting ("Phase"));
        l.offset = get (lfoSetting ("Offset"));
        l.delayMs = get (lfoSetting ("Delay"));
        l.fadeInMs = get (lfoSetting ("FadeIn"));
        l.oneShot = get (lfoSetting ("OneShot")) > 0.5f;
    }
    for (size_t k = 0; k < s.modulation.envelopes.size(); ++k)
    {
        const auto& v = envelopeParameters[k].values;   // in envelopeSettings' order
        const auto get = [&v] (int index) { return v[(size_t) index]->load(); };
        using ParamIDs::envelopeSetting;
        auto& e = s.modulation.envelopes[k];
        e.mode = (synth::mod::EnvelopeMode) choice (get (envelopeSetting ("Mode")), synth::mod::envelopeModeNames.size());
        e.trigger = (synth::mod::EnvelopeTrigger) choice (get (envelopeSetting ("Trigger")), synth::mod::envelopeTriggerNames.size());
        e.sync = get (envelopeSetting ("Sync")) > 0.5f;
        e.speed = get (envelopeSetting ("Speed"));
        e.steps = juce::roundToInt (get (envelopeSetting ("Steps")));
        e.flip = get (envelopeSetting ("Flip")) > 0.5f;
        e.offset = get (envelopeSetting ("Offset"));
    }
    for (int k = 0; k < 3; ++k)
        s.modulation.macros[(size_t) k] = param (ParamIDs::macros[k]);
    for (int k = 0; k < 2; ++k)
        s.modulation.buttons[(size_t) k] = isOn (ParamIDs::macroButtons[k]);
    s.modulation.bpm = hostBpm.load();
    s.arpsTogether = isOn (ParamIDs::arpsTogether);
    // SIROCCO (0.58.0): LEVEL, DETUNE and SPREAD as the matrix moves them (the whole synth's sources).
    {
        auto& h = s.sirocco;
        h.on = isOn (ParamIDs::siroccoOn);
        h.key = choice (param (ParamIDs::siroccoKey), synth::sirocco::keyNames.size());
        h.scale = choice (param (ParamIDs::siroccoScale), synth::arp::scaleNames.size());
        h.interval = choice (param (ParamIDs::siroccoInterval), synth::sirocco::intervalNames.size());
        h.voices = juce::jlimit (1, synth::sirocco::maxVoices, juce::roundToInt (param (ParamIDs::siroccoVoices)));
        h.delayMs = param (ParamIDs::siroccoDelay);
        h.level = effectParam (ModDestinations::effect ("siroccoLevel"), ParamIDs::siroccoLevel);
        h.detuneCents = effectParam (ModDestinations::effect ("siroccoDetune"), ParamIDs::siroccoDetune);
        h.spread = effectParam (ModDestinations::effect ("siroccoSpread"), ParamIDs::siroccoSpread);
        // CROSSROADS (0.90.0): the pull on the dark side, AMOUNT as the matrix moves it.
        s.cross = getCrossroadsPull();
        // RAGTIME (0.92.0): AMOUNT, SWING and ACCENT as the matrix moves them.
        s.ragtime = getRagtimeSettings();
        s.runner = getRunnerSettings();
        s.relentless = getRelentlessSettings();
        s.bloodrush = getBloodrushSettings();
        s.dust = getDustSettings();
        s.press = getPressSettings();
        s.ornament = getOrnamentSettings();
        s.cartridge = getCartridgeSettings();
        s.polymeter = getPolymeterSettings();
        // AFTERGLOW (0.60.0): each note's character and wander.
        s.afterglow.on = isOn (ParamIDs::afterglowOn);
        s.afterglow.age = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("afterglowAge"), ParamIDs::afterglowAge));
        s.afterglow.drift = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("afterglowDrift"), ParamIDs::afterglowDrift));
    }
    s.sendOn = { isOn (ParamIDs::delayOn), isOn (ParamIDs::reverbOn) };
    s.modulation.toModWheel = { isOn (ParamIDs::mwBreath), isOn (ParamIDs::mwExpression), isOn (ParamIDs::mwAftertouch), isOn (ParamIDs::mwSustain) };

    // The PITCH module (its envelope's points are added per block).
    auto& pm = s.pitch;
    pm.envelopeOn = isOn (ParamIDs::pitchEnvOn);
    pm.envelope.mode = (synth::mod::EnvelopeMode) choice (param (ParamIDs::pitchEnvMode), synth::mod::envelopeModeNames.size());
    pm.envelope.speed = param (ParamIDs::pitchEnvSpeed);
    pm.envelope.steps = juce::roundToInt (param (ParamIDs::pitchEnvSteps));
    pm.envelope.flip = isOn (ParamIDs::pitchEnvFlip);
    pm.rangeSemitones = param (ParamIDs::pitchEnvRange);
    pm.keytrack = param (ParamIDs::pitchKeytrack);
    pm.bendLagMs = param (ParamIDs::bendLag);
    pm.glideCurve = param (ParamIDs::glideCurve);
    pm.glideSplit = juce::roundToInt (param (ParamIDs::glideSplit));

    // The ARPEGGIATORS (their patterns are added per block).
    for (size_t k = 0; k < s.arps.size(); ++k)
    {
        const auto& v = arpParameters[k].values;
        const auto get = [&v] (int index) { return v[(size_t) index]->load(); };
        using ParamIDs::arpSetting;
        auto& a = s.arps[k];
        a.on = get (arpSetting ("On")) > 0.5f;
        a.mode = (synth::arp::Mode) choice (get (arpSetting ("Mode")), synth::arp::modeNames.size());
        a.division = choice (get (arpSetting ("Division")), synth::seq::divisionNames.size());
        a.timing = (synth::seq::Timing) choice (get (arpSetting ("Timing")), synth::seq::timingNames.size());
        a.octaves = juce::roundToInt (get (arpSetting ("Octaves")));
        a.gate = get (arpSetting ("Gate"));
        a.length = juce::roundToInt (get (arpSetting ("Length")));
        a.velocityMode = (synth::arp::VelocityMode) choice (get (arpSetting ("Velocity")), synth::arp::velocityModeNames.size());
        a.lowKey = juce::roundToInt (get (arpSetting ("LowKey")));
        a.highKey = juce::roundToInt (get (arpSetting ("HighKey")));
        a.humanize = get (arpSetting ("Humanize"));
        a.strum = get (arpSetting ("Strum"));
        a.pattern = choice (get (arpSetting ("Pattern")), synth::arp::patternNames.size());
        a.chain = get (arpSetting ("Chain")) > 0.5f;
        a.trigger = (synth::arp::Trigger) choice (get (arpSetting ("Trigger")), synth::arp::triggerNames.size());
        a.noteSource = (synth::arp::NoteSource) choice (get (arpSetting ("NoteSource")), synth::arp::noteSourceNames.size());
    }

    // The STEP SEQUENCER (its steps are added per block).
    auto& sq = s.stepSeq;
    sq.on = isOn (ParamIDs::seqOn);
    sq.trigger = (synth::seq::Trigger) choice (param (ParamIDs::seqTrigger), synth::seq::triggerNames.size());
    sq.division = choice (param (ParamIDs::seqDivision), synth::seq::divisionNames.size());
    sq.timing = (synth::seq::Timing) choice (param (ParamIDs::seqTiming), synth::seq::timingNames.size());
    sq.mode = (synth::seq::Mode) choice (param (ParamIDs::seqMode), synth::seq::modeNames.size());
    sq.length = juce::roundToInt (param (ParamIDs::seqLength));
    sq.contour = param (ParamIDs::seqContour);
    sq.gate = param (ParamIDs::seqGate);
    sq.volMix = param (ParamIDs::seqVolMix);
    sq.width = param (ParamIDs::seqWidth);
    sq.decayMs = param (ParamIDs::seqDecay);
    sq.fadeInMs = param (ParamIDs::seqFadeIn);
    sq.delayMs = param (ParamIDs::seqDelay);
    sq.lowKey = juce::roundToInt (param (ParamIDs::seqLowKey));
    sq.highKey = juce::roundToInt (param (ParamIDs::seqHighKey));
    sq.shuffle = param (ParamIDs::shuffle);

    auto& a = s.amp;
    a.volume = param (ampVolume);
    a.velocity = param (ampVel);
    a.pan = param (ampPan);
    a.panKeytrack = param (ampPanKey);
    a.spread = param (ampSpread);
    a.spike = param (ampSpike);
    a.spikeCurve = param (ampSpikeCurve);
    a.spikeVelocity = param (ampSpikeVel);
    a.envelope = envelope (ampAttack, ampHold, ampDecay, ampSustain, ampRelease, ampAttackCurve, ampDecayCurve, ampReleaseCurve);

    auto& p = s.play;
    p.mode = (synth::PlayMode) choice (param (playMode), synth::playModeNames.size());
    p.legato = isOn (legato);
    p.glideMs = param (glide);
    p.glideMode = (synth::GlideMode) choice (param (glideMode), synth::glideModeNames.size());
    p.bendUp = param (bendUp);
    p.bendDown = param (bendDown);
    p.voices = juce::jlimit (1, synth::maxVoices, juce::roundToInt (param (voices)));
    p.tuneCents = param (tune);
    return s;
}

bool ParagonX1AudioProcessor::isBusesLayoutSupported (const BusesLayout& layouts) const
{
    // An instrument: no audio in, mono or stereo out.
    const auto output = layouts.getMainOutputChannelSet();
    return layouts.getMainInputChannelSet().isDisabled()
        && (output == juce::AudioChannelSet::mono() || output == juce::AudioChannelSet::stereo());
}

void ParagonX1AudioProcessor::processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midi)
{
    juce::ScopedNoDenormals noDenormals;

    const auto numSamples = buffer.getNumSamples();
    if (buffer.getNumChannels() == 0 || numSamples == 0)
        return;

    if (auto* host = getPlayHead())
        if (const auto position = host->getPosition())
        {
            if (const auto bpm = position->getBpm(); bpm.hasValue() && *bpm > 0.0)
                hostBpm = *bpm;
            const auto ppq = position->getPpqPosition();
            hostPpq = position->getIsPlaying() && ppq.hasValue() ? *ppq : -1.0;
        }

    // MIDI LEARN: the last controller moved (for the strip and for learning), and the knobs linked to controllers.
    for (const auto metadata : midi)
    {
        const auto message = metadata.getMessage();
        if (! message.isController())
            continue;
        const auto cc = message.getControllerNumber();
        if (cc < 0 || cc >= 120)
            continue;   // 120-127: channel mode messages (all notes off...)
        const auto value = (float) message.getControllerValue() / 127.0f;
        lastController = cc;
        lastControllerValue = value;
        ++controllerCount;
        if (auto* target = controllerTargets[(size_t) cc].load())
            target->setValueNotifyingHost (value);
    }

    // The on-screen keyboard's notes join the DAW's.
    keyboardMidi.clear();
    keyboardMidi.addEvents (midi, 0, numSamples, 0);
    // (1.2.0) The DAW's notes update the keyboard's display; the on-screen keys pressed since the last block all
    // start at its first sample. JUCE would spread them across the block by the millisecond each was pressed, so a
    // chord pressed at once could start up to a block apart (and two identical test renders differ, under load).
    // (The on-screen presses first: every call, JUCE drops the presses it hasn't handed on.)
    onScreenMidi.clear();
    keyboardState.processNextMidiBuffer (onScreenMidi, 0, numSamples, true);
    keyboardState.processNextMidiBuffer (keyboardMidi, 0, numSamples, false);
    for (const auto metadata : onScreenMidi)
        keyboardMidi.addEvent (metadata.getMessage(), 0);
    if (const auto wheel = pendingModWheel.exchange (-1.0f); wheel >= 0.0f)
        keyboardMidi.addEvent (juce::MidiMessage::controllerEvent (1, 1, juce::roundToInt (wheel * 127.0f)), 0);
    if (const auto pedal = pendingExpression.exchange (-1.0f); pedal >= 0.0f)
        keyboardMidi.addEvent (juce::MidiMessage::controllerEvent (1, 11, juce::roundToInt (pedal * 127.0f)), 0);
    // Where the wheels are, for the front panel; controller 11 is also the swell (see expressionGain).
    for (const auto metadata : keyboardMidi)
    {
        const auto message = metadata.getMessage();
        if (! message.isController())
            continue;
        if (message.getControllerNumber() == 1)
            modWheelPosition = (float) message.getControllerValue() / 127.0f;
        else if (message.getControllerNumber() == 11)
        {
            expressionPosition = (float) message.getControllerValue() / 127.0f;
            expressionTarget = expressionPosition.load();
        }
    }

    // Some hosts occasionally send more samples than they promised in
    // prepareToPlay; work through an oversized block in promised-size pieces.
    for (int start = 0; start < numSamples; start += preparedBlockSize)
        processChunk (buffer, keyboardMidi, start, juce::jmin (preparedBlockSize, numSamples - start));
    engine.markSfzInUse();   // (0.82.1) which SFZ instruments notes still read: a retired one is freed only when none does

    // MIMIC's recording, beside the synth, through the OUTPUT knob as the synth is.
    if (const auto* reference = referenceForAudio.load(); reference != nullptr && referencePosition.load() >= 0)
    {
        const auto position = referencePosition.load();
        const auto count = juce::jmin (numSamples, reference->getNumSamples() - position);
        const auto gain = juce::Decibels::decibelsToGain (param (ParamIDs::outputGain));
        for (int c = 0; c < buffer.getNumChannels() && count > 0; ++c)
            buffer.addFrom (c, 0, *reference, juce::jmin (c, reference->getNumChannels() - 1), position, count, gain);
        referencePosition = position + count >= reference->getNumSamples() ? -1 : position + count;
    }

    activeVoices = engine.getNumActiveVoices();
    midi.clear();   // an instrument: nothing goes on down the MIDI chain
}

effects::Downpour::Settings ParagonX1AudioProcessor::getDownpourSettings() const noexcept
{
    effects::Downpour::Settings s;
    s.on = isOn (ParamIDs::downpourOn);
    s.rain = effectParam (ModDestinations::effect ("downpourRain"), ParamIDs::downpourRain);
    s.drops = effectParam (ModDestinations::effect ("downpourDrops"), ParamIDs::downpourDrops);
    s.octave = juce::roundToInt (param (ParamIDs::downpourOctave));
    s.distance = effectParam (ModDestinations::effect ("downpourDistance"), ParamIDs::downpourDistance);
    s.space = param (ParamIDs::downpourSpace);
    s.width = param (ParamIDs::downpourWidth);
    s.follow = param (ParamIDs::downpourFollow);
    s.levelDb = effectParam (ModDestinations::effect ("downpourLevel"), ParamIDs::downpourLevel);
    return s;
}

effects::Haze::Settings ParagonX1AudioProcessor::getHazeSettings() const noexcept
{
    effects::Haze::Settings s;
    s.on = isOn (ParamIDs::hazeOn);
    s.division = juce::roundToInt (param (ParamIDs::hazeDivision));
    s.depth = effectParam (ModDestinations::effect ("hazeDepth"), ParamIDs::hazeDepth);
    s.doppler = effectParam (ModDestinations::effect ("hazeDoppler"), ParamIDs::hazeDoppler);
    s.width = param (ParamIDs::hazeWidth);
    s.tone = param (ParamIDs::hazeTone);
    s.whoosh = effectParam (ModDestinations::effect ("hazeWhoosh"), ParamIDs::hazeWhoosh);
    return s;
}

effects::NuclearSpring::Settings ParagonX1AudioProcessor::getNuclearSpringSettings() const noexcept
{
    effects::NuclearSpring::Settings s;
    s.on = isOn (ParamIDs::springOn);
    s.mix = effectParam (ModDestinations::effect ("springMix"), ParamIDs::springMix);
    s.decay = param (ParamIDs::springDecay);
    s.drip = effectParam (ModDestinations::effect ("springDrip"), ParamIDs::springDrip);
    s.tone = param (ParamIDs::springTone);
    s.size = param (ParamIDs::springSize);
    s.boing = effectParam (ModDestinations::effect ("springBoing"), ParamIDs::springBoing);
    s.width = param (ParamIDs::springWidth);
    return s;
}

effects::Legion::Settings ParagonX1AudioProcessor::getLegionSettings() const noexcept
{
    effects::Legion::Settings s;
    s.on = isOn (ParamIDs::legionOn);
    s.size = effectParam (ModDestinations::effect ("legionSize"), ParamIDs::legionSize);
    s.spread = effectParam (ModDestinations::effect ("legionSpread"), ParamIDs::legionSpread);
    s.loose = param (ParamIDs::legionLoose);
    s.detune = effectParam (ModDestinations::effect ("legionDetune"), ParamIDs::legionDetune);
    s.tone = param (ParamIDs::legionTone);
    return s;
}

effects::Overcharge::Settings ParagonX1AudioProcessor::getOverchargeSettings() const noexcept
{
    effects::Overcharge::Settings s;
    s.on = isOn (ParamIDs::overchargeOn);
    s.charge = effectParam (ModDestinations::effect ("overchargeCharge"), ParamIDs::overchargeCharge);
    s.glow = effectParam (ModDestinations::effect ("overchargeGlow"), ParamIDs::overchargeGlow);
    s.chaos = effectParam (ModDestinations::effect ("overchargeChaos"), ParamIDs::overchargeChaos);
    s.tone = param (ParamIDs::overchargeTone);
    s.width = param (ParamIDs::overchargeWidth);
    return s;
}

effects::Aftermath::Settings ParagonX1AudioProcessor::getAftermathSettings() const noexcept
{
    effects::Aftermath::Settings s;
    s.on = isOn (ParamIDs::aftermathOn);
    s.seal = effectParam (ModDestinations::effect ("aftermathSeal"), ParamIDs::aftermathSeal);
    s.room = param (ParamIDs::aftermathRoom);
    s.ring = effectParam (ModDestinations::effect ("aftermathRing"), ParamIDs::aftermathRing);
    s.dark = param (ParamIDs::aftermathDark);
    s.hum = effectParam (ModDestinations::effect ("aftermathHum"), ParamIDs::aftermathHum);
    s.humHz = (int) param (ParamIDs::aftermathHumHz);
    s.width = param (ParamIDs::aftermathWidth);
    return s;
}

effects::Submerge::Settings ParagonX1AudioProcessor::getSubmergeSettings() const noexcept
{
    effects::Submerge::Settings s;
    s.on = isOn (ParamIDs::submergeOn);
    s.depth = effectParam (ModDestinations::effect ("submergeDepth"), ParamIDs::submergeDepth);
    s.murk = param (ParamIDs::submergeMurk);
    s.current = effectParam (ModDestinations::effect ("submergeCurrent"), ParamIDs::submergeCurrent);
    s.bubbles = effectParam (ModDestinations::effect ("submergeBubbles"), ParamIDs::submergeBubbles);
    s.sea = param (ParamIDs::submergeSea);
    s.width = param (ParamIDs::submergeWidth);
    return s;
}

effects::Lockstep::Settings ParagonX1AudioProcessor::getLockstepSettings() const noexcept
{
    effects::Lockstep::Settings s;
    s.on = isOn (ParamIDs::lockstepOn);
    s.amount = effectParam (ModDestinations::effect ("lockstepAmount"), ParamIDs::lockstepAmount);
    s.division = juce::roundToInt (param (ParamIDs::lockstepDivision));
    s.gate = param (ParamIDs::lockstepGate);
    s.accent = param (ParamIDs::lockstepAccent);
    s.squeeze = effectParam (ModDestinations::effect ("lockstepSqueeze"), ParamIDs::lockstepSqueeze);
    s.stamp = effectParam (ModDestinations::effect ("lockstepStamp"), ParamIDs::lockstepStamp);
    return s;
}

effects::Canyon::Settings ParagonX1AudioProcessor::getCanyonSettings() const noexcept
{
    effects::Canyon::Settings s;
    s.on = isOn (ParamIDs::canyonOn);
    s.amount = effectParam (ModDestinations::effect ("canyonAmount"), ParamIDs::canyonAmount);
    s.size = effectParam (ModDestinations::effect ("canyonSize"), ParamIDs::canyonSize);
    s.far = juce::jlimit (0, effects::Canyon::farNames.size() - 1, juce::roundToInt (param (ParamIDs::canyonFar)));
    s.repeats = effectParam (ModDestinations::effect ("canyonRepeats"), ParamIDs::canyonRepeats);
    s.tone = param (ParamIDs::canyonTone);
    s.width = param (ParamIDs::canyonWidth);
    return s;
}

effects::JackIn::Settings ParagonX1AudioProcessor::getJackInSettings() const noexcept
{
    effects::JackIn::Settings s;
    s.on = isOn (ParamIDs::jackinOn);
    s.amount = effectParam (ModDestinations::effect ("jackinAmount"), ParamIDs::jackinAmount);
    s.slice = juce::jlimit (0, effects::JackIn::sliceNames.size() - 1, juce::roundToInt (param (ParamIDs::jackinSlice)));
    s.reach = juce::jlimit (0, effects::JackIn::reachNames.size() - 1, juce::roundToInt (param (ParamIDs::jackinReach)));
    s.chaos = effectParam (ModDestinations::effect ("jackinChaos"), ParamIDs::jackinChaos);
    s.crush = effectParam (ModDestinations::effect ("jackinCrush"), ParamIDs::jackinCrush);
    s.drops = param (ParamIDs::jackinDrops);
    return s;
}

effects::Sweep::Settings ParagonX1AudioProcessor::getSweepSettings() const noexcept
{
    effects::Sweep::Settings s;
    s.on = isOn (ParamIDs::sweepOn);
    s.amount = effectParam (ModDestinations::effect ("sweepAmount"), ParamIDs::sweepAmount);
    s.length = juce::jlimit (0, effects::Sweep::lengthNames.size() - 1, juce::roundToInt (param (ParamIDs::sweepLength)));
    s.shape = juce::jlimit (0, effects::Sweep::shapeNames.size() - 1, juce::roundToInt (param (ParamIDs::sweepShape)));
    s.filter = juce::jlimit (0, effects::Sweep::filterNames.size() - 1, juce::roundToInt (param (ParamIDs::sweepFilter)));
    s.center = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sweepCenter"), ParamIDs::sweepCenter));
    s.range = param (ParamIDs::sweepRange);
    s.resonance = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sweepResonance"), ParamIDs::sweepResonance));
    s.phaser = param (ParamIDs::sweepPhaser);
    return s;
}

effects::Redline::Settings ParagonX1AudioProcessor::getRedlineSettings() const noexcept
{
    effects::Redline::Settings s;
    s.on = isOn (ParamIDs::redlineOn);
    s.throttle = effectParam (ModDestinations::effect ("redlineThrottle"), ParamIDs::redlineThrottle);
    s.gear = juce::jlimit (0, effects::Redline::gearNames.size() - 1, juce::roundToInt (param (ParamIDs::redlineGear)));
    s.throb = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("redlineThrob"), ParamIDs::redlineThrob));
    s.scream = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("redlineScream"), ParamIDs::redlineScream));
    s.rise = param (ParamIDs::redlineRise);
    s.whine = param (ParamIDs::redlineWhine);
    s.tone = param (ParamIDs::redlineTone);
    s.shift = param (ParamIDs::redlineShift);
    return s;
}

effects::Crossroads::Settings ParagonX1AudioProcessor::getCrossroadsSettings() const noexcept
{
    effects::Crossroads::Settings s;
    s.on = isOn (ParamIDs::crossOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("crossAmount"), ParamIDs::crossAmount));
    s.length = juce::jlimit (0, synth::crossroads::lengthNames.size() - 1, juce::roundToInt (param (ParamIDs::crossLength)));
    s.light = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("crossLight"), ParamIDs::crossLight));
    s.dark = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("crossDark"), ParamIDs::crossDark));
    return s;
}

effects::Gearworks::Settings ParagonX1AudioProcessor::getGearworksSettings() const noexcept
{
    effects::Gearworks::Settings s;
    s.on = isOn (ParamIDs::gearOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("gearAmount"), ParamIDs::gearAmount));
    s.ratio = juce::jlimit (0, effects::Gearworks::ratioNames.size() - 1, juce::roundToInt (param (ParamIDs::gearRatio)));
    s.division = juce::jlimit (0, effects::Gearworks::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::gearDivision)));
    s.bite = param (ParamIDs::gearBite);
    s.metal = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("gearMetal"), ParamIDs::gearMetal));
    s.grind = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("gearGrind"), ParamIDs::gearGrind));
    s.steam = param (ParamIDs::gearSteam);
    s.clank = param (ParamIDs::gearClank);
    return s;
}

effects::Wobble::Settings ParagonX1AudioProcessor::getWobbleSettings() const noexcept
{
    using W = effects::Wobble;
    W::Settings s;
    s.on = isOn (ParamIDs::wobbleOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("wobbleAmount"), ParamIDs::wobbleAmount));
    s.pattern = juce::jlimit (0, W::patternNames.size() - 1, juce::roundToInt (param (ParamIDs::wobblePattern)));
    s.shape = juce::jlimit (0, W::shapeNames.size() - 1, juce::roundToInt (param (ParamIDs::wobbleShape)));
    s.low = param (ParamIDs::wobbleLow);
    s.range = param (ParamIDs::wobbleRange);
    s.resonance = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("wobbleResonance"), ParamIDs::wobbleResonance));
    s.talk = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("wobbleTalk"), ParamIDs::wobbleTalk));
    s.drive = param (ParamIDs::wobbleDrive);
    return s;
}

effects::TalkBack::Settings ParagonX1AudioProcessor::getTalkBackSettings() const noexcept
{
    using T = effects::TalkBack;
    T::Settings s;
    s.on = isOn (ParamIDs::talkOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("talkAmount"), ParamIDs::talkAmount));
    s.pitchHz = param (ParamIDs::talkPitch);
    s.range = param (ParamIDs::talkRange);
    s.bend = juce::jlimit (0.0f, 3.0f, effectParam (ModDestinations::effect ("talkBend"), ParamIDs::talkBend));
    s.tone = param (ParamIDs::talkTone);
    s.wait = juce::jlimit (0, T::waitNames.size() - 1, juce::roundToInt (param (ParamIDs::talkWait)));
    s.space = param (ParamIDs::talkSpace);
    s.pan = param (ParamIDs::talkPan);
    // LEVEL is the drum's level as it leaves the plugin, whatever the preset's own LEVEL: the drum is added before
    // the preset's LEVEL is applied, so that is taken back off here (a quiet preset's drum isn't made quiet too).
    s.levelDb = juce::jlimit (-36.0f, 6.0f, effectParam (ModDestinations::effect ("talkLevel"), ParamIDs::talkLevel))
              - param (ParamIDs::patchLevel);
    return s;
}

effects::Scratch::Settings ParagonX1AudioProcessor::getScratchSettings() const noexcept
{
    effects::Scratch::Settings s;
    s.on = isOn (ParamIDs::scratchOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("scratchAmount"), ParamIDs::scratchAmount));
    s.stroke = param (ParamIDs::scratchStroke);
    s.dirt = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("scratchDirt"), ParamIDs::scratchDirt));
    s.mix = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("scratchMix"), ParamIDs::scratchMix));
    return s;
}

effects::Flip::Settings ParagonX1AudioProcessor::getFlipSettings() const noexcept
{
    effects::Flip::Settings s;
    s.on = isOn (ParamIDs::flipOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("flipAmount"), ParamIDs::flipAmount));
    s.pitch = param (ParamIDs::flipPitch);
    s.crunch = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("flipCrunch"), ParamIDs::flipCrunch));
    s.pump = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("flipPump"), ParamIDs::flipPump));
    s.mix = param (ParamIDs::flipMix);
    return s;
}

effects::ClosingIn::Settings ParagonX1AudioProcessor::getClosingInSettings() const noexcept
{
    effects::ClosingIn::Settings s;
    s.on = isOn (ParamIDs::closeOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("closeAmount"), ParamIDs::closeAmount));
    s.length = juce::roundToInt (param (ParamIDs::closeLength));
    s.tone = param (ParamIDs::closeTone);
    s.growl = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("closeGrowl"), ParamIDs::closeGrowl));
    s.strike = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("closeStrike"), ParamIDs::closeStrike));
    s.width = param (ParamIDs::closeWidth);
    return s;
}

effects::TranceGate::Settings ParagonX1AudioProcessor::getTranceGateSettings() const noexcept
{
    using T = effects::TranceGate;
    T::Settings s;
    s.on = isOn (ParamIDs::tgOn);
    s.mix = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("tgMix"), ParamIDs::tgMix));
    s.division = juce::jlimit (0, T::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::tgDivision)));
    s.length = juce::jlimit (1, T::maxSteps, juce::roundToInt (param (ParamIDs::tgLength)));
    s.gate = juce::jlimit (0.05f, 1.0f, effectParam (ModDestinations::effect ("tgGate"), ParamIDs::tgGate));
    s.attack = param (ParamIDs::tgAttack);
    s.release = param (ParamIDs::tgRelease);
    s.swing = param (ParamIDs::tgSwing);
    s.stereo = juce::jlimit (0, T::stereoNames.size() - 1, juce::roundToInt (param (ParamIDs::tgStereo)));
    if (s.on)   // the 64 step levels only read while it's on
        for (int step = 0; step < T::maxSteps; ++step)
        {
            s.left[(size_t) step] = param (tgStepIds[0][(size_t) step].toRawUTF8());
            s.right[(size_t) step] = param (tgStepIds[1][(size_t) step].toRawUTF8());
        }
    return s;
}

effects::Sort::Settings ParagonX1AudioProcessor::getSortSettings() const noexcept
{
    using S = effects::Sort;
    S::Settings s;
    s.on = isOn (ParamIDs::sortOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sortAmount"), ParamIDs::sortAmount));
    s.slice = juce::jlimit (0, S::sliceNames.size() - 1, juce::roundToInt (param (ParamIDs::sortSlice)));
    s.length = juce::jlimit (0, S::lengthNames.size() - 1, juce::roundToInt (param (ParamIDs::sortLength)));
    s.order = juce::jlimit (0, S::orderNames.size() - 1, juce::roundToInt (param (ParamIDs::sortOrder)));
    s.gaps = juce::jlimit (0, S::gapNames.size() - 1, juce::roundToInt (param (ParamIDs::sortGaps)));
    s.edge = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sortEdge"), ParamIDs::sortEdge));
    s.strike = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sortStrike"), ParamIDs::sortStrike));
    return s;
}

synth::crossroads::Settings ParagonX1AudioProcessor::getCrossroadsPull() const noexcept
{
    synth::crossroads::Settings s;
    s.on = isOn (ParamIDs::crossOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("crossAmount"), ParamIDs::crossAmount));
    s.length = juce::jlimit (0, synth::crossroads::lengthNames.size() - 1, juce::roundToInt (param (ParamIDs::crossLength)));
    s.key = juce::jlimit (0, synth::sirocco::keyNames.size() - 1, juce::roundToInt (param (ParamIDs::crossKey)));
    s.scale = juce::jlimit (0, synth::arp::scaleNames.size() - 1, juce::roundToInt (param (ParamIDs::crossScale)));
    s.pull = juce::jlimit (0, synth::crossroads::pullNames.size() - 1, juce::roundToInt (param (ParamIDs::crossPull)));
    s.bend = param (ParamIDs::crossBend);
    return s;
}

effects::FreezeTag::Settings ParagonX1AudioProcessor::getFreezeTagSettings() const noexcept
{
    effects::FreezeTag::Settings s;
    s.on = isOn (ParamIDs::freezeOn);
    s.amount = effectParam (ModDestinations::effect ("freezeAmount"), ParamIDs::freezeAmount);
    s.cycle = juce::jlimit (0, effects::FreezeTag::cycleNames.size() - 1, juce::roundToInt (param (ParamIDs::freezeCycle)));
    s.hold = juce::jlimit (0, effects::FreezeTag::holdNames.size() - 1, juce::roundToInt (param (ParamIDs::freezeHold)));
    s.slice = param (ParamIDs::freezeSlice);
    s.tremble = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("freezeTremble"), ParamIDs::freezeTremble));
    s.frost = param (ParamIDs::freezeFrost);
    s.caught = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("freezeCaught"), ParamIDs::freezeCaught));
    s.level = param (ParamIDs::freezeLevel);
    return s;
}

synth::runner::Settings ParagonX1AudioProcessor::getRunnerSettings() const noexcept
{
    synth::runner::Settings r;
    r.on = isOn (ParamIDs::runnerOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("runnerAmount"), ParamIDs::runnerAmount));
    r.accent = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("runnerAccent"), ParamIDs::runnerAccent));
    r.lift = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("runnerLift"), ParamIDs::runnerLift));
    return r;
}

synth::relentless::Settings ParagonX1AudioProcessor::getRelentlessSettings() const noexcept
{
    synth::relentless::Settings r;
    r.on = isOn (ParamIDs::relentlessOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("relentlessAmount"), ParamIDs::relentlessAmount));
    r.pattern = juce::jlimit (0, synth::relentless::patternNames.size() - 1, juce::roundToInt (param (ParamIDs::relentlessPattern)));
    r.division = juce::jlimit (0, synth::relentless::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::relentlessDivision)));
    r.accent = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("relentlessAccent"), ParamIDs::relentlessAccent));
    r.lift = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("relentlessLift"), ParamIDs::relentlessLift));
    return r;
}

synth::bloodrush::Settings ParagonX1AudioProcessor::getBloodrushSettings() const noexcept
{
    synth::bloodrush::Settings r;
    r.on = isOn (ParamIDs::rushOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("rushAmount"), ParamIDs::rushAmount));
    r.pattern = juce::jlimit (0, synth::bloodrush::patternNames.size() - 1, juce::roundToInt (param (ParamIDs::rushPattern)));
    r.division = juce::jlimit (0, synth::bloodrush::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::rushDivision)));
    r.swing = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("rushSwing"), ParamIDs::rushSwing));
    r.accent = juce::jlimit (0.0f, 1.0f, param (ParamIDs::rushAccent));
    r.lift = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("rushLift"), ParamIDs::rushLift));
    return r;
}

synth::dust::Settings ParagonX1AudioProcessor::getDustSettings() const noexcept
{
    synth::dust::Settings r;
    r.on = isOn (ParamIDs::dustOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("dustAmount"), ParamIDs::dustAmount));
    r.division = juce::jlimit (0, synth::dust::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::dustWhen)));
    r.crumble = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("dustCrumble"), ParamIDs::dustCrumble));
    r.grain = juce::jlimit (0.0f, 1.0f, param (ParamIDs::dustGrain));
    r.ash = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("dustAsh"), ParamIDs::dustAsh));
    return r;
}

effects::SevenSeals::Settings ParagonX1AudioProcessor::getSevenSealsSettings() const noexcept
{
    effects::SevenSeals::Settings r;
    r.on = isOn (ParamIDs::sealsOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sealsAmount"), ParamIDs::sealsAmount));
    r.dark = param (ParamIDs::sealsDark);
    r.quake = param (ParamIDs::sealsQuake);
    r.trumpets = param (ParamIDs::sealsTrumpets);
    r.choir = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sealsChoir"), ParamIDs::sealsChoir));
    r.storm = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("sealsStorm"), ParamIDs::sealsStorm));
    r.thunder = param (ParamIDs::sealsThunder);
    return r;
}

effects::WarDrums::Settings ParagonX1AudioProcessor::getWarDrumsSettings() const noexcept
{
    effects::WarDrums::Settings r;
    r.on = isOn (ParamIDs::warOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("warAmount"), ParamIDs::warAmount));
    r.pattern = (int) param (ParamIDs::warPattern);
    r.tone = param (ParamIDs::warTone);
    r.space = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("warSpace"), ParamIDs::warSpace));
    r.width = param (ParamIDs::warWidth);
    r.level = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("warLevel"), ParamIDs::warLevel));
    return r;
}

effects::Resleeve::Settings ParagonX1AudioProcessor::getResleeveSettings() const noexcept
{
    effects::Resleeve::Settings r;
    r.on = isOn (ParamIDs::resleeveOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("resleeveAmount"), ParamIDs::resleeveAmount));
    r.sleeves = (int) param (ParamIDs::resleeveSleeves);
    r.pitch = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("resleevePitch"), ParamIDs::resleevePitch));
    r.tone = param (ParamIDs::resleeveTone);
    r.grit = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("resleeveGrit"), ParamIDs::resleeveGrit));
    r.glide = param (ParamIDs::resleeveGlide);
    return r;
}

effects::ZeroG::Settings ParagonX1AudioProcessor::getZeroGSettings() const noexcept
{
    effects::ZeroG::Settings r;
    r.on = isOn (ParamIDs::zerogOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("zerogAmount"), ParamIDs::zerogAmount));
    r.cycle = (int) param (ParamIDs::zerogCycle);
    r.rise = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("zerogRise"), ParamIDs::zerogRise));
    r.air = param (ParamIDs::zerogAir);
    r.drop = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("zerogDrop"), ParamIDs::zerogDrop));
    r.width = param (ParamIDs::zerogWidth);
    return r;
}

effects::IceFire::Settings ParagonX1AudioProcessor::getIceFireSettings() const noexcept
{
    effects::IceFire::Settings r;
    r.on = isOn (ParamIDs::icefireOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("icefireAmount"), ParamIDs::icefireAmount));
    r.side = (int) param (ParamIDs::icefireSide);
    r.air = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("icefireAir"), ParamIDs::icefireAir));
    r.crackle = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("icefireCrackle"), ParamIDs::icefireCrackle));
    r.tone = param (ParamIDs::icefireTone);
    r.width = param (ParamIDs::icefireWidth);
    return r;
}

effects::Sidekick::Settings ParagonX1AudioProcessor::getSidekickSettings() const noexcept
{
    effects::Sidekick::Settings r;
    r.on = isOn (ParamIDs::kickOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("kickAmount"), ParamIDs::kickAmount));
    r.pattern = (int) param (ParamIDs::kickPattern);
    r.octave = (int) param (ParamIDs::kickOctave);
    r.wave = (int) param (ParamIDs::kickWave);
    r.cutoff = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("kickCutoff"), ParamIDs::kickCutoff));
    r.resonance = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("kickResonance"), ParamIDs::kickResonance));
    r.envelope = param (ParamIDs::kickEnvelope);
    r.decay = param (ParamIDs::kickDecay);
    r.accent = param (ParamIDs::kickAccent);
    r.level = param (ParamIDs::kickLevel);
    return r;
}

synth::ornament::Settings ParagonX1AudioProcessor::getOrnamentSettings() const noexcept
{
    synth::ornament::Settings s;
    s.on = isOn (ParamIDs::ornOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("ornAmount"), ParamIDs::ornAmount));
    s.style = juce::jlimit (0, synth::ornament::styleNames.size() - 1, juce::roundToInt (param (ParamIDs::ornStyle)));
    s.speed = juce::jlimit (0, synth::ornament::speedNames.size() - 1, juce::roundToInt (param (ParamIDs::ornSpeed)));
    s.length = juce::jlimit (0, synth::ornament::lengthNames.size() - 1, juce::roundToInt (param (ParamIDs::ornLength)));
    s.key = juce::jlimit (0, synth::sirocco::keyNames.size() - 1, juce::roundToInt (param (ParamIDs::ornKey)));
    s.scale = juce::jlimit (0, synth::arp::scaleNames.size() - 1, juce::roundToInt (param (ParamIDs::ornScale)));
    return s;
}

synth::cartridge::Settings ParagonX1AudioProcessor::getCartridgeSettings() const noexcept
{
    synth::cartridge::Settings s;
    s.on = isOn (ParamIDs::cartOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("cartAmount"), ParamIDs::cartAmount));
    s.rate = juce::jlimit (0, synth::cartridge::rateNames.size() - 1, juce::roundToInt (param (ParamIDs::cartRate)));
    s.channels = juce::jlimit (2, 8, juce::roundToInt (param (ParamIDs::cartChannels)));
    s.crunch = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("cartCrunch"), ParamIDs::cartCrunch));
    s.glitch = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("cartGlitch"), ParamIDs::cartGlitch));
    return s;
}

synth::press::Settings ParagonX1AudioProcessor::getPressSettings() const noexcept
{
    synth::press::Settings s;
    s.on = isOn (ParamIDs::pressOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("pressAmount"), ParamIDs::pressAmount));
    s.style = juce::jlimit (0, synth::press::styleNames.size() - 1, juce::roundToInt (param (ParamIDs::pressStyle)));
    s.division = juce::jlimit (0, synth::press::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::pressDivision)));
    s.steps = juce::jlimit (0, synth::press::stepNames.size() - 1, juce::roundToInt (param (ParamIDs::pressSteps)));
    s.key = juce::jlimit (0, synth::sirocco::keyNames.size() - 1, juce::roundToInt (param (ParamIDs::pressKey)));
    s.scale = juce::jlimit (0, synth::arp::scaleNames.size() - 1, juce::roundToInt (param (ParamIDs::pressScale)));
    s.speed = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("pressSpeed"), ParamIDs::pressSpeed));
    return s;
}

synth::polymeter::Settings ParagonX1AudioProcessor::getPolymeterSettings() const noexcept
{
    synth::polymeter::Settings s;
    s.on = isOn (ParamIDs::polyOn);
    s.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("polyAmount"), ParamIDs::polyAmount));
    s.cycle = juce::jlimit (0, synth::polymeter::cycleNames.size() - 1, juce::roundToInt (param (ParamIDs::polyCycle)));
    s.density = juce::jlimit (0, synth::polymeter::densityNames.size() - 1, juce::roundToInt (param (ParamIDs::polyDensity)));
    s.accent = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("polyAccent"), ParamIDs::polyAccent));
    s.lift = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("polyLift"), ParamIDs::polyLift));
    return s;
}

synth::ragtime::Settings ParagonX1AudioProcessor::getRagtimeSettings() const noexcept
{
    synth::ragtime::Settings r;
    r.on = isOn (ParamIDs::ragtimeOn);
    r.amount = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("ragtimeAmount"), ParamIDs::ragtimeAmount));
    r.pattern = juce::jlimit (0, synth::ragtime::patternNames.size() - 1, juce::roundToInt (param (ParamIDs::ragtimePattern)));
    r.division = juce::jlimit (0, synth::ragtime::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::ragtimeDivision)));
    r.swing = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("ragtimeSwing"), ParamIDs::ragtimeSwing));
    r.accent = juce::jlimit (0.0f, 1.0f, effectParam (ModDestinations::effect ("ragtimeAccent"), ParamIDs::ragtimeAccent));
    r.lift = juce::jlimit (0.0f, 1.0f, param (ParamIDs::ragtimeLift));
    r.stride = isOn (ParamIDs::ragtimeStride);
    return r;
}

effects::Colossus::Settings ParagonX1AudioProcessor::getColossusSettings() const noexcept
{
    effects::Colossus::Settings s;
    s.on = isOn (ParamIDs::colossusOn);
    s.size = effectParam (ModDestinations::effect ("colossusSize"), ParamIDs::colossusSize);
    s.depth = effectParam (ModDestinations::effect ("colossusDepth"), ParamIDs::colossusDepth);
    s.weight = param (ParamIDs::colossusWeight);
    s.hall = effectParam (ModDestinations::effect ("colossusHall"), ParamIDs::colossusHall);
    s.boom = param (ParamIDs::colossusBoom);
    s.tone = param (ParamIDs::colossusTone);
    s.width = param (ParamIDs::colossusWidth);
    return s;
}

effects::Bloom::Settings ParagonX1AudioProcessor::getBloomSettings() const noexcept
{
    effects::Bloom::Settings s;
    s.on = isOn (ParamIDs::bloomOn);
    s.amount = effectParam (ModDestinations::effect ("bloomAmount"), ParamIDs::bloomAmount);
    s.resonance = effectParam (ModDestinations::effect ("bloomResonance"), ParamIDs::bloomResonance);
    s.ring = param (ParamIDs::bloomRing);
    s.size = effectParam (ModDestinations::effect ("bloomSize"), ParamIDs::bloomSize);
    s.swell = param (ParamIDs::bloomSwell);
    s.tone = param (ParamIDs::bloomTone);
    s.width = param (ParamIDs::bloomWidth);
    return s;
}

effects::Leviathan::Settings ParagonX1AudioProcessor::getLeviathanSettings() const noexcept
{
    effects::Leviathan::Settings s;
    s.on = isOn (ParamIDs::leviathanOn);
    s.mix = effectParam (ModDestinations::effect ("leviathanMix"), ParamIDs::leviathanMix);
    s.depth = juce::roundToInt (param (ParamIDs::leviathanDepth));
    s.drift = effectParam (ModDestinations::effect ("leviathanDrift"), ParamIDs::leviathanDrift);
    s.growl = effectParam (ModDestinations::effect ("leviathanGrowl"), ParamIDs::leviathanGrowl);
    s.delay = param (ParamIDs::leviathanDelay);
    s.size = param (ParamIDs::leviathanSize);
    return s;
}

effects::Spectre::Settings ParagonX1AudioProcessor::getSpectreSettings() const noexcept
{
    effects::Spectre::Settings s;
    s.on = isOn (ParamIDs::spectreOn);
    s.mix = effectParam (ModDestinations::effect ("spectreMix"), ParamIDs::spectreMix);
    s.trail = param (ParamIDs::spectreTrail);
    s.linger = effectParam (ModDestinations::effect ("spectreLinger"), ParamIDs::spectreLinger);
    s.air = param (ParamIDs::spectreAir);
    s.drift = param (ParamIDs::spectreDrift);
    s.shift = effectParam (ModDestinations::effect ("spectreShift"), ParamIDs::spectreShift);
    return s;
}

effects::Proximity::Settings ParagonX1AudioProcessor::getProximitySettings() const noexcept
{
    effects::Proximity::Settings s;
    s.on = isOn (ParamIDs::proximityOn);
    s.noise = effectParam (ModDestinations::effect ("proximityNoise"), ParamIDs::proximityNoise);
    s.tone = param (ParamIDs::proximityTone);
    s.room = effectParam (ModDestinations::effect ("proximityRoom"), ParamIDs::proximityRoom);
    s.hum = juce::roundToInt (param (ParamIDs::proximityHum));
    s.close = effectParam (ModDestinations::effect ("proximityClose"), ParamIDs::proximityClose);
    s.width = param (ParamIDs::proximityWidth);
    return s;
}

effects::Remnant::Settings ParagonX1AudioProcessor::getRemnantSettings() const noexcept
{
    effects::Remnant::Settings s;
    s.on = isOn (ParamIDs::remnantOn);
    s.layers = juce::roundToInt (param (ParamIDs::remnantLayers));
    s.step = juce::roundToInt (param (ParamIDs::remnantStep));
    s.length = param (ParamIDs::remnantLength);
    s.taper = effectParam (ModDestinations::effect ("remnantTaper"), ParamIDs::remnantTaper);
    s.tone = effectParam (ModDestinations::effect ("remnantTone"), ParamIDs::remnantTone);
    s.width = param (ParamIDs::remnantWidth);
    s.mix = effectParam (ModDestinations::effect ("remnantMix"), ParamIDs::remnantMix);
    return s;
}

effects::Dilation::Settings ParagonX1AudioProcessor::getDilationSettings() const noexcept
{
    effects::Dilation::Settings s;
    s.on = isOn (ParamIDs::dilationOn);
    s.slow = effectParam (ModDestinations::effect ("dilationSlow"), ParamIDs::dilationSlow);
    s.ramp = param (ParamIDs::dilationRamp);
    s.returnMode = juce::roundToInt (param (ParamIDs::dilationReturn));
    s.reach = param (ParamIDs::dilationReach);
    s.tone = effectParam (ModDestinations::effect ("dilationTone"), ParamIDs::dilationTone);
    s.mix = effectParam (ModDestinations::effect ("dilationMix"), ParamIDs::dilationMix);
    return s;
}

effects::BlackHole::Settings ParagonX1AudioProcessor::getBlackHoleSettings() const noexcept
{
    effects::BlackHole::Settings s;
    s.on = isOn (ParamIDs::blackholeOn);
    s.hold = effectParam (ModDestinations::effect ("blackholeHold"), ParamIDs::blackholeHold);
    s.size = param (ParamIDs::blackholeSize);
    s.pull = effectParam (ModDestinations::effect ("blackholePull"), ParamIDs::blackholePull);
    s.tone = effectParam (ModDestinations::effect ("blackholeTone"), ParamIDs::blackholeTone);
    s.width = param (ParamIDs::blackholeWidth);
    s.mix = effectParam (ModDestinations::effect ("blackholeMix"), ParamIDs::blackholeMix);
    return s;
}

effects::LightTrail::Settings ParagonX1AudioProcessor::getLightTrailSettings() const noexcept
{
    effects::LightTrail::Settings s;
    s.on = isOn (ParamIDs::trailOn);
    s.division = juce::jlimit (0, effects::LightTrail::divisionNames.size() - 1, juce::roundToInt (param (ParamIDs::trailDivision)));
    s.length = effectParam (ModDestinations::effect ("trailLength"), ParamIDs::trailLength);
    s.riseSemitones = effectParam (ModDestinations::effect ("trailRise"), ParamIDs::trailRise);
    s.tone = effectParam (ModDestinations::effect ("trailTone"), ParamIDs::trailTone);
    s.spread = param (ParamIDs::trailSpread);
    s.mix = effectParam (ModDestinations::effect ("trailMix"), ParamIDs::trailMix);
    return s;
}

effects::Afterglow::Settings ParagonX1AudioProcessor::getAfterglowSettings() const noexcept
{
    effects::Afterglow::Settings s;
    s.on = isOn (ParamIDs::afterglowOn);
    s.ensemble = effectParam (ModDestinations::effect ("afterglowEnsemble"), ParamIDs::afterglowEnsemble);
    s.tape = effectParam (ModDestinations::effect ("afterglowTape"), ParamIDs::afterglowTape);
    return s;
}

effects::Infernal::Settings ParagonX1AudioProcessor::getInfernalSettings() const noexcept
{
    effects::Infernal::Settings s;
    s.on = isOn (ParamIDs::infernalOn);
    s.drive = effectParam (ModDestinations::effect ("infernalDrive"), ParamIDs::infernalDrive);
    s.tight = param (ParamIDs::infernalTight);
    s.fuzz = param (ParamIDs::infernalFuzz);
    s.crush = param (ParamIDs::infernalCrush);
    s.amp = param (ParamIDs::infernalAmp);
    s.noise = effectParam (ModDestinations::effect ("infernalNoise"), ParamIDs::infernalNoise);
    s.feedback = effectParam (ModDestinations::effect ("infernalFeedback"), ParamIDs::infernalFeedback);
    s.cab = param (ParamIDs::infernalCab);
    s.mix = effectParam (ModDestinations::effect ("infernalMix"), ParamIDs::infernalMix);
    s.levelDb = param (ParamIDs::infernalLevel);
    return s;
}

void ParagonX1AudioProcessor::processChunk (juce::AudioBuffer<float>& buffer, const juce::MidiBuffer& midi, int start, int numSamples)
{
    const auto numChannels = buffer.getNumChannels();
    auto* left = buffer.getWritePointer (0, start);
    // Mono out: render the right side into the scratch end of the buffer's
    // second channel if there is one, else fold it in afterwards.
    float scratchRight[512];
    // THE SENDS (stage 7b): the engine fills each send's mix while its effect is on; silence otherwise.
    const auto sendsReady = rack->sends[0].getNumSamples() >= numSamples;
    // THE INSERT BUSES (stage 7d): which ones an oscillator that's on plays into this block.
    for (auto& bus : rack->buses)
        bus.used = false;
    for (const auto& osc : oscParameters)
        if (osc.values[(size_t) ParamIDs::oscSetting ("On")]->load() > 0.5f)
            if (const auto b = juce::roundToInt (osc.values[(size_t) ParamIDs::oscSetting ("Insert")]->load()); b >= 1 && b <= synth::numInsertBuses)
                rack->buses[(size_t) b - 1].used = true;
    if (sendsReady)
        for (auto& send : rack->sends)
            send.clear (0, numSamples);
    const auto chunkClock = engine.getSampleClock();   // 0.64.0: PROXIMITY's touches are placed from here
    for (int done = 0; done < numSamples; done += (int) std::size (scratchRight))
    {
        const auto n = juce::jmin ((int) std::size (scratchRight), numSamples - done);
        auto* right = numChannels > 1 ? buffer.getWritePointer (1, start + done) : scratchRight;
        if (sendsReady)
        {
            engine.setSendOutputs ({ rack->sends[0].getWritePointer (0, done), rack->sends[1].getWritePointer (0, done) },
                                   { rack->sends[0].getWritePointer (1, done), rack->sends[1].getWritePointer (1, done) });
            // THE INSERT BUSES (stage 7d): only the ones an oscillator plays into.
            std::array<float*, synth::numInsertBuses> busLeft {}, busRight {};
            for (size_t b = 0; b < rack->buses.size(); ++b)
                if (rack->buses[b].used)
                {
                    busLeft[b] = rack->buses[b].buffer.getWritePointer (0, done);
                    busRight[b] = rack->buses[b].buffer.getWritePointer (1, done);
                }
            engine.setInsertOutputs (busLeft, busRight);
        }
        else
        {
            engine.setSendOutputs ({}, {});
            engine.setInsertOutputs ({}, {});
        }
        auto settings = getSynthSettings();
        // The MOD MATRIX: each route with its knob's position now.
        if (const auto* compiled = matrixForAudio.load())
        {
            settings.pitch.shape = &compiled->pitchEnvelope;
            settings.stepSeq.pattern = &compiled->stepPattern;
            for (size_t i = 0; i < settings.oscillators.size(); ++i)
            {
                settings.oscillators[i].travel.shape = &compiled->travelShapes[i];
                settings.oscillators[i].travel.pattern = &compiled->travelPatterns[i];
            }
            for (size_t k = 0; k < settings.arps.size(); ++k)
            {
                settings.arps[k].patterns = &compiled->arpPatterns[k];
                settings.arps[k].randomizer = &compiled->arpRandomizers[k];
            }
            int count = 0;
            for (const auto& c : compiled->routes)
            {
                auto& r = routeBuffer[(size_t) count++];
                r.source = c.source;
                r.target = c.target;
                r.base = c.parameter->getValue();
                r.range = &c.parameter->getNormalisableRange();
                r.amount = c.amount;
                r.percent = c.percent;
                r.lagMs = c.lagMs;
                r.curve = c.curve;
            }
            settings.modulation.routes = count > 0 ? routeBuffer.data() : nullptr;
            settings.modulation.numRoutes = count;
            settings.modulation.envelopeShapes = compiled->envelopes.data();
            settings.modulation.lfoShapes = compiled->lfoShapes.data();
            settings.modulation.usedSources = compiled->usedSources;
            settings.modulation.effectSources = compiled->effectSources;
        }
        settings.modulation.ppq = hostPpq >= 0.0 ? hostPpq + (start + done) / getSampleRate() * settings.modulation.bpm / 60.0 : -1.0;
        engine.setStreamer (sfzStreamerForAudio.load(), isNonRealtime());
        engine.process (left + done, right, n, midi, start + done, settings);
        updateEffectModulation (settings, n);
        {
            // What's sounding, for SIROCCO's page: played notes and answers.
            std::array<float, 96> pitches {};
            bool answer[96] {};
            std::array<std::uint8_t, 128> flags {};
            const auto count = engine.getSoundingNotes (pitches.data(), (int) pitches.size(), answer);
            for (int k = 0; k < count; ++k)
                flags[(size_t) juce::jlimit (0, 127, juce::roundToInt (pitches[(size_t) k]))] |= answer[k] ? 2 : 1;
            for (size_t k = 0; k < flags.size(); ++k)
                soundingNotes[k].store (flags[k], std::memory_order_relaxed);
        }
        if (numChannels == 1)
            for (int i = 0; i < n; ++i)
                left[done + i] = 0.5f * (left[done + i] + scratchRight[i]);
    }

    // THE SENDS' returns, then MOD, MOD 2 and LO-FI (stages 7b, 7c); THE RACK (stage 7a): ECHELON, DOMINION, CONSTRICTOR; then the preset's own level and OUTPUT; then the LIMITER,
    // last, so nothing after it can push a peak past its ceiling (OUTPUT drives into it, as into a mastering
    // limiter); then BYPASS (to silence: there's nothing "clean" to pass through on an instrument).
    const auto block = juce::dsp::AudioBlock<float> (buffer).getSubBlock ((size_t) start, (size_t) numSamples)
                                                            .getSubsetChannelBlock (0, (size_t) juce::jmin (numChannels, 2));
    {
        // PROXIMITY (0.65.0): this piece's touches of playing (notes, arps, the pedal), on their samples.
        std::array<synth::Engine::Touch, synth::Engine::maxTouches> touches;
        const auto count = engine.takeTouches (touches.data(), (int) touches.size());
        for (int k = 0; k < count; ++k)
        {
            const auto offset = (int) juce::jlimit<std::int64_t> (0, numSamples - 1, touches[(size_t) k].clock - chunkClock);
            rack->proximity.addTouch (offset, touches[(size_t) k].note, touches[(size_t) k].velocity, (effects::Proximity::Kind) touches[(size_t) k].kind);
            if (touches[(size_t) k].kind == synth::Engine::Touch::Kind::press)   // COLOSSUS (0.82.0): a boom under each note
            {
                rack->colossus.addNote (offset, touches[(size_t) k].velocity);
                rack->scratch.addNote (offset);   // SCRATCH: where the hits are on the record
            }
            // TALKBACK (1.9.0): the phrases it answers, from the keys (and arps) pressed and let go.
            if (touches[(size_t) k].kind == synth::Engine::Touch::Kind::press || touches[(size_t) k].kind == synth::Engine::Touch::Kind::release)
                rack->talkBack.addNote (offset, touches[(size_t) k].note, touches[(size_t) k].velocity,
                                        touches[(size_t) k].kind == synth::Engine::Touch::Kind::press);
        }
    }
    if (sendsReady)
    {
        // The song position at this piece's start (for the WAH's synced LFO): -1 while it's stopped.
        const auto piecePpq = hostPpq >= 0.0 ? hostPpq + (double) start / getSampleRate() * juce::jmax (1.0, hostBpm.load()) / 60.0 : -1.0;
        processInsertBuses (block, true, piecePpq);
        // INFERNAL (0.59.0): the synth destroyed, before the sends; each send gets what INFERNAL changed in the share
        // the dry sound was sent, so the echoes and the room are of the destroyed sound too.
        if (const auto hell = getInfernalSettings(); (hell.on && hell.mix > 0.0f) || ! rack->infernal.isResting())
        {
            std::array<float, 64> sounding {};
            rack->infernal.setNotes (sounding.data(), engine.getSoundingNotes (sounding.data(), (int) sounding.size()));
            const auto n = juce::jmin (numSamples, rack->infernalBefore.getNumSamples());
            const auto sides = juce::jmin (2, (int) block.getNumChannels());   // (a mono host: one)
            for (int c = 0; c < sides; ++c)
                juce::FloatVectorOperations::copy (rack->infernalBefore.getWritePointer (c), block.getChannelPointer ((size_t) c), n);
            rack->infernal.process (block, hell);
            double before = 0.0;
            for (int c = 0; c < sides; ++c)
                for (int i = 0; i < n; ++i)
                    before += (double) rack->infernalBefore.getSample (c, i) * rack->infernalBefore.getSample (c, i);
            if (before > 1.0e-12)
                for (auto& send : rack->sends)
                {
                    double sent = 0.0;
                    for (int c = 0; c < 2; ++c)
                        for (int i = 0; i < n; ++i)
                            sent += (double) send.getSample (c, i) * send.getSample (c, i);
                    const auto share = (float) juce::jlimit (0.0, 2.0, std::sqrt (sent / before));
                    if (share > 0.0f)
                        for (int c = 0; c < 2; ++c)
                        {
                            auto* out = send.getWritePointer (c);
                            const auto* now = block.getChannelPointer ((size_t) juce::jmin (c, sides - 1));
                            const auto* was = rack->infernalBefore.getReadPointer (juce::jmin (c, sides - 1));
                            for (int i = 0; i < n; ++i)
                                out[i] += share * (now[i] - was[i]);
                        }
                }
        }
        // DOWNPOUR (0.57.0): this piece's rain, from the notes sounding and listening to the synth; SPACE's share into
        // the REVERB's send now, the rain itself added after CRACKLE.
        {
            std::array<float, effects::Downpour::maxNotes> notes {};
            rack->downpour.setNotes (notes.data(), engine.getSoundingNotes (notes.data(), (int) notes.size()));
            const auto rain = getDownpourSettings();
            rack->downpour.render (block, rain);
            if (! rack->downpour.isSilent() && rain.space > 0.0f)
                for (int c = 0; c < 2; ++c)
                    rack->sends[1].addFrom (c, 0, rack->downpour.getOutput (c), juce::jmin (numSamples, rack->downpour.getRenderedSamples()), rain.space);
        }
        // TALKBACK (1.9.0): this piece's drum, answering the phrases heard; SPACE's share into the REVERB's send now,
        // the drum itself added after WOBBLE.
        {
            const auto talk = getTalkBackSettings();
            rack->talkBack.render (numSamples, talk, juce::jmax (20.0, hostBpm.load()), piecePpq);
            if (! rack->talkBack.isSilent() && talk.space > 0.0f)
                for (int c = 0; c < 2; ++c)
                    rack->sends[1].addFrom (c, 0, rack->talkBack.getOutput (c), juce::jmin (numSamples, rack->talkBack.getRenderedSamples()), talk.space);
        }
        processSends (block);
        processModFx (block);   // stage 7c: after the returns, so the echoes and reverb are part of what they shape
        rack->echoes.process (block, getEchoesSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.53.0: the past under the present
        rack->afterglow.process (block, getAfterglowSettings());   // 0.60.0: the ensemble and the tape
        rack->lightTrail.process (block, getLightTrailSettings(), juce::jmax (20.0, hostBpm.load()));   // 0.61.0: each note's trail
        rack->blackHole.process (block, getBlackHoleSettings());   // 0.62.0: the haze
        rack->dilation.process (block, getDilationSettings());     // 0.63.0: time slowing down (the reverb and echoes too)
        rack->remnant.process (block, getRemnantSettings());       // 0.64.0: the layers beneath
        rack->proximity.process (block, getProximitySettings());   // 0.65.0: the sound of playing, up close
        rack->haze.process (block, getHazeSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.66.0: streetlights passing
        rack->spectre.process (block, getSpectreSettings());   // 0.67.0: the ghost behind the sound
        // 0.68.0: the voice beneath, on the lowest note sounding (only worked out while it's on or settling).
        if (const auto deep = getLeviathanSettings(); (deep.on && deep.mix > 0.0f) || ! rack->leviathan.isResting())
        {
            std::array<float, effects::Leviathan::maxNotes> sounding {};
            rack->leviathan.setNotes (sounding.data(), engine.getSoundingNotes (sounding.data(), (int) sounding.size()));
            rack->leviathan.process (block, deep);
        }
        rack->nuclearSpring.process (block, getNuclearSpringSettings());   // 0.69.0: the spring tank
        // 0.74.0: the strings ringing along and the hall opening (the notes only worked out while it's on or settling).
        if (const auto bloom = getBloomSettings(); (bloom.on && bloom.amount >= 0.001f) || ! rack->bloom.isResting())
        {
            std::array<float, effects::Bloom::maxNotes> sounding {};
            rack->bloom.setNotes (sounding.data(), engine.getSoundingNotes (sounding.data(), (int) sounding.size()));
            rack->bloom.process (block, bloom);
        }
        rack->legion.process (block, getLegionSettings());   // 0.76.0: one player to a section
        // 0.77.0: unstable magic, charging then overloading (the notes only worked out while it's on or settling).
        if (const auto charge = getOverchargeSettings(); (charge.on && charge.charge >= 0.001f) || ! rack->overcharge.isResting())
        {
            std::array<float, effects::Overcharge::maxNotes> sounding {};
            rack->overcharge.setNotes (sounding.data(), engine.getSoundingNotes (sounding.data(), (int) sounding.size()));
            rack->overcharge.process (block, charge);
        }
        rack->aftermath.process (block, getAftermathSettings());   // 0.79.0: from under the sky into the bunker
        rack->submerge.process (block, getSubmergeSettings());     // 0.80.0: under the water
        rack->lockstep.process (block, getLockstepSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.81.0: in step
        rack->colossus.process (block, getColossusSettings());   // 0.82.0: enormous
        rack->canyon.process (block, getCanyonSettings(), juce::jmax (20.0, hostBpm.load()));   // 0.84.0: the walls answer
        rack->jackIn.process (block, getJackInSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.85.0: broken into
        rack->sweep.process (block, getSweepSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.87.0: the sweep
        // 0.88.0: the engine revving (the notes only worked out while it's on or settling).
        if (const auto red = getRedlineSettings(); (red.on && red.throttle >= 0.001f) || ! rack->redline.isResting())
        {
            std::array<float, effects::Redline::maxNotes> sounding {};
            rack->redline.setNotes (sounding.data(), engine.getSoundingNotes (sounding.data(), (int) sounding.size()));
            rack->redline.process (block, red, juce::jmax (20.0, hostBpm.load()), piecePpq);
        }
        rack->freezeTag.process (block, getFreezeTagSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.89.0: freeze!
        rack->crossroads.process (block, getCrossroadsSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.90.0: light and dark
        // 0.91.0: the machinery (the notes only worked out while it's on or settling).
        if (const auto gear = getGearworksSettings(); (gear.on && gear.amount >= 0.001f) || ! rack->gearworks.isResting())
        {
            std::array<float, effects::Gearworks::maxNotes> sounding {};
            rack->gearworks.setNotes (sounding.data(), engine.getSoundingNotes (sounding.data(), (int) sounding.size()));
            rack->gearworks.process (block, gear, juce::jmax (20.0, hostBpm.load()), piecePpq);
        }
        else
            rack->gearworks.process (block, gear, juce::jmax (20.0, hostBpm.load()), piecePpq);   // keeps its own clock
        // 0.93.0: the phrase re-filed (while it's on it keeps filing, by the newest notes, even at AMOUNT 0).
        {
            const auto sorting = getSortSettings();
            if (sorting.on)
            {
                std::array<float, effects::Sort::maxNotes> newest {};
                rack->sort.setNotes (newest.data(), engine.getNewestNotes (newest.data(), (int) newest.size()));
            }
            if (sorting.on || ! rack->sort.isResting())
                rack->sort.process (block, sorting, juce::jmax (20.0, hostBpm.load()), piecePpq);
        }
        rack->wobble.process (block, getWobbleSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 0.97.0: the wobble
        rack->talkBack.addTo (block);                          // 1.9.0: the drum's answers
        rack->cartridge.process (block, getCartridgeSettings());   // 1.10.0: the chip's crunch and glitches
        rack->scratch.process (block, getScratchSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // the DJ's cuts
        rack->flip.process (block, getFlipSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);         // the sampler's flips
        rack->closingIn.process (block, getClosingInSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 1.51.0: the hunter
        {
            const auto dusting = getDustSettings();   // 1.63.0: the ash of DUST's crumbling notes
            rack->dust.process (block, { dusting.on, dusting.ash }, engine.getDustAsh());
        }
        rack->sevenSeals.process (block, getSevenSealsSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);   // 1.64.0: the seals
        // 1.67.0: the sidekick's acid line on the notes held (the notes only worked out while it's on or settling).
        if (const auto kick = getSidekickSettings(); (kick.on && kick.amount >= 0.001f) || ! rack->sidekick.isResting())
        {
            std::array<float, effects::Sidekick::maxNotes> held {};
            rack->sidekick.setNotes (held.data(), engine.getHeldNotes (held.data(), (int) held.size()));
            rack->sidekick.process (block, kick, juce::jmax (20.0, hostBpm.load()), piecePpq);
        }
        // 1.71.0: the war drums under the sound.
        if (const auto war = getWarDrumsSettings(); (war.on && war.amount >= 0.001f) || ! rack->warDrums.isResting())
            rack->warDrums.process (block, war, juce::jmax (20.0, hostBpm.load()), piecePpq);
        // 1.73.0: the sound freezing or burning.
        if (const auto iceFire = getIceFireSettings(); (iceFire.on && iceFire.amount >= 0.001f) || ! rack->iceFire.isResting())
            rack->iceFire.process (block, iceFire);
        // 1.74.0: the sound floating and landing.
        if (const auto zeroG = getZeroGSettings(); (zeroG.on && zeroG.amount >= 0.001f) || ! rack->zeroG.isResting())
            rack->zeroG.process (block, zeroG, juce::jmax (20.0, hostBpm.load()), piecePpq);
        // 1.75.0: the sound jumping into a new sleeve at each turn.
        if (const auto resleeve = getResleeveSettings(); (resleeve.on && resleeve.amount >= 0.001f) || ! rack->resleeve.isResting())
            rack->resleeve.process (block, resleeve, juce::jmax (20.0, hostBpm.load()), piecePpq);
        rack->crackle.process (block, getCrackleSettings());   // 0.56.0: a counter's clicks
        rack->downpour.addTo (block);                          // 0.57.0: the rain
        // 1.7.0: the trance gate, last, so the reverb, echoes and signature effects are chopped with the sound.
        rack->tranceGate.process (block, getTranceGateSettings(), juce::jmax (20.0, hostBpm.load()), piecePpq);
    }
    processRack (block);
    outputGain.setTargetValue (juce::Decibels::decibelsToGain (param (ParamIDs::outputGain) + param (ParamIDs::patchLevel)));
    // The expression swell (0.49.0): controller 11 sets the volume (squared, so it swells evenly to the ear), unless
    // the preset routes EXPRESSION itself or sends it to the mod wheel, or (0.52.0) SETTINGS' EXPR WHEEL CONTROLS
    // VOLUME is off; then it's left at full.
    {
        const auto* compiled = matrixForAudio.load();
        const auto routed = (compiled != nullptr && (compiled->usedSources & (1u << (int) synth::mod::Source::expression)) != 0)
                         || isOn (ParamIDs::mwExpression) || ! isOn (ParamIDs::exprVolume);   // 0.52.0: or switched off in SETTINGS
        expressionGain.setTargetValue (routed ? 1.0f : expressionTarget * expressionTarget);
    }
    for (int i = 0; i < numSamples; ++i)
    {
        const auto gain = outputGain.getNextValue() * expressionGain.getNextValue();
        for (int channel = 0; channel < juce::jmin (numChannels, 2); ++channel)
            buffer.getWritePointer (channel, start)[i] *= gain;
    }
    if (rack->compSidechain.getNumSamples() >= numSamples)
        rack->limiter.process (block, getLimiterSettings());
    bypassAmount.setTargetValue (isOn (ParamIDs::bypass) ? 1.0f : 0.0f);
    if (bypassAmount.isSmoothing() || bypassAmount.getTargetValue() > 0.5f)
        for (int i = 0; i < numSamples; ++i)
        {
            const auto gain = 1.0f - bypassAmount.getNextValue();
            for (int channel = 0; channel < juce::jmin (numChannels, 2); ++channel)
                buffer.getWritePointer (channel, start)[i] *= gain;
        }
    for (int channel = 2; channel < numChannels; ++channel)
        buffer.clear (channel, start, numSamples);

    for (int channel = 0; channel < juce::jmin (numChannels, 2); ++channel)
        outputMeter.pushSamples (buffer.getReadPointer (channel, start), numSamples);
}

//==============================================================================
void ParagonX1AudioProcessor::timerCallback()
{
    finishMidiLearn();
    installSfzLoads();
    updateWavetables();
    updateLatency();
    rack->eqMatch.update (rack->eqInputTap);   // EQ Match listens with its window closed too
    recordCheckpointIfReady();
}

//==============================================================================
void ParagonX1AudioProcessor::updateWavetables()
{
    const auto now = juce::Time::getMillisecondCounterHiRes();
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
    {
        const auto isFreeform = juce::roundToInt (param (ParamIDs::osc (i, "Wave").toRawUTF8())) == (int) synth::OscWave::freeform;
        auto wanted = isFreeform ? freeformTables[(size_t) i] : loadedTables[(size_t) i];
        auto factory = -1;
        if (wanted == nullptr && ! isFreeform)
        {
            // The factory table TABLE names: built the first time an oscillator
            // plays it as a WAVETABLE, and kept while it's chosen.
            const auto index = juce::jlimit (0, synth::factoryTables::names.size() - 1,
                                             juce::roundToInt (param (ParamIDs::osc (i, "Table").toRawUTF8())));
            const auto isWavetable = juce::roundToInt (param (ParamIDs::osc (i, "Wave").toRawUTF8())) == (int) synth::OscWave::wavetable;
            if (isWavetable || playingFactoryTable[(size_t) i] == index)
            {
                wanted = isWavetable ? synth::factoryTables::get (index) : playingTables[(size_t) i];
                factory = index;
            }
        }
        if (wanted != playingTables[(size_t) i])
        {
            if (playingTables[(size_t) i] != nullptr)
                retiredTables.emplace_back (playingTables[(size_t) i], now);
            playingTables[(size_t) i] = wanted;
            tablesForAudio[(size_t) i] = wanted.get();
        }
        playingFactoryTable[(size_t) i] = factory;
    }
    updateSpectra();
    std::erase_if (retiredTables, [now] (const auto& retired) { return now - retired.second > retiredTableMs; });
    // (0.82.1) Not while a note still reads it: a looped note can be held for ever (it crashed the audio thread on Windows).
    std::erase_if (retiredSfz, [this, now] (const auto& retired) { return now > retired.second && ! engine.isSfzInUse (*retired.first); });
    std::erase_if (retiredMatrices, [now] (const auto& retired) { return now - retired.second > retiredTableMs; });
    std::erase_if (retiredReferences, [now] (const auto& retired) { return now - retired.second > retiredTableMs; });
}

void ParagonX1AudioProcessor::updateEffectModulation (const synth::Settings& settings, int numSamples) noexcept
{
    // The effects' amounts the matrix moves (0.25.0): each knob's position plus its routes, from the whole synth's
    // sources as they are now, smoothed (30 ms, or the route's LAG if longer) so a macro or LFO sweeps without steps.
    const auto* compiled = matrixForAudio.load();
    std::array<float, ModDestinations::numEffects> target;
    std::array<float, ModDestinations::numEffects> lagMs {};
    target.fill (std::numeric_limits<float>::quiet_NaN());
    if (compiled != nullptr)
        for (const auto& r : compiled->effectRoutes)
        {
            const auto value = engine.wholeSynthValue (r.source, settings);
            if (std::isnan (value))
                continue;   // an LFO or envelope set to VOICE: a note's, not the whole synth's
            auto& position = target[(size_t) r.effect];
            if (std::isnan (position))
                position = r.parameter->getValue();
            position = synth::mod::combine (position, r.amount * synth::mod::bend (value, r.curve), r.percent);
            lagMs[(size_t) r.effect] = juce::jmax (lagMs[(size_t) r.effect], r.lagMs);
        }
    for (int k = 0; k < ModDestinations::numEffects; ++k)
    {
        auto& smoothed = effectSmoothed[(size_t) k];
        const auto was = effectPositions[(size_t) k].load (std::memory_order_relaxed);
        if (std::isnan (target[(size_t) k]))
        {
            effectPositions[(size_t) k].store (std::numeric_limits<float>::quiet_NaN(), std::memory_order_relaxed);
            continue;
        }
        const auto goal = juce::jlimit (0.0f, 1.0f, target[(size_t) k]);
        if (std::isnan (was))
            smoothed = goal;   // just routed (or a preset loaded): straight there
        else
        {
            const auto seconds = juce::jmax (0.03f, lagMs[(size_t) k] * 0.001f);
            smoothed += (goal - smoothed) * (1.0f - std::exp (-(float) numSamples / (seconds * (float) getSampleRate())));
        }
        effectPositions[(size_t) k].store (smoothed, std::memory_order_relaxed);
    }
}

float ParagonX1AudioProcessor::effectParam (int effect, const char* id) const
{
    const auto position = effectPositions[(size_t) effect].load (std::memory_order_relaxed);
    if (std::isnan (position))
        return param (id);
    // The parameter's own range, read where it lives (0.68.0: getParameterRange copied it, and a range carries
    // small functions whose copy could ask for memory on the audio thread).
    if (const auto* slot = findParam (id); slot != nullptr && slot->parameter != nullptr)
        return slot->parameter->getNormalisableRange().convertFrom0to1 (position);
    return parameters.getParameterRange (id).convertFrom0to1 (position);
}

void ParagonX1AudioProcessor::compileMatrix()
{
    // The routes the audio thread can play: on, with a source, to a knob this version knows;
    // sorted by destination (so routes to one knob add up), otherwise in order.
    auto compiled = std::make_shared<CompiledMatrix>();
    for (const auto& r : matrix.routes)
    {
        const auto source = synth::mod::sourceFromId (r.source);
        const auto* destination = ModDestinations::find (r.destination);
        auto* parameter = destination != nullptr ? parameters.getParameter (destination->parameterId) : nullptr;
        if (! r.on || source == synth::mod::Source::none || parameter == nullptr || juce::exactlyEqual (r.amount, 0.0f))
            continue;
        if (destination->effect >= 0)
        {
            // An effect follows the whole synth: a source only a note has can't move it. (An LFO or envelope can,
            // unless it's set to VOICE: that's checked as it plays, Engine::wholeSynthValue.)
            if (ModDestinations::isNoteOnly (source))
                continue;
            compiled->effectRoutes.push_back ({ source, destination->effect, parameter, r.amount, r.lagMs, r.curve, r.percent });
            compiled->effectSources |= 1u << (int) source;
            compiled->usedSources |= 1u << (int) source;
            continue;
        }
        compiled->routes.push_back ({ source, destination->target, parameter, r.amount, r.lagMs, r.curve, r.percent });
        compiled->usedSources |= 1u << (int) source;
        if ((int) compiled->routes.size() == synth::mod::maxRoutes)
            break;
    }
    for (int k = 0; k < synth::mod::numEnvelopes; ++k)
        compiled->envelopes[(size_t) k] = matrix.envelopes[(size_t) k].toShape();
    for (int k = 0; k < synth::mod::numLfoShapes; ++k)
        compiled->lfoShapes[(size_t) k] = matrix.lfoShapes[(size_t) k].toShape();
    compiled->pitchEnvelope = matrix.pitchEnvelope.toShape();
    compiled->stepPattern = matrix.stepPattern;
    for (size_t i = 0; i < matrix.travel.size(); ++i)
    {
        compiled->travelShapes[i] = matrix.travel[i].envelope.toShape();
        compiled->travelPatterns[i] = matrix.travel[i].pattern;
    }
    std::copy (matrix.arps.begin(), matrix.arps.end(), compiled->arpPatterns.begin());
    compiled->arpRandomizers = matrix.arpRandomizers;
    std::stable_sort (compiled->effectRoutes.begin(), compiled->effectRoutes.end(),
                      [] (const EffectRoute& a, const EffectRoute& b) { return a.effect < b.effect; });
    std::stable_sort (compiled->routes.begin(), compiled->routes.end(), [] (const CompiledRoute& a, const CompiledRoute& b)
    {
        return std::pair ((int) a.target.field, a.target.index) < std::pair ((int) b.target.field, b.target.index);
    });
    if (compiledMatrix != nullptr)
        retiredMatrices.emplace_back (compiledMatrix, juce::Time::getMillisecondCounterHiRes());
    compiledMatrix = compiled;   // always (the PITCH envelope and the STEP SEQUENCER play without routes)
    matrixForAudio = compiledMatrix.get();
}

void ParagonX1AudioProcessor::setModMatrix (const ModMatrix& newMatrix)
{
    if (matrix == newMatrix)
        return;
    matrix = newMatrix;
    if ((int) matrix.routes.size() > synth::mod::maxRoutes)
        matrix.routes.resize ((size_t) synth::mod::maxRoutes);
    compileMatrix();
    markModified();
}

int ParagonX1AudioProcessor::getNumPlayingRoutes() const noexcept
{
    const auto* compiled = matrixForAudio.load();
    return compiled != nullptr ? (int) compiled->routes.size() : 0;
}

void ParagonX1AudioProcessor::updateSpectra()
{
    // Put finished builds in place first, then ask for any that are out of date.
    installSpectralResults();
    const auto now = juce::Time::getMillisecondCounterHiRes();
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
    {
        const auto value = [this, i] (const char* what) { return param (ParamIDs::osc (i, what).toRawUTF8()); };
        SpectralKey key;
        key.edit = spectra[(size_t) i];
        key.sweep = value ("FftSweep");
        key.flip = value ("FftFlip") > 0.5f;
        key.vStrength = value ("FftVStrength");
        key.wave = juce::roundToInt (value ("Wave"));
        const auto edited = ! key.edit.isFlat() || key.vStrength > 0.0f;
        const auto isTable = key.wave == (int) synth::OscWave::wavetable || key.wave == (int) synth::OscWave::freeform;
        if (key.wave == (int) synth::OscWave::pulse)
            key.pulseWidth = juce::jlimit (0.01f, 0.99f, value ("Width"));
        const auto& table = playingTables[(size_t) i];
        if (isTable)
            key.samples = table != nullptr ? table->getSource().samples.get() : nullptr;

        if (! edited || (isTable && table == nullptr))
        {
            // Unedited: back to the plain wave.
            spectralKeys[(size_t) i].reset();
            for (auto* list : { &spectralTables, &spectralPulseTables })
                if ((*list)[(size_t) i] != nullptr)
                    retiredTables.emplace_back (std::exchange ((*list)[(size_t) i], nullptr), now);
            spectralForAudio[(size_t) i] = nullptr;
            spectralPulseForAudio[(size_t) i] = nullptr;
            continue;
        }
        if (spectralKeys[(size_t) i].has_value() && *spectralKeys[(size_t) i] == key)
            continue;   // built, or being built
        spectralKeys[(size_t) i] = key;
        SpectralBuilder::Job job;
        job.osc = i;
        job.key = key;
        job.source = isTable ? table->getSource() : synth::spectrum::basicWave ((synth::OscWave) key.wave, key.pulseWidth);
        // Basic waves keep their own level, as their plain tables do; a drawing as its NORMALIZE says.
        job.normalise = key.wave == (int) synth::OscWave::wavetable || (key.wave == (int) synth::OscWave::freeform && drawings[(size_t) i].normalise);
        spectralBuilder->submit (std::move (job));
    }
}

void ParagonX1AudioProcessor::installSpectralResults()
{
    const auto now = juce::Time::getMillisecondCounterHiRes();
    for (auto& result : spectralBuilder->collect())
    {
        const auto i = (size_t) result.osc;
        if (! spectralKeys[i].has_value() || ! (*spectralKeys[i] == result.key))
            continue;   // out of date already
        for (auto* list : { &spectralTables, &spectralPulseTables })
            if ((*list)[i] != nullptr)
                retiredTables.emplace_back ((*list)[i], now);
        spectralTables[i] = result.table;
        spectralPulseTables[i] = result.pulse;
        spectralForAudio[i] = result.table.get();
        spectralPulseForAudio[i] = result.pulse.get();
    }
}

void ParagonX1AudioProcessor::finishTableBuilds()
{
    updateWavetables();
    while (! spectralBuilder->isIdle())
        juce::Thread::sleep (2);
    updateWavetables();
}

void ParagonX1AudioProcessor::buildFreeform (int osc)
{
    // A one-frame table from the drawing (about a millisecond: built here, not in the background).
    const auto& drawing = drawings[(size_t) osc];
    freeformTables[(size_t) osc] = synth::Wavetable::build (drawing.source(), nullptr, drawing.normalise);
}

void ParagonX1AudioProcessor::setDrawing (int osc, const synth::FreeformDrawing& drawing)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    if (drawings[(size_t) osc] == drawing)
        return;
    drawings[(size_t) osc] = drawing;
    buildFreeform (osc);
    markModified();
    updateWavetables();
}

void ParagonX1AudioProcessor::setSpectrum (int osc, const synth::SpectrumEdit& edit)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    if (spectra[(size_t) osc] == edit)
        return;
    spectra[(size_t) osc] = edit;
    markModified();
    updateSpectra();
}

synth::WavetableSource ParagonX1AudioProcessor::getPlainSource (int osc)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    const auto wave = (synth::OscWave) juce::roundToInt (param (ParamIDs::osc (osc, "Wave").toRawUTF8()));
    if (wave == synth::OscWave::wavetable || wave == synth::OscWave::freeform)
    {
        const auto table = getWavetable (osc);
        return table != nullptr ? table->getSource() : synth::WavetableSource {};
    }
    return synth::spectrum::basicWave (wave, param (ParamIDs::osc (osc, "Width").toRawUTF8()));
}

std::shared_ptr<const synth::Wavetable> ParagonX1AudioProcessor::tableFor (const synth::WavetableSource& source)
{
    for (const auto* list : { &loadedTables, &playingTables })
        for (const auto& table : *list)
            if (table != nullptr && table->getSource() == source)
                return table;
    for (const auto& [table, when] : retiredTables)
        if (table->getSource() == source)
            return table;
    return synth::Wavetable::build (source);
}

std::shared_ptr<const synth::Wavetable> ParagonX1AudioProcessor::getWavetable (int osc)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    if (juce::roundToInt (param (ParamIDs::osc (osc, "Wave").toRawUTF8())) == (int) synth::OscWave::freeform)
        return freeformTables[(size_t) osc];
    if (loadedTables[(size_t) osc] != nullptr)
        return loadedTables[(size_t) osc];
    return synth::factoryTables::get (juce::roundToInt (param (ParamIDs::osc (osc, "Table").toRawUTF8())));
}

bool ParagonX1AudioProcessor::loadWavetableFile (int osc, const juce::File& file, const synth::wavetableFiles::CutOptions& options)
{
    auto table = synth::Wavetable::build (synth::wavetableFiles::load (file, options));
    if (table == nullptr)
        return false;
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    loadedTables[(size_t) osc] = std::move (table);
    wavetableRefs[(size_t) osc] = {};   // a file of the user's own choosing: carried in the preset
    wavetableMissing[(size_t) osc] = false;
    if (auto* wave = parameters.getParameter (ParamIDs::osc (osc, "Wave")))
        wave->setValueNotifyingHost (wave->convertTo0to1 ((float) synth::OscWave::wavetable));
    markModified();
    updateWavetables();
    requestCheckpoint();
    return true;
}

juce::File ParagonX1AudioProcessor::resolveWavetableRef (const juce::String& ref) const
{
    if (ref.startsWith ("{wt:"))
    {
        const auto folder = ref.fromFirstOccurrenceOf ("{wt:", false, false).upToFirstOccurrenceOf ("}", false, false);
        const auto inside = ref.fromFirstOccurrenceOf ("}", false, false).trimCharactersAtStart ("/\\");
        if (folder.isEmpty() || inside.isEmpty() || inside.contains ("..") || folder.contains ("..") || folder.containsAnyOf ("/\\"))
            return {};
        return getLibrariesFolder().getChildFile (folder).getChildFile (inside);
    }
    return juce::File::isAbsolutePath (ref) ? juce::File (ref) : juce::File();
}

void ParagonX1AudioProcessor::applyWavetableRef (int osc, const juce::String& ref)
{
    const auto o = (size_t) osc;
    wavetableRefs[o] = ref;
    wavetableMissing[o] = false;
    if (ref.isEmpty())
        return;
    if (packTables[o].first == ref && packTables[o].second != nullptr)
    {
        loadedTables[o] = packTables[o].second;
        return;
    }
    const auto file = resolveWavetableRef (ref);
    auto table = file.existsAsFile() ? synth::Wavetable::build (synth::wavetableFiles::load (file, {})) : nullptr;
    if (table == nullptr)
    {
        wavetableMissing[o] = true;   // the TABLE parameter's factory table plays instead
        loadedTables[o] = nullptr;
        return;
    }
    packTables[o] = { ref, table };
    loadedTables[o] = std::move (table);
}

bool ParagonX1AudioProcessor::retryWavetableRef (int osc)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    if (! wavetableMissing[(size_t) osc])
        return loadedTables[(size_t) osc] != nullptr;
    applyWavetableRef (osc, wavetableRefs[(size_t) osc]);
    updateWavetables();
    if (wavetableMissing[(size_t) osc])
        return false;
    requestCheckpoint();
    return true;
}

void ParagonX1AudioProcessor::chooseFactoryWavetable (int osc, int index)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    loadedTables[(size_t) osc] = nullptr;
    wavetableRefs[(size_t) osc] = {};
    wavetableMissing[(size_t) osc] = false;
    for (const auto& [what, value] : { std::pair { "Table", (float) index }, std::pair { "Wave", (float) synth::OscWave::wavetable } })
        if (auto* parameter = parameters.getParameter (ParamIDs::osc (osc, what)))
            parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    markModified();
    updateWavetables();
    requestCheckpoint();
}

//==============================================================================
// MIMIC (0.44.0).
void ParagonX1AudioProcessor::applyMimic (const Rig& rig)
{
    currentRig = { rig.name, {}, {} };
    applyRig (rig);
    rigModified = true;   // new, not saved anywhere yet
    requestCheckpoint();
    rigBroadcaster.sendChangeMessage();
}

bool ParagonX1AudioProcessor::setMimicReference (const juce::File& file)
{
    juce::AudioFormatManager formats;
    formats.registerBasicFormats();
    std::unique_ptr<juce::AudioFormatReader> reader (formats.createReaderFor (file));
    if (reader == nullptr || reader->sampleRate <= 0.0 || reader->lengthInSamples <= 0)
        return false;
    const auto length = (int) juce::jmin (reader->lengthInSamples, (juce::int64) (synth::mimic::maxSeconds * reader->sampleRate));
    juce::AudioBuffer<float> audio ((int) juce::jlimit (1u, 2u, reader->numChannels), length);
    reader->read (&audio, 0, length, 0, true, audio.getNumChannels() > 1);
    return setMimicReference (audio, reader->sampleRate);
}

bool ParagonX1AudioProcessor::setMimicReference (const juce::AudioBuffer<float>& audio, double sampleRate)
{
    if (audio.getNumSamples() == 0 || sampleRate <= 0.0)
        return false;
    // At the host's rate (or 48 kHz before it's playing), stereo.
    const auto hostRate = getSampleRate() > 0.0 ? getSampleRate() : 48000.0;
    const auto ratio = sampleRate / hostRate;
    const auto length = (int) std::floor (audio.getNumSamples() / ratio);
    auto resampled = std::make_shared<juce::AudioBuffer<float>> (2, juce::jmax (1, length));
    for (int c = 0; c < 2; ++c)
    {
        const auto* from = audio.getReadPointer (juce::jmin (c, audio.getNumChannels() - 1));
        if (juce::approximatelyEqual (ratio, 1.0))
            resampled->copyFrom (c, 0, from, length);
        else
        {
            juce::LagrangeInterpolator interpolator;
            interpolator.process (ratio, from, resampled->getWritePointer (c), length, audio.getNumSamples(), 0);
        }
    }
    stopMimicReference();
    if (mimicReference != nullptr)
        retiredReferences.emplace_back (mimicReference, juce::Time::getMillisecondCounterHiRes());
    mimicReference = std::move (resampled);
    referenceForAudio = mimicReference.get();
    return true;
}

void ParagonX1AudioProcessor::playMimicReference() noexcept
{
    if (referenceForAudio.load() != nullptr)
        referencePosition = 0;
}

double ParagonX1AudioProcessor::getMimicReferenceSeconds() const noexcept
{
    const auto hostRate = getSampleRate() > 0.0 ? getSampleRate() : 48000.0;
    return mimicReference != nullptr ? mimicReference->getNumSamples() / hostRate : 0.0;
}

void ParagonX1AudioProcessor::parameterGestureChanged (int, bool gestureIsStarting)
{
    if (gestureIsStarting)
    {
        ++activeGestures;
    }
    else
    {
        // Never below zero, even if a host sends an unmatched "end".
        auto active = activeGestures.load();
        while (active > 0 && ! activeGestures.compare_exchange_weak (active, active - 1)) {}
        requestCheckpoint();
    }
}

ParagonX1AudioProcessor::Snapshot ParagonX1AudioProcessor::takeSnapshot() const
{
    return { captureRig(), currentRig, rigModified.load() };
}

void ParagonX1AudioProcessor::recordCheckpointIfReady()
{
    // Wait until the edit is really finished: no knob still held.
    if (! checkpointWanted.load() || activeGestures.load() > 0)
        return;

    checkpointWanted = false;
    history.record (takeSnapshot());
}

void ParagonX1AudioProcessor::restoreSnapshot (const Snapshot& snapshot)
{
    applyRig (snapshot.rig);
    currentRig = snapshot.current;
    rigModified = snapshot.modified;
    rigBroadcaster.sendChangeMessage();
}

void ParagonX1AudioProcessor::undo()
{
    // Record anything not yet recorded first, so undo takes back the latest edit rather than the one before it.
    recordCheckpointIfReady();
    if (const auto snapshot = history.undo())
        restoreSnapshot (*snapshot);
}

void ParagonX1AudioProcessor::redo()
{
    recordCheckpointIfReady();
    if (const auto snapshot = history.redo())
        restoreSnapshot (*snapshot);
}

//==============================================================================
void ParagonX1AudioProcessor::markModified() noexcept
{
    if (! applyingRig.load())
        rigModified = true;
}

void ParagonX1AudioProcessor::parameterChanged (const juce::String&, float)
{
    // Can be called on the audio thread (automation), so only touch the atomic.
    markModified();
}

//==============================================================================
// SFZ (0.71.0)
juce::File ParagonX1AudioProcessor::sfzLibrariesFile() const
{
    return rigLibrary->getFolder().getChildFile ("SFZ Libraries.xml");
}

juce::String ParagonX1AudioProcessor::sfzRefFor (const juce::File& file) const
{
    // "{sfz:<its folder's name>}/<file>|<where it was>": the path first, else found again through the remembered
    // folders (on another computer, or after the library moved to another drive).
    return "{sfz:" + file.getParentDirectory().getFileName() + "}/" + file.getFileName() + "|" + file.getFullPathName();
}

juce::File ParagonX1AudioProcessor::resolveSfz (const juce::String& ref) const
{
    if (ref.isEmpty())
        return {};
    const auto path = ref.containsChar ('|') ? ref.fromLastOccurrenceOf ("|", false, false) : ref;
    if (juce::File::isAbsolutePath (path) && juce::File (path).existsAsFile())
        return juce::File (path);
    const auto named = ref.upToLastOccurrenceOf ("|", false, false);
    if (! named.startsWith ("{sfz:"))
        return {};
    const auto folderName = named.fromFirstOccurrenceOf ("{sfz:", false, false).upToFirstOccurrenceOf ("}", false, false);
    const auto fileName = named.fromFirstOccurrenceOf ("}/", false, false);
    // A library PR7-K downloaded (GET THE PIANO), in the presets folder.
    if (const auto downloaded = getLibrariesFolder().getChildFile (folderName).getChildFile (fileName); downloaded.existsAsFile())
        return downloaded;
    if (const auto xml = juce::XmlDocument::parse (sfzLibrariesFile()))
        for (const auto* element : xml->getChildIterator())
        {
            const juce::File folder (element->getStringAttribute ("path"));
            if (folder.getFileName() == folderName && folder.getChildFile (fileName).existsAsFile())
                return folder.getChildFile (fileName);
        }
    return {};
}

juce::String ParagonX1AudioProcessor::getSfzName (int osc) const
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    // (1.78.0) A section: its parts' names, low to high.
    if (libraries::isSectionRef (sfzRefs[(size_t) osc]))
    {
        juce::StringArray names;
        for (const auto& part : libraries::sectionParts (sfzRefs[(size_t) osc]))
            names.add (part.ref.fromLastOccurrenceOf ("/", false, false).upToLastOccurrenceOf (".", false, false));
        const auto* library = libraries::libraryFor (sfzRefs[(size_t) osc]);
        return names.joinIntoString (" + ") + (library != nullptr ? " (" + library->name + ")" : juce::String());
    }
    // A library PR7-K knows by its own name (not its file's).
    if (const auto* library = libraries::libraryFor (sfzRefs[(size_t) osc]))
    {
        // The piano is one instrument; an orchestra names which of its instruments too.
        if (sfzRefs[(size_t) osc].upToLastOccurrenceOf ("|", false, false) == libraries::refFor (*library) && library == &libraries::salamanderGrand())
            return library->name;
        const auto named = sfzRefs[(size_t) osc].upToLastOccurrenceOf ("|", false, false);
        return named.fromLastOccurrenceOf ("/", false, false).upToLastOccurrenceOf (".", false, false) + " (" + library->name + ")";
    }
    if (const auto& instrument = sfzInstruments[(size_t) osc]; instrument != nullptr && sfzStates[(size_t) osc] == SfzState::loaded)
        return instrument->name;
    const auto named = sfzRefs[(size_t) osc].upToLastOccurrenceOf ("|", false, false);
    return named.fromLastOccurrenceOf ("/", false, false).upToLastOccurrenceOf (".", false, false);
}

void ParagonX1AudioProcessor::loadSfz (int osc, const juce::File& file)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    // Its folder remembered, so presets naming it find it.
    {
        auto xml = juce::XmlDocument::parse (sfzLibrariesFile());
        if (xml == nullptr || ! xml->hasTagName ("SfzLibraries"))
            xml = std::make_unique<juce::XmlElement> ("SfzLibraries");
        const auto folder = file.getParentDirectory().getFullPathName();
        auto known = false;
        for (const auto* element : xml->getChildIterator())
            known = known || element->getStringAttribute ("path") == folder;
        if (! known)
        {
            xml->createNewChildElement ("Folder")->setAttribute ("path", folder);
            xml->writeTo (sfzLibrariesFile());
        }
    }
    startSfzLoad (osc, sfzRefFor (file));
    if (auto* wave = parameters.getParameter (ParamIDs::osc (osc, "Wave")))
        wave->setValueNotifyingHost (wave->convertTo0to1 ((float) synth::OscWave::sfz));
    markModified();
    requestCheckpoint();
}

void ParagonX1AudioProcessor::clearSfz (int osc)
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    startSfzLoad (osc, {});
    markModified();
    requestCheckpoint();
}

void ParagonX1AudioProcessor::startSfzLoad (int osc, const juce::String& ref)
{
    const auto index = (size_t) osc;
    sfzRefs[index] = ref;
    const auto generation = ++sfzGeneration[index];   // an older load still running is dropped when it ends
    if (sfzJobCancel[index] != nullptr)
        sfzJobCancel[index]->store (true);            // (0.89.2) ...and told to stop now
    sfzJobCancel[index] = std::make_shared<std::atomic<bool>> (false);
    sfzProblems[index] = {};
    const auto hold = sfzHoldWanted (osc);
    sfzHoldLoaded[index] = hold;
    if (ref.isEmpty())
    {
        sfzStates[index] = SfzState::none;
        setSfzInstrument (osc, nullptr);
        return;
    }
    // (1.78.0) A SECTION: every part's file, each on its own keys.
    std::vector<synth::sfz::SectionPart> sectionFiles;
    for (const auto& part : libraries::sectionParts (ref))
    {
        const auto partFile = resolveSfz (part.ref);
        if (! partFile.existsAsFile())
        {
            sfzStates[index] = SfzState::failed;
            sfzProblems[index] = "Not found: " + part.ref.fromLastOccurrenceOf ("/", false, false) + " (" + getSfzName (osc) + ")";
            setSfzInstrument (osc, nullptr);
            return;
        }
        sectionFiles.push_back ({ partFile, part.low, part.high });
    }
    const auto isSection = libraries::isSectionRef (ref);
    const auto file = isSection ? (sectionFiles.empty() ? juce::File() : sectionFiles.front().file) : resolveSfz (ref);
    if (! file.existsAsFile())
    {
        sfzStates[index] = SfzState::failed;
        sfzProblems[index] = "Not found: " + getSfzName (osc) + " (load it once from its folder)";
        setSfzInstrument (osc, nullptr);
        return;
    }
    sfzStates[index] = SfzState::loading;
    sfzProgress[index]->store (0.0f);
    ++sfzLoadsRunning;
    sfzPool->addJob ([this, osc, generation, file, hold, sectionFiles, progress = sfzProgress[index], cancel = sfzCancel, stop = sfzJobCancel[index]]
    {
        if (cancel->load())
            return;
        const auto report = [progress] (float p) { progress->store (p); };
        auto instrument = stop->load() ? nullptr
                        : ! sectionFiles.empty() ? synth::sfz::loadSection (sectionFiles, report, stop.get(), hold)
                                                 : synth::sfz::load (file, report, stop.get(), hold);
        if (cancel->load())
            return;
        SfzLoaded loaded { osc, generation, stop->load() ? nullptr : instrument, {} };   // (a stopped one is dropped: an older generation)
        if (instrument == nullptr)
            loaded.problem = "Couldn't read " + file.getFileName() + " (none of the samples it names could be played)";
        const std::scoped_lock lock (sfzLoadedLock);
        sfzLoaded.push_back (std::move (loaded));
    });
}

void ParagonX1AudioProcessor::startLibraryDownload (const libraries::Library& library, const juce::String& url)
{
    libraryDownload.start (library, getLibrariesFolder(), url);
    libraryStateSeen = libraryDownload.getState();
    rigBroadcaster.sendChangeMessage();
}

const libraries::Library* ParagonX1AudioProcessor::missingLibrary (int osc) const
{
    osc = juce::jlimit (0, ParamIDs::numOscillators - 1, osc);
    if (sfzStates[(size_t) osc] != SfzState::failed)
        return nullptr;
    return libraries::libraryFor (sfzRefs[(size_t) osc]);
}

bool ParagonX1AudioProcessor::sfzHoldWanted (int osc) const noexcept
{
    static const auto ids = []
    {
        std::array<juce::String, ParamIDs::numOscillators> names;
        for (int i = 0; i < ParamIDs::numOscillators; ++i)
            names[(size_t) i] = ParamIDs::osc (i, "SfzHold");
        return names;
    }();
    const auto* slot = findParam (ids[(size_t) juce::jlimit (0, ParamIDs::numOscillators - 1, osc)].toRawUTF8());
    return slot != nullptr && slot->value != nullptr && slot->value->load() > 0.5f;
}

void ParagonX1AudioProcessor::lookForLibraries (bool everyLibrary)
{
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (sfzStates[(size_t) i] == SfzState::failed && sfzRefs[(size_t) i].isNotEmpty())
            if (const auto* library = libraries::libraryFor (sfzRefs[(size_t) i]); library != nullptr && (everyLibrary || library->personal))
            {
                if (everyLibrary)
                    incompleteLibraries.erase (library->folder);   // asked by hand: try it whole again
                if (isLibraryInstalled (*library))
                    startSfzLoad (i, sfzRefs[(size_t) i]);
            }
}

void ParagonX1AudioProcessor::installSfzLoads()
{
    // SFZ HOLD (1.6.0) switched: the oscillator's instrument read again with it (or without).
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (sfzRefs[(size_t) i].isNotEmpty() && sfzStates[(size_t) i] != SfzState::failed && sfzHoldWanted (i) != sfzHoldLoaded[(size_t) i])
            startSfzLoad (i, sfzRefs[(size_t) i]);
    // (1.12.0) A personal library (Starwave) put in the Libraries folder by hand: every 2 s, the oscillators waiting for
    // one look again once its folder is there (`lookForLibraries` at once, from the menu).
    if (const auto now = juce::Time::getMillisecondCounter(); now - personalLookedAt > 2000)
    {
        personalLookedAt = now;
        lookForLibraries (false);
    }
    // A library just downloaded: the oscillators that couldn't find it load it now.
    if (const auto state = libraryDownload.getState(); state != libraryStateSeen)
    {
        libraryStateSeen = state;
        if (state == libraries::Download::State::done)
            incompleteLibraries.erase (libraryDownload.getLibrary().folder);   // (0.89.2) fetched again: whole
        if (state == libraries::Download::State::done)
            for (int i = 0; i < ParamIDs::numOscillators; ++i)
                if (sfzStates[(size_t) i] == SfzState::failed && sfzRefs[(size_t) i].isNotEmpty())
                    startSfzLoad (i, sfzRefs[(size_t) i]);
        // A factory preset with a sampled version, playing its fallback and not edited, becomes the sampled one.
        if (state == libraries::Download::State::done && ! rigModified.load())
            if (const auto* entry = findCurrentRigEntry(); entry != nullptr && entry->isFactory && entry->rig.sampled != nullptr)
            {
                const auto copy = *entry;
                loadRig (copy);
            }
        rigBroadcaster.sendChangeMessage();
    }
    std::vector<SfzLoaded> done;
    {
        const std::scoped_lock lock (sfzLoadedLock);
        done.swap (sfzLoaded);
    }
    for (auto& loaded : done)
    {
        --sfzLoadsRunning;
        const auto index = (size_t) loaded.osc;
        if (loaded.generation != sfzGeneration[index])
            continue;   // replaced by a newer choice while it loaded
        sfzStates[index] = loaded.instrument != nullptr ? SfzState::loaded : SfzState::failed;
        sfzProblems[index] = loaded.problem;
        // (0.89.2) A downloadable library whose instrument is missing samples (its download stopped part way): not
        // installed. The oscillator fails (so the library is offered again) and a factory preset playing its version on
        // that library goes back to its synthesized one, rather than playing silence.
        if (loaded.instrument == nullptr || loaded.instrument->unreadable > 0 || loaded.instrument->regions.empty())
            if (const auto* library = libraries::libraryFor (sfzRefs[index]))
            {
                incompleteLibraries.insert (library->folder);
                sfzStates[index] = SfzState::failed;
                sfzProblems[index] = "Its library (" + library->name + ") is incomplete: "
                                   + (loaded.instrument != nullptr ? juce::String (loaded.instrument->unreadable) + " samples" : juce::String ("its samples"))
                                   + " couldn't be read. " + (library->personal ? "Copy its folder into the Libraries folder again." : "Download it again.");
                loaded.instrument = nullptr;
                fellBackForIncomplete = true;
            }
        if (loaded.instrument != nullptr && loaded.instrument->streamed && sfzStreamer == nullptr)
        {
            sfzStreamer = std::make_unique<synth::sfz::Streamer>();
            sfzStreamerForAudio = sfzStreamer.get();
        }
        setSfzInstrument (loaded.osc, std::move (loaded.instrument));
    }
    if (std::exchange (fellBackForIncomplete, false) && ! rigModified.load())
        if (const auto* entry = findCurrentRigEntry(); entry != nullptr && entry->isFactory && entry->rig.sampled != nullptr)
        {
            const auto copy = *entry;
            loadRig (copy);   // its library now counts as missing: the synthesized version, and the offer
        }
}

void ParagonX1AudioProcessor::setSfzInstrument (int osc, std::shared_ptr<const synth::sfz::Instrument> instrument)
{
    const auto index = (size_t) osc;
    if (instrument == sfzInstruments[index])
        return;
    // The old one kept while a note may still be reading it (a held piano note can ring its whole sample).
    if (const auto& old = sfzInstruments[index]; old != nullptr)
        retiredSfz.emplace_back (old, juce::Time::getMillisecondCounterHiRes() + 1000.0 * old->longestSeconds + 2000.0);
    sfzInstruments[index] = std::move (instrument);
    sfzForAudio[index] = sfzInstruments[index].get();
    rigBroadcaster.sendChangeMessage();
}

bool ParagonX1AudioProcessor::waitForSfz (int timeoutMs)
{
    const auto until = juce::Time::getMillisecondCounter() + (juce::uint32) timeoutMs;
    while (sfzLoadsRunning.load() > 0 && juce::Time::getMillisecondCounter() < until)
    {
        juce::Thread::sleep (2);
        installSfzLoads();
    }
    installSfzLoads();
    return sfzLoadsRunning.load() == 0;
}

void ParagonX1AudioProcessor::useRigFolder (const juce::File& folder)
{
    rigLibrary = std::make_unique<RigLibrary> (folder);
    rack->setFolder (folder);
    rigBroadcaster.sendChangeMessage();
}

Rig ParagonX1AudioProcessor::captureRig() const
{
    Rig rig;
    rig.name = currentRig.name;
    for (auto* parameter : AudioProcessor::getParameters())
        if (auto* ranged = dynamic_cast<juce::RangedAudioParameter*> (parameter))
            if (! ParamIDs::notInRigs.contains (ranged->paramID))
                rig.parameters[ranged->paramID] = ranged->convertFrom0to1 (ranged->getValue());
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
    {
        if (const auto& table = loadedTables[(size_t) i])
            rig.wavetables[i] = table->getSource();
        if (wavetableRefs[(size_t) i].isNotEmpty())
            rig.wavetableRefs[i] = wavetableRefs[(size_t) i];   // still asks for the pack where it's missing
        if (sfzRefs[(size_t) i].isNotEmpty())
            rig.sfz[i] = sfzRefs[(size_t) i];
        if (! spectra[(size_t) i].isFlat())
            rig.spectra[i] = spectra[(size_t) i];
        if (! (drawings[(size_t) i] == synth::FreeformDrawing {}))
            rig.drawings[i] = drawings[(size_t) i];
    }
    rig.modulation = matrix;
    return rig;
}

void ParagonX1AudioProcessor::applyRig (const Rig& rig)
{
    applyingRig = true;
    // A new sound: effects the matrix moves go straight to its values, not gliding from the last sound's.
    for (auto& position : effectPositions)
        position = std::numeric_limits<float>::quiet_NaN();

    for (auto* parameter : AudioProcessor::getParameters())
    {
        auto* ranged = dynamic_cast<juce::RangedAudioParameter*> (parameter);
        if (ranged == nullptr || ParamIDs::notInRigs.contains (ranged->paramID))
            continue;

        // Anything the preset doesn't mention goes back to its default.
        const auto found = rig.parameters.find (ranged->paramID);
        const auto normalised = found != rig.parameters.end()
                                  ? ranged->convertTo0to1 (ranged->getNormalisableRange().snapToLegalValue (found->second))
                                  : ranged->getDefaultValue();
        ranged->setValueNotifyingHost (normalised);
    }

    for (int i = 0; i < ParamIDs::numOscillators; ++i)
    {
        const auto found = rig.wavetables.find (i);
        loadedTables[(size_t) i] = found != rig.wavetables.end() ? tableFor (found->second) : nullptr;
        // A pack's table (0.76.0): read from the pack unless the preset carries it (a user preset saved from it).
        const auto packRef = rig.wavetableRefs.find (i);
        const auto tableRef = packRef != rig.wavetableRefs.end() ? packRef->second : juce::String();
        if (found == rig.wavetables.end())
            applyWavetableRef (i, tableRef);
        else
        {
            wavetableRefs[(size_t) i] = tableRef;
            wavetableMissing[(size_t) i] = false;
        }
        // SFZ: loaded again only when the preset names another file (undo and the same preset keep what's loaded).
        const auto sfz = rig.sfz.find (i);
        const auto ref = sfz != rig.sfz.end() ? sfz->second : juce::String();
        if (ref != sfzRefs[(size_t) i] || (ref.isNotEmpty() && sfzStates[(size_t) i] == SfzState::failed))
            startSfzLoad (i, ref);
        const auto spectrum = rig.spectra.find (i);
        spectra[(size_t) i] = spectrum != rig.spectra.end() ? spectrum->second : synth::SpectrumEdit {};
        const auto drawing = rig.drawings.find (i);
        const auto newDrawing = drawing != rig.drawings.end() ? drawing->second : synth::FreeformDrawing {};
        if (! (drawings[(size_t) i] == newDrawing) || freeformTables[(size_t) i] == nullptr)
        {
            drawings[(size_t) i] = newDrawing;
            buildFreeform (i);
        }
    }
    updateWavetables();
    if (! (matrix == rig.modulation))
    {
        matrix = rig.modulation;
        compileMatrix();
    }

    applyingRig = false;
    rigModified = false;
}

void ParagonX1AudioProcessor::loadRig (const RigLibrary::Entry& entry)
{
    // Copy first: applying parameters can't invalidate it, but be safe. A factory preset with a sampled version
    // (0.72.0) plays that when its library is installed, else itself.
    const auto playsSampled = entry.rig.sampled != nullptr && libraryOf (*entry.rig.sampled) != nullptr
                           && missingLibraryOf (*entry.rig.sampled) == nullptr;
    const auto rig = playsSampled ? *entry.rig.sampled : entry.rig;
    // (1.40.0) A factory preset is known by its built-in name and shown by the owner's, if renamed.
    currentRig = { entry.rig.name, entry.file, entry.isFactory ? entry.factoryKey : juce::String() };
    applyRig (rig);
    requestCheckpoint();
    rigBroadcaster.sendChangeMessage();
}

const RigLibrary::Entry* ParagonX1AudioProcessor::findCurrentRigEntry() const
{
    if (currentRig.isUserRig())
        return rigLibrary->find (currentRig.file);
    if (currentRig.factoryName.isNotEmpty())
        return rigLibrary->findFactory (currentRig.factoryName);
    return nullptr;
}

bool ParagonX1AudioProcessor::saveCurrentRig()
{
    const auto* entry = findCurrentRigEntry();
    if (entry == nullptr || entry->isFactory)
        return false;

    // Keep how it's filed; replace the sound.
    auto rig = captureRig();
    rig.name = entry->rig.name;
    rig.bank = entry->rig.bank;
    rig.number = entry->rig.number;
    rig.tags = entry->rig.tags;
    rig.favourite = entry->rig.favourite;
    rig.notes = entry->rig.notes;

    const auto file = entry->file;
    if (! rigLibrary->overwrite (file, rig))
        return false;

    rigModified = false;
    history.replaceCurrent (takeSnapshot());
    rigBroadcaster.sendChangeMessage();
    return true;
}

bool ParagonX1AudioProcessor::saveCurrentRigAs (const juce::String& name)
{
    auto rig = captureRig();
    rig.name = name;

    // File it next to the preset it came from, in the first free slot.
    if (const auto* entry = findCurrentRigEntry())
    {
        rig.bank = Rig::isExpansionBank (entry->rig.bank) ? 0 : entry->rig.bank;   // a copy of an expansion's goes in A
        rig.tags = entry->rig.tags;
        rig.notes = entry->rig.notes;
    }
    rig.number = rigLibrary->nextFreeNumber (rig.bank);

    const auto file = rigLibrary->saveAsNew (rig);
    if (file == juce::File())
        return false;

    const auto* saved = rigLibrary->find (file);
    currentRig = { saved != nullptr ? saved->rig.name : name, file, {} };
    rigModified = false;
    // Saving isn't an edit to undo, but undo shouldn't bring back the old name either.
    history.replaceCurrent (takeSnapshot());
    rigBroadcaster.sendChangeMessage();
    return true;
}

void ParagonX1AudioProcessor::stepRig (int direction)
{
    if (const auto* next = rigLibrary->step (findCurrentRigEntry(), direction))
        loadRig (*next);
}

void ParagonX1AudioProcessor::stepRigBank (int direction)
{
    if (const auto* next = rigLibrary->stepBank (findCurrentRigEntry(), direction))
        loadRig (*next);
}

bool ParagonX1AudioProcessor::renameFactoryRig (const juce::String& factoryKey, const juce::String& newName)
{
    if (! rigLibrary->renameFactory (factoryKey, newName))
        return false;
    if (currentRig.factoryName == factoryKey)
        if (const auto* entry = rigLibrary->findFactory (factoryKey))
            currentRig.name = entry->rig.name;
    rigBroadcaster.sendChangeMessage();
    return true;
}

bool ParagonX1AudioProcessor::updateRigDetails (const RigLibrary::Entry& entry, const Rig& newDetails)
{
    if (entry.isFactory)
        return false;

    auto rig = entry.rig;
    rig.name = newDetails.name.trim().isEmpty() ? rig.name : newDetails.name.trim();
    rig.bank = juce::jlimit (0, Rig::numBanks - 1, newDetails.bank);
    rig.number = newDetails.number;
    rig.tags = newDetails.tags;

    const auto file = entry.file;
    const auto isCurrent = currentRig.file == file;
    if (! rigLibrary->overwrite (file, rig))
        return false;

    if (isCurrent)
    {
        currentRig.name = rig.name;
        history.replaceCurrent (takeSnapshot());
    }
    rigBroadcaster.sendChangeMessage();
    return true;
}

bool ParagonX1AudioProcessor::deleteRig (const RigLibrary::Entry& entry)
{
    if (entry.isFactory)
        return false;

    const auto file = entry.file;
    if (! rigLibrary->remove (file))
        return false;

    // The sound is still loaded; it just isn't saved anywhere any more.
    if (currentRig.file == file)
    {
        currentRig.file = juce::File();
        rigModified = true;
        history.replaceCurrent (takeSnapshot());
    }
    rigBroadcaster.sendChangeMessage();
    return true;
}

//==============================================================================
juce::AudioProcessorEditor* ParagonX1AudioProcessor::createEditor()
{
    return new ParagonX1AudioProcessorEditor (*this);
}

void ParagonX1AudioProcessor::getStateInformation (juce::MemoryBlock& destData)
{
    auto state = parameters.copyState();
    state.setProperty (parameterVersionKey, parameterVersion, nullptr);
    state.setProperty (rigNameKey, currentRig.name, nullptr);
    state.setProperty (rigFileKey, currentRig.file.getFullPathName(), nullptr);
    state.setProperty (rigFactoryKey, currentRig.factoryName, nullptr);
    state.setProperty (rigModifiedKey, rigModified.load(), nullptr);

    juce::ValueTree tables (wavetablesKey);
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (const auto& table = loadedTables[(size_t) i])
        {
            const auto& source = table->getSource();
            tables.appendChild (juce::ValueTree (wavetableKey, { { "osc", i + 1 }, { "name", source.name }, { "frameSize", source.frameSize },
                                                                 { "data", synth::wavetableFiles::encode (source) } }), nullptr);
        }
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (wavetableRefs[(size_t) i].isNotEmpty())
            tables.appendChild (juce::ValueTree ("WavetableRef", { { "osc", i + 1 }, { "file", wavetableRefs[(size_t) i] } }), nullptr);
    state.appendChild (tables, nullptr);

    juce::ValueTree instruments (sfzKey);
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (sfzRefs[(size_t) i].isNotEmpty())
            instruments.appendChild (juce::ValueTree ("Sfz", { { "osc", i + 1 }, { "file", sfzRefs[(size_t) i] } }), nullptr);
    state.appendChild (instruments, nullptr);

    juce::ValueTree curves (spectraKey);
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (! spectra[(size_t) i].isFlat())
            curves.appendChild (juce::ValueTree (spectrumKey, { { "osc", i + 1 }, { "gains", spectra[(size_t) i].encode() } }), nullptr);
    state.appendChild (curves, nullptr);

    juce::ValueTree drawn (drawingsKey);
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (! (drawings[(size_t) i] == synth::FreeformDrawing {}))
            drawn.appendChild (juce::ValueTree (drawingKey, { { "osc", i + 1 }, { "drawing", drawings[(size_t) i].encode() } }), nullptr);
    state.appendChild (drawn, nullptr);
    if (! matrix.isEmpty())
        state.appendChild (juce::ValueTree::fromXml (*matrix.toXml()), nullptr);
    if (! midiLinks.isEmpty())
        state.appendChild (juce::ValueTree::fromXml (*midiLinks.toXml()), nullptr);

    if (auto xml = state.createXml())
        copyXmlToBinary (*xml, destData);
}

void ParagonX1AudioProcessor::setStateInformation (const void* data, int sizeInBytes)
{
    auto xml = getXmlFromBinary (data, sizeInBytes);
    if (xml == nullptr || ! xml->hasTagName (parameters.state.getType()))
        return;

    auto state = juce::ValueTree::fromXml (*xml);

    // The wavetables loaded from files come out first: they aren't parameters.
    std::array<std::shared_ptr<const synth::Wavetable>, ParamIDs::numOscillators> tables {};
    std::array<juce::String, ParamIDs::numOscillators> tableRefs {};
    if (auto saved = state.getChildWithName (wavetablesKey); saved.isValid())
    {
        for (const auto& table : saved)
        {
            const auto osc = (int) table["osc"] - 1;
            if (table.hasType ("WavetableRef"))
            {
                if (osc >= 0 && osc < ParamIDs::numOscillators)
                    tableRefs[(size_t) osc] = table["file"].toString();
                continue;
            }
            if (osc >= 0 && osc < ParamIDs::numOscillators)
                tables[(size_t) osc] = tableFor (synth::wavetableFiles::decode (table["name"].toString(), table["frameSize"], table["data"].toString()));
        }
        state.removeChild (saved, nullptr);
    }
    std::array<juce::String, ParamIDs::numOscillators> instrumentRefs {};
    if (auto saved = state.getChildWithName (sfzKey); saved.isValid())
    {
        for (const auto& instrument : saved)
        {
            const auto osc = (int) instrument["osc"] - 1;
            if (osc >= 0 && osc < ParamIDs::numOscillators)
                instrumentRefs[(size_t) osc] = instrument["file"].toString();
        }
        state.removeChild (saved, nullptr);
    }
    // Projects saved by 0.21.0 to 0.53.0 may hold THE DRUMS' samples (removed in 0.54.0): dropped, not kept on.
    if (auto saved = state.getChildWithName (drumSamplesKey); saved.isValid())
        state.removeChild (saved, nullptr);
    std::array<synth::SpectrumEdit, ParamIDs::numOscillators> curves {};
    if (auto saved = state.getChildWithName (spectraKey); saved.isValid())
    {
        for (const auto& curve : saved)
        {
            const auto osc = (int) curve["osc"] - 1;
            if (osc >= 0 && osc < ParamIDs::numOscillators)
                curves[(size_t) osc] = synth::SpectrumEdit::decode (curve["gains"].toString());
        }
        state.removeChild (saved, nullptr);
    }
    std::array<synth::FreeformDrawing, ParamIDs::numOscillators> newDrawings {};
    if (auto saved = state.getChildWithName (drawingsKey); saved.isValid())
    {
        for (const auto& drawing : saved)
        {
            const auto osc = (int) drawing["osc"] - 1;
            if (osc >= 0 && osc < ParamIDs::numOscillators)
                newDrawings[(size_t) osc] = synth::FreeformDrawing::decode (drawing["drawing"].toString());
        }
        state.removeChild (saved, nullptr);
    }
    ModMatrix newMatrix;
    if (auto saved = state.getChildWithName (modulationKey); saved.isValid())
    {
        if (const auto xml = saved.createXml())
            newMatrix = ModMatrix::fromXml (*xml);
        state.removeChild (saved, nullptr);
    }
    // MIDI LEARN's links: the project's, if it has any (else the ones this instance has: its default).
    if (auto saved = state.getChildWithName (midiLinksKey); saved.isValid())
    {
        if (const auto links = saved.createXml())
            setMidiLinks (MidiLinks::fromXml (*links));
        state.removeChild (saved, nullptr);
    }
    parameters.replaceState (state);
    matrix = newMatrix;
    compileMatrix();
    spectra = curves;
    drawings = newDrawings;
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        buildFreeform (i);
    loadedTables = tables;
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
    {
        if (tables[(size_t) i] == nullptr)
            applyWavetableRef (i, tableRefs[(size_t) i]);
        else
        {
            wavetableRefs[(size_t) i] = tableRefs[(size_t) i];
            wavetableMissing[(size_t) i] = false;
        }
    }
    for (int i = 0; i < ParamIDs::numOscillators; ++i)
        if (instrumentRefs[(size_t) i] != sfzRefs[(size_t) i] || sfzStates[(size_t) i] == SfzState::failed)
            startSfzLoad (i, instrumentRefs[(size_t) i]);
    updateWavetables();

    // Restoring the project changed parameters, which marked the preset as
    // modified; put back what was saved instead.
    const auto rigFile = state[rigFileKey].toString();
    currentRig = { state.getProperty (rigNameKey, "Init").toString(),
                   rigFile.isNotEmpty() ? juce::File (rigFile) : juce::File(),
                   state[rigFactoryKey].toString() };
    if (currentRig.factoryName.isNotEmpty())   // (1.40.0) its name as shown now (renamed since the project was saved)
        if (const auto* entry = rigLibrary->findFactory (currentRig.factoryName))
            currentRig = { entry->rig.name, {}, entry->factoryKey };
    rigModified = (bool) state.getProperty (rigModifiedKey, false);

    // A different project or preset: start the undo history afresh from it.
    history.clear();
    requestCheckpoint();
    rigBroadcaster.sendChangeMessage();
}

// JUCE calls this to create new instances of the plugin.
juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{
    return new ParagonX1AudioProcessor();
}

//==============================================================================
// MIDI LEARN (stage 4f)
void ParagonX1AudioProcessor::setMidiLinks (const MidiLinks& links)
{
    midiLinks = links;
    std::array<juce::RangedAudioParameter*, 128> targets {};
    for (const auto& l : midiLinks.links)
        if (auto* p = parameters.getParameter (l.parameterId))
            targets[(size_t) l.controller] = p;
    for (size_t cc = 0; cc < targets.size(); ++cc)
        controllerTargets[cc] = targets[cc];
}

void ParagonX1AudioProcessor::finishMidiLearn()
{
    // A controller moved since a knob asked to learn: link them.
    if (learning.isNotEmpty() && controllerCount.load() != learnFromCount && lastController.load() >= 0)
    {
        auto links = midiLinks;
        links.link (lastController.load(), learning);
        learning = {};
        setMidiLinks (links);
    }
}

void ParagonX1AudioProcessor::startMidiLearn (const juce::String& parameterId)
{
    learning = parameterId;
    learnFromCount = controllerCount.load();
}

juce::File ParagonX1AudioProcessor::midiLinksDefaultFile() const
{
    return rigLibrary->getFolder().getChildFile ("MIDI Links.xml");
}

bool ParagonX1AudioProcessor::saveMidiLinksAsDefault() const
{
    return exportMidiLinks (midiLinksDefaultFile());
}

bool ParagonX1AudioProcessor::exportMidiLinks (const juce::File& file) const
{
    file.getParentDirectory().createDirectory();
    return midiLinks.toXml()->writeTo (file);
}

juce::MidiFile ParagonX1AudioProcessor::arpToMidi (int arp, juce::Array<int> keys) const
{
    constexpr int ticksPerBeat = 960;
    arp = juce::jlimit (0, synth::arp::numArps - 1, arp);
    auto settings = getSynthSettings();
    auto s = settings.arps[(size_t) arp];
    const auto& patterns = matrix.arps[(size_t) arp];
    const auto& randomizer = matrix.arpRandomizers[(size_t) arp];

    if (keys.isEmpty())
        for (int n = 0; n < 128; ++n)
            if (keyboardState.isNoteOnForChannels (0xffff, n))
                keys.add (n);
    if (keys.isEmpty())
        keys.add (60);
    keys.sort();
    std::array<synth::arp::Held, synth::arp::maxHeld> held {};
    const auto numHeld = juce::jmin (keys.size(), synth::arp::maxHeld);
    for (int i = 0; i < numHeld; ++i)
        held[(size_t) i] = { keys[i], 0.8f, i };
    int noteCounter = 0;
    synth::arp::KeysState state { held.data(), numHeld, &noteCounter, 0.8f, 0.8f };

    const auto length = juce::jlimit (2, synth::arp::maxSteps, s.length);
    auto cycles = 1;
    if (s.chain)
    {
        cycles = 0;
        for (const auto& p : patterns.patterns)
            cycles += p.isEmpty() ? 0 : 1;
        cycles = juce::jmax (1, cycles);
    }
    const auto dice = randomizer.autoDice && ! s.chain;
    if (dice)
        cycles = 4;

    juce::MidiMessageSequence track;
    const auto bpm = juce::jmax (1.0, getHostBpm());
    track.addEvent (juce::MidiMessage::tempoMetaEvent (juce::roundToInt (60000000.0 / bpm)), 0.0);
    track.addEvent (juce::MidiMessage::textMetaEvent (3, "Arp " + juce::String (arp + 1)), 0.0);
    const auto ticksPerStep = s.beatsPerStep() * ticksPerBeat;
    const auto shift = 0.5 * juce::jlimit (0.0, 1.0, (double) settings.stepSeq.shuffle);
    juce::Random random (1);
    synth::arp::Pattern live;
    std::array<synth::arp::Played, synth::arp::maxPlayed> played {};
    for (std::int64_t step = 0; step < (std::int64_t) length * cycles; ++step)
    {
        if (dice && step % length == 0)
            live = synth::arp::roll (randomizer, length, patterns.patterns[(size_t) juce::jlimit (0, 3, s.pattern)],
                                     (juce::int64) randomizer.seed * 7919 + step / length + 1);
        const auto& block = synth::arp::blockFor (s, patterns, step, dice ? &live : nullptr);
        const auto at = ((double) step + ((step & 1) != 0 ? shift : 0.0)) * ticksPerStep;
        const auto count = synth::arp::playBlock (s, block, ticksPerStep, state, random, played.data(), (int) played.size());
        for (int i = 0; i < count; ++i)
        {
            const auto& p = played[(size_t) i];
            const auto start = at + p.start;
            // A slide: in MIDI, the note held on to overlap the next one (most synths glide on overlapping notes).
            const auto end = p.slide ? at + p.end + 0.25 * ticksPerStep : at + p.end;
            track.addEvent (juce::MidiMessage::noteOn (1, p.note, juce::jlimit (0.01f, 1.0f, p.velocity)), std::round (start));
            track.addEvent (juce::MidiMessage::noteOff (1, p.note), juce::jmax (std::round (start) + 1.0, std::round (end)));
        }
    }
    track.addEvent (juce::MidiMessage::endOfTrack(), std::round ((double) length * cycles * ticksPerStep));
    track.updateMatchedPairs();
    track.sort();

    juce::MidiFile file;
    file.setTicksPerQuarterNote (ticksPerBeat);
    file.addTrack (track);
    return file;
}

bool ParagonX1AudioProcessor::exportArpMidi (int arp, const juce::File& file) const
{
    file.getParentDirectory().createDirectory();
    juce::FileOutputStream out (file);
    if (! out.openedOk())
        return false;
    out.setPosition (0);
    out.truncate();
    return arpToMidi (arp).writeTo (out);
}

juce::File ParagonX1AudioProcessor::arpMidiDragFile (int arp) const
{
    auto file = juce::File::getSpecialLocation (juce::File::tempDirectory)
                    .getChildFile ("Paragon PR7-K").getChildFile ("Arp " + juce::String (arp + 1) + ".mid");
    exportArpMidi (arp, file);
    return file;
}

bool ParagonX1AudioProcessor::importMidiLinks (const juce::File& file)
{
    const auto xml = juce::XmlDocument::parse (file);
    if (xml == nullptr || ! xml->hasTagName ("MidiLinks"))
        return false;
    setMidiLinks (MidiLinks::fromXml (*xml));
    return true;
}

void ParagonX1AudioProcessor::controllerForTest (int controller, float value)
{
    juce::MidiBuffer midi;
    midi.addEvent (juce::MidiMessage::controllerEvent (1, controller, juce::roundToInt (value * 127.0f)), 0);
    juce::AudioBuffer<float> buffer (2, 64);
    buffer.clear();
    processBlock (buffer, midi);
}
