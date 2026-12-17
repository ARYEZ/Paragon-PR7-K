#pragma once

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <vector>

namespace effects
{
    // WAR DRUMS (1.71.0, LOST WORLD's signature, the owner's choice of two offered (a drum circle over giant
    // footfalls) and name; our own design, no drum or recording modelled). A ritual drum circle pounding under what you
    // play, in time with the song (16 steps a bar of 4/4; `ppq` while playing, its own count while stopped, kept
    // counting at rest). Six drums, all synthesized: a big WAR DRUM (a sine falling from about twice its pitch, a felt
    // thump), LOW and HIGH TOMS, a SLAP (a skin's crack), a SHAKER and a LOG (wood, two partials). PATTERN
    // (`patternNames`: RITUAL, MARCH, GALLOP, THUNDER) gives each drum its steps, each with a tier. AMOUNT (the
    // macro's) brings the tiers in by thirds (`tiersAt`) and brings the circle nearer (`nearness`): far off the drums
    // are quiet, muffled (a low-pass from 300 Hz) and echo through the jungle (SPACE's echo, two lines a side, more of it
    // far off); near they're loud, bright and dry. TONE tunes the circle (the war drum 42-80 Hz, the others with it).
    // WIDTH spreads the drums across the circle. Their level follows yours (the music's average power over 0.3 s, a
    // drum hit taking the level when it's struck, x LEVEL), so silence in is silence out. Added to the sound, which
    // passes unchanged. Under 0.001 AMOUNT counts as 0; at 0, once the drums and the echo have died for 0.3 s, the sound
    // passes untouched bit for bit (`isResting`) and everything is cleared.
    class WarDrums
    {
    public:
        static constexpr int numSteps = 16;
        static constexpr int numDrums = 6;
        static constexpr int maxHits = 24;
        static inline const juce::StringArray patternNames { "RITUAL", "MARCH", "GALLOP", "THUNDER" };   // never reorder
        static inline const juce::StringArray drumNames { "WAR DRUM", "LOW TOM", "HIGH TOM", "SLAP", "SHAKER", "LOG" };

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;   // 0 to 1: the drums brought in and nearer (the macro's)
            int pattern = 0;       // patternNames
            float tone = 0.5f;     // 0 to 1: the circle's tuning, the war drum 42 to 80 Hz
            float space = 0.5f;    // 0 to 1: the jungle's echo (more when far off)
            float width = 0.6f;    // 0 to 1: the drums spread across the circle
            float level = 0.55f;   // 0 to 1: the drums against your sound, -18 to +6 dB
        };

        // The tier of drum d at step s in a pattern (0: none, 1 the strongest, 3 the extras).
        static int tierOf (int pattern, int drum, int step) noexcept;
        static int tiersAt (float amount) noexcept { return amount < 0.001f ? 0 : amount < 1.0f / 3.0f ? 1 : amount < 2.0f / 3.0f ? 2 : 3; }
        // How near the circle is at AMOUNT a, 0 (far) to 1 (on top of you).
        static float nearness (float amount) noexcept { return juce::jlimit (0.0f, 1.0f, amount); }
        static float warDrumHz (float tone) noexcept { return 42.0f * std::pow (80.0f / 42.0f, juce::jlimit (0.0f, 1.0f, tone)); }
        static float levelDb (float l) noexcept { return -18.0f + 24.0f * juce::jlimit (0.0f, 1.0f, l); }
        static float distanceHz (float near) noexcept { return 300.0f * std::pow (18000.0f / 300.0f, juce::jlimit (0.0f, 1.0f, near)); }

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void seedRandom (std::uint32_t seed) noexcept { random = seed != 0 ? seed : 0x2545f491u; }
        void process (juce::dsp::AudioBlock<float> block, const Settings&, double bpm, double ppq) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests.
        int getStep() const noexcept        { return stepShown.load (std::memory_order_relaxed); }   // -1: none
        int getStrikes() const noexcept     { return strikes.load (std::memory_order_relaxed); }
        float getDrumLevel (int d) const noexcept { return drumShown[(size_t) juce::jlimit (0, numDrums - 1, d)].load (std::memory_order_relaxed); }
        float getNearness() const noexcept  { return nearShown.load (std::memory_order_relaxed); }

    private:
        struct Hit
        {
            int drum = -1;
            float age = 0.0f;       // samples since struck
            double phase = 0.0, phase2 = 0.0;
            float level = 0.0f;     // its strength, the music's level then included
            float panL = 0.7071f, panR = 0.7071f;
            float noiseA = 0.0f, noiseB = 0.0f;   // its own noise filter's state
            // (1.81.0) Its decays, each multiplied by its own factor every sample (`fall`, worked out once when
            // struck) instead of an exp of its age every sample. 1 when struck.
            double env[3] = { 1.0, 1.0, 1.0 }, fall[3] = { 1.0, 1.0, 1.0 };
        };

        float noise() noexcept
        {
            random ^= random << 13;
            random ^= random >> 17;
            random ^= random << 5;
            return (float) (random >> 8) * (2.0f / 16777216.0f) - 1.0f;
        }
        void strike (int drum, float level, const Settings&) noexcept;
        float voice (Hit&, float baseHz) noexcept;

        double sampleRate = 48000.0;
        std::uint32_t random = 0x2545f491u;
        bool resting = true;
        double ownBeats = 0.0;
        long long lastStep = -1;
        float amountNow = 0.0f, amountCoef = 0.0f;
        float c220 = 0.0f, c900 = 0.0f, c2400 = 0.0f, c600 = 0.0f, c5500 = 0.0f, farCoef = 1.0f;   // one-pole coefficients

        std::array<Hit, maxHits> hits {};

        // The distance: two one-poles a side, then the jungle's echo.
        std::array<float, 2> farA {}, farB {};
        std::array<std::vector<float>, 2> echo;
        int echoSize = 0, echoWrite = 0;
        std::array<float, 2> echoLow {};
        float echoEnergy = 0.0f;

        // The music's level.
        float powerIn = 0.0f, powerCoef = 0.0f;
        int quietSamples = 0;

        std::atomic<int> stepShown { -1 }, strikes { 0 };
        std::array<std::atomic<float>, numDrums> drumShown {};
        std::atomic<float> nearShown { 0.0f };
    };
}
