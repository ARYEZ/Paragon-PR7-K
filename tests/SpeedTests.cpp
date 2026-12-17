// Speed-ups that must not change the sound (0.68.0): each heavy effect rendered on a held chord, seeded, written
// out as raw floats so a build before a change and a build after can be compared sample for sample, and timed.
// Hidden ("[.speed]"): run with PARAGON_SPEED_DIR=<folder> to write the renders; the times are printed.
#include "SynthTestUtils.h"

#include "PluginProcessor.h"
#include <juce_audio_formats/juce_audio_formats.h>

#include <catch2/catch_test_macros.hpp>

#include <chrono>

namespace
{
    struct Scenario
    {
        const char* name;
        std::vector<std::pair<const char*, float>> params;
        const char* preset = nullptr;   // (1.13.1) a factory preset loaded first
        bool sampled = false;           // (1.13.1) oscillator 1 an SFZ like a Zampler bank's: 13 regions, 8 s stereo at 44.1 kHz
    };

    // (1.13.1) The stand-in sampled bank: a note every four semitones C1-C5, each 8 s of a decaying stereo saw-ish
    // tone at 44.1 kHz (so it resamples and streams, as Starwave's do), written once to the temp folder.
    juce::File standInSfz()
    {
        const auto folder = juce::File::getSpecialLocation (juce::File::tempDirectory).getChildFile ("pr7k-speed-sfz");
        const auto sfz = folder.getChildFile ("bank.sfz");
        if (sfz.existsAsFile())
            return sfz;
        folder.createDirectory();
        juce::String text;
        for (int k = 0; k < 13; ++k)
        {
            const int key = 36 + 4 * k;
            const auto name = "n" + juce::String (key) + ".wav";
            juce::WavAudioFormat wav;
            std::unique_ptr<juce::OutputStream> out (folder.getChildFile (name).createOutputStream().release());
            auto writer = wav.createWriterFor (out, juce::AudioFormatWriterOptions{}.withSampleRate (44100.0).withNumChannels (2).withBitsPerSample (24));
            const int frames = 44100 * 8;
            juce::AudioBuffer<float> buffer (2, frames);
            const auto hz = 440.0 * std::pow (2.0, (key - 69) / 12.0);
            for (int i = 0; i < frames; ++i)
                for (int c = 0; c < 2; ++c)
                {
                    double v = 0.0;
                    for (int h = 1; h <= 6; ++h)
                        v += std::sin (juce::MathConstants<double>::twoPi * hz * h * (1.0 + 0.001 * c) * i / 44100.0) / h;
                    buffer.setSample (c, i, (float) (0.3 * v * std::exp (-0.2 * i / 44100.0)));
                }
            writer->writeFromAudioSampleBuffer (buffer, 0, frames);
            text << "<region> sample=" << name << " pitch_keycenter=" << key << " lokey=" << (k == 0 ? 0 : key - 1)
                 << " hikey=" << (k == 12 ? 127 : key + 2) << "\n";
        }
        sfz.replaceWithText (text);
        return sfz;
    }

    // Renders `seconds` of a held A minor chord (saws, four voices of unison) with `params` set; returns left
    // then right, and the time it took.
    std::pair<std::vector<float>, double> render (const Scenario& scenario, double seconds)
    {
        ParagonX1AudioProcessor processor;
        processor.setPlayConfigDetails (0, 2, sampleRate, blockSize);
        processor.prepareToPlay (sampleRate, blockSize);
        processor.seedRandomForTest (1);
        const auto set = [&processor] (const juce::String& id, float value)
        {
            auto* parameter = processor.getParameters().getParameter (id);
            REQUIRE (parameter != nullptr);
            parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
        };
        if (scenario.preset != nullptr)
        {
            const auto* entry = processor.getRigLibrary().findFactory (scenario.preset);
            REQUIRE (entry != nullptr);
            processor.loadRig (*entry);
            processor.waitForSfz();
            processor.finishTableBuilds();
            processor.prepareToPlay (sampleRate, blockSize);
            processor.seedRandomForTest (1);
        }
        else if (! scenario.sampled)
        {
            set (ParamIDs::osc (0, "UniVoices"), 4.0f);
            set (ParamIDs::osc (0, "UniMix"), 0.6f);
        }
        if (scenario.sampled)
        {
            processor.setNonRealtime (true);   // streamed samples wait for the disk: the same render every run
            processor.loadSfz (0, standInSfz());
            REQUIRE (processor.waitForSfz());
            set (ParamIDs::osc (0, "Filter"), 0.0f);
            set (ParamIDs::voices, 32.0f);
            processor.prepareToPlay (sampleRate, blockSize);
            processor.seedRandomForTest (1);
        }
        for (const auto& [id, value] : scenario.params)
            set (id, value);
        for (const auto note : { 57, 60, 64, 69 })
            processor.getKeyboardState().noteOn (1, note, 0.9f);
        std::vector<float> out;
        juce::AudioBuffer<float> buffer (2, blockSize);
        juce::MidiBuffer midi;
        const auto started = std::chrono::steady_clock::now();
        for (int b = 0; b < (int) (seconds * sampleRate / blockSize); ++b)
        {
            buffer.clear();
            processor.processBlock (buffer, midi);
            out.insert (out.end(), buffer.getReadPointer (0), buffer.getReadPointer (0) + blockSize);
            out.insert (out.end(), buffer.getReadPointer (1), buffer.getReadPointer (1) + blockSize);
        }
        return { out, std::chrono::duration<double> (std::chrono::steady_clock::now() - started).count() };
    }
}

