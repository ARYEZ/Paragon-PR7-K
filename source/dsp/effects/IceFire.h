#pragma once

#include "PitchShifter.h"

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <vector>

namespace effects
{
    // ICE AND FIRE (1.73.0, SEVEN KINGDOMS' signature, the owner's choice and name; our own design, nothing modelled).
    // One knob, AMOUNT (the macro's), and a SIDE each preset picks by its place in the world:
    //
    //  ICE (the North, the Wall, beyond it): the sound turns cold and brittle. Its body thinned (two one-poles' lows
    //      taken out, TONE setting how high: 150-600 Hz), its top made glassy (+3.5 dB over 4 kHz), and a frozen cloud
    //      hung behind it: the middle an octave up (PR7-G's PitchShifter at 2), thinned under 400 Hz, into eight lines
    //      through a Householder mix that ring for AIR's 3-12 s. CRACKLE: ice cracking, sharp bursts of noise in a band
    //      somewhere between 2.5 and 8 kHz with a falling glassy ping, up to 8 a second.
    //  FIRE (Dragonstone, Dorne, Essos): the sound warms and roars. Its lows lifted (+5 dB under 220 Hz), its top
    //      darkened (TONE: from 9 kHz down to 2.5 kHz), driven (tanh at 1 + 4 x AMOUNT, scaled so 0.3 stays 0.3), and
    //      shimmering in the heat (a short delay swaying 2 +- 1.2 ms, each side its own speed). AIR: the fire's roar, low
    //      noise flickering. CRACKLE: burning wood's pops, short bursts round 1-4.5 kHz, up to 25 a second.
    //
    // SIDE glides over 50 ms, so a change mid-note crosses over without a click. The roar, cracks and pops are as loud
    // as the music lets them be (a follower 10 ms up, 0.12 s down; nothing added under 6e-4), so silence in is silence
    // out. The level is kept on the processed sound (power in and out over 0.3 s, gain 0.35-1.6, held while nothing
    // comes in so the cloud rings out; turned back to 0 the cloud melts within 2 s). AMOUNT smoothed 30 ms; under 0.001 it counts as 0; at 0, once the cloud has died
    // (under 1e-10), no crack or pop is sounding and the gain has been back at 1 for 0.3 s, the sound passes untouched bit
    // for bit (`isResting`) and everything is cleared.
    class IceFire
    {
    public:
        static constexpr int numLines = 8;
        static constexpr int maxSparks = 12;
        static inline const juce::StringArray sideNames { "ICE", "FIRE" };   // never reorder

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;   // 0 to 1: how far the sound freezes or burns (the macro's)
            int side = 0;          // sideNames
            float air = 0.5f;      // ICE: the frozen cloud (its size and level); FIRE: the roar
            float crackle = 0.5f;  // ICE: cracks; FIRE: pops
            float tone = 0.5f;     // ICE: how thin (150-600 Hz); FIRE: how dark (9 kHz down to 2.5 kHz)
            float width = 0.7f;    // 0 to 1: the cracks, pops and haze across the sides
        };

        static float thinHz (float tone) noexcept { return 150.0f * std::pow (4.0f, juce::jlimit (0.0f, 1.0f, tone)); }
        static float darkHz (float tone) noexcept { return 9000.0f * std::pow (2500.0f / 9000.0f, juce::jlimit (0.0f, 1.0f, tone)); }
        static float cloudSeconds (float air) noexcept { return 3.0f + 9.0f * juce::jlimit (0.0f, 1.0f, air); }
        static float crackRate (float amount, float crackle) noexcept { return 8.0f * amount * juce::jlimit (0.0f, 1.0f, crackle); }
        static float popRate (float amount, float crackle) noexcept { return 25.0f * amount * juce::jlimit (0.0f, 1.0f, crackle); }

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void seedRandom (std::uint32_t seed) noexcept { random = seed != 0 ? seed : 0x1ce5f1e1u; }
        void process (juce::dsp::AudioBlock<float> block, const Settings&) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests: -1 (fully frozen) to 1 (fully burning), how many cracks and pops so far, and the
        // frozen cloud's level (0 to about 1).
        float getHeat() const noexcept   { return heatShown.load (std::memory_order_relaxed); }
        int getSparks() const noexcept   { return sparkCount.load (std::memory_order_relaxed); }
        float getCloud() const noexcept  { return cloudShown.load (std::memory_order_relaxed); }
        float getFlash() const noexcept  { return flashShown.load (std::memory_order_relaxed); }

    private:
        struct Spark
        {
            bool live = false;
            bool ice = true;
            float age = 0.0f, decay = 0.01f, level = 0.0f;
            float a1 = 0.0f, a2 = 0.0f, a3 = 0.0f, k = 1.0f;   // its band-pass (a TPT state-variable filter)
            float s1 = 0.0f, s2 = 0.0f;
            double pingPhase = 0.0;
            float pingHz = 0.0f;
            float panL = 0.7071f, panR = 0.7071f;
        };

        float noise() noexcept
        {
            random ^= random << 13;
            random ^= random >> 17;
            random ^= random << 5;
            return (float) (random >> 8) * (2.0f / 16777216.0f) - 1.0f;
        }
        float unit() noexcept { return 0.5f + 0.5f * noise(); }
        void spark (bool ice, float width) noexcept;
        float readHaze (int channel, float delaySamples) const noexcept;

        float scaledDrive = -1.0f, driveScale = 1.0f;   // (1.80.0) the drive's scale, kept while it holds
        double sampleRate = 48000.0;
        std::uint32_t random = 0x1ce5f1e1u;
        bool resting = true;
        float amountNow = 0.0f, sideNow = 0.0f, amountCoef = 0.0f, sideCoef = 0.0f;

        // Shared one-pole coefficients, worked out once a block.
        float thinCoef = 0.0f, glassCoef = 0.0f, warmCoef = 0.0f, darkCoef = 0.0f, cloudHighCoef = 0.0f, cloudLoopCoef = 0.0f,
              roarCoef = 0.0f;
        std::array<float, 2> thinA {}, thinB {}, glassLow {}, warmLow {}, darkLow {}, roarA {}, roarB {};

        // ICE's frozen cloud.
        PitchShifter shifter;
        float cloudHigh = 0.0f;
        std::array<std::vector<float>, numLines> lines;
        std::array<int, numLines> lengths {}, writes {};
        std::array<float, numLines> lineLow {};
        float cloudFeedback = 0.0f, cloudEnergy = 0.0f;

        // FIRE's heat haze.
        std::array<std::vector<float>, 2> haze;
        int hazeSize = 0, hazeWrite = 0;
        double hazePhase[2] { 0.0, 0.25 };
        float flicker = 1.0f, flickerTo = 1.0f;
        int flickerHold = 0;

        std::array<Spark, maxSparks> sparks {};
        double untilIceSpark = 0.0, untilFireSpark = 0.0;   // in sparks, used up at the rate now

        // The music's level, and the level kept.
        float follower = 0.0f, followUp = 0.0f, followDown = 0.0f;
        float powerIn = 0.0f, powerOut = 0.0f, levelCoef = 0.0f, gain = 1.0f;
        int settledSamples = 0;

        std::atomic<float> heatShown { 0.0f }, cloudShown { 0.0f }, flashShown { 0.0f };
        std::atomic<int> sparkCount { 0 };
        float flash = 0.0f;
    };
}
