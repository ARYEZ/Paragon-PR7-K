// DUST (1.63.0, BALANCE's signature): a share of the notes sounding crumble away on the song's grid lines, half at
// full. Off or AMOUNT 0: bit for bit untouched; the share by AMOUNT (the hash's table); a chosen note crumbles from the
// grid line after it, at two tempos and stopped, and is gone after CRUMBLE; the others play on untouched; the same
// passage loses the same notes; turning AMOUNT down brings them back; the ash: nothing in silence or with nothing
// crumbling, grains while notes crumble; in the plugin its parameters, matrix destinations, the SIGNATURE slot and page.
#include "SynthTestUtils.h"

#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/Dust.h"
#include "dsp/synth/Dust.h"
#include "ui/DustPage.h"
#include "ui/RackSpecs.h"

#include <catch2/catch_test_macros.hpp>

namespace
{
    using namespace synth;

    Player dustPlayer (dust::Settings d, double bpm = 60.0)
    {
        Player p;
        p.osc().wave = OscWave::sine;
        p.settings.filter.on = false;
        p.settings.amp.envelope.attackMs = 1.0f;
        p.settings.amp.envelope.sustain = 1.0f;
        p.settings.amp.envelope.releaseMs = 20.0f;
        p.settings.modulation.bpm = bpm;
        p.settings.dust = d;
        return p;
    }

    dust::Settings dusting (float amount, int division = 0, float crumble = 0.0f)
    {
        dust::Settings d;
        d.on = true;
        d.amount = amount;
        d.division = division;
        d.crumble = crumble;   // 0: 0.2 s
        d.grain = 0.4f;
        return d;
    }

    double levelAt (const std::vector<float>& x, double from, double to)
    {
        return rms (x, (size_t) (from * sampleRate), (size_t) (to * sampleRate));
    }

    // The notes, from 36 up, that DUST chooses when struck in grid line 0 at full AMOUNT, and some it leaves.
    std::pair<std::vector<int>, std::vector<int>> chosenAndKept()
    {
        std::vector<int> chosen, kept;
        for (int note = 36; note < 96; ++note)
            (dust::hashOf (note, 0) < 0.5f ? chosen : kept).push_back (note);
        return { chosen, kept };
    }
}

TEST_CASE ("DUST: the share, the lines and the hash", "[dust]")
{
    CHECK (dust::beatsPerLine (0) == 1.0);
    CHECK (dust::beatsPerLine (3) == 8.0);
    CHECK (std::abs (dust::crumbleSeconds (0.0f) - 0.2f) < 1.0e-6f);
    CHECK (std::abs (dust::crumbleSeconds (1.0f) - 6.0f) < 1.0e-4f);
    // Over many notes and lines, AMOUNT 1 chooses half, 0.5 a quarter; the same note and line always the same.
    for (const auto& [amount, share] : { std::pair { 1.0f, 0.5 }, std::pair { 0.5f, 0.25 }, std::pair { 0.2f, 0.1 } })
    {
        auto d = dusting (amount);
        int culled = 0, total = 0;
        for (int note = 0; note < 128; ++note)
            for (std::int64_t line = -20; line < 60; ++line, ++total)
                culled += d.culled (note, line) ? 1 : 0;
        INFO ("AMOUNT " << amount);
        CHECK (std::abs ((double) culled / total - share) < 0.02);
    }
    CHECK (dust::hashOf (60, 12) == dust::hashOf (60, 12));
    CHECK (! dusting (0.0005f).culled (60, 0));
    // Every note chosen at a lower AMOUNT is chosen at a higher one (more of the chord goes, none comes back).
    for (int note = 0; note < 128; ++note)
        if (dusting (0.4f).culled (note, 3))
            CHECK (dusting (0.9f).culled (note, 3));
}

TEST_CASE ("DUST: off, or AMOUNT 0, leaves every note untouched bit for bit", "[dust]")
{
    dust::Settings off;
    auto plain = dustPlayer (off);
    plain.on (48);
    plain.on (55);
    plain.on (64);
    const auto reference = plain.render (3.0);
    for (const auto amount : { 0.0f, 0.0005f })
    {
        auto p = dustPlayer (dusting (amount));
        p.on (48);
        p.on (55);
        p.on (64);
        CHECK (p.render (3.0) == reference);
        CHECK (p.engine.getDustChosen() == 0);
        CHECK (p.engine.getDustAsh() == 0.0f);
    }
    auto unused = dusting (1.0f);
    unused.on = false;
    auto p = dustPlayer (unused);
    p.on (48);
    p.on (55);
    p.on (64);
    CHECK (p.render (3.0) == reference);
}

