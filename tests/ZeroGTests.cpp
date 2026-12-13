// ZERO G (1.74.0, OASIS' signature): the sound floats at the end of every cycle and lands on the bar line. Off or
// AMOUNT 0 bit for bit untouched; the float falls where AMOUNT puts it, following the song at two tempos and its own
// count when stopped; the lows fall away and the sound rises RISE's semitones; the landing booms on the bar line and
// pumps the next bar; silence stays silent; the level is kept; back to rest bit for bit; in the plugin its parameters,
// matrix destinations, the SIGNATURE slot, MACRO 3 and its page.
#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/ZeroG.h"
#include "ui/RackSpecs.h"
#include "ui/ZeroGPage.h"

#include <catch2/catch_test_macros.hpp>

#include <cmath>
#include <vector>

namespace
{
    constexpr double rate = 48000.0;
    constexpr int block = 512;
    using Z = effects::ZeroG;

    struct Stereo
    {
        std::vector<float> l, r;
    };

    Stereo tones (double seconds, std::vector<std::pair<float, float>> partials)
    {
        Stereo s;
        s.l.assign ((size_t) (seconds * rate), 0.0f);
        for (size_t i = 0; i < s.l.size(); ++i)
            for (const auto& [hz, level] : partials)
                s.l[i] += level * (float) std::sin (juce::MathConstants<double>::twoPi * hz * (double) i / rate);
        s.r = s.l;
        return s;
    }

    Z::Settings fx (float amount, int cycle = 0, float rise = 0.0f, float air = 0.0f, float drop = 0.0f, float width = 0.0f)
    {
        Z::Settings s;
        s.on = true;
        s.amount = amount;
        s.cycle = cycle;
        s.rise = rise;
        s.air = air;
        s.drop = drop;
        s.width = width;
        return s;
    }

