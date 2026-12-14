#pragma once

#include "PitchShifter.h"

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>

namespace effects
{
    // RESLEEVE (1.75.0, AERIUM's signature, the owner's choice of two offered (over NEEDLECAST, the sound beamed across
    // space in packets); our own design, nothing modelled). Altered Carbon's minds moved between bodies: in time with the
    // song (4/4; `ppq` while playing, its own count while stopped) the same notes jump into a new "sleeve" at each turn.
    //
    //  THE TURN: AMOUNT (the macro's) sets how often: every 4 bars below a third, every 2 bars below two thirds, every bar
    //      above (`barsEvery`), and how far each sleeve goes from your sound (its depth, x AMOUNT). Each turn the next sleeve
    //      in SLEEVES' list takes over (ORIGINAL, HEAVY, SYNTHETIC, SCARRED: `sleeveNames`, never reorder; 2, 3 or 4 of
    //      them), the change crossfaded over GLIDE's 5-250 ms. The first sleeve is always your own sound, so a turn always
    //      comes home.
    //  THE SLEEVES: HEAVY: an octave (PITCH x 12 semitones) down through PR7-G's PitchShifter, darkened by a one-pole at
    //      TONE's 8 kHz to 500 Hz. SYNTHETIC: the same up, thinned by a one-pole high-pass at 150-800 Hz. SCARRED: driven
    //      (tanh at 1 + 12 GRIT, scaled so 0.3 stays 0.3) and held 1-6 samples at a time (the sleeve's damage).
    //
    // The shifters and filters run all the time while awake, so a sleeve wakes without a step. The level kept (power in
    // and out over 0.3 s, gain 0.35-1.6, held while nothing comes in). AMOUNT smoothed 30 ms; under 0.001 it counts as 0;
    // at 0, once the crossfade has finished and the gain has been back at 1 for 0.3 s, untouched bit for bit
    // (`isResting`), its count kept.
    class Resleeve
    {
    public:
        static constexpr int numSleeves = 4;
        static inline const juce::StringArray sleeveNames { "ORIGINAL", "HEAVY", "SYNTHETIC", "SCARRED" };   // never reorder
        static inline const juce::StringArray countNames { "2 SLEEVES", "3 SLEEVES", "4 SLEEVES" };           // never reorder

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;   // 0 to 1: how often and how far (the macro's)
            int sleeves = 2;       // countNames: 2, 3 or 4 sleeves in turn
            float pitch = 1.0f;    // 0 to 1: HEAVY and SYNTHETIC 0 to 12 semitones away
            float tone = 0.5f;     // 0 to 1: how dark HEAVY and how thin SYNTHETIC
            float grit = 0.5f;     // 0 to 1: SCARRED's damage
            float glide = 0.2f;    // 0 to 1: the swap's crossfade, 5 to 250 ms
        };

        static int barsEvery (float amount) noexcept { return amount < 1.0f / 3.0f ? 4 : amount < 2.0f / 3.0f ? 2 : 1; }
        static int sleevesIn (int sleeves) noexcept { return 2 + juce::jlimit (0, 2, sleeves); }
        static float glideSeconds (float glide) noexcept { return 0.005f + 0.245f * juce::jlimit (0.0f, 1.0f, glide); }
        static float heavyHz (float tone) noexcept { return 8000.0f * std::exp2 (-4.0f * juce::jlimit (0.0f, 1.0f, tone)); }
        static float thinHz (float tone) noexcept { return 150.0f + 650.0f * juce::jlimit (0.0f, 1.0f, tone); }
        // The sleeve for a turn: the turns run through the list in order, the first sleeve always ORIGINAL.
        static int sleeveFor (long long turn, int sleeves) noexcept
        {
            const auto count = sleevesIn (sleeves);
            return (int) (((turn % count) + count) % count);
        }

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void process (juce::dsp::AudioBlock<float> block, const Settings&, double bpm, double ppq) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests: the sleeve now, the one before, how far the swap has gone (0-1), where in the turn
        // (0-1), the bars a turn, the depth now (0-1) and how many swaps so far.
        int getSleeve() const noexcept       { return sleeveShown.load (std::memory_order_relaxed); }
        int getPrevious() const noexcept     { return previousShown.load (std::memory_order_relaxed); }
        float getFade() const noexcept       { return fadeShown.load (std::memory_order_relaxed); }
        float getTurnPhase() const noexcept  { return phaseShown.load (std::memory_order_relaxed); }
        int getBarsEvery() const noexcept    { return barsShown.load (std::memory_order_relaxed); }
        float getDepth() const noexcept      { return depthShown.load (std::memory_order_relaxed); }
        int getSwaps() const noexcept        { return swaps.load (std::memory_order_relaxed); }

    private:
        double sampleRate = 48000.0;
        bool resting = true;
        double ownBeats = 0.0;
        float amountNow = 0.0f, amountCoef = 0.0f;
        int current = 0, previous = 0;
        float fade = 1.0f;
        std::array<PitchShifter, 2> down, up;
        std::array<float, 2> darkLow {}, thinLow {}, held {};
        int holdCount = 0;
        long long lastBar = 0;   // the bar the turn was last worked out on
        float powerIn = 0.0f, powerOut = 0.0f, levelCoef = 0.0f, gain = 1.0f, follower = 0.0f, followUp = 0.0f, followDown = 0.0f;
        int settledSamples = 0;

        std::atomic<int> sleeveShown { 0 }, previousShown { 0 }, barsShown { 4 }, swaps { 0 };
        std::atomic<float> fadeShown { 1.0f }, phaseShown { 0.0f }, depthShown { 0.0f };
    };
}
