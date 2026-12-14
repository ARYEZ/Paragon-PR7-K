#include "Resleeve.h"

#include <limits>

namespace effects
{
    namespace
    {
        constexpr float amountSeconds = 0.03f, levelSeconds = 0.3f, restSeconds = 0.3f;
        constexpr float followUpSeconds = 0.01f, followDownSeconds = 0.3f, presenceGone = 6.0e-4f;
        constexpr float gainLow = 0.35f, gainHigh = 1.6f;
        constexpr float driveReference = 0.3f;
        constexpr float twoPi = juce::MathConstants<float>::twoPi;

        float onePoleCoef (float hz, float rate) noexcept
        {
            return 1.0f - std::exp (-twoPi * juce::jlimit (5.0f, 0.45f * rate, hz) / rate);
        }
        float smoothCoef (float seconds, float rate) noexcept { return 1.0f - std::exp (-1.0f / (seconds * rate)); }
    }

    void Resleeve::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        const auto rate = (float) sampleRate;
        amountCoef = smoothCoef (amountSeconds, rate);
        levelCoef = smoothCoef (levelSeconds, rate);
        followUp = smoothCoef (followUpSeconds, rate);
        followDown = smoothCoef (followDownSeconds, rate);
        for (auto& s : down)
            s.prepare (sampleRate);
        for (auto& s : up)
            s.prepare (sampleRate);
        reset();
        ownBeats = 0.0;
    }

    void Resleeve::reset() noexcept
    {
        resting = true;
        amountNow = 0.0f;
        current = previous = 0;
        fade = 1.0f;
        for (auto& s : down)
            s.reset();
        for (auto& s : up)
            s.reset();
        darkLow = thinLow = held = {};
        holdCount = 0;
        lastBar = std::numeric_limits<long long>::min();
        powerIn = powerOut = follower = 0.0f;
        gain = 1.0f;
        settledSamples = 0;
        sleeveShown.store (0);
        previousShown.store (0);
        fadeShown.store (1.0f);
        depthShown.store (0.0f);
    }

    void Resleeve::process (juce::dsp::AudioBlock<float> block, const Settings& s, double bpm, double ppq) noexcept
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
        if (resting && target <= 0.0f)
        {
            if (! playing)
                ownBeats = endBeat;
            return;   // untouched, bit for bit
        }
        const auto waking = resting;
        resting = false;

        const auto rate = (float) sampleRate;
        const auto semis = 12.0f * juce::jlimit (0.0f, 1.0f, s.pitch);
        const auto downRatio = std::exp2 (-semis / 12.0f), upRatio = std::exp2 (semis / 12.0f);
        const auto darkCoef = onePoleCoef (heavyHz (s.tone), rate);
        const auto thinCoef = onePoleCoef (thinHz (s.tone), rate);
        const auto grit = juce::jlimit (0.0f, 1.0f, s.grit);
        const auto drive = 1.0f + 12.0f * grit;
        const auto driveScale = driveReference / std::tanh (driveReference * drive);
        const auto holdLength = 1 + (int) std::round (5.0f * grit);
        const auto fadeStep = 1.0f / (glideSeconds (s.glide) * rate);

        auto* left = block.getChannelPointer (0);
        auto* right = channels > 1 ? block.getChannelPointer (1) : nullptr;
        if (waking)
            lastBar = std::numeric_limits<long long>::min();

        for (int i = 0; i < n; ++i)
        {
            amountNow += (target - amountNow) * amountCoef;
            if (target <= 0.0f && amountNow < 1.0e-5f)
                amountNow = 0.0f;

            // On each bar line, which sleeve this turn holds; a different one takes over through the crossfade.
            const auto place = startBeat + i * beatsPerSample;
            const auto bar = (long long) std::floor (place / 4.0);
            if (bar != lastBar)
            {
                lastBar = bar;
                const auto bars = barsEvery (amountNow > 0.0f ? amountNow : target);
                const auto turn = (long long) std::floor ((double) bar / (double) bars);
                const auto wanted = target > 0.0f || amountNow > 0.0f ? sleeveFor (turn, s.sleeves) : 0;
                if (wanted != current)
                {
                    previous = current;
                    current = wanted;
                    fade = 0.0f;
                    swaps.fetch_add (1, std::memory_order_relaxed);
                }
            }
            if (fade < 1.0f)
                fade = juce::jmin (1.0f, fade + fadeStep);

            const auto inL = left[i], inR = right != nullptr ? right[i] : inL;
            const auto level = juce::jmax (std::abs (inL), std::abs (inR));
            follower += (level - follower) * (level > follower ? followUp : followDown);
            const auto present = follower > presenceGone;

            // Every sleeve's path runs, so each wakes warm.
            const bool hold = holdCount <= 0;
            if (hold)
                holdCount = holdLength;
            --holdCount;
            float x[2] { inL, inR };
            float out[2];
            for (int c = 0; c < 2; ++c)
            {
                const auto v = x[c];
                const auto lowered = down[(size_t) c].processSample (v, downRatio);
                darkLow[(size_t) c] += (lowered - darkLow[(size_t) c]) * darkCoef;
                const auto raised = up[(size_t) c].processSample (v, upRatio);
                thinLow[(size_t) c] += (raised - thinLow[(size_t) c]) * thinCoef;
                if (hold)
                    held[(size_t) c] = std::tanh (v * drive) * driveScale;
                const float sleeve[numSleeves] { v, darkLow[(size_t) c], raised - thinLow[(size_t) c], held[(size_t) c] };
                if (amountNow <= 0.0f)
                {
                    out[c] = v;
                    continue;
                }
                const auto now = v + amountNow * (sleeve[current] - v);
                if (fade >= 1.0f)
                    out[c] = now;
                else
                {
                    const auto before = v + amountNow * (sleeve[previous] - v);
                    const auto f = 0.5f - 0.5f * std::cos (juce::MathConstants<float>::pi * fade);
                    out[c] = before + f * (now - before);
                }
            }

            // The level kept, held while nothing comes in.
            powerIn += (inL * inL + inR * inR - powerIn) * levelCoef;
            powerOut += (out[0] * out[0] + out[1] * out[1] - powerOut) * levelCoef;
            const auto keep = amountNow <= 0.0f ? 1.0f
                            : present && powerOut > 1.0e-12f ? juce::jlimit (gainLow, gainHigh, std::sqrt (powerIn / powerOut))
                            : gain;
            gain += (keep - gain) * amountCoef;
            if (amountNow <= 0.0f && std::abs (gain - 1.0f) < 1.0e-4f)
                gain = 1.0f;

            left[i] = out[0] * gain;
            if (right != nullptr)
                right[i] = out[1] * gain;
        }
        if (! playing)
            ownBeats = endBeat;

        const auto bars = barsEvery (amountNow > 0.0f ? amountNow : target);
        const auto turnBeats = 4.0 * bars;
        sleeveShown.store (current, std::memory_order_relaxed);
        previousShown.store (previous, std::memory_order_relaxed);
        fadeShown.store (fade, std::memory_order_relaxed);
        phaseShown.store ((float) ((endBeat - std::floor (endBeat / turnBeats) * turnBeats) / turnBeats), std::memory_order_relaxed);
        barsShown.store (bars, std::memory_order_relaxed);
        depthShown.store (amountNow, std::memory_order_relaxed);

        // At rest: AMOUNT 0 and the gain back at 1 for 0.3 s.
        if (target <= 0.0f && amountNow <= 0.0f && gain == 1.0f)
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
