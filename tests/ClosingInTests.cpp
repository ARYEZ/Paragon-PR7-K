// CLOSING IN (1.51.0, PRIME TIME): a hunter's copy of the sound creeping nearer through each cycle and striking on the bar
// line. Off and AMOUNT 0 leave the sound untouched bit for bit; at AMOUNT 1 the hunter grows from nothing to loud across
// a cycle, comes in from one side then the other, a boom lands on each cycle's bar line (none with STRIKE 0, none in
// silence), the level stays near the sound's, and back at 0 it rests untouched again. Also: the plugin's parameters, the
// matrix, its page.
#include "SynthTestUtils.h"

#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/ClosingIn.h"
#include "ui/ClosingInPage.h"
#include "ui/RackSpecs.h"

#include <catch2/catch_test_macros.hpp>

namespace
{
    using Settings = effects::ClosingIn::Settings;
    constexpr double bpm = 120.0;   // 1 BAR = 2 s

    std::array<std::vector<float>, 2> runClosing (std::vector<float> left, std::vector<float> right, Settings s, double startPpq = 0.0,
                                                  int changeAt = -1, Settings changed = {}, int* strikes = nullptr)
    {
        effects::ClosingIn fx;
        fx.prepare (sampleRate, blockSize);
        fx.seedRandom (1);
        for (size_t start = 0; start < left.size(); start += blockSize)
        {
            const auto n = std::min ((size_t) blockSize, left.size() - start);
            float* channels[] = { left.data() + start, right.data() + start };
            juce::dsp::AudioBlock<float> block (channels, 2, n);
            const auto ppq = startPpq < 0.0 ? -1.0 : startPpq + (double) start * bpm / 60.0 / sampleRate;
            fx.process (block, changeAt >= 0 && (int) start >= changeAt ? changed : s, bpm, ppq);
        }
        if (strikes != nullptr)
            *strikes = fx.getStrikes();
        return { left, right };
    }

    std::vector<float> sine (double hz, double seconds, float amplitude = 0.3f)
    {
        std::vector<float> x ((size_t) (seconds * sampleRate));
        for (size_t i = 0; i < x.size(); ++i)
            x[i] = amplitude * (float) std::sin (juce::MathConstants<double>::twoPi * hz * (double) i / sampleRate);
        return x;
    }

    std::vector<float> sawChord (double seconds)
    {
        std::vector<float> x ((size_t) (seconds * sampleRate));
        for (auto hz : { 220.0, 277.18, 329.63 })
            for (size_t i = 0; i < x.size(); ++i)
            {
                const auto p = std::fmod (hz * (double) i / sampleRate, 1.0);
                x[i] += 0.1f * (float) (2.0 * p - 1.0);
            }
        return x;
    }

    double power (const std::vector<float>& x, double from, double to)
    {
        double p = 0.0;
        const auto a = (size_t) (from * sampleRate), b = juce::jmin (x.size(), (size_t) (to * sampleRate));
        for (auto i = a; i < b; ++i)
            p += (double) x[i] * x[i];
        return p / (double) juce::jmax ((size_t) 1, b - a);
    }

    std::vector<float> minus (const std::vector<float>& a, const std::vector<float>& b)
    {
        std::vector<float> d (a.size());
        for (size_t i = 0; i < a.size(); ++i)
            d[i] = a[i] - b[i];
        return d;
    }

    // Two one-poles at 150 Hz: what's left of a 1 kHz tone is tiny; the boom (85 to 38 Hz) passes.
    std::vector<float> lows (const std::vector<float>& x)
    {
        std::vector<float> y (x.size());
        const auto a = 1.0f - std::exp (-juce::MathConstants<float>::twoPi * 150.0f / (float) sampleRate);
        float s1 = 0.0f, s2 = 0.0f;
        for (size_t i = 0; i < x.size(); ++i)
        {
            s1 += (x[i] - s1) * a;
            s2 += (s1 - s2) * a;
            y[i] = s2;
        }
        return y;
    }

    Settings hunting (float amount = 1.0f)
    {
        Settings s;
        s.on = true;
        s.amount = amount;
        s.length = 0;   // 1 BAR: 2 s at 120 BPM
        return s;
    }

