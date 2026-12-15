#include <cstring>
#include "dsp/synth/Sfz.h"

#include <algorithm>
#include <limits>
#include <map>
#include <set>

namespace synth::sfz
{
    // (1.22.0) A sample as the program names it, or, when no file is there, one whose name differs only in letter
    // case (Zampler's Alpha Juno programs ask for "...C1.WAV" where the files are "...C1.wav": the same file on
    // Windows and macOS, a missing one on Linux). Only looked for when the exact name isn't found.
    static juce::File findFile (const juce::File& folder, const juce::String& relative)
    {
        const auto exact = folder.getChildFile (relative);
        if (exact.existsAsFile())
            return exact;
        auto at = folder;
        const auto parts = juce::StringArray::fromTokens (relative, "/", "");
        for (int i = 0; i < parts.size(); ++i)
        {
            if (parts[i].isEmpty() || parts[i] == ".")
                continue;
            if (parts[i] == "..")
            {
                at = at.getParentDirectory();
                continue;
            }
            auto next = at.getChildFile (parts[i]);
            if (! next.exists())
            {
                for (const auto& entry : juce::RangedDirectoryIterator (at, false, "*", juce::File::findFilesAndDirectories))
                    if (entry.getFile().getFileName().equalsIgnoreCase (parts[i]))
                    {
                        next = entry.getFile();
                        break;
                    }
            }
            if (! next.exists())
                return exact;
            at = next;
        }
        return at.existsAsFile() ? at : exact;
    }

    namespace
    {
        using Opcodes = std::map<juce::String, juce::String>;

        // Ported from PR7-D 0.19.0's Instrument.cpp (noteNumber, preprocess, parse): c4 = 60, SFZ's middle C.
        int noteNumber (const juce::String& text)
        {
            const auto t = text.trim().toLowerCase();
            if (t.isEmpty())
                return -1;
            if (juce::CharacterFunctions::isDigit (t[0]) || t[0] == '-')
                return t.getIntValue();
            const juce::String letters ("c d ef g a b");
            const auto pos = letters.indexOfChar (t[0]);
            if (pos < 0 || t[0] == ' ')
                return -1;
            auto i = 1, semis = pos;
            if (i < t.length() && t[i] == '#') { ++semis; ++i; }
            else if (i < t.length() && t[i] == 'b') { --semis; ++i; }
            const auto octave = t.substring (i).getIntValue();
            return juce::jlimit (0, 127, (octave + 1) * 12 + semis);
        }

        // The file's text, comments out, #include read in (up to 8 deep), #define put in.
        juce::String preprocess (const juce::File& file, std::map<juce::String, juce::String>& defines, int depth,
                                 juce::StringArray& problems, juce::File root = {})
        {
            if (root == juce::File())
                root = file.getParentDirectory();
            if (depth > 8 || ! file.existsAsFile())
            {
                problems.add ("missing: " + file.getFullPathName());
                return {};
            }
            // (0.89.2) Comments stripped in one pass over the bytes ('/', '*' and '\n' are single bytes in UTF-8):
            // indexing a juce::String by position walks it from the start each time, which made this quadratic in
            // the file's length (Karoryfer's programs, with large mapping files, took over a minute to load).
            const auto bytes = file.loadFileAsString().toStdString();
            std::string stripped;
            stripped.reserve (bytes.size());
            for (size_t i = 0; i < bytes.size();)
            {
                if (bytes[i] == '/' && i + 1 < bytes.size() && bytes[i + 1] == '*')
                {
                    const auto end = bytes.find ("*/", i + 2);
                    i = end == std::string::npos ? bytes.size() : end + 2;
                }
                else if (bytes[i] == '/' && i + 1 < bytes.size() && bytes[i + 1] == '/')
                {
                    while (i < bytes.size() && bytes[i] != '\n')
                        ++i;
                }
                else
                    stripped += bytes[i++];
            }
            const auto out = juce::String::fromUTF8 (stripped.data(), (int) stripped.size());
            // The defines put into a line: longest names first, so $KIT2 isn't read as $KIT then 2 (sorted again only
            // when a #define changes them).
            std::vector<std::pair<juce::String, juce::String>> sorted;
            auto sortedFor = (size_t) -1;
            const auto expand = [&defines, &sorted, &sortedFor] (juce::String line)
            {
                if (defines.empty() || ! line.containsChar ('$'))
                    return line;
                if (sortedFor != defines.size() || sorted.empty())
                {
                    sorted.assign (defines.begin(), defines.end());
                    std::sort (sorted.begin(), sorted.end(), [] (const auto& a, const auto& b) { return a.first.length() > b.first.length(); });
                    sortedFor = defines.size();
                }
                for (const auto& [k, v] : sorted)
                    if (line.contains (k))
                        line = line.replace (k, v);
                return line;
            };
            juce::String result;
            for (auto line : juce::StringArray::fromLines (out))
            {
                const auto trimmed = line.trim();
                if (trimmed.startsWith ("#define"))
                {
                    const auto rest = trimmed.substring (7).trim();
                    defines[rest.upToFirstOccurrenceOf (" ", false, false).trim()]
                        = rest.fromFirstOccurrenceOf (" ", false, false).trim();
                    sorted.clear();
                    continue;
                }
                if (trimmed.startsWith ("#include"))
                {
                    // 0.76.0: the name's defines put in too ("$DIR/$DYN.txt": SSO's grand piano includes its velocity
                    // layers so, and loaded nothing before).
                    const auto name = expand (trimmed.fromFirstOccurrenceOf ("\"", false, false).upToLastOccurrenceOf ("\"", false, false));
                    // (0.82.2) An include is found from the main file's folder, as sfizz and ARIA read it (Big Rusty
                    // Drums' mappings include their own files so, and the kit loaded nothing); else from the including
                    // file's own folder, where PR7-K looked before.
                    const auto relative = name.replaceCharacter ('\\', '/');
                    auto included = root.getChildFile (relative);
                    if (! included.existsAsFile())
                        included = file.getParentDirectory().getChildFile (relative);
                    result << preprocess (included, defines, depth + 1, problems, root) << "\n";
                    continue;
                }
                line = expand (line);
                result << line << "\n";
            }
            return result;
        }

        // The headers and their opcodes, each region with everything it inherits.
        // (0.82.2) A <curve>'s points: v000 to v127, straight between those given.
        using Curves = std::map<int, std::map<int, float>>;

        std::vector<Opcodes> parse (const juce::String& text, juce::String& defaultPath, Opcodes* controlOut = nullptr,
                                    Curves* curvesOut = nullptr)
        {
            std::vector<Opcodes> regions;
            Opcodes control, global, master, group, current;
            juce::String header;
            const auto flush = [&]
            {
                if (header == "curve" && curvesOut != nullptr)
                {
                    if (const auto it = current.find ("curve_index"); it != current.end())
                    {
                        auto& points = (*curvesOut)[it->second.getIntValue()];
                        points.clear();
                        for (const auto& [k, v] : current)
                            if (k.length() > 1 && k[0] == 'v' && k.substring (1).containsOnly ("0123456789"))
                                points[juce::jlimit (0, 127, k.substring (1).getIntValue())] = v.getFloatValue();
                    }
                }
                else if (header == "region")
                {
                    Opcodes r;
                    for (const auto* level : { &global, &master, &group, &current })
                        for (const auto& [k, v] : *level)
                            r[k] = v;
                    // (1.78.0) DEFAULT_PATH as it stands at this region: a file can change it between its groups (VSCO 2's
                    // keyswitch files put each playing style's samples in a folder of their own); the last one alone sent
                    // every sample to the last style's folder.
                    if (const auto it = control.find ("default_path"); it != control.end())
                        r[" default_path"] = it->second;
                    regions.push_back (std::move (r));
                }
                else if (header == "control")
                    for (const auto& [k, v] : current)   // (each included file has its own: keep them all)
                        control[k] = v;
                else if (header == "global")
                    global = current;
                else if (header == "master")
                    master = current;
                else if (header == "group")
                    group = current;
                current.clear();
            };
            for (const auto& line : juce::StringArray::fromLines (text))
            {
                int i = 0;
                const auto n = line.length();
                while (i < n)
                {
                    while (i < n && juce::CharacterFunctions::isWhitespace (line[i]))
                        ++i;
                    if (i >= n)
                        break;
                    if (line[i] == '<')
                    {
                        const auto end = line.indexOfChar (i, '>');
                        if (end < 0)
                            break;
                        flush();
                        header = line.substring (i + 1, end).trim().toLowerCase();
                        if (header == "master")
                            group.clear();
                        if (header == "global")
                            master.clear(), group.clear();
                        i = end + 1;
                        continue;
                    }
                    const auto eq = line.indexOfChar (i, '=');
                    if (eq < 0)
                        break;
                    const auto key = line.substring (i, eq).trim().toLowerCase();
                    // The value: to the next "name=" or '<' on the line (a sample's path may have spaces).
                    const auto j = eq + 1;
                    auto valueEnd = n;
                    for (auto k = j; k < n; ++k)
                    {
                        if (line[k] == '<')
                        {
                            valueEnd = k;
                            break;
                        }
                        if (line[k] == '=')
                        {
                            auto back = k - 1;
                            while (back > j && ! juce::CharacterFunctions::isWhitespace (line[back]))
                                --back;
                            valueEnd = back;
                            break;
                        }
                    }
                    current[key] = line.substring (j, valueEnd).trim();
                    i = juce::jmax (valueEnd, j);
                }
            }
            flush();
            defaultPath = control.count ("default_path") ? control["default_path"] : juce::String();
            if (controlOut != nullptr)
                *controlOut = control;
            return regions;
        }

