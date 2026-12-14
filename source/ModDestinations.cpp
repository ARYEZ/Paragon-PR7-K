#include "ModDestinations.h"

#include "Parameters.h"

namespace ModDestinations
{
    const std::vector<Destination>& all()
    {
        static const auto list = []
        {
            using synth::mod::Field;
            std::vector<Destination> d;
            const std::pair<const char*, std::pair<const char*, Field>> oscFields[] = {
                { "Volume", { "Volume", Field::oscVolume } }, { "Pan", { "Pan", Field::oscPan } },
                { "Transpose", { "Transpose", Field::oscTranspose } }, { "Fine", { "Fine", Field::oscFine } },
                { "Gain", { "Wave Gain", Field::oscGain } }, { "Width", { "Pulse Width", Field::oscWidth } },
                { "WtIndex", { "Wavetable Index", Field::oscTableIndex } },
                { "Noise", { "Noise", Field::oscNoise } }, { "NoiseColour", { "Noise Colour", Field::oscNoiseColour } },
                { "Sub", { "Sub", Field::oscSub } },
                { "Formant", { "Formant", Field::oscFormant } }, { "Crush", { "Crush", Field::oscCrush } },
                { "SyncAmount", { "Sync", Field::oscSyncAmount } }, { "SyncEnv", { "Sync Envelope", Field::oscSyncEnv } },
                { "FmAmount", { "FM", Field::oscFmAmount } }, { "AmAmount", { "AM", Field::oscAmAmount } },
                { "ModRate", { "Mod Rate", Field::oscModRate } },
                { "UniMix", { "Unison Mix", Field::oscUnisonMix } }, { "UniDetune", { "Unison Detune", Field::oscUnisonDetune } },
                { "UniSpread", { "Unison Spread", Field::oscUnisonSpread } },
                { "VibRate", { "Vibrato Rate", Field::oscVibratoRate } }, { "VibAmount", { "Vibrato Amount", Field::oscVibratoAmount } },
                { "FftLp", { "FFT LP", Field::oscFftLp } }, { "FftHp", { "FFT HP", Field::oscFftHp } },
                { "FftSlope", { "FFT Slope", Field::oscFftSlope } }, { "FftVSpeed", { "FFT VSpeed", Field::oscFftVSpeed } },
                // Stage 4f.
                { "Skew", { "Skew", Field::oscSkew } }, { "Pinch", { "Pinch", Field::oscPinch } },
                { "TrStrength", { "Travel Strength", Field::oscTravelStrength } }, { "TrPhase", { "Travel Phase", Field::oscTravelPhase } } };
            for (int i = 0; i < ParamIDs::numOscillators; ++i)
                for (const auto& [setting, entry] : oscFields)
                    d.push_back ({ ParamIDs::osc (i, setting), "Osc " + juce::String (i + 1), entry.first, { entry.second, i } });

            d.push_back ({ ParamIDs::fltCutoff, "Filter", "Cutoff", { Field::filterCutoff, 0 } });
            d.push_back ({ ParamIDs::fltRes, "Filter", "Resonance", { Field::filterResonance, 0 } });
            d.push_back ({ ParamIDs::fltDrive, "Filter", "Drive", { Field::filterDrive, 0 } });
            d.push_back ({ ParamIDs::fltKey, "Filter", "Keytrack", { Field::filterKeytrack, 0 } });
            d.push_back ({ ParamIDs::fltEnv, "Filter", "Envelope", { Field::filterEnvelope, 0 } });
            d.push_back ({ ParamIDs::fltLowCut, "Filter", "Low Cut", { Field::filterLowCut, 0 } });
            // 0.96.0: FILTER 2
            d.push_back ({ ParamIDs::flt2Cutoff, "Filter 2", "Cutoff", { Field::filter2Cutoff, 0 } });
            d.push_back ({ ParamIDs::flt2Res, "Filter 2", "Resonance", { Field::filter2Resonance, 0 } });
            d.push_back ({ ParamIDs::flt2Drive, "Filter 2", "Drive", { Field::filter2Drive, 0 } });
            d.push_back ({ ParamIDs::flt2Key, "Filter 2", "Keytrack", { Field::filter2Keytrack, 0 } });
            d.push_back ({ ParamIDs::flt2Env, "Filter 2", "Envelope", { Field::filter2Envelope, 0 } });
            d.push_back ({ ParamIDs::flt2LowCut, "Filter 2", "Low Cut", { Field::filter2LowCut, 0 } });

            for (int k = 0; k < ParamIDs::numShapers; ++k)
            {
                const auto group = "Shaper " + juce::String (k + 1);
                d.push_back ({ ParamIDs::shp (k, "Drive"), group, "Drive", { Field::shaperDrive, k } });
                d.push_back ({ ParamIDs::shp (k, "Mix"), group, "Mix", { Field::shaperMix, k } });
                d.push_back ({ ParamIDs::shp (k, "Output"), group, "Output", { Field::shaperOutput, k } });
                const std::pair<const char*, std::pair<const char*, Field>> eq[] = {
                    { "Eq1Gain", { "EQ 1 Gain", Field::shaperEq1Gain } }, { "Eq1Freq", { "EQ 1 Freq", Field::shaperEq1Freq } }, { "Eq1Q", { "EQ 1 Q", Field::shaperEq1Q } },
                    { "Eq2Gain", { "EQ 2 Gain", Field::shaperEq2Gain } }, { "Eq2Freq", { "EQ 2 Freq", Field::shaperEq2Freq } }, { "Eq2Q", { "EQ 2 Q", Field::shaperEq2Q } } };
                for (const auto& [setting, entry] : eq)
                    d.push_back ({ ParamIDs::shp (k, setting), group, entry.first, { entry.second, k } });
            }

            d.push_back ({ ParamIDs::pitchEnvRange, "Pitch", "Envelope Range", { Field::pitchEnvRange, 0 } });
            d.push_back ({ ParamIDs::pitchKeytrack, "Pitch", "Keytrack", { Field::pitchKeytrack, 0 } });
            d.push_back ({ ParamIDs::seqVolMix, "Step Seq", "Vol Mix", { Field::stepSeqVolMix, 0 } });
            d.push_back ({ ParamIDs::voiceVowel, "Voice", "Vowel", { Field::voiceVowel, 0 } });
            d.push_back ({ ParamIDs::voiceSize, "Voice", "Size", { Field::voiceSize, 0 } });
            d.push_back ({ ParamIDs::voiceSharp, "Voice", "Sharp", { Field::voiceSharp, 0 } });
            d.push_back ({ ParamIDs::voiceMix, "Voice", "Mix", { Field::voiceMix, 0 } });
            d.push_back ({ ParamIDs::ampVolume, "Amp", "Volume", { Field::ampVolume, 0 } });
            d.push_back ({ ParamIDs::ampPan, "Amp", "Pan", { Field::ampPan, 0 } });

            // 0.25.0: the effects (whole-synth sources only).
            const std::pair<const char*, const char*> effects[] = {
                { "FX Delay", "Mix" }, { "FX Delay", "Feedback" }, { "FX Delay", "Tone" }, { "FX Delay", "To Reverb" },
                { "FX Reverb", "Mix" }, { "FX Reverb", "Size" }, { "FX Reverb", "Tone" }, { "FX Reverb", "Pre-Delay" },
                { "FX Mod", "Mix" }, { "FX Mod", "Depth" }, { "FX Mod", "Rate" }, { "FX Mod 2", "Mix" }, { "FX Mod 2", "Depth" },
                { "FX Mod 2", "Rate" }, { "FX Lo-Fi", "Mix" }, { "FX Lo-Fi", "Amount" },
                { "FX Insert A", "Wah Pedal" }, { "FX Insert B", "Wah Pedal" }, { "FX Insert C", "Wah Pedal" }, { "FX Insert D", "Wah Pedal" },
                { "FX Echoes", "Mix" }, { "FX Echoes", "Feedback" }, { "FX Echoes", "Age" },
                { "FX Crackle", "Rate" }, { "FX Crackle", "Cluster" }, { "FX Crackle", "Level" },
                { "FX Downpour", "Rain" }, { "FX Downpour", "Drops" }, { "FX Downpour", "Distance" }, { "FX Downpour", "Level" },
                { "FX Sirocco", "Level" }, { "FX Sirocco", "Detune" }, { "FX Sirocco", "Spread" },
                { "FX Infernal", "Drive" }, { "FX Infernal", "Mix" }, { "FX Infernal", "Noise" }, { "FX Infernal", "Feedback" },
                { "FX Afterglow", "Age" }, { "FX Afterglow", "Drift" }, { "FX Afterglow", "Ensemble" }, { "FX Afterglow", "Tape" },
                { "FX Lighttrail", "Length" }, { "FX Lighttrail", "Rise" }, { "FX Lighttrail", "Tone" }, { "FX Lighttrail", "Mix" },
                { "FX Blackhole", "Hold" }, { "FX Blackhole", "Pull" }, { "FX Blackhole", "Tone" }, { "FX Blackhole", "Mix" },
                { "FX Dilation", "Slow" }, { "FX Dilation", "Tone" }, { "FX Dilation", "Mix" },
                { "FX Remnant", "Mix" }, { "FX Remnant", "Tone" }, { "FX Remnant", "Taper" },
                { "FX Proximity", "Noise" }, { "FX Proximity", "Room" }, { "FX Proximity", "Close" },
                { "FX Haze", "Depth" }, { "FX Haze", "Doppler" }, { "FX Haze", "Whoosh" },
                { "FX Spectre", "Mix" }, { "FX Spectre", "Linger" }, { "FX Spectre", "Shift" },
                { "FX Leviathan", "Mix" }, { "FX Leviathan", "Growl" }, { "FX Leviathan", "Drift" },
                { "FX Nuclearspring", "Mix" }, { "FX Nuclearspring", "Drip" }, { "FX Nuclearspring", "Boing" },
                { "FX Bloom", "Amount" }, { "FX Bloom", "Resonance" }, { "FX Bloom", "Size" },
                { "FX Legion", "Size" }, { "FX Legion", "Spread" }, { "FX Legion", "Detune" },
                { "FX Overcharge", "Charge" }, { "FX Overcharge", "Glow" }, { "FX Overcharge", "Chaos" },
                { "FX Aftermath", "Seal" }, { "FX Aftermath", "Ring" }, { "FX Aftermath", "Hum" },
                { "FX Submerge", "Depth" }, { "FX Submerge", "Bubbles" }, { "FX Submerge", "Current" },
                { "FX Lockstep", "Amount" }, { "FX Lockstep", "Squeeze" }, { "FX Lockstep", "Stamp" },
                { "FX Colossus", "Size" }, { "FX Colossus", "Depth" }, { "FX Colossus", "Hall" },
                { "FX Canyon", "Amount" }, { "FX Canyon", "Size" }, { "FX Canyon", "Repeats" },
                { "FX Jack-In", "Amount" }, { "FX Jack-In", "Chaos" }, { "FX Jack-In", "Crush" },
                { "FX Sweep", "Amount" }, { "FX Sweep", "Resonance" }, { "FX Sweep", "Center" },
                { "FX Redline", "Throttle" }, { "FX Redline", "Throb" }, { "FX Redline", "Scream" },
                { "FX Freeze Tag", "Amount" }, { "FX Freeze Tag", "Tremble" }, { "FX Freeze Tag", "Caught" },
                { "FX Crossroads", "Amount" }, { "FX Crossroads", "Light" }, { "FX Crossroads", "Dark" },
                { "FX Gearworks", "Amount" }, { "FX Gearworks", "Metal" }, { "FX Gearworks", "Grind" },
                { "FX Ragtime", "Amount" }, { "FX Ragtime", "Swing" }, { "FX Ragtime", "Accent" },
                { "FX Sort", "Amount" }, { "FX Sort", "Edge" }, { "FX Sort", "Strike" },
                { "FX Wobble", "Amount" }, { "FX Wobble", "Talk" }, { "FX Wobble", "Resonance" },
                { "FX Runner", "Amount" }, { "FX Runner", "Accent" }, { "FX Runner", "Lift" },
                { "FX Press", "Amount" }, { "FX Press", "Speed" },
                { "FX Polymeter", "Amount" }, { "FX Polymeter", "Accent" }, { "FX Polymeter", "Lift" },
                { "FX Ornament", "Amount" },
                { "FX Trance Gate", "Mix" }, { "FX Trance Gate", "Gate" },
                { "FX Talkback", "Amount" }, { "FX Talkback", "Bend" }, { "FX Talkback", "Level" },
                { "FX Cartridge", "Amount" }, { "FX Cartridge", "Crunch" }, { "FX Cartridge", "Glitch" },
                { "FX Scratch", "Amount" }, { "FX Scratch", "Dirt" }, { "FX Scratch", "Mix" },
                { "FX Flip", "Amount" }, { "FX Flip", "Crunch" }, { "FX Flip", "Pump" },
                { "FX Insert A", "Wah Mix" }, { "FX Insert B", "Wah Mix" }, { "FX Insert C", "Wah Mix" }, { "FX Insert D", "Wah Mix" },
                { "FX Relentless", "Amount" }, { "FX Relentless", "Accent" }, { "FX Relentless", "Lift" },
                { "FX Closing In", "Amount" }, { "FX Closing In", "Growl" }, { "FX Closing In", "Strike" },
                { "FX Bloodrush", "Amount" }, { "FX Bloodrush", "Swing" }, { "FX Bloodrush", "Lift" },
                { "FX Dust", "Amount" }, { "FX Dust", "Crumble" }, { "FX Dust", "Ash" },
                { "FX Seven Seals", "Amount" }, { "FX Seven Seals", "Choir" }, { "FX Seven Seals", "Storm" },
                { "FX Sidekick", "Amount" }, { "FX Sidekick", "Cutoff" }, { "FX Sidekick", "Resonance" },
                { "FX War Drums", "Amount" }, { "FX War Drums", "Space" }, { "FX War Drums", "Level" },
                { "FX Ice And Fire", "Amount" }, { "FX Ice And Fire", "Air" }, { "FX Ice And Fire", "Crackle" },
                { "FX Zero G", "Amount" }, { "FX Zero G", "Rise" }, { "FX Zero G", "Drop" },
                { "FX Resleeve", "Amount" }, { "FX Resleeve", "Pitch" }, { "FX Resleeve", "Grit" } };
            static_assert (std::size (effects) == (size_t) numEffects);
            for (int k = 0; k < numEffects; ++k)
                d.push_back ({ effectIds[k], effects[k].first, effects[k].second, {}, k });
            return d;
        }();
        return list;
    }

    const Destination* find (const juce::String& parameterId)
    {
        for (const auto& d : all())
            if (d.parameterId == parameterId)
                return &d;
        return nullptr;
    }
}
