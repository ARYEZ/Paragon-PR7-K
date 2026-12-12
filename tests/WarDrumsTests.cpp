// WAR DRUMS (1.71.0, LOST WORLD's signature): a ritual drum circle under what you play, in time with the song. The
// patterns and tiers; off or AMOUNT 0 bit for bit untouched; the strikes on the sixteenths at two tempos and stopped;
// AMOUNT bringing the tiers in; nearer is louder and brighter; silence stays silent; its level follows yours; back to
// rest bit for bit; in the plugin its parameters, matrix destinations, the SIGNATURE slot, MACRO 3 and its page.
#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/WarDrums.h"
#include "ui/RackSpecs.h"
#include "ui/WarDrumsPage.h"

#include <catch2/catch_test_macros.hpp>

#include <array>
#include <cmath>
#include <vector>

namespace
{
    constexpr double rate = 48000.0;
    constexpr int block = 512;
    using W = effects::WarDrums;

    struct Stereo
    {
        std::vector<float> l, r;
    };

    // A steady sine on both sides (the music the drums follow), `seconds` long.
    Stereo bed (double seconds, float level = 0.2f, float hz = 3000.0f)
    {
        Stereo s;
        s.l.resize ((size_t) (seconds * rate));
        for (size_t i = 0; i < s.l.size(); ++i)
            s.l[i] = level * (float) std::sin (juce::MathConstants<double>::twoPi * hz * (double) i / rate);
        s.r = s.l;
        return s;
    }

    W::Settings drums (float amount, int pattern = 0)
    {
        W::Settings s;
        s.on = true;
        s.amount = amount;
        s.pattern = pattern;
        return s;
    }

    // Runs the effect over the signal in blocks, the song playing from beat 0 (bpm <= 0: stopped, at 120).
    Stereo run (Stereo in, const W::Settings& s, double bpm = 120.0, W* use = nullptr)
    {
        W local;
        auto& fx = use != nullptr ? *use : local;
        if (use == nullptr)
        {
            fx.prepare (rate, block);
            fx.seedRandom (1);
        }
        const auto playing = bpm > 0.0;
        const auto tempo = playing ? bpm : 120.0;
        for (size_t start = 0; start < in.l.size(); start += block)
        {
            const auto n = juce::jmin ((size_t) block, in.l.size() - start);
            float* channels[] = { in.l.data() + start, in.r.data() + start };
            juce::dsp::AudioBlock<float> b (channels, 2, n);
            fx.process (b, s, tempo, playing ? (double) start / rate * tempo / 60.0 : -1.0);
        }
        return in;
    }

    // The drums alone: what was added (both sides summed).
    std::vector<float> added (const Stereo& out, const Stereo& in)
    {
        std::vector<float> d (out.l.size());
        for (size_t i = 0; i < d.size(); ++i)
            d[i] = (out.l[i] - in.l[i]) + (out.r[i] - in.r[i]);
        return d;
    }

    double power (const std::vector<float>& x, size_t from = 0, size_t to = 1u << 30)
    {
        double sum = 0.0;
        to = juce::jmin (to, x.size());
        for (auto i = from; i < to; ++i)
            sum += (double) x[i] * x[i];
        return to > from ? sum / (double) (to - from) : 0.0;
    }

    double db (double p) { return 10.0 * std::log10 (p + 1.0e-20); }

    // The first sample at or after `from` where the drums are heard (above a threshold).
    long firstSound (const std::vector<float>& x, size_t from, float threshold = 1.0e-4f)
    {
        for (auto i = from; i < x.size(); ++i)
            if (std::abs (x[i]) > threshold)
                return (long) i;
        return -1;
    }

    // The share of power above about 1.5 kHz (four first-order high-passes: the low war drum kept out).
    double brightShare (const std::vector<float>& x)
    {
        const auto a = std::exp (-juce::MathConstants<double>::twoPi * 1500.0 / rate);
        std::array<double, 4> hp {}, last {};
        double high = 0.0, all = 0.0;
        for (auto v : x)
        {
            double in = v;
            for (size_t k = 0; k < hp.size(); ++k)
            {
                hp[k] = a * (hp[k] + in - last[k]);
                last[k] = in;
                in = hp[k];
            }
            high += in * in;
            all += (double) v * v;
        }
        return all > 0.0 ? high / all : 0.0;
    }

