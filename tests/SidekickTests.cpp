// SIDEKICK (1.67.0, ARCHETYPE's signature): a partner's acid line in 16ths on the notes held. The patterns and tiers;
// off or AMOUNT 0 bit for bit untouched; the notes struck on the sixteenths at two tempos and stopped, each sounding its
// first half and silent before the next; AMOUNT bringing the tiers in; the held notes by place and the octave; silence
// stays silent; its level against yours; back to rest bit for bit; in the plugin its parameters, matrix destinations,
// the SIGNATURE slot and page.
#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/Sidekick.h"
#include "ui/RackSpecs.h"
#include "ui/SidekickPage.h"

#include <catch2/catch_test_macros.hpp>

#include <cmath>
#include <vector>

namespace
{
    constexpr double rate = 48000.0;
    constexpr int block = 512;
    using K = effects::Sidekick;

    struct Stereo
    {
        std::vector<float> l, r;
    };

    // A quiet sine at hz on both sides (the music the sidekick follows), `seconds` long.
    Stereo bed (double seconds, float hz = 1000.0f, float level = 0.2f)
    {
        Stereo s;
        s.l.resize ((size_t) (seconds * rate));
        for (size_t i = 0; i < s.l.size(); ++i)
            s.l[i] = level * (float) std::sin (juce::MathConstants<double>::twoPi * hz * (double) i / rate);
        s.r = s.l;
        return s;
    }

    K::Settings kick (float amount, int pattern = 3)
    {
        K::Settings s;
        s.on = true;
        s.amount = amount;
        s.pattern = pattern;
        s.octave = 2;   // SAME
        return s;
    }

    // Runs the effect over the signal in blocks with the notes held, the song playing from beat 0 (bpm <= 0: stopped,
    // at 120).
    Stereo run (Stereo in, const K::Settings& s, std::vector<float> notes, double bpm = 120.0, K* use = nullptr)
    {
        K local;
        auto& fx = use != nullptr ? *use : local;
        if (use == nullptr)
            fx.prepare (rate, block);
        const auto playing = bpm > 0.0;
        const auto tempo = playing ? bpm : 120.0;
        for (size_t start = 0; start < in.l.size(); start += block)
        {
            const auto n = juce::jmin ((size_t) block, in.l.size() - start);
            float* channels[] = { in.l.data() + start, in.r.data() + start };
            juce::dsp::AudioBlock<float> b (channels, 2, n);
            fx.setNotes (notes.data(), (int) notes.size());
            fx.process (b, s, tempo, playing ? (double) start / rate * tempo / 60.0 : -1.0);
        }
        return in;
    }

    // The sidekick alone: what it added.
    std::vector<float> added (const Stereo& out, const Stereo& in)
    {
        std::vector<float> d (out.l.size());
        for (size_t i = 0; i < d.size(); ++i)
            d[i] = out.l[i] - in.l[i];
        return d;
    }

    double power (const std::vector<float>& x, size_t from, size_t to)
    {
        double sum = 0.0;
        to = juce::jmin (to, x.size());
        for (auto i = from; i < to; ++i)
            sum += (double) x[i] * x[i];
        return to > from ? sum / (double) (to - from) : 0.0;
    }

    double db (double p) { return 10.0 * std::log10 (p + 1.0e-20); }

    int countIn (int pattern, int tiers)
    {
        int n = 0;
        for (int k = 0; k < K::numSteps; ++k)
            if (const auto& st = K::stepOf (pattern, k); st.note >= 0 && st.tier <= tiers)
                ++n;
        return n;
    }
}

TEST_CASE ("SIDEKICK: every pattern has a backbone, and AMOUNT brings the tiers in by thirds", "[sidekick]")
{
    CHECK (K::tiersAt (0.0f) == 0);
    CHECK (K::tiersAt (0.0005f) == 0);
    CHECK (K::tiersAt (0.2f) == 1);
    CHECK (K::tiersAt (0.5f) == 2);
    CHECK (K::tiersAt (1.0f) == 3);
    for (int p = 0; p < K::patternNames.size(); ++p)
    {
        INFO (K::patternNames[p]);
        CHECK (countIn (p, 1) >= 4);
        CHECK (countIn (p, 2) > countIn (p, 1));
        CHECK (countIn (p, 3) > countIn (p, 2));
    }
    CHECK (countIn (3, 3) == 16);   // MACHINE plays every sixteenth at the top
}

