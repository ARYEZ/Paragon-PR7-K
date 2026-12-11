#include "Sidekick.h"

#include <algorithm>

namespace effects
{
    namespace
    {
        using S = Sidekick::Step;
        constexpr S rest {};
        // The four patterns (our own): a note by place (0 the lowest held), up an octave, accent, slide, tier.
        constexpr std::array<std::array<S, Sidekick::numSteps>, 4> patterns {{
            // CLASSIC: the squelching line, rests and octave jumps.
            {{ { 0, false, true, false, 1 },  { 0, false, false, false, 3 }, { 0, true, false, false, 2 },  { 0, false, false, true, 3 },
               { 1, false, false, false, 1 }, rest,                          { 0, false, true, false, 2 },  { 0, true, false, true, 3 },
               { 0, false, true, false, 1 },  { 2, false, false, false, 3 }, rest,                          { 1, true, false, false, 2 },
               { 0, false, false, false, 1 }, { 0, true, false, true, 3 },  { 1, false, true, false, 2 },  { 0, false, false, false, 3 } }},
            // ROLLING: every sixteenth, mostly the lowest note.
            {{ { 0, false, true, false, 1 },  { 0, false, false, false, 3 }, { 0, false, false, false, 2 }, { 0, true, false, true, 3 },
               { 0, false, true, false, 1 },  { 0, false, false, false, 3 }, { 1, false, false, false, 2 }, { 0, false, false, false, 3 },
               { 0, false, true, false, 1 },  { 0, false, false, false, 3 }, { 0, true, false, false, 2 },  { 0, false, false, true, 3 },
               { 0, false, true, false, 1 },  { 2, false, false, false, 3 }, { 1, false, false, false, 2 }, { 0, true, false, false, 3 } }},
            // BOUNCE: the offbeats leading, octaves up.
            {{ { 0, false, false, false, 2 }, rest,                          { 0, true, true, false, 1 },   rest,
               { 0, false, false, true, 3 },  { 1, false, false, false, 3 }, { 0, true, true, false, 1 },   rest,
               { 0, false, false, false, 2 }, rest,                          { 1, true, true, false, 1 },   { 0, false, false, false, 3 },
               rest,                          { 0, false, false, false, 3 }, { 0, true, true, true, 1 },    { 2, false, false, false, 2 } }},
            // MACHINE: relentless, the beats accented.
            {{ { 0, false, true, false, 1 },  { 0, false, false, false, 2 }, { 0, false, false, false, 3 }, { 0, false, false, false, 2 },
               { 0, false, true, false, 1 },  { 0, false, false, false, 2 }, { 0, true, false, false, 3 },  { 0, false, false, false, 2 },
               { 0, false, true, false, 1 },  { 0, false, false, false, 2 }, { 0, false, false, false, 3 }, { 1, false, false, false, 2 },
               { 0, false, true, false, 1 },  { 0, false, false, false, 2 }, { 0, true, false, true, 3 },  { 0, false, false, false, 2 } }},
        }};

        constexpr float glideSeconds = 0.055f, ampUpSeconds = 0.001f, ampDownSeconds = 0.006f;
        constexpr float gateShare = 0.55f;       // a note sounds for 55% of its step (a slide holds on into the next)
        constexpr float envelopeOctaves = 5.0f, accentFilter = 0.6f, accentLevel = 0.6f;
        constexpr float ownSeconds = 0.15f, gainSeconds = 0.03f, maxGain = 4.0f, silence = 1.0e-9f;
        constexpr int coefEvery = 16;

        float polyBlep (double t, double dt) noexcept
        {
            if (t < dt)
            {
                const auto x = t / dt;
                return (float) (x + x - x * x - 1.0);
            }
            if (t > 1.0 - dt)
            {
                const auto x = (t - 1.0) / dt;
                return (float) (x * x + x + x + 1.0);
            }
            return 0.0f;
        }
    }

    const Sidekick::Step& Sidekick::stepOf (int pattern, int step) noexcept
    {
        return patterns[(size_t) juce::jlimit (0, (int) patterns.size() - 1, pattern)][(size_t) ((step % numSteps + numSteps) % numSteps)];
    }

