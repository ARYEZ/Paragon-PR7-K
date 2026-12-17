#include "SevenSeals.h"
#include "dsp/synth/VoiceFilter.h"

namespace effects
{
    namespace
    {
        constexpr int chunk = 32;                           // the filters' coefficients worked out every 32 samples
        constexpr float amountSeconds = 0.03f;
        constexpr float levelSeconds = 0.3f, gainLow = 0.35f, gainHigh = 1.6f;
        // Added sounds follow the music: a follower 10 ms up, 0.3 s down; under about -64 dB nothing is added.
        constexpr float followUpSeconds = 0.01f, followDownSeconds = 0.3f, presenceGone = 6.0e-4f;
        // 1. RUMBLE: white noise through two one-poles at 45 Hz, made up so it sits about 16 dB under the music.
        constexpr float rumbleHz = 45.0f, rumbleMakeUp = 45.0f, rumbleShare = 0.15f;
        // 3. QUAKE: a delay of up to 9 ms wandering to new places every 0.12-0.45 s, never moving faster than 0.012 s a
        //    second (about 20 cents); the level trembling at 6.3 Hz.
        constexpr float quakeMs = 9.0f, quakeSlew = 0.012f, trembleHz = 6.3f, trembleDepth = 0.18f;
        // 4. TRUMPETS: the octave through 500 Hz-2.6 kHz and a light drive.
        constexpr float hornLowHz = 500.0f, hornHighHz = 2600.0f, hornDrive = 2.5f, hornGain = 1.1f;
        // 5. CHOIR: the formants 2.5 times as wide (at least 100 Hz), the vowel between OH and AH every 14 s.
        constexpr float choirWidth = 2.5f, choirMinBandwidth = 100.0f, choirMakeUp = 2.6f, vowelHz = 0.07f;
        // 6. STORM: eight lines (ms), a 2.5 kHz one-pole in the loop; the wind a band sweeping 250-1100 Hz.
        constexpr std::array<double, SevenSeals::numLines> lineMs { 53.1, 61.7, 70.9, 79.3, 88.7, 97.1, 107.9, 119.3 };
        constexpr float stormIn = 0.3f, stormOut = 0.7f, stormToneHz = 2500.0f, windGain = 0.5f;
        // 7. JUDGMENT: the drive, scaled so a 0.3 level stays 0.3; the thunder a sine 62 to 30 Hz over 0.5 s, dying over
        //    1.6 s, with a 60 ms crack of noise under 900 Hz, as loud as 1.5 times the music's level (its follower, at
        //    most 0.5): about the music's own peaks, never far over them.
        constexpr float driveRef = 0.3f, maxDrive = 4.0f;
        constexpr float boomSeconds = 0.5f, boomDecay = 1.6f, boomHigh = 62.0f, boomLow = 30.0f, crackSeconds = 0.06f;
        constexpr float thunderGain = 1.5f, thunderFollow = 0.5f;
    }

