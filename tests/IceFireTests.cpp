// ICE AND FIRE (1.73.0, SEVEN KINGDOMS' signature): the sound freezes or burns as AMOUNT rises. Off or AMOUNT 0 bit for
// bit untouched; ICE thins the body and brightens the top, FIRE warms the lows, darkens the top and drives it; ICE's
// frozen cloud rings on after the sound stops; the cracks and pops come at their rates; silence stays silent; the level
// is kept; back to rest bit for bit; in the plugin its parameters, matrix destinations, the SIGNATURE slot, MACRO 3 and
// its page.
#include "ModDestinations.h"
#include "PluginProcessor.h"
#include "dsp/effects/IceFire.h"
#include "ui/IceFirePage.h"
#include "ui/RackSpecs.h"

#include <catch2/catch_test_macros.hpp>

#include <cmath>
#include <vector>

namespace
{
    constexpr double rate = 48000.0;
    constexpr int block = 512;
    using I = effects::IceFire;

    struct Stereo
    {
        std::vector<float> l, r;
    };

    // Sines at the given frequencies and levels on both sides, `seconds` long (then `silence` seconds of nothing).
    Stereo tones (double seconds, std::vector<std::pair<float, float>> partials, double silence = 0.0)
    {
        Stereo s;
        s.l.assign ((size_t) ((seconds + silence) * rate), 0.0f);
        for (size_t i = 0; i < (size_t) (seconds * rate); ++i)
            for (const auto& [hz, level] : partials)
                s.l[i] += level * (float) std::sin (juce::MathConstants<double>::twoPi * hz * (double) i / rate);
        s.r = s.l;
        return s;
    }

    // A saw-like chord of harmonics on A2 (110 Hz), each 1 / n.
    Stereo sawish (double seconds, float level = 0.15f, double silence = 0.0)
    {
        std::vector<std::pair<float, float>> p;
        for (int n = 1; n <= 40; ++n)
            p.push_back ({ 110.0f * (float) n, level / (float) n });
        return tones (seconds, p, silence);
    }

    I::Settings fx (float amount, int side, float crackle = 0.0f, float air = 0.5f)
    {
        I::Settings s;
        s.on = true;
        s.amount = amount;
        s.side = side;
        s.crackle = crackle;
        s.air = air;
        return s;
    }

    Stereo run (Stereo in, const I::Settings& s, I* use = nullptr)
    {
        I local;
        auto& e = use != nullptr ? *use : local;
        if (use == nullptr)
        {
            e.prepare (rate, block);
            e.seedRandom (1);
        }
        for (size_t start = 0; start < in.l.size(); start += block)
        {
            const auto n = juce::jmin ((size_t) block, in.l.size() - start);
            float* channels[] = { in.l.data() + start, in.r.data() + start };
            e.process (juce::dsp::AudioBlock<float> (channels, 2, n), s);
        }
        return in;
    }

    double power (const std::vector<float>& x, size_t from = 0, size_t to = 0)
    {
        to = to == 0 ? x.size() : to;
        double sum = 0.0;
        for (size_t i = from; i < to; ++i)
            sum += (double) x[i] * x[i];
        return sum / (double) juce::jmax ((size_t) 1, to - from);
    }
    double db (double p) { return 10.0 * std::log10 (p + 1.0e-30); }

    // The level of one frequency (Goertzel) over a stretch.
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
}

TEST_CASE ("ICE AND FIRE: off or at 0 the sound passes untouched, bit for bit", "[icefire]")
{
    const auto in = sawish (1.0);
    auto off = fx (1.0f, 1, 1.0f, 1.0f);
    off.on = false;
    CHECK (run (in, off).l == in.l);
    CHECK (run (in, fx (0.0f, 0, 1.0f, 1.0f)).l == in.l);
    CHECK (run (in, fx (0.0005f, 1, 1.0f, 1.0f)).r == in.r);
}