TEST_CASE ("SIDEKICK: off or AMOUNT 0 changes nothing, bit for bit", "[sidekick]")
{
    const auto in = bed (2.0);
    for (const auto amount : { 0.0f, 0.0005f })
    {
        const auto out = run (in, kick (amount), { 45.0f });
        CHECK (out.l == in.l);
        CHECK (out.r == in.r);
    }
    auto off = kick (1.0f);
    off.on = false;
    CHECK (run (in, off, { 45.0f }).l == in.l);
}

TEST_CASE ("SIDEKICK: the notes strike on the sixteenths at two tempos and stopped, sounding the first half of each", "[sidekick]")
{
    for (const auto bpm : { 120.0, 90.0, 0.0 })
    {
        INFO ("bpm " << bpm);
        const auto tempo = bpm > 0.0 ? bpm : 120.0;
        const auto in = bed (3.0);
        K fx;
        fx.prepare (rate, block);
        const auto out = run (in, kick (1.0f), { 45.0f }, bpm, &fx);
        const auto d = added (out, in);
        const auto step = rate * 60.0 / tempo / 4.0;
        // Steps 1 to 8 (the first is half-skipped as it wakes on the next sixteenth): loud in the first third, silent at
        // the end.
        for (int k = 1; k < 9; ++k)
        {
            const auto s0 = (size_t) (k * step);
            const auto early = power (d, s0 + (size_t) (0.05 * step), s0 + (size_t) (0.35 * step));
            const auto late = power (d, s0 + (size_t) (0.8 * step), s0 + (size_t) (0.98 * step));
            INFO ("step " << k);
            CHECK (db (early) > -50.0);
            CHECK (db (early) - db (late) > 20.0);
        }
        const auto steps = (int) (3.0 * rate / step);
        CHECK (std::abs (fx.getNotesPlayed() - (steps - 1)) <= 1);   // MACHINE: every sixteenth
    }
}

TEST_CASE ("SIDEKICK: AMOUNT plays the tiers' notes and no others", "[sidekick]")
{
    const auto in = bed (4.0 + 0.125);   // two bars at 120, plus the first step
    for (const auto amount : { 0.2f, 0.5f, 1.0f })
    {
        K fx;
        fx.prepare (rate, block);
        run (in, kick (amount, 0), { 45.0f, 52.0f, 57.0f }, 120.0, &fx);
        const auto perBar = countIn (0, K::tiersAt (amount));
        INFO ("amount " << amount);
        // Step 0 of the first bar is skipped (it wakes on the next sixteenth): two bars less at most that one.
        CHECK (fx.getNotesPlayed() >= 2 * perBar - 1);
        CHECK (fx.getNotesPlayed() <= 2 * perBar + 1);
    }
}

TEST_CASE ("SIDEKICK: a step names the held notes by place, the lowest first, round again; OCTAVE moves the line", "[sidekick]")
{
    // CLASSIC step 4 is note 1 (the second lowest), step 9 note 2; step 2 the lowest an octave up.
    const auto noteAt = [] (int step, std::vector<float> notes, int octave)
    {
        K fx;
        fx.prepare (rate, block);
        auto s = kick (1.0f, 0);
        s.octave = octave;
        const auto in = bed ((step + 0.3) * 0.125);
        run (in, s, notes, 120.0, &fx);
        return fx.getNote();
    };
    CHECK (noteAt (2, { 57.0f, 45.0f, 52.0f }, 2) == 57.0f);   // the lowest (45) an octave up
    CHECK (noteAt (4, { 57.0f, 45.0f, 52.0f }, 2) == 52.0f);
    CHECK (noteAt (9, { 57.0f, 45.0f, 52.0f }, 2) == 57.0f);
    CHECK (noteAt (9, { 48.0f }, 2) == 48.0f);                 // one note held: every place is it
    CHECK (noteAt (4, { 45.0f, 52.0f }, 1) == 40.0f);          // 1 DOWN
    CHECK (noteAt (4, { 45.0f, 52.0f }, 0) == 28.0f);          // 2 DOWN
}

