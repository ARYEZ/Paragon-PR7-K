#pragma once

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>
#include <vector>

namespace effects
{
    // CLOSING IN (1.51.0, PRIME TIME's signature, the owner's choice of three offered (a hunter closing in, over a live
    // broadcast and a camera-cutting one); our own design, nothing from any film). One knob, AMOUNT: a hunter's copy of
    // what you play creeps nearer through each cycle (LENGTH 1 BAR, 2 BARS, 4 BARS: never reorder `lengthNames`), in
    // time with the song (`ppq` while playing, its own count while stopped), and strikes on the bar line:
    //  - the hunter: the middle of the sound, delayed by up to `reachSeconds` behind and catching up as it nears (so it
    //    rises a hair in pitch as it comes: the delay shrinking is a Doppler), darkened far off (two one-poles from TONE's
    //    far cutoff, 250 Hz-1.5 kHz, up to 14 kHz near, on a log scale), driven by GROWL (tanh up to x7, scaled so 0.3
    //    stays 0.3) more as it nears, coming in from one side by WIDTH (each cycle the other side) to the middle, and as
    //    loud as `hunterLevel` x AMOUNT x its nearness^1.5;
    //  - your sound ducks under it as it nears (down to -4.4 dB at full), so the hunter takes over the space;
    //  - THE STRIKE on the cycle's end: the hunter, full and dry, falls away over 120 ms, with a boom (a sine 85 to 38 Hz
    //    over 0.3 s) and a crack (8 ms of noise through 1-5 kHz) at STRIKE x AMOUNT x how loud the music is (a follower
    //    10 ms up, 0.4 s down; none in silence); then the hunter starts far off again.
    // AMOUNT is smoothed (30 ms); under 0.001 it counts as 0, and at 0, once the hunter and the strike have died, the sound
    // passes untouched bit for bit (`isResting`); the hunter's line keeps recording so it wakes with the past to hand.
    class ClosingIn
    {
    public:
        static inline const juce::StringArray lengthNames { "1 BAR", "2 BARS", "4 BARS" };
        static constexpr std::array<double, 3> lengthBeats { 4.0, 8.0, 16.0 };
        static constexpr double reachSeconds = 0.18;   // the hunter's delay when far off
        static constexpr float hunterLevel = 1.6f;     // the hunter at full nearness (the owner: louder; was 0.9)
        static constexpr float duckDepth = 0.4f;       // your sound under it at full: -4.4 dB (was 0.29, -3 dB)

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;   // 0 to 1 (the macro's)
            int length = 1;        // lengthNames: 2 BARS
            float tone = 0.4f;     // 0 to 1: how muffled far off (dark to clearer)
            float growl = 0.5f;    // 0 to 1: the hunter's drive
            float strike = 0.6f;   // 0 to 1: the hit on the bar line
            float width = 0.7f;    // 0 to 1: how far to the side it starts
        };

        // The cycle's place (0-1) to nearness: slow at first, closing fast at the end.
        static float nearnessAt (double place) noexcept
        {
            const auto p = (float) juce::jlimit (0.0, 1.0, place);
            return p * p * (3.0f - 2.0f * p) * 0.35f + p * p * p * 0.65f;
        }
        static float farHz (float tone) noexcept { return 250.0f * std::pow (6.0f, juce::jlimit (0.0f, 1.0f, tone)); }

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        void seedRandom (std::uint32_t seed) noexcept { random = seed != 0 ? seed : 0x2545f491u; }
        // `ppq`: the song position at the block's start (-1 while stopped: then its own count).
        void process (juce::dsp::AudioBlock<float> block, const Settings&, double bpm, double ppq) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests.
        float getAmount() const noexcept    { return amountShown.load (std::memory_order_relaxed); }
        float getNearness() const noexcept  { return nearShown.load (std::memory_order_relaxed); }   // 0 far to 1 upon you
        float getPlace() const noexcept     { return placeShown.load (std::memory_order_relaxed); }  // the cycle, 0-1
        float getStrikeLevel() const noexcept { return strikeShown.load (std::memory_order_relaxed); }
        int getSide() const noexcept        { return sideShown.load (std::memory_order_relaxed); }   // -1 left, +1 right
        int getStrikes() const noexcept     { return strikes.load (std::memory_order_relaxed); }

    private:
        float noise() noexcept
        {
            random ^= random << 13;
            random ^= random >> 17;
            random ^= random << 5;
            return (float) (random >> 8) * (2.0f / 16777216.0f) - 1.0f;
        }
        float readLine (double delaySamples) const noexcept;

        double sampleRate = 48000.0;
        std::uint32_t random = 0x2545f491u;
        bool resting = true;
        float amountNow = 0.0f, amountCoef = 0.0f;
        double ownBeats = 0.0, lastCycle = -1.0;
        int side = 1;

        std::vector<float> line;    // the middle of the sound
        int lineMask = 0, writeAt = 0;

        // The hunter's two low-pass stages, its cutoff, and the copy falling away after a strike (its own two stages).
        float low[2] {}, lowCoef = 1.0f;
        float fallGain = 0.0f, fallCoef = 0.0f, fallLow[2] {}, fallPan[2] {};
        float duckNow = 1.0f, duckCoef = 0.0f;
        float quietSeconds = 0.0f;

        // The strike.
        float strikeAge = 1.0e9f, strikeLevel = 0.0f;
        double boomPhase = 0.0;
        float crackLow = 0.0f, crackHigh = 0.0f;
        float follower = 0.0f, followUp = 0.0f, followDown = 0.0f;

        std::atomic<float> amountShown { 0.0f }, nearShown { 0.0f }, placeShown { 0.0f }, strikeShown { 0.0f };
        std::atomic<int> sideShown { 1 }, strikes { 0 };
    };
}
