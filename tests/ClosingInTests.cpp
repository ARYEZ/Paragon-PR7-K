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
    CHECK (std::abs (outDb - inDb) < 3.0);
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
    CHECK (signatureNames()[signatureNames().size() - 1] == "CLOSING IN");
    CHECK (effects::ClosingIn::lengthNames == juce::StringArray { "1 BAR", "2 BARS", "4 BARS" });

    processor.setPlayConfigDetails (0, 2, sampleRate, blockSize);
    processor.prepareToPlay (sampleRate, blockSize);
    ClosingInPage page (processor);
    page.setSize (1400, 600);
    CHECK (page.getShownControls().size() == 7);
    CHECK (page.getDisplay().getWidth() > 600);
}
