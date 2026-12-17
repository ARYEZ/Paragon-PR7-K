#include "IceFire.h"

namespace effects
{
    namespace
    {
        constexpr float lineMs[IceFire::numLines] { 53.0f, 61.0f, 71.0f, 79.0f, 89.0f, 97.0f, 109.0f, 127.0f };
        constexpr float amountSeconds = 0.03f, sideSeconds = 0.05f, levelSeconds = 0.3f, restSeconds = 0.3f;
        constexpr float followUpSeconds = 0.01f, followDownSeconds = 0.12f, presenceGone = 6.0e-4f;
        constexpr float gainLow = 0.35f, gainHigh = 1.6f;
        constexpr float thinShare = 0.9f, glassShare = 0.5f;     // ICE's body
        constexpr float warmShare = 0.75f, darkShare = 0.55f, maxDrive = 4.0f, driveRef = 0.3f, hazeShare = 0.4f;   // FIRE's
        constexpr float hazeMs = 2.0f, hazeSwingMs = 1.2f, hazeHzLeft = 0.9f, hazeHzRight = 1.3f;
        constexpr float cloudIn = 0.3f, cloudDry = 0.12f, cloudOut = 0.7f;
        constexpr float roarMakeUp = 6.0f, crackMakeUp = 6.0f, popMakeUp = 3.0f, pingLevel = 0.35f;
        constexpr float twoPi = juce::MathConstants<float>::twoPi;

        float onePoleCoef (float hz, float rate) noexcept
        {
            return 1.0f - std::exp (-twoPi * juce::jlimit (5.0f, 0.45f * rate, hz) / rate);
        }
        float smoothCoef (float seconds, float rate) noexcept { return 1.0f - std::exp (-1.0f / (seconds * rate)); }
    }

