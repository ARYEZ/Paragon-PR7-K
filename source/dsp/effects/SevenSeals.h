#pragma once

#include "PitchShifter.h"

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <vector>

namespace effects
{
    // SEVEN SEALS (1.64.0, RAPTURE's signature, the owner's choice and name of two offered (a share of the notes taken
    // up into light, over seven stages opening one at a time); our own design). One knob, AMOUNT (the macro's), opens
    // seven seals in turn, each over its own seventh of the knob, each a layer of the end of the world on the sound:
    //  1. RUMBLE: a deep rumble under the sound, as loud as the music lets it be (silence stays silent);
    //  2. DARKNESS: the top falls away, 20 kHz down to DARK's 4 kHz-500 Hz;
    //  3. QUAKE: the ground shakes: the sound read from a short, wandering delay (its speed held under about 20
    //     cents of pitch) and trembling in level, by QUAKE;
    //  4. TRUMPETS: a herald an octave above (PR7-G's PitchShifter at 2 on the middle of the sound), brassy (a band
    //     and a little drive), at TRUMPETS' level;
    //  5. CHOIR: the sound sung: five vowel formants (the VOICE filter's, OH to AH, wandering slowly) blended in by
    //     CHOIR;
    //  6. STORM: a vast dark space (eight lines, STORM 3-12 s to die) and a wind that follows the music;
    //  7. JUDGMENT: the sound driven hard, and thunder on every bar line in time with the song (`ppq` while playing,
    //     its own count while stopped), x THUNDER, none in silence.
    // The level is kept (power in and out over 0.3 s, the gain 0.35-1.6, held while nothing comes in so the storm rings
    // out). AMOUNT is smoothed 30 ms; under 0.001 it counts as 0, and at 0, once the storm and thunder have died and the
    // gain is back to 1 for 0.3 s, the sound passes untouched bit for bit (`isResting`) and everything is cleared.
    class SevenSeals
    {
    public:
        static constexpr int numSeals = 7;
        static constexpr int numLines = 8;
        static constexpr int numFormants = 5;
        static inline const juce::StringArray sealNames { "RUMBLE", "DARKNESS", "QUAKE", "TRUMPETS", "CHOIR", "STORM", "JUDGMENT" };   // never reorder

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;    // 0 to 1: the seals opened (the macro's)
            float dark = 0.5f;      // 0 to 1: how dark DARKNESS gets, 4 kHz down to 500 Hz
            float quake = 0.5f;     // 0 to 1: how hard the ground shakes
            float trumpets = 0.5f;  // 0 to 1: the herald's level
            float choir = 0.6f;     // 0 to 1: how much the sound is sung
            float storm = 0.5f;     // 0 to 1: the storm's size, 3 to 12 s
            float thunder = 0.6f;   // 0 to 1: the thunder on the bar lines
        };

        // How open seal k (0-6) is at AMOUNT a: each takes its own seventh of the knob.
        static float sealOpen (float amount, int k) noexcept { return juce::jlimit (0.0f, 1.0f, (float) numSeals * amount - (float) k); }
        static int sealsOpen (float amount) noexcept { return juce::jlimit (0, numSeals, (int) std::ceil ((float) numSeals * amount - 1.0e-4f)); }
        static float darkHz (float d) noexcept { return 4000.0f * std::pow (500.0f / 4000.0f, juce::jlimit (0.0f, 1.0f, d)); }
        static float stormSeconds (float s) noexcept { return 3.0f + 9.0f * juce::jlimit (0.0f, 1.0f, s); }

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void seedRandom (std::uint32_t seed) noexcept { random = seed != 0 ? seed : 0x9e3779b9u; }
        void process (juce::dsp::AudioBlock<float> block, const Settings&, double bpm, double ppq) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests.
        float getAmount() const noexcept      { return amountShown.load (std::memory_order_relaxed); }
        float getStormLevel() const noexcept  { return stormShown.load (std::memory_order_relaxed); }   // 0-1
        float getThunder() const noexcept     { return thunderShown.load (std::memory_order_relaxed); } // 0-1, the latest strike fading
        float getGainDb() const noexcept      { return gainShown.load (std::memory_order_relaxed); }
        int getStrikes() const noexcept       { return strikes.load (std::memory_order_relaxed); }

    private:
        float noise() noexcept
        {
            random ^= random << 13;
            random ^= random >> 17;
            random ^= random << 5;
            return (float) (random >> 8) * (2.0f / 16777216.0f) - 1.0f;
        }
        float readQuake (int side, float delaySamples) const noexcept;

        float scaledDrive = -1.0f, driveScale = 1.0f;   // (1.80.0) the drive's scale, kept while it holds
        double sampleRate = 48000.0;
        std::uint32_t random = 0x9e3779b9u;
        bool resting = true;
        float amountNow = 0.0f, amountCoef = 0.0f;

        // RUMBLE and the follower that keeps the added sounds to the music.
        std::array<float, 2> rumbleA {}, rumbleB {};
        float follower = 0.0f, followUp = 0.0f, followDown = 0.0f;

        // DARKNESS: two one-poles a side.
        std::array<float, 2> darkA {}, darkB {};

        // QUAKE: a short line a side, the delay wandering.
        std::array<std::vector<float>, 2> quakeLine;
        int quakeSize = 0, quakeWrite = 0;
        float quakeDelay = 0.0f, quakeTarget = 0.0f, quakeWander = 0.0f, quakeWanderTo = 0.0f;
        int quakeHold = 0;
        double tremblePhase = 0.0;

        // TRUMPETS.
        PitchShifter shifter;
        float hornHigh = 0.0f, hornLow = 0.0f;

        // CHOIR.
        std::array<std::array<float, numFormants>, 2> f1 {}, f2 {};
        std::array<float, numFormants> fa1 {}, fa2 {}, fa3 {}, fk {}, fGain {};
        double vowelPhase = 0.0;

        // STORM.
        std::array<std::vector<float>, numLines> lines;
        std::array<int, numLines> lengths {}, writes {};
        std::array<float, numLines> lineLow {};
        float stormEnergy = 0.0f;
        std::array<float, 2> windBand1 {}, windBand2 {};
        double windPhase = 0.0;

        // JUDGMENT's thunder.
        double ownBeats = 0.0;
        float boomAge = 1.0e9f, boomLevel = 0.0f, crackLow = 0.0f;
        double boomPhase = 0.0;

        float powerIn = 0.0f, powerOut = 0.0f, levelCoef = 0.0f, gain = 1.0f;
        int quietSamples = 0;

        std::atomic<float> amountShown { 0.0f }, stormShown { 0.0f }, thunderShown { 0.0f }, gainShown { 0.0f };
        std::atomic<int> strikes { 0 };
    };
}
