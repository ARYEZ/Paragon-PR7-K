// RESLEEVE (1.75.0, AERIUM's signature): at each turn the same notes jump into a new sleeve. Off or AMOUNT 0 bit for
// bit untouched; the turns fall on the bar lines AMOUNT sets (every 4, 2 or 1 bars) at two tempos and stopped; each
// sleeve does what it says to a tone (HEAVY an octave down, SYNTHETIC an octave up, SCARRED its odd harmonics);
// silence stays silent; the level is kept; back to rest bit for bit; in the plugin its parameters, matrix
// destinations, the SIGNATURE slot, MACRO 3 and its page.
#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/Resleeve.h"
#include "ui/RackSpecs.h"
#include "ui/ResleevePage.h"

#include <catch2/catch_test_macros.hpp>

#include <cmath>
#include <vector>

namespace
{
    constexpr double rate = 48000.0;
    constexpr int block = 512;
    using R = effects::Resleeve;

    struct Stereo
    {
        std::vector<float> l, r;
    };

    Stereo tone (double seconds, float hz, float level = 0.3f)
    {
        Stereo s;
        s.l.assign ((size_t) (seconds * rate), 0.0f);
        for (size_t i = 0; i < s.l.size(); ++i)
            s.l[i] = level * (float) std::sin (juce::MathConstants<double>::twoPi * hz * (double) i / rate);
        s.r = s.l;
        return s;
    }

    R::Settings fx (float amount, int sleeves = 2, float pitch = 1.0f, float tone = 0.0f, float grit = 0.6f, float glide = 0.1f)
    {
        R::Settings s;
        s.on = true;
        s.amount = amount;
        s.sleeves = sleeves;
        s.pitch = pitch;
        s.tone = tone;
        s.grit = grit;
        s.glide = glide;
        return s;
    }

    Stereo run (Stereo in, const R::Settings& s, double bpm = 120.0, bool stopped = false, R* use = nullptr)
    {
        R local;
        auto& e = use != nullptr ? *use : local;
        if (use == nullptr)
            e.prepare (rate, block);
        for (size_t start = 0; start < in.l.size(); start += block)
        {
            const auto n = juce::jmin ((size_t) block, in.l.size() - start);
            float* channels[] = { in.l.data() + start, in.r.data() + start };
            const auto ppq = stopped ? -1.0 : (double) start / rate * bpm / 60.0;
            e.process (juce::dsp::AudioBlock<float> (channels, 2, n), s, bpm, ppq);
        }
        return in;
    }

    size_t at (double beat, double bpm) { return (size_t) (beat * 60.0 / bpm * rate); }

    double power (const std::vector<float>& x, size_t from, size_t to)
    {
        double sum = 0.0;
        for (size_t i = from; i < to; ++i)
            sum += (double) x[i] * x[i];
        return sum / (double) juce::jmax ((size_t) 1, to - from);
    }
    double db (double p) { return 10.0 * std::log10 (p + 1.0e-30); }

    double toneDb (const std::vector<float>& x, double hz, size_t from, size_t to)
    {
        const auto w = juce::MathConstants<double>::twoPi * hz / rate;
        double re = 0.0, im = 0.0;
        for (size_t i = from; i < to; ++i)
        {
            re += x[i] * std::cos (w * (double) i);
            im -= x[i] * std::sin (w * (double) i);
        }
        return 20.0 * std::log10 (2.0 * std::sqrt (re * re + im * im) / (double) (to - from) + 1.0e-30);
    }

    // The middle half of bar `bar` (4 beats) at `bpm`.
    std::pair<size_t, size_t> middleOf (int bar, double bpm)
    {
        return { at (4.0 * bar + 1.0, bpm), at (4.0 * bar + 3.0, bpm) };
    }
}

TEST_CASE ("RESLEEVE: how often it turns, and which sleeve each turn holds", "[resleeve]")
{
    CHECK (R::barsEvery (0.1f) == 4);
    CHECK (R::barsEvery (0.5f) == 2);
    CHECK (R::barsEvery (0.9f) == 1);
    CHECK (R::sleevesIn (0) == 2);
    CHECK (R::sleevesIn (2) == 4);
    for (int t = 0; t < 8; ++t)
    {
        CHECK (R::sleeveFor (t, 0) == t % 2);
        CHECK (R::sleeveFor (t, 2) == t % 4);
    }
    CHECK (R::sleeveFor (0, 1) == 0);   // the first turn is always your own sound
    CHECK (R::glideSeconds (0.0f) > 0.004f);
    CHECK (R::glideSeconds (1.0f) < 0.26f);
    CHECK (R::heavyHz (1.0f) < R::heavyHz (0.0f));
    CHECK (R::thinHz (1.0f) > R::thinHz (0.0f));
}

TEST_CASE ("RESLEEVE: off or at 0 the sound passes untouched, bit for bit", "[resleeve]")
{
    const auto in = tone (4.0, 220.0f);
    auto off = fx (0.8f);
    off.on = false;
    const auto a = run (in, off);
    const auto b = run (in, fx (0.0f));
    CHECK (a.l == in.l);
    CHECK (a.r == in.r);
    CHECK (b.l == in.l);
    CHECK (b.r == in.r);
}

