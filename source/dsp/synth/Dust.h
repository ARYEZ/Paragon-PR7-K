#pragma once

#include <juce_core/juce_core.h>

#include <cmath>
#include <cstdint>

// DUST (1.63.0, BALANCE's signature; the owner's choice of two offered, "don't worry about sketching it out, I'm sure
// it'll sound great"; our own design). The cold ending: as AMOUNT rises, a share of the notes sounding crumble away to
// nothing, in time with the song, until at the top half of them are gone. Not an audio effect on the mix: each note is
// judged in the engine, and a note chosen crumbles on its own (the others play on untouched).
//  - Which notes: a fixed hash of the note and the grid line its strike fell in (`culled`): AMOUNT is the share x 2, so
//    the same passage at the same place in the song always loses the same notes, and turning AMOUNT up over a held
//    chord takes more of it (turning it back down brings them back, over 60 ms).
//  - WHEN (`divisionNames`, never reorder): a chosen note starts to crumble on the next grid line (1/4, 1/2, 1 BAR,
//    2 BARS), at least 30 ms after it was chosen; `ppq` while the song plays, its own count while stopped.
//  - CRUMBLE: how long it takes to be gone, 0.2 to 6 s (`crumbleSeconds`): the note breaks into grains (`grainSeconds`,
//    GRAIN 3 to 40 ms, each 0.5-1.5x), fewer and fewer of them sounding (open with chance 1 - p^0.6) as it fades
//    ((1 - p)^1.5, p the crumble's progress).
//  - ASH: the dust it leaves, the processor's effects::Dust (fine bright grains as each note breaks up), its level.
// Keys' and arps' notes; not SIROCCO's answers or release tails. Off, or AMOUNT under 0.001 with nothing crumbling,
// nothing is touched (bit for bit).
namespace synth::dust
{
    inline const juce::StringArray divisionNames { "1/4", "1/2", "1 BAR", "2 BARS" };   // never reorder
    constexpr double minimumGap = 0.03;     // seconds between being chosen and the crumble's start, at least
    constexpr double restoreSeconds = 0.06; // a note let off (AMOUNT down) comes back over this

    inline double beatsPerLine (int division) noexcept
    {
        return division == 0 ? 1.0 : division == 1 ? 2.0 : division == 2 ? 4.0 : 8.0;
    }

    inline float crumbleSeconds (float crumble) noexcept
    {
        return 0.2f * std::pow (30.0f, juce::jlimit (0.0f, 1.0f, crumble));
    }

    inline float grainSeconds (float grain) noexcept
    {
        return 0.003f + 0.037f * std::pow (juce::jlimit (0.0f, 1.0f, grain), 1.5f);
    }

    // A fixed hash of a note and a grid line, 0 to 1.
    inline float hashOf (int note, std::int64_t line) noexcept
    {
        auto h = (std::uint64_t) (line * 0x9E3779B97F4A7C15ull) ^ ((std::uint64_t) (note + 1) * 0xC2B2AE3D27D4EB4Full);
        h ^= h >> 31;
        h *= 0xBF58476D1CE4E5B9ull;
        h ^= h >> 27;
        h *= 0x94D049BB133111EBull;
        h ^= h >> 31;
        return (float) (h >> 40) * (1.0f / 16777216.0f);
    }

    struct Settings
    {
        bool on = false;
        float amount = 0.0f;   // 0 to 1 (the macro's): the share chosen is half of it
        int division = 1;      // divisionNames
        float crumble = 0.45f; // 0 to 1
        float grain = 0.4f;    // 0 to 1
        float ash = 0.5f;      // 0 to 1 (the processor's ash)

        bool playing() const noexcept { return on && amount >= 0.001f; }
        float share() const noexcept { return 0.5f * juce::jlimit (0.0f, 1.0f, amount); }
        bool culled (int note, std::int64_t line) const noexcept { return playing() && hashOf (note, line) < share(); }
    };
}