TEST_CASE ("SIDEKICK: its pitch is the note's", "[sidekick]")
{
    // MACHINE at A3 (220 Hz), step 1 (not an octave up): count the line's rises across the open part of a step.
    K fx;
    fx.prepare (rate, block);
    auto s = kick (1.0f);
    s.wave = 1;   // SQUARE: clean crossings
    s.envelope = 0.0f;
    s.cutoff = 1.0f;
    s.resonance = 0.0f;
    auto out = run (bed (1.0, 5.0f, 0.2f), s, { 57.0f }, 120.0, &fx);   // a slow bed (5 Hz) the counter hardly sees
    const auto d = added (out, bed (1.0, 5.0f, 0.2f));
    const auto step = rate * 0.125;
    const auto from = (size_t) (3 * step + 0.05 * step), to = (size_t) (3 * step + 0.5 * step);
    int rises = 0;
    for (auto i = from + 1; i < to; ++i)
        if (d[i - 1] <= 0.0f && d[i] > 0.0f)
            ++rises;
    const auto hz = rises / ((double) (to - from) / rate);
    CHECK (std::abs (hz - 220.0) < 12.0);
}

TEST_CASE ("SIDEKICK: silence stays silent; its level follows yours", "[sidekick]")
{
    Stereo quiet;
    quiet.l.assign ((size_t) (2.0 * rate), 0.0f);
    quiet.r = quiet.l;
    const auto out = run (quiet, kick (1.0f), { 45.0f, 52.0f });
    for (const auto x : out.l)
        REQUIRE (x == 0.0f);

    for (const auto level : { 0.5f, 0.75f })
    {
        auto s = kick (1.0f);
        s.level = level;
        const auto in = bed (4.0);
        const auto d = added (run (in, s, { 45.0f }), in);
        const auto ratio = db (power (d, (size_t) rate, d.size())) - db (power (in.l, (size_t) rate, in.l.size()));
        INFO ("level " << level << ": " << ratio << " dB against the music");
        // Its own level against yours (LEVEL's dB), less the gaps between notes (a duty near half) and the drive.
        CHECK (ratio > K::levelDb (level) - 9.0);
        CHECK (ratio < K::levelDb (level) + 3.0);
    }
}

TEST_CASE ("SIDEKICK: back to 0 it rests, and passes the sound untouched again", "[sidekick]")
{
    K fx;
    fx.prepare (rate, block);
    run (bed (1.0), kick (1.0f), { 45.0f }, 120.0, &fx);
    CHECK (! fx.isResting());
    run (bed (0.5), kick (0.0f), { 45.0f }, 120.0, &fx);
    CHECK (fx.isResting());
    const auto in = bed (0.5);
    const auto out = run (in, kick (0.0f), { 45.0f }, 120.0, &fx);
    CHECK (out.l == in.l);
}

TEST_CASE ("SIDEKICK in the plugin: parameters, matrix destinations, the SIGNATURE slot and its page", "[sidekick][plugin]")
{
    for (const auto* id : { ParamIDs::kickAmount, ParamIDs::kickCutoff, ParamIDs::kickResonance })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Sidekick");
    }
    CHECK (signatureNames().contains ("SIDEKICK"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, rate, block);
    processor.prepareToPlay (rate, block);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::kickOn, 1.0f);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::kickAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    CHECK (signatureOn (processor, signatureNames().indexOf ("SIDEKICK")));
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    for (int b = 0; b < 50; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getSidekick().isResting());   // MACRO 3 at its left: untouched
    set (ParamIDs::macros[2], 1.0f);
    for (int b = 0; b < 200; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getSidekickSettings().amount > 0.99f);
    CHECK (processor.getSidekick().getNotesPlayed() > 4);
    // A3 held, the line an octave down (the default 1 DOWN), or back at A3 on the octave-up steps.
    CHECK ((processor.getSidekick().getNote() == 45.0f || processor.getSidekick().getNote() == 57.0f));
    CHECK (std::isfinite (buffer.getMagnitude (0, block)));

    SidekickPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 11);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