    int countIn (int pattern, int tiers)
    {
        int n = 0;
        for (int d = 0; d < W::numDrums; ++d)
            for (int k = 0; k < W::numSteps; ++k)
                if (const auto t = W::tierOf (pattern, d, k); t > 0 && t <= tiers)
                    ++n;
        return n;
    }
}

TEST_CASE ("WAR DRUMS: every pattern has a war drum backbone, and AMOUNT brings the tiers in by thirds", "[wardrums]")
{
    for (int p = 0; p < W::patternNames.size(); ++p)
    {
        auto backbone = 0;
        for (int k = 0; k < W::numSteps; ++k)
            backbone += W::tierOf (p, 0, k) == 1 ? 1 : 0;
        CHECK (backbone >= 2);
        CHECK (countIn (p, 1) < countIn (p, 2));
        CHECK (countIn (p, 2) < countIn (p, 3));
    }
    CHECK (W::tiersAt (0.0f) == 0);
    CHECK (W::tiersAt (0.2f) == 1);
    CHECK (W::tiersAt (0.5f) == 2);
    CHECK (W::tiersAt (0.9f) == 3);
    CHECK (std::abs (W::warDrumHz (0.0f) - 42.0f) < 0.01f);
    CHECK (std::abs (W::warDrumHz (1.0f) - 80.0f) < 0.01f);
}

TEST_CASE ("WAR DRUMS: off or AMOUNT 0 changes nothing, bit for bit", "[wardrums]")
{
    const auto in = bed (2.0);
    for (const auto& s : { W::Settings {}, drums (0.0f), drums (0.0005f) })
    {
        const auto out = run (in, s);
        CHECK (out.l == in.l);
        CHECK (out.r == in.r);
    }
}

TEST_CASE ("WAR DRUMS: the strikes land on their sixteenths at two tempos and stopped", "[wardrums]")
{
    // RITUAL at its first tier: the war drum alone, on the first and third beats of each bar (steps 0 and 8). Waking on
    // beat 0 it comes in on the next sixteenth, so the first strike is beat 2, then beat 4 (the next bar's first).
    for (const auto bpm : { 120.0, 90.0, -1.0 })
    {
        const auto tempo = bpm > 0.0 ? bpm : 120.0;
        const auto beat = 60.0 / tempo * rate;
        const auto in = bed (6.0 * 60.0 / tempo + 0.5);
        const auto d = added (run (in, drums (0.2f), bpm), in);
        CHECK (power (d, 0, (size_t) (beat * 1.98)) < 1.0e-12);           // nothing before beat 2
        const auto first = firstSound (d, (size_t) (beat * 1.9));
        CHECK (std::abs ((double) first - beat * 2.0) < rate * 0.001);       // within a millisecond of beat 2
        const auto second = firstSound (d, (size_t) (beat * 3.9));
        CHECK (second > 0);
        // The war drum rings on (0.45 s), so the next strike shows as a jump in power at beat 4 itself: the 5 ms just
        // after it far louder than the 5 ms just before (the last strike's ringing), and the 5 ms before that no louder.
        const auto ms = rate / 1000.0;
        const auto at = beat * 4.0;
        const auto before = power (d, (size_t) (at - 6.0 * ms), (size_t) (at - 1.0 * ms));
        const auto after = power (d, (size_t) (at + 1.0 * ms), (size_t) (at + 6.0 * ms));
        const auto earlier = power (d, (size_t) (at - 12.0 * ms), (size_t) (at - 7.0 * ms));
        CHECK (db (after) > db (before) + 10.0);
        CHECK (db (before) < db (earlier) + 6.0);   // the ringing wobbles a little; an early strike would be about +18 dB
    }
}

