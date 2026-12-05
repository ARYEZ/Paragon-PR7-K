#include "ClosingIn.h"

#include <cmath>

namespace effects
{
    namespace
    {
        constexpr float twoPi = juce::MathConstants<float>::twoPi;
        constexpr float nearHz = 14000.0f;

        float onePoleCoef (float hz, double sampleRate) noexcept
        {
            return 1.0f - std::exp (-twoPi * hz / (float) sampleRate);
        }
    }

    void ClosingIn::prepare (double newRate, int maxBlockSize)
    {
        sampleRate = newRate > 0.0 ? newRate : 48000.0;
        int size = 1;
        while (size < (int) std::ceil (reachSeconds * sampleRate) + juce::jmax (64, maxBlockSize) + 8)
            size <<= 1;
        line.assign ((size_t) size, 0.0f);
        lineMask = size - 1;
        writeAt = 0;
        amountCoef = 1.0f - std::exp (-1.0f / (0.03f * (float) sampleRate));
        duckCoef = 1.0f - std::exp (-1.0f / (0.02f * (float) sampleRate));
        fallCoef = std::exp (-6.9f / (0.12f * (float) sampleRate));   // -60 dB over 120 ms
        followUp = 1.0f - std::exp (-1.0f / (0.01f * (float) sampleRate));
        followDown = 1.0f - std::exp (-1.0f / (0.4f * (float) sampleRate));
        reset();
    }

    void ClosingIn::reset() noexcept
    {
        std::fill (line.begin(), line.end(), 0.0f);
        writeAt = 0;
        amountNow = 0.0f;
        ownBeats = 0.0;
        lastCycle = -1.0;
        side = 1;
        low[0] = low[1] = 0.0f;
        fallGain = 0.0f;
        fallLow[0] = fallLow[1] = 0.0f;
        duckNow = 1.0f;
        quietSeconds = 0.0f;
        strikeAge = 1.0e9f;
        strikeLevel = 0.0f;
        boomPhase = 0.0;
        crackLow = crackHigh = 0.0f;
        follower = 0.0f;
        resting = true;
        amountShown = 0.0f;
        nearShown = 0.0f;
        strikeShown = 0.0f;
    }

    float ClosingIn::readLine (double delaySamples) const noexcept
    {
        const auto at = (double) writeAt - 1.0 - delaySamples;
        const auto whole = std::floor (at);
        const auto frac = (float) (at - whole);
        const auto i = (int) whole;
        const auto a = line[(size_t) (i & lineMask)];
        const auto b = line[(size_t) ((i + 1) & lineMask)];
        return a + (b - a) * frac;
    }