TEST_CASE ("DUST: a chosen note crumbles from the grid line after it and is gone after CRUMBLE; a kept one plays on", "[dust]")
{
    const auto [chosen, kept] = chosenAndKept();
    REQUIRE (chosen.size() > 10);
    REQUIRE (kept.size() > 10);
    for (const auto bpm : { 60.0, 128.0 })
        for (int division = 0; division < 2; ++division)
        {
            const auto line = 60.0 / bpm * dust::beatsPerLine (division);   // seconds to the first grid line
            INFO ("BPM " << bpm << ", WHEN " << dust::divisionNames[division]);
            // Struck at the song's start (line 0): it plays whole until the next line, then is gone 0.2 s on.
            auto p = dustPlayer (dusting (1.0f, division), bpm);
            p.on (chosen[3]);
            const auto out = p.render (line + 0.6);
            auto q = dustPlayer (dust::Settings {}, bpm);
            q.on (chosen[3]);
            const auto plain = q.render (line + 0.6);
            const auto beforeLine = levelAt (out[0], 0.02, line - 0.005);
            CHECK (std::abs (db (beforeLine / levelAt (plain[0], 0.02, line - 0.005))) < 0.01);   // untouched until the line
            CHECK (db (levelAt (out[0], line + 0.25, line + 0.55) / beforeLine) < -80.0);           // gone after CRUMBLE
            CHECK (db (levelAt (out[0], line + 0.02, line + 0.08) / beforeLine) < -1.0);            // crumbling on the line
            CHECK (p.engine.getDustChosen() == 1);
            CHECK (p.engine.getDustGone() == 1);

            auto k = dustPlayer (dusting (1.0f, division), bpm);
            k.on (kept[3]);
            auto r = dustPlayer (dust::Settings {}, bpm);
            r.on (kept[3]);
            CHECK (k.render (line + 0.6) == r.render (line + 0.6));   // a kept note: bit for bit as without
        }
}

TEST_CASE ("DUST keeps to the song's grid lines while it plays", "[dust]")
{
    // At 120 BPM with WHEN 1/2 (lines every 2 beats) and the song starting at beat 0.5, the next line is beat 2, 0.75 s in.
    const auto [chosen, kept] = chosenAndKept();
    auto p = dustPlayer (dusting (1.0f, 1), 120.0);
    // Judged in grid line 0 (beats 0-2): the hash for line 0 applies.
    p.on (chosen[0]);
    std::array<std::vector<float>, 2> out;
    const auto total = (int) (1.4 * sampleRate);
    for (auto& c : out)
        c.resize ((size_t) total);
    for (int start = 0; start < total; start += blockSize)
    {
        const auto n = juce::jmin (blockSize, total - start);
        p.settings.modulation.ppq = 0.5 + (double) start / sampleRate * 2.0;
        p.engine.process (out[0].data() + start, out[1].data() + start, n, p.pending, 0, p.settings);
    }
    const auto before = levelAt (out[0], 0.5, 0.74);
    CHECK (db (levelAt (out[0], 0.76, 0.8) / before) < -0.5);
    CHECK (db (levelAt (out[0], 1.1, 1.4) / before) < -80.0);
}

TEST_CASE ("DUST: the same passage loses the same notes; AMOUNT down brings them back", "[dust]")
{
    const auto run = []
    {
        auto p = dustPlayer (dusting (1.0f, 0));
        for (const auto note : { 48, 52, 55, 59, 62, 64, 67, 71 })
            p.on (note);
        return p.render (2.0);
    };
    const auto a = run(), b = run();
    CHECK (a == b);

    const auto [chosen, kept] = chosenAndKept();
    auto p = dustPlayer (dusting (1.0f, 0));
    p.on (chosen[1]);
    p.render (1.5);   // gone
    p.settings.dust.amount = 0.0f;
    p.render (0.2);   // let off: back over 60 ms
    const auto back = p.render (0.3);
    auto q = dustPlayer (dust::Settings {});
    q.on (chosen[1]);
    const auto plain = q.render (2.0);
    CHECK (std::abs (db (levelAt (back[0], 0.0, 0.3) / levelAt (plain[0], 1.7, 2.0))) < 0.2);
}