        juce::String get (const Opcodes& op, const juce::String& key, const juce::String& otherwise = {})
        {
            const auto it = op.find (key);
            return it != op.end() ? it->second : otherwise;
        }
        bool has (const Opcodes& op, const juce::String& key) { return op.find (key) != op.end(); }
        float number (const Opcodes& op, const juce::String& key, float otherwise)
        {
            const auto it = op.find (key);
            return it != op.end() ? it->second.getFloatValue() : otherwise;
        }

        // Opcodes worth telling the user we don't play (their sound is shaped by the synth's own sections instead).
        const char* const leftOut[] = { "ampeg_attack", "ampeg_decay", "ampeg_sustain", "off_by", "group", "amplfo_depth" };

        // A sample read whole into memory (a looped one: its loop must be there to go back to).
        void readWhole (Sample& s, juce::AudioFormatManager& formats)
        {
            std::unique_ptr<juce::AudioFormatReader> reader (formats.createReaderFor (s.file));
            if (reader == nullptr || s.length > (juce::int64) std::numeric_limits<int>::max())
                return;
            const auto frames = (int) s.length;
            const auto channels = juce::jlimit (1, 2, (int) reader->numChannels);
            juce::AudioBuffer<float> buffer (channels, frames);
            reader->read (&buffer, 0, frames, 0, true, channels > 1);
            for (int c = 0; c < 2; ++c)
            {
                const auto* from = buffer.getReadPointer (juce::jmin (c, channels - 1));
                s.head[c].assign (from, from + frames);
            }
            s.headFrames = frames;
            s.stream.reset();
        }
    }

    int Instrument::select (int key, int velocity127, bool release, int seqCount, float chance, int pedal,
                            const Region** out, int capacity, int switchKey) const noexcept
    {
        int n = 0;
        for (const auto& r : regions)
        {
            if (n >= capacity)
                break;
            if (r.pedalTrigger || r.release != release || ! r.plays (key, velocity127) || pedal < r.loPedal || pedal > r.hiPedal)
                continue;
            if (r.crossfade (velocity127) <= 0.0f)   // faded out at this velocity (0.73.0)
                continue;
            if (r.switchKey >= 0 && (switchKey < r.switchKey || switchKey > r.switchKeyHi))   // another key switch's (0.75.0; a range 0.84.0)
                continue;
            if (r.seqLength > 1 && (seqCount % r.seqLength) + 1 != r.seqPosition)
                continue;
            if (chance < r.loRand || chance >= r.hiRand)   // chance is under 1, so HIRAND 1 always passes
                continue;
            out[n++] = &r;
        }
        return n;
    }

    float Region::pitchCents (float seconds, float releasedAt) const noexcept
    {
        auto cents = 0.0f;
        const auto released = releasedAt >= 0.0f;
        for (const auto& env : pitchEnvelopes)
        {
            const auto& points = env.points;
            if (points.empty())
                continue;
            // Where the envelope is: held at its sustain point until the key lets go, then on from there.
            auto t = seconds;
            if (env.sustain >= 0 && env.sustain < (int) points.size())
            {
                auto sustainAt = 0.0f;
                for (int k = 0; k <= env.sustain; ++k)
                    sustainAt += points[(size_t) k].seconds;
                if (! released)
                    t = juce::jmin (t, sustainAt);
                else if (releasedAt >= sustainAt)
                    t = sustainAt + (seconds - releasedAt);
            }
            auto level = points.back().level;
            auto start = 0.0f;
            for (size_t k = 0; k < points.size(); ++k)
            {
                const auto& p = points[k];
                const auto end = start + p.seconds;
                if (t < end)
                {
                    if (k == 0)
                        level = p.level;
                    else
                    {
                        auto x = (t - start) / p.seconds;   // p.seconds > 0 here (t lies inside the segment)
                        x = p.shape == Shape::squared ? x * x : p.shape == Shape::root ? std::sqrt (x) : x;
                        level = points[k - 1].level + (p.level - points[k - 1].level) * x;
                    }
                    break;
                }
                start = end;
            }
            cents += level * env.cents;
        }
        if (lfoCents != 0.0f && seconds > lfoDelay)
        {
            const auto t = seconds - lfoDelay;
            const auto fade = lfoFade > 0.0f ? juce::jmin (1.0f, t / lfoFade) : 1.0f;
            cents += lfoCents * fade * std::sin (juce::MathConstants<float>::twoPi * lfoHz * t);
        }
        if (egCents != 0.0f)
        {
            // DELAY, ATTACK from START to the top, HOLD, DECAY to SUSTAIN; after release, to nothing over RELEASE.
            const auto levelAt = [this] (float t)
            {
                if (t < egDelay)
                    return egStart;
                t -= egDelay;
                if (t < egAttack)
                    return egStart + (1.0f - egStart) * t / egAttack;
                t -= egAttack;
                if (t < egHold)
                    return 1.0f;
                t -= egHold;
                if (t < egDecay)
                    return 1.0f + (egSustain - 1.0f) * t / egDecay;
                return egSustain;
            };
            auto level = levelAt (released ? releasedAt : seconds);
            if (released)
                level *= egRelease > 0.0f ? juce::jmax (0.0f, 1.0f - (seconds - releasedAt) / egRelease) : 0.0f;
            cents += egCents * level;
        }
        return cents;
    }

    int Instrument::selectPedal (int pedal, float chance, const Region** out, int capacity) const noexcept
    {
        int n = 0;
        for (const auto& r : regions)
            if (n < capacity && r.pedalTrigger && pedal >= r.onLo && pedal <= r.onHi && chance >= r.loRand && chance < r.hiRand)
                out[n++] = &r;
        return n;
    }

