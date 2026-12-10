// SEVEN SEALS (1.64.0, RAPTURE's signature): seven stages over one knob. The seals by AMOUNT; off or AMOUNT 0 bit for
// bit untouched; each seal doing its own thing as it opens (RUMBLE's lows, DARKNESS's top, QUAKE's wandering pitch,
// TRUMPETS' octave, CHOIR's vowel, STORM's tail, JUDGMENT's thunder on the bar lines at two tempos); the level kept;
// silence stays silent; back to rest bit for bit; in the plugin its parameters, matrix destinations, the SIGNATURE slot
// and page.
#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/SevenSeals.h"
#include "ui/RackSpecs.h"
#include "ui/SevenSealsPage.h"

#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <cmath>
#include <vector>

namespace
{
    constexpr double rate = 48000.0;
    constexpr int block = 512;
    using Seals = effects::SevenSeals;

    struct Stereo
    {
        std::vector<float> l, r;
    };

    // A saw (or sine) at hz, both sides, `seconds` long, then silence to `total`.
    Stereo tone (float hz, double seconds, double total, bool saw = true, float level = 0.3f)
    {
        Stereo s;
        const auto n = (size_t) (total * rate), on = (size_t) (seconds * rate);
        s.l.assign (n, 0.0f);
        double phase = 0.0;
        for (size_t i = 0; i < on; ++i)
        {
            s.l[i] = level * (saw ? (float) (2.0 * phase - 1.0) : (float) std::sin (juce::MathConstants<double>::twoPi * phase));
            phase += hz / rate;
            if (phase >= 1.0)
                phase -= 1.0;
        }
        s.r = s.l;
        return s;
    }

    Seals::Settings sealed (float amount)
    {
        Seals::Settings s;
        s.on = true;
        s.amount = amount;
        return s;
    }

    // Runs the effect over the whole signal in blocks; AMOUNT jumps straight there (the effect smooths it), the song
    // playing from beat 0 at bpm (ppq < 0: stopped).
    Stereo run (Stereo in, const Seals::Settings& s, double bpm = 120.0, bool playing = true, Seals* use = nullptr)
    {
        Seals local;
        auto& fx = use != nullptr ? *use : local;
        if (use == nullptr)
        {
            fx.prepare (rate, block);
            fx.seedRandom (1);
        }
        for (size_t start = 0; start < in.l.size(); start += block)
        {
            const auto n = juce::jmin ((size_t) block, in.l.size() - start);
            float* channels[] = { in.l.data() + start, in.r.data() + start };
            juce::dsp::AudioBlock<float> b (channels, 2, n);
            fx.process (b, s, bpm, playing ? (double) start / rate * bpm / 60.0 : -1.0);
        }
        return in;
    }

    double power (const std::vector<float>& x, size_t from, size_t to)
    {
        double sum = 0.0;
        for (auto i = from; i < to; ++i)
            sum += (double) x[i] * x[i];
        return sum / (double) juce::jmax ((size_t) 1, to - from);
    }
    double db (double p) { return 10.0 * std::log10 (p + 1.0e-20); }

    // Power below / above a cutoff, from two one-poles (enough to compare like with like).
    double band (const std::vector<float>& x, size_t from, size_t to, float hz, bool low)
    {
        const auto c = 1.0f - std::exp (-juce::MathConstants<float>::twoPi * hz / (float) rate);
        float a = 0.0f, b = 0.0f;
        double sum = 0.0;
        for (size_t i = 0; i < to; ++i)
        {
            a += (x[i] - a) * c;
            b += (a - b) * c;
            if (i >= from)
            {
                const auto v = low ? b : x[i] - b;
                sum += (double) v * v;
            }
        }
        return sum / (double) (to - from);
    }

    // Power at one frequency (Goertzel).
    double at (const std::vector<float>& x, size_t from, size_t to, double hz)
    {
        const auto w = juce::MathConstants<double>::twoPi * hz / rate;
        const auto c = 2.0 * std::cos (w);
        double s1 = 0.0, s2 = 0.0;
        for (auto i = from; i < to; ++i)
        {
            const auto s0 = x[i] + c * s1 - s2;
            s2 = s1;
            s1 = s0;
        }
        return (s1 * s1 + s2 * s2 - c * s1 * s2) / std::pow ((double) (to - from), 2.0);
    }
}

TEST_CASE ("SEVEN SEALS: each seal opens over its own seventh of AMOUNT", "[sevenseals]")
{
    CHECK (Seals::sealsOpen (0.0f) == 0);
    CHECK (Seals::sealsOpen (0.01f) == 1);
    CHECK (Seals::sealsOpen (1.0f / 7.0f) == 1);
    CHECK (Seals::sealsOpen (3.0f / 7.0f) == 3);
    CHECK (Seals::sealsOpen (1.0f) == 7);
    CHECK_THAT (Seals::sealOpen (0.5f, 3), Catch::Matchers::WithinAbs (0.5, 1.0e-5));
    CHECK (Seals::sealOpen (0.5f, 4) == 0.0f);
    CHECK (Seals::sealOpen (1.0f, 6) == 1.0f);
    CHECK (Seals::sealNames.size() == Seals::numSeals);
}

