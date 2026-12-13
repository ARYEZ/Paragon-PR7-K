#include "ZeroG.h"

namespace effects
{
    namespace
    {
        constexpr float lineMs[ZeroG::numLines] { 47.0f, 59.0f, 67.0f, 73.0f, 83.0f, 101.0f, 113.0f, 131.0f };
        constexpr float amountSeconds = 0.03f, levelSeconds = 0.3f, restSeconds = 0.3f;
        constexpr float weightUpSeconds = 0.01f, weightDownSeconds = 0.004f;
        constexpr float followUpSeconds = 0.01f, followDownSeconds = 0.3f, presenceGone = 6.0e-4f;
        constexpr float gainLow = 0.35f, gainHigh = 1.6f;
        constexpr float lowHz = 300.0f;
        constexpr float shimmerIn = 0.3f, shimmerOut = 0.6f;
        constexpr float pumpShare = 0.6f, pumpAttackBeats = 0.01f, pumpReleaseBeats = 0.12f, pumpBeats = 4.0f;
        constexpr float boomMakeUp = 1.2f, thumpShare = 0.5f;
        constexpr float twoPi = juce::MathConstants<float>::twoPi;

        float onePoleCoef (float hz, float rate) noexcept
        {
            return 1.0f - std::exp (-twoPi * juce::jlimit (5.0f, 0.45f * rate, hz) / rate);
        }
        float smoothCoef (float seconds, float rate) noexcept { return 1.0f - std::exp (-1.0f / (seconds * rate)); }
    }

