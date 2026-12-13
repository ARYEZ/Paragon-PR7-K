#pragma once

#include "PitchShifter.h"

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <vector>

namespace effects
{
    // ZERO G (1.74.0, OASIS' signature, the owner's choice and name; our own design, nothing modelled). The zero-gravity
    // club of Ready Player One, in time with the song (4/4; `ppq` while playing, its own count while stopped): at the end
    // of every CYCLE (1, 2 or 4 bars) the sound loses gravity, and on the next bar line it lands.
    //
    //  THE FLOAT: AMOUNT (the macro's) sets how much of each cycle floats, up to its second half. The weight eases off
    //      over the float's first quarter: the lows fall away (a 12 dB high-pass at 300 Hz blended in), the sound
    //      drifts up (each side through PR7-G's PitchShifter, rising steadily to RISE's 0-12 semitones by the float's
    //      end, blended in as it moves), and spreads (the sides x 1 + WIDTH). AIR: a shimmer, the float an octave up
    //      into eight lines through a Householder mix (a 7 kHz one-pole in the loop) ringing for 2-8 s, into the landing
    //      (turned back to 0 it melts within 2 s).
    //  THE LANDING: on the bar line gravity comes back at once (4 ms): DROP's boom (a sine falling 62 to 32 Hz over 0.3 s,
    //      dying over 0.35 s, plus a 20 ms low thump, as loud as the music lets it be) and a pump on each beat of the next
    //      bar (the level dipping by up to 60% and back over about an eighth of a beat).
    //
    // Silence in is silence out (the shimmer is fed by the sound, the boom by a follower of it, nothing under 6e-4). The
    // level kept against the sound with its lows cut, so the rise, shimmer and spread don't change it but the float does
    // sound lighter (power in and out over 0.3 s, gain 0.35-1.6, held while nothing comes in). AMOUNT
    // smoothed 30 ms; under 0.001 it counts as 0; at 0, once nothing floats, the shimmer has died (under 1e-10), the boom
    // and pump are over and the gain has been back at 1 for 0.3 s, untouched bit for bit (`isResting`), its count kept.
    class ZeroG
    {
    public:
        static constexpr int numLines = 8;
        static inline const juce::StringArray cycleNames { "1 BAR", "2 BARS", "4 BARS" };   // never reorder

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;   // 0 to 1: how much of each cycle floats (the macro's)
            int cycle = 1;         // cycleNames
            float rise = 0.5f;     // 0 to 1: how far the sound drifts up, 0 to 12 semitones
            float air = 0.5f;      // 0 to 1: the shimmer
            float drop = 0.6f;     // 0 to 1: the landing's boom and pump
            float width = 0.6f;    // 0 to 1: how wide the float spreads
        };

        static double cycleBeats (int cycle) noexcept { return 4.0 * (double) (1 << juce::jlimit (0, 2, cycle)); }
        static double floatBeats (float amount, int cycle) noexcept { return 0.5 * cycleBeats (cycle) * juce::jlimit (0.0f, 1.0f, amount); }
        static float liftSemitones (float rise) noexcept { return 12.0f * juce::jlimit (0.0f, 1.0f, rise); }
        static float shimmerSeconds (float air) noexcept { return 2.0f + 6.0f * juce::jlimit (0.0f, 1.0f, air); }
        // The weight lost at a place in the float (0 at its start to 1 at its end): eased off over the first quarter.
        static float weightlessAt (double progress) noexcept
        {
            const auto e = (float) juce::jlimit (0.0, 1.0, progress / 0.25);
            return e * e * (3.0f - 2.0f * e);
        }

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void process (juce::dsp::AudioBlock<float> block, const Settings&, double bpm, double ppq) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests: how weightless now (0-1), where in the cycle (0-1), the share of the cycle that
        // floats, the semitones risen now, and how many landings so far.
        float getWeightless() const noexcept { return weightShown.load (std::memory_order_relaxed); }
        float getCyclePhase() const noexcept { return phaseShown.load (std::memory_order_relaxed); }
        float getFloatShare() const noexcept { return shareShown.load (std::memory_order_relaxed); }
        float getLift() const noexcept       { return liftShown.load (std::memory_order_relaxed); }
        int getLandings() const noexcept     { return landings.load (std::memory_order_relaxed); }
        float getBoom() const noexcept       { return boomShown.load (std::memory_order_relaxed); }

    private:
        double sampleRate = 48000.0;
        bool resting = true;
        double ownBeats = 0.0, lastPlace = -1.0;
        float amountNow = 0.0f, amountCoef = 0.0f, weight = 0.0f, weightUp = 0.0f, weightDown = 0.0f;
        float lowG = 0.0f, lowK = 1.4142f, shimmerHighCoef = 0.0f, shimmerLoopCoef = 0.0f;
        std::array<float, 2> lowS1 {}, lowS2 {};   // the low cut: a TPT state-variable high-pass a side
        std::array<PitchShifter, 2> lifters;
        PitchShifter shimmerShifter;
        float shimmerHigh = 0.0f;
        std::array<std::vector<float>, numLines> lines;
        std::array<int, numLines> lengths {}, writes {};
        std::array<float, numLines> lineLow {};
        float shimmerFeedback = 0.0f;

        // The landing.
        bool landed = false;
        float landDepth = 0.0f, boomAge = 1.0e9f, boomPhase = 0.0f, thumpLow = 0.0f;
        double landBeat = -1.0e9;
        std::uint32_t random = 0x2e60f00du;

        float follower = 0.0f, followUp = 0.0f, followDown = 0.0f;
        float powerIn = 0.0f, powerOut = 0.0f, levelCoef = 0.0f, gain = 1.0f;   // in: after the low cut (the float is lighter)
        int settledSamples = 0;

        std::atomic<float> weightShown { 0.0f }, phaseShown { 0.0f }, shareShown { 0.0f }, liftShown { 0.0f }, boomShown { 0.0f };
        std::atomic<int> landings { 0 };

        float noise() noexcept
        {
            random ^= random << 13;
            random ^= random >> 17;
            random ^= random << 5;
            return (float) (random >> 8) * (2.0f / 16777216.0f) - 1.0f;
        }
    };
}
