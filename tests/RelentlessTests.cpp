// RELENTLESS (1.42.0): the held notes struck again in a limping march locked to the bar. Off or AMOUNT 0: bit for bit
// untouched; each pattern strikes on its own steps (MARCH 3+3+3+3+4, HEARTBEAT 3+3+2 twice) and nowhere else, at two
// tempos and every STEP; AMOUNT brings the tiers in; the cycle follows the song's bar lines; ACCENT softens the strikes
// off the landings; a held sound is struck too (the LIFT); a released note isn't; in the plugin its parameters, matrix
// destinations, the SIGNATURE slot and its page.
#include "SynthTestUtils.h"

#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/synth/Relentless.h"
#include "ui/RackSpecs.h"
#include "ui/RelentlessPage.h"

#include <catch2/catch_test_macros.hpp>

namespace
{
    using namespace synth;

    // A pure sine, struck and dying away to 10%, so a strike shows as the level jumping back up.
    Player relPlayer (relentless::Settings r, double bpm = 60.0, float sustain = 0.1f, float decayMs = 40.0f)
    {
        Player p;
        p.osc().wave = OscWave::sine;
        p.settings.filter.on = false;
        p.settings.amp.envelope.attackMs = 0.3f;
        p.settings.amp.envelope.decayMs = decayMs;
        p.settings.amp.envelope.sustain = sustain;
        p.settings.amp.envelope.releaseMs = 20.0f;
        p.settings.modulation.bpm = bpm;
        p.settings.relentless = r;
        return p;
    }