    HoldLoop findHold (const float* left, const float* right, juce::int64 frames, double sampleRate, juce::int64 from)
    {
        HoldLoop loop;
        from = juce::jlimit<juce::int64> (0, juce::jmax<juce::int64> (0, frames - 1), from);
        if (frames - from < (juce::int64) (1.2 * sampleRate) || frames > (juce::int64) std::numeric_limits<int>::max())
            return loop;
        const auto at = [&] (juce::int64 i) { return 0.5f * (left[i] + right[i]); };
        // The level every 10 ms.
        const auto hop = juce::jmax<juce::int64> (1, (juce::int64) (0.01 * sampleRate));
        std::vector<float> level;
        for (auto i = from; i + hop <= frames; i += hop)
        {
            double sum = 0.0;
            for (auto j = i; j < i + hop; ++j)
                sum += (double) at (j) * at (j);
            level.push_back ((float) std::sqrt (sum / (double) hop));
        }
        const auto hops = (int) level.size();
        if (hops < 20)
            return loop;
        // Smoothed over 150 ms: a section of singers a few cents apart beats, its level dipping for a moment.
        std::vector<float> smooth ((size_t) hops, 0.0f);
        {
            double sum = 0.0;
            for (int k = 0; k < hops; ++k)
            {
                sum += level[(size_t) k];
                if (k >= 15)
                    sum -= level[(size_t) (k - 15)];
                smooth[(size_t) juce::jmax (0, k - 7)] = (float) (sum / juce::jmin (k + 1, 15));
            }
            for (int k = juce::jmax (0, hops - 7); k < hops; ++k)
                smooth[(size_t) k] = level[(size_t) k];
        }
        const auto peak = *std::max_element (smooth.begin(), smooth.end());
        if (peak < 1.0e-5f)
            return loop;
        // After the attack: where it first reaches half its loudest, and 0.3 s more.
        int first = 0;
        while (first < hops && smooth[(size_t) first] < 0.5f * peak)
            ++first;
        first += 30;
        if (first >= hops - 10)
            return loop;
        std::vector<float> rest (smooth.begin() + first, smooth.end());
        std::nth_element (rest.begin(), rest.begin() + (std::ptrdiff_t) (rest.size() / 2), rest.end());
        const auto middle = rest[rest.size() / 2];
        // The steady part: from there to the last moment at half the middle or more (where the recording fades),
        // nearly all of it (90%) within 0.4 to 2.5 times the middle.
        int last = hops - 1;
        while (last > first && smooth[(size_t) last] < 0.5f * middle)
            --last;
        if (last - first < 80)
            return loop;
        int inside = 0;
        for (int k = first; k <= last; ++k)
            inside += smooth[(size_t) k] >= 0.4f * middle && smooth[(size_t) k] <= 2.5f * middle ? 1 : 0;
        if (inside < (int) (0.9 * (last - first + 1)))
            return loop;
        // Dying away (a struck note): its last quarter 9 dB under its first.
        const auto quarter = (last - first) / 4;
        double early = 0.0, late = 0.0;
        for (int k = 0; k < quarter; ++k)
        {
            early += smooth[(size_t) (first + k)];
            late += smooth[(size_t) (last - k)];
        }
        if (late < 0.355 * early)
            return loop;
        // The loop: from a fifth of the way in to near the end, 0.4 s to 3 s long.
        const auto toFrame = [&] (double h) { return from + (juce::int64) (h * (double) hop); };
        auto start = toFrame (first + 0.2 * (last - first));
        auto target = toFrame (last - 0.1 * (last - first));
        target = juce::jlimit (start + (juce::int64) (0.4 * sampleRate), start + (juce::int64) (3.0 * sampleRate), target);
        const auto window = (juce::int64) juce::jmax (256.0, 0.012 * sampleRate);
        const auto reach = juce::jmin ((juce::int64) (0.05 * sampleRate), (target - start) / 4);
        if (target + reach + window >= frames || start < window)
            return loop;
        // The end moved to where the frames after it line up best with those after the start (normalised
        // correlation of `window` frames either side, every 2 frames, then each frame near the best).
        const auto alike = [&] (juce::int64 next) -> float
        {
            double xy = 0.0, xx = 0.0, yy = 0.0;
            for (juce::int64 j = -window; j < window; j += 2)
            {
                const auto x = at (start + j), y = at (next + j);
                xy += x * y;
                xx += x * x;
                yy += y * y;
            }
            return xx > 0.0 && yy > 0.0 ? (float) (xy / std::sqrt (xx * yy)) : 0.0f;
        };
        auto best = target;
        auto bestMatch = -2.0f;
        for (auto next = target - reach; next <= target + reach; next += 2)
            if (const auto m = alike (next); m > bestMatch)
            {
                bestMatch = m;
                best = next;
            }
        for (auto next = best - 2; next <= best + 2; ++next)
            if (next != best)
                if (const auto m = alike (next); m > bestMatch)
                {
                    bestMatch = m;
                    best = next;
                }
        loop.start = start;
        loop.end = best - 1;   // the frame after END is START's place
        loop.crossfade = (int) juce::jmin ((juce::int64) (0.3 * sampleRate), (loop.end - loop.start) / 3, loop.start - from);
        loop.match = bestMatch;
        loop.found = loop.crossfade > 16;
        return loop;
    }

    // (1.12.0) A WAV's loop (its smpl chunk's first) where JUCE finds none: 25 of Zampler's Starwave patches write the
    // smpl chunk straight after an odd-sized data chunk without the pad byte RIFF asks for, so a reader stepping over
    // the pad lands a byte late and never sees it. Here each step tries the padded place, then the unpadded one.
    void wavLoopUnpadded (const juce::File& file, juce::int64& loopStart, juce::int64& loopEnd)
    {
        juce::FileInputStream in (file);
        if (! in.openedOk() || in.getTotalLength() < 12)
            return;
        char riff[12];
        if (in.read (riff, 12) != 12 || std::memcmp (riff, "RIFF", 4) != 0 || std::memcmp (riff + 8, "WAVE", 4) != 0)
            return;
        const auto total = in.getTotalLength();
        const auto idAt = [&in, total] (juce::int64 at, char* id) -> bool
        {
            if (at + 8 > total || ! in.setPosition (at) || in.read (id, 4) != 4)
                return false;
            for (int k = 0; k < 4; ++k)
                if (id[k] < 32 || id[k] > 126)
                    return false;
            return true;
        };
        juce::int64 at = 12;
        for (int chunks = 0; chunks < 64; ++chunks)
        {
            char id[4];
            if (! idAt (at, id))
                return;
            const auto size = (juce::int64) (juce::uint32) in.readInt();
            if (std::memcmp (id, "smpl", 4) == 0)
            {
                if (size < 36 + 24 || ! in.setPosition (at + 8 + 28) || in.readInt() <= 0 || ! in.setPosition (at + 8 + 36 + 8))
                    return;
                const auto start = (juce::int64) (juce::uint32) in.readInt();
                const auto end = (juce::int64) (juce::uint32) in.readInt();
                if (end > start)
                {
                    loopStart = start;
                    loopEnd = end;
                }
                return;
            }
            const auto unpadded = at + 8 + size;
            const auto padded = unpadded + (size & 1);
            // Which is the next chunk: a known name first (a byte off can still read as printable letters).
            const auto known = [&idAt] (juce::int64 where)
            {
                char next[4];
                if (! idAt (where, next))
                    return false;
                for (const auto* name : { "smpl", "LIST", "cue ", "fact", "data", "fmt ", "bext", "inst", "acid", "id3 ", "ID3 ", "JUNK", "PAD ", "junk" })
                    if (std::memcmp (next, name, 4) == 0)
                        return true;
                return false;
            };
            char next[4];
            at = known (padded) ? padded : known (unpadded) ? unpadded : idAt (padded, next) ? padded : unpadded;
        }
    }

    void applyHold (float* left, float* right, const HoldLoop& loop)
    {
        if (! loop.found)
            return;
        const auto c = loop.crossfade;
        const auto tail = loop.end + 1 - c, lead = loop.start - c;
        // How alike the two stretches are: straight-line fades keep the power of identical sound, and lose 3 dB in
        // the middle of unrelated sound; the gains are scaled for the measured likeness so the level stays.
        double xy = 0.0, xx = 0.0, yy = 0.0;
        for (int i = 0; i < c; ++i)
            for (auto* ch : { left, right })
            {
                const auto x = ch[tail + i], y = ch[lead + i];
                xy += x * y;
                xx += x * x;
                yy += y * y;
            }
        const auto r = xx > 0.0 && yy > 0.0 ? juce::jlimit (-1.0, 1.0, xy / std::sqrt (xx * yy)) : 0.0;
        for (int i = 0; i < c; ++i)
        {
            const auto w = ((double) i + 0.5) / (double) c;
            const auto a = 1.0 - w, b = w;
            const auto norm = std::sqrt (juce::jmax (0.25, a * a + b * b + 2.0 * r * a * b));
            for (auto* ch : { left, right })
                if (ch != nullptr)
                    ch[tail + i] = (float) ((a * ch[tail + i] + b * ch[lead + i]) / norm);
        }
    }