TEST_CASE ("ICE AND FIRE: ICE thins the body and brightens the top; FIRE warms the lows and darkens the top", "[icefire]")
{
    const auto in = tones (2.0, { { 110.0f, 0.15f }, { 6000.0f, 0.05f } });
    const auto from = (size_t) (1.0 * rate), to = (size_t) (2.0 * rate);
    const auto tilt = [&] (const Stereo& s) { return toneDb (s.l, 6000.0, from, to) - toneDb (s.l, 110.0, from, to); };
    const auto plain = tilt (in);
    auto frozen = fx (1.0f, 0, 0.0f, 0.0f);
    const auto burnt = fx (1.0f, 1, 0.0f, 0.0f);
    const auto ice = tilt (run (in, frozen)), fire = tilt (run (in, burnt));
    INFO ("plain " << plain << " ice " << ice << " fire " << fire);
    CHECK (ice > plain + 6.0);    // the lows taken out, the top brighter
    CHECK (fire < plain - 6.0);   // the lows lifted, the top darker
}

TEST_CASE ("ICE AND FIRE: FIRE drives the sound (a sine's 3rd harmonic grows), ICE doesn't", "[icefire]")
{
    const auto in = tones (1.5, { { 220.0f, 0.3f } });
    const auto from = (size_t) (0.5 * rate), to = (size_t) (1.5 * rate);
    const auto third = [&] (const Stereo& s) { return toneDb (s.l, 660.0, from, to) - toneDb (s.l, 220.0, from, to); };
    auto burnt = fx (1.0f, 1, 0.0f, 0.0f);
    CHECK (third (run (in, burnt)) > third (in) + 30.0);
    CHECK (third (run (in, burnt)) > -40.0);
    CHECK (third (run (in, fx (1.0f, 0, 0.0f, 0.0f))) < -60.0);
}

TEST_CASE ("ICE AND FIRE: ICE's frozen cloud rings on after the sound stops; FIRE leaves none", "[icefire]")
{
    const auto in = sawish (2.0, 0.15f, 3.0);
    const auto tailFrom = (size_t) (2.5 * rate), tailTo = (size_t) (3.5 * rate);
    const auto playing = db (power (in.l, (size_t) (1.0 * rate), (size_t) (2.0 * rate)));
    const auto ice = run (in, fx (1.0f, 0, 0.0f, 1.0f));
    const auto fire = run (in, fx (1.0f, 1, 0.0f, 1.0f));
    INFO ("ice tail " << db (power (ice.l, tailFrom, tailTo)) - playing << " fire tail " << db (power (fire.l, tailFrom, tailTo)) - playing);
    CHECK (db (power (ice.l, tailFrom, tailTo)) > playing - 40.0);
    CHECK (db (power (fire.l, tailFrom, tailTo)) < playing - 50.0);   // only the roar dying with the music's follower
    CHECK (db (power (ice.l, tailFrom, tailTo)) > db (power (fire.l, tailFrom, tailTo)) + 30.0);
    // AIR sets how long: at 0 the cloud has mostly died by then.
    const auto short_ = run (in, fx (1.0f, 0, 0.0f, 0.0f));
    CHECK (db (power (short_.l, tailFrom, tailTo)) < db (power (ice.l, tailFrom, tailTo)) - 6.0);
}

TEST_CASE ("ICE AND FIRE: the cracks and pops come at their rates", "[icefire]")
{
    const auto in = sawish (10.0);
    I ice, fire;
    for (auto* e : { &ice, &fire })
    {
        e->prepare (rate, block);
        e->seedRandom (7);
    }
    run (in, fx (1.0f, 0, 1.0f), &ice);
    run (in, fx (1.0f, 1, 1.0f), &fire);
    INFO ("cracks " << ice.getSparks() << " pops " << fire.getSparks());
    CHECK (ice.getSparks() > 50);    // about 80 in 10 s
    CHECK (ice.getSparks() < 115);
    CHECK (fire.getSparks() > 190);  // about 250
    CHECK (fire.getSparks() < 310);
    I none;
    none.prepare (rate, block);
    run (in, fx (1.0f, 1, 0.0f), &none);
    CHECK (none.getSparks() == 0);
}

