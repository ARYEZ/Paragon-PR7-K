#include "Dust.h"

#include <cmath>

namespace effects
{
    void Dust::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        attack = (float) (1.0 - std::exp (-1.0 / (0.02 * sampleRate)));
        release = (float) (1.0 - std::exp (-1.0 / (0.15 * sampleRate)));
        reset();
    }

    void Dust::reset() noexcept
    {
        for (auto& grain : grains)
            grain = {};
        activeGrains = 0;
        intensity = 0.0f;
        shownLevel.store (0.0f, std::memory_order_relaxed);
    }

    void Dust::startGrain (float level) noexcept
    {
        for (auto& grain : grains)
            if (grain.left <= 0)
            {
                const auto seconds = 0.001f + 0.003f * random01();
                grain.left = juce::jmax (8, (int) (seconds * (float) sampleRate));
                grain.level = level * (0.25f + 0.75f * random01() * random01());
                grain.decay = std::pow (0.001f, 1.0f / (float) grain.left);   // falls 60 dB over its length
                const auto pan = juce::jlimit (-1.0f, 1.0f, 2.0f * random01() - 1.0f);
                const auto angle = (pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
                grain.gainL = std::cos (angle);
                grain.gainR = std::sin (angle);
                const auto hz = juce::jmin (2000.0f * std::pow (4.5f, random01()), 0.42f * (float) sampleRate);
                grain.g = (float) std::tan (juce::MathConstants<double>::pi * hz / sampleRate);
                grain.k = 0.5f;   // Q 2
                grain.s1 = grain.s2 = 0.0f;
                ++activeGrains;
                totalGrains.fetch_add (1, std::memory_order_relaxed);
                return;
            }
    }

    void Dust::process (juce::dsp::AudioBlock<float> block, const Settings& settings, float crumble) noexcept
    {
        const auto target = settings.on ? juce::jlimit (0.0f, 1.0f, crumble) : 0.0f;
        if (target <= 0.0f && isResting())
        {
            shownLevel.store (0.0f, std::memory_order_relaxed);
            return;
        }
        const auto numChannels = (int) block.getNumChannels();
        const auto n = (int) block.getNumSamples();
        auto* left = block.getChannelPointer (0);
        auto* right = numChannels > 1 ? block.getChannelPointer (1) : nullptr;
        const auto ash = juce::jlimit (0.0f, 1.0f, settings.ash);
        const auto chancePerSample = grainRate / (float) sampleRate;
        for (int i = 0; i < n; ++i)
        {
            intensity += (target - intensity) * (target > intensity ? attack : release);
            if (intensity < 1.0e-6f && target <= 0.0f)
                intensity = 0.0f;
            if (ash > 0.0f && intensity > 1.0e-6f && random01() < chancePerSample * juce::jmin (1.0f, 3.0f * intensity))
                startGrain (grainLevel * ash * std::sqrt (juce::jmin (1.0f, intensity)));
            if (activeGrains == 0)
                continue;
            auto l = 0.0f, r = 0.0f;
            for (auto& grain : grains)
            {
                if (grain.left <= 0)
                    continue;
                // White noise through the grain's band-pass (TPT state-variable, the band output).
                const auto x = 2.0f * random01() - 1.0f;
                const auto h = 1.0f / (1.0f + grain.g * (grain.g + grain.k));
                const auto hp = (x - (grain.k + grain.g) * grain.s1 - grain.s2) * h;
                const auto bp = grain.g * hp + grain.s1;
                grain.s1 = grain.g * hp + bp;
                const auto lp = grain.g * bp + grain.s2;
                grain.s2 = grain.g * bp + lp;
                const auto y = bp * grain.level;
                grain.level *= grain.decay;
                l += y * grain.gainL;
                r += y * grain.gainR;
                if (--grain.left <= 0)
                    --activeGrains;
            }
            left[i] += l;
            if (right != nullptr)
                right[i] += r;
            else
                left[i] += r;
        }
        shownLevel.store (intensity, std::memory_order_relaxed);
    }
}
