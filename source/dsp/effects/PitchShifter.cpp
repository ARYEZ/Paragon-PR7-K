#include "PitchShifter.h"

namespace effects
{
    namespace
    {
        // The read head jumps by about 25 ms at a time (long enough that the
        // joins are infrequent, short enough to keep the delay small),
        // searching 12.5 ms either side for the best-matching point (a full
        // cycle of the lowest guitar notes), then cross-fades over 8 ms.
        constexpr double jumpSeconds = 0.025, searchSeconds = 0.0125, fadeSeconds = 0.008;
        constexpr int maxRatio = 4;   // two octaves up
        // (1.80.0) How many coarse candidates are scored side by side.
        constexpr int spliceBatch = 16;
    }

    void PitchShifter::prepare (double sampleRate)
    {
        jumpSamples = (int) std::round (jumpSeconds * sampleRate);
        searchSamples = (int) std::round (searchSeconds * sampleRate);
        fadeSamples = (int) std::round (fadeSeconds * sampleRate);
        // Room for the head to run ahead while fading at the fastest speed,
        // plus the longest jump back.
        maxDelay = minDelay + (float) (fadeSamples * maxRatio + jumpSamples + searchSamples + 8);
        history.assign ((size_t) juce::nextPowerOfTwo ((int) maxDelay + fadeSamples * maxRatio + 16), 0.0f);
        // (1.80.0) The coarse search's candidates (at most searchSamples + 2 of them, every other delay) and the
        // samples each reads (at most (384 + 256) / 2), plus a batch of slack either side.
        spliceLine.assign ((size_t) (searchSamples + 2 + 320 + 2 * spliceBatch + 8), 0.0f);
        headLine.assign ((size_t) (320 + 8), 0.0f);
        historyMask = (int) history.size() - 1;
        reset();
    }

    void PitchShifter::reset() noexcept
    {
        std::fill (history.begin(), history.end(), 0.0f);
        writeIndex = 0;
        headDelay = fadingDelay = minDelay + (float) jumpSamples * 0.5f;
        fadeRemaining = 0;
    }

    float PitchShifter::readAt (float delay) const noexcept
    {
        // Cubic (Hermite) interpolation between the samples either side.
        const auto position = (float) writeIndex - delay;
        const auto whole = (int) std::floor (position);
        const auto t = position - (float) whole;
        const auto y0 = history[(size_t) ((whole - 1) & historyMask)], y1 = history[(size_t) (whole & historyMask)],
                   y2 = history[(size_t) ((whole + 1) & historyMask)], y3 = history[(size_t) ((whole + 2) & historyMask)];
        const auto c1 = 0.5f * (y2 - y0);
        const auto c2 = y0 - 2.5f * y1 + 2.0f * y2 - 0.5f * y3;
        const auto c3 = 0.5f * (y3 - y0) + 1.5f * (y1 - y2);
        return ((c3 * t + c2) * t + c1) * t + y1;
    }