    std::shared_ptr<const Instrument> load (const juce::File& sfzFile, std::function<void (float)> progress,
                                            const std::atomic<bool>* cancel, bool hold)
    {
        auto inst = std::make_shared<Instrument>();
        inst->file = sfzFile;
        inst->name = sfzFile.getFileNameWithoutExtension();

        std::map<juce::String, juce::String> defines;
        // (0.84.0) A Sforzando bank file (*.bank.xml) beside the program or a folder up can define names the program
        // uses ("<Define name="$sample_dir" value="../Samples"/>": Karoryfer's Shinyguitar names its samples so).
        for (const auto& folder : { sfzFile.getParentDirectory(), sfzFile.getParentDirectory().getParentDirectory() })
            for (const auto& bank : folder.findChildFiles (juce::File::findFiles, false, "*.bank.xml"))
            {
                // Read as text: these files hold two top-level elements (a signature key and the bank), not one.
                auto text = bank.loadFileAsString();
                for (auto at = text.indexOfIgnoreCase ("<Define"); at >= 0; at = text.indexOfIgnoreCase (at + 1, "<Define"))
                {
                    const auto tag = text.substring (at, text.indexOfChar (at, '>') + 1);
                    const auto attribute = [&tag] (const char* key)
                    {
                        const auto from = tag.indexOf (juce::String (key) + "=\"");
                        return from < 0 ? juce::String() : tag.substring (from + (int) std::strlen (key) + 2).upToFirstOccurrenceOf ("\"", false, false);
                    };
                    if (const auto name = attribute ("name"); name.startsWithChar ('$') && ! defines.count (name))
                        defines[name] = attribute ("value");
                }
            }
        juce::String defaultPath;
        Opcodes control;
        Curves curves;
        const auto opcodes = parse (preprocess (sfzFile, defines, 0, inst->problems), defaultPath, &control, &curves);
        // A controller's place through a curve (0.82.2): the file's own (<curve>), else the standard ones (0: 0 to 1,
        // 1: -1 to 1, 2: 1 to 0, 3: 1 to -1, 4: squared, 5: square root, 6: square root falling); 0 when none is named.
        const auto throughCurve = [&curves] (int index, int cc127) -> float
        {
            const auto x = (float) juce::jlimit (0, 127, cc127) / 127.0f;
            if (const auto it = curves.find (index); it != curves.end() && ! it->second.empty())
            {
                const auto& points = it->second;
                const auto above = points.lower_bound (cc127);
                if (above == points.end())
                    return std::prev (above)->second;
                if (above->first == cc127 || above == points.begin())
                    return above->second;
                const auto below = std::prev (above);
                const auto t = (float) (cc127 - below->first) / (float) (above->first - below->first);
                return below->second + t * (above->second - below->second);
            }
            switch (index)
            {
                case 1:  return 2.0f * x - 1.0f;
                case 2:  return 1.0f - x;
                case 3:  return 1.0f - 2.0f * x;
                case 4:  return x * x;
                case 5:  return std::sqrt (x);
                case 6:  return std::sqrt (1.0f - x);
                default: return x;
            }
        };
        if (const auto it = control.find ("set_cc1"); it != control.end())
            inst->setCc1 = juce::jlimit (0, 127, it->second.getIntValue());
        else if (const auto hd = control.find ("set_hdcc1"); hd != control.end())
            inst->setCc1 = juce::jlimit (0, 127, juce::roundToInt (hd->second.getFloatValue() * 127.0f));
        // Every other controller's starting value (0.82.0): SET_CCn, 0 where not given. Only the mod wheel and the pedal
        // move live; the rest stay where the file sets them, and the regions are chosen and levelled by those values.
        // 1.64.0: SET_HDCCn too, the same in high resolution (0 to 1): the orchestra's grand piano sets its PAN controller
        // to 0.5, the middle, so; read as 0 it went hard left through its curve (most of the piano in the left speaker).
        // Kept in 0-127 like the rest: 0.5 lands on 64, a hair (under 1%) right of the exact middle.
        std::array<int, 128> ccStart {};
        for (const auto& [name, value] : control)
        {
            if (name.startsWith ("set_cc"))
            {
                if (const auto cc = name.fromFirstOccurrenceOf ("set_cc", false, false).getIntValue(); cc >= 0 && cc < 128)
                    ccStart[(size_t) cc] = juce::jlimit (0, 127, value.getIntValue());
            }
            else if (name.startsWith ("set_hdcc"))
            {
                if (const auto cc = name.fromFirstOccurrenceOf ("set_hdcc", false, false).getIntValue(); cc >= 0 && cc < 128)
                    ccStart[(size_t) cc] = juce::jlimit (0, 127, juce::roundToInt (value.getFloatValue() * 127.0f));
            }
        }
        const auto folder = sfzFile.getParentDirectory();

        juce::AudioFormatManager formats;
        formats.registerBasicFormats();
        std::map<juce::String, int> sampleIndex;            // path -> index, -1 if it didn't load
        std::set<juce::String> leftOutSeen;

        for (size_t k = 0; k < opcodes.size(); ++k)
        {
            if (cancel != nullptr && cancel->load())
                return nullptr;
            if (progress)
                progress ((float) k / (float) juce::jmax<size_t> (1, opcodes.size()));
            const auto& op = opcodes[k];
            const auto samplePath = get (op, "sample");
            if (samplePath.isEmpty() || samplePath.startsWithChar ('*'))   // "*sine" and the like: generated, not read
                continue;
            // TRIGGER=LEGATO (0.83.0): a note slurred from another is played as any note here, so these layers (the
            // same recordings started later) would double it: left out. TRIGGER=FIRST plays as an ordinary note.
            if (get (op, "trigger").trim().toLowerCase() == "legato")
            {
                if (leftOutSeen.insert ("trigger=legato").second)
                    inst->problems.add ("not played: trigger=legato (slurred notes play their ordinary layers)");
                continue;
            }
            // LOCCn / HICCn for controllers other than the wheel and the pedal (0.82.0): a region outside the range at
            // the controller's starting value never plays (a mixer's channel turned off, another articulation): left out
            // before its sample is read.
            {
                auto outOfRange = false;
                for (const auto& [name, value] : op)
                {
                    const auto low = name.startsWith ("locc"), high = name.startsWith ("hicc");
                    if (! low && ! high)
                        continue;
                    const auto cc = name.substring (4).getIntValue();
                    if (cc == 1 || cc == 64 || cc < 0 || cc > 127 || ! name.substring (4).containsOnly ("0123456789"))
                        continue;
                    const auto limit = value.getIntValue();
                    outOfRange = outOfRange || (low ? ccStart[(size_t) cc] < limit : ccStart[(size_t) cc] > limit);
                }
                if (outOfRange)
                    continue;
            }
            for (const auto* name : leftOut)
                if (has (op, name) && leftOutSeen.insert (name).second)
                    inst->problems.add ("not played: " + juce::String (name));

            // LOOP_MODE (0.73.0): what the region asks for; without it, the file's own loop if it has one.
            const auto loopMode = get (op, "loop_mode", get (op, "loopmode")).trim().toLowerCase();
            const auto relative = (get (op, " default_path", defaultPath) + samplePath).replaceCharacter ('\\', '/');
            const auto file = findFile (folder, relative);
            const auto path = file.getFullPathName();
            int index = -1;
            if (const auto it = sampleIndex.find (path); it != sampleIndex.end())
                index = it->second;
            else
            {
                std::unique_ptr<juce::AudioFormatReader> reader (formats.createReaderFor (file));
                if (reader != nullptr && reader->lengthInSamples > 0)
                {
                    auto s = std::make_unique<Sample>();
                    s->file = file;
                    s->sampleRate = reader->sampleRate > 0 ? reader->sampleRate : 48000.0;
                    s->length = reader->lengthInSamples;
                    s->headFrames = (int) juce::jmin<juce::int64> (s->length, (juce::int64) std::ceil (headSeconds * s->sampleRate));
                    if (reader->metadataValues.getValue ("NumSampleLoops", "0").getIntValue() > 0)
                    {
                        s->fileLoopStart = reader->metadataValues.getValue ("Loop0Start", "-1").getLargeIntValue();
                        s->fileLoopEnd = reader->metadataValues.getValue ("Loop0End", "-1").getLargeIntValue();
                    }
                    else if (file.hasFileExtension ("wav"))
                        wavLoopUnpadded (file, s->fileLoopStart, s->fileLoopEnd);   // (1.12.0) Starwave's
                    const auto channels = juce::jlimit (1, 2, (int) reader->numChannels);
                    juce::AudioBuffer<float> buffer (channels, s->headFrames);
                    reader->read (&buffer, 0, s->headFrames, 0, true, channels > 1);
                    for (int c = 0; c < 2; ++c)
                    {
                        const auto* from = buffer.getReadPointer (juce::jmin (c, channels - 1));
                        s->head[c].assign (from, from + s->headFrames);
                    }
                    if (s->length > s->headFrames)
                    {
                        s->stream = std::make_unique<StreamSource>();
                        s->stream->file = file;
                        s->stream->sampleRate = s->sampleRate;
                        s->stream->length = s->length;
                        s->stream->headFrames = s->headFrames;
                        s->stream->numChannels = channels;
                        inst->streamed = true;
                    }
                    index = (int) inst->samples.size();
                    inst->samples.push_back (std::move (s));
                }
                else
                {
                    inst->problems.add ("couldn't read: " + relative);
                    ++inst->unreadable;
                }
                sampleIndex[path] = index;
            }
            if (index < 0)
                continue;

            Region r;
            r.sample = index;
            {
                auto& sample = *inst->samples[(size_t) index];
                const auto fileLoops = sample.fileLoopStart >= 0 && sample.fileLoopEnd > sample.fileLoopStart;
                if (loopMode == "loop_continuous" || loopMode == "loop_sustain" || (loopMode.isEmpty() && fileLoops))
                {
                    r.loop = loopMode == "loop_sustain" ? Region::Loop::sustain : Region::Loop::continuous;
                    r.loopStart = has (op, "loop_start") ? get (op, "loop_start").getLargeIntValue()
                                : has (op, "loopstart") ? get (op, "loopstart").getLargeIntValue()
                                : fileLoops ? sample.fileLoopStart : 0;
                    r.loopEnd = has (op, "loop_end") ? get (op, "loop_end").getLargeIntValue()
                              : has (op, "loopend") ? get (op, "loopend").getLargeIntValue()
                              : fileLoops ? sample.fileLoopEnd : sample.length - 1;
                    r.loopStart = juce::jlimit<juce::int64> (0, juce::jmax<juce::int64> (0, sample.length - 1), r.loopStart);
                    r.loopEnd = juce::jlimit<juce::int64> (0, juce::jmax<juce::int64> (0, sample.length - 1), r.loopEnd);
                    if (r.loops() && sample.headFrames < sample.length)
                    {
                        readWhole (sample, formats);
                        if (sample.headFrames < sample.length)
                            r.loop = Region::Loop::none;   // (too long to hold: plays through)
                    }
                }
            }
            r.oneShot = loopMode == "one_shot";   // (1.54.0)
            r.xfinLo = juce::jlimit (0, 127, get (op, "xfin_lovel", "0").getIntValue());
            r.xfinHi = juce::jlimit (0, 127, get (op, "xfin_hivel", "0").getIntValue());
            r.xfoutLo = juce::jlimit (0, 127, get (op, "xfout_lovel", "127").getIntValue());
            r.xfoutHi = juce::jlimit (0, 127, get (op, "xfout_hivel", "127").getIntValue());
            r.xfPower = get (op, "xf_velcurve", "power").trim().toLowerCase() != "gain";
            // THE MOD WHEEL (0.75.0).
            r.ccInLo = juce::jlimit (0, 127, get (op, "xfin_locc1", "0").getIntValue());
            r.ccInHi = juce::jlimit (0, 127, get (op, "xfin_hicc1", "0").getIntValue());
            r.ccOutLo = juce::jlimit (0, 127, get (op, "xfout_locc1", "127").getIntValue());
            r.ccOutHi = juce::jlimit (0, 127, get (op, "xfout_hicc1", "127").getIntValue());
            r.ccPower = get (op, "xf_cccurve", "power").trim().toLowerCase() != "gain";
            r.gainCcDb = number (op, "gain_cc1", 0.0f);
            // FILTER (0.75.0): only where a CUTOFF is given (SFZ: no cutoff, no filter).
            if (has (op, "cutoff"))
            {
                const auto type = get (op, "fil_type", "lpf_2p").trim().toLowerCase();
                using F = Region::Filter;
                r.filter = type == "lpf_1p" ? F::lowpass1 : type == "hpf_1p" ? F::highpass1
                         : type == "hpf_2p" ? F::highpass2 : F::lowpass2;
                if (type != "lpf_1p" && type != "lpf_2p" && type != "hpf_1p" && type != "hpf_2p" && leftOutSeen.insert ("fil_type").second)
                    inst->problems.add ("filter type " + type + " played as lpf_2p");
                r.cutoff = juce::jmax (1.0f, number (op, "cutoff", 20000.0f));
                r.cutoffCcCents = number (op, "cutoff_cc1", number (op, "cutoff_oncc1", 0.0f));
                // (0.83.0) Other controllers' CUTOFF_CCn / _ONCCn at their starting values (cents at 127, through
                // FIL_CURVECCn... read as CUTOFF_CURVECCn): Squidpipes opens its 250 Hz filter to 6 kHz on CC120 so.
                for (const auto& [name, value] : op)
                {
                    const auto prefix = name.startsWith ("cutoff_oncc") ? juce::String ("cutoff_oncc")
                                      : name.startsWith ("cutoff_cc") ? juce::String ("cutoff_cc") : juce::String();
                    if (prefix.isEmpty())
                        continue;
                    const auto digits = name.substring (prefix.length());
                    const auto cc = digits.containsOnly ("0123456789") && digits.isNotEmpty() ? digits.getIntValue() : -1;
                    if (cc <= 1 || cc == 64 || cc > 127)
                        continue;
                    const auto curve = op.find ("cutoff_curvecc" + digits);
                    const auto place = throughCurve (curve != op.end() ? curve->second.getIntValue() : 0, ccStart[(size_t) cc]);
                    r.cutoff *= std::exp2 (value.getFloatValue() * place / 1200.0f);
                }
                r.filterKeytrack = number (op, "fil_keytrack", 0.0f);
                r.filterVeltrack = number (op, "fil_veltrack", 0.0f);
                if (has (op, "fil_keycenter"))
                    if (const auto centre = noteNumber (get (op, "fil_keycenter")); centre >= 0)
                        r.filterKeyCenter = (float) centre;
                r.filterQ = 0.70710678f * std::pow (10.0f, number (op, "resonance", 0.0f) / 20.0f);
            }
            // KEY SWITCHES (0.75.0).
            // SW_LOLAST / SW_HILAST (0.84.0): the region plays while the last switch pressed is in that range.
            if (has (op, "sw_last") || has (op, "sw_lolast") || has (op, "sw_hilast"))
            {
                if (has (op, "sw_last"))
                    r.switchKey = r.switchKeyHi = noteNumber (get (op, "sw_last"));
                else
                {
                    r.switchKey = noteNumber (get (op, "sw_lolast", get (op, "sw_hilast")));
                    r.switchKeyHi = noteNumber (get (op, "sw_hilast", get (op, "sw_lolast")));
                }
                if (r.switchKey >= 0)
                {
                    const auto lo = has (op, "sw_lokey") ? noteNumber (get (op, "sw_lokey")) : r.switchKey;
                    const auto hi = has (op, "sw_hikey") ? noteNumber (get (op, "sw_hikey")) : r.switchKey;
                    inst->switchLo = inst->switchLo < 0 ? juce::jmax (0, lo) : juce::jmin (inst->switchLo, juce::jmax (0, lo));
                    inst->switchHi = juce::jmax (inst->switchHi, hi);
                    if (inst->switchDefault < 0 && has (op, "sw_default"))
                        inst->switchDefault = noteNumber (get (op, "sw_default"));
                    if (inst->switchLabel (r.switchKey).isEmpty())
                        inst->switchLabels.push_back ({ r.switchKey, get (op, "sw_label", juce::MidiMessage::getMidiNoteName (r.switchKey, true, true, 4)) });
                }
            }
            if (const auto key = noteNumber (get (op, "key")); key >= 0)
            {
                r.loKey = r.hiKey = key;
                r.keyCenter = (float) key;
            }
            if (has (op, "lokey"))
                r.loKey = juce::jmax (0, noteNumber (get (op, "lokey")));
            if (has (op, "hikey"))
                r.hiKey = juce::jmin (127, noteNumber (get (op, "hikey")));
            if (has (op, "pitch_keycenter"))
            {
                const auto centre = noteNumber (get (op, "pitch_keycenter"));
                if (centre >= 0)
                    r.keyCenter = (float) centre;
            }
            r.loVel = juce::jlimit (0, 127, get (op, "lovel", "1").getIntValue());
            r.hiVel = juce::jlimit (0, 127, get (op, "hivel", "127").getIntValue());
            r.keytrack = number (op, "pitch_keytrack", 100.0f) / 100.0f;
            r.tuneSemitones = (number (op, "tune", 0.0f) + number (op, "group_tune", 0.0f)) / 100.0f + number (op, "transpose", 0.0f);
            // VOLUME, and (0.75.0) the level a <group>, <master> or <global> sets for all of its regions, which adds to it.
            const auto volumeDb = number (op, "volume", 0.0f) + number (op, "group_volume", 0.0f) + number (op, "master_volume", 0.0f)
                                + number (op, "global_volume", 0.0f);
            r.gain = juce::Decibels::decibelsToGain (volumeDb) * number (op, "amplitude", 100.0f) / 100.0f;
            // Other controllers at their starting values (0.82.0): AMPLITUDE_CCn / _ONCCn (% at 127, multiplying),
            // GAIN / VOLUME_ONCCn (dB at 127), TUNE_CCn (cents at 127), PAN_CCn (% at 127), each through its curve
            // (0.82.2: <kind>_CURVECCn, e.g. TUNE_CURVECC75; Big Rusty Drums' tuning is centred on its starting value).
            auto panPercent = number (op, "pan", 0.0f);
            for (const auto& [name, value] : op)
            {
                const auto ccOf = [&name] (const char* prefix) -> int
                {
                    if (! name.startsWith (prefix))
                        return -1;
                    const auto digits = name.fromFirstOccurrenceOf (prefix, false, false);
                    return digits.isNotEmpty() && digits.containsOnly ("0123456789") ? digits.getIntValue() : -1;
                };
                const auto amount = value.getFloatValue();
                const auto placeOf = [&] (const char* curveName, int controller)
                {
                    const auto found = op.find (juce::String (curveName) + juce::String (controller));
                    return throughCurve (found != op.end() ? found->second.getIntValue() : 0, ccStart[(size_t) controller]);
                };
                auto cc = -1;
                if ((cc = juce::jmax (ccOf ("amplitude_cc"), ccOf ("amplitude_oncc"))) > 1 && cc < 128 && cc != 64)
                    r.gain *= amount / 100.0f * placeOf ("amplitude_curvecc", cc);
                else if ((cc = juce::jmax (juce::jmax (ccOf ("gain_cc"), ccOf ("gain_oncc")), ccOf ("volume_oncc"))) > 1 && cc < 128 && cc != 64)
                    r.gain *= juce::Decibels::decibelsToGain (amount * placeOf (name.startsWith ("volume") ? "volume_curvecc" : "gain_curvecc", cc));
                else if ((cc = juce::jmax (ccOf ("tune_cc"), ccOf ("tune_oncc"))) > 1 && cc < 128 && cc != 64)
                    r.tuneSemitones += amount * placeOf ("tune_curvecc", cc) / 100.0f;
                else if ((cc = juce::jmax (ccOf ("pan_cc"), ccOf ("pan_oncc"))) > 1 && cc < 128 && cc != 64)
                    panPercent += amount * placeOf ("pan_curvecc", cc);
            }
            r.pan = juce::jlimit (-1.0f, 1.0f, panPercent / 100.0f);

            // PITCH MOVEMENT and DELAY (1.2.0). An opcode plus what its _CCx / _ONCCx forms add at the controllers'
            // starting values (amount x value / 127; the wheel and the pedal at 0, as they rest).
            // The region's opcodes ending in "cc" and a number, found once (a koto has 19,000 regions).
            std::vector<std::pair<juce::String, float>> ccOpcodes;   // the name less its number, the amount x the value / 127
            for (const auto& [name, amount] : op)
            {
                auto digitsAt = name.length();
                while (digitsAt > 0 && juce::CharacterFunctions::isDigit (name[digitsAt - 1]))
                    --digitsAt;
                if (digitsAt == name.length() || digitsAt < 3 || ! name.substring (digitsAt - 2, digitsAt).equalsIgnoreCase ("cc"))
                    continue;
                if (const auto cc = name.substring (digitsAt).getIntValue(); cc >= 0 && cc < 128 && cc != 1 && cc != 64)
                    ccOpcodes.emplace_back (name.substring (0, digitsAt), amount.getFloatValue() * (float) ccStart[(size_t) cc] / 127.0f);
            }
            const auto withControllers = [&ccOpcodes] (const juce::String& base, float value)
            {
                for (const auto& [stem, add] : ccOpcodes)   // BASE_ONCCn, BASE_CCn, and SFZ 1's BASECCn
                    if (stem.startsWith (base) && (stem.length() == base.length() + 2
                                                   || stem.substring (base.length()) == "_cc" || stem.substring (base.length()) == "_oncc"))
                        value += add;
                return value;
            };
            const auto numberWith = [&] (const char* key, float otherwise) { return withControllers (key, number (op, key, otherwise)); };
            for (int n = 1; n <= 64; ++n)
            {
                const auto eg = "eg" + juce::String (n) + "_";
                if (! has (op, eg + "pitch") && ! has (op, eg + "pitch_oncc1"))
                    continue;
                Region::PitchEnvelope env;
                env.cents = withControllers (eg + "pitch", number (op, eg + "pitch", 0.0f));
                env.sustain = has (op, eg + "sustain") ? get (op, eg + "sustain").getIntValue() : -1;
                for (int k = 0; k < 32; ++k)
                {
                    const auto time = eg + "time" + juce::String (k), level = eg + "level" + juce::String (k);
                    if (! has (op, time) && ! has (op, level))
                        break;
                    Region::PitchPoint p;
                    p.seconds = juce::jmax (0.0f, withControllers (time, number (op, time, 0.0f)));
                    p.level = juce::jlimit (-1.0f, 1.0f, withControllers (level, number (op, level, 0.0f)));
                    const auto curve = get (op, eg + "curve" + juce::String (k), "0").getIntValue();
                    p.shape = curve == 4 ? Region::Shape::squared : curve == 5 ? Region::Shape::root : Region::Shape::straight;
                    env.points.push_back (p);
                }
                if (env.cents != 0.0f && ! env.points.empty())
                    r.pitchEnvelopes.push_back (std::move (env));
            }
            r.lfoCents = numberWith ("pitchlfo_depth", 0.0f);
            r.lfoHz = juce::jmax (0.0f, numberWith ("pitchlfo_freq", 0.0f));
            r.lfoDelay = juce::jmax (0.0f, numberWith ("pitchlfo_delay", 0.0f));
            r.lfoFade = juce::jmax (0.0f, numberWith ("pitchlfo_fade", 0.0f));
            if (r.lfoHz <= 0.0f)
                r.lfoCents = 0.0f;
            r.egCents = numberWith ("pitcheg_depth", 0.0f);
            r.egDelay = juce::jmax (0.0f, numberWith ("pitcheg_delay", 0.0f));
            r.egStart = juce::jlimit (0.0f, 1.0f, numberWith ("pitcheg_start", 0.0f) / 100.0f);
            r.egAttack = juce::jmax (0.0f, numberWith ("pitcheg_attack", 0.0f));
            r.egHold = juce::jmax (0.0f, numberWith ("pitcheg_hold", 0.0f));
            r.egDecay = juce::jmax (0.0f, numberWith ("pitcheg_decay", 0.0f));
            r.egSustain = juce::jlimit (0.0f, 1.0f, numberWith ("pitcheg_sustain", 0.0f) / 100.0f);
            r.egRelease = juce::jmax (0.0f, numberWith ("pitcheg_release", 0.0f));
            r.delaySeconds = juce::jmax (0.0f, numberWith ("delay", 0.0f));
            r.delayRandom = juce::jmax (0.0f, number (op, "delay_random", 0.0f));
            // A layer silent from the start at its controllers' starting values (1.2.0: the koto's "degree" scrapes,
            // which a controller left at 0 holds at 0.001% after 1 ms): left out, as the envelopes that silence it
            // aren't played here. Only one that falls that far within 5 ms (no library before the koto has any).
            if (has (op, "ampeg_sustain") && numberWith ("ampeg_sustain", 100.0f) <= 0.01f
                && numberWith ("ampeg_decay", 0.0f) <= 0.005f && numberWith ("ampeg_attack", 0.0f) <= 0.005f
                && numberWith ("ampeg_hold", 0.0f) <= 0.005f)
            {
                if (leftOutSeen.insert ("silent").second)
                    inst->problems.add ("left out: layers silent at their controllers' starting values");
                continue;
            }
            const auto& sample = *inst->samples[(size_t) index];
            r.offset = (int) juce::jlimit<juce::int64> (0, juce::jmax<juce::int64> (0, sample.length - 1),
                                                         get (op, "offset", "0").getLargeIntValue());
            r.release = get (op, "trigger", "attack").trim().toLowerCase() == "release";
            r.rtDecayDb = juce::jmax (0.0f, number (op, "rt_decay", 0.0f));
            r.velTrack = number (op, "amp_veltrack", 100.0f) / 100.0f;
            for (const auto& [name, value] : op)   // AMP_VELCURVE_N (0.81.0)
                if (name.startsWith ("amp_velcurve_"))
                    r.velCurve.emplace_back (juce::jlimit (0, 127, name.fromFirstOccurrenceOf ("amp_velcurve_", false, false).getIntValue()),
                                             juce::jmax (0.0f, value.getFloatValue()));
            std::sort (r.velCurve.begin(), r.velCurve.end());
            r.seqLength = juce::jmax (1, get (op, "seq_length", "1").getIntValue());
            r.seqPosition = juce::jlimit (1, r.seqLength, get (op, "seq_position", "1").getIntValue());
            r.loRand = number (op, "lorand", 0.0f);
            r.hiRand = number (op, "hirand", 1.0f);
            r.loPedal = juce::jlimit (0, 127, get (op, "locc64", "0").getIntValue());
            r.releaseSeconds = has (op, "ampeg_release") ? juce::jmax (0.0f, number (op, "ampeg_release", 0.0f)) : -1.0f;
            if (has (op, "on_locc64") || has (op, "on_hicc64"))
            {
                // The pedal's own sound: no key plays it (its LOKEY / HIKEY are usually -1).
                r.pedalTrigger = true;
                r.onLo = juce::jlimit (0, 127, get (op, "on_locc64", "0").getIntValue());
                r.onHi = juce::jlimit (0, 127, get (op, "on_hicc64", "127").getIntValue());
                r.loKey = 0;
                r.hiKey = 127;
                inst->hasPedalSounds = true;
            }
            else
            {
                // Triggers from other controllers aren't played.
                auto otherController = false;
                for (const auto& [name, value] : op)
                    otherController = otherController || name.startsWith ("on_locc") || name.startsWith ("on_hicc");
                if (otherController)
                {
                    if (leftOutSeen.insert ("on_locc").second)
                        inst->problems.add ("not played: triggers from controllers other than the pedal");
                    continue;
                }
            }
            r.hiPedal = juce::jlimit (0, 127, get (op, "hicc64", "127").getIntValue());
            if (r.loKey > r.hiKey || r.loVel > r.hiVel)
                continue;
            inst->hasRelease = inst->hasRelease || r.release;
            inst->longestSeconds = juce::jmax (inst->longestSeconds, (double) sample.length / sample.sampleRate);
            if (! r.release && ! r.pedalTrigger)
            {
                inst->loKey = juce::jmin (inst->loKey, r.loKey);
                inst->hiKey = juce::jmax (inst->hiKey, r.hiKey);
            }
            inst->wheelDynamics = inst->wheelDynamics || r.fadesWithWheel() || r.cutoffCcCents != 0.0f;
            inst->regions.push_back (r);
        }
        // KEY SWITCHES: the first one down, the default or the lowest; in key order for the menu.
        std::sort (inst->switchLabels.begin(), inst->switchLabels.end());
        if (inst->switchDefault < 0 && ! inst->switchLabels.empty())
            inst->switchDefault = inst->switchLabels.front().first;
        // Other controllers' crossfades and gains aren't played.
        for (const auto& op : opcodes)
            for (const auto& [name, value] : op)
                if ((name.startsWith ("xfin_locc") || name.startsWith ("xfout_locc"))
                    && ! name.endsWith ("cc1") && leftOutSeen.insert ("othercc").second)
                    inst->problems.add ("held at their starting values: controllers other than the mod wheel and the pedal");
        // SFZ HOLD (1.6.0): every sample only unlooped attack regions play (not a release or the pedal's) gets a loop
        // of its own, if it has a steady part; read whole, crossfaded, and kept only up to the loop's end.
        if (hold)
        {
            std::vector<juce::int64> earliest (inst->samples.size(), std::numeric_limits<juce::int64>::max());
            std::vector<bool> excluded (inst->samples.size(), false);
            for (const auto& r : inst->regions)
            {
                if (r.release || r.pedalTrigger || r.loops() || r.oneShot)
                    excluded[(size_t) r.sample] = true;
                else
                    earliest[(size_t) r.sample] = juce::jmin (earliest[(size_t) r.sample], (juce::int64) r.offset);
            }
            for (size_t i = 0; i < inst->samples.size(); ++i)
            {
                if (cancel != nullptr && cancel->load())
                    return nullptr;
                auto& sample = *inst->samples[i];
                if (excluded[i] || earliest[i] == std::numeric_limits<juce::int64>::max())
                    continue;
                if (sample.headFrames < sample.length)
                    readWhole (sample, formats);
                if (sample.headFrames < sample.length)
                    continue;   // too long to read
                auto loop = findHold (sample.head[0].data(), sample.head[1].data(), sample.length, sample.sampleRate, earliest[i]);
                if (! loop.found)
                    continue;
                applyHold (sample.head[0].data(), sample.head[1].data(), loop);
                for (auto& h : sample.head)
                {
                    h.resize ((size_t) loop.end + 1);
                    h.shrink_to_fit();
                }
                sample.headFrames = (int) loop.end + 1;
                sample.length = loop.end + 1;
                sample.hold = loop;
                ++inst->held;
            }
            for (auto& r : inst->regions)
                if (const auto& loop = inst->samples[(size_t) r.sample]->hold; loop.found && ! r.release && ! r.pedalTrigger && r.offset < loop.end)
                {
                    r.loop = Region::Loop::continuous;
                    r.loopStart = loop.start;
                    r.loopEnd = loop.end;
                }
        }
        if (progress)
            progress (1.0f);
        // (a sample first read as a head and then kept whole for a loop no longer streams)
        inst->streamed = std::any_of (inst->samples.begin(), inst->samples.end(), [] (const auto& s) { return s->stream != nullptr; });
        if (inst->regions.empty())
            return nullptr;
        return inst;
    }
    //==========================================================================
    // SECTIONS (1.78.0, PR7-O's rule)
    namespace
    {
        const juce::StringArray& usualKinds()
        {
            static const juce::StringArray kinds { "sustain", "sustain non-vibrato", "tremolo", "legato", "marcato",
                                                   "spiccato", "staccato", "pizzicato" };
            return kinds;
        }