TEST_CASE ("DUST: crumbling breaks the note into grains, coarser with GRAIN", "[dust]")
{
    // Over a long crumble, the sound's level from 2 ms to 2 ms jumps (grains open and shut); with GRAIN high the gaps
    // are longer: count the shut windows of 2 ms.
    const auto [chosen, kept] = chosenAndKept();
    const auto shutRuns = [&chosen] (float grain)
    {
        auto d = dusting (1.0f, 0, 0.6f);   // about 1.5 s
        d.grain = grain;
        auto p = dustPlayer (d);
        p.on (chosen[2]);
        const auto out = p.render (2.0);
        int shut = 0, runs = 0;
        bool inRun = false;
        for (double t = 1.05; t < 1.6; t += 0.002)
        {
            const auto quiet = levelAt (out[0], t, t + 0.002) < 0.02;
            shut += quiet ? 1 : 0;
            runs += quiet && ! inRun ? 1 : 0;
            inRun = quiet;
        }
        return std::pair { shut, runs };
    };
    const auto [fineShut, fineRuns] = shutRuns (0.0f);
    const auto [coarseShut, coarseRuns] = shutRuns (1.0f);
    CHECK (fineShut > 20);
    CHECK (coarseShut > 20);
    CHECK (fineRuns > 2 * coarseRuns);   // more, shorter gaps with fine grain
}

TEST_CASE ("DUST's ash: nothing with nothing crumbling, grains while notes crumble, a silent side silent", "[dust]")
{
    effects::Dust ash;
    ash.prepare (sampleRate, blockSize);
    ash.seedRandom (3);
    juce::AudioBuffer<float> buffer (2, blockSize);
    effects::Dust::Settings s { true, 0.8f };
    for (int b = 0; b < 40; ++b)
    {
        buffer.clear();
        juce::dsp::AudioBlock<float> block (buffer);
        ash.process (block, s, 0.0f);
        CHECK (buffer.getMagnitude (0, 0, blockSize) == 0.0f);
    }
    CHECK (ash.isResting());
    double power = 0.0;
    for (int b = 0; b < 100; ++b)
    {
        buffer.clear();
        juce::dsp::AudioBlock<float> block (buffer);
        ash.process (block, s, 0.4f);
        power += buffer.getRMSLevel (0, 0, blockSize) + buffer.getRMSLevel (1, 0, blockSize);
    }
    CHECK (power > 0.0);
    CHECK (ash.getTotalGrains() > 50);
    CHECK (buffer.getMagnitude (0, blockSize) < 1.0f);
    // ASH 0 adds nothing.
    effects::Dust none;
    none.prepare (sampleRate, blockSize);
    for (int b = 0; b < 20; ++b)
    {
        buffer.clear();
        juce::dsp::AudioBlock<float> block (buffer);
        none.process (block, { true, 0.0f }, 0.5f);
        CHECK (buffer.getMagnitude (0, blockSize) == 0.0f);
    }
}

TEST_CASE ("DUST in the plugin: parameters, matrix destinations, the SIGNATURE slot and its page", "[dust][plugin]")
{
    for (const auto* id : { ParamIDs::dustAmount, ParamIDs::dustCrumble, ParamIDs::dustAsh })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Dust");
    }
    CHECK (signatureNames().contains ("DUST"));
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
    set (ParamIDs::dustOn, 1.0f);
    set (ParamIDs::dustWhen, 0.0f);
    set (ParamIDs::dustCrumble, 0.0f);
    CHECK (processor.getDustSettings().division == 0);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::dustAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    for (int note = 48; note < 72; ++note)
        processor.getKeyboardState().noteOn (1, note, 0.9f);
    play (1.5);
    CHECK (processor.getDustChosen() == 0);   // MACRO 3 at its left: nothing chosen
    set (ParamIDs::macros[2], 1.0f);
    play (3.0);
    CHECK (processor.getDustSettings().share() > 0.49f);
    CHECK (processor.getDustChosen() >= 6);
    CHECK (processor.getDustChosen() <= 18);
    CHECK (signatureOn (processor, signatureNames().indexOf ("DUST")));

    DustPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 6);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
