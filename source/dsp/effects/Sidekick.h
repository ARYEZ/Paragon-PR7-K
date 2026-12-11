#pragma once

#include <juce_dsp/juce_dsp.h>

#include <array>
#include <atomic>
#include <cstdint>

namespace effects
{
    // SIDEKICK (1.67.0, ARCHETYPE's signature, the owner's choice of two offered (a partner's acid line over the sound
    // switching between four powers); our own design, no instrument modelled). A partner plays along: an acid line in
    // 16ths, in time with the song (`ppq` while playing, its own count while stopped), on the notes you hold (the
    // lowest first: a pattern step names a held note by its place, round again when fewer are held), an octave up where
    // the pattern says, with accents and slides. Its voice is its own: a saw or square (polyBLEP), a resonant 24 dB
    // low-pass (a resonant TPT state-variable filter into a plain one) swept by an envelope struck on every note (more on
    // an accent), a slide gliding the pitch over 55 ms without striking again. AMOUNT (the macro's) brings the steps in
    // by tiers: under a third only the strongest, under two thirds the next, then all 16. Its level follows yours (the
    // music's power against its own over 150 ms, x LEVEL), so silence in is silence out. Added to the sound, which
    // passes unchanged. Under 0.001 AMOUNT counts as 0; at 0, once its voice has died for 0.1 s, the sound passes
    // untouched bit for bit (`isResting`).
    class Sidekick
    {
    public:
        static constexpr int numSteps = 16;
        static constexpr int maxNotes = 16;
        static inline const juce::StringArray patternNames { "CLASSIC", "ROLLING", "BOUNCE", "MACHINE" };   // never reorder
        static inline const juce::StringArray octaveNames { "2 DOWN", "1 DOWN", "SAME", "1 UP" };            // never reorder
        static inline const juce::StringArray waveNames { "SAW", "SQUARE" };                                 // never reorder

        struct Settings
        {
            bool on = false;
            float amount = 0.0f;     // 0 to 1: the steps brought in (the macro's)
            int pattern = 0;         // patternNames
            int octave = 1;          // octaveNames: where the line sits against your notes
            int wave = 0;            // waveNames
            float cutoff = 0.3f;     // 0 to 1: the filter at rest, 80 Hz to 2.4 kHz
            float resonance = 0.75f; // 0 to 1: the squelch
            float envelope = 0.6f;   // 0 to 1: how far each note opens the filter, 0 to 5 octaves
            float decay = 0.35f;     // 0 to 1: how fast it closes again, 40 ms to 1.2 s
            float accent = 0.6f;     // 0 to 1: the accented steps' bite and level
            float level = 0.5f;      // 0 to 1: its level against yours, -18 dB to +6 dB
        };

        struct Step
        {
            int note = -1;      // the held note by place (0 the lowest); -1 a rest
            bool up = false;    // an octave up
            bool accent = false;
            bool slide = false; // glide into the next step without striking again
            int tier = 1;       // 1 the strongest, 3 the extras
        };

        static float cutoffHz (float c) noexcept { return 80.0f * std::pow (30.0f, juce::jlimit (0.0f, 1.0f, c)); }
        static float decaySeconds (float d) noexcept { return 0.04f * std::pow (30.0f, juce::jlimit (0.0f, 1.0f, d)); }
        static float levelDb (float l) noexcept { return -18.0f + 24.0f * juce::jlimit (0.0f, 1.0f, l); }
        static int tiersAt (float amount) noexcept { return amount < 0.001f ? 0 : amount < 1.0f / 3.0f ? 1 : amount < 2.0f / 3.0f ? 2 : 3; }
        static const Step& stepOf (int pattern, int step) noexcept;

        void prepare (double sampleRate, int maxBlockSize);
        void reset() noexcept;
        // The notes held now (MIDI numbers, any order): the line plays on them.
        void setNotes (const float* pitches, int count) noexcept;
        void process (juce::dsp::AudioBlock<float> block, const Settings&, double bpm, double ppq) noexcept;
        bool isResting() const noexcept { return resting; }

        // For the page and the tests.
        int getStep() const noexcept       { return stepShown.load (std::memory_order_relaxed); }   // -1: none
        float getNote() const noexcept     { return noteShown.load (std::memory_order_relaxed); }   // the note playing, -1 none
        int getNotesPlayed() const noexcept { return notesPlayed.load (std::memory_order_relaxed); }
        float getLevel() const noexcept    { return levelShown.load (std::memory_order_relaxed); }  // its envelope, 0-1

    private:
        bool startStep (int step, const Settings&, int tiers) noexcept;   // true when a note plays
        float noteFor (const Step&, int octave) const noexcept;

        double sampleRate = 48000.0;
        bool resting = true;
        double ownBeats = 0.0;
        long long lastStep = -1;

        std::array<float, maxNotes> notes {};
        int numNotes = 0;

        // The voice.
        double phase = 0.0;
        float pitch = 0.0f, pitchTarget = 0.0f, glideCoef = 0.0f;
        bool gate = false, sliding = false;
        float gateLeft = 0.0f;             // samples until the gate closes
        float ampEnv = 0.0f, ampTarget = 0.0f, ampUp = 0.0f, ampDown = 0.0f, ampAccent = 1.0f;
        float filterEnv = 0.0f, filterAccent = 1.0f;
        std::array<float, 2> svfA {}, svfB {};   // two filters' states (ic1, ic2)
        float g = 0.0f, k = 1.0f;
        int sinceCoefs = 0;
        bool haveVoice = false;

        // Its level against yours.
        float powerIn = 0.0f, powerOwn = 0.0f, powerCoef = 0.0f, gainNow = 0.0f, gainCoef = 0.0f;
        int quietSamples = 0;

        std::atomic<int> stepShown { -1 }, notesPlayed { 0 };
        std::atomic<float> noteShown { -1.0f }, levelShown { 0.0f };
    };
}