    void ClosingIn::process (juce::dsp::AudioBlock<float> block, const Settings& s, double bpm, double ppq) noexcept
    {
        const auto numSamples = (int) block.getNumSamples();
        const auto channels = (int) block.getNumChannels();
        if (numSamples == 0 || channels == 0 || line.empty())
            return;

        auto* left = block.getChannelPointer (0);
        auto* right = channels > 1 ? block.getChannelPointer (1) : nullptr;

        const auto target = s.on && s.amount >= 0.001f ? juce::jmin (1.0f, s.amount) : 0.0f;
        const auto beatsPerSample = juce::jmax (1.0, bpm) / 60.0 / sampleRate;
        const auto cycleBeats = lengthBeats[(size_t) juce::jlimit (0, (int) lengthBeats.size() - 1, s.length)];
        const auto playing = ppq >= 0.0;
        const auto startBeat = playing ? ppq : ownBeats;

        // Resting: the line keeps recording and the count keeps going; the sound passes untouched.
        if (resting && target == 0.0f)
        {
            for (int i = 0; i < numSamples; ++i)
            {
                line[(size_t) writeAt] = right != nullptr ? 0.5f * (left[i] + right[i]) : left[i];
                writeAt = (writeAt + 1) & lineMask;
            }
            const auto endBeat = startBeat + numSamples * beatsPerSample;
            if (! playing)
                ownBeats = endBeat;
            lastCycle = std::floor (endBeat / cycleBeats);
            placeShown.store ((float) (endBeat / cycleBeats - lastCycle), std::memory_order_relaxed);
            return;
        }

        if (resting)
        {
            // Waking: no strike for the cycle already under way.
            resting = false;
            lastCycle = std::floor (startBeat / cycleBeats);
            low[0] = low[1] = 0.0f;
        }

        const auto farCut = farHz (s.tone);
        const auto reach = reachSeconds * sampleRate;
        const auto width = juce::jlimit (0.0f, 1.0f, s.width);
        const auto growl = juce::jlimit (0.0f, 1.0f, s.growl);
        const auto strikeSetting = juce::jlimit (0.0f, 1.0f, s.strike);
        const auto crackHighCoef = onePoleCoef (5000.0f, sampleRate);
        const auto crackLowCoef = onePoleCoef (1000.0f, sampleRate);
        const auto boomStep = 1.0 / sampleRate;
        float nearNow = 0.0f;

        for (int i = 0; i < numSamples; ++i)
        {
            amountNow += (target - amountNow) * amountCoef;
            if (target == 0.0f && amountNow < 1.0e-5f)
                amountNow = 0.0f;

            const auto inL = left[i];
            const auto inR = right != nullptr ? right[i] : inL;
            const auto mid = 0.5f * (inL + inR);
            line[(size_t) writeAt] = mid;
            writeAt = (writeAt + 1) & lineMask;

            const auto level = std::abs (mid);
            follower += (level - follower) * (level > follower ? followUp : followDown);

            const auto beat = startBeat + i * beatsPerSample;
            const auto cyclePos = beat / cycleBeats;
            const auto cycle = std::floor (cyclePos);
            const auto place = cyclePos - cycle;

            if (cycle != lastCycle)
            {
                // The hunter as it was hands over to a copy falling away, so restarting far off makes no click.
                const auto lastNear = nearnessAt (1.0);
                const auto pos = (float) side * width * (1.0f - lastNear);
                const auto angle = (pos + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
                fallPan[0] = std::cos (angle) * juce::MathConstants<float>::sqrt2;
                fallPan[1] = std::sin (angle) * juce::MathConstants<float>::sqrt2;
                fallGain = amountNow * hunterLevel * std::pow (lastNear, 1.5f);
                fallLow[0] = low[0];
                fallLow[1] = low[1];
                low[0] = low[1] = 0.0f;

                const auto level = strikeSetting * amountNow * juce::jmin (1.0f, follower / 0.1f);
                if (cycle == lastCycle + 1.0 && level > 1.0e-6f)   // none to make: the timer isn't restarted, so it can rest
                {
                    strikeAge = 0.0f;
                    strikeLevel = level;
                    boomPhase = 0.0;
                    strikes.fetch_add (1, std::memory_order_relaxed);
                }
                side = -side;
                lastCycle = cycle;
            }

            nearNow = nearnessAt (place);
            if ((i & 15) == 0)
                lowCoef = onePoleCoef (farCut * std::pow (nearHz / farCut, nearNow), sampleRate);

            auto out = 0.0f;
            auto outL = 0.0f, outR = 0.0f;

            const auto hunterGain = amountNow * hunterLevel * std::pow (nearNow, 1.5f);
            if (hunterGain > 0.0f || low[0] != 0.0f || low[1] != 0.0f)
            {
                auto h = readLine (reach * (1.0 - nearNow) + 2.0);
                low[0] += (h - low[0]) * lowCoef;
                low[1] += (low[0] - low[1]) * lowCoef;
                h = low[1];
                const auto drive = 1.0f + 6.0f * growl * nearNow;
                h = std::tanh (h * drive) * 0.3f / std::tanh (0.3f * drive);
                const auto pos = (float) side * width * (1.0f - nearNow);
                const auto angle = (pos + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
                outL += h * hunterGain * std::cos (angle) * juce::MathConstants<float>::sqrt2;
                outR += h * hunterGain * std::sin (angle) * juce::MathConstants<float>::sqrt2;
            }

            if (fallGain > 1.0e-7f)
            {
                auto f = readLine (2.0);
                const auto nearCoef = onePoleCoef (nearHz, sampleRate);
                fallLow[0] += (f - fallLow[0]) * nearCoef;
                fallLow[1] += (fallLow[0] - fallLow[1]) * nearCoef;
                f = fallLow[1];
                const auto drive = 1.0f + 6.0f * growl;
                f = std::tanh (f * drive) * 0.3f / std::tanh (0.3f * drive) * fallGain;
                outL += f * fallPan[0];
                outR += f * fallPan[1];
                fallGain *= fallCoef;
            }
            else
            {
                fallGain = 0.0f;
            }

            if (strikeAge < 0.5f)
            {
                const auto t = strikeAge;
                const auto hz = 38.0f + 47.0f * std::exp (-t / 0.1f);
                boomPhase += hz * boomStep;
                if (boomPhase >= 1.0)
                    boomPhase -= 1.0;
                const auto boom = std::sin (twoPi * (float) boomPhase) * std::exp (-t / 0.3f);
                const auto n = noise();
                crackHigh += (n - crackHigh) * crackHighCoef;
                crackLow += (crackHigh - crackLow) * crackLowCoef;
                const auto crack = (crackHigh - crackLow) * std::exp (-t / 0.008f) * 2.5f;
                out = strikeLevel * (0.8f * boom + 0.6f * crack);
                strikeAge += (float) boomStep;
            }

            const auto duckTarget = 1.0f - duckDepth * nearNow * amountNow;
            duckNow += (duckTarget - duckNow) * duckCoef;
            if (target == 0.0f && amountNow == 0.0f && std::abs (duckNow - 1.0f) < 1.0e-4f)   // a float glide stalls short of 1
                duckNow = 1.0f;

            left[i] = inL * duckNow + outL + out;
            if (right != nullptr)
                right[i] = inR * duckNow + outR + out;
        }

        const auto endBeat = startBeat + numSamples * beatsPerSample;
        if (! playing)
            ownBeats = endBeat;

        amountShown.store (amountNow, std::memory_order_relaxed);
        nearShown.store (nearNow, std::memory_order_relaxed);
        placeShown.store ((float) (endBeat / cycleBeats - std::floor (endBeat / cycleBeats)), std::memory_order_relaxed);
        strikeShown.store (strikeAge < 0.3f ? strikeLevel * std::exp (-strikeAge / 0.1f) : 0.0f, std::memory_order_relaxed);
        sideShown.store (side, std::memory_order_relaxed);

        // Rest once everything has died away for 0.3 s.
        const auto quiet = target == 0.0f && amountNow == 0.0f && duckNow == 1.0f && fallGain == 0.0f && strikeAge >= 0.5f;
        quietSeconds = quiet ? quietSeconds + (float) (numSamples / sampleRate) : 0.0f;
        if (quietSeconds >= 0.3f)
        {
            resting = true;
            low[0] = low[1] = 0.0f;
            fallLow[0] = fallLow[1] = 0.0f;
            crackLow = crackHigh = 0.0f;
            follower = 0.0f;
            quietSeconds = 0.0f;
        }
    }
}