    relentless::Settings march (float amount, int pattern = 0, int division = 0)
    {
        relentless::Settings r;
        r.on = true;
        r.amount = amount;
        r.pattern = pattern;
        r.division = division;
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

TEST_CASE ("RELENTLESS: the patterns' steps and tiers, and AMOUNT's thirds", "[relentless]")
{
    // MARCH 3+3+3+3+4, HEARTBEAT 3+3+2 twice; each cycle 16 steps from the bar line.
    std::vector<int> m, h;
    for (int s = 0; s < relentless::stepsPerCycle; ++s)
    {
        if (relentless::tierOf (0, s) > 0) m.push_back (s);
        if (relentless::tierOf (1, s) > 0) h.push_back (s);
    }
    CHECK (m == std::vector<int> { 0, 3, 6, 9, 12 });
    CHECK (h == std::vector<int> { 0, 3, 6, 8, 11, 14 });
    CHECK (relentless::tierOf (0, 16) == 1);   // the next cycle starts on a landing
    CHECK (relentless::tiersAt (0.0f) == 0);
    CHECK (relentless::tiersAt (0.0009f) == 0);
    CHECK (relentless::tiersAt (0.2f) == 1);
    CHECK (relentless::tiersAt (0.5f) == 2);
    CHECK (relentless::tiersAt (1.0f) == 3);
    CHECK (relentless::beatsPerStep (0) == 0.25);
    CHECK (relentless::beatsPerStep (1) == 0.5);
    CHECK (relentless::beatsPerStep (2) == 0.125);
}

TEST_CASE ("RELENTLESS: off, or AMOUNT 0, leaves every note untouched bit for bit", "[relentless]")
{
    relentless::Settings off;
    auto plain = relPlayer (off, 60.0, 0.6f);
    plain.on (48);
    plain.on (55);
    const auto reference = plain.render (3.0);
    for (const auto amount : { 0.0f, 0.0005f })
    {
        auto p = relPlayer (march (amount), 60.0, 0.6f);
        p.on (48);
        p.on (55);
        CHECK (p.render (3.0) == reference);
        CHECK (p.engine.getRelentlessStrikes() == 0);
    }
    auto unused = march (1.0f);
    unused.on = false;
    auto p = relPlayer (unused, 60.0, 0.6f);
    p.on (48);
    p.on (55);
    CHECK (p.render (3.0) == reference);
}

TEST_CASE ("RELENTLESS: each pattern strikes on its own steps and nowhere else, at two tempos and every STEP", "[relentless]")
{
    for (const auto bpm : { 60.0, 132.0 })
        for (int division = 0; division < 3; ++division)
            for (int pattern = 0; pattern < 2; ++pattern)
            {
                const auto step = 60.0 / bpm * relentless::beatsPerStep (division);   // seconds a step
                const auto seconds = juce::jmin (4.5, step * 33.0);                    // two cycles and a step
                auto p = relPlayer (march (1.0f, pattern, division), bpm, 0.1f, (float) juce::jmin (40.0, step * 1000.0 * 0.6));
                p.on (57);
                const auto out = p.render (seconds);
                INFO ("BPM " << bpm << ", STEP " << relentless::divisionNames[division] << ", " << relentless::patternNames[pattern]);
                const auto w = juce::jmin (0.004, step * 0.25);
                int expected = 0;
                for (int k = 1; (k + 1) * step < seconds; ++k)
                {
                    INFO ("step " << k);
                    if (relentless::tierOf (pattern, k) > 0)
                    {
                        ++expected;
                        CHECK (riseAt (out[0], k * step, w) > 4.0);
                    }
                    else if (relentless::tierOf (pattern, k - 1) == 0)   // a step after a strike may still be settling
                        CHECK (riseAt (out[0], k * step, w) < 1.5);
                }
                CHECK (std::abs (p.engine.getRelentlessStrikes() - expected) <= 1);
            }
}

TEST_CASE ("RELENTLESS: AMOUNT brings the landings in first, then the push, then every strike", "[relentless]")
{
    // MARCH at 60 BPM in sixteenths: steps 0.25 s; landings 0 and 12, the push 6, the rest 3 and 9.
    for (const auto& [amount, struck, quiet] : { std::tuple { 0.2f, std::vector<int> { 12 }, std::vector<int> { 3, 6, 9 } },
                                                 std::tuple { 0.5f, std::vector<int> { 6, 12 }, std::vector<int> { 3, 9 } },
                                                 std::tuple { 1.0f, std::vector<int> { 3, 6, 9, 12 }, std::vector<int> {} } })
    {
        auto p = relPlayer (march (amount), 60.0, 0.1f, 40.0f);
        p.on (57);
        const auto out = p.render (3.4);
        INFO ("AMOUNT " << amount);
        for (const auto s : struck)
            CHECK (riseAt (out[0], 0.25 * s) > 4.0);
        for (const auto s : quiet)
            CHECK (riseAt (out[0], 0.25 * s) < 1.5);
    }
}

TEST_CASE ("RELENTLESS keeps to the song's bar lines", "[relentless]")
{
    // At 120 BPM the song starts at beat 1.5: the cycle is from beat 0, so the next landing is bar 2 (beat 4),
    // 1.25 s in, then step 3 of that cycle (beat 4.75, 1.625 s); beat 3 (step 12 of the first cycle) at 0.75 s.
    auto p = relPlayer (march (1.0f), 120.0);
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
    for (const auto beat : { 3.0, 4.0, 4.75, 5.5 })   // steps 12, 0, 3, 6
    {
        INFO ("beat " << beat);
        CHECK (riseAt (out[0], (beat - 1.5) * 0.5) > 4.0);
    }
    for (const auto beat : { 2.0, 2.5, 3.5 })   // steps 8, 10, 14: nothing
    {
        INFO ("beat " << beat);
        CHECK (riseAt (out[0], (beat - 1.5) * 0.5) < 1.5);
    }
}

TEST_CASE ("RELENTLESS: ACCENT strikes off the landings softer", "[relentless]")
{
    const auto peaks = [] (float accent)
    {
        auto r = march (1.0f);
        r.accent = accent;
        auto p = relPlayer (r, 60.0, 0.05f, 30.0f);
        p.settings.amp.velocity = 1.0f;
        p.on (57, 1.0f);
        const auto out = p.render (3.4);
        return std::pair { peakOf (out[0], 3.0, 3.1), peakOf (out[0], 2.25, 2.35) };   // a landing (step 12), then step 9
    };
    const auto [land0, off0] = peaks (0.0f);
    const auto [land1, off1] = peaks (1.0f);
    CHECK (std::abs (db (off0 / land0)) < 0.5);
    CHECK (db (off1 / land1) < -4.0);
    CHECK (std::abs (db (land1 / land0)) < 0.5);
}

TEST_CASE ("RELENTLESS: a held sound is struck too, by the LIFT; a released note isn't", "[relentless]")
{
    auto r = march (1.0f);
    r.lift = 1.0f;
    auto p = relPlayer (r, 60.0, 1.0f);
    p.on (57);
    const auto out = p.render (3.4);
    for (const auto s : { 3, 6, 9, 12 })
    {
        const auto t = 0.25 * s;
        const auto mid = rms (out[0], (size_t) ((t - 0.15) * sampleRate), (size_t) ((t - 0.13) * sampleRate));
        const auto dip = rms (out[0], (size_t) ((t - 0.0015) * sampleRate), (size_t) ((t + 0.0002) * sampleRate));
        INFO ("step " << s);
        CHECK (db (dip / mid) < -6.0);
    }

    auto q = relPlayer (march (1.0f), 60.0, 0.6f);
    q.on (57);
    q.render (3.2);   // strikes at 0.75, 1.5, 2.25, 3.0 s
    CHECK (q.engine.getRelentlessStrikes() >= 3);
    q.off (57);
    q.render (0.3);
    const auto after = q.engine.getRelentlessStrikes();
    const auto tail = q.render (2.0);
    CHECK (q.engine.getRelentlessStrikes() == after);
    CHECK (peakOf (tail[0], 0.5, 2.0) < 1.0e-4f);
}

TEST_CASE ("RELENTLESS in the plugin: parameters, matrix destinations, the SIGNATURE slot and its page", "[relentless][plugin]")
{
    for (const auto* id : { ParamIDs::relentlessAmount, ParamIDs::relentlessAccent, ParamIDs::relentlessLift })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Relentless");
    }
    CHECK (signatureNames().contains ("RELENTLESS"));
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
    set (ParamIDs::relentlessOn, 1.0f);
    set (ParamIDs::relentlessPattern, 1.0f);
    CHECK (processor.getRelentlessSettings().pattern == 1);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::relentlessAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    play (0.5);
    CHECK (processor.getRelentlessStrikes() == 0);   // MACRO 3 at its left: nothing struck
    set (ParamIDs::macros[2], 1.0f);
    play (4.0);
    CHECK (processor.getRelentlessSettings().tiers() == 3);
    CHECK (processor.getRelentlessStrikes() > 4);
    CHECK (signatureOn (processor, signatureNames().indexOf ("RELENTLESS")));

    RelentlessPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 6);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