TEST_CASE ("Speed-ups: renders of each heavy effect to compare before and after, and their times", "[.speed]")
{
    const std::vector<Scenario> scenarios {
        { "plain", {} },
        { "dominion", { { ParamIDs::domOn, 1.0f }, { ParamIDs::domDepth, 10.0f }, { ParamIDs::domMix, 100.0f } } },
        { "dominion-ms", { { ParamIDs::domOn, 1.0f }, { ParamIDs::domDepth, 14.0f }, { ParamIDs::domMix, 100.0f }, { ParamIDs::domStereo, 1.0f }, { ParamIDs::domMode, 1.0f } } },
        { "limiter-tp", { { ParamIDs::limitOn, 1.0f }, { ParamIDs::limitTruePeak, 1.0f }, { ParamIDs::limitGain, 12.0f }, { ParamIDs::limitCeiling, -1.0f } } },
        { "infernal", { { ParamIDs::infernalOn, 1.0f }, { ParamIDs::infernalMix, 1.0f }, { ParamIDs::infernalDrive, 0.7f }, { ParamIDs::infernalNoise, 0.5f }, { ParamIDs::infernalFeedback, 0.6f } } },
        { "infernal-nobloom", { { ParamIDs::infernalOn, 1.0f }, { ParamIDs::infernalMix, 1.0f }, { ParamIDs::infernalDrive, 0.7f }, { ParamIDs::infernalNoise, 0.5f }, { ParamIDs::infernalFeedback, 0.0f } } },
        { "spectre", { { ParamIDs::spectreOn, 1.0f }, { ParamIDs::spectreMix, 0.6f }, { ParamIDs::spectreDrift, 0.0f } } },
        { "spectre-drift", { { ParamIDs::spectreOn, 1.0f }, { ParamIDs::spectreMix, 0.6f }, { ParamIDs::spectreDrift, 0.7f } } },
        // (1.13.1) What's played most now.
        { "sends", { { ParamIDs::delayOn, 1.0f }, { ParamIDs::reverbOn, 1.0f } } },
        { "resting-signatures", { { ParamIDs::trailOn, 1.0f }, { ParamIDs::infernalOn, 1.0f }, { ParamIDs::infernalMix, 0.0f },
                                  { ParamIDs::blackholeOn, 1.0f }, { ParamIDs::blackholeMix, 0.0f }, { ParamIDs::hazeOn, 1.0f } } },
        { "zampler-like", { { ParamIDs::delayOn, 1.0f }, { ParamIDs::reverbOn, 1.0f }, { ParamIDs::limitOn, 1.0f }, { ParamIDs::limitCeiling, -1.0f },
                            { ParamIDs::infernalOn, 1.0f }, { ParamIDs::infernalMix, 0.0f } }, nullptr, true },
        { "preset-supersaw", {}, "Mastered Supersaw" },
        { "preset-strings", {}, "Unison Strings" },
        { "preset-echo-pluck", {}, "Echo Pluck" },
        // (1.20.0, the full optimization pass) every heavy effect on its own.
        { "reverb", { { ParamIDs::reverbOn, 1.0f } } },
        { "delay", { { ParamIDs::delayOn, 1.0f } } },
        { "aeon", { { ParamIDs::modOn, 1.0f }, { ParamIDs::modType, 1.0f } } },
        { "rotary", { { ParamIDs::modOn, 1.0f }, { ParamIDs::modType, 6.0f } } },
        { "rabid", { { "osc1Insert", 1.0f }, { "ins1DriveOn", 1.0f }, { "ins1DriveModel", 0.0f } } },
        { "cosmonaut", { { "osc1Insert", 1.0f }, { "ins1DriveOn", 1.0f }, { "ins1DriveModel", 2.0f } } },
        { "halo", { { "osc1Insert", 1.0f }, { "ins1DriveOn", 1.0f }, { "ins1DriveModel", 3.0f } } },
        { "chimera", { { "osc1Insert", 1.0f }, { "ins1DriveOn", 1.0f }, { "ins1DriveModel", 5.0f } } },
        { "abyss", { { "osc1Insert", 1.0f }, { "ins1DriveOn", 1.0f }, { "ins1DriveModel", 6.0f } } },
        { "redline", { { ParamIDs::redlineOn, 1.0f }, { ParamIDs::redlineThrottle, 1.0f } } },
        { "overcharge", { { ParamIDs::overchargeOn, 1.0f }, { ParamIDs::overchargeCharge, 1.0f } } },
        { "nuclearspring", { { ParamIDs::springOn, 1.0f }, { ParamIDs::springMix, 0.6f } } },
        { "colossus", { { ParamIDs::colossusOn, 1.0f }, { ParamIDs::colossusSize, 1.0f } } },
        { "bloom", { { ParamIDs::bloomOn, 1.0f }, { ParamIDs::bloomAmount, 1.0f } } },
        { "legion", { { ParamIDs::legionOn, 1.0f }, { ParamIDs::legionSize, 1.0f } } },
        { "crossroads", { { ParamIDs::crossOn, 1.0f }, { ParamIDs::crossAmount, 1.0f } } },
        { "afterglow", { { ParamIDs::afterglowOn, 1.0f }, { ParamIDs::afterglowAge, 0.5f }, { ParamIDs::afterglowDrift, 0.5f },
                         { ParamIDs::afterglowEnsemble, 0.7f }, { ParamIDs::afterglowTape, 0.5f } } },
        { "lighttrail", { { ParamIDs::trailOn, 1.0f }, { ParamIDs::trailMix, 0.5f }, { ParamIDs::trailRise, 7.0f } } },
        { "leviathan", { { ParamIDs::leviathanOn, 1.0f }, { ParamIDs::leviathanMix, 0.6f } } },
        { "remnant", { { ParamIDs::remnantOn, 1.0f }, { ParamIDs::remnantMix, 0.5f } } },
        { "sweep", { { ParamIDs::sweepOn, 1.0f }, { ParamIDs::sweepAmount, 1.0f } } },
        { "wobble", { { ParamIDs::wobbleOn, 1.0f }, { ParamIDs::wobbleAmount, 1.0f } } },
        { "gearworks", { { ParamIDs::gearOn, 1.0f }, { ParamIDs::gearAmount, 1.0f } } },
        { "lockstep", { { ParamIDs::lockstepOn, 1.0f }, { ParamIDs::lockstepAmount, 1.0f } } },
        { "scratch", { { ParamIDs::scratchOn, 1.0f }, { ParamIDs::scratchAmount, 1.0f } } },
        { "flip", { { ParamIDs::flipOn, 1.0f }, { ParamIDs::flipAmount, 1.0f } } },
        // (1.80.0) the signature effects and engine features added since 1.21.0
        { "echoes", { { ParamIDs::echoOn, 1.0f }, { ParamIDs::echoMix, 0.6f } } },
        { "crackle", { { ParamIDs::crackleOn, 1.0f }, { ParamIDs::crackleLevel, 0.6f } } },
        { "downpour", { { ParamIDs::downpourOn, 1.0f }, { ParamIDs::downpourRain, 0.8f } } },
        { "sirocco", { { ParamIDs::siroccoOn, 1.0f }, { ParamIDs::siroccoLevel, 1.0f } } },
        { "blackhole", { { ParamIDs::blackholeOn, 1.0f }, { ParamIDs::blackholeMix, 0.6f } } },
        { "dilation", { { ParamIDs::dilationOn, 1.0f }, { ParamIDs::dilationSlow, 0.5f } } },
        { "proximity", { { ParamIDs::proximityOn, 1.0f }, { ParamIDs::proximityNoise, 0.7f }, { ParamIDs::proximityRoom, 0.7f }, { ParamIDs::proximityClose, 0.7f } } },
        { "haze", { { ParamIDs::hazeOn, 1.0f }, { ParamIDs::hazeDepth, 1.0f } } },
        { "aftermath", { { ParamIDs::aftermathOn, 1.0f }, { ParamIDs::aftermathSeal, 1.0f } } },
        { "submerge", { { ParamIDs::submergeOn, 1.0f }, { ParamIDs::submergeDepth, 1.0f } } },
        { "canyon", { { ParamIDs::canyonOn, 1.0f }, { ParamIDs::canyonAmount, 1.0f } } },
        { "jackin", { { ParamIDs::jackinOn, 1.0f }, { ParamIDs::jackinAmount, 1.0f } } },
        { "freezetag", { { ParamIDs::freezeOn, 1.0f }, { ParamIDs::freezeAmount, 1.0f } } },
        { "sort", { { ParamIDs::sortOn, 1.0f }, { ParamIDs::sortAmount, 1.0f } } },
        { "ragtime", { { ParamIDs::ragtimeOn, 1.0f }, { ParamIDs::ragtimeAmount, 1.0f } } },
        { "runner", { { ParamIDs::runnerOn, 1.0f }, { ParamIDs::runnerAmount, 0.9f } } },
        { "polymeter", { { ParamIDs::polyOn, 1.0f }, { ParamIDs::polyAmount, 1.0f } } },
        { "press", { { ParamIDs::pressOn, 1.0f }, { ParamIDs::pressAmount, 1.0f } } },
        { "ornament", { { ParamIDs::ornOn, 1.0f }, { ParamIDs::ornAmount, 1.0f } } },
        { "trancegate", { { ParamIDs::tgOn, 1.0f }, { ParamIDs::tgMix, 1.0f } } },
        { "talkback", { { ParamIDs::talkOn, 1.0f }, { ParamIDs::talkAmount, 1.0f } } },
        { "cartridge", { { ParamIDs::cartOn, 1.0f }, { ParamIDs::cartAmount, 1.0f } } },
        { "relentless", { { ParamIDs::relentlessOn, 1.0f }, { ParamIDs::relentlessAmount, 1.0f } } },
        { "closingin", { { ParamIDs::closeOn, 1.0f }, { ParamIDs::closeAmount, 1.0f } } },
        { "bloodrush", { { ParamIDs::rushOn, 1.0f }, { ParamIDs::rushAmount, 1.0f } } },
        { "dust", { { ParamIDs::dustOn, 1.0f }, { ParamIDs::dustAmount, 1.0f } } },
        { "sevenseals", { { ParamIDs::sealsOn, 1.0f }, { ParamIDs::sealsAmount, 1.0f } } },
        { "sidekick", { { ParamIDs::kickOn, 1.0f }, { ParamIDs::kickAmount, 1.0f } } },
        { "wardrums", { { ParamIDs::warOn, 1.0f }, { ParamIDs::warAmount, 1.0f } } },
        { "icefire-ice", { { ParamIDs::icefireOn, 1.0f }, { ParamIDs::icefireAmount, 1.0f } } },
        { "icefire-fire", { { ParamIDs::icefireOn, 1.0f }, { ParamIDs::icefireAmount, 1.0f }, { ParamIDs::icefireSide, 1.0f } } },
        { "zerog", { { ParamIDs::zerogOn, 1.0f }, { ParamIDs::zerogAmount, 1.0f } } },
        { "resleeve", { { ParamIDs::resleeveOn, 1.0f }, { ParamIDs::resleeveAmount, 1.0f } } },
        { "voice", { { ParamIDs::voiceOn, 1.0f }, { ParamIDs::voiceMix, 1.0f } } },
        { "filter2", { { ParamIDs::flt2On, 1.0f }, { "osc1Filter2", 1.0f } } },
    };
    const auto folder = juce::SystemStats::getEnvironmentVariable ("PARAGON_SPEED_DIR", {});
    const auto only = juce::SystemStats::getEnvironmentVariable ("PARAGON_SPEED_ONLY", {});   // (1.13.1) one scenario, for profiling
    for (const auto& scenario : scenarios)
    {
        if (only.isNotEmpty() && only != scenario.name)
            continue;
        // (1.20.0) PARAGON_SPEED_FULL=1 renders a chosen one at full length, to compare it with a full run.
        const auto full = only.isEmpty() || juce::SystemStats::getEnvironmentVariable ("PARAGON_SPEED_FULL", {}) == "1";
        const auto [out, seconds] = render (scenario, full ? 10.0 : 4.0);
        WARN (scenario.name << ": " << seconds / 10.0 * 100.0 << "% of a core");
        if (folder.isNotEmpty())
        {
            juce::File file (folder + "/" + scenario.name + ".raw");
            file.getParentDirectory().createDirectory();
            file.replaceWithData (out.data(), out.size() * sizeof (float));
        }
    }
}