    void SevenSeals::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        const auto rate = (float) sampleRate;
        amountCoef = 1.0f - std::exp (-1.0f / (amountSeconds * rate));
        levelCoef = 1.0f - std::exp (-1.0f / (levelSeconds * rate));
        followUp = 1.0f - std::exp (-1.0f / (followUpSeconds * rate));
        followDown = 1.0f - std::exp (-1.0f / (followDownSeconds * rate));
        auto size = 1;
        while (size < (int) (0.02 * sampleRate))
            size *= 2;
        quakeSize = size;
        for (auto& l : quakeLine)
            l.assign ((size_t) size, 0.0f);
        shifter.prepare (sampleRate);
        for (int k = 0; k < numLines; ++k)
        {
            lengths[(size_t) k] = juce::jmax (8, (int) std::round (lineMs[(size_t) k] * 0.001 * sampleRate));
            lines[(size_t) k].assign ((size_t) lengths[(size_t) k], 0.0f);
        }
        reset();
    }

    void SevenSeals::reset() noexcept
    {
        amountNow = 0.0f;
        rumbleA = rumbleB = {};
        follower = 0.0f;
        darkA = darkB = {};
        for (auto& l : quakeLine)
            std::fill (l.begin(), l.end(), 0.0f);
        quakeWrite = 0;
        quakeDelay = quakeTarget = quakeWander = quakeWanderTo = 0.0f;
        quakeHold = 0;
        tremblePhase = 0.0;
        shifter.reset();
        hornHigh = hornLow = 0.0f;
        f1 = f2 = {};
        vowelPhase = 0.0;
        for (int k = 0; k < numLines; ++k)
        {
            std::fill (lines[(size_t) k].begin(), lines[(size_t) k].end(), 0.0f);
            writes[(size_t) k] = 0;
            lineLow[(size_t) k] = 0.0f;
        }
        stormEnergy = 0.0f;
        windBand1 = windBand2 = {};
        windPhase = 0.0;
        boomAge = 1.0e9f;
        boomLevel = crackLow = 0.0f;
        boomPhase = 0.0;
        powerIn = powerOut = 0.0f;
        gain = 1.0f;
        quietSamples = 0;
        resting = true;
        amountShown.store (0.0f);
        stormShown.store (0.0f);
        thunderShown.store (0.0f);
        gainShown.store (0.0f);
    }

    float SevenSeals::readQuake (int side, float delaySamples) const noexcept
    {
        const auto& l = quakeLine[(size_t) side];
        const auto whole = (int) delaySamples;
        const auto frac = delaySamples - (float) whole;
        const auto newest = (quakeWrite - 1) & (quakeSize - 1);   // the sample just written
        const auto a = l[(size_t) ((newest - whole) & (quakeSize - 1))];
        const auto b = l[(size_t) ((newest - whole - 1) & (quakeSize - 1))];
        return a + (b - a) * frac;
    }

    void SevenSeals::process (juce::dsp::AudioBlock<float> block, const Settings& s, double bpm, double ppq) noexcept
    {
        const auto n = (int) block.getNumSamples();
        const auto channels = (int) block.getNumChannels();
        if (quakeSize == 0 || n == 0 || channels == 0)
            return;
        const auto beatsPerSample = juce::jmax (1.0, bpm) / 60.0 / sampleRate;
        const auto playing = ppq >= 0.0;
        const auto startBeat = playing ? ppq : ownBeats;
        const auto endBeat = startBeat + n * beatsPerSample;
        const auto target = ! s.on || s.amount < 0.001f ? 0.0f : juce::jlimit (0.0f, 1.0f, s.amount);
        if (resting && target <= 0.0f)
        {
            if (! playing)
                ownBeats = endBeat;   // keeps counting at rest, so the bar lines stay where they were
            return;                   // untouched, bit for bit
        }
        resting = false;

        auto* left = block.getChannelPointer (0);
        auto* right = channels > 1 ? block.getChannelPointer (1) : nullptr;
        const auto rate = (float) sampleRate;
        const auto twoPi = juce::MathConstants<float>::twoPi;

        const auto rumbleCoef = 1.0f - std::exp (-twoPi * rumbleHz / rate);
        const auto sealedHz = darkHz (s.dark);
        const auto quakeMax = quakeMs * 0.001f * rate * juce::jlimit (0.0f, 1.0f, s.quake);
        const auto quakeStep = quakeSlew;   // samples of delay per sample
        const auto hornHighCoef = 1.0f - std::exp (-twoPi * hornLowHz / rate);
        const auto hornLowCoef = 1.0f - std::exp (-twoPi * hornHighHz / rate);
        const auto hornScale = 1.0f / std::tanh (hornDrive * 0.3f) * 0.3f;
        const auto loopCoef = 1.0f - std::exp (-twoPi * stormToneHz / rate);
        const auto stormFeedback = std::pow (10.0f, -3.0f * (float) (0.001 * 86.0) / stormSeconds (s.storm));
        const auto boomSamples = boomSeconds * rate;
        const auto crackCoef = 1.0f - std::exp (-twoPi * 900.0f / rate);

        float stormPeak = 0.0f;
        for (int start = 0; start < n; start += chunk)
        {
            const auto m = juce::jmin (chunk, n - start);
            // This chunk's seals, from AMOUNT as it was at the chunk's start (the coefficients only).
            const auto darkOpen = sealOpen (amountNow, 1);
            const auto hz = juce::jmin (0.45f * rate, 20000.0f * std::pow (sealedHz / 20000.0f, darkOpen));
            const auto darkCoef = 1.0f - std::exp (-twoPi * hz / rate);
            const auto choirOpen = sealOpen (amountNow, 4) * juce::jlimit (0.0f, 1.0f, s.choir);
            if (choirOpen > 0.0f)
            {
                vowelPhase += (double) m * vowelHz / sampleRate;
                if (vowelPhase >= 1.0)
                    vowelPhase -= 1.0;
                const auto vowel = 0.25f + 0.25f * (0.5f + 0.5f * std::sin (twoPi * (float) vowelPhase));   // OH to AH
                const auto formants = synth::vocal::formantsFor (vowel, 0.5f);
                for (size_t f = 0; f < (size_t) numFormants; ++f)
                {
                    const auto fHz = juce::jlimit (40.0f, 0.45f * rate, formants[f].hz);
                    const auto fg = std::tan (juce::MathConstants<float>::pi * fHz / rate);
                    fk[f] = juce::jlimit (0.02f, 2.0f, juce::jmax (choirMinBandwidth, choirWidth * formants[f].bandwidthHz) / fHz);
                    fa1[f] = 1.0f / (1.0f + fg * (fg + fk[f]));
                    fa2[f] = fg * fa1[f];
                    fa3[f] = fg * fa2[f];
                    fGain[f] = juce::Decibels::decibelsToGain (formants[f].db) * choirMakeUp;
                }
            }
            const auto windHz = 250.0f + 850.0f * (0.5f + 0.5f * std::sin (twoPi * (float) windPhase));
            windPhase += (double) m * 0.05 / sampleRate;
            if (windPhase >= 1.0)
                windPhase -= 1.0;
            const auto windG = std::tan (juce::MathConstants<float>::pi * windHz / rate);
            const auto windK = 1.2f;
            const auto wa1 = 1.0f / (1.0f + windG * (windG + windK)), wa2 = windG * wa1, wa3 = windG * wa2;

            for (int i = 0; i < m; ++i)
            {
                const auto at = start + i;
                amountNow += (target - amountNow) * amountCoef;
                if (target <= 0.0f && amountNow < 1.0e-5f)
                    amountNow = 0.0f;
                const auto rumbleOpen = sealOpen (amountNow, 0);
                const auto quakeOpen = sealOpen (amountNow, 2);
                const auto hornOpen = sealOpen (amountNow, 3) * juce::jlimit (0.0f, 1.0f, s.trumpets);
                const auto stormOpen = sealOpen (amountNow, 5);
                const auto judgment = sealOpen (amountNow, 6);
                const auto inL = left[at], inR = right != nullptr ? right[at] : inL;

                const auto level = juce::jmax (std::abs (inL), std::abs (inR));
                follower += (level - follower) * (level > follower ? followUp : followDown);
                const auto present = follower > presenceGone ? 1.0f : 0.0f;

                // 3. QUAKE (first, so everything after shakes with it): written, then read from the wandering delay.
                quakeLine[0][(size_t) quakeWrite] = inL;
                quakeLine[1][(size_t) quakeWrite] = inR;
                quakeWrite = (quakeWrite + 1) & (quakeSize - 1);
                if (--quakeHold <= 0)
                {
                    quakeWanderTo = noise();
                    quakeHold = (int) ((0.12f + 0.33f * (0.5f + 0.5f * noise())) * rate);
                }
                quakeWander += (quakeWanderTo - quakeWander) * 0.0008f;
                quakeTarget = quakeOpen * quakeMax * (0.5f + 0.5f * quakeWander);
                quakeDelay += juce::jlimit (-quakeStep, quakeStep, quakeTarget - quakeDelay);
                auto xL = inL, xR = inR;
                if (quakeDelay > 0.0f)
                {
                    xL = readQuake (0, quakeDelay);
                    xR = readQuake (1, quakeDelay);
                }
                if (quakeOpen > 0.0f)
                {
                    tremblePhase += trembleHz / sampleRate;
                    if (tremblePhase >= 1.0)
                        tremblePhase -= 1.0;
                    const auto tremble = 1.0f - trembleDepth * quakeOpen * juce::jlimit (0.0f, 1.0f, s.quake)
                                                    * (0.5f + 0.5f * std::sin (twoPi * (float) tremblePhase));
                    xL *= tremble;
                    xR *= tremble;
                }

                // 2. DARKNESS.
                darkA[0] += (xL - darkA[0]) * darkCoef;
                darkB[0] += (darkA[0] - darkB[0]) * darkCoef;
                darkA[1] += (xR - darkA[1]) * darkCoef;
                darkB[1] += (darkA[1] - darkB[1]) * darkCoef;
                xL += (darkB[0] - xL) * darkOpen;
                xR += (darkB[1] - xR) * darkOpen;

                // 5. CHOIR: the vowel blended in.
                if (choirOpen > 0.0f)
                {
                    float* xs[] = { &xL, &xR };
                    for (int c = 0; c < 2; ++c)
                    {
                        auto vowel = 0.0f;
                        const auto x = *xs[c];
                        for (size_t f = 0; f < (size_t) numFormants; ++f)
                        {
                            const auto v3 = x - f2[(size_t) c][f];
                            const auto v1 = fa1[f] * f1[(size_t) c][f] + fa2[f] * v3;
                            const auto v2 = f2[(size_t) c][f] + fa2[f] * f1[(size_t) c][f] + fa3[f] * v3;
                            f1[(size_t) c][f] = 2.0f * v1 - f1[(size_t) c][f];
                            f2[(size_t) c][f] = 2.0f * v2 - f2[(size_t) c][f];
                            vowel += fGain[f] * fk[f] * v1;
                        }
                        *xs[c] = x + (vowel - x) * choirOpen;
                    }
                }

                // 7. JUDGMENT's drive.
                if (judgment > 0.0f)
                {
                    const auto drive = 1.0f + maxDrive * judgment;
                    // (1.80.0, for speed, the same numbers) the scale worked out again only when the drive moves.
                    if (drive != scaledDrive)
                    {
                        scaledDrive = drive;
                        driveScale = driveRef / std::tanh (driveRef * drive);
                    }
                    const auto scale = driveScale;
                    xL = std::tanh (drive * xL) * scale;
                    xR = std::tanh (drive * xR) * scale;
                }

                // 4. TRUMPETS: the middle an octave up (the shifter always hears it while awake), banded and driven.
                const auto shifted = shifter.processSample (0.5f * (xL + xR), 2.0f);
                hornHigh += (shifted - hornHigh) * hornHighCoef;
                const auto banded = shifted - hornHigh;
                hornLow += (banded - hornLow) * hornLowCoef;
                const auto horn = std::tanh (hornDrive * hornLow) * hornScale * hornGain * hornOpen;
                xL += horn;
                xR += horn;

                // 6. STORM: eight lines through a Householder mix, darkened in the loop, fed the sound as the seal opens.
                std::array<float, numLines> y {};
                float sum = 0.0f;
                for (int k = 0; k < numLines; ++k)
                {
                    y[(size_t) k] = lines[(size_t) k][(size_t) writes[(size_t) k]];
                    sum += y[(size_t) k];
                }
                const auto feed = stormIn * stormOpen;
                for (int k = 0; k < numLines; ++k)
                {
                    const auto mixed = y[(size_t) k] - 0.25f * sum;   // 2 / N with N = 8
                    lineLow[(size_t) k] += (mixed - lineLow[(size_t) k]) * loopCoef;
                    const auto in = (k % 2 == 0 ? xL : xR) * feed;
                    lines[(size_t) k][(size_t) writes[(size_t) k]] = in + stormFeedback * lineLow[(size_t) k];
                    if (++writes[(size_t) k] >= lengths[(size_t) k])
                        writes[(size_t) k] = 0;
                }
                const auto wetL = (y[0] + y[2] + y[4] + y[6]) * 0.5f * stormOut;
                const auto wetR = (y[1] + y[3] + y[5] + y[7]) * 0.5f * stormOut;
                stormEnergy = wetL * wetL + wetR * wetR;
                stormPeak = juce::jmax (stormPeak, std::abs (wetL), std::abs (wetR));
                auto outL = xL + wetL, outR = xR + wetR;

                // The level kept, held while nothing comes in (the storm rings out).
                const auto inPower = inL * inL + inR * inR;
                powerIn += (inPower - powerIn) * levelCoef;
                powerOut += (outL * outL + outR * outR - powerOut) * levelCoef;
                const auto wanted = amountNow <= 0.0f ? 1.0f
                                  : present > 0.0f && powerOut > 1.0e-12f ? juce::jlimit (gainLow, gainHigh, std::sqrt (powerIn / powerOut))
                                  : gain;
                gain += (wanted - gain) * amountCoef;
                outL *= gain;
                outR *= gain;

                // 1. RUMBLE and the STORM's wind, as loud as the music lets them be.
                const auto music = juce::jmin (0.25f, follower) * present;
                if (rumbleOpen > 0.0f && music > 0.0f)
                {
                    for (int c = 0; c < 2; ++c)
                    {
                        rumbleA[(size_t) c] += (noise() - rumbleA[(size_t) c]) * rumbleCoef;
                        rumbleB[(size_t) c] += (rumbleA[(size_t) c] - rumbleB[(size_t) c]) * rumbleCoef;
                    }
                    const auto r = rumbleOpen * music * rumbleShare * rumbleMakeUp;
                    outL += rumbleB[0] * r;
                    outR += rumbleB[1] * r;
                }
                if (stormOpen > 0.0f && music > 0.0f)
                {
                    const auto w = stormOpen * music * windGain * windK;
                    for (int c = 0; c < 2; ++c)
                    {
                        const auto v3 = noise() - windBand2[(size_t) c];
                        const auto v1 = wa1 * windBand1[(size_t) c] + wa2 * v3;
                        const auto v2 = windBand2[(size_t) c] + wa2 * windBand1[(size_t) c] + wa3 * v3;
                        windBand1[(size_t) c] = 2.0f * v1 - windBand1[(size_t) c];
                        windBand2[(size_t) c] = 2.0f * v2 - windBand2[(size_t) c];
                        (c == 0 ? outL : outR) += v1 * w;
                    }
                }

                // 7. JUDGMENT's thunder on every bar line (4/4).
                const auto beat = startBeat + (double) i * beatsPerSample + (double) start * beatsPerSample;
                const auto before = beat - beatsPerSample;
                if (judgment > 0.0f && std::floor (beat / 4.0) != std::floor (before / 4.0))
                {
                    const auto strength = juce::jlimit (0.0f, 1.0f, s.thunder) * judgment * juce::jmin (thunderFollow, follower) * present;
                    if (strength > 0.0f)
                    {
                        boomAge = 0.0f;
                        boomLevel = strength;
                        boomPhase = 0.0;
                        strikes.fetch_add (1, std::memory_order_relaxed);
                    }
                }
                if (boomAge < boomDecay * rate * 6.0f)
                {
                    const auto t = boomAge / boomSamples;
                    const auto hzNow = boomLow + (boomHigh - boomLow) * std::exp (-3.0f * juce::jmin (t, 4.0f));
                    boomPhase += hzNow / sampleRate;
                    if (boomPhase >= 1.0)
                        boomPhase -= 1.0;
                    const auto env = std::exp (-boomAge / (boomDecay * rate / 6.9f));
                    crackLow += (noise() - crackLow) * crackCoef;
                    const auto crack = boomAge < crackSeconds * rate ? crackLow * 2.5f * (1.0f - boomAge / (crackSeconds * rate)) : 0.0f;
                    const auto thunder = boomLevel * thunderGain * (env * std::sin (twoPi * (float) boomPhase) + crack);
                    outL += thunder;
                    outR += thunder;
                    boomAge += 1.0f;
                }

                left[at] = outL;
                if (right != nullptr)
                    right[at] = outR;
            }
        }
        if (! playing)
            ownBeats = endBeat;

        amountShown.store (amountNow);
        stormShown.store (juce::jlimit (0.0f, 1.0f, stormPeak * 2.0f));
        thunderShown.store (boomAge < 1.0e8f ? std::exp (-boomAge / (0.4f * rate)) * juce::jmin (1.0f, boomLevel * 2.0f) : 0.0f);
        gainShown.store (juce::Decibels::gainToDecibels (gain));

        // Back at rest once AMOUNT is 0, the storm and thunder have died and the gain has settled: everything cleared.
        if (target <= 0.0f && amountNow <= 0.0f)
        {
            const auto quiet = stormEnergy < 1.0e-10f && boomAge >= boomDecay * rate * 6.0f && std::abs (gain - 1.0f) < 1.0e-3f
                               && quakeDelay <= 0.0f;
            quietSamples = quiet ? quietSamples + n : 0;
            if (quietSamples > (int) (0.3 * sampleRate))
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
