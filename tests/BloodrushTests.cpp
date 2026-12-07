// BLOODRUSH (1.56.0): the held notes struck again in swung house and rave rhythms. Off or AMOUNT 0: bit for bit
// untouched; each pattern strikes on its own steps and nowhere else, at two tempos and every STEP, the odd steps swung
// late by SWING; AMOUNT brings the tiers in (CLUB: 4, 7, 11 strikes a bar, as the approved sketch); the cycle follows
// the song's bar lines; ACCENT softens the strikes off the first tier; a held sound is struck too (the LIFT); a released
// note isn't; in the plugin its parameters, matrix destinations, the SIGNATURE slot and its page.
#include "SynthTestUtils.h"

#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/synth/Bloodrush.h"
#include "ui/BloodrushPage.h"
#include "ui/RackSpecs.h"

#include <catch2/catch_test_macros.hpp>

namespace
{
    using namespace synth;

    // A pure sine, struck and dying away to 10%, so a strike shows as the level jumping back up.
    Player rushPlayer (bloodrush::Settings r, double bpm = 60.0, float sustain = 0.1f, float decayMs = 40.0f)
    {
        Player p;
        p.osc().wave = OscWave::sine;
        p.settings.filter.on = false;
        p.settings.amp.envelope.attackMs = 0.3f;
        p.settings.amp.envelope.decayMs = decayMs;
        p.settings.amp.envelope.sustain = sustain;
        p.settings.amp.envelope.releaseMs = 20.0f;
        p.settings.modulation.bpm = bpm;
        p.settings.bloodrush = r;
        return p;
    }

    bloodrush::Settings rush (float amount, int pattern = 0, int division = 0, float swing = 0.0f)
    {
        bloodrush::Settings r;
        r.on = true;
        r.amount = amount;
        r.pattern = pattern;
        r.division = division;
        r.swing = swing;
        r.accent = 0.0f;
        r.lift = 0.5f;
        return r;
    }

    double riseAt (const std::vector<float>& x, double t, double w = 0.004)
    {
        const auto before = rms (x, (size_t) ((t - w - 0.0015) * sampleRate), (size_t) ((t - 0.0015) * sampleRate));
        const auto after = rms (x, (size_t) ((t + 0.0008) * sampleRate), (size_t) ((t + 0.0008 + w) * sampleRate));
        return db (after / juce::jmax (1.0e-9, before));
    }

    float peakOf (const std::vector<float>& x, double from, double to)
    {
        float peak = 0.0f;
        for (auto i = (size_t) (from * sampleRate); i < (size_t) (to * sampleRate) && i < x.size(); ++i)
            peak = std::max (peak, std::abs (x[i]));
        return peak;
    }
}

TEST_CASE ("BLOODRUSH: the patterns' tiers, AMOUNT's steps and the swing", "[bloodrush]")
{
    // The approved sketch (CLUB): 4 strikes a bar at the first tier (the offbeats), 7 at two, 11 at all.
    const auto count = [] (int pattern, int tiers)
    {
        int n = 0;
        for (int s = 0; s < bloodrush::stepsPerCycle; ++s)
            if (const auto t = bloodrush::tierOf (pattern, s); t > 0 && t <= tiers)
                ++n;
        return n;
    };
    CHECK (count (0, 1) == 4);
    CHECK (count (0, 2) == 7);
    CHECK (count (0, 3) == 11);
    for (const auto s : { 2, 6, 10, 14 })
        CHECK (bloodrush::tierOf (0, s) == 1);   // CLUB's first tier: the offbeats
    for (int pattern = 0; pattern < bloodrush::patternNames.size(); ++pattern)
    {
        INFO (bloodrush::patternNames[pattern]);
        CHECK (count (pattern, 1) == 4);   // every pattern's first tier: four a bar
        CHECK (count (pattern, 2) > 4);
        CHECK (count (pattern, 3) > count (pattern, 2));
        CHECK (bloodrush::tierOf (pattern, 16 + 2) == bloodrush::tierOf (pattern, 2));
    }
    CHECK (bloodrush::tiersAt (0.0f) == 0);
    CHECK (bloodrush::tiersAt (0.0009f) == 0);
    CHECK (bloodrush::tiersAt (0.3f) == 1);
    CHECK (bloodrush::tiersAt (0.6f) == 2);
    CHECK (bloodrush::tiersAt (1.0f) == 3);
    auto r = rush (1.0f, 0, 0, 0.6f);
    CHECK (r.timeOf (4) == 1.0);
    CHECK (std::abs (r.timeOf (5) - (5.0 + 0.2) * 0.25) < 1.0e-6);   // an odd step a fifth of a step late at SWING 0.6
    CHECK (r.firstStepFrom (1.25) == 5);
    CHECK (r.firstStepFrom (1.31) == 6);   // past step 5's swung place (1.30)
    CHECK (r.firstStepFrom (-0.1) == 0);
}