    void Sidekick::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        const auto rate = (float) sampleRate;
        glideCoef = 1.0f - std::exp (-3.0f / (glideSeconds * rate));
        ampUp = 1.0f - std::exp (-1.0f / (ampUpSeconds * rate));
        ampDown = 1.0f - std::exp (-1.0f / (ampDownSeconds * rate));
        powerCoef = 1.0f - std::exp (-1.0f / (ownSeconds * rate));
        gainCoef = 1.0f - std::exp (-1.0f / (gainSeconds * rate));
        reset();
    }

    void Sidekick::reset() noexcept
    {
        resting = true;
        lastStep = -1;
        phase = 0.0;
        pitch = pitchTarget = 0.0f;
        gate = sliding = false;
        gateLeft = 0.0f;
        ampEnv = ampTarget = 0.0f;
        ampAccent = filterAccent = 1.0f;
        filterEnv = 0.0f;
        svfA = svfB = {};
        sinceCoefs = 0;
        haveVoice = false;
        powerIn = powerOwn = gainNow = 0.0f;
        quietSamples = 0;
        stepShown.store (-1);
        noteShown.store (-1.0f);
        levelShown.store (0.0f);
    }

    void Sidekick::setNotes (const float* pitches, int count) noexcept
    {
        numNotes = juce::jlimit (0, maxNotes, count);
        for (int i = 0; i < numNotes; ++i)
            notes[(size_t) i] = pitches[i];
        std::sort (notes.begin(), notes.begin() + numNotes);
    }

    float Sidekick::noteFor (const Step& st, int octave) const noexcept
    {
        const auto place = st.note % numNotes;
        return notes[(size_t) place] + 12.0f * (float) (juce::jlimit (0, 3, octave) - 2) + (st.up ? 12.0f : 0.0f);
    }

    bool Sidekick::startStep (int step, const Settings& s, int tiers) noexcept
    {
        const auto& st = stepOf (s.pattern, step);
        const auto wasSliding = sliding;
        sliding = false;
        stepShown.store (step);
        if (st.note < 0 || st.tier > tiers || numNotes == 0)
            return false;   // a rest: the last note's gate closes as it was going to
        const auto note = noteFor (st, s.octave);
        if (wasSliding && gate && haveVoice)
            pitchTarget = note;   // a slide: the pitch glides, nothing struck
        else
        {
            pitch = pitchTarget = note;
            filterEnv = 1.0f;
            filterAccent = st.accent ? 1.0f + accentFilter * s.accent : 1.0f;
            ampAccent = st.accent ? 1.0f + accentLevel * s.accent : 1.0f;
            haveVoice = true;
        }
        gate = true;
        sliding = st.slide;
        notesPlayed.fetch_add (1, std::memory_order_relaxed);
        noteShown.store (note);
        return true;
    }

    void Sidekick::process (juce::dsp::AudioBlock<float> block, const Settings& s, double bpm, double ppq) noexcept
    {
        const auto n = (int) block.getNumSamples();
        const auto channels = (int) block.getNumChannels();
        if (n == 0 || channels == 0)
            return;
        const auto beatsPerSample = juce::jmax (1.0, bpm) / 60.0 / sampleRate;
        const auto playing = ppq >= 0.0;
        const auto startBeat = playing ? ppq : ownBeats;
        const auto endBeat = startBeat + n * beatsPerSample;
        const auto amount = ! s.on || s.amount < 0.001f ? 0.0f : juce::jlimit (0.0f, 1.0f, s.amount);
        if (resting && amount <= 0.0f)
        {
            if (! playing)
                ownBeats = endBeat;
            return;   // untouched, bit for bit
        }
        if (resting)
        {
            resting = false;
            lastStep = (long long) std::floor (startBeat * 4.0);   // in on the next sixteenth, not halfway through one
        }

        auto* left = block.getChannelPointer (0);
        auto* right = channels > 1 ? block.getChannelPointer (1) : nullptr;
        const auto rate = (float) sampleRate;
        const auto tiers = tiersAt (amount);
        const auto stepSamples = (float) (0.25 / beatsPerSample);
        const auto decayCoef = std::exp (-3.0f * 2.302585f / (decaySeconds (s.decay) * rate));   // -60 dB over DECAY
        const auto baseHz = cutoffHz (s.cutoff);
        const auto kResonant = 2.0f * (1.0f - 0.97f * juce::jlimit (0.0f, 1.0f, s.resonance));
        const auto levelGain = juce::Decibels::decibelsToGain (levelDb (s.level));
        const auto square = s.wave == 1;

        for (int i = 0; i < n; ++i)
        {
            const auto beat = startBeat + i * beatsPerSample;
            const auto step = (long long) std::floor (beat * 4.0);
            if (step != lastStep)
            {
                lastStep = step;
                if (startStep ((int) (step % numSteps), s, tiers))
                    gateLeft = stepSamples * (sliding ? 1.05f : gateShare);
            }

            if (gate)
            {
                gateLeft -= 1.0f;
                if (gateLeft <= 0.0f)
                    gate = false;
            }
            ampTarget = gate ? 1.0f : 0.0f;
            ampEnv += (ampTarget - ampEnv) * (gate ? ampUp : ampDown);
            pitch += (pitchTarget - pitch) * glideCoef;
            filterEnv *= decayCoef;

            float voice = 0.0f;
            if (haveVoice)
            {
                const auto hz = 440.0 * std::exp2 (((double) pitch - 69.0) / 12.0);
                const auto dt = juce::jlimit (0.0, 0.45, hz / sampleRate);
                float osc;
                if (square)
                {
                    osc = phase < 0.5 ? 1.0f : -1.0f;
                    osc += polyBlep (phase, dt);
                    auto t2 = phase + 0.5;
                    if (t2 >= 1.0)
                        t2 -= 1.0;
                    osc -= polyBlep (t2, dt);
                }
                else
                    osc = (float) (2.0 * phase - 1.0) - polyBlep (phase, dt);
                phase += dt;
                if (phase >= 1.0)
                    phase -= 1.0;

                if (sinceCoefs-- <= 0)
                {
                    sinceCoefs = coefEvery - 1;
                    const auto fc = juce::jlimit (20.0f, 0.45f * rate,
                                                  baseHz * std::exp2 (envelopeOctaves * s.envelope * filterEnv * filterAccent));
                    g = std::tan (juce::MathConstants<float>::pi * fc / rate);
                    k = kResonant;
                }
                // A resonant TPT state-variable low-pass into a plain one: 24 dB.
                const auto run = [] (std::array<float, 2>& st, float x, float gg, float kk) noexcept
                {
                    const auto a1 = 1.0f / (1.0f + gg * (gg + kk));
                    const auto a2 = gg * a1, a3 = gg * a2;
                    const auto v3 = x - st[1];
                    const auto v1 = a1 * st[0] + a2 * v3;
                    const auto v2 = st[1] + a2 * st[0] + a3 * v3;
                    st[0] = 2.0f * v1 - st[0];
                    st[1] = 2.0f * v2 - st[1];
                    return v2;
                };
                const auto lp = run (svfB, run (svfA, osc, g, k), g, 1.41421356f);
                powerOwn += (lp * lp - powerOwn) * powerCoef;
                voice = std::tanh (1.4f * lp * ampEnv * ampAccent) / 1.4f;
            }

            const auto inL = left[i];
            const auto inR = right != nullptr ? right[i] : inL;
            powerIn += (0.5f * (inL * inL + inR * inR) - powerIn) * powerCoef;
            const auto target = powerIn < silence || powerOwn < silence ? (powerIn < silence ? 0.0f : gainNow)
                                                                        : juce::jmin (maxGain, std::sqrt (powerIn / powerOwn) * levelGain);
            gainNow += (target - gainNow) * gainCoef;
            const auto out = voice * gainNow;
            left[i] = inL + out;
            if (right != nullptr)
                right[i] = inR + out;
        }
        if (! playing)
            ownBeats = endBeat;
        levelShown.store (ampEnv);

        // Back at rest once AMOUNT is 0 and the voice has died for 0.1 s.
        if (amount <= 0.0f && ampEnv < 1.0e-5f)
        {
            quietSamples += n;
            if (quietSamples > (int) (0.1 * sampleRate))
            {
                const auto beats = ownBeats;
                reset();
                ownBeats = beats;
            }
        }
        else
            quietSamples = 0;
    }
}