    void ZeroG::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        const auto rate = (float) sampleRate;
        amountCoef = smoothCoef (amountSeconds, rate);
        weightUp = smoothCoef (weightUpSeconds, rate);
        weightDown = smoothCoef (weightDownSeconds, rate);
        levelCoef = smoothCoef (levelSeconds, rate);
        followUp = smoothCoef (followUpSeconds, rate);
        followDown = smoothCoef (followDownSeconds, rate);
        lowG = std::tan (juce::MathConstants<float>::pi * lowHz / rate);
        lowK = juce::MathConstants<float>::sqrt2;
        shimmerHighCoef = onePoleCoef (400.0f, rate);
        shimmerLoopCoef = onePoleCoef (7000.0f, rate);
        for (auto& l : lifters)
            l.prepare (sampleRate);
        shimmerShifter.prepare (sampleRate);
        for (int k = 0; k < numLines; ++k)
        {
            lengths[(size_t) k] = juce::jmax (8, (int) std::round (lineMs[k] * 0.001 * sampleRate));
            lines[(size_t) k].assign ((size_t) lengths[(size_t) k], 0.0f);
        }
        reset();
        ownBeats = 0.0;
    }

    void ZeroG::reset() noexcept
    {
        resting = true;
        amountNow = weight = 0.0f;
        lastPlace = -1.0;
        lowS1 = lowS2 = {};
        for (auto& l : lifters)
            l.reset();
        shimmerShifter.reset();
        shimmerHigh = 0.0f;
        for (auto& l : lines)
            std::fill (l.begin(), l.end(), 0.0f);
        writes = {};
        lineLow = {};
        landed = false;
        landDepth = 0.0f;
        boomAge = 1.0e9f;
        boomPhase = thumpLow = 0.0f;
        landBeat = -1.0e9;
        follower = powerIn = powerOut = 0.0f;
        gain = 1.0f;
        settledSamples = 0;
        weightShown.store (0.0f);
        liftShown.store (0.0f);
        boomShown.store (0.0f);
    }

    void ZeroG::process (juce::dsp::AudioBlock<float> block, const Settings& s, double bpm, double ppq) noexcept
    {
        const auto n = (int) block.getNumSamples();
        const auto channels = (int) block.getNumChannels();
        if (n == 0 || channels == 0)
            return;
        const auto beatsPerSample = juce::jmax (1.0, bpm) / 60.0 / sampleRate;
        const auto playing = ppq >= 0.0;
        const auto startBeat = playing ? ppq : ownBeats;
        const auto endBeat = startBeat + n * beatsPerSample;
        const auto target = s.on && s.amount >= 0.001f ? juce::jlimit (0.0f, 1.0f, s.amount) : 0.0f;
        const auto cycle = cycleBeats (s.cycle);
        if (resting && target <= 0.0f)
        {
            if (! playing)
                ownBeats = endBeat;
            return;   // untouched, bit for bit
        }
        resting = false;

        const auto rate = (float) sampleRate;
        const auto air = juce::jlimit (0.0f, 1.0f, s.air);
        const auto drop = juce::jlimit (0.0f, 1.0f, s.drop);
        const auto width = juce::jlimit (0.0f, 1.0f, s.width);
        const auto lift = liftSemitones (s.rise);
        {
            auto loop = 0.0f;
            for (const auto l : lengths)
                loop += (float) l;
            loop /= (float) numLines * rate;
            // Turned back down, the shimmer melts within 2 s rather than ringing its full length.
            const auto seconds = target > 0.0f ? shimmerSeconds (air) : juce::jmin (shimmerSeconds (air), 2.0f);
            shimmerFeedback = std::pow (10.0f, -3.0f * loop / seconds);
        }
        const auto shimmerGain = shimmerOut * (0.3f + 0.7f * air);

        auto* left = block.getChannelPointer (0);
        auto* right = channels > 1 ? block.getChannelPointer (1) : nullptr;
        auto shimmerMost = 0.0f, boomMost = 0.0f, liftNow = 0.0f;

        for (int i = 0; i < n; ++i)
        {
            amountNow += (target - amountNow) * amountCoef;
            if (target <= 0.0f && amountNow < 1.0e-5f)
                amountNow = 0.0f;

            // Where in the cycle, and how weightless.
            const auto place = startBeat + i * beatsPerSample;
            const auto inCycle = place - std::floor (place / cycle) * cycle;
            const auto floating = floatBeats (amountNow, s.cycle);
            const auto floatStart = cycle - floating;
            const auto progress = floating > 1.0e-6 && inCycle >= floatStart ? (inCycle - floatStart) / floating : -1.0;
            const auto wanted = progress >= 0.0 ? weightlessAt (progress) : 0.0f;
            // A wrapped cycle (or a jump back) after a float is the landing.
            if (lastPlace >= 0.0 && inCycle < lastPlace && weight > 0.2f)
            {
                landed = true;
                landDepth = weight;
                boomAge = 0.0f;
                boomPhase = 0.0f;
                landBeat = place - inCycle;
                landings.fetch_add (1, std::memory_order_relaxed);
            }
            lastPlace = inCycle;
            weight += (wanted - weight) * (wanted > weight ? weightUp : weightDown);
            if (wanted <= 0.0f && weight < 1.0e-5f)
                weight = 0.0f;

            const auto inL = left[i], inR = right != nullptr ? right[i] : inL;
            const auto level = juce::jmax (std::abs (inL), std::abs (inR));
            follower += (level - follower) * (level > follower ? followUp : followDown);
            const auto present = follower > presenceGone;

            // The float: the lows fall away, the sound drifts up, and spreads.
            const auto semis = progress >= 0.0 ? lift * (float) progress : 0.0f;
            liftNow = juce::jmax (liftNow, semis * weight);
            const auto ratio = std::exp2 (semis / 12.0f);
            const auto liftMix = weight * juce::jmin (1.0f, semis);
            float x[2] { inL, inR };
            auto lightPower = 0.0f;
            for (int c = 0; c < 2; ++c)
            {
                auto v = x[c];
                // The low cut (always run so it wakes without a step), blended in as the weight goes.
                auto& s1 = lowS1[(size_t) c];
                auto& s2 = lowS2[(size_t) c];
                const auto hp = (v - (lowK + lowG) * s1 - s2) / (1.0f + lowG * (lowK + lowG));
                const auto bp = lowG * hp + s1;
                const auto lp = lowG * bp + s2;
                s1 = lowG * hp + bp;
                s2 = lowG * bp + lp;
                v += weight * (hp - v);
                lightPower += v * v;
                const auto lifted = lifters[(size_t) c].processSample (v, ratio);
                x[c] = v + liftMix * (lifted - v);
            }
            {
                const auto mid = 0.5f * (x[0] + x[1]);
                const auto side = 0.5f * (x[0] - x[1]) * (1.0f + width * weight);
                x[0] = mid + side;
                x[1] = mid - side;
            }

            // The shimmer: the float an octave up into the lines, ringing on into the landing.
            const auto mid = 0.5f * (x[0] + x[1]);
            const auto shifted = shimmerShifter.processSample (mid, 2.0f);
            shimmerHigh += (shifted - shimmerHigh) * shimmerHighCoef;
            const auto feed = weight * air * shimmerIn * (shifted - shimmerHigh);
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
                lineLow[(size_t) k] += (mixed - lineLow[(size_t) k]) * shimmerLoopCoef;
                lines[(size_t) k][(size_t) writes[(size_t) k]] = feed + shimmerFeedback * lineLow[(size_t) k];
                if (++writes[(size_t) k] >= lengths[(size_t) k])
                    writes[(size_t) k] = 0;
            }
            const auto wetL = (y[0] + y[2] + y[4] + y[6]) * 0.5f * shimmerGain;
            const auto wetR = (y[1] + y[3] + y[5] + y[7]) * 0.5f * shimmerGain;
            shimmerMost = juce::jmax (shimmerMost, wetL * wetL + wetR * wetR);
            auto outL = x[0] + wetL, outR = x[1] + wetR;

            // The level kept, held while nothing comes in (the shimmer rings out).
            powerIn += (lightPower - powerIn) * levelCoef;
            powerOut += (outL * outL + outR * outR - powerOut) * levelCoef;
            const auto keep = amountNow <= 0.0f && weight <= 0.0f ? 1.0f
                            : present && powerOut > 1.0e-12f ? juce::jlimit (gainLow, gainHigh, std::sqrt (powerIn / powerOut))
                            : gain;
            gain += (keep - gain) * amountCoef;
            if (amountNow <= 0.0f && weight <= 0.0f && std::abs (gain - 1.0f) < 1.0e-4f)
                gain = 1.0f;
            outL *= gain;
            outR *= gain;

            // The landing: a pump on each beat of the next bar, and the boom.
            if (landed)
            {
                const auto since = (float) (place - landBeat);
                if (since >= 0.0f && since < pumpBeats)
                {
                    const auto f = since - std::floor (since);
                    const auto shape = f < pumpAttackBeats ? f / pumpAttackBeats : std::exp (-(f - pumpAttackBeats) / pumpReleaseBeats);
                    const auto duck = 1.0f - pumpShare * drop * landDepth * shape;
                    outL *= duck;
                    outR *= duck;
                }
                else if (since >= pumpBeats && boomAge > 1.5f)
                    landed = false;
            }
            if (boomAge < 1.5f)
            {
                const auto t = boomAge;
                boomAge += 1.0f / rate;
                const auto hz = 32.0f + 30.0f * std::exp (-t / 0.1f);
                boomPhase += twoPi * hz / rate;
                if (boomPhase > twoPi)
                    boomPhase -= twoPi;
                thumpLow += (noise() - thumpLow) * onePoleCoef (300.0f, rate);
                const auto loud = present ? juce::jmin (1.0f, 2.5f * follower) : 0.0f;
                const auto boom = (std::sin (boomPhase) * std::exp (-t / 0.35f) + thumpShare * thumpLow * std::exp (-t / 0.02f))
                                  * boomMakeUp * drop * landDepth * loud;
                boomMost = juce::jmax (boomMost, std::abs (boom));
                outL += boom;
                outR += boom;
            }

            left[i] = outL;
            if (right != nullptr)
                right[i] = outR;
        }
        if (! playing)
            ownBeats = endBeat;

        weightShown.store (weight, std::memory_order_relaxed);
        phaseShown.store ((float) ((endBeat - std::floor (endBeat / cycle) * cycle) / cycle), std::memory_order_relaxed);
        shareShown.store ((float) (floatBeats (amountNow, s.cycle) / cycle), std::memory_order_relaxed);
        liftShown.store (liftNow, std::memory_order_relaxed);
        boomShown.store (juce::jmin (1.0f, boomMost * 3.0f), std::memory_order_relaxed);

        // At rest: AMOUNT 0, nothing floating, the shimmer died, the landing over, the gain back at 1 for 0.3 s.
        if (target <= 0.0f && amountNow <= 0.0f && weight <= 0.0f && gain == 1.0f && shimmerMost < 1.0e-10f && ! landed && boomAge >= 1.5f)
        {
            settledSamples += n;
            if ((float) settledSamples > restSeconds * rate)
            {
                const auto beats = ownBeats;
                reset();
                ownBeats = beats;
            }
        }
        else
            settledSamples = 0;
    }
}