TEST_CASE ("BLOODRUSH: off, or AMOUNT 0, leaves every note untouched bit for bit", "[bloodrush]")
{
    bloodrush::Settings off;
    auto plain = rushPlayer (off, 60.0, 0.6f);
    plain.on (48);
    plain.on (55);
    const auto reference = plain.render (3.0);
    for (const auto amount : { 0.0f, 0.0005f })
    {
        auto p = rushPlayer (rush (amount, 0, 0, 0.35f), 60.0, 0.6f);
        p.on (48);
        p.on (55);
        CHECK (p.render (3.0) == reference);
        CHECK (p.engine.getBloodrushStrikes() == 0);
    }
    auto unused = rush (1.0f);
    unused.on = false;
    auto p = rushPlayer (unused, 60.0, 0.6f);
    p.on (48);
    p.on (55);
    CHECK (p.render (3.0) == reference);
}

TEST_CASE ("BLOODRUSH: each pattern strikes on its own steps and nowhere else, at two tempos and every STEP", "[bloodrush]")
{
    for (const auto bpm : { 60.0, 125.0 })
        for (int division = 0; division < 3; ++division)
            for (int pattern = 0; pattern < bloodrush::patternNames.size(); ++pattern)
            {
                const auto step = 60.0 / bpm * bloodrush::beatsPerStep (division);   // seconds a step
                const auto seconds = juce::jmin (4.5, step * 33.0);                   // two cycles and a step
                auto p = rushPlayer (rush (1.0f, pattern, division), bpm, 0.1f, (float) juce::jmin (40.0, step * 1000.0 * 0.6));
                p.on (57);
                const auto out = p.render (seconds);
                INFO ("BPM " << bpm << ", STEP " << bloodrush::divisionNames[division] << ", " << bloodrush::patternNames[pattern]);
                const auto w = juce::jmin (0.004, step * 0.25);
                int expected = 0;
                for (int k = 1; (k + 1) * step < seconds; ++k)
                {
                    INFO ("step " << k);
                    if (bloodrush::tierOf (pattern, k) > 0)
                    {
                        ++expected;
                        CHECK (riseAt (out[0], k * step, w) > 4.0);
                    }
                    else if (bloodrush::tierOf (pattern, k - 1) == 0)   // a step after a strike may still be settling
                        CHECK (riseAt (out[0], k * step, w) < 1.5);
                }
                CHECK (std::abs (p.engine.getBloodrushStrikes() - expected) <= 1);
            }
}

TEST_CASE ("BLOODRUSH: SWING sets the odd steps late, the even ones where they were", "[bloodrush]")
{
    // ROLL at 60 BPM in sixteenths (0.25 s a step), SWING 0.9: an odd step 0.3 x 0.25 = 0.075 s late.
    auto p = rushPlayer (rush (1.0f, 2, 0, 0.9f), 60.0, 0.1f, 25.0f);
    p.on (57);
    const auto out = p.render (3.4);
    for (const auto s : { 3, 5, 7, 11 })   // odd steps of ROLL, all struck
    {
        INFO ("odd step " << s);
        CHECK (riseAt (out[0], 0.25 * s + 0.075) > 4.0);
        CHECK (riseAt (out[0], 0.25 * s) < 1.5);
    }
    for (const auto s : { 2, 4, 6, 10, 12 })
    {
        INFO ("even step " << s);
        CHECK (riseAt (out[0], 0.25 * s) > 4.0);
    }
}

TEST_CASE ("BLOODRUSH: AMOUNT brings the offbeats in first, then the groove, then every strike", "[bloodrush]")
{
    // CLUB at 60 BPM in sixteenths, no swing: offbeats 2, 6, 10; the groove 3, 9; the rest 1, 7, 11.
    for (const auto& [amount, struck, quiet] : { std::tuple { 0.3f, std::vector<int> { 2, 6, 10 }, std::vector<int> { 1, 3, 7, 9, 11 } },
                                                 std::tuple { 0.6f, std::vector<int> { 2, 3, 6, 9, 10 }, std::vector<int> { 1, 7, 11 } },
                                                 std::tuple { 1.0f, std::vector<int> { 1, 2, 3, 6, 7, 9, 10, 11 }, std::vector<int> {} } })
    {
        auto p = rushPlayer (rush (amount), 60.0, 0.1f, 40.0f);
        p.on (57);
        const auto out = p.render (3.2);
        INFO ("AMOUNT " << amount);
        for (const auto s : struck)
            CHECK (riseAt (out[0], 0.25 * s) > 4.0);
        for (const auto s : quiet)
            if (std::find (struck.begin(), struck.end(), s - 1) == struck.end())
                CHECK (riseAt (out[0], 0.25 * s) < 1.5);
    }
}