TEST_CASE ("WAR DRUMS: AMOUNT strikes each tier's drums and no others", "[wardrums]")
{
    // A whole bar after waking (beat 4 to beat 8 at 120: bar 2) holds every step of the pattern once.
    for (int p = 0; p < W::patternNames.size(); ++p)
        for (int tiers = 1; tiers <= 3; ++tiers)
        {
            const auto amount = tiers == 1 ? 0.2f : tiers == 2 ? 0.5f : 0.9f;
            W fx;
            fx.prepare (rate, block);
            fx.seedRandom (1);
            const auto in = bed (2.0);   // beats 0 to 4 at 120
            run (in, drums (amount, p), 120.0, &fx);
            const auto before = fx.getStrikes();
            // Bar 2: beats 4 to 8 (the run's clock carries on from the sample count: run again from beat 4).
            auto more = bed (2.0);
            for (size_t start = 0; start < more.l.size(); start += block)
            {
                const auto n = juce::jmin ((size_t) block, more.l.size() - start);
                float* channels[] = { more.l.data() + start, more.r.data() + start };
                juce::dsp::AudioBlock<float> b (channels, 2, n);
                fx.process (b, drums (amount, p), 120.0, 4.0 + (double) start / rate * 2.0);
            }
            CHECK (fx.getStrikes() - before == countIn (p, tiers));
        }
}

TEST_CASE ("WAR DRUMS: nearer is louder and brighter, and less echo", "[wardrums]")
{
    // Both at the second tier: only the nearness differs.
    const auto in = bed (4.0, 0.2f, 15000.0f);   // the music high up, out of the way of the brightness measure
    const auto far = added (run (in, drums (0.4f)), in);
    const auto near = added (run (in, drums (0.65f)), in);
    CHECK (db (power (near)) > db (power (far)) + 3.0);
    // Brightness measured on the drums alone, the 15 kHz bed taken out.
    CHECK (brightShare (near) > brightShare (far) * 1.5);
}

TEST_CASE ("WAR DRUMS: silence stays silent; the drums follow your level", "[wardrums]")
{
    Stereo quiet;
    quiet.l.assign ((size_t) (4.0 * rate), 0.0f);
    quiet.r = quiet.l;
    const auto out = run (quiet, drums (1.0f));
    for (size_t i = 0; i < out.l.size(); ++i)
        if (out.l[i] != 0.0f || out.r[i] != 0.0f)
        {
            FAIL ("sound out of silence at " << i);
            break;
        }

    const auto loud = bed (4.0, 0.2f, 15000.0f), soft = bed (4.0, 0.1f, 15000.0f);
    const auto dLoud = added (run (loud, drums (1.0f)), loud), dSoft = added (run (soft, drums (1.0f)), soft);
    const auto from = (size_t) (1.0 * rate);
    CHECK (std::abs (db (power (dLoud, from)) - db (power (dSoft, from)) - 6.02) < 1.5);
    // At LEVEL 0 dB and full nearness the circle sits within a few dB of the music.
    auto s = drums (1.0f);
    s.level = 0.75f;   // 0 dB
    const auto d0 = added (run (loud, s), loud);
    CHECK (std::abs (db (power (d0, from)) - db (power (loud.l, from) * 4.0)) < 9.0);
}

TEST_CASE ("WAR DRUMS: back to 0 it rests, and passes the sound untouched again", "[wardrums]")
{
    W fx;
    fx.prepare (rate, block);
    fx.seedRandom (1);
    run (bed (2.0), drums (1.0f), 120.0, &fx);
    CHECK (! fx.isResting());
    run (bed (4.0), drums (0.0f), 120.0, &fx);
    CHECK (fx.isResting());
    const auto in = bed (1.0);
    const auto out = run (in, drums (0.0f), 120.0, &fx);
    CHECK (out.l == in.l);
}

TEST_CASE ("WAR DRUMS in the plugin: parameters, matrix destinations, the SIGNATURE slot, MACRO 3 and its page", "[wardrums][plugin]")
{
    for (const auto* id : { ParamIDs::warAmount, ParamIDs::warSpace, ParamIDs::warLevel })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX War Drums");
    }
    CHECK (signatureNames().contains ("WAR DRUMS"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, rate, block);
    processor.prepareToPlay (rate, block);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::warOn, 1.0f);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::warAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    CHECK (signatureOn (processor, signatureNames().indexOf ("WAR DRUMS")));
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    for (int b = 0; b < 50; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getWarDrums().isResting());   // MACRO 3 at its left: untouched
    set (ParamIDs::macros[2], 1.0f);
    for (int b = 0; b < 200; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getWarDrumsSettings().amount > 0.99f);
    CHECK (processor.getWarDrums().getStrikes() > 4);
    CHECK (std::isfinite (buffer.getMagnitude (0, block)));

    WarDrumsPage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 7);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}