    void IceFire::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        const auto rate = (float) sampleRate;
        amountCoef = smoothCoef (amountSeconds, rate);
        sideCoef = smoothCoef (sideSeconds, rate);
        levelCoef = smoothCoef (levelSeconds, rate);
        followUp = smoothCoef (followUpSeconds, rate);
        followDown = smoothCoef (followDownSeconds, rate);
        shifter.prepare (sampleRate);
        for (int k = 0; k < numLines; ++k)
        {
            lengths[(size_t) k] = juce::jmax (8, (int) std::round (lineMs[k] * 0.001 * sampleRate));
            lines[(size_t) k].assign ((size_t) lengths[(size_t) k], 0.0f);
        }
        hazeSize = juce::nextPowerOfTwo ((int) std::ceil (0.01 * sampleRate) + 4);
        for (auto& h : haze)
            h.assign ((size_t) hazeSize, 0.0f);
        reset();
    }

    void IceFire::reset() noexcept
    {
        resting = true;
        amountNow = 0.0f;
        thinA = thinB = glassLow = warmLow = darkLow = roarA = roarB = {};
        shifter.reset();
        cloudHigh = 0.0f;
        for (auto& l : lines)
            std::fill (l.begin(), l.end(), 0.0f);
        writes = {};
        lineLow = {};
        cloudEnergy = 0.0f;
        for (auto& h : haze)
            std::fill (h.begin(), h.end(), 0.0f);
        hazeWrite = 0;
        flicker = flickerTo = 1.0f;
        flickerHold = 0;
        sparks = {};
        untilIceSpark = untilFireSpark = 0.0;
        follower = powerIn = powerOut = 0.0f;
        gain = 1.0f;
        settledSamples = 0;
        flash = 0.0f;
        heatShown.store (0.0f);
        cloudShown.store (0.0f);
        flashShown.store (0.0f);
    }

    void IceFire::spark (bool ice, float width) noexcept
    {
        auto* slot = &sparks[0];
        for (auto& s : sparks)
        {
            if (! s.live) { slot = &s; break; }
            if (s.age > slot->age) slot = &s;
        }
        const auto rate = (float) sampleRate;
        const auto u = unit();
        Spark s;
        s.live = true;
        s.ice = ice;
        const auto hz = ice ? 2500.0f * std::pow (8000.0f / 2500.0f, unit()) : 1000.0f * std::pow (4.5f, unit());
        const auto q = ice ? 6.0f : 1.5f;
        const auto g = std::tan (juce::MathConstants<float>::pi * juce::jmin (hz, 0.45f * rate) / rate);
        s.k = 1.0f / q;
        s.a1 = 1.0f / (1.0f + g * (g + s.k));
        s.a2 = g * s.a1;
        s.a3 = g * s.a2;
        s.decay = ice ? 0.004f + 0.011f * u : 0.0006f + 0.0024f * u;
        const auto strength = ice ? 0.4f + 0.6f * unit() : 0.2f + 0.8f * unit();
        s.level = strength * strength * (ice ? crackMakeUp : popMakeUp);
        s.pingHz = ice ? 4000.0f + 3000.0f * unit() : 0.0f;
        const auto pan = juce::jlimit (-1.0f, 1.0f, noise() * juce::jlimit (0.0f, 1.0f, width));
        const auto angle = (pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
        s.panL = std::cos (angle);
        s.panR = std::sin (angle);
        *slot = s;
        sparkCount.fetch_add (1, std::memory_order_relaxed);
        flash = 1.0f;
    }

    float IceFire::readHaze (int channel, float delaySamples) const noexcept
    {
        const auto& h = haze[(size_t) channel];
        const auto place = (float) hazeWrite - delaySamples;
        const auto whole = (int) std::floor (place);
        const auto frac = place - (float) whole;
        const auto a = h[(size_t) (whole & (hazeSize - 1))];
        const auto b = h[(size_t) ((whole + 1) & (hazeSize - 1))];
        return a + (b - a) * frac;
    }

    void IceFire::process (juce::dsp::AudioBlock<float> block, const Settings& s) noexcept
    {
        const auto target = s.on && s.amount >= 0.001f ? juce::jlimit (0.0f, 1.0f, s.amount) : 0.0f;
        if (resting && target <= 0.0f)
            return;
        if (resting)
            sideNow = s.side == 1 ? 1.0f : 0.0f;   // woken: straight onto its side
        resting = false;

        const auto rate = (float) sampleRate;
        const auto sideTarget = s.side == 1 ? 1.0f : 0.0f;
        const auto air = juce::jlimit (0.0f, 1.0f, s.air);
        const auto crackle = juce::jlimit (0.0f, 1.0f, s.crackle);
        thinCoef = onePoleCoef (thinHz (s.tone), rate);
        glassCoef = onePoleCoef (4000.0f, rate);
        warmCoef = onePoleCoef (220.0f, rate);
        darkCoef = onePoleCoef (darkHz (s.tone), rate);
        cloudHighCoef = onePoleCoef (400.0f, rate);
        cloudLoopCoef = onePoleCoef (7000.0f, rate);
        roarCoef = onePoleCoef (160.0f, rate);
        {
            auto loop = 0.0f;
            for (const auto l : lengths)
                loop += (float) l;
            loop /= (float) numLines * rate;
            // Turned back down, the cloud melts within 2 s rather than ringing its full length.
            const auto seconds = target > 0.0f ? cloudSeconds (air) : juce::jmin (cloudSeconds (air), 2.0f);
            cloudFeedback = std::pow (10.0f, -3.0f * loop / seconds);
        }
        const auto cloudGain = cloudOut * (0.35f + 0.65f * air);
        const auto hazeBase = hazeMs * 0.001f * rate, hazeSwing = hazeSwingMs * 0.001f * rate;

        auto* left = block.getChannelPointer (0);
        auto* right = block.getNumChannels() > 1 ? block.getChannelPointer (1) : nullptr;
        const auto n = (int) block.getNumSamples();
        auto cloudMost = 0.0f;

        for (int i = 0; i < n; ++i)
        {
            amountNow += (target - amountNow) * amountCoef;
            if (target <= 0.0f && amountNow < 1.0e-5f)
                amountNow = 0.0f;
            sideNow += (sideTarget - sideNow) * sideCoef;
            if (std::abs (sideTarget - sideNow) < 1.0e-4f)
                sideNow = sideTarget;
            const auto iceA = amountNow * (1.0f - sideNow), fireA = amountNow * sideNow;
            // (1.80.0, for speed, the same numbers) FIRE's drive and its scale, worked out once a sample (it was once
            // a side) and only when the drive has moved (the same drive gives the same tanh).
            const auto drive = 1.0f + maxDrive * fireA;
            if (fireA > 0.0f && drive != scaledDrive)
            {
                scaledDrive = drive;
                driveScale = driveRef / std::tanh (driveRef * drive);
            }

            const auto inL = left[i], inR = right != nullptr ? right[i] : inL;
            const auto level = juce::jmax (std::abs (inL), std::abs (inR));
            follower += (level - follower) * (level > follower ? followUp : followDown);
            const auto present = follower > presenceGone;

            float x[2] { inL, inR };
            for (int c = 0; c < 2; ++c)
            {
                auto v = x[c];
                // ICE: the body thinned and the top made glassy.
                thinA[(size_t) c] += (v - thinA[(size_t) c]) * thinCoef;
                thinB[(size_t) c] += (thinA[(size_t) c] - thinB[(size_t) c]) * thinCoef;
                v -= iceA * thinShare * thinB[(size_t) c];
                glassLow[(size_t) c] += (v - glassLow[(size_t) c]) * glassCoef;
                v += iceA * glassShare * (v - glassLow[(size_t) c]);
                // FIRE: the lows warmed, the top darkened, driven.
                warmLow[(size_t) c] += (v - warmLow[(size_t) c]) * warmCoef;
                v += fireA * warmShare * warmLow[(size_t) c];
                darkLow[(size_t) c] += (v - darkLow[(size_t) c]) * darkCoef;
                v += fireA * darkShare * (darkLow[(size_t) c] - v);
                if (fireA > 0.0f)
                {
                    const auto driven = std::tanh (drive * v) * driveScale;
                    v += fireA * (driven - v);
                }
                x[c] = v;
            }

            // FIRE's heat haze: each side read from a short swaying delay, blended in.
            haze[0][(size_t) hazeWrite] = x[0];
            haze[1][(size_t) hazeWrite] = x[1];
            for (int c = 0; c < 2; ++c)
            {
                hazePhase[c] += (c == 0 ? hazeHzLeft : hazeHzRight) / sampleRate;
                if (hazePhase[c] >= 1.0)
                    hazePhase[c] -= 1.0;
            }
            if (fireA > 0.0f)
                for (int c = 0; c < 2; ++c)
                {
                    const auto d = hazeBase + hazeSwing * std::sin (twoPi * (float) hazePhase[c]);
                    x[c] += fireA * hazeShare * (readHaze (c, d) - x[c]);
                }
            hazeWrite = (hazeWrite + 1) & (hazeSize - 1);

            // ICE's frozen cloud: the middle an octave up (the shifter always hears it while awake), thinned, into the
            // lines; the cloud rings on as AMOUNT comes down.
            const auto mid = 0.5f * (x[0] + x[1]);
            const auto shifted = shifter.processSample (mid, 2.0f);
            cloudHigh += (shifted - cloudHigh) * cloudHighCoef;
            const auto feed = iceA * (cloudIn * (shifted - cloudHigh) + cloudDry * mid);
            std::array<float, numLines> y {};
            auto sum = 0.0f;
            for (int k = 0; k < numLines; ++k)
            {
                y[(size_t) k] = lines[(size_t) k][(size_t) writes[(size_t) k]];
                sum += y[(size_t) k];
            }
            for (int k = 0; k < numLines; ++k)
            {
                const auto mixed = y[(size_t) k] - 0.25f * sum;   // 2 / N with N = 8
                lineLow[(size_t) k] += (mixed - lineLow[(size_t) k]) * cloudLoopCoef;
                lines[(size_t) k][(size_t) writes[(size_t) k]] = feed + cloudFeedback * lineLow[(size_t) k];
                if (++writes[(size_t) k] >= lengths[(size_t) k])
                    writes[(size_t) k] = 0;
            }
            const auto wetL = (y[0] + y[2] + y[4] + y[6]) * 0.5f * cloudGain;
            const auto wetR = (y[1] + y[3] + y[5] + y[7]) * 0.5f * cloudGain;
            cloudEnergy = wetL * wetL + wetR * wetR;
            cloudMost = juce::jmax (cloudMost, cloudEnergy);
            auto outL = x[0] + wetL, outR = x[1] + wetR;

            // The level kept, held while nothing comes in (the cloud rings out).
            powerIn += (inL * inL + inR * inR - powerIn) * levelCoef;
            powerOut += (outL * outL + outR * outR - powerOut) * levelCoef;
            const auto wanted = amountNow <= 0.0f ? 1.0f
                              : present && powerOut > 1.0e-12f ? juce::jlimit (gainLow, gainHigh, std::sqrt (powerIn / powerOut))
                              : gain;
            gain += (wanted - gain) * amountCoef;
            if (amountNow <= 0.0f && std::abs (gain - 1.0f) < 1.0e-4f)
                gain = 1.0f;
            outL *= gain;
            outR *= gain;

            // The roar, the cracks and the pops, as loud as the music lets them be.
            const auto music = present ? juce::jmin (0.25f, follower) : 0.0f;
            if (fireA > 0.0f && music > 0.0f && air > 0.0f)
            {
                if (--flickerHold <= 0)
                {
                    flickerTo = 0.4f + 0.6f * unit();
                    flickerHold = (int) ((0.03f + 0.12f * unit()) * rate);
                }
                flicker += (flickerTo - flicker) * 0.002f;
                const auto r = fireA * air * music * flicker * roarMakeUp;
                for (int c = 0; c < 2; ++c)
                {
                    roarA[(size_t) c] += (noise() - roarA[(size_t) c]) * roarCoef;
                    roarB[(size_t) c] += (roarA[(size_t) c] - roarB[(size_t) c]) * roarCoef;
                }
                outL += roarB[0] * r;
                outR += roarB[1] * r;
            }
            if (music > 0.0f)
            {
                if (const auto iceRate = crackRate (iceA, crackle); iceRate > 0.0f)
                {
                    untilIceSpark -= iceRate / sampleRate;
                    if (untilIceSpark <= 0.0)
                    {
                        spark (true, s.width);
                        untilIceSpark += -std::log (juce::jmax (1.0e-6f, unit()));
                    }
                }
                if (const auto fireRate = popRate (fireA, crackle); fireRate > 0.0f)
                {
                    untilFireSpark -= fireRate / sampleRate;
                    if (untilFireSpark <= 0.0)
                    {
                        spark (false, s.width);
                        untilFireSpark += -std::log (juce::jmax (1.0e-6f, unit()));
                    }
                }
            }
            for (auto& sp : sparks)
            {
                if (! sp.live)
                    continue;
                const auto t = sp.age / rate;
                sp.age += 1.0f;
                const auto v3 = noise() - sp.s2;
                const auto v1 = sp.a1 * sp.s1 + sp.a2 * v3;
                const auto v2 = sp.s2 + sp.a2 * sp.s1 + sp.a3 * v3;
                sp.s1 = 2.0f * v1 - sp.s1;
                sp.s2 = 2.0f * v2 - sp.s2;
                auto v = sp.k * v1 * std::exp (-t / sp.decay);
                if (sp.ice)
                {
                    const auto hz = sp.pingHz * (0.25f + 0.75f * std::exp (-t / 0.02f));
                    sp.pingPhase += hz / sampleRate;
                    v += pingLevel * (float) std::sin (juce::MathConstants<double>::twoPi * sp.pingPhase) * std::exp (-t / 0.03f);
                }
                v *= sp.level * music;
                outL += v * sp.panL;
                outR += v * sp.panR;
                if (t > juce::jmax (8.0f * sp.decay, sp.ice ? 0.2f : 0.0f))
                    sp.live = false;
            }

            left[i] = outL;
            if (right != nullptr)
                right[i] = outR;
        }

        flash *= std::exp (-(float) n / (0.12f * rate));
        heatShown.store (amountNow * (2.0f * sideNow - 1.0f), std::memory_order_relaxed);
        cloudShown.store (juce::jlimit (0.0f, 1.0f, 4.0f * std::sqrt (cloudMost)), std::memory_order_relaxed);
        flashShown.store (flash, std::memory_order_relaxed);

        // At rest: AMOUNT 0, the cloud died, no spark sounding, the gain back at 1 for 0.3 s.
        auto anySpark = false;
        for (const auto& sp : sparks)
            anySpark = anySpark || sp.live;
        if (target <= 0.0f && amountNow <= 0.0f && gain == 1.0f && cloudMost < 1.0e-10f && ! anySpark)
        {
            settledSamples += n;
            if ((float) settledSamples > restSeconds * rate)
                reset();
        }
        else
            settledSamples = 0;
    }
}