TEST_CASE ("BLOODRUSH keeps to the song's bar lines", "[bloodrush]")
{
    // At 120 BPM the song starts at beat 1.5: the cycle is from beat 0, so CLUB's offbeats fall on beats 2.5, 3.5,
    // 4.5 (steps 10, 14, 2 of the next cycle), 0.5, 1.0, 1.5 s in; beats 2, 3, 4 (steps 8, 12, 0) are silent.
    auto p = rushPlayer (rush (0.3f), 120.0);
    p.on (57);
    std::array<std::vector<float>, 2> out;
    const auto total = (int) (2.5 * sampleRate);
    for (auto& c : out)
        c.resize ((size_t) total);
    for (int start = 0; start < total; start += blockSize)
    {
        const auto n = juce::jmin (blockSize, total - start);
        p.settings.modulation.ppq = 1.5 + (double) start / sampleRate * 2.0;
        p.engine.process (out[0].data() + start, out[1].data() + start, n, p.pending, 0, p.settings);
    }
    for (const auto beat : { 2.5, 3.5, 4.5, 5.5 })
    {
        INFO ("beat " << beat);
        CHECK (riseAt (out[0], (beat - 1.5) * 0.5) > 4.0);
    }
    for (const auto beat : { 2.0, 3.0, 4.0 })
    {
        INFO ("beat " << beat);
        CHECK (riseAt (out[0], (beat - 1.5) * 0.5) < 1.5);
    }
}

TEST_CASE ("BLOODRUSH: ACCENT strikes off the first tier softer", "[bloodrush]")
{
    const auto peaks = [] (float accent)
    {
        auto r = rush (1.0f);
        r.accent = accent;
        auto p = rushPlayer (r, 60.0, 0.05f, 30.0f);
        p.settings.amp.velocity = 1.0f;
        p.on (57, 1.0f);
        const auto out = p.render (3.4);
        return std::pair { peakOf (out[0], 2.5, 2.6), peakOf (out[0], 2.25, 2.35) };   // an offbeat (step 10), then step 9
    };
    const auto [first0, off0] = peaks (0.0f);
    const auto [first1, off1] = peaks (1.0f);
    CHECK (std::abs (db (off0 / first0)) < 0.5);
    CHECK (db (off1 / first1) < -4.0);
    CHECK (std::abs (db (first1 / first0)) < 0.5);
}

TEST_CASE ("BLOODRUSH: a held sound is struck too, by the LIFT; a released note isn't", "[bloodrush]")
{
    auto r = rush (1.0f);
    r.lift = 1.0f;
    auto p = rushPlayer (r, 60.0, 1.0f);
    p.on (57);
    const auto out = p.render (3.2);
    for (const auto s : { 2, 6, 10 })   // offbeats with no strike the step before
    {
        const auto t = 0.25 * s;
        const auto mid = rms (out[0], (size_t) ((t - 0.15) * sampleRate), (size_t) ((t - 0.13) * sampleRate));
        const auto dip = rms (out[0], (size_t) ((t - 0.0015) * sampleRate), (size_t) ((t + 0.0002) * sampleRate));
        INFO ("step " << s);
        CHECK (db (dip / mid) < -6.0);
    }

    auto q = rushPlayer (rush (1.0f), 60.0, 0.6f);
    q.on (57);
    q.render (3.2);
    CHECK (q.engine.getBloodrushStrikes() >= 6);
    q.off (57);
    q.render (0.3);
    const auto after = q.engine.getBloodrushStrikes();
    const auto tail = q.render (2.0);
    CHECK (q.engine.getBloodrushStrikes() == after);
    CHECK (peakOf (tail[0], 0.5, 2.0) < 1.0e-4f);
}

TEST_CASE ("BLOODRUSH in the plugin: parameters, matrix destinations, the SIGNATURE slot and its page", "[bloodrush][plugin]")
{
    for (const auto* id : { ParamIDs::rushAmount, ParamIDs::rushSwing, ParamIDs::rushLift })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Bloodrush");
    }
    CHECK (signatureNames().contains ("BLOODRUSH"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, sampleRate, blockSize);
    processor.prepareToPlay (sampleRate, blockSize);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    juce::AudioBuffer<float> buffer (2, blockSize);
    const auto play = [&] (double seconds)
    {
        juce::MidiBuffer midi;
        for (int b = 0; b < (int) (seconds * sampleRate / blockSize); ++b)
        {
            buffer.clear();
            processor.processBlock (buffer, midi);
        }
    };
    set (ParamIDs::rushOn, 1.0f);
    set (ParamIDs::rushPattern, 2.0f);
    CHECK (processor.getBloodrushSettings().pattern == 2);
    CHECK (std::abs (processor.getBloodrushSettings().swing - 0.35f) < 1.0e-6f);   // the sketch's swing by default
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::rushAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    play (0.5);
    CHECK (processor.getBloodrushStrikes() == 0);   // MACRO 3 at its left: nothing struck
    set (ParamIDs::macros[2], 1.0f);
    play (4.0);
    CHECK (processor.getBloodrushSettings().tiers() == 3);
    CHECK (processor.getBloodrushStrikes() > 8);
    CHECK (signatureOn (processor, signatureNames().indexOf ("BLOODRUSH")));

    BloodrushPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 7);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
