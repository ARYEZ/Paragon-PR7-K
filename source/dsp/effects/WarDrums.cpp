#include "WarDrums.h"

namespace effects
{
    namespace
    {
        // The four patterns (our own): a row per drum (WAR DRUM, LOW TOM, HIGH TOM, SLAP, SHAKER, LOG), a character a
        // sixteenth: '.' none, '1' the strongest (DISTANT), '2' the next (NEARER), '3' the extras (THE CHASE).
        constexpr const char* patterns[4][WarDrums::numDrums] {
            // RITUAL: slow and heavy, the war drum answering itself.
            { "1.......1..2....", "....2.......2...", "......3.....3.2.", "..2.......2.....", "3.3.3.3.3.3.3.3.", ".3...3...3...3.." },
            // MARCH: the beats, steady as a column on the move.
            { "1...1...1...1...", "..2...2...2...2.", "...3...3...3..33", "....2.......2...", "3.333.333.333.33", "2.......2......." },
            // GALLOP: running, the drums tumbling after each other.
            { "1..1..1.1..1..1.", "..2..2....2..2..", ".3..3..3.3..3..3", "....2.......2...", "33.33.3333.33.33", "2...........2..." },
            // THUNDER: the whole circle at once, the slaps cracking on two and four.
            { "1.2.1.2.1.2.1.22", "2..2..2..2..2.3.", ".3..3..3..3..33.", "....1.......1...", ".3.3.3.3.3.3.3.3", "................" },
        };

        constexpr float tierLevels[4] { 0.0f, 1.0f, 0.72f, 0.5f };
        constexpr float drumPan[WarDrums::numDrums] { 0.0f, -0.5f, 0.5f, -0.25f, 0.7f, -0.7f };
        constexpr float drumLevel[WarDrums::numDrums] { 1.0f, 0.8f, 0.7f, 0.6f, 0.3f, 0.45f };
        constexpr float drumRef = 0.2f;                   // the circle's rms at full nearness and LEVEL 0 dB, roughly
        constexpr float maxGain = 4.0f, silence = 1.0e-9f;
        constexpr float echoLeftSeconds = 0.113f, echoRightSeconds = 0.157f, echoFeedback = 0.42f;
        constexpr float smoothSeconds = 0.03f, levelSeconds = 0.3f, maxAgeSeconds = 2.0f;

        float onePoleCoef (float hz, float rate) noexcept
        {
            return 1.0f - std::exp (-juce::MathConstants<float>::twoPi * juce::jlimit (10.0f, 0.45f * rate, hz) / rate);
        }
    }

    int WarDrums::tierOf (int pattern, int drum, int step) noexcept
    {
        const auto* row = patterns[juce::jlimit (0, 3, pattern)][juce::jlimit (0, numDrums - 1, drum)];
        const auto c = row[((step % numSteps) + numSteps) % numSteps];
        return c >= '1' && c <= '3' ? c - '0' : 0;
    }

    void WarDrums::prepare (double newSampleRate, int)
    {
        sampleRate = newSampleRate;
        const auto rate = (float) sampleRate;
        amountCoef = 1.0f - std::exp (-1.0f / (smoothSeconds * rate));
        powerCoef = 1.0f - std::exp (-1.0f / (levelSeconds * rate));
        c220 = c220;
        c900 = c900;
        c2400 = c2400;
        c600 = c600;
        c5500 = c5500;
        echoSize = juce::nextPowerOfTwo ((int) std::ceil (0.2 * sampleRate) + 4);
        for (auto& e : echo)
            e.assign ((size_t) echoSize, 0.0f);
        reset();
    }

    void WarDrums::reset() noexcept
    {
        resting = true;
        lastStep = -1;
        amountNow = 0.0f;
        hits = {};
        farA = farB = {};
        for (auto& e : echo)
            std::fill (e.begin(), e.end(), 0.0f);
        echoWrite = 0;
        echoLow = {};
        echoEnergy = 0.0f;
        powerIn = 0.0f;
        quietSamples = 0;
        stepShown.store (-1);
        for (auto& d : drumShown)
            d.store (0.0f);
        nearShown.store (0.0f);
    }

