#pragma once

#include <juce_core/juce_core.h>

#include <array>
#include <cmath>
#include <cstdint>

// BLOODRUSH (1.56.0, MIDNIGHT SUN's signature; the owner's choice and name after hearing it sketched on the house packs'
// chord stab, organ stab and bass: "Love it build it"; our own design). The dark club's rush: the notes held struck
// again in house and rave rhythms, swung, in time with the song. Not an audio effect: each strike is a real new hit in
// the engine, as RELENTLESS's and RAGTIME's (the note's envelopes start again from where they are, an SFZ oscillator
// starts a fresh recording), a quick damper LIFT just before it, so a held pad is struck too.
//  - PATTERN (`patternNames`, never reorder), each 16 steps from the bar line, every strike in a tier:
//    CLUB (the sketch: the offbeats, then the stab groove, then the rolling sixteenths; 4, 7, 11 strikes a bar),
//    STAB (the '90s organ-stab groove), ROLL (the rave's rolling sixteenths; 4, 6, 14), SKIP (a broken two-step);
//    every pattern's first tier is four strikes a bar;
//  - STEP (`divisionNames`, never reorder): 1/16 (a cycle a bar), 1/8 (two bars), 1/32 (half a bar);
//  - AMOUNT (the macro's): off at 0; the first tier under 0.4, the second under 0.7, then all (as the sketch);
//  - SWING: the odd steps up to a third of a step late (the sketch: 0.35);
//  - ACCENT: strikes off the first tier softer (velocity x 1 - 0.5 ACCENT, as the sketch);
//  - LIFT: how far the damper lifts the sound just before each strike (0.92 x LIFT x min (1, 2 AMOUNT)), from about
//    4 ms before it (never more than a third of a step).
// Only keys' notes (and the pedal's) are struck: not the arps' notes, SIROCCO's answers or release tails; a note under
// 10 ms old isn't struck (its own attack is the strike). In time with `ppq` while the song plays (4/4, the cycle from
// beat 0); its own count while stopped (from the first key). Off, or AMOUNT under 0.001, nothing is touched (bit for bit).
namespace synth::bloodrush
{
    inline const juce::StringArray patternNames { "CLUB", "STAB", "ROLL", "SKIP" };   // never reorder
    inline const juce::StringArray divisionNames { "1/16", "1/8", "1/32" };           // never reorder
    constexpr int stepsPerCycle = 16;

    // Each pattern's steps: '.' none, '1' / '2' / '3' the tier.
    inline constexpr std::array<const char*, 4> patterns {
        ".312..13.213.213",   // CLUB: the offbeats; the stab groove; the rolling sixteenths
        "3.12..1.3.12..13",   // STAB
        ".3132313.3132313",   // ROLL
        "..12..31.21..3.1",   // SKIP
    };

    // The tier of step `s` (any whole number: taken round the cycle) in a pattern, 0 when it isn't struck.
    inline int tierOf (int pattern, std::int64_t s) noexcept
    {
        const auto i = (int) (((s % stepsPerCycle) + stepsPerCycle) % stepsPerCycle);
        const auto c = patterns[(size_t) juce::jlimit (0, (int) patterns.size() - 1, pattern)][i];
        return c >= '1' && c <= '3' ? c - '0' : 0;
    }

    // How many tiers AMOUNT `a` brings in: 0 off, then 1 (under 0.4), 2 (under 0.7), 3.
    inline int tiersAt (float a) noexcept
    {
        if (a < 0.001f)
            return 0;
        return a < 0.4f ? 1 : a < 0.7f ? 2 : 3;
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
        float swing = 0.35f;   // 0 to 1
        float accent = 0.5f;   // 0 to 1
        float lift = 0.7f;     // 0 to 1

        bool playing() const noexcept { return on && amount >= 0.001f; }
        int tiers() const noexcept { return tiersAt (amount); }
        float liftDepth() const noexcept
        {
            return 0.92f * juce::jlimit (0.0f, 1.0f, lift) * juce::jmin (1.0f, 2.0f * amount);
        }
        float strikeVelocity (float velocity, bool first) const noexcept
        {
            return first ? velocity : velocity * (1.0f - 0.5f * juce::jlimit (0.0f, 1.0f, accent));
        }
        // Step k (counted from beat 0): its tier if struck at this AMOUNT, else 0.
        int strikeAt (std::int64_t k) const noexcept
        {
            const auto tier = tierOf (pattern, k);
            return tier > 0 && tier <= tiers() ? tier : 0;
        }
        // Where step k falls, in beats: the odd steps late by SWING.
        double timeOf (std::int64_t k) const noexcept
        {
            const auto perStep = beatsPerStep (division);
            const auto odd = (k & 1) != 0;
            return ((double) k + (odd ? juce::jlimit (0.0, 1.0, (double) swing) / 3.0 : 0.0)) * perStep;
        }
        // The first step whose (swung) time is at or after `beats`.
        std::int64_t firstStepFrom (double beats) const noexcept
        {
            const auto perStep = beatsPerStep (division);
            auto k = (std::int64_t) std::floor (beats / perStep) - 1;
            while (timeOf (k) < beats - 1.0e-9)
                ++k;
            return k;
        }
    };
}