        // The label without a leading key name ("C#2 Tremolo" -> "Tremolo").
        juce::String withoutKeyName (const juce::String& label)
        {
            const auto trimmed = label.trim();
            const auto first = trimmed.upToFirstOccurrenceOf (" ", false, false).toLowerCase();
            auto isKeyName = first.length() >= 2 && first[0] >= 'a' && first[0] <= 'g';
            for (int i = 1; isKeyName && i < first.length(); ++i)
                isKeyName = (i == 1 && (first[i] == '#' || first[i] == 'b')) || first[i] == '-' || juce::CharacterFunctions::isDigit (first[i]);
            isKeyName = isKeyName && juce::CharacterFunctions::isDigit (first.getLastCharacter());
            return isKeyName ? trimmed.fromFirstOccurrenceOf (" ", false, false).trim() : trimmed;
        }

        juce::String nameOfKind (const juce::String& kind, const juce::String& label)
        {
            if (kind == "sustain non-vibrato")
                return "Sustain Non-Vibrato";
            if (usualKinds().contains (kind))
                return kind.substring (0, 1).toUpperCase() + kind.substring (1);
            return withoutKeyName (label);
        }
    }

    juce::String articulationKind (const juce::String& label)
    {
        const auto l = withoutKeyName (label).toLowerCase();
        if (l.contains ("pizz")) return "pizzicato";
        if (l.contains ("spic")) return "spiccato";
        if (l.contains ("stac")) return "staccato";
        if (l.contains ("trem")) return "tremolo";
        if (l.contains ("legato")) return "legato";
        if (l.contains ("marc")) return "marcato";
        // (Virtual Playing Orchestra's "Performance" is its sustain, its attack quicker the harder it's played)
        if (l.contains ("sus") || l.contains ("arco") || l.contains ("vib") || l == "long" || l.startsWith ("perf"))
        {
            const auto plain = " " + l.replaceCharacter ('-', ' ').replaceCharacter ('_', ' ') + " ";
            const auto nonVibrato = plain.contains ("non vib") || plain.contains ("nonvib") || plain.contains (" nv ")
                                 || plain.contains ("no vib") || plain.contains ("senza vib");
            return nonVibrato ? "sustain non-vibrato" : "sustain";
        }
        return l;
    }