TEST_CASE ("SEVEN SEALS: off or AMOUNT 0 changes nothing, bit for bit", "[sevenseals]")
{
    const auto in = tone (220.0f, 1.0, 1.0);
    auto off = sealed (1.0f);
    off.on = false;
    CHECK (run (in, off).l == in.l);
    CHECK (run (in, sealed (0.0f)).r == in.r);
    CHECK (run (in, sealed (0.0005f)).l == in.l);
}

TEST_CASE ("SEVEN SEALS: each seal does its own thing as it opens", "[sevenseals]")
{
    const auto from = (size_t) (0.5 * rate), to = (size_t) (1.9 * rate);
    const auto saw = tone (220.0f, 2.0, 2.0);
    const auto stage = [&] (int k) { return run (saw, sealed ((float) k / 7.0f)); };
    const auto s0 = stage (0), s1 = stage (1), s2 = stage (2), s3 = stage (3), s4 = stage (4), s5 = stage (5), s6 = stage (6);

    // 1. RUMBLE: the lows under the saw's fundamental come up.
    CHECK (db (band (s1.l, from, to, 60.0f, true)) > db (band (s0.l, from, to, 60.0f, true)) + 10.0);
    // 2. DARKNESS: the top falls well away (the saw's 25th harmonic, 5.5 kHz, against its fundamental).
    CHECK (db (at (s2.l, from, to, 5500.0) / at (s2.l, from, to, 220.0)) < db (at (s1.l, from, to, 5500.0) / at (s1.l, from, to, 220.0)) - 15.0);
    // 3. QUAKE: the saw's fundamental smeared off its pitch (less of the steady 220 Hz in short windows), the level kept.
    {
        auto steady2 = 0.0, steady3 = 0.0;
        for (size_t w = from; w + 4800 < to; w += 4800)
        {
            steady2 += at (s2.l, w, w + 4800, 220.0) / power (s2.l, w, w + 4800);
            steady3 += at (s3.l, w, w + 4800, 220.0) / power (s3.l, w, w + 4800);
        }
        CHECK (steady3 < steady2 * 0.97);
    }
    // 4. TRUMPETS: on a pure sine, the octave above (which it hadn't) comes in.
    {
        const auto sine = tone (220.0f, 2.0, 2.0, false, 0.3f);
        auto three = sealed (3.0f / 7.0f), four = sealed (4.0f / 7.0f);
        three.quake = four.quake = 0.0f;
        const auto a3 = run (sine, three), a4 = run (sine, four);
        CHECK (db (at (a4.l, from, to, 440.0) / at (a4.l, from, to, 220.0)) > db (at (a3.l, from, to, 440.0) / at (a3.l, from, to, 220.0)) + 20.0);
        CHECK (db (at (a4.l, from, to, 440.0) / at (a4.l, from, to, 220.0)) > -25.0);
    }
    // 6. STORM: after the saw stops, the storm rings on where the fifth stage leaves almost nothing.
    {
        const auto cut = tone (220.0f, 1.0, 2.5);
        const auto five = run (cut, sealed (5.0f / 7.0f)), six = run (cut, sealed (6.0f / 7.0f));
        const auto tailFrom = (size_t) (1.9 * rate), tailTo = (size_t) (2.3 * rate);   // past the rumble's fall
        CHECK (db (power (six.l, tailFrom, tailTo)) > db (power (five.l, tailFrom, tailTo)) + 20.0);
        CHECK (db (power (six.l, tailFrom, tailTo)) > db (power (cut.l, 0, (size_t) rate)) - 40.0);
    }
    // 5. CHOIR: the sound's shape changes (the vowel's formants) against the fourth stage.
    {
        auto difference = 0.0;
        for (int b = 0; b < 8; ++b)
        {
            const auto hz = 300.0f * std::pow (2.0f, (float) b * 0.5f);
            difference += std::abs (db (band (s5.l, from, to, hz, false)) - db (band (s4.l, from, to, hz, false)));
        }
        CHECK (difference > 3.0);
    }
    // 7. JUDGMENT: driven: a pure sine grows a 3rd harmonic it didn't have at the sixth stage.
    {
        const auto sine = tone (220.0f, 2.0, 2.0, false, 0.3f);
        auto six = sealed (6.0f / 7.0f), seven = sealed (1.0f);
        six.storm = seven.storm = 0.0f;
        six.choir = seven.choir = 0.0f;
        six.trumpets = seven.trumpets = 0.0f;
        six.quake = seven.quake = 0.0f;
        seven.thunder = 0.0f;
        const auto a6 = run (sine, six), a7 = run (sine, seven);
        CHECK (db (at (a7.l, from, to, 660.0) / at (a7.l, from, to, 220.0)) > db (at (a6.l, from, to, 660.0) / at (a6.l, from, to, 220.0)) + 10.0);
    }
    const auto full = run (saw, sealed (1.0f));
    CHECK (std::isfinite (power (full.l, 0, full.l.size())));
}