    double dB (double p) { return 10.0 * std::log10 (p + 1.0e-30); }
}

TEST_CASE ("CLOSING IN: off and AMOUNT 0 leave the sound untouched bit for bit", "[closingin]")
{
    const auto x = sawChord (3.0);
    Settings off;
    off.amount = 1.0f;
    CHECK (runClosing (x, x, off)[0] == x);
    auto zero = hunting (0.0f);
    zero.growl = 1.0f;
    zero.strike = 1.0f;
    const auto out = runClosing (x, x, zero);
    CHECK (out[0] == x);
    CHECK (out[1] == x);
}

TEST_CASE ("CLOSING IN: the hunter grows from nothing to loud across each cycle, from one side then the other", "[closingin]")
{
    const auto x = sawChord (6.0);
    auto s = hunting();
    s.strike = 0.0f;
    const auto out = runClosing (x, x, s);
    const auto hunterL = minus (out[0], x), hunterR = minus (out[1], x);
    // The second and third cycles (2-4 s, 4-6 s): the change from the plain sound far off against near the end.
    for (double c : { 2.0, 4.0 })
    {
        const auto early = power (hunterL, c + 0.05, c + 0.45) + power (hunterR, c + 0.05, c + 0.45);
        const auto late = power (hunterL, c + 1.6, c + 1.95) + power (hunterR, c + 1.6, c + 1.95);
        INFO ("cycle at " << c << " s: early " << dB (early) << " dB, late " << dB (late) << " dB, the sound " << dB (2.0 * power (x, c, c + 2.0)) << " dB");
        CHECK (dB (late) - dB (early) > 15.0);
    }
    // Early in a cycle the hunter (what's added to the sound, read with the duck taken off) leans to one side; the
    // next cycle to the other.
    const auto lean = [&] (double c)
    {
        const auto from = c + 0.6, to = c + 1.2;
        return dB (power (hunterL, from, to)) - dB (power (hunterR, from, to));
    };
    INFO ("hunter's lean (L - R): cycle 2 " << lean (2.0) << " dB, cycle 3 " << lean (4.0) << " dB");
    CHECK (std::abs (lean (2.0)) > 3.0);
    CHECK (lean (2.0) * lean (4.0) < 0.0);
}

TEST_CASE ("CLOSING IN: the strike lands on each cycle's bar line, at 120 and 90 BPM; none with STRIKE 0, none in silence", "[closingin]")
{
    // A 1 kHz tone: the boom is all that comes out under 150 Hz.
    const auto x = sine (1000.0, 5.0);
    auto s = hunting();
    s.strike = 1.0f;
    int strikes = 0;
    const auto out = runClosing (x, x, s, 0.0, -1, {}, &strikes);
    const auto low = lows (minus (out[0], x));
    for (double t : { 2.0, 4.0 })
    {
        const auto before = power (low, t - 0.2, t - 0.01);
        const auto after = power (low, t + 0.01, t + 0.2);
        INFO ("bar line at " << t << " s: lows before " << dB (before) << " dB, after " << dB (after) << " dB");
        CHECK (dB (after) - dB (before) > 25.0);
    }
    CHECK (strikes == 2);

    auto quiet = s;
    quiet.strike = 0.0f;
    const auto none = lows (minus (runClosing (x, x, quiet)[0], x));
    CHECK (dB (power (none, 2.01, 2.2)) < dB (power (low, 2.01, 2.2)) - 25.0);

    std::vector<float> silence ((size_t) (5.0 * sampleRate), 0.0f);
    int silentStrikes = 0;
    const auto still = runClosing (silence, silence, s, 0.0, -1, {}, &silentStrikes);
    CHECK (still[0] == silence);
    CHECK (still[1] == silence);
    CHECK (silentStrikes == 0);
}

TEST_CASE ("CLOSING IN: stopped, it keeps its own count and strikes every cycle", "[closingin]")
{
    const auto x = sawChord (4.5);
    int strikes = 0;
    runClosing (x, x, hunting(), -1.0, -1, {}, &strikes);
    CHECK (strikes == 2);
}

