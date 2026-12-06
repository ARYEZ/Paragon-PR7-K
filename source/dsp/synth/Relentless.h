#pragma once

#include <juce_core/juce_core.h>

#include <array>
#include <cmath>
#include <cstdint>

// RELENTLESS (1.42.0, CYBERDYNE's signature; the owner's choice of two sketched (RELENTLESS over ANVIL), then "it needs
// to stay in time", then both rhythms as a setting; our own design). The machine that never stops: the notes held
// struck again in a limping march, locked to the bar. Not an audio effect: each strike is a real new hit in the engine,
// as RUNNER's and RAGTIME's (the note's envelopes start again from where they are, an SFZ oscillator starts a fresh
// recording), a quick damper LIFT just before it, so a held sound is struck too.
//  - PATTERN (`patternNames`, never reorder): MARCH, steps 3 + 3 + 3 + 3 + 4 across the cycle (four even strikes, then a
//    longer step that lands on the next downbeat); HEARTBEAT, 3 + 3 + 2 twice in the cycle (the lopsided pulse). Each
//    cycle is 16 steps and starts on a bar line, so the limp never drifts against the song;
//  - STEP (`divisionNames`, never reorder): 1/16 (a cycle a bar), 1/8 (two bars), 1/32 (half a bar);
//  - AMOUNT (the macro's): off at 0; then the strikes come in by tier: the bar's landings first (to a third), then the
//    strike before each landing (to two thirds), then all of them;
//  - ACCENT: strikes off the landings softer (velocity x 1 - 0.6 ACCENT);
//  - LIFT: how far the damper lifts the sound just before each strike (0.92 x LIFT), from about 4 ms before it (never
//    more than a third of a step).
// Only keys' notes (and the pedal's) are struck: not the arps' notes, SIROCCO's answers or release tails; a note under
// 10 ms old isn't struck (its own attack is the strike). In time with `ppq` while the song plays (4/4, the cycle from
// beat 0); its own count while stopped (from the first key). Off, or AMOUNT under 0.001, nothing is touched (bit for bit).
namespace synth::relentless
{
    inline const juce::StringArray patternNames { "MARCH", "HEARTBEAT" };   // never reorder
    inline const juce::StringArray divisionNames { "1/16", "1/8", "1/32" };   // never reorder
    constexpr int stepsPerCycle = 16;

    struct Hit
    {
        int step;   // 0 to 15
        int tier;   // 1 the landings, 2 the strike before each, 3 the rest
    };

    // Each pattern's strikes in its 16-step cycle (`hitsOf`).
    inline constexpr std::array<Hit, 5> march { { { 0, 1 }, { 3, 3 }, { 6, 2 }, { 9, 3 }, { 12, 1 } } };
    inline constexpr std::array<Hit, 6> heartbeat { { { 0, 1 }, { 3, 3 }, { 6, 2 }, { 8, 1 }, { 11, 3 }, { 14, 2 } } };

    // The tier of step `s` (0 to 15) in a pattern, 0 when it isn't struck.
    inline int tierOf (int pattern, int s) noexcept
    {
        s = ((s % stepsPerCycle) + stepsPerCycle) % stepsPerCycle;
        if (pattern == 1)
        {
            for (const auto& h : heartbeat)
                if (h.step == s)
                    return h.tier;
            return 0;
        }
        for (const auto& h : march)
            if (h.step == s)
                return h.tier;
        return 0;
    }

    // How many tiers AMOUNT `a` brings in: 0 off, then 1 (to a third), 2 (to two thirds), 3.
    inline int tiersAt (float a) noexcept
    {
        if (a < 0.001f)
            return 0;
        return a < 1.0f / 3.0f ? 1 : a < 2.0f / 3.0f ? 2 : 3;
    }

    // A step's length in beats: 1/16 a quarter beat, 1/8 a half, 1/32 an eighth.
    inline double beatsPerStep (int division) noexcept
    {
        return division == 1 ? 0.5 : division == 2 ? 0.125 : 0.25;
    }

    struct Settings
    {
        bool on = false;
        float amount = 0.0f;   // 0 to 1 (the macro's)
        int pattern = 0;       // patternNames
        int division = 0;      // divisionNames
        float accent = 0.4f;   // 0 to 1
        float lift = 0.5f;     // 0 to 1

        bool playing() const noexcept { return on && amount >= 0.001f; }
        int tiers() const noexcept { return tiersAt (amount); }
        float liftDepth() const noexcept { return 0.92f * juce::jlimit (0.0f, 1.0f, lift); }
        float strikeVelocity (float velocity, bool landing) const noexcept
        {
            return landing ? velocity : velocity * (1.0f - 0.6f * juce::jlimit (0.0f, 1.0f, accent));
        }
        // Is step k (counted from beat 0) struck at this AMOUNT, and is it a landing?
        int strikeAt (std::int64_t k) const noexcept
        {
            const auto tier = tierOf (pattern, (int) (((k % stepsPerCycle) + stepsPerCycle) % stepsPerCycle));
            return tier > 0 && tier <= tiers() ? tier : 0;
        }
    };

    // The step grid: step k at k x beatsPerStep beats; the first at or after `beats`.
    inline std::int64_t nextStep (double beats, double perStep) noexcept
    {
        return (std::int64_t) std::ceil (beats / perStep - 1.0e-9);
    }
}