TEST_CASE ("RESLEEVE: every bar at full AMOUNT each sleeve takes its bar, at two tempos and stopped", "[resleeve]")
{
    for (const auto [bpm, stopped] : { std::pair { 120.0, false }, std::pair { 90.0, false }, std::pair { 120.0, true } })
    {
        INFO ("bpm " << bpm << (stopped ? " stopped" : ""));
        const auto out = run (tone (22.0 * 60.0 / bpm, 440.0f), fx (1.0f, 2), bpm, stopped);   // 5 bars and a beat
        // Bar 1: ORIGINAL (your sound), the note itself and nothing an octave away.
        {
            const auto [a, b] = middleOf (0, bpm);
            CHECK (toneDb (out.l, 440.0, a, b) > toneDb (out.l, 220.0, a, b) + 30.0);
        }
        // Bar 2: HEAVY: an octave down takes over.
        {
            const auto [a, b] = middleOf (1, bpm);
            CHECK (toneDb (out.l, 220.0, a, b) > toneDb (out.l, 440.0, a, b) + 10.0);
        }
        // Bar 3: SYNTHETIC: an octave up.
        {
            const auto [a, b] = middleOf (2, bpm);
            CHECK (toneDb (out.l, 880.0, a, b) > toneDb (out.l, 440.0, a, b) + 10.0);
        }
        // Bar 4: SCARRED: the note driven, its third harmonic grown far over the plain tone's.
        {
            const auto [a, b] = middleOf (3, bpm);
            CHECK (toneDb (out.l, 1320.0, a, b) > toneDb (out.l, 440.0, a, b) - 25.0);
            CHECK (toneDb (out.l, 440.0, a, b) > toneDb (out.l, 220.0, a, b) + 20.0);
        }
        // Bar 5: back to ORIGINAL.
        {
            const auto [a, b] = middleOf (4, bpm);
            CHECK (toneDb (out.l, 440.0, a, b) > toneDb (out.l, 880.0, a, b) + 30.0);
        }
    }
}

TEST_CASE ("RESLEEVE: lower AMOUNTS turn every 2 and every 4 bars", "[resleeve]")
{
    const auto bpm = 120.0;
    const auto heavyIn = [&] (const Stereo& out, int bar)
    {
        const auto [a, b] = middleOf (bar, bpm);
        // At 0.3 the sleeve is a 30% blend (its octave down about 7 dB under the note); ORIGINAL has none at all.
        return toneDb (out.l, 220.0, a, b) > toneDb (out.l, 440.0, a, b) - 12.0;
    };
    {
        const auto out = run (tone (17.0, 440.0f), fx (0.5f, 0), bpm);   // 2 sleeves, every 2 bars
        CHECK (! heavyIn (out, 0));
        CHECK (! heavyIn (out, 1));
        CHECK (heavyIn (out, 2));
        CHECK (heavyIn (out, 3));
        CHECK (! heavyIn (out, 4));
    }
    {
        const auto out = run (tone (17.0, 440.0f), fx (0.3f, 0), bpm);   // every 4 bars
        for (int bar = 0; bar < 4; ++bar)
            CHECK (! heavyIn (out, bar));
        for (int bar = 4; bar < 8; ++bar)
            CHECK (heavyIn (out, bar));
    }
}

TEST_CASE ("RESLEEVE: silence stays silent", "[resleeve]")
{
    Stereo in;
    in.l.assign ((size_t) (8.0 * rate), 0.0f);
    in.r = in.l;
    const auto out = run (in, fx (1.0f, 2));
    for (size_t i = 0; i < out.l.size(); ++i)
    {
        REQUIRE (out.l[i] == 0.0f);
        REQUIRE (out.r[i] == 0.0f);
    }
}

TEST_CASE ("RESLEEVE: the level stays near the sound's in every sleeve", "[resleeve]")
{
    const auto bpm = 120.0;
    const auto in = tone (10.0, 330.0f);
    const auto out = run (in, fx (1.0f, 2), bpm);
    for (int bar = 1; bar < 4; ++bar)   // after the level keeper's first second
    {
        INFO ("bar " << bar);
        const auto [a, b] = middleOf (bar, bpm);
        CHECK (std::abs (db (power (out.l, a, b)) - db (power (in.l, a, b))) < 3.0);
        for (const auto x : out.l)
            REQUIRE (std::isfinite (x));
    }
}

TEST_CASE ("RESLEEVE: back to 0 it rests, and passes the sound untouched again", "[resleeve]")
{
    R e;
    e.prepare (rate, block);
    run (tone (4.0, 330.0f), fx (1.0f, 2), 120.0, false, &e);
    CHECK (! e.isResting());
    run (tone (2.0, 330.0f), fx (0.0f, 2), 120.0, false, &e);
    CHECK (e.isResting());
    const auto in = tone (2.0, 330.0f);
    const auto out = run (in, fx (0.0f, 2), 120.0, false, &e);
    CHECK (out.l == in.l);
}

TEST_CASE ("RESLEEVE in the plugin: parameters, matrix destinations, the SIGNATURE slot, MACRO 3 and its page", "[resleeve][plugin]")
{
    for (const auto* id : { ParamIDs::resleeveAmount, ParamIDs::resleevePitch, ParamIDs::resleeveGrit })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Resleeve");
    }
    CHECK (signatureNames().contains ("RESLEEVE"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, rate, block);
    processor.prepareToPlay (rate, block);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::resleeveOn, 1.0f);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::resleeveAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    for (int b = 0; b < 50; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getResleeve().isResting());   // MACRO 3 at its left: untouched
    set (ParamIDs::macros[2], 1.0f);
    for (int b = 0; b < 600; ++b)   // about 6.4 s: past three bar lines with the song stopped (its own count, 120 BPM)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getResleeveSettings().amount > 0.99f);
    CHECK (processor.getResleeve().getSwaps() >= 2);
    CHECK (processor.getResleeve().getBarsEvery() == 1);
    CHECK (std::isfinite (buffer.getMagnitude (0, block)));

    ResleevePage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 7);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
