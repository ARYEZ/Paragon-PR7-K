#pragma once

#include "EffectUtils.h"

#include <array>
#include <atomic>
#include <cstdint>

namespace effects
{
    // DUST's ash (1.63.0, BALANCE's signature; our own design). The engine crumbles the chosen notes (synth::dust);
    // this adds what they leave: fine, bright grains of noise (1-4 ms, each through its own band-pass at 2-9 kHz, each
    // its own place across left and right), as many as the crumbling notes are loud and as far into their crumble
    // (the engine's `getDustAsh`, smoothed 20 ms up, 150 ms down), ASH their level. Nothing crumbling, nothing added:
    // the sound passes untouched bit for bit (`isResting`).
    class Dust
    {
    public:
        struct Settings
        {
            bool on = false;
            float ash = 0.5f;   // 0 to 1
        };

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void seedRandom (std::uint32_t seed) noexcept { state = seed == 0 ? 0x9e3779b9u : seed; }

        // `crumble`: the engine's ash for this piece (its notes' level x how far into their crumble, summed).
        void process (juce::dsp::AudioBlock<float> block, const Settings&, float crumble) noexcept;
        bool isResting() const noexcept { return intensity < 1.0e-6f && activeGrains == 0; }

        // For the page: the ash now (0 to 1) and grains so far.
        float getAshLevel() const noexcept { return shownLevel.load (std::memory_order_relaxed); }
        long long getTotalGrains() const noexcept { return totalGrains.load (std::memory_order_relaxed); }

        static constexpr float grainRate = 1400.0f;   // grains a second at full ash
        static constexpr float grainLevel = 0.32f;    // a grain's peak at full ASH and ash (measured: see DustTests)

    private:
        float random01() noexcept   // xorshift32, 0 to 1
        {
            state ^= state << 13;
            state ^= state >> 17;
            state ^= state << 5;
            return (float) (state >> 8) * (1.0f / 16777216.0f);
        }
        void startGrain (float level) noexcept;

        double sampleRate = 48000.0;
        std::uint32_t state = 0x9e3779b9u;

        struct Grain
        {
            int left = 0;
            float level = 0.0f, decay = 0.0f, gainL = 0.0f, gainR = 0.0f;
            float g = 0.0f, k = 0.0f, s1 = 0.0f, s2 = 0.0f;   // its band-pass (TPT)
        };
        std::array<Grain, 32> grains {};
        int activeGrains = 0;
        float intensity = 0.0f, attack = 0.0f, release = 0.0f;
        std::atomic<float> shownLevel { 0.0f };
        std::atomic<long long> totalGrains { 0 };
    };
}