    void WarDrums::strike (int drum, float level, const Settings& s) noexcept
    {
        // The oldest (or a silent) slot takes the new hit.
        auto* slot = &hits[0];
        for (auto& h : hits)
        {
            if (h.drum < 0) { slot = &h; break; }
            if (h.age > slot->age) slot = &h;
        }
        Hit h;
        h.drum = drum;
        h.level = level * drumLevel[drum];
        const auto pan = juce::jlimit (-1.0f, 1.0f, drumPan[drum] * s.width);
        const auto angle = (pan + 1.0f) * juce::MathConstants<float>::pi * 0.25f;
        h.panL = std::cos (angle);
        h.panR = std::sin (angle);
        *slot = h;
        strikes.fetch_add (1, std::memory_order_relaxed);
    }

    float WarDrums::voice (Hit& h, float baseHz) noexcept
    {
        const auto rate = (float) sampleRate;
        const auto t = h.age / rate;
        auto out = 0.0f;
        switch (h.drum)
        {
            case 0:   // WAR DRUM: a sine falling from twice its pitch, a felt thump
            {
                const auto hz = baseHz * (1.0f + std::exp (-t / 0.045f));
                h.phase += hz / rate;
                h.noiseA += (noise() - h.noiseA) * c220;
                out = (float) std::sin (juce::MathConstants<double>::twoPi * h.phase) * std::exp (-t / 0.45f)
                      + 1.6f * h.noiseA * std::exp (-t / 0.02f);
                break;
            }
            case 1:   // LOW TOM
            case 2:   // HIGH TOM
            {
                const auto ratio = h.drum == 1 ? 2.4f : 3.4f;
                const auto decay = h.drum == 1 ? 0.24f : 0.17f;
                const auto hz = baseHz * ratio * (1.0f + 0.4f * std::exp (-t / 0.03f));
                h.phase += hz / rate;
                h.noiseA += (noise() - h.noiseA) * c900;
                out = (float) std::sin (juce::MathConstants<double>::twoPi * h.phase) * std::exp (-t / decay)
                      + 0.5f * h.noiseA * std::exp (-t / 0.012f);
                break;
            }
            case 3:   // SLAP: a short skin tone and a band of noise round 1.2 kHz
            {
                h.phase += baseHz * 6.0f / rate;
                const auto n = noise();
                h.noiseA += (n - h.noiseA) * c2400;
                h.noiseB += (h.noiseA - h.noiseB) * c600;
                out = 0.5f * (float) std::sin (juce::MathConstants<double>::twoPi * h.phase) * std::exp (-t / 0.05f)
                      + 2.2f * (h.noiseA - h.noiseB) * std::exp (-t / 0.04f);
                break;
            }
            case 4:   // SHAKER: high noise, a quick rise and a quick fall
            {
                const auto n = noise();
                h.noiseA += (n - h.noiseA) * c5500;
                const auto env = (1.0f - std::exp (-t / 0.004f)) * std::exp (-t / 0.05f);
                out = 1.8f * (n - h.noiseA) * env;
                break;
            }
            default:  // LOG: wood, two partials
            {
                const auto hz = 1100.0f * baseHz / 56.0f;
                h.phase += hz / rate;
                h.phase2 += hz * 2.76f / rate;
                out = (float) (std::sin (juce::MathConstants<double>::twoPi * h.phase) * std::exp (-t / 0.06f)
                               + 0.5 * std::sin (juce::MathConstants<double>::twoPi * h.phase2) * std::exp (-t / 0.03f));
                break;
            }
        }
        if (h.phase > 1.0) h.phase -= 1.0;
        if (h.phase2 > 1.0) h.phase2 -= 1.0;
        h.age += 1.0f;
        if (h.age > maxAgeSeconds * rate)
            h.drum = -1;
        return out * h.level;
    }