    // Played as a DAW plays a track: the song at `bpm` from beat 0 (or, with `stopped`, no song at all).
    Stereo run (Stereo in, const Z::Settings& s, double bpm = 120.0, bool stopped = false, Z* use = nullptr)
    {
        Z local;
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

    // The low end (two one-poles at 100 Hz) of a stretch, in dB.
    double lowDb (const std::vector<float>& x, size_t from, size_t to)
    {
        const auto c = 1.0 - std::exp (-juce::MathConstants<double>::twoPi * 100.0 / rate);
        double a = 0.0, b = 0.0, sum = 0.0;
        for (size_t i = 0; i < to; ++i)
        {
            a += (x[i] - a) * c;
            b += (a - b) * c;
            if (i >= from)
                sum += b * b;
        }
        return db (sum / (double) (to - from));
    }
}

TEST_CASE ("ZERO G: the float's place in the cycle, and how it eases off", "[zerog]")
{
    CHECK (Z::cycleBeats (0) == 4.0);
    CHECK (Z::cycleBeats (1) == 8.0);
    CHECK (Z::cycleBeats (2) == 16.0);
    CHECK (Z::floatBeats (1.0f, 0) == 2.0);
    CHECK (Z::floatBeats (0.5f, 2) == 4.0);
    CHECK (Z::liftSemitones (1.0f) == 12.0f);
    CHECK (Z::weightlessAt (0.0) == 0.0f);
    CHECK (Z::weightlessAt (0.125) == 0.5f);
    CHECK (Z::weightlessAt (0.25) == 1.0f);
    CHECK (Z::weightlessAt (0.9) == 1.0f);
    CHECK (Z::cycleNames == juce::StringArray { "1 BAR", "2 BARS", "4 BARS" });
}

TEST_CASE ("ZERO G: off or at 0 the sound passes untouched, bit for bit", "[zerog]")
{
    const auto in = tones (2.0, { { 80.0f, 0.3f }, { 1000.0f, 0.2f } });
    auto off = fx (1.0f, 0, 1.0f, 1.0f, 1.0f, 1.0f);
    off.on = false;
    CHECK (run (in, off).l == in.l);
    CHECK (run (in, fx (0.0f, 0, 1.0f, 1.0f, 1.0f, 1.0f)).l == in.l);
    CHECK (run (in, fx (0.0005f, 0, 1.0f, 1.0f, 1.0f, 1.0f)).r == in.r);
}

TEST_CASE ("ZERO G: the lows fall away in the float, where AMOUNT puts it, at two tempos and stopped", "[zerog]")
{
    for (const auto bpm : { 120.0, 90.0 })
        for (const auto stopped : { false, true })
        {
            INFO ("bpm " << bpm << (stopped ? " stopped" : " playing"));
            const auto in = tones (4.0 * 4.0 * 60.0 / bpm, { { 80.0f, 0.3f }, { 1000.0f, 0.1f } });
            // AMOUNT 1 on a 1-bar cycle: beats 2-4 of every bar float.
            const auto out = run (in, fx (1.0f, 0), bpm, stopped);
            for (int bar = 1; bar < 4; ++bar)
            {
                const auto b0 = 4.0 * bar;
                const auto ground = toneDb (out.l, 80.0, at (b0 + 0.6, bpm), at (b0 + 1.9, bpm));
                const auto floating = toneDb (out.l, 80.0, at (b0 + 2.7, bpm), at (b0 + 3.9, bpm));
                CHECK (ground > toneDb (in.l, 80.0, at (b0 + 0.6, bpm), at (b0 + 1.9, bpm)) - 3.0);
                CHECK (floating < ground - 10.0);
            }
            // AMOUNT 0.5: only the last beat floats; beat 3 stays on the ground.
            const auto half = run (in, fx (0.5f, 0), bpm, stopped);
            CHECK (toneDb (half.l, 80.0, at (6.2, bpm), at (6.9, bpm)) > toneDb (half.l, 80.0, at (7.5, bpm), at (7.95, bpm)) + 10.0);
        }
}

TEST_CASE ("ZERO G: the sound rises RISE's semitones by the float's end", "[zerog]")
{
    const auto bpm = 120.0;
    const auto in = tones (8.0, { { 440.0f, 0.3f } });
    const auto out = run (in, fx (1.0f, 0, 1.0f), bpm);
    // Near the float's end (beats 3.7-3.95 of a bar) the sound is 11-12 semitones up: an octave over 440 Hz.
    const auto from = at (4.0 * 3 + 3.7, bpm), to = at (4.0 * 3 + 3.95, bpm);
    CHECK (toneDb (out.l, 880.0 * std::pow (2.0, -0.5 / 12.0), from, to) > toneDb (out.l, 440.0, from, to) + 10.0);
    // On the ground, as played.
    CHECK (toneDb (out.l, 440.0, at (12.3, bpm), at (13.8, bpm)) > toneDb (in.l, 440.0, at (12.3, bpm), at (13.8, bpm)) - 2.0);
    // RISE 0: no rise.
    const auto flat = run (in, fx (1.0f, 0, 0.0f), bpm);
    CHECK (toneDb (flat.l, 440.0, from, to) > toneDb (flat.l, 830.0, from, to) + 20.0);
}

TEST_CASE ("ZERO G: the landing booms on the bar line and pumps the next bar", "[zerog]")
{
    for (const auto bpm : { 120.0, 96.0 })
    {
        INFO ("bpm " << bpm);
        const auto in = tones (4.0 * 4.0 * 60.0 / bpm, { { 1000.0f, 0.2f } });   // nothing low in it
        Z e;
        e.prepare (rate, block);
        const auto out = run (in, fx (1.0f, 0, 0.0f, 0.0f, 1.0f), bpm, false, &e);
        CHECK (e.getLandings() == 3);   // bar lines 2, 3 and 4 (the song's end isn't one)
        for (int bar = 1; bar < 4; ++bar)
        {
            const auto b0 = 4.0 * bar;
            CHECK (lowDb (out.l, at (b0, bpm), at (b0, bpm) + (size_t) (0.25 * rate)) > lowDb (out.l, at (b0 - 0.6, bpm), at (b0 - 0.05, bpm)) + 20.0);
            // The pump: just after each beat of the bar down, back up by the half beat (the tone alone, not the boom).
            for (int beat = 0; beat < 4; ++beat)
            {
                const auto dip = toneDb (out.l, 1000.0, at (b0 + beat + 0.02, bpm), at (b0 + beat + 0.06, bpm));
                const auto back = toneDb (out.l, 1000.0, at (b0 + beat + 0.5, bpm), at (b0 + beat + 0.7, bpm));
                CHECK (dip < back - 3.0);
            }
        }
        // DROP 0: no boom.
        const auto none = run (in, fx (1.0f, 0, 0.0f, 0.0f, 0.0f), bpm);
        CHECK (lowDb (none.l, at (8.0, bpm), at (8.0, bpm) + (size_t) (0.25 * rate))
               < lowDb (in.l, at (8.0, bpm), at (8.0, bpm) + (size_t) (0.25 * rate)) + 3.0);
    }
}

TEST_CASE ("ZERO G: silence stays silent", "[zerog]")
{
    Stereo in;
    in.l.assign ((size_t) (6.0 * rate), 0.0f);
    in.r = in.l;
    const auto out = run (in, fx (1.0f, 0, 1.0f, 1.0f, 1.0f, 1.0f));
    CHECK (out.l == in.l);
    CHECK (out.r == in.r);
}

TEST_CASE ("ZERO G: on the ground the level is the sound's; the rise, shimmer and spread don't change the float's", "[zerog]")
{
    std::vector<std::pair<float, float>> saw;
    for (int n = 1; n <= 40; ++n)
        saw.push_back ({ 220.0f * (float) n, 0.15f / (float) n });
    const auto in = tones (8.0, saw);
    const auto both = [] (const Stereo& s, size_t from, size_t to) { return db (power (s.l, from, to) + power (s.r, from, to)); };
    for (const auto amount : { 0.5f, 1.0f })
    {
        INFO ("amount " << amount);
        const auto plain = run (in, fx (amount, 0));
        const auto full = run (in, fx (amount, 0, 1.0f, 1.0f, 0.0f, 1.0f));
        for (int bar = 2; bar < 4; ++bar)
        {
            const auto b0 = 4.0 * bar;
            // On the ground, past the landing: as played.
            CHECK (std::abs (both (full, at (b0 + 0.5, 120.0), at (b0 + 1.5, 120.0)) - both (in, at (b0 + 0.5, 120.0), at (b0 + 1.5, 120.0))) < 1.5);
            // In the float: within 3 dB of the float without the rise, shimmer or spread (only its lows go).
            const auto f0 = at (b0 + 4.0 - 0.4, 120.0), f1 = at (b0 + 4.0 - 0.05, 120.0);
            CHECK (std::abs (both (full, f0, f1) - both (plain, f0, f1)) < 3.0);
            CHECK (both (plain, f0, f1) > both (in, f0, f1) - 6.0);   // lighter, but not gone
        }
    }
}

TEST_CASE ("ZERO G: back to 0 it rests, and passes the sound untouched again", "[zerog]")
{
    Z e;
    e.prepare (rate, block);
    const auto in = tones (4.0, { { 80.0f, 0.3f }, { 1000.0f, 0.1f } });
    run (in, fx (1.0f, 0, 1.0f, 1.0f, 1.0f, 1.0f), 120.0, false, &e);
    CHECK_FALSE (e.isResting());
    const auto quiet = tones (12.0, { { 300.0f, 0.2f } });
    run (quiet, fx (0.0f, 0, 1.0f, 1.0f, 1.0f, 1.0f), 120.0, false, &e);
    CHECK (e.isResting());
    const auto again = run (in, fx (0.0f, 0, 1.0f, 1.0f, 1.0f, 1.0f), 120.0, false, &e);
    CHECK (again.l == in.l);
}

TEST_CASE ("ZERO G in the plugin: parameters, matrix destinations, the SIGNATURE slot, MACRO 3 and its page", "[zerog][plugin]")
{
    for (const auto* id : { ParamIDs::zerogAmount, ParamIDs::zerogRise, ParamIDs::zerogDrop })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Zero G");
    }
    CHECK (signatureNames().contains ("ZERO G"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, rate, block);
    processor.prepareToPlay (rate, block);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::zerogOn, 1.0f);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::zerogAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    for (int b = 0; b < 50; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getZeroG().isResting());   // MACRO 3 at its left: untouched
    set (ParamIDs::macros[2], 1.0f);
    auto most = 0.0f;
    for (int b = 0; b < 600; ++b)   // about 6.4 s: past the first landing with the song stopped (its own count, 120 BPM)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
        most = juce::jmax (most, processor.getZeroG().getWeightless());
    }
    CHECK (processor.getZeroGSettings().amount > 0.99f);
    CHECK (most > 0.9f);
    CHECK (processor.getZeroG().getLandings() >= 1);
    CHECK (std::isfinite (buffer.getMagnitude (0, block)));

    ZeroGPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 7);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