TEST_CASE ("ICE AND FIRE: silence stays silent", "[icefire]")
{
    Stereo quiet;
    quiet.l.assign ((size_t) (3.0 * rate), 0.0f);
    quiet.r = quiet.l;
    for (const auto side : { 0, 1 })
    {
        const auto out = run (quiet, fx (1.0f, side, 1.0f, 1.0f));
        auto most = 0.0f;
        for (size_t i = 0; i < out.l.size(); ++i)
            most = juce::jmax (most, std::abs (out.l[i]), std::abs (out.r[i]));
        CHECK (most == 0.0f);
    }
}

TEST_CASE ("ICE AND FIRE: the level is kept within 3 dB at every amount", "[icefire]")
{
    const auto in = sawish (4.0);
    const auto from = (size_t) (2.0 * rate);
    const auto plain = db (power (in.l, from) + power (in.r, from));
    for (const auto side : { 0, 1 })
        for (const auto amount : { 0.3f, 0.6f, 1.0f })
        {
            const auto out = run (in, fx (amount, side, 1.0f, 1.0f));
            const auto level = db (power (out.l, from) + power (out.r, from));
            INFO ("side " << side << " amount " << amount << ": " << level - plain << " dB");
            CHECK (std::abs (level - plain) < 3.0);
        }
}

TEST_CASE ("ICE AND FIRE: back to 0 it rests, and passes the sound untouched again", "[icefire]")
{
    for (const auto side : { 0, 1 })
    {
        I e;
        e.prepare (rate, block);
        e.seedRandom (1);
        run (sawish (2.0), fx (1.0f, side, 1.0f, 1.0f), &e);
        CHECK (! e.isResting());
        run (sawish (16.0), fx (0.0f, side, 1.0f, 1.0f), &e);
        CHECK (e.isResting());
        const auto in = sawish (1.0);
        CHECK (run (in, fx (0.0f, side), &e).l == in.l);
    }
}

TEST_CASE ("ICE AND FIRE in the plugin: parameters, matrix destinations, the SIGNATURE slot, MACRO 3 and its page", "[icefire][plugin]")
{
    for (const auto* id : { ParamIDs::icefireAmount, ParamIDs::icefireAir, ParamIDs::icefireCrackle })
    {
        REQUIRE (ModDestinations::find (id) != nullptr);
        CHECK (ModDestinations::find (id)->group == "FX Ice And Fire");
    }
    CHECK (signatureNames().contains ("ICE AND FIRE"));
    ParagonX1AudioProcessor processor;
    processor.setPlayConfigDetails (0, 2, rate, block);
    processor.prepareToPlay (rate, block);
    processor.seedRandomForTest (1);
    const auto set = [&processor] (const char* id, float value)
    {
        auto* parameter = processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::icefireOn, 1.0f);
    set (ParamIDs::icefireSide, 1.0f);
    auto m = processor.getModMatrix();
    m.routes.push_back ({ true, "macro3", ParamIDs::icefireAmount, 1.0f, false, 0.0f, 0.0f });
    processor.setModMatrix (m);
    CHECK (signatureOn (processor, signatureNames().indexOf ("ICE AND FIRE")));
    juce::AudioBuffer<float> buffer (2, block);
    juce::MidiBuffer midi;
    processor.getKeyboardState().noteOn (1, 57, 0.9f);
    for (int b = 0; b < 50; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getIceFire().isResting());   // MACRO 3 at its left: untouched
    set (ParamIDs::macros[2], 1.0f);
    for (int b = 0; b < 200; ++b)
    {
        buffer.clear();
        processor.processBlock (buffer, midi);
    }
    CHECK (processor.getIceFireSettings().amount > 0.99f);
    CHECK (processor.getIceFire().getHeat() > 0.95f);
    CHECK (processor.getIceFire().getSparks() > 4);
    CHECK (std::isfinite (buffer.getMagnitude (0, block)));

    IceFirePage page (processor);
    page.setSize (1200, 700);
    CHECK (page.getShownControls().size() == 7);
    juce::Image image (juce::Image::ARGB, 1200, 700, true);
    juce::Graphics g (image);
    page.paintEntireComponent (g, false);
}