    void WarDrums::process (juce::dsp::AudioBlock<float> block, const Settings& s, double bpm, double ppq) noexcept
    {
        const auto n = (int) block.getNumSamples();
        const auto channels = (int) block.getNumChannels();
        if (n == 0 || channels == 0)
            return;
        const auto beatsPerSample = juce::jmax (1.0, bpm) / 60.0 / sampleRate;
        const auto playing = ppq >= 0.0;
        const auto startBeat = playing ? ppq : ownBeats;
        const auto endBeat = startBeat + n * beatsPerSample;
        const auto target = ! s.on || s.amount < 0.001f ? 0.0f : juce::jlimit (0.0f, 1.0f, s.amount);
        if (resting && target <= 0.0f)
        {
            if (! playing)
                ownBeats = endBeat;
            return;   // untouched, bit for bit
        }
        if (resting)
        {
            resting = false;
            lastStep = (long long) std::floor (startBeat * 4.0);   // in on the next sixteenth
        }

        auto* left = block.getChannelPointer (0);
        auto* right = channels > 1 ? block.getChannelPointer (1) : nullptr;
        const auto rate = (float) sampleRate;
        const auto tiers = tiersAt (target);
        const auto baseHz = warDrumHz (s.tone);
        const auto levelGain = juce::Decibels::decibelsToGain (levelDb (s.level));
        const auto echoL = (int) std::round (echoLeftSeconds * rate), echoR = (int) std::round (echoRightSeconds * rate);
        const auto echoLowCoef = onePoleCoef (2500.0f, rate);
        const auto mask = echoSize - 1;
        std::array<float, numDrums> peak {};

        for (int i = 0; i < n; ++i)
        {
            const auto inL = left[i];
            const auto inR = right != nullptr ? right[i] : inL;
            powerIn += (0.5f * (inL * inL + inR * inR) - powerIn) * powerCoef;
            amountNow += (target - amountNow) * amountCoef;
            const auto near = nearness (amountNow);

            const auto beat = startBeat + i * beatsPerSample;
            const auto step = (long long) std::floor (beat * 4.0);
            if (step != lastStep)
            {
                lastStep = step;
                const auto st = (int) (step % numSteps);
                stepShown.store (st, std::memory_order_relaxed);
                // A hit takes the music's level when it's struck: none in silence.
                const auto music = powerIn < silence ? 0.0f : juce::jmin (maxGain, std::sqrt (powerIn) / drumRef) * levelGain;
                if (music > 0.0f && tiers > 0)
                    for (int d = 0; d < numDrums; ++d)
                        if (const auto tier = tierOf (s.pattern, d, st); tier > 0 && tier <= tiers)
                            strike (d, music * tierLevels[tier] * (0.12f + 0.88f * near * std::sqrt (near)), s);
            }

            auto busL = 0.0f, busR = 0.0f;
            for (auto& h : hits)
                if (h.drum >= 0)
                {
                    const auto d = h.drum;
                    const auto v = voice (h, baseHz);
                    peak[(size_t) d] = juce::jmax (peak[(size_t) d], std::abs (v));
                    busL += v * h.panL;
                    busR += v * h.panR;
                }

            // Far off the circle is muffled, and the jungle answers it.
            if ((i & 15) == 0)
                farCoef = onePoleCoef (distanceHz (near), rate);
            farA[0] += (busL - farA[0]) * farCoef;
            farB[0] += (farA[0] - farB[0]) * farCoef;
            farA[1] += (busR - farA[1]) * farCoef;
            farB[1] += (farA[1] - farB[1]) * farCoef;
            const auto send = s.space * (1.0f - 0.8f * near);
            const auto readL = echo[0][(size_t) ((echoWrite - echoL) & mask)];
            const auto readR = echo[1][(size_t) ((echoWrite - echoR) & mask)];
            echoLow[0] += (readR - echoLow[0]) * echoLowCoef;   // the sides cross as the jungle throws it back
            echoLow[1] += (readL - echoLow[1]) * echoLowCoef;
            echo[0][(size_t) echoWrite] = farB[0] * send + echoLow[0] * echoFeedback;
            echo[1][(size_t) echoWrite] = farB[1] * send + echoLow[1] * echoFeedback;
            echoWrite = (echoWrite + 1) & mask;
            echoEnergy += (0.5f * (readL * readL + readR * readR) - echoEnergy) * 0.001f;

            left[i] = inL + farB[0] + readL;
            if (right != nullptr)
                right[i] = inR + farB[1] + readR;
        }
        if (! playing)
            ownBeats = endBeat;
        for (int d = 0; d < numDrums; ++d)
            drumShown[(size_t) d].store (juce::jmin (1.0f, peak[(size_t) d] * 3.0f), std::memory_order_relaxed);
        nearShown.store (nearness (amountNow), std::memory_order_relaxed);

        // Back at rest once AMOUNT is 0 and the drums and the echo have died for 0.3 s.
        auto sounding = false;
        for (const auto& h : hits)
            sounding = sounding || (h.drum >= 0 && h.age < 1.5f * rate);
        if (target <= 0.0f && amountNow < 1.0e-4f && ! sounding && echoEnergy < 1.0e-12f
            && std::abs (farB[0]) + std::abs (farB[1]) < 1.0e-9f)
        {
            quietSamples += n;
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