TEST_CASE ("SEVEN SEALS: JUDGMENT's thunder strikes on the bar lines, at two tempos and stopped", "[sevenseals]")
{
    for (const auto bpm : { 120.0, 96.0 })
    {
        const auto barSamples = (size_t) (4.0 * 60.0 / bpm * rate);
        const auto in = tone (440.0f, 3.2 * barSamples / rate, 3.2 * barSamples / rate, false, 0.2f);
        Seals fx;
        fx.prepare (rate, block);
        fx.seedRandom (1);
        auto settings = sealed (1.0f);
        settings.storm = 0.0f;
        const auto out = run (in, settings, bpm, true, &fx);
        CHECK (fx.getStrikes() >= 2);
        // Bars 2 and 3: the lows (under 90 Hz) jump just after the line against just before it.
        for (const auto bar : { (size_t) 2, (size_t) 3 })
        {
            const auto line = bar * barSamples;
            const auto after = band (out.l, line + 200, line + 9600, 90.0f, true);
            const auto before = band (out.l, line - 9600, line - 200, 90.0f, true);
            CHECK (db (after) > db (before) + 6.0);
        }
    }
    // Stopped: its own count from where it is (the first bar line 2 s in at 120 BPM).
    {
        const auto in = tone (440.0f, 3.0, 3.0, false, 0.2f);
        Seals fx;
        fx.prepare (rate, block);
        fx.seedRandom (1);
        run (in, sealed (1.0f), 120.0, false, &fx);
        CHECK (fx.getStrikes() == 1);
    }
}

TEST_CASE ("SEVEN SEALS: the level is kept and silence stays silent", "[sevenseals]")
{
    // A chord of saws: within 3 dB at every stage.
    Stereo chord = tone (220.0f, 3.0, 3.0, true, 0.15f);
    for (const auto hz : { 277.18f, 329.63f })
    {
        const auto t = tone (hz, 3.0, 3.0, true, 0.15f);
        for (size_t i = 0; i < chord.l.size(); ++i)
            chord.l[i] = chord.r[i] = chord.l[i] + t.l[i];
    }
    const auto from = (size_t) (1.5 * rate), to = (size_t) (2.9 * rate);
    const auto dry = db (power (chord.l, from, to));
    for (int k = 1; k <= 7; ++k)
    {
        auto s = sealed ((float) k / 7.0f);
        s.thunder = 0.0f;
        const auto out = run (chord, s);
        INFO ("seals " << k);
        CHECK (std::abs (db (power (out.l, from, to)) - dry) < 3.0);
    }
    // Silence in: exactly silence out, everything open.
    Stereo silence;
    silence.l.assign ((size_t) (3.0 * rate), 0.0f);
    silence.r = silence.l;
    const auto out = run (silence, sealed (1.0f));
    CHECK (out.l == silence.l);
    CHECK (out.r == silence.r);
}

TEST_CASE ("SEVEN SEALS: back to 0 it rests, and passes the sound untouched again", "[sevenseals]")
{
    Seals fx;
    fx.prepare (rate, block);
    fx.seedRandom (1);
    const auto in = tone (220.0f, 1.5, 1.5);
    run (in, sealed (1.0f), 120.0, true, &fx);
    CHECK_FALSE (fx.isResting());
    // AMOUNT 0 over silence until the storm has died, then the tone again: untouched.
    Stereo quiet;
    quiet.l.assign ((size_t) (16.0 * rate), 0.0f);
    quiet.r = quiet.l;
    run (quiet, sealed (0.0f), 120.0, true, &fx);
    CHECK (fx.isResting());
    CHECK (run (in, sealed (0.0f), 120.0, true, &fx).l == in.l);
}

TEST_CASE ("SEVEN SEALS in the plugin: parameters, matrix destinations, the SIGNATURE slot and its page", "[sevenseals][plugin]")
{
    for (const auto* id : { ParamIDs::sealsAmount, ParamIDs::sealsChoir, ParamIDs::sealsStorm })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Seven Seals");
    }
    CHECK (signatureNames().contains ("SEVEN SEALS"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, rate, block);
    processor.prepareToPlay (rate, block);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::sealsOn, 1.0f);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::sealsAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    CHECK (signatureOn (processor, signatureNames().indexOf ("SEVEN SEALS")));
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    for (int b = 0; b < 50; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getSevenSeals().isResting());   // MACRO 3 at its left: untouched
    set (ParamIDs::macros[2], 1.0f);
    for (int b = 0; b < 100; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getSevenSealsSettings().amount > 0.99f);
    CHECK (processor.getSevenSeals().getAmount() > 0.9f);
    CHECK (std::isfinite (buffer.getMagnitude (0, block)));

    SevenSealsPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 8);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}