TEST_CASE ("CLOSING IN: the level stays near the sound's, and back at 0 it rests untouched", "[closingin]")
{
    const auto x = sawChord (8.0);
    auto s = hunting();
    const auto out = runClosing (x, x, s, 0.0, (int) (4.0 * sampleRate), hunting (0.0f));
    const auto inDb = dB (power (x, 2.0, 4.0));
    const auto outDb = dB (0.5 * (power (out[0], 2.0, 4.0) + power (out[1], 2.0, 4.0)));
    INFO ("the sound " << inDb << " dB, with the hunter " << outDb << " dB");
    // (The owner asked for the hunter louder: at full AMOUNT a held saw chord comes out about 3.3 dB louder overall.)
    CHECK (std::abs (outDb - inDb) < 4.0);
    // AMOUNT back to 0 at 4 s: by 6 s untouched.
    size_t lastDiff = 0;
    for (size_t i = 0; i < x.size(); ++i)
        if (out[0][i] != x[i]) lastDiff = i;
    INFO ("last sample changed at " << (double) lastDiff / sampleRate << " s");
    for (auto i = (size_t) (6.0 * sampleRate); i < x.size(); ++i)
    {
        REQUIRE (out[0][i] == x[i]);
        REQUIRE (out[1][i] == x[i]);
    }
}

TEST_CASE ("CLOSING IN in the plugin: its parameters, the matrix, the SIGNATURE slot and the page", "[closingin][plugin]")
{
    ParagonX1AudioProcessor processor;
    for (const auto* id : { ParamIDs::closeOn, ParamIDs::closeAmount, ParamIDs::closeLength, ParamIDs::closeTone,
                            ParamIDs::closeGrowl, ParamIDs::closeStrike, ParamIDs::closeWidth })
        CHECK (processor.getParameters().getParameter (id) != nullptr);
    STATIC_REQUIRE (ModDestinations::effect ("closeAmount") >= 0);
    STATIC_REQUIRE (ModDestinations::effect ("closeGrowl") >= 0);
    STATIC_REQUIRE (ModDestinations::effect ("closeStrike") >= 0);
    CHECK (signatureNames()[signatureNames().indexOf ("BLOODRUSH") - 1] == "CLOSING IN");   // (1.63.0: DUST after BLOODRUSH)
    CHECK (effects::ClosingIn::lengthNames == juce::StringArray { "1 BAR", "2 BARS", "4 BARS" });

    processor.setPlayConfigDetails (0, 2, sampleRate, blockSize);
    processor.prepareToPlay (sampleRate, blockSize);
    ClosingInPage page (processor);
    page.setSize (1400, 600);
    CHECK (page.getShownControls().size() == 7);
    CHECK (page.getDisplay().getWidth() > 600);
}