    float PitchShifter::findSplice (float fromDelay, float direction, float ratioNow) const noexcept
    {
        // Where to jump to: about a jump's length away (`direction` +1 is
        // further back in time, -1 more recent), at the point where the
        // guitar's waveform best matches what the current head is about to
        // play. Both heads then play the same shape during the cross-fade,
        // so they reinforce rather than cancel, and the pitch stays clean.
        // Scores each candidate by normalised correlation, every other sample.
        // Only guitar that has already arrived can be compared: the stretch
        // just before the current head (what it has just played) and as much
        // ahead of it as has been recorded.
        const auto ahead = juce::jmin (384, juce::jmax (0, (int) fromDelay - 2), (int) ((float) fadeSamples * ratioNow) + 1);
        constexpr int behind = 256;
        const auto from = writeIndex - (int) std::round (fromDelay);
        // (PR7-K 1.20.0, for speed, the same choice bit for bit) Candidates are scored four at a time, side by
        // side: each one's two sums run over exactly the same samples in exactly the same order as before (so each
        // score is the same number), but the four don't wait on each other, where before each candidate's ~320
        // additions waited on one another before the next could start. The best is then chosen in the old order.
        constexpr int batch = 4;
        const auto scoreBatch = [&] (const int* candidates, int count, float* scores)
        {
            float product[batch] = {}, energy[batch], h[batch];
            int start[batch];
            for (int j = 0; j < batch; ++j)
            {
                energy[j] = 1.0e-9f;
                start[j] = writeIndex - candidates[j < count ? j : 0];
            }
            for (int m = -behind; m < ahead; m += 2)
            {
                const auto a = history[(size_t) ((from + m) & historyMask)];
                for (int j = 0; j < batch; ++j)
                    h[j] = history[(size_t) ((start[j] + m) & historyMask)];
                for (int j = 0; j < batch; ++j)
                {
                    product[j] += a * h[j];
                    energy[j] += h[j] * h[j];
                }
            }
            for (int j = 0; j < count; ++j)
                scores[j] = product[j] / std::sqrt (energy[j]);
        };

        const auto centre = fromDelay + direction * (float) jumpSamples;
        const auto lowest = juce::jmax ((int) minDelay + 1, (int) (centre - (float) searchSamples));
        const auto highest = juce::jmin ((int) maxDelay - 1, (int) (centre + (float) searchSamples));

        // Coarse search in steps of 2, then refine either side of the best.
        auto best = juce::jlimit (lowest, highest, (int) centre);
        auto bestScore = -1.0e30f;
        // (PR7-K 1.80.0, for speed, the same choice bit for bit) The coarse candidates are all two samples apart and
        // each reads every other sample, so every sample they read has the same parity: those samples are copied
        // once into a straight line (`spliceLine`, every other sample, the latest candidate's first), and the head's
        // stretch likewise (`headLine`). Then sixteen candidates' sums sit side by side in memory and the compiler
        // runs them in the processor's wide registers, where before each sample was fetched through the ring's
        // mask, four candidates at a time. Each candidate's two sums still add the same products in the same order
        // from the same starting values, so every score is the same number and the same splice is chosen.
        if (highest >= lowest)
        {
            const int count = (highest - lowest) / 2 + 1;          // candidates lowest, lowest + 2, ...
            const int reads = (ahead + behind + 1) / 2;            // m = -behind, -behind + 2, ... < ahead
            const auto latest = lowest + 2 * (count - 1);
            // spliceLine[k + slack] = history[base + 2 k]; candidate q (lowest + 2 q) reads it from k = count - 1 - q.
            const auto base = writeIndex - latest - behind;
            const int slack = spliceBatch;
            for (int k = 0; k < count - 1 + reads; ++k)
                spliceLine[(size_t) (k + slack)] = history[(size_t) ((base + 2 * k) & historyMask)];
            for (int i = 0; i < reads; ++i)
                headLine[(size_t) i] = history[(size_t) ((from - behind + 2 * i) & historyMask)];

            for (int first = 0; first < count; first += spliceBatch)
            {
                // Lane L holds candidate q = first + spliceBatch - 1 - L (lanes past the last candidate read
                // slack and are ignored), whose reads start at count - 1 - q.
                const auto* line = spliceLine.data() + slack + (count - first - spliceBatch);
                float product[spliceBatch] = {}, energy[spliceBatch];
                for (int L = 0; L < spliceBatch; ++L)
                    energy[L] = 1.0e-9f;
                for (int i = 0; i < reads; ++i)
                {
                    const auto a = headLine[(size_t) i];
                    const auto* h = line + i;
                    for (int L = 0; L < spliceBatch; ++L)
                    {
                        product[L] += a * h[L];
                        energy[L] += h[L] * h[L];
                    }
                }
                // In the old order: the earliest candidate first.
                for (int q = first; q < juce::jmin (count, first + spliceBatch); ++q)
                {
                    const int L = first + spliceBatch - 1 - q;
                    const auto score = product[L] / std::sqrt (energy[L]);
                    if (score > bestScore)
                    {
                        bestScore = score;
                        best = lowest + 2 * q;
                    }
                }
            }
        }
        {
            int candidates[2];
            float scores[2];
            int count = 0;
            for (const auto candidate : { best - 1, best + 1 })
                if (candidate >= lowest && candidate <= highest)
                    candidates[count++] = candidate;
            if (count > 0)
                scoreBatch (candidates, count, scores);
            for (int j = 0; j < count; ++j)
                if (scores[j] > bestScore)
                {
                    bestScore = scores[j];
                    best = candidates[j];
                }
        }

        // Keep the fraction, so the new head starts exactly in step.
        return (float) best + (fromDelay - std::floor (fromDelay));
    }

    float PitchShifter::processSample (float input, float ratio) noexcept
    {
        history[(size_t) writeIndex] = input;
        writeIndex = (writeIndex + 1) & historyMask;

        const auto step = ratio - 1.0f;   // how much the delay shrinks each sample
        headDelay -= step;
        if (fadeRemaining > 0)
            fadingDelay -= step;

        // Jump before the head (and the old head, still sounding while it
        // fades) runs out of room.
        if (fadeRemaining == 0)
        {
            const auto runway = (float) fadeSamples * std::abs (step) + 2.0f;
            if (step > 0.0f && headDelay < minDelay + runway)
            {
                fadingDelay = headDelay;
                headDelay = findSplice (headDelay, 1.0f, ratio);
                fadeRemaining = fadeSamples;
            }
            else if (step < 0.0f && headDelay > maxDelay - runway)
            {
                fadingDelay = headDelay;
                headDelay = findSplice (headDelay, -1.0f, ratio);
                fadeRemaining = fadeSamples;
            }
        }
        headDelay = juce::jlimit (minDelay, maxDelay, headDelay);

        auto output = readAt (headDelay);
        if (fadeRemaining > 0)
        {
            // Raised-cosine fade: equal gain, as the two heads are in step.
            const auto t = 1.0f - (float) fadeRemaining / (float) fadeSamples;
            const auto in = 0.5f - 0.5f * std::cos (juce::MathConstants<float>::pi * t);
            output = output * in + readAt (juce::jlimit (minDelay, maxDelay, fadingDelay)) * (1.0f - in);
            --fadeRemaining;
        }
        return output;
    }
}