    std::shared_ptr<const Instrument> loadSection (const std::vector<SectionPart>& parts, std::function<void (float)> progress,
                                                   const std::atomic<bool>* cancel, bool hold)
    {
        std::vector<std::shared_ptr<const Instrument>> loaded;
        for (size_t i = 0; i < parts.size(); ++i)
        {
            const auto done = (float) i, count = (float) parts.size();
            auto part = load (parts[i].file, progress ? std::function<void (float)> ([&] (float p) { progress ((done + p) / count); })
                                                      : std::function<void (float)> {}, cancel, hold);
            if (cancel != nullptr && cancel->load())
                return nullptr;
            loaded.push_back (std::move (part));
        }

        auto section = std::make_shared<Instrument>();
        section->file = parts.empty() ? juce::File() : parts.front().file;
        juce::StringArray names;

        // The articulations: every part's, matched by kind, in the usual order, the others after.
        juce::StringArray kinds, labels;
        for (const auto& p : loaded)
            if (p != nullptr)
                for (const auto& [key, label] : p->switchLabels)
                    if (const auto kind = articulationKind (label); ! kinds.contains (kind))
                    {
                        kinds.add (kind);
                        labels.add (label);
                    }
        std::vector<int> order ((size_t) kinds.size());
        for (int i = 0; i < kinds.size(); ++i)
            order[(size_t) i] = i;
        std::stable_sort (order.begin(), order.end(), [&] (int a, int b)
        {
            const auto rank = [&] (int i) { const auto u = usualKinds().indexOf (kinds[i]); return u >= 0 ? u : 100; };
            return rank (a) < rank (b);
        });
        // The keys the section plays (each part cut to its own).
        auto lowest = 127, highest = 0;
        for (size_t i = 0; i < loaded.size(); ++i)
            if (loaded[i] != nullptr && loaded[i]->loKey <= loaded[i]->hiKey)
            {
                lowest = juce::jmin (lowest, juce::jmax (loaded[i]->loKey, parts[i].low));
                highest = juce::jmax (highest, juce::jmin (loaded[i]->hiKey, parts[i].high));
            }
        const auto numSwitches = (int) order.size();
        auto base = (highest / 12 + 1) * 12;
        if (numSwitches > 0 && base + numSwitches - 1 > 108 && lowest - numSwitches >= 0)
            base = ((lowest - numSwitches) / 12) * 12;
        base = juce::jlimit (0, 128 - juce::jmax (1, numSwitches), base);
        std::map<juce::String, int> keyOfKind;
        for (int i = 0; i < numSwitches; ++i)
        {
            const auto k = base + i;
            const auto& kind = kinds[order[(size_t) i]];
            keyOfKind[kind] = k;
            section->switchLabels.push_back ({ k, nameOfKind (kind, labels[order[(size_t) i]]) });
        }
        if (numSwitches > 0)
        {
            section->switchLo = base;
            section->switchHi = base + numSwitches - 1;
            section->switchDefault = keyOfKind.count ("sustain") > 0 ? keyOfKind["sustain"] : base;
        }

        for (size_t partIndex = 0; partIndex < loaded.size(); ++partIndex)
        {
            const auto& p = loaded[partIndex];
            const auto& range = parts[partIndex];
            if (p == nullptr)
            {
                section->problems.add (range.file.getFileNameWithoutExtension() + ": couldn't be read");
                continue;
            }
            names.add (p->name);
            for (const auto& problem : p->problems)
                section->problems.add (p->name + ": " + problem);
            section->unreadable += p->unreadable;
            section->hasPedalSounds = section->hasPedalSounds || p->hasPedalSounds;
            section->longestSeconds = juce::jmax (section->longestSeconds, p->longestSeconds);
            if (section->setCc1 < 0)
                section->setCc1 = p->setCc1;
            section->wheelDynamics = section->wheelDynamics || p->wheelDynamics;
            section->held += p->held;
            // Which of the part's own switches plays under each of the section's (its own kind, else its nearest).
            std::vector<std::pair<int, int>> switchFor;   // (the part's switch key, the section's)
            for (const auto& [kind, key] : keyOfKind)
            {
                int chosen = -1;
                for (const auto& [own, label] : p->switchLabels)
                    if (chosen < 0 && articulationKind (label) == kind)
                        chosen = own;
                if (chosen < 0 && kind.startsWith ("sustain"))
                    for (const auto& [own, label] : p->switchLabels)
                        if (chosen < 0 && articulationKind (label).startsWith ("sustain"))
                            chosen = own;
                if (chosen >= 0)
                    switchFor.push_back ({ chosen, key });
            }
            // Its samples move over (the regions' indices follow them).
            const auto first = (int) section->samples.size();
            auto& own = const_cast<Instrument&> (*p);   // (loaded here, ours alone: its samples move, not copied)
            const auto add = [&] (Region r)
            {
                r.sample += first;
                section->hasRelease = section->hasRelease || r.release;
                if (! r.release && ! r.pedalTrigger)
                {
                    section->loKey = juce::jmin (section->loKey, r.loKey);
                    section->hiKey = juce::jmax (section->hiKey, r.hiKey);
                }
                section->regions.push_back (std::move (r));
            };
            for (auto r : own.regions)
            {
                if (! r.pedalTrigger)
                {
                    r.loKey = juce::jmax (r.loKey, range.low);
                    r.hiKey = juce::jmin (r.hiKey, range.high);
                    if (r.loKey > r.hiKey)
                        continue;
                }
                if (r.switchKey < 0 || own.switchLabels.empty())
                {
                    r.switchKey = r.switchKeyHi = -1;
                    add (std::move (r));
                    continue;
                }
                const auto top = r.switchKeyHi >= 0 ? r.switchKeyHi : r.switchKey;
                for (const auto& [ownKey, key] : switchFor)
                    if (ownKey >= r.switchKey && ownKey <= top)
                    {
                        auto copy = r;
                        copy.switchKey = copy.switchKeyHi = key;
                        add (std::move (copy));
                    }
            }
            for (size_t i = 0; i < own.samples.size(); ++i)
                section->samples.push_back (std::move (own.samples[i]));   // (unused ones too: indices stay in step)
        }
        section->name = names.joinIntoString (" + ");
        section->streamed = std::any_of (section->samples.begin(), section->samples.end(), [] (const auto& s) { return s != nullptr && s->stream != nullptr; });
        if (progress)
            progress (1.0f);
        if (section->regions.empty())
            return nullptr;
        return section;
    }

}