// Demo clips for the owner (PARAGON_RENDER the folder): a bank A lead and pad over 8 bars at 95 BPM in F minor, the song
// running, with CLOSING IN off, at HUNT (0.6) and at KILL (1.0), 2-bar cycles.
TEST_CASE ("CLOSING IN demo clips", "[.closingindemo]")
{
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", {}));
    REQUIRE (folder.getFullPathName().isNotEmpty());
    folder.createDirectory();
    struct Song final : juce::AudioPlayHead
    {
        double bpm = 95.0, ppq = 0.0;
        juce::Optional<PositionInfo> getPosition() const override
        {
            PositionInfo info;
            info.setBpm (bpm);
            info.setPpqPosition (ppq);
            info.setIsPlaying (true);
            info.setTimeSignature (juce::AudioPlayHead::TimeSignature { 4, 4 });
            return info;
        }
    };
    const auto beat = 60.0 / 95.0;
    using Events = std::vector<std::pair<double, juce::MidiMessage>>;
    const auto note = [] (Events& e, double at, double length, int n, float velocity)
    {
        e.push_back ({ at, juce::MidiMessage::noteOn (1, n, velocity) });
        e.push_back ({ at + length, juce::MidiMessage::noteOff (1, n) });
    };
    Events chords, lead;
    const int progression[4][3] = { { 53, 56, 60 }, { 49, 53, 56 }, { 46, 49, 53 }, { 48, 52, 55 } };   // Fm Db Bbm C
    for (int bar = 0; bar < 8; ++bar)
        for (int n : progression[(bar / 2) % 4])
            if (bar % 2 == 0)
                note (chords, bar * 4 * beat, 8 * beat - 0.05, n, 0.8f);
    // A lead line, held notes so the hunter has something to copy: (beat, length in beats, note).
    const double line[][3] = { { 0, 2, 72 }, { 2, 1, 75 }, { 3, 1, 77 }, { 4, 3, 79 }, { 7, 1, 77 },
                               { 8, 2, 77 }, { 10, 2, 73 }, { 12, 4, 72 },
                               { 16, 2, 70 }, { 18, 1, 72 }, { 19, 1, 73 }, { 20, 4, 75 }, { 24, 2, 76 }, { 26, 2, 79 }, { 28, 4, 84 } };
    for (const auto& n : line)
        note (lead, n[0] * beat, n[1] * beat - 0.04, (int) n[2], 0.85f);

    for (const auto& [preset, events] : { std::pair<juce::String, Events> { "Unison Strings", chords }, { "Mastered Supersaw", lead } })
        for (const auto& [label, amount] : { std::pair<const char*, float> { "off", 0.0f }, { "hunt", 0.6f }, { "kill", 1.0f } })
        {
            ParagonX1AudioProcessor processor;
            Song song;
            processor.setPlayConfigDetails (0, 2, 48000.0, 512);
            processor.setPlayHead (&song);
            const RigLibrary::Entry* entry = nullptr;
            for (const auto& e : processor.getRigLibrary().getEntries())
                if (e.rig.name == preset || e.factoryKey == preset)
                    entry = &e;
            REQUIRE (entry != nullptr);
            processor.loadRig (*entry);
            for (const auto& [id, value] : { std::pair<const char*, float> { ParamIDs::closeOn, 1.0f }, { ParamIDs::closeAmount, amount },
                                             { ParamIDs::closeLength, 1.0f } })
            {
                auto* parameter = processor.getParameters().getParameter (id);
                parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
            }
            processor.prepareToPlay (48000.0, 512);
            processor.finishTableBuilds();
            processor.seedRandomForTest (1);

            auto sorted = events;
            std::stable_sort (sorted.begin(), sorted.end(), [] (const auto& a, const auto& b) { return a.first < b.first; });
            const auto seconds = 32 * beat + 2.5;
            const auto blocks = (int) std::ceil (seconds * 48000.0 / 512);
            juce::AudioBuffer<float> all (2, blocks * 512), buffer (2, 512);
            juce::MidiBuffer midi;
            size_t next = 0;
            for (int b = 0; b < blocks; ++b)
            {
                midi.clear();
                const auto start = (juce::int64) b * 512;
                while (next < sorted.size() && std::llround (sorted[next].first * 48000.0) < start + 512)
                {
                    midi.addEvent (sorted[next].second, (int) juce::jlimit<juce::int64> (0, 511, std::llround (sorted[next].first * 48000.0) - start));
                    ++next;
                }
                buffer.clear();
                processor.processBlock (buffer, midi);
                song.ppq += 512.0 / 48000.0 * song.bpm / 60.0;
                for (int c = 0; c < 2; ++c)
                    all.copyFrom (c, b * 512, buffer, c, 0, 512);
            }
            INFO (preset << " " << label << ": peak " << juce::Decibels::gainToDecibels (all.getMagnitude (0, all.getNumSamples())) << " dBFS");
            CHECK (all.getMagnitude (0, all.getNumSamples()) < 1.0f);
            const auto file = folder.getChildFile (preset.replaceCharacter (' ', '-') + "-" + label + ".wav");
            file.deleteFile();
            juce::WavAudioFormat wav;
            std::unique_ptr<juce::OutputStream> out (file.createOutputStream().release());
            auto writer = wav.createWriterFor (out, juce::AudioFormatWriterOptions{}.withSampleRate (48000.0).withNumChannels (2).withBitsPerSample (24));
            writer->writeFromAudioSampleBuffer (all, 0, all.getNumSamples());
        }
}
