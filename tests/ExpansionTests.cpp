// The built-in EXPANSIONS: themed banks of 15 presets after the user's banks A-E (rigs/Expansions.h,
// rigs/ExpansionRigs.cpp). Their banks and slot names, that a user's preset is never filed in one, that every
// preset's settings and routes are real ones, and that each plays: in time with a song, at a sensible level, clean,
// and silent once its notes and tails have ended. "[.render]" (hidden) writes a clip of each for listening.
#include <catch2/catch_test_macros.hpp>
#include <map>
#include <set>

#include "ModDestinations.h"
#include "Parameters.h"
#include "PluginProcessor.h"
#include "SampleLibraries.h"
#include "rigs/Expansions.h"
#include "rigs/FactoryRigs.h"
#include "rigs/RigPatch.h"
#include "rigs/DistinctPass.h"
#include "ui/Finish.h"
#include "ui/RigBrowser.h"
#include "dsp/synth/Arpeggiator.h"

#include <algorithm>
#include <chrono>
#include <iostream>

namespace
{
    // (1.52.0) A bank's Zampler presets come from any of these packs (a pack moved or shared by the balancing).
    bool fromAny (const juce::String& ref, std::initializer_list<const libraries::Library*> packs)
    {
        const auto* library = libraries::libraryFor (ref);
        return std::find (packs.begin(), packs.end(), library) != packs.end();
    }
    constexpr double rate = 48000.0;
    constexpr int block = 256;

    struct TempFolder
    {
        TempFolder() { folder.deleteRecursively(); }
        ~TempFolder() { folder.deleteRecursively(); }
        juce::File folder = juce::File::getSpecialLocation (juce::File::tempDirectory)
                                .getChildFile ("ParagonX1ExpansionTests")
                                .getChildFile (juce::Uuid().toString());
    };

    struct Song final : juce::AudioPlayHead
    {
        double bpm = 85.0, ppq = 0.0;
        bool playing = true;
        juce::Optional<PositionInfo> getPosition() const override
        {
            PositionInfo info;
            info.setBpm (bpm);
            info.setPpqPosition (ppq);
            info.setIsPlaying (playing);
            info.setTimeSignature (juce::AudioPlayHead::TimeSignature { 4, 4 });
            return info;
        }
    };

    struct Plugin
    {
        TempFolder temp;
        ParagonX1AudioProcessor processor;
        Song song;
        Plugin()
        {
            processor.setPlayConfigDetails (0, 2, rate, block);
            processor.prepareToPlay (rate, block);
            processor.useRigFolder (temp.folder);
            processor.setPlayHead (&song);
            // 0.72.0: PARAGON_LIBRARIES (a folder holding the Salamander's) linked in, so the presets that play the
            // sampled piano play it (without it they play their synthesized fallback).
            const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
            // 0.73.0: every library there (the Sonatina Symphonic Orchestra too, for HYPERDRIVE).
            auto known = libraries::all();
            for (const auto* own : libraries::personal())   // 1.12.0: Starwave, for LIGHTCYCLE
                known.push_back (own);
            for (const auto* library : known)
                if (libraries.getChildFile (library->folder).isDirectory())
                {
                    processor.getLibrariesFolder().createDirectory();
                    libraries.getChildFile (library->folder).createSymbolicLink (processor.getLibrariesFolder().getChildFile (library->folder), true);
                }
        }
        const RigLibrary::Entry& entryNamed (const juce::String& name)
        {
            for (const auto& entry : processor.getRigLibrary().getEntries())
                if (entry.rig.name == name || entry.factoryKey == name)   // (1.68.0) the built-in name too
                    return entry;
            FAIL ("No preset called " << name);
            return processor.getRigLibrary().getEntries().front();
        }
        void load (const juce::String& name)
        {
            processor.loadRig (entryNamed (name));
            REQUIRE (processor.waitForSfz (180000)); // (a sampled piano loads in the background: slow from a cold disk)
            processor.prepareToPlay (rate, block);   // fresh: no tails from the last one
            processor.finishTableBuilds();           // FFT-edited waves are built in the background
            processor.seedRandomForTest (1);
            song.ppq = 0.0;
            song.playing = true;
        }
        // (1.12.0) A preset on a library of the owner's own (LIGHTCYCLE's Starwave) that isn't here: it can't be heard.
        bool waitsForOwnLibrary (const Rig& rig) const
        {
            // (1.78.0: or a downloadable one: ORCHESTRA's presets play straight from the orchestra libraries, no stand-in)
            const auto* missing = processor.missingLibraryOf (rig);
            return missing != nullptr && (missing->personal || rig.tags.contains ("Orchestra"));
        }
        // Plays `seconds` with MIDI events (seconds, message) into `out` (left, right), the song running.
        void play (double seconds, std::vector<std::pair<double, juce::MidiMessage>> events, std::vector<float>* left = nullptr,
                   std::vector<float>* right = nullptr, float* loudest = nullptr, bool* finite = nullptr,
                   std::function<void (double)> beforeBlock = {})
        {
            std::stable_sort (events.begin(), events.end(), [] (const auto& a, const auto& b) { return a.first < b.first; });   // stable: a note-off before a note-on at the same time stays first
            juce::AudioBuffer<float> buffer (2, block);
            juce::MidiBuffer midi;
            size_t next = 0;
            const auto blocks = (int) std::ceil (seconds * rate / block);
            for (int b = 0; b < blocks; ++b)
            {
                midi.clear();
                const auto start = (juce::int64) b * block;
                while (next < events.size() && (juce::int64) std::llround (events[next].first * rate) < start + block)
                {
                    midi.addEvent (events[next].second, (int) juce::jlimit<juce::int64> (0, block - 1, std::llround (events[next].first * rate) - start));
                    ++next;
                }
                buffer.clear();
                if (beforeBlock)
                    beforeBlock ((double) start / rate);   // (0.63.0: a knob moved during the clip)
                processor.processBlock (buffer, midi);
                song.ppq += block / rate * song.bpm / 60.0;
                for (int i = 0; i < block; ++i)
                {
                    const auto l = buffer.getSample (0, i), r = buffer.getSample (1, i);
                    if (left != nullptr) { left->push_back (l); right->push_back (r); }
                    if (loudest != nullptr) *loudest = juce::jmax (*loudest, std::abs (l), std::abs (r));
                    if (finite != nullptr) *finite = *finite && std::isfinite (l) && std::isfinite (r);
                }
            }
        }
    };

    std::vector<Rig> expansionRigs (int expansion)
    {
        std::vector<Rig> rigs;
        for (auto& rig : makeExpansionRigs())
            if (rig.bank == Rig::numBanks + expansion)
                rigs.push_back (rig);
        return rigs;
    }

    // HARDWIRED (1.41.0): the presets the owner kept from the 18 (MACRO 3 SCRATCH on how many of them), library versions.
    constexpr int hardwiredKept = 11, hardwiredKeptScratches = 5, hardwiredVersions = 2;   // Razor Riff, Static Choir

    juce::String typeOf (const Rig& rig)
    {
        for (const auto* type : { "Lead", "Pad", "Bass", "Keys", "Arp", "Pluck", "FX", "Vox", "Xtra", "Atmos", "Drums", "Instrument" })
            if (rig.tags[0] == type)
                return type;
        return {};
    }

    using Events = std::vector<std::pair<double, juce::MidiMessage>>;
    void chord (Events& e, double on, double off, std::initializer_list<int> notes, int velocity = 100)
    {
        for (const auto n : notes)
        {
            e.push_back ({ on, juce::MidiMessage::noteOn (1, n, (juce::uint8) velocity) });
            e.push_back ({ off, juce::MidiMessage::noteOff (1, n) });
        }
    }

    void chord (Events& e, double on, double off, const std::vector<int>& notes, int velocity = 100)
    {
        for (const auto n : notes)
        {
            e.push_back ({ on, juce::MidiMessage::noteOn (1, n, (juce::uint8) velocity) });
            e.push_back ({ off, juce::MidiMessage::noteOff (1, n) });
        }
    }
}

TEST_CASE ("Each expansion is a bank of its own after E: named, with two-letter slot names", "[rigs][expansions]")
{
    REQUIRE (expansions::list.size() >= 1);
    CHECK (Rig::numBanksWithExpansions() == Rig::numBanks + (int) expansions::list.size());
    CHECK (Rig::bankName (Rig::numBanks) == "OFFWORLD");
    CHECK (Rig::bankName (Rig::numBanks - 1) == "E");
    CHECK (Rig::isExpansionBank (Rig::numBanks));
    CHECK_FALSE (Rig::isExpansionBank (Rig::numBanks - 1));

    for (int x = 0; x < (int) expansions::list.size(); ++x)
    {
        const auto rigs = expansionRigs (x);
        INFO (expansions::list[(size_t) x].name);
        if (x == 1)
        {
            // HELLFORGE (1.13.0): the 27 Viral Injection patches the owner chose, not the 18-preset shape; (1.52.0)
            // then Bass Bvrst's basses and its pad.
            REQUIRE (rigs.size() == 27 + 66 - 1);   // (1.77.0) less UAC Protocol 880088
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "HF" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("HELLFORGE"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 13);
            CHECK (perType["Pad"] == 4 + 1);
            CHECK (perType["FX"] == 2);
            CHECK (perType["Keys"] == 8);
            CHECK (perType["Bass"] == 65 - 1);   // (1.77.0) less UAC Protocol 880088
            continue;
        }
        if (x == 30)
        {
            // DROWNED DECO (1.24.0): the five kept presets, then the 21 Neurobass basses the owner chose (1.51.0: and Bass Thrill's 67).
            REQUIRE (rigs.size() == 26 + 67 + 9 - 2);   // (1.76.0: and our nine atmospheres)   // (1.79.0) less Bass Piano and Jazztime Bass
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "DD" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("DROWNED DECO"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Pad"] == 3);
            CHECK (perType["Bass"] == 22 + 67 - 2);
            CHECK (perType["Arp"] == 1);
            CHECK (perType["Atmos"] == 9);
            continue;
        }
        if (x == 47)
        {
            // MACHINE SUPREMACY (CYBERDYNE until 1.59.0; 1.43.0): its 18 synth presets, then all of Brute Matrix (Analog Titans is Analog Warrior's copy).
            REQUIRE (rigs.size() == 18 + 51 + 39 - 4);   // (1.51.0) and Magnificent Seven (its pads and keys since 1.52.0)   // (1.77.0) less four lead/pad twins
            int brute = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "MS" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                brute += rigs[i].tags.contains ("Brute Matrix") ? 1 : 0;
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Brute Matrix") || rigs[i].tags.contains ("Magnificent Seven")));
            }
            CHECK (brute == 51 - 4);   // (1.77.0) less four lead/pad twins
            continue;
        }
        if (x == 37)
        {
            // DARK DESCENT (1.51.0): its 18 presets, then all 70 of Dark Modular and Matriark's 21 basses (its leads
            // and keys went to HEXTECH in 1.52.0).
            REQUIRE (rigs.size() == 18 + 70 + 21 - 29 - 1);   // (1.77.0) less the 29 dry takes   // (1.79.0) less Metalhead Pad
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "DK" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Dark Modular") || rigs[i].tags.contains ("Matriark")));
            }
            continue;
        }
        if (x == 13)
        {
            // CHROMEFURY (1.51.0): its 18 presets, then 35 of Brute Factor and 30 of Tremorrr.
            REQUIRE (rigs.size() == 18 + 35 + 30 - 1);   // (1.79.0) less Brute Sticks Pad
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "CF" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Brute Factor") || rigs[i].tags.contains ("Tremorrr")));
            }
            continue;
        }
        if (x == 12)
        {
            // STOWAWAY (1.51.0): its 18 presets, then Voices From The Dark and Electro Encounter.
            REQUIRE (rigs.size() == 102);
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Voices From The Dark") || rigs[i].tags.contains ("Electro Encounter")));
            }
            continue;
        }
        if (x == 7)
        {
            // DREAMSTATE (1.51.0): its 18 presets, then The Analogon.
            REQUIRE (rigs.size() == 84);
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "DR" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("The Analogon")));
            }
            continue;
        }
        if (x == 14)
        {
            // ASCENSION (1.51.0): its 18 presets, then Mystic Voices and Hyper Vox.
            REQUIRE (rigs.size() == 18 + 24 + 55);   // (1.52.0) Mystic Voices less its pads and FX (NEW EDEN's)
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "AS" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Mystic Voices") || rigs[i].tags.contains ("Hyper Vox")));
            }
            continue;
        }
        if (x == 19)
        {
            // SUPERPOSITION (1.51.0): its 18 presets, then Space Trip and Morphologies.
            REQUIRE (rigs.size() == 120 - 31 + 3);   // (1.62.0) Space Trip's pads ATOMIC AGE's; (1.69.0) three pianos from PANGEA
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SP" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Space Trip") || rigs[i].tags.contains ("Morphologies") || rigs[i].tags.contains ("Patched Grand")));
            }
            continue;
        }
        if (x == 20)
        {
            // SEVERED (1.51.0): its 18 presets, then Ensoniq SQ-1; (1.78.0) then Patched Grand's 9 from PANGEA.
            REQUIRE (rigs.size() == 83 + 9 - 1);   // (1.79.0) less Heretic Keys
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SV" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Ensoniq SQ-1") || rigs[i].tags.contains ("Patched Grand")));
            }
            continue;
        }
        if (x == 22)
        {
            // PARADOX (1.51.0): its 18 presets, then Tape Synths.
            REQUIRE (rigs.size() == 84);
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "PX" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Tape Synths")));
            }
            continue;
        }
        if (x == 24)
        {
            // ATOMIC AGE (1.51.0): its 18 presets, then Tape Orchestra.
            REQUIRE (rigs.size() == 69 + 31 - 1);   // (1.62.0) and Space Trip's pads   // (1.77.0) less 1 identical copy
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "AA" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Tape Orchestra") || rigs[i].tags.contains ("Space Trip")));
            }
            continue;
        }
        if (x == 27)
        {
            // MAESTRO (1.51.0): its 18 presets, then Trap Orchestra's orchestral side (1.78.0: its electronic patches moved
            // out); Grand Concert Harp's eleven and our six harps; (1.78.0) Hybrid Orchestra. All orchestra since 1.78.0.
            REQUIRE (rigs.size() == 18 + 47 + 17 + 37);
            int harps = 0, ours = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "PA" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK (rigs[i].tags.contains ("PANGEA"));   // (1.65.0) MAESTRO renamed
                CHECK_FALSE (rigs[i].tags.contains ("EPIC 88"));
                if (i < 65)
                    CHECK ((i < 18) == ! rigs[i].tags.contains ("Trap Orchestra"));
                const auto harp = rigs[i].tags.contains ("Grand Concert Harp");
                CHECK (harp == (i >= 65 && i < 65 + 17));
                CHECK ((i >= 82) == rigs[i].tags.contains ("Hybrid Orchestra"));
                harps += harp ? 1 : 0;
                ours += rigs[i].tags.contains ("Ours") ? 1 : 0;
            }
            CHECK (harps == 17);
            CHECK (ours == 6);
            continue;
        }
        if (x == 29)
        {
            // STOLEN SKY (1.51.0): its 18 presets, then Solar Eclipse.
            REQUIRE (rigs.size() == 69 + 28 - 1);   // (1.62.0) and The Legend's basses and keys   // (1.79.0) less Retro Tape
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SK" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Solar Eclipse") || rigs[i].tags.contains ("The Legend")));
            }
            continue;
        }
        if (x == 36)
        {
            // FINAL DIVIDE (1.51.0): its 18 presets, then Glamour; (1.67.0) and Analog Pressure's soulful and tempting side.
            REQUIRE (rigs.size() == 33 + 11 + 3);   // (1.70.0) Analog Pressure's Wet takes only   // (1.69.0) and the taped and vinyl pianos from PANGEA
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "FD" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Glamour") || rigs[i].tags.contains ("Analog Pressure")
                                      || rigs[i].tags.contains ("Patched Grand") || rigs[i].tags.contains ("Classic")));
            }
            continue;
        }
        if (x == 38)
        {
            // HIGHNOON (1.51.0): its 18 presets, then Electric Prophet.
            REQUIRE (rigs.size() == 98 - 1);   // (1.78.0) Synth Bagpipe to SEVEN KINGDOMS
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "HN" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Electric Prophet")));
            }
            continue;
        }
        if (x == 41)
        {
            // WICKED GAME (1.51.0): its 18 presets, then Layerz.
            REQUIRE (rigs.size() == 87 - 5);   // (1.78.0) five world instruments to SEVEN KINGDOMS
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "WG" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Layerz")));
            }
            continue;
        }
        if (x == 43)
        {
            // NIGHT REIGN (1.51.0): its 18 presets (Fractured Symphony RAPTURE's since 1.78.0).
            REQUIRE (rigs.size() == 18);
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "NG" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK_FALSE (rigs[i].tags.contains ("Fractured Symphony"));
            }
            continue;
        }
        if (x == 44)
        {
            // SUNTHRONE (1.51.0): its 18 presets, then Earthen Rituals and House Ignition.
            REQUIRE (rigs.size() == 108 + 26 + 15 - 1);   // (1.69.0) and Trap Orchestra's trap side, from PANGEA; (1.78.0) and its electronic 15   // (1.79.0) less Static Triangle Wide
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SU" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Earthen Rituals") || rigs[i].tags.contains ("House Ignition")
                                      || rigs[i].tags.contains ("Trap Orchestra")));
            }
            continue;
        }
        if (x == 23)
        {
            // MELTDOWN (1.51.0): its 18 presets, then FXplosion II.
            REQUIRE (rigs.size() == 66 + 23);   // (1.52.0) and Synth Monsters' effects
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "MD" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("FXplosion II") || rigs[i].tags.contains ("Synth Monsters")));
            }
            continue;
        }
        if (x == 35)
        {
            // PLAYGROUND (1.51.0): its 18 presets, then ZA2600.
            REQUIRE (rigs.size() == 81 + 1);   // (1.78.0) and the music box from RAPTURE   // (1.69.0) and the toy piano from PANGEA
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "PG" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("ZA2600") || rigs[i].tags.contains ("Patched Grand") || rigs[i].tags.contains ("Fractured Symphony")));
            }
            continue;
        }
        if (x == 42)
        {
            // RONIN (1.51.0): its 18 presets, then 63 of Nordic Nature.
            REQUIRE (rigs.size() == 18 + 63);
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "RN" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! rigs[i].tags.contains ("Nordic Nature"));
            }
            continue;
        }
        if (x == 40)
        {
            // STEEL TITANS (1.51.0): its 18 presets, then 92 of Big Room Synths and 49 of EDM Blaster.
            REQUIRE (rigs.size() == 18 + 92 - 2);   // (1.78.0) Da Gong and Koto Strings to SEVEN KINGDOMS   // (1.52.0) EDM Blaster PSI STORM's
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "ST" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Big Room Synths") || rigs[i].tags.contains ("EDM Blaster")));
            }
            continue;
        }
        if (x == 39)
        {
            // ORIGIN (1.60.0): its own 18, OFFWORLD's 18, bank A's 52 (less its seven Salamander pianos: EPIC 88's), then
            // Enter The Overheim's 35 basses and keys (the owner's split: its leads, pads and FX went to NEON RAIN).
            REQUIRE (rigs.size() == 18 + 18 + 52 - 3 + 35 - 1 + 6);   // (1.79.0) less Sub Bass, Bit Bass and Supersaw Lead   // Enter The Overheim's basses and keys (its leads, pads and FX NEON RAIN's)   // (1.77.0) less 1 identical copy   // (1.78.0) bank A's six Salamander pianos at the end
            const auto classic = makeClassicRigs();
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                INFO (rigs[i].name);
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "OG" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("ORIGIN"));
                if (! rigs[i].tags.contains ("Classic"))   // bank A's own tags: Init, Brass, Stab...
                    CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i >= 18 && i < 36) == rigs[i].tags.contains ("Offworld"));
                CHECK (((i >= 36 && i < 85) || i >= 119) == rigs[i].tags.contains ("Classic"));
                CHECK ((i >= 85 && i < 119) == rigs[i].tags.contains ("Enter The Overheim"));
            }
            CHECK (rigs[0].name == "Origin Lead");
            CHECK (rigs[18].name == "Offworld Brass");
            CHECK (rigs[36].name == "Init");
            CHECK (rigs[36].name == classic.front().name);
            continue;
        }
        if (x == 48)
        {
            // PRIME TIME (1.51.0): its 18 synth presets, then all of Fat Fatty and 91 of Synth Monsters.
            REQUIRE (rigs.size() == 18 + 32 + 91 - 23 - 18);   // (1.52.0) Synth Monsters' effects MELTDOWN's   // (1.77.0) less 17 identical copies   // (1.77.0) and Referee's Whistle
            int fatty = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "PT" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                fatty += rigs[i].tags.contains ("Fat Fatty") ? 1 : 0;
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Fat Fatty") || rigs[i].tags.contains ("Synth Monsters")));
            }
            CHECK (fatty == 32 - 17);   // (1.77.0) less the identical copies
            continue;
        }
        if (x == 26)   // (1.65.0) in EPIC 88's place
        {
            // RAPTURE (1.64.0): its 18 synth presets, then Dark Orchestra's 36 and (1.78.0, the evil orchestra) Fractured
            // Symphony's 74 (Hybrid Orchestra PANGEA's since 1.78.0).
            REQUIRE (rigs.size() == 18 + 36 + 74 + 2 - 29 - 1);   // and Trap Orchestra's two apocalyptic leads; less the 29 not orchestral   // (1.79.0) less Dark Bass
            int dark = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "RP" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                dark += rigs[i].tags.contains ("Dark Orchestra") ? 1 : 0;
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Dark Orchestra") || rigs[i].tags.contains ("Fractured Symphony")
                                      || rigs[i].tags.contains ("Trap Orchestra")));
            }
            CHECK (dark == 36 - 3 - 1);   // (1.78.0) the twelve-string and two dark pianos moved out
            continue;
        }
        if (x == 51)
        {
            // ARCHETYPE (1.67.0): its 18 synth presets, then Analog Pressure's 86 (its other 42 in GUNSLINGER and FINAL
            // DIVIDE) and Ana Logue's 44 (less the 33 whose recordings other banks play).
            REQUIRE (rigs.size() == 18 + 43 + 44 - 16);   // (1.70.0) Analog Pressure's Wet takes only   // (1.77.0) less 16 identical copies
            int pressure = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "AR" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                pressure += rigs[i].tags.contains ("Analog Pressure") ? 1 : 0;
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Analog Pressure") || rigs[i].tags.contains ("Ana Logue")));
            }
            CHECK (pressure == 43);
            continue;
        }
        if (x == 50)
        {
            // BALANCE (1.63.0): its synth presets and risers, then The Icon's and Maxifreak's; 1.77.0: the owner's 71 of 142
            // (6 synth, the 3 risers, 27 from The Icon, 35 from Maxifreak).
            REQUIRE (rigs.size() == 9 + 27 + 35);
            int icon = 0, fx = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "BL" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                icon += rigs[i].tags.contains ("The Icon") ? 1 : 0;
                fx += i < 9 && typeOf (rigs[i]) == "FX" ? 1 : 0;
                CHECK ((i < 9) == ! (rigs[i].tags.contains ("The Icon") || rigs[i].tags.contains ("Maxifreak")));
            }
            CHECK (icon == 27);
            CHECK (fx == 3);
            continue;
        }
        if (x == 49)
        {
            // MIDNIGHT SUN (1.56.0): its 18 synth presets, then Deluxe Houze Junkie's 62 and Deephouse Factory's 43.
            REQUIRE (rigs.size() == 18 + 62 + 43 - 1);   // (1.77.0) less 1 identical copy
            int junkie = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "MN" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                junkie += rigs[i].tags.contains ("Deluxe Houze Junkie") ? 1 : 0;
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Deluxe Houze Junkie") || rigs[i].tags.contains ("Deephouse Factory")));
            }
            CHECK (junkie == 62 - 1);   // (1.77.0) less the identical copies
            continue;
        }
        if (x == 33)
        {
            // WETWARE (MACHINE SUPREMACY until 1.59.0; 1.51.0): its 18 presets, then 120 of Electro Titan and 99 of Bass Bvrst.
            REQUIRE (rigs.size() == 18 + 120 - 26 - 2);   // (1.78.0) Djembe and Electric Tabla to SEVEN KINGDOMS   // (1.52.0) Electro Titan less its keys and instruments; Bass Bvrst moved
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "WW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Electro Titan") || rigs[i].tags.contains ("Bass Bvrst")));
            }
            continue;
        }
        if (x == 18)
        {
            // DUSTFALL (1.51.0): its 18 presets, then 80 of Black Hole (14 left out: built banks play them already).
            REQUIRE (rigs.size() == 18 + 80 + 13);   // (1.78.0) and RAPTURE's 13 synth chords, keys and hits   // (Game Of Drones REFRACTION's since 1.52.0)
            int blackHole = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "DF" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                blackHole += rigs[i].tags.contains ("Black Hole") ? 1 : 0;
                CHECK ((i < 18) == ! (rigs[i].tags.contains ("Black Hole") || rigs[i].tags.contains ("Game Of Drones") || rigs[i].tags.contains ("Fractured Symphony")));
                if (i >= 18)
                {
                    CHECK ((rigs[i].sfz.at (0).startsWith ("{sfz:Zampler Black Hole}/") || rigs[i].sfz.at (0).startsWith ("{sfz:Zampler Game Of Drones}/")
                            || rigs[i].sfz.at (0).startsWith ("{sfz:Zampler Fractured Symphony}/")));   // (1.78.0) RAPTURE's synth chords
                    CHECK (rigs[i].modulation.macroNames[2] == "WEIGHT");
                    for (const auto& r : rigs[i].modulation.routes)
                        if (r.source == "macro3")
                            CHECK (r.destination == ParamIDs::colossusSize);
                }
            }
            CHECK (blackHole == 80);
            continue;
        }
        if (x == 8)
        {
            // NOWHERE (NEGATIVE SPACE until 1.66.0): the 7 presets the owner kept, (1.66.0) its own 18, the 38 of
            // Model 1978 the owner kept, (1.52.0) Explorer, (1.66.0) Revenge Of The Maya Gods' 16 and Synth Massive's 5.
            REQUIRE (rigs.size() == 7 + 18 + 38 + 28 + 16 + 5 + 2);   // (1.78.0) and two dark pianos from RAPTURE
            int model = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "NW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("NOWHERE"));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                if (rigs[i].sampled != nullptr)
                    CHECK (rigs[i].sampled->number == rigs[i].number);
                model += rigs[i].tags.contains ("Model 1978") ? 1 : 0;
                CHECK ((i < 25) == rigs[i].sfz.empty());   // (1.66.0) the kept 7 and the new 18 are synthesized
            }
            CHECK (model == 38);
            continue;
        }
        if (x == 6)
        {
            // HARDWIRED (1.41.0): the kept presets, then all of Analog Warrior (less its 20 copies); Corrosive and TRNSTR
            // went to HYPERDRIVE in 1.52.0.
            REQUIRE (rigs.size() == hardwiredKept + 92 - 8);   // (1.77.0) less 7 identical copies   // (1.77.0) and The One Bass
            int warrior = 0, corrosive = 0, trnstr = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "HW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("HARDWIRED"));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                if (rigs[i].sampled != nullptr)
                    CHECK (rigs[i].sampled->number == rigs[i].number);
                warrior += rigs[i].tags.contains ("Analog Warrior") ? 1 : 0;
                corrosive += rigs[i].tags.contains ("Corrosive") ? 1 : 0;
                trnstr += rigs[i].tags.contains ("TRNSTR") ? 1 : 0;
            }
            CHECK (warrior == 92 - 8);   // (1.77.0) less the identical copies   // (1.77.0) and The One Bass
            CHECK (corrosive == 0);
            CHECK (trnstr == 0);
            for (const auto* copy : { "Atlantis", "Warmpad", "Swarm", "Pure Saw", "Moodmaker" })
                for (const auto& rig : rigs)
                    CHECK (rig.name != copy);
            continue;
        }
        if (x == 3)
        {
            // SANDSEA (1.40.0): the eight kept presets, then all of Harmony Of Realms (less its ten patches filed twice)
            // and Oasis Of Percussion.
            REQUIRE (rigs.size() == 8 + 106 + 14 - 1);   // (1.52.0) Harmony Of Realms SANCTUM's; (1.57.0) SAND DUNE's 14   // (1.77.0) less 1 identical copy
            int harmony = 0, oasis = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SS" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("SANDSEA"));
                CHECK (typeOf (rigs[i]).isNotEmpty());
                harmony += rigs[i].tags.contains ("Harmony Of Realms") ? 1 : 0;
                oasis += rigs[i].tags.contains ("Oasis Of Percussion") ? 1 : 0;
            }
            CHECK (harmony == 0);
            CHECK (oasis == 106 - 1);   // (1.77.0) less Bummer II, an identical copy
            int viking = 0;
            for (const auto& r : rigs)
                if (r.tags.contains ("Viking Vocals"))
                {
                    ++viking;
                    REQUIRE (r.sfz.size() == 1);
                    CHECK (r.sfz.at (0).startsWith ("{sfz:Viking Sand Dune}/"));
                    CHECK (libraries::libraryFor (r.sfz.at (0)) == &libraries::vikingSandDune());
                }
            CHECK (viking == 14);
            CHECK (rigs.back().name == "Vocal Whisper Phrases");
            CHECK (rigs[0].name == "Desert Cry");
            CHECK (rigs[7].name == "Fretless Slide");
            continue;
        }
        if (x == 5)
        {
            // LAST LIGHT (1.40.0): the eleven kept presets, then all of The Legend and Eternal Drones less the copies
            // (54 of 55 and 54 of 74).
            REQUIRE (rigs.size() == 119 - 28 + 13);   // (1.62.0) The Legend's basses and keys STOLEN SKY's; (1.78.0) EPIC 88's 13 pianos
            std::map<juce::String, int> perType;
            int legend = 0, drones = 0;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "LL" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("LAST LIGHT"));
                ++perType[typeOf (rigs[i])];
                legend += rigs[i].tags.contains ("The Legend") ? 1 : 0;
                drones += rigs[i].tags.contains ("Eternal Drones") ? 1 : 0;
            }
            CHECK (legend == 54 - 28);
            CHECK (drones == 54);
            CHECK (rigs[0].name == "Lonely Signal");
            CHECK (rigs[10].name == "Tesseract");
            CHECK (rigs[10].sampled != nullptr);   // (its Salamander version kept)
            for (const auto* copy : { "Up To The Sky", "Wobbo", "Ganesh", "Phantom", "Glass - Drone" })
                for (const auto& rig : rigs)
                    CHECK (rig.name != copy);
            continue;
        }
        if (x == 17)
        {
            // BLOODWAVE (1.35.0): the eleven kept presets, then the 25 Synthia patches the owner chose.
            REQUIRE (rigs.size() == 36 + 60);   // (1.52.0) and Wave Runner II
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "BW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("BLOODWAVE"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 14 + 5);
            CHECK (perType["Pad"] == 9 + 35);
            CHECK (perType["Bass"] == 8 + 10);
            CHECK (perType["Keys"] == 3 + 7);
            CHECK (perType["Arp"] == 2);
            CHECK (perType["Atmos"] == 3);
            continue;
        }
        if (x == 10)
        {
            // UNSPOKEN (1.34.0): the twelve kept presets, then the 34 Titanium patches the owner chose
            // (Warmpad left in 1.38.0: LIGHTCYCLE has the same recording).
            REQUIRE (rigs.size() == 46 + 60 - 11);   // (1.51.0) and Loco Voco Bass's 60   // (1.77.0) less 11 identical copies
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "UN" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("UNSPOKEN"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 14 + 16);
            CHECK (perType["Pad"] == 11 - 5);   // (1.77.0) less the identical copies
            CHECK (perType["Bass"] == 12 + 44 - 6);   // (1.77.0) less the identical copies
            CHECK (perType["Keys"] == 6);
            CHECK (perType["Arp"] == 2);
            CHECK (perType["Pluck"] == 1);
            continue;
        }
        if (x == 15)
        {
            // REFRACTION (1.33.0): the eight kept presets, then the 25 Alchemist patches the owner chose.
            REQUIRE (rigs.size() == 33 + 50);   // (1.52.0) and Game Of Drones
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "RF" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("REFRACTION"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 7);
            CHECK (perType["Pad"] == 14 + 13);
            CHECK (perType["FX"] == 1 + 19);
            CHECK (perType["Bass"] == 3 + 4);
            CHECK (perType["Keys"] == 6);
            CHECK (perType["Pluck"] == 2);
            CHECK (perType["Atmos"] == 14);
            continue;
        }
        if (x == 28)
        {
            // HEXTECH (1.23.0, TWIN SPIRES' place): the seven kept presets, then the 40 Trickster patches the owner chose
            // (three left in 1.38.0: LAST DAY has the same recordings).
            REQUIRE (rigs.size() == 47 + 46);   // (1.52.0) and Matriark's leads and keys
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "HX" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("HEXTECH"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 18 + 31);
            CHECK (perType["Pad"] == 7);
            CHECK (perType["FX"] == 1);
            CHECK (perType["Bass"] == 10);
            CHECK (perType["Keys"] == 10 + 15);
            CHECK (perType["Pluck"] == 1);
            continue;
        }
        if (x == 0)
        {
            // NEON RAIN (1.22.0): the seven kept presets, then the 38 Alpha Juno patches the owner chose.
            REQUIRE (rigs.size() == 59 - 1);   // (1.71.0) the 59 the owner starred of 98 (rejectedPresets() has the rest)   // (1.77.0) less Calm Before Retirement
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "OW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("OFFWORLD"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 20);
            CHECK (perType["Pad"] == 26 - 1);   // (1.77.0) less Calm Before Retirement
            CHECK (perType["FX"] == 2);
            CHECK (perType["Bass"] == 5);
            CHECK (perType["Keys"] == 5);
            CHECK (perType["Arp"] == 1);
            continue;
        }
        if (x == 46)
        {
            // SANCTUM (1.18.0): the 36 Aenigma patches the owner chose, not the 18-preset shape.
            REQUIRE (rigs.size() == 36 + 71);   // (1.52.0) and Harmony Of Realms
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SN" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("SANCTUM"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 4 + 7);
            CHECK (perType["Pad"] == 23 + 3);
            CHECK (perType["Atmos"] == 3);
            CHECK (perType["Bass"] == 4 + 1);
            CHECK (perType["Keys"] == 2 + 9);
            CHECK (perType["Vox"] == 15);
            CHECK (perType["FX"] == 10);
            CHECK (perType["Instrument"] == 24);
            CHECK (perType["Drums"] == 2);
            continue;
        }
        if (x == 34)
        {
            // LAST DAY (1.19.0): the seven kept presets, then the 27 Castor patches the owner chose.
            REQUIRE (rigs.size() == 34 + 53);   // (1.51.0) and Pro-8's 52 and Prophet-12's one left
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "LD" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("LAST DAY"));
                ++perType[typeOf (rigs[i])];
            }
            const char* kept[] { "Golden Glide", "Pursuit Sync", "Overgrown Sunrise", "Pleasure Pulse", "Pedal Drone",
                                 "Sample And Hold", "Berlin Run" };
            for (int i = 0; i < 7; ++i)
                CHECK (rigs[(size_t) i].name == kept[i]);
            CHECK (perType["Lead"] == 4 + 17);
            CHECK (perType["Pad"] == 9 + 11);
            CHECK (perType["FX"] == 1);
            CHECK (perType["Atmos"] == 2);
            CHECK (perType["Bass"] == 10 + 19);
            CHECK (perType["Keys"] == 6 + 6);
            CHECK (perType["Arp"] == 2);
            continue;
        }
        if (x == 2)
        {
            // STARCOURT (1.17.0): the five kept presets, then the 45 String Theory patches the owner chose.
            REQUIRE (rigs.size() == 50 + 47 - 1);   // (1.51.0) and Synth Classics' 47   // (1.77.0) less 1 identical copy
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SC" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("STARCOURT"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (rigs[0].name == "Arcade Hero");
            CHECK (rigs[1].name == "Basement Glow");
            CHECK (rigs[2].name == "Polysynth Dream");
            CHECK (rigs[3].name == "Lantern Keys");
            CHECK (rigs[4].name == "Rising Arp");
            CHECK (perType["Lead"] == 1 + 9);
            CHECK (perType["Pad"] == 40 + 9 - 1);   // (1.77.0) less Drifting, an identical copy
            CHECK (perType["Keys"] == 8 + 17);
            CHECK (perType["FX"] == 2);
            CHECK (perType["Bass"] == 10);
            CHECK (perType["Arp"] == 1);
            continue;
        }
        if (x == 25)
        {
            // HYPERDRIVE (1.16.0): the 36 Trance Future patches the owner chose, not the 18-preset shape
            // (four left in 1.38.0: LIGHTCYCLE and STARCOURT have the same recordings).
            REQUIRE (rigs.size() == 36 + 32 + 31 - 2);   // (1.52.0) and Corrosive and TRNSTR   // (1.77.0) less 2 identical copies
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "HD" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("HYPERDRIVE"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 20);
            CHECK (perType["Pad"] == 4);
            CHECK (perType["Bass"] == 10 + 32 + 20 - 2);   // (1.77.0) less the identical copies
            CHECK (perType["Keys"] == 2);
            CHECK (perType["Drums"] == 11);
            continue;
        }
        if (x == 21)
        {
            // SLINGBLADE (1.15.0): the 54 Death To The Kore patches the owner chose, not the 18-preset shape.
            REQUIRE (rigs.size() == 67);   // (1.71.0) the 67 the owner starred of 87 (rejectedPresets() has the rest)
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "SB" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("SLINGBLADE"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 36);
            CHECK (perType["Pad"] == 2);
            CHECK (perType["FX"] == 9);
            CHECK (perType["Pluck"] == 1);
            CHECK (perType["Vox"] == 4);
            CHECK (perType["Bass"] == 2);
            CHECK (perType["Keys"] == 2);
            CHECK (perType["Xtra"] == 11);
            continue;
        }
        if (x == 16)
        {
            // PSI STORM (1.14.0): the 28 Polar Fox patches the owner chose, not the 18-preset shape.
            REQUIRE (rigs.size() == 28 + 26 + 49 - 2);   // (1.52.0) Electro Titan's keys and instruments, EDM Blaster   // (1.77.0) less 1 identical copy   // (1.77.0) and Secret Project Keys
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "PS" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("PSI STORM"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 11 + 13);
            CHECK (perType["Pad"] == 5 + 2);
            CHECK (perType["Bass"] == 5 + 24);
            CHECK (perType["Keys"] == 7 + 24 + 10 - 2);   // (1.77.0) less the identical copies   // (1.77.0) and Secret Project Keys
            CHECK (perType["Instrument"] == 2);
            continue;
        }
        if (x == 4)
        {
            // LIGHTCYCLE (1.12.0): the 34 Starwave patches the owner chose, not the 18-preset shape.
            REQUIRE (rigs.size() == 34 + 60 - 1 - 1);   // (1.78.0) Digital Koto to SEVEN KINGDOMS   // (1.52.0) and Magnificent Seven's leads and basses   // (1.77.0) less 1 identical copy
            std::map<juce::String, int> perType;
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "LC" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("LIGHTCYCLE"));
                ++perType[typeOf (rigs[i])];
            }
            CHECK (perType["Lead"] == 16 + 30 - 1);   // (1.77.0) less the identical copies
            CHECK (perType["Pad"] == 8);
            CHECK (perType["Bass"] == 7 + 30);
            CHECK (perType["Keys"] == 3 - 1);   // (1.78.0) Digital Koto to SEVEN KINGDOMS
            continue;
        }
        // (1.72.0) LOST WORLD: the owner's starred 65 of 89: 8 of our 18, then 50 Maya Gods and 7 Ethnic Pads patches.
        if (x == 52)
        {
            REQUIRE (rigs.size() == (size_t) (8 + 50 + 7 + 4 + 9));   // (1.78.0) PANGEA's jungle pads and beasts
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                INFO (rigs[i].name);
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "LW" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("LOST WORLD"));
                CHECK ((i >= 8) == rigs[i].tags.contains ("Sampled"));
            }
            continue;
        }
        // (1.73.0) SEVEN KINGDOMS: our places, then Traveller and Ethnic Symphony patches;
        // (1.74.0) the 68 the owner starred of 99 (6 of ours, 62 sampled; rejectedPresets() has the rest).
        if (x == 53)
        {
            REQUIRE (rigs.size() == (size_t) (6 + 62 + 24));   // (1.78.0) RAPTURE's 12 world instruments and 12 scattered ones
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                INFO (rigs[i].name);
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "KG" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("SEVEN KINGDOMS"));
                CHECK ((i >= 6) == rigs[i].tags.contains ("Sampled"));
            }
            continue;
        }
        // (1.74.0) OASIS: our 18 (the Stacks, the OASIS, the Hunt), then 33 Peaktime and 35 Melodic patches.
        if (x == 54)
        {
            REQUIRE (rigs.size() == (size_t) (18 + 33 + 35));
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                INFO (rigs[i].name);
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "OA" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("OASIS"));
                CHECK ((i >= 18) == rigs[i].tags.contains ("Sampled"));
            }
            continue;
        }
        // (1.75.0) AERIUM: our 18 (Bay City, the Aerium, the stack), then the owner's 9 Liquid DnB, 13 Colours and 31
        // Synth Massive picks.
        if (x == 55)
        {
            REQUIRE (rigs.size() == (size_t) (18 + 9 + 13 + 31));
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                INFO (rigs[i].name);
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "AE" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("AERIUM"));
                CHECK ((i >= 18) == rigs[i].tags.contains ("Sampled"));
            }
            continue;
        }
        // (1.78.0) ORCHESTRA: PR7-O's 25 presets, each a section (or one instrument) on a library, MACRO 3 LEGION.
        if (x == 56)
        {
            REQUIRE (rigs.size() == 25u);
            for (size_t i = 0; i < rigs.size(); ++i)
            {
                INFO (rigs[i].name);
                CHECK (rigs[i].number == (int) i + 1);
                CHECK (rigs[i].getSlotName() == "OR" + juce::String (i + 1).paddedLeft ('0', 2));
                CHECK (rigs[i].tags.contains ("Orchestra"));
                CHECK (libraries::libraryFor (rigs[i].sfz.at (0)) != nullptr);
                CHECK (rigs[i].modulation.macroNames[2] == "LEGION");
            }
            continue;
        }
        // (1.45.0) NIGHTDRIVE, CYBERSHRINE and GAME OVER: the 18, then their Zampler packs, every patch as sampled.
        const auto packs = x == 9 ? 72 - 1 : x == 11 ? 34 + 44 : x == 45 ? 66 + 42 - 1 : x == 31 ? 34 + 42 - 1 : x == 32 ? 10 + 2 + 1 : x == 51 ? 43 + 44 : 0;   // (1.52.0: NEW EDEN's two; 1.67.0: GUNSLINGER's Analog Pressure, ARCHETYPE's two; 1.78.0: NEW EDEN's gamelan out, GUNSLINGER's twelve-string in)
        REQUIRE (rigs.size() == (size_t) (18 + packs));
        std::map<juce::String, int> perType;
        for (size_t i = 0; i < rigs.size(); ++i)
        {
            INFO (rigs[i].name);
            CHECK (rigs[i].number == (int) i + 1);
            CHECK (rigs[i].getSlotName() == juce::String (expansions::list[(size_t) x].code) + juce::String (i + 1).paddedLeft ('0', 2));
            CHECK (rigs[i].tags.contains (expansions::list[(size_t) x].name));
            CHECK ((i >= 18) == rigs[i].tags.contains ("Sampled"));
            if (i < 18)
                ++perType[typeOf (rigs[i])];
        }
        // 3 leads, 3 pads, 3 basses, 3 keys, 3 arps, 3 plucks (0.70.0, slots 16-18). (CHROMEFURY was lead-heavy until
        // its rebuild in 0.88.0.)
        CHECK (perType["Lead"] == 3);
        CHECK (perType["Pad"] == 3);
        CHECK (perType["Bass"] == 3);
        CHECK (perType["Keys"] == 3);
        CHECK (perType["Arp"] == 3);
        CHECK (perType["Pluck"] == 3);
        for (size_t i = 15; i < 18; ++i)
            CHECK (typeOf (rigs[i]) == "Pluck");
    }
}

TEST_CASE ("Every factory and expansion preset has a name of its own", "[rigs][expansions]")
{
    // Two presets of one name can't be told apart in the browser or found by name (NIGHTDRIVE's first arp was called
    // Pulse Runner, as STARCOURT's SC08 already was).
    std::map<juce::String, juce::String> seen;
    const auto rigs = makeExpansionRigs();   // (1.60.0) bank A's old presets are among them now
    for (const auto& rig : rigs)
    {
        INFO (rig.name << " (" << rig.getSlotName() << ")");
        const auto [where, isNew] = seen.emplace (rig.name, rig.getSlotName());
        if (! isNew)
            FAIL_CHECK ("also " << where->second);
    }
    CHECK (seen.size() == rigs.size());
}

TEST_CASE ("Every expansion preset's settings, routes and macros are real ones", "[rigs][expansions]")
{
    ParagonX1AudioProcessor processor;
    juce::StringArray names;
    for (const auto& rig : makeExpansionRigs())
    {
        INFO (rig.name);
        CHECK_FALSE (names.contains (rig.name));   // unique across every expansion (bank A's old presets among them)
        names.add (rig.name);
        const auto classic = rig.tags.contains ("Classic");   // (1.60.0) bank A's, kept as they were (Init: no routes)
        if (! classic)
            CHECK (rig.notes.length() > 100);       // says what it is and what the macros do
        for (const auto& [id, value] : rig.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            CHECK_FALSE (ParamIDs::notInRigs.contains (id));
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);   // a choice looked up by a name that isn't there would be -1
            CHECK (value <= range.end);
        }
        if (! classic)
            REQUIRE_FALSE (rig.modulation.routes.empty());
        for (const auto& r : rig.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        if (classic)
            continue;   // (1.60.0) bank A's old presets keep their own macros (Init has none)
        // MACRO 2 is SPACE (0.25.0): it moves REVERB's MIX.
        CHECK (rig.modulation.macroNames[1] == "SPACE");
        CHECK (std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(),
                            [] (const ModRouteData& r) { return r.source == "macro2" && r.destination == ParamIDs::reverbMix; }));
        for (int m = 0; m < 3; ++m)
        {
            CHECK (rig.modulation.macroNames[(size_t) m].isNotEmpty());
            const auto macro = "macro" + juce::String (m + 1);
            CHECK (std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == macro; }));   // each macro moves something
        }
    }
}

TEST_CASE ("OFFWORLD (was NEON RAIN): four kept presets, then the owner's Alpha Juno patches as sampled, MACRO 3 GRAVITY resting at its left", "[rigs][expansions][blackhole]")
{
    // (1.22.0) Rebuilt: STORM (DOWNPOUR) replaced by GRAVITY (BLACKHOLE at MIX 0) on every preset, the owner's word.
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto rigs = expansionRigs (0);
    REQUIRE (rigs.size() == 59 - 1);   // (1.71.0) the owner's stars   // (1.77.0) less Calm Before Retirement
    const char* kept[] { "Brass Requiem", "Ion Mist", "Memory Strings", "Skyline Sequence" };
    for (size_t i = 0; i < rigs.size(); ++i)
    {
        const auto& rig = rigs[i];
        INFO (rig.name);
        if (i < 4)
            CHECK (rig.name == kept[i]);
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (rig.modulation.macroNames[2] == "GRAVITY");
        CHECK (rig.notes.contains ("GRAVITY ("));
        CHECK_FALSE (rig.notes.contains ("STORM"));
        CHECK (value (ParamIDs::downpourOn) != 1.0f);   // no rain left in the bank
        CHECK (value (ParamIDs::blackholeOn) == 1.0f);
        CHECK (value (ParamIDs::blackholeMix) == 0.0f);   // at the macro's left, nothing added
        CHECK (std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                            { return r.source == "macro3" && r.destination == ParamIDs::blackholeMix && r.amount >= 0.3f; }));
        CHECK (std::none_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                             { return r.destination.startsWith ("downpour"); }));
        if (i < 4)
        {
            // A kept preset at MACRO 3's left is bit for bit itself without BLACKHOLE (each render in a fresh plugin:
            // a synth preset's echoes and free-running LFOs carry over from one load to the next).
            const auto render = [&rig] (bool effect)
            {
                Plugin fresh;
                fresh.load (rig.name);
                if (! effect)
                    fresh.processor.getParameters().getParameter (ParamIDs::blackholeOn)->setValueNotifyingHost (0.0f);
                Events e;
                chord (e, 0.0, 2.0, { 57, 60, 64 });
                std::vector<float> left, right;
                fresh.play (3.0, e, &left, &right);
                left.insert (left.end(), right.begin(), right.end());
                return left;
            };
            const auto as = render (true), without = render (false);
            REQUIRE (as.size() == without.size());
            CHECK (std::equal (as.begin(), as.end(), without.begin()));
            continue;
        }
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        const auto* library = libraries::libraryFor (ref);
        CHECK ((library == &libraries::zamplerAlphaJuno() || library == &libraries::zamplerSynthClassics2()
                || library == &libraries::zamplerEnterTheOverheim()));   // (1.51.0) and Synth Classics II; (1.60.0) Enter The Overheim
        const auto bank = libraries.getChildFile (library != nullptr ? library->folder : juce::String());
        if (library != nullptr && bank.isDirectory())
            CHECK (bank.getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")   // MACRO 3 reaches only the haze
                CHECK ((r.destination == ParamIDs::blackholeMix || r.destination == ParamIDs::blackholeHold));
        for (const auto* word : { "Nord", "Moog", "Vangel", "Froese", "LD ", "PD ", "BS ", "SY ", "FX " })
            CHECK_FALSE (rig.name.contains (word));
    }
}

TEST_CASE ("SANDSEA: MACRO 3 is POLYMETER on every preset, resting at its left; every note can be struck; the libraries' versions are real", "[rigs][expansions][polymeter]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 3)   // SANDSEA: the fourth expansion (rebuilt in 0.83.0 and again in 1.4.0)
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "POLYMETER");
            CHECK (version->notes.contains ("POLYMETER"));
            CHECK (version->parameters.at (ParamIDs::polyOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::polyAmount) == 0.0f);
            // MACRO 3 is POLYMETER's AMOUNT, at exactly 1 (its quarters are the meters), and nothing else.
            int macro3 = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    ++macro3;
                    CHECK (r.destination == ParamIDs::polyAmount);
                    CHECK (r.amount == 1.0f);
                }
            CHECK (macro3 == 1);
            // Some sustain, so a held note is still there to be struck (at 0 it ends once silent).
            const auto sustain = version->parameters.find (ParamIDs::ampSustain);
            CHECK ((sustain == version->parameters.end() || sustain->second > 0.0f));
            // An arp preset keeps a keys layer (an oscillator on, not on the arp) for POLYMETER to strike.
            if (rig.tags.contains ("Arp"))
            {
                auto keysLayer = false;
                for (int o = 0; o < synth::numOscillators; ++o)
                {
                    const auto onAt = version->parameters.find (ParamIDs::osc (o, "On"));
                    const auto isOn = o == 0 ? (onAt == version->parameters.end() || onAt->second > 0.5f) : (onAt != version->parameters.end() && onAt->second > 0.5f);
                    const auto arpAt = version->parameters.find (ParamIDs::osc (o, "Arp"));
                    if (isOn && (arpAt == version->parameters.end() || arpAt->second < 0.5f))
                        keysLayer = true;
                }
                CHECK (keysLayer);
            }
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on the libraries: every setting and route a real one, every instrument known and found.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
    }
    CHECK (count == 8 + 106 + 14 - 1);   // (1.57.0) and SAND DUNE's voices and phrases   // (1.40.0) eight kept presets, then Oasis Of Percussion (Harmony Of Realms: SANCTUM's since 1.52.0)   // (1.77.0) less 1 identical copy
    CHECK (sampled == 2);       // Herald Pipes, Resonator Plate
    CHECK (used.size() == 2);   // Squidpipes and VCSL
}

TEST_CASE ("HARDWIRED: MACRO 3 is SCRATCH on the sounds that hit, FLIP on those that groove, its versions too", "[rigs][expansions][scratch][flip]")
{
    // SCRATCH or FLIP on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to its AMOUNT at 1 and
    // to nothing else; nine of each, never both.
    const juce::StringArray scratched { "Siren Lead", "Razor Riff", "Static Choir", "Reese Snarl", "Rave Stab", "Distortion Organ",
                                        "Hoover Pluck", "Scratch Pluck", "Crunch Pluck" };
    // (1.41.0) The Zampler patches: SCRATCH on the leads and effects, FLIP on the rest.
    const auto isScratched = [&scratched] (const Rig& rig)
    {
        if (rig.tags.contains ("Sampled"))
            return rig.tags[0] == "Lead" || rig.tags[0] == "FX";
        return scratched.contains (rig.name);
    };
    int count = 0, versions = 0, scratches = 0, flips = 0, kept = 0, keptScratches = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 6)   // HARDWIRED: the seventh expansion (SIMULACRUM's place)
            continue;
        ++count;
        INFO (rig.name);
        const auto scratch = isScratched (rig);
        (scratch ? scratches : flips) += 1;
        if (! rig.tags.contains ("Sampled"))
        {
            ++kept;
            keptScratches += scratch ? 1 : 0;
        }
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            versions += version != &rig ? 1 : 0;
            const auto value = [&] (const juce::String& id, float otherwise)
            {
                const auto it = version->parameters.find (id);
                return it == version->parameters.end() ? otherwise : it->second;
            };
            CHECK (value (ParamIDs::scratchOn, 0.0f) == (scratch ? 1.0f : 0.0f));
            CHECK (value (ParamIDs::flipOn, 0.0f) == (scratch ? 0.0f : 1.0f));
            CHECK (value (scratch ? ParamIDs::scratchAmount : ParamIDs::flipAmount, 1.0f) == 0.0f);
            CHECK (version->modulation.macroNames[2] == (scratch ? "SCRATCH" : "FLIP"));
            CHECK (version->notes.contains (scratch ? "SCRATCH" : "FLIP"));
            CHECK (value (ParamIDs::lofiNoise, 0.0f) == 0.0f);
            int toAmount = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    CHECK (r.destination == (scratch ? ParamIDs::scratchAmount : ParamIDs::flipAmount));
                    CHECK (r.amount == 1.0f);
                    ++toAmount;
                }
            CHECK (toAmount == 1);
            for (const auto& r : version->modulation.routes)
            {
                CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
                CHECK (ModDestinations::find (r.destination) != nullptr);
            }
        }
    }
    CHECK (kept == hardwiredKept);
    CHECK (keptScratches == hardwiredKeptScratches);
    CHECK (count == hardwiredKept + 92 - 8);   // the kept presets, Analog Warrior 92 (Corrosive and TRNSTR went to HYPERDRIVE in 1.52.0)   // (1.77.0) less 7 identical copies   // (1.77.0) and The One Bass
    CHECK (scratches == hardwiredKeptScratches + 30 - 1);   // Analog Warrior's 22 leads and 8 effects   // (1.77.0) less 1 identical copy
    CHECK (flips == count - scratches);
    CHECK (versions == hardwiredVersions);
    CHECK (juce::String (expansions::list[6].name) == "HARDWIRED");
    CHECK (juce::String (expansions::list[6].code) == "HW");
}

TEST_CASE ("DREAMSTATE: MACRO 3 is DREAM on every preset, no layers at its left", "[rigs][expansions][remnant]")
{
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 7)   // DREAMSTATE: the eighth expansion
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "DREAM");
        if (rig.number <= 18)   // the bank's own keep their old MACRO 3 job alongside; The Analogon's have DREAM alone
            CHECK (rig.notes.contains ("DREAM (layers beneath, each deeper one slower, plus "));
        CHECK (rig.parameters.at (ParamIDs::remnantOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::remnantMix) == 0.0f);   // no layers until the macro: the sound as approved
        const auto routed = std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                                         { return r.source == "macro3" && r.destination == ParamIDs::remnantMix && r.amount >= 0.2f; });
        CHECK (routed);
    }
    CHECK (count == 18 + 66);   // (1.51.0) the bank's own, then The Analogon's 66
}

TEST_CASE ("NOWHERE (NEGATIVE SPACE until 1.66.0): MACRO 3 is CLOSER on every preset, nothing added at its left", "[rigs][expansions][proximity]")
{
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 8)   // NEGATIVE SPACE: the ninth expansion
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "CLOSER");
        // (1.43.0) the kept presets keep their old MACRO 3 job alongside; Model 1978's patches have CLOSER alone
        if (rig.number <= 7)
            CHECK (rig.notes.contains ("CLOSER (the sound of playing, up close, plus "));
        else if (rig.number <= 25)
            CHECK (rig.notes.contains ("CLOSER"));   // (1.66.0) NOWHERE's own 18
        else
            CHECK (fromAny (rig.sfz.at (0), { &libraries::zamplerModel1978(), &libraries::zamplerExplorer(),
                                              &libraries::zamplerRevengeOfTheMayaGods(), &libraries::zamplerSynthMassive(), &libraries::zamplerDarkOrchestra() }));
        CHECK (rig.parameters.at (ParamIDs::proximityOn) == 1.0f);
        for (const auto* id : { ParamIDs::proximityNoise, ParamIDs::proximityRoom, ParamIDs::proximityClose })
        {
            CHECK (rig.parameters.at (id) == 0.0f);   // nothing until the macro: the sound as approved
            const auto routed = std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [id] (const auto& r)
                                             { return r.source == "macro3" && r.destination == id && r.amount >= 0.1f; });
            CHECK (routed);
        }
    }
    CHECK (count == 7 + 18 + 38 + 28 + 16 + 5 + 2);   // (1.78.0) and two dark pianos from RAPTURE   // (1.66.0) NOWHERE's own 18, Maya Gods' 16, Synth Massive's 5
}

TEST_CASE ("TOMORROWLAND (was NIGHTDRIVE): MACRO 3 is HAZE on every preset, no movement at its left", "[rigs][expansions][haze]")
{
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 9)   // TOMORROWLAND (NIGHTDRIVE until 1.61.0): the tenth expansion
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "HAZE");
        if (rig.number <= 18)
            CHECK (rig.notes.contains ("HAZE (scenes gliding past the ride car, plus "));
        else
            CHECK (rig.sfz.at (0).startsWith ("{sfz:Zampler Wave Runner"));   // (1.45.0) the Wave Runner packs
        CHECK (rig.parameters.at (ParamIDs::hazeOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::hazeDepth) == 0.0f);   // no movement until the macro: the sound as approved
        const auto routed = std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                                         { return r.source == "macro3" && r.destination == ParamIDs::hazeDepth && r.amount >= 0.25f; });
        CHECK (routed);
    }
    CHECK (count == 18 + 72 - 1);   // (1.79.0) less Filmscore   // (1.45.0) the 18, then Wave Runner less its 10 copies (Wave Runner II: BLOODWAVE's since 1.52.0)
}

TEST_CASE ("UNSPOKEN: MACRO 3 is LEVIATHAN on every preset, no voice at its left", "[rigs][expansions][leviathan]")
{
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 10)   // UNSPOKEN: the eleventh expansion
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "LEVIATHAN");
        // (1.34.0) the twelve kept presets carry their old jobs along; the Titanium patches have LEVIATHAN alone
        if (count <= 12)
            CHECK (rig.notes.contains ("LEVIATHAN (a vast voice singing beneath it, plus "));
        else
        {
            CHECK (rig.notes.contains ("LEVIATHAN"));
            CHECK (rig.sampled == nullptr);
            REQUIRE (rig.sfz.size() == 1);
            CHECK ((libraries::libraryFor (rig.sfz.at (0)) == &libraries::zamplerTitanium() || libraries::libraryFor (rig.sfz.at (0)) == &libraries::zamplerLocoVocoBass()));
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK ((r.destination == ParamIDs::leviathanMix || r.destination == ParamIDs::leviathanGrowl));
            for (const auto* word : { "LD ", "PD ", "BS ", "SY ", "Solina", "SH-2", "Sid " })
                CHECK_FALSE (rig.name.contains (word));
        }
        CHECK (rig.parameters.at (ParamIDs::leviathanOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::leviathanMix) == 0.0f);   // no voice until the macro: the sound as approved
        const auto routed = std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                                         { return r.source == "macro3" && r.destination == ParamIDs::leviathanMix && r.amount >= 0.15f; });
        CHECK (routed);
        static const char* kept[] { "Glass Voice", "Distant Call", "Signal Tone", "Breathing Choir", "Circle Drone", "Low Mist",
                                    "Vast Hull", "Tidal Swell", "Memory Loop", "Circular Time", "Breath Pulse", "Hummed Pluck" };
        if (count <= 12)
            CHECK (rig.name == kept[count - 1]);
    }
    CHECK (count == 46 + 60 - 11);   // (1.51.0) and Loco Voco Bass's 60   // (1.77.0) less 11 identical copies
}

TEST_CASE ("BLOODWAVE: the eleven kept presets as approved, then Synthia's patches with MACRO 3 RAGE", "[rigs][expansions]")
{
    // (1.35.0) The kept presets are the old bank's exactly (renumbered); the Synthia patches play as sampled, with
    // INFERNAL resting at MIX 0 until RAGE brings it in.
    static const char* kept[] { "Neon Blade", "Fever Lead", "Siren Scream", "Pink Haze", "Night Static", "Comedown",
                                "Darkgrind Bass", "Woozy Keys", "VHS Bells", "Rampage Arp", "Hypno Loop" };
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 17)
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "RAGE");
        if (count <= 11)
        {
            CHECK (rig.name == kept[count - 1]);
            CHECK (rig.sfz.empty());
            continue;
        }
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        CHECK (fromAny (rig.sfz.at (0), { &libraries::zamplerSynthia(), &libraries::zamplerWaveRunner2() }));
        CHECK (rig.parameters.at (ParamIDs::infernalOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::infernalMix) == 0.0f);
        bool routed = false;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK ((r.destination == ParamIDs::infernalMix || r.destination == ParamIDs::infernalDrive
                        || r.destination == ParamIDs::infernalNoise));
                routed = routed || (r.destination == ParamIDs::infernalMix && r.amount >= 0.4f);
            }
        CHECK (routed);
        for (const auto* word : { "LD ", "PD ", "BS ", "SY " })
            CHECK_FALSE (rig.name.contains (word));
    }
    CHECK (count == 36 + 60);   // (1.52.0) and Wave Runner II, from NIGHTDRIVE
}

TEST_CASE ("CYBERSHRINE: MACRO 3 is SPECTRE on every preset, no ghost at its left", "[rigs][expansions][spectre]")
{
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 11)   // CYBERSHRINE: the twelfth expansion
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "SPECTRE");
        if (rig.number <= 18)
            CHECK (rig.notes.contains ("SPECTRE (a whispered ghost following it, plus "));
        else
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler RoboTxtr}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Voxifyr}/")));
        CHECK (rig.parameters.at (ParamIDs::spectreOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::spectreMix) == 0.0f);   // no ghost until the macro: the sound as approved
        const auto routed = std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                                         { return r.source == "macro3" && r.destination == ParamIDs::spectreMix && r.amount >= 0.15f; });
        CHECK (routed);
    }
    CHECK (count == 18 + 34 + 44);   // (1.45.0) the 18, then RoboTxtr and Voxifyr
}

TEST_CASE ("ATOMIC AGE: MACRO 3 is SPRING on every preset, the tank brought in by the macro", "[rigs][expansions][nuclearspring]")
{
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 24)   // ATOMIC AGE: the twenty-fifth expansion
            continue;
        ++count;
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "SPRING");
        CHECK (rig.notes.contains ("SPRING ("));
        CHECK (rig.parameters.at (ParamIDs::springOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::springMix) == 0.0f);
        const auto routed = std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                                         { return r.source == "macro3" && r.destination == ParamIDs::springMix && r.amount >= 0.3f; });
        CHECK (routed);
    }
    CHECK (count == 18 + 51 + 31 - 1);   // (1.51.0) the bank's own, then the tape-replay orchestra's 51; (1.62.0) Space Trip's pads   // (1.77.0) less 1 identical copy
}

TEST_CASE ("SANCTUM: the owner's Aenigma patches as sampled, no stand-ins, MACRO 3 SPECTRE resting at its left", "[rigs][expansions][spectre]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto bank = libraries.getChildFile (libraries::zamplerAenigma().folder);
    const auto rigs = expansionRigs (46);
    REQUIRE (rigs.size() == 36 + 71);   // (1.52.0) and Harmony Of Realms, from SANDSEA
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        CHECK (fromAny (ref, { &libraries::zamplerAenigma(), &libraries::zamplerHarmonyOfRealms() }));
        if (bank.isDirectory())
            CHECK (libraries.getChildFile (libraries::libraryFor (ref)->folder).getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::delayOn) == 1.0f);
        CHECK (value (ParamIDs::reverbOn) == 1.0f);
        CHECK (value (ParamIDs::spectreOn) == 1.0f);
        CHECK (value (ParamIDs::spectreMix) == 0.0f);   // at the macro's left, nothing added
        CHECK (rig.modulation.macroNames[2] == "SPECTRE");
        int mix = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK ((r.destination == ParamIDs::spectreMix || r.destination == ParamIDs::spectreLinger));   // nothing else
                mix += r.destination == ParamIDs::spectreMix ? 1 : 0;
            }
        CHECK (mix == 1);
        for (const auto* word : { "Matters", "Avengers" })
            CHECK_FALSE (rig.name.contains (word));
    }
}

TEST_CASE ("LAST DAY: seven kept presets, then the owner's Castor patches as sampled, MACRO 3 SWEEP resting at its left", "[rigs][expansions][sweep]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto rigs = expansionRigs (34);
    REQUIRE (rigs.size() == 34 + 53);   // (1.51.0) and Pro-8's 52 and Prophet-12's one left
    for (size_t i = 7; i < rigs.size(); ++i)
    {
        const auto& rig = rigs[i];
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        const auto* library = libraries::libraryFor (ref);
        CHECK ((library == &libraries::zamplerCastor() || library == &libraries::zamplerPro8() || library == &libraries::zamplerProphet12()));
        const auto bank = libraries.getChildFile (library != nullptr ? library->folder : juce::String());
        if (library != nullptr && bank.isDirectory())
            CHECK (bank.getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::delayOn) == 1.0f);
        CHECK (value (ParamIDs::reverbOn) == 1.0f);
        CHECK (value (ParamIDs::sweepOn) == 1.0f);
        CHECK (value (ParamIDs::sweepAmount) == 0.0f);   // at the macro's left, nothing changed
        int amount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::sweepAmount);   // MACRO 3 reaches nothing else
                ++amount;
            }
        CHECK (amount == 1);
        CHECK_FALSE (rig.name.contains (" - "));
        CHECK_FALSE (rig.name.contains ("Fallout"));
    }
}

TEST_CASE ("STARCOURT: five kept presets, then the owner's String Theory patches as sampled, MACRO 3 GLOW resting at its left", "[rigs][expansions][afterglow]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto rigs = expansionRigs (2);
    REQUIRE (rigs.size() == 50 + 47 - 1);   // (1.77.0) less 1 identical copy
    for (size_t i = 0; i < rigs.size(); ++i)
    {
        const auto& rig = rigs[i];
        INFO (rig.name);
        CHECK (rig.modulation.macroNames[2] == "GLOW");
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::afterglowOn) == 1.0f);
        if (i < 5)
        {
            CHECK (rig.sfz.empty());   // the kept presets: PR7-K's own synth, as before
            continue;
        }
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        const auto* library = libraries::libraryFor (ref);
        CHECK ((library == &libraries::zamplerStringTheory() || library == &libraries::zamplerSynthClassics()));   // (1.51.0) and zamplerSynthClassics
        const auto bank = libraries.getChildFile (library != nullptr ? library->folder : juce::String());
        if (library != nullptr && bank.isDirectory())
            CHECK (bank.getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::delayOn) == 1.0f);
        CHECK (value (ParamIDs::reverbOn) == 1.0f);
        for (const auto* id : { ParamIDs::afterglowAge, ParamIDs::afterglowDrift, ParamIDs::afterglowEnsemble, ParamIDs::afterglowTape })
            CHECK (value (id) == 0.0f);   // at the macro's left, nothing added
        int glow = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination.startsWith ("afterglow"));   // MACRO 3 reaches nothing else
                ++glow;
            }
        CHECK (glow == 4);
        for (const auto* word : { "Mellotron", "Akai", "Solina" })
            CHECK_FALSE (rig.name.containsIgnoreCase (word));
    }
}

TEST_CASE ("HYPERDRIVE: the owner's Trance Future patches as sampled, no stand-ins, MACRO 3 ECHOES resting at its left", "[rigs][expansions][echoes]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto bank = libraries.getChildFile (libraries::zamplerTranceFuture().folder);
    const auto rigs = expansionRigs (25);
    REQUIRE (rigs.size() == 36 + 32 + 31 - 2);   // (1.52.0) and Corrosive and TRNSTR, from HARDWIRED   // (1.77.0) less 2 identical copies
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        CHECK (fromAny (ref, { &libraries::zamplerTranceFuture(), &libraries::zamplerCorrosive(), &libraries::zamplerTrnstr() }));
        if (bank.isDirectory())
            CHECK (libraries.getChildFile (libraries::libraryFor (ref)->folder).getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::echoOn) == 1.0f);
        CHECK (value (ParamIDs::echoMix) == 0.0f);   // at the macro's left, nothing added
        CHECK (rig.modulation.macroNames[2] == "ECHOES");
        int mix = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::echoMix);   // MACRO 3 reaches nothing else
                ++mix;
            }
        CHECK (mix == 1);
        CHECK_FALSE (rig.name.contains ("Fury"));
    }
}

TEST_CASE ("PANGEA (MAESTRO until 1.65.0): MACRO 3 is LEGION on every preset, resting at its left; every preset has a real orchestra version", "[rigs][expansions][legion]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 27)   // MAESTRO: the twenty-eighth expansion
            continue;
        if (rig.tags.contains ("Grand Concert Harp"))   // (1.65.0) the harps (BLOOM); (1.78.0) the pianos gone, PANGEA all orchestra
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "LEGION");
            CHECK (version->notes.contains ("LEGION"));
            CHECK (version->parameters.at (ParamIDs::legionOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::legionSize) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::legionSize && r.amount >= 0.5f; }));
        }
        if (rig.number > 18)   // (1.51.0) Trap Orchestra's patches play as sampled: no wheel dynamics or orchestra version
        {
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler Trap Orchestra}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Trap Empire}/")
                    || rig.sfz.at (0).startsWith ("{sfz:Zampler Hybrid Orchestra}/")));   // (1.78.0) and Hybrid Orchestra
            continue;
        }
        CHECK (rig.notes.contains ("MOD WHEEL: dynamics"));
        CHECK (std::any_of (rig.modulation.routes.begin(), rig.modulation.routes.end(), [] (const auto& r)
                            { return r.source == "modWheel" && r.destination == ParamIDs::ampVolume; }));
        if (rig.sampled == nullptr)
            continue;
        // The version on a library: every setting and route a real one, every instrument there, nothing past it.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        const auto* library = ParagonX1AudioProcessor::libraryOf (s);
        REQUIRE (library != nullptr);
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            CHECK (libraries::libraryFor (ref) == library);
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        // The mod wheel is the recordings' own dynamics: nothing else of the synthesized version's left on it.
        CHECK (std::none_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                             [] (const ModRouteData& r) { return r.source == "modWheel"; }));
        CHECK (s.notes.contains ("MOD WHEEL: dynamics"));
        for (int m = 0; m < 3; ++m)   // each macro still moves something (a replaced part's routes went with it)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 47 + 37);   // (1.78.0) Trap Orchestra's orchestral side and Hybrid Orchestra
    CHECK (sampled == 18);
}

TEST_CASE ("REFRACTION: eight kept presets, then the owner's Alchemist patches as sampled; MACRO 3 PRISM resting at its left", "[rigs][expansions]")
{
    // (1.33.0) The kept eight are the 0.41.0 bank's own, untouched (their own MUTATE on MACRO 3); the Alchemist patches
    // play the owner's own copy, no stand-in, MACRO 3 PRISM (LIGHTTRAIL at MIX 0) reaching only the trail. That PRISM
    // leaves each patch bit for bit as starred is checked in "Zampler banks: at MACRO 3's left...".
    static const char* kept[] { "Refraction", "Mirror Voice", "Prism Veil", "Overgrowth", "Spore Drift", "Bloom Keys",
                                "Fungal Kalimba", "Bloom Formant" };
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 15)
            continue;
        ++count;
        INFO (rig.name);
        if (count <= 8)
        {
            CHECK (rig.name == kept[count - 1]);
            CHECK (rig.sfz.empty());
            CHECK (rig.modulation.macroNames[2] != "PRISM");
            continue;
        }
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        CHECK (fromAny (rig.sfz.at (0), { &libraries::zamplerAlchemist(), &libraries::zamplerGameOfDrones() }));
        CHECK (rig.parameters.at (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (rig.modulation.macroNames[2] == "PRISM");
        CHECK (rig.notes.contains ("PRISM"));
        CHECK (rig.parameters.at (ParamIDs::trailOn) == 1.0f);
        CHECK (rig.parameters.at (ParamIDs::trailMix) == 0.0f);
        CHECK (rig.parameters.at (ParamIDs::trailRise) > 0.0f);
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
                CHECK ((r.destination == ParamIDs::trailMix || r.destination == ParamIDs::trailLength));
        for (const auto* word : { "LD ", "PD ", "BS ", "SY ", "FX " })
            CHECK_FALSE (rig.name.startsWith (word));
    }
    CHECK (count == 33 + 50);   // (1.52.0) and Game Of Drones, from DUSTFALL
}

TEST_CASE ("HEXTECH: seven kept presets, then the owner's Trickster patches as sampled; MACRO 3 OVERCHARGE resting at its left; the orchestra's versions are real", "[rigs][expansions][overcharge]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 28)   // HEXTECH (TWIN SPIRES until 1.23.0): the twenty-ninth expansion
            continue;
        ++count;
        INFO (rig.name);
        static const char* kept[] { "Spire Fanfare", "Fuse Lead", "Toxic Fog", "Blue Glow Choir", "Salon Harpsichord",
                                    "Heartbreak Piano", "Gear Pluck" };
        if (count <= 7)
        {
            CHECK (rig.name == kept[count - 1]);
            // At MACRO 3's left a kept preset is bit for bit itself without OVERCHARGE (each render in a fresh plugin).
            const auto render = [&rig] (bool effect)
            {
                Plugin fresh;
                fresh.load (rig.name);
                if (! effect)
                    fresh.processor.getParameters().getParameter (ParamIDs::overchargeOn)->setValueNotifyingHost (0.0f);
                Events e;
                chord (e, 0.0, 2.0, { 57, 60, 64 });
                std::vector<float> left, right;
                fresh.play (3.0, e, &left, &right);
                left.insert (left.end(), right.begin(), right.end());
                return left;
            };
            const auto as = render (true), without = render (false);
            REQUIRE (as.size() == without.size());
            CHECK (std::equal (as.begin(), as.end(), without.begin()));
        }
        else
        {
            // A Trickster patch as sampled: no stand-in, MACRO 3 reaching only CHARGE, no maker's names left.
            CHECK (rig.sampled == nullptr);
            REQUIRE (rig.sfz.size() == 1);
            CHECK (fromAny (rig.sfz.at (0), { &libraries::zamplerTrickster(), &libraries::zamplerMatriark() }));
            CHECK (rig.parameters.at (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK (r.destination == ParamIDs::overchargeCharge);
            for (const auto* word : { "Casio", "Radias", "[", "LD ", "PD ", "BS ", "SY ", "KY ", "FX " })
                CHECK_FALSE (rig.name.contains (word));
            continue;
        }
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "OVERCHARGE");
            CHECK (version->notes.contains ("OVERCHARGE"));
            CHECK (version->parameters.at (ParamIDs::overchargeOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::overchargeCharge) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::overchargeCharge && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library: every setting and route a real one, every instrument there, nothing past it.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        const auto* library = ParagonX1AudioProcessor::libraryOf (s);
        REQUIRE (library != nullptr);
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            CHECK (libraries::libraryFor (ref) == library);
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)   // each macro still moves something (a replaced part's routes went with it)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 47 + 46);   // (1.52.0) and Matriark's leads and keys, from DARK DESCENT
    CHECK (sampled == 3);   // Spire Fanfare, Salon Harpsichord, Heartbreak Piano
}

TEST_CASE ("STOLEN SKY: MACRO 3 is AFTERMATH on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][aftermath]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 29)   // STOLEN SKY: the thirtieth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "AFTERMATH");
            CHECK (version->notes.contains ("AFTERMATH"));
            CHECK (version->parameters.at (ParamIDs::aftermathOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::aftermathSeal) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::aftermathSeal && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library: every setting and route a real one, every instrument there, nothing past it.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        const auto* library = ParagonX1AudioProcessor::libraryOf (s);
        REQUIRE (library != nullptr);
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            CHECK (libraries::libraryFor (ref) == library);
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)   // each macro still moves something (a replaced part's routes went with it)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 51 + 28 - 1);   // (1.79.0) less Retro Tape   // (1.51.0) the bank's own, then Solar Eclipse's 51; (1.62.0) The Legend's basses and keys
    CHECK (sampled == 9);   // five pianos on the Salamander, four on the orchestra
}

TEST_CASE ("DROWNED DECO: five kept presets, then the owner's Neurobass basses as sampled; MACRO 3 SUBMERGE resting at its left; the orchestra's versions are real", "[rigs][expansions][submerge]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 30)   // DROWNED DECO: the thirty-first expansion (rebuilt in 1.24.0)
            continue;
        ++count;
        INFO (rig.name);
        static const char* kept[] { "Chandelier Strings", "Flooding Halls", "Abyssal Choir", "Trench Drone", "Sonar Sweep" };
        if (count <= 5)
        {
            CHECK (rig.name == kept[count - 1]);
            // At MACRO 3's left a kept preset is bit for bit itself without SUBMERGE (each render in a fresh plugin).
            const auto render = [&rig] (bool effect)
            {
                Plugin fresh;
                fresh.load (rig.name);
                if (! effect)
                    fresh.processor.getParameters().getParameter (ParamIDs::submergeOn)->setValueNotifyingHost (0.0f);
                Events e;
                chord (e, 0.0, 2.0, { 57, 60, 64 });
                std::vector<float> left, right;
                fresh.play (3.0, e, &left, &right);
                left.insert (left.end(), right.begin(), right.end());
                return left;
            };
            const auto as = render (true), without = render (false);
            REQUIRE (as.size() == without.size());
            CHECK (std::equal (as.begin(), as.end(), without.begin()));
        }
        else if (count > 91)   // (1.79.0) two Bass Thrill basses less
        {
            // Our own atmospheres (1.76.0): synthesized, no library, MACRO 3 only SUBMERGE.
            CHECK (rig.tags[0] == "Atmos");
            CHECK (rig.sfz.empty());
            CHECK (rig.sampled == nullptr);
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK (r.destination == ParamIDs::submergeDepth);
        }
        else
        {
            // A Neurobass patch as sampled: no stand-in, MACRO 3 only SUBMERGE.
            CHECK (rig.sampled == nullptr);
            REQUIRE (rig.sfz.size() == 1);
            CHECK ((libraries::libraryFor (rig.sfz.at (0)) == &libraries::zamplerNeurobass() || libraries::libraryFor (rig.sfz.at (0)) == &libraries::zamplerBassThrill()));
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK (r.destination == ParamIDs::submergeDepth);
            CHECK_FALSE (rig.name.startsWith ("BS "));
        }
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "SUBMERGE");
            CHECK (version->notes.contains ("SUBMERGE"));
            CHECK (version->parameters.at (ParamIDs::submergeOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::submergeDepth) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::submergeDepth && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library: every setting and route a real one, every instrument there, nothing past it.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        const auto* library = ParagonX1AudioProcessor::libraryOf (s);
        REQUIRE (library != nullptr);
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            CHECK (libraries::libraryFor (ref) == library);
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)   // each macro still moves something (a replaced part's routes went with it)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 26 + 67 + 9 - 2);   // (1.79.0) less Bass Piano and Jazztime Bass   // (1.51.0) and Bass Thrill's 67 (1.76.0: and our nine atmospheres)
    CHECK (sampled == 2);   // Chandelier Strings and Abyssal Choir on the orchestra
}

TEST_CASE ("NEW EDEN: MACRO 3 is LOCKSTEP on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][lockstep]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 31)   // NEW EDEN: the thirty-second expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "LOCKSTEP");
            CHECK (version->notes.contains ("LOCKSTEP"));
            CHECK (version->parameters.at (ParamIDs::lockstepOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::lockstepAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::lockstepAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 34 + 42 - 1);   // (1.78.0) Gamelan Prism to SEVEN KINGDOMS   // (1.52.0) and Trap Empire, and Mystic Voices' pads and FX
    CHECK (sampled == 13);   // (Glass Prayer has none: VCSL's glasses start at D5, under it a chord found nothing)
    CHECK (used.size() == 4);   // VCSL, Sam's Sonor, the orchestra and the Salamander
}

TEST_CASE ("GUNSLINGER: MACRO 3 is CANYON on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][canyon]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 32)   // GUNSLINGER: the thirty-third expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "CANYON");
            CHECK (version->notes.contains ("CANYON"));
            CHECK (version->parameters.at (ParamIDs::canyonOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::canyonAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::canyonAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 10 + 2 + 1);   // (1.78.0) and the twelve-string from RAPTURE   // (1.70.0) Analog Pressure's Wet takes only   // (1.67.0) and Analog Pressure's lonesome side; (1.69.0) Patched Grand's honky-tonks
    CHECK (sampled == 14);   // (the whistle, the heat shimmer, the gallop and the jaw harp are synthesized only)
    CHECK (used.size() == 8);   // the guitars, the archtop, the bass, both banjos, VCSL, the orchestra and the Salamander
}

TEST_CASE ("WETWARE: MACRO 3 is JACK-IN on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][jackin]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0, zampler = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 33)   // MACHINE SUPREMACY: the thirty-fourth expansion
            continue;
        INFO (rig.name);
        if (rig.number > 18)   // (1.51.0) then Electro Titan and Bass Bvrst, as sampled, JACK-IN at 0 on the macro
        {
            ++zampler;
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler Electro Titan}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Bass Bvrst}/")));
            CHECK (rig.parameters.at (ParamIDs::jackinOn) == 1.0f);
            CHECK (rig.parameters.at (ParamIDs::jackinAmount) == 0.0f);
            CHECK (rig.modulation.macroNames[2] == "JACK-IN");
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK (r.destination == ParamIDs::jackinAmount);
            continue;
        }
        ++count;
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "JACK-IN");
            CHECK (version->notes.contains ("JACK-IN"));
            CHECK (version->parameters.at (ParamIDs::jackinOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::jackinAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::jackinAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18);
    CHECK (zampler == 120 - 26 - 2);   // (1.78.0) Djembe and Electric Tabla to SEVEN KINGDOMS   // (1.52.0) Electro Titan less its keys and instruments (PSI STORM's); Bass Bvrst moved too
    CHECK (sampled == 3);   // the choir, the guitar and the beat
    CHECK (used.size() == 3);   // the orchestra, the guitars and the drums
}

TEST_CASE ("LAST DAY: MACRO 3 is SWEEP on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][sweep]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 34)   // LAST DAY: the thirty-fifth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "SWEEP");
            CHECK (version->notes.contains ("SWEEP"));
            CHECK (version->parameters.at (ParamIDs::sweepOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::sweepAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::sweepAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 34 + 53);   // 1.19.0: seven kept, then 27 Castor patches; (1.51.0) Pro-8 52, Prophet-12 1
    CHECK (sampled == 0);   // the strings, the choir and the harp went with the 1.19.0 rebuild
    CHECK (used.empty());
}

TEST_CASE ("CHROMEFURY: MACRO 3 is REDLINE on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][redline]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 13)   // CHROMEFURY: the fourteenth expansion (rebuilt in 0.88.0)
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "REDLINE");
            CHECK (version->notes.contains ("REDLINE"));
            CHECK (version->parameters.at (ParamIDs::redlineOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::redlineThrottle) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::redlineThrottle && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 35 + 30 - 1);   // (1.79.0) less Brute Sticks Pad   // (1.51.0: then Brute Factor and Tremorrr)
    CHECK (sampled == 11);
    CHECK (used.size() == 4);   // the guitars, the orchestra, the organ (VCSL), the drums
}

TEST_CASE ("PLAYGROUND: MACRO 3 is FREEZE TAG on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][freezetag]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 35)   // PLAYGROUND: the thirty-sixth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "FREEZE TAG");
            CHECK (version->notes.contains ("FREEZE TAG"));
            CHECK (version->parameters.at (ParamIDs::freezeOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::freezeAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::freezeAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 62 + 1 + 1);   // (1.78.0) and the music box from RAPTURE   // (1.51.0) and ZA2600's 62; (1.69.0) the toy piano
    CHECK (sampled == 11);
    CHECK (used.size() == 3);   // VCSL, the orchestra, the Salamander
}

TEST_CASE ("HIGHNOON: MACRO 3 is RAGTIME on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][ragtime]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 38)   // HIGHNOON: the thirty-ninth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "RAGTIME");
            CHECK (version->notes.contains ("RAGTIME"));
            CHECK (version->parameters.at (ParamIDs::ragtimeOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::ragtimeAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::ragtimeAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 80 - 1);   // (1.78.0) Synth Bagpipe to SEVEN KINGDOMS   // (1.51.0) the bank's own, then Electric Prophet's 80
    CHECK (sampled == 10);
    CHECK (used.size() == 6);   // the orchestra, Meatbass, the Salamander, the Kay banjo, Shinyguitar, VCSL
}

TEST_CASE ("SEVERED (rebuilt in 0.94.0): MACRO 3 is SORT on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][sort]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 20)   // SEVERED: the twenty-first expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "SORT");
            CHECK (version->notes.contains ("SORT"));
            CHECK (version->parameters.at (ParamIDs::sortOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::sortAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::sortAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 65 + 9 - 1);   // (1.79.0) less Heretic Keys   // (1.51.0) the bank's own, then Ensoniq SQ-1's 65; (1.78.0) Patched Grand's 9
    CHECK (sampled == 11);
    CHECK (used.size() == 4);   // the orchestra, Meatbass, the Salamander, VCSL
}

TEST_CASE ("SLINGBLADE: the owner's Death To The Kore patches as sampled, no stand-ins, MACRO 3 WAH resting at its left", "[rigs][expansions][wah]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto bank = libraries.getChildFile (libraries::zamplerDeathToTheKore().folder);
    const auto rigs = expansionRigs (21);
    REQUIRE (rigs.size() == 67);   // (1.71.0) the 67 the owner starred of 87 (rejectedPresets() has the rest)
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        CHECK (fromAny (ref, { &libraries::zamplerDeathToTheKore(), &libraries::zamplerBassBvrst() }));
        if (bank.isDirectory())
            CHECK (libraries.getChildFile (libraries::libraryFor (ref)->folder).getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::osc (0, "Insert")) == 1.0f);   // bus A
        CHECK (value (ParamIDs::ins (0, "WahOn")) == 1.0f);
        CHECK (value (ParamIDs::ins (0, "WahMix")) == 0.0f);    // at the macro's left, the wah adds nothing
        CHECK (rig.modulation.macroNames[2] == "WAH");
        int mix = 0, pedal = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                mix += r.destination == ParamIDs::ins (0, "WahMix") ? 1 : 0;
                pedal += r.destination == ParamIDs::ins (0, "WahPosition") ? 1 : 0;
                CHECK ((r.destination == ParamIDs::ins (0, "WahMix") || r.destination == ParamIDs::ins (0, "WahPosition")));   // nothing else
            }
        CHECK (mix == 1);
        CHECK (pedal == 1);
        for (const auto* bad : { "S1000", "Formula" })
            CHECK_FALSE (rig.name.contains (bad));
    }
}

TEST_CASE ("STEEL TITANS: MACRO 3 is WOBBLE on every preset, resting at its left", "[rigs][expansions][wobble]")
{
    // 0.97.0: WOBBLE on at AMOUNT 0 (so the macro's left is the preset as built), MACRO 3 only to its AMOUNT.
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 40)   // STEEL TITANS: the forty-second expansion
            continue;
        ++count;
        INFO (rig.name);
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        CHECK (value (ParamIDs::wobbleOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::wobbleAmount, 1.0f) == 0.0f);
        CHECK (rig.modulation.macroNames[2] == "WOBBLE");
        CHECK (rig.notes.contains ("WOBBLE"));
        auto toAmount = false;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::wobbleAmount);
                toAmount = toAmount || r.amount >= 0.7f;
            }
        CHECK (toAmount);
    }
    CHECK (count == 18 + 92 - 2);   // (1.78.0) Da Gong and Koto Strings to SEVEN KINGDOMS   // (1.51.0: then Big Room Synths; EDM Blaster PSI STORM's since 1.52.0)
}

TEST_CASE ("WICKED GAME: MACRO 3 is RUNNER on every preset, every note able to be struck again", "[rigs][expansions][runner]")
{
    // 1.0.0: RUNNER on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 so its
    // fifths are the speeds; every preset keeps some sustain (a note at sustain 0 ends and can't be struck), and an
    // arp keeps an oscillator on the keys for RUNNER to strike.
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 41)   // WICKED GAME: the forty-third expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            const auto value = [&] (const juce::String& id, float otherwise)
            {
                const auto it = version->parameters.find (id);
                return it == version->parameters.end() ? otherwise : it->second;
            };
            CHECK (value (ParamIDs::runnerOn, 0.0f) == 1.0f);
            CHECK (value (ParamIDs::runnerAmount, 1.0f) == 0.0f);
            CHECK (value (ParamIDs::ampSustain, 0.8f) > 0.0f);
            CHECK (version->modulation.macroNames[2] == "RUNNER");
            CHECK (version->notes.contains ("RUNNER"));
            int toAmount = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    CHECK (r.destination == ParamIDs::runnerAmount);
                    CHECK (r.amount == 1.0f);
                    ++toAmount;
                }
            CHECK (toAmount == 1);
            if (value (ParamIDs::arp (0, "On"), 0.0f) > 0.5f)
            {
                auto keys = false;
                for (int o = 0; o < synth::numOscillators; ++o)
                    keys = keys || (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Arp"), 0.0f) < 0.5f);
                CHECK (keys);
            }
        }
    }
    CHECK (count == 18 + 69 - 5);   // (1.78.0) five world instruments to SEVEN KINGDOMS   // (1.51.0) the bank's own, then Layerz's 69
}

TEST_CASE ("PRIME TIME: MACRO 3 is CLOSING IN on every preset and nothing else", "[rigs][expansions][closingin]")
{
    // 1.51.0: CLOSING IN on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and to
    // nothing else; every cycle length used across the synth presets; an arp keeps an oscillator on the keys.
    int count = 0, fatty = 0;
    std::set<int> lengths;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 48)   // PRIME TIME: the fiftieth expansion
            continue;
        INFO (rig.name);
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        CHECK (value (ParamIDs::closeOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::closeAmount, 1.0f) == 0.0f);
        CHECK (rig.modulation.macroNames[2] == "CLOSING IN");
        CHECK (rig.notes.contains ("CLOSING IN"));
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::closeAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
        if (rig.number > 18)   // then Zampler's Fat Fatty and Synth Monsters, as sampled
        {
            ++fatty;
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler Fat Fatty}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Synth Monsters}/")));
            continue;
        }
        ++count;
        lengths.insert (juce::roundToInt (value (ParamIDs::closeLength, 1.0f)));
        CHECK (rig.sampled == nullptr);
        if (value (ParamIDs::arp (0, "On"), 0.0f) > 0.5f)
        {
            auto keys = false;
            for (int o = 0; o < synth::numOscillators; ++o)
                keys = keys || (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Arp"), 0.0f) < 0.5f);
            CHECK (keys);
        }
    }
    CHECK (count == 18);
    CHECK (fatty == 32 + 91 - 23 - 18);   // (1.52.0) Synth Monsters' FX went to MELTDOWN   // (1.77.0) less 17 identical copies   // (1.77.0) and Referee's Whistle
    CHECK (lengths.size() == 3);
}

TEST_CASE ("MIDNIGHT SUN: MACRO 3 is BLOODRUSH on every preset and nothing else", "[rigs][expansions][bloodrush]")
{
    // 1.56.0: BLOODRUSH on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and to
    // nothing else; every pattern used across the synth presets; every preset keeps some sustain (a note at sustain 0
    // ends and can't be struck); an arp keeps an oscillator on the keys.
    int count = 0, sampled = 0;
    std::set<int> patterns;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 49)   // MIDNIGHT SUN: the fifty-first expansion
            continue;
        INFO (rig.name);
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        CHECK (value (ParamIDs::rushOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::rushAmount, 1.0f) == 0.0f);
        CHECK (rig.modulation.macroNames[2] == "BLOODRUSH");
        CHECK (rig.notes.contains ("BLOODRUSH"));
        CHECK (value (ParamIDs::ampSustain, 1.0f) > 0.0f);
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::rushAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
        if (rig.number > 18)
        {
            ++sampled;
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler Deluxe Houze Junkie}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Deephouse Factory}/")));
            continue;
        }
        ++count;
        patterns.insert (juce::roundToInt (value (ParamIDs::rushPattern, 0.0f)));
        CHECK (rig.sampled == nullptr);
        if (value (ParamIDs::arp (0, "On"), 0.0f) > 0.5f)
        {
            auto keys = false;
            for (int o = 0; o < synth::numOscillators; ++o)
                keys = keys || (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Arp"), 0.0f) < 0.5f);
            CHECK (keys);
        }
    }
    CHECK (count == 18);
    CHECK (sampled == 62 + 43 - 1);   // (1.77.0) less 1 identical copy
    CHECK (patterns.size() == 4);
}

TEST_CASE ("ARCHETYPE: MACRO 3 is SIDEKICK on every preset and nothing else", "[rigs][expansions][sidekick]")
{
    // 1.67.0: SIDEKICK on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and
    // nothing else; every pattern used by the bank's own.
    int count = 0;
    std::set<int> patterns;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 51)   // ARCHETYPE: the fifty-second expansion
            continue;
        ++count;
        INFO (rig.name);
        const auto value = [&rig] (const char* id, float otherwise) { const auto i = rig.parameters.find (id); return i == rig.parameters.end() ? otherwise : i->second; };
        CHECK (value (ParamIDs::kickOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::kickAmount, 1.0f) == 0.0f);
        CHECK (rig.modulation.macroNames[2] == "SIDEKICK");
        CHECK (rig.notes.contains ("SIDEKICK"));
        int macro3 = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                ++macro3;
                CHECK (r.destination == ParamIDs::kickAmount);
                CHECK (r.amount == 1.0f);
            }
        CHECK (macro3 == 1);
        if (rig.number <= 18)
            patterns.insert ((int) value (ParamIDs::kickPattern, 0.0f));
    }
    CHECK (count == 18 + 43 + 44 - 16);   // (1.77.0) less 16 identical copies
    CHECK (patterns.size() == 4);
}

TEST_CASE ("BALANCE: MACRO 3 is DUST on every preset and nothing else; three risers and three downshifters", "[rigs][expansions][dust]")
{
    // 1.63.0: DUST on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and to
    // nothing else; the risers' PITCH envelopes end above the note. 1.77.0: the owner kept 6 synth presets and the three
    // risers (the downshifters went), so three of the four WHENs are used.
    int count = 0, sampled = 0, risers = 0, downs = 0;
    std::set<int> whens;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 50)   // BALANCE: the fifty-first expansion
            continue;
        INFO (rig.name);
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        CHECK (value (ParamIDs::dustOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::dustAmount, 1.0f) == 0.0f);
        CHECK (rig.modulation.macroNames[2] == "DUST");
        CHECK (rig.notes.contains ("DUST"));
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::dustAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
        if (rig.tags.contains ("The Icon") || rig.tags.contains ("Maxifreak"))
        {
            ++sampled;
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler The Icon}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler MaxiFreak}/")));
            continue;
        }
        ++count;
        whens.insert (juce::roundToInt (value (ParamIDs::dustWhen, 1.0f)));
        CHECK (rig.sampled == nullptr);
        if (rig.tags.contains ("Riser") || rig.tags.contains ("Downshifter"))
        {
            CHECK (value (ParamIDs::pitchEnvOn, 0.0f) == 1.0f);
            REQUIRE (rig.modulation.pitchEnvelope.points.size() >= 2);
            const auto end = rig.modulation.pitchEnvelope.points.back().y;
            if (rig.tags.contains ("Riser"))
            {
                ++risers;
                CHECK (end > 0.5f);
            }
            else
            {
                ++downs;
                CHECK (end < 0.5f);
            }
        }
        if (value (ParamIDs::arp (0, "On"), 0.0f) > 0.5f)
        {
            auto keys = false;
            for (int o = 0; o < synth::numOscillators; ++o)
                keys = keys || (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Arp"), 0.0f) < 0.5f);
            CHECK (keys);
        }
    }
    CHECK (count == 9);
    CHECK (sampled == 27 + 35);
    CHECK (risers == 3);
    CHECK (downs == 0);
    CHECK (whens.size() == 3);
}

TEST_CASE ("RAPTURE: MACRO 3 is SEVEN SEALS on every preset and nothing else", "[rigs][expansions][sevenseals]")
{
    // 1.64.0: SEVEN SEALS on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and
    // to nothing else; the three columns each six presets; the arps keep a keys layer.
    int count = 0, sampled = 0;
    std::map<juce::String, int> columns;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 26)   // RAPTURE: EPIC 88's place since 1.65.0
            continue;
        INFO (rig.name);
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        CHECK (value (ParamIDs::sealsOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::sealsAmount, 1.0f) == 0.0f);
        CHECK (rig.modulation.macroNames[2] == "SEALS");
        CHECK (rig.notes.contains ("SEVEN SEALS"));
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::sealsAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
        if (rig.number > 18)
        {
            ++sampled;
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler Dark Orchestra}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Fractured Symphony}/")
                    || rig.sfz.at (0).startsWith ("{sfz:Zampler Trap Orchestra}/")));   // (1.78.0) two leads from PANGEA
            continue;
        }
        ++count;
        CHECK (rig.sampled == nullptr);
        for (const auto* column : { "The Vanishing", "The Tribulation", "The Return" })
            columns[column] += rig.tags.contains (column) ? 1 : 0;
        if (value (ParamIDs::arp (0, "On"), 0.0f) > 0.5f)
        {
            auto keys = false;
            for (int o = 0; o < synth::numOscillators; ++o)
                keys = keys || (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Arp"), 0.0f) < 0.5f);
            CHECK (keys);
        }
    }
    CHECK (count == 18);
    CHECK (sampled == 36 + 74 + 2 - 29 - 1);   // (1.79.0) less Dark Bass   // (1.78.0) less the 29 moved where they fit   // (1.78.0) Dark Orchestra, Fractured Symphony and Trap Orchestra's two leads
    CHECK (columns["The Vanishing"] == 6);
    CHECK (columns["The Tribulation"] == 6);
    CHECK (columns["The Return"] == 6);
}

TEST_CASE ("MACHINE SUPREMACY (was CYBERDYNE): MACRO 3 is RELENTLESS on every preset, both rhythms used, every note able to be struck", "[rigs][expansions][relentless]")
{
    // 1.42.0: RELENTLESS on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and to
    // nothing else; both PATTERNs used across the bank; every preset keeps some sustain (a note at sustain 0 ends and
    // can't be struck), and an arp keeps an oscillator on the keys for RELENTLESS to strike.
    int count = 0, brute = 0;
    std::set<int> patterns;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 47)   // CYBERDYNE: the forty-ninth expansion
            continue;
        INFO (rig.name);
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        if (rig.number > 18)   // 1.43.0: then Zampler's Brute Matrix, as sampled, RELENTLESS at 0 on the macro
        {
            ++brute;
            CHECK ((rig.sfz.at (0).startsWith ("{sfz:Zampler Brute Matrix}/") || rig.sfz.at (0).startsWith ("{sfz:Zampler Magnificent Seven}/")));
            CHECK (value (ParamIDs::relentlessOn, 0.0f) == 1.0f);
            CHECK (value (ParamIDs::relentlessAmount, 1.0f) == 0.0f);
            CHECK (rig.modulation.macroNames[2] == "RELENTLESS");
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK (r.destination == ParamIDs::relentlessAmount);
            continue;
        }
        ++count;
        CHECK (value (ParamIDs::relentlessOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::relentlessAmount, 1.0f) == 0.0f);
        CHECK (value (ParamIDs::ampSustain, 0.8f) > 0.0f);
        patterns.insert (juce::roundToInt (value (ParamIDs::relentlessPattern, 0.0f)));
        CHECK (rig.modulation.macroNames[2] == "RELENTLESS");
        CHECK (rig.notes.contains ("RELENTLESS"));
        CHECK (rig.sampled == nullptr);   // synth only (the owner's ask)
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::relentlessAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
        if (value (ParamIDs::arp (0, "On"), 0.0f) > 0.5f)
        {
            auto keys = false;
            for (int o = 0; o < synth::numOscillators; ++o)
                keys = keys || (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Arp"), 0.0f) < 0.5f);
            CHECK (keys);
        }
    }
    CHECK (count == 18);
    CHECK (brute == 51 + 39 - 4);   // Brute Matrix, then (1.51.0) Magnificent Seven (its pads and keys; its leads and basses LIGHTCYCLE's since 1.52.0)   // (1.77.0) less four lead/pad twins
    CHECK (patterns == std::set<int> { 0, 1 });
}

TEST_CASE ("NIGHT REIGN: MACRO 3 is ORNAMENT on every preset, in D harmonic minor, its versions too", "[rigs][expansions][ornament]")
{
    // 1.6.0: ORNAMENT on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and
    // to nothing else; every preset in D harmonic minor. The choir versions hold their notes (SFZ HOLD).
    int count = 0, choir = 0, held = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 43)   // NIGHT REIGN: the forty-fifth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            const auto value = [&] (const juce::String& id, float otherwise)
            {
                const auto it = version->parameters.find (id);
                return it == version->parameters.end() ? otherwise : it->second;
            };
            CHECK (value (ParamIDs::ornOn, 0.0f) == 1.0f);
            CHECK (value (ParamIDs::ornAmount, 1.0f) == 0.0f);
            CHECK (value (ParamIDs::ornKey, -1.0f) == 2.0f);
            CHECK (juce::roundToInt (value (ParamIDs::ornScale, -1.0f)) == synth::arp::scaleNames.indexOf ("Harmonic Minor"));
            CHECK (version->modulation.macroNames[2] == "ORNAMENT");
            CHECK (version->notes.contains ("ORNAMENT"));
            int toAmount = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    CHECK (r.destination == ParamIDs::ornAmount);
                    CHECK (r.amount == 1.0f);
                    ++toAmount;
                }
            CHECK (toAmount == 1);
            for (const auto& [osc, ref] : version->sfz)
                if (ref.contains ("epic-choir"))
                {
                    ++choir;
                    if (value (ParamIDs::osc (osc, "SfzHold"), 0.0f) > 0.5f)
                        ++held;
                }
        }
    }
    CHECK (count == 18);   // (1.51.0) the bank's own (Fractured Symphony's 74 RAPTURE's since 1.78.0)
    CHECK (choir == 10);   // Cathedral Choir 4, Crypt Requiem 2, Basso Profondo 1, Choir Ostinato 3
    CHECK (held == 7);     // all but the ostinato's short notes
}

TEST_CASE ("SUNTHRONE: MACRO 3 is TALKBACK on every preset, its versions too", "[rigs][expansions][talkback]")
{
    // 1.9.0: TALKBACK on at AMOUNT 0 (the macro's left is the preset as built, the drum silent), MACRO 3 straight to
    // AMOUNT at 1 and to nothing else.
    int count = 0, versions = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 44)   // SUNTHRONE: the forty-sixth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            versions += version != &rig ? 1 : 0;
            const auto value = [&] (const juce::String& id, float otherwise)
            {
                const auto it = version->parameters.find (id);
                return it == version->parameters.end() ? otherwise : it->second;
            };
            CHECK (value (ParamIDs::talkOn, 0.0f) == 1.0f);
            CHECK (value (ParamIDs::talkAmount, 1.0f) == 0.0f);
            CHECK (version->modulation.macroNames[2] == "TALKBACK");
            CHECK (version->notes.contains ("TALKBACK"));
            int toAmount = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    CHECK (r.destination == ParamIDs::talkAmount);
                    CHECK (r.amount == 1.0f);
                    ++toAmount;
                }
            CHECK (toAmount == 1);
        }
    }
    CHECK (count == 18 + 78 + 12 + 26 + 15 - 1);   // (1.79.0) less Static Triangle Wide   // (1.78.0) and Trap Orchestra's 15 electronic patches from PANGEA   // (1.51.0) the bank's own, then Earthen Rituals 78 and House Ignition 12; (1.69.0) Trap Orchestra's 26
    CHECK (versions == 3);   // Throne Room, Court Drum Bass, Kora Court
}

TEST_CASE ("GAME OVER: MACRO 3 is CARTRIDGE on every preset, its versions too", "[rigs][expansions][cartridge]")
{
    // 1.10.0: CARTRIDGE on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and to
    // nothing else.
    int count = 0, versions = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 45)   // GAME OVER: the forty-seventh expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            versions += version != &rig ? 1 : 0;
            const auto value = [&] (const juce::String& id, float otherwise)
            {
                const auto it = version->parameters.find (id);
                return it == version->parameters.end() ? otherwise : it->second;
            };
            CHECK (value (ParamIDs::cartOn, 0.0f) == 1.0f);
            CHECK (value (ParamIDs::cartAmount, 1.0f) == 0.0f);
            CHECK (version->modulation.macroNames[2] == "CARTRIDGE");
            CHECK (version->notes.contains ("CARTRIDGE"));
            int toAmount = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    CHECK (r.destination == ParamIDs::cartAmount);
                    CHECK (r.amount == 1.0f);
                    ++toAmount;
                }
            CHECK (toAmount == 1);
        }
    }
    CHECK (count == 18 + 66 + 42 - 1);   // (1.45.0) the 18, then Amiga Flashback; (1.51.0) then LoFi EDM   // (1.77.0) less 1 identical copy
    CHECK (versions == 2);   // Fuzz Hook, Garage Pluck
}

TEST_CASE ("RONIN: MACRO 3 is PRESS on every preset, in D in, its versions too", "[rigs][expansions][press]")
{
    // 1.3.0: PRESS on at AMOUNT 0 (the macro's left is the preset as built), MACRO 3 straight to AMOUNT at 1 and to
    // nothing else; every preset in D "in" (the koto's scale).
    int count = 0, koto = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 42)   // RONIN: the forty-fourth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            const auto value = [&] (const juce::String& id, float otherwise)
            {
                const auto it = version->parameters.find (id);
                return it == version->parameters.end() ? otherwise : it->second;
            };
            CHECK (value (ParamIDs::pressOn, 0.0f) == 1.0f);
            CHECK (value (ParamIDs::pressAmount, 1.0f) == 0.0f);
            CHECK (value (ParamIDs::pressKey, -1.0f) == 2.0f);
            CHECK (juce::roundToInt (value (ParamIDs::pressScale, -1.0f)) == synth::arp::scaleNames.indexOf ("In"));
            CHECK (version->modulation.macroNames[2] == "PRESS");
            CHECK (version->notes.contains ("PRESS"));
            int toAmount = 0;
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                {
                    CHECK (r.destination == ParamIDs::pressAmount);
                    CHECK (r.amount == 1.0f);
                    ++toAmount;
                }
            CHECK (toAmount == 1);
            for (const auto& [osc, ref] : version->sfz)
                if (ref.contains ("Ui_KOTO"))
                    ++koto;
        }
    }
    CHECK (count == 18 + 63);   // (1.51.0: then Nordic Nature)
    CHECK (koto == 4);   // the koto presets' versions: Court Koto, War Koto, Plum Blossom, Falling Petal
}

TEST_CASE ("OFFWORLD: two lines in every preset, MACRO 3 LINES moving only line II", "[rigs][expansions][filter2]")
{
    // 0.96.0: line I through FILTER 1, line II through FILTER 2 (0.96.0), each with a LOW CUT; LINES detunes line II
    // further and brings it up, and nothing else.
    int count = 0, overheim = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 39 || ! (rig.tags.contains ("Offworld") || rig.tags.contains ("Enter The Overheim")))
            continue;   // (1.60.0) OFFWORLD's presets, in ORIGIN now
        ++count;
        INFO (rig.name);
        if (rig.tags.contains ("Enter The Overheim") || rig.tags.contains ("Explorer"))   // (1.51.0) as sampled: MACRO 3 LINES is LEGION, at rest
        {
            ++overheim;
            CHECK (rig.modulation.macroNames[2] == "LINES");
            CHECK (rig.parameters.at (ParamIDs::legionOn) == 1.0f);
            CHECK (rig.parameters.at (ParamIDs::legionSize) == 0.0f);
            for (const auto& r : rig.modulation.routes)
                if (r.source == "macro3")
                    CHECK (r.destination == ParamIDs::legionSize);
            continue;
        }
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        CHECK (value (ParamIDs::fltOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::flt2On, 0.0f) == 1.0f);
        CHECK (rig.modulation.macroNames[2] == "LINES");
        CHECK (rig.notes.contains ("LINES"));
        std::set<int> lineTwo;
        for (int o = 0; o < ParamIDs::numOscillators; ++o)
            if (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) > 0.5f && value (ParamIDs::osc (o, "Filter2"), 0.0f) > 0.5f)
                lineTwo.insert (o);
        CHECK_FALSE (lineTwo.empty());
        bool detunes = false;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                INFO (r.destination);
                auto onLineTwo = false;
                for (const auto o : lineTwo)
                    onLineTwo = onLineTwo || r.destination == ParamIDs::osc (o, "Fine") || r.destination == ParamIDs::osc (o, "Volume");
                CHECK (onLineTwo);
                detunes = detunes || r.destination.endsWith ("Fine");
            }
        CHECK (detunes);
    }
    CHECK (count == 18 + 35 - 1);   // (1.60.0) Enter The Overheim's basses and keys (its leads, pads and FX NEON RAIN's)   // (1.77.0) less 1 identical copy
    CHECK (overheim == 34);   // (1.77.0) less 1 identical copy
}

TEST_CASE ("ORIGIN: pure synth in the spirit of Supersaw Lead and Unison Strings, MACRO 3 WIDTH", "[rigs][expansions]")
{
    // 0.95.0: one or two oscillators of the plain waves, the movement from unison and vibrato, no effects but the
    // reverb and delay MACRO 2 brings in, and MACRO 3 only opening the unison up.
    int count = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 39)   // ORIGIN: the fortieth expansion
            continue;
        if (rig.tags.contains ("Offworld") || rig.tags.contains ("Classic") || rig.tags.contains ("Enter The Overheim"))
            continue;   // (1.60.0) OFFWORLD's and bank A's presets, kept as they were
        ++count;
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        CHECK (rig.modulation.macroNames[2] == "WIDTH");
        CHECK (rig.notes.contains ("WIDTH"));
        const auto value = [&] (const juce::String& id, float otherwise)
        {
            const auto it = rig.parameters.find (id);
            return it == rig.parameters.end() ? otherwise : it->second;
        };
        int oscillators = 0;
        for (int o = 0; o < ParamIDs::numOscillators; ++o)
        {
            if (value (ParamIDs::osc (o, "On"), o == 0 ? 1.0f : 0.0f) < 0.5f)
                continue;
            ++oscillators;
            const auto wave = (int) value (ParamIDs::osc (o, "Wave"), (float) synth::OscWave::saw);
            CHECK ((wave == (int) synth::OscWave::saw || wave == (int) synth::OscWave::pulse
                    || wave == (int) synth::OscWave::triangle || wave == (int) synth::OscWave::sine));
            for (const auto* setting : { "SyncAmount", "FmAmount", "AmAmount", "Skew", "Pinch", "Formant", "Crush" })
                CHECK (value (ParamIDs::osc (o, setting), 0.0f) == 0.0f);
        }
        CHECK (oscillators >= 1);
        CHECK (oscillators <= 2);
        for (int k = 0; k < 4; ++k)
            CHECK (value (ParamIDs::shp (k, "On"), 0.0f) == 0.0f);
        // The effects: only the reverb and delay, both at 0 until MACRO 2 SPACE.
        CHECK (value (ParamIDs::reverbMix, 0.0f) == 0.0f);
        CHECK (value (ParamIDs::delayMix, 0.0f) == 0.0f);
        for (const auto* id : { ParamIDs::modOn, ParamIDs::mod2On, ParamIDs::lofiOn, ParamIDs::voiceOn })
            CHECK (value (id, 0.0f) == 0.0f);
        bool wide = false;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK ((r.destination.endsWith ("UniDetune") || r.destination.endsWith ("UniSpread")));
                wide = wide || r.destination.endsWith ("UniDetune");
            }
        CHECK (wide);
    }
    CHECK (count == 18);
}

TEST_CASE ("DARK DESCENT: MACRO 3 is GEARWORKS on every preset, resting at its left; the libraries' versions are real", "[rigs][expansions][gearworks]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 37)   // DARK DESCENT: the thirty-eighth expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "GEARWORKS");
            CHECK (version->notes.contains ("GEARWORKS"));
            CHECK (version->parameters.at (ParamIDs::gearOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::gearAmount) == 0.0f);
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::gearAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 70 + 21 - 29 - 1);   // (1.79.0) less Metalhead Pad   // (1.51.0: then all of Zampler's Dark Modular, and Matriark's basses: 1.52.0)   // (1.77.0) less the 29 dry takes
    CHECK (sampled == 5);
    CHECK (used.size() == 5);   // the orchestra, Meatbass, VCSL, the Salamander, Black And Green Guitars
}

TEST_CASE ("FINAL DIVIDE: MACRO 3 is CROSSROADS on every preset, resting at its left, in E minor; the libraries' versions are real", "[rigs][expansions][crossroads]")
{
    ParagonX1AudioProcessor processor;
    int count = 0, sampled = 0;
    std::set<const libraries::Library*> used;
    for (const auto& rig : makeExpansionRigs())
    {
        if (rig.bank != Rig::numBanks + 36)   // FINAL DIVIDE: the thirty-seventh expansion
            continue;
        ++count;
        INFO (rig.name);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            if (version == nullptr)
                continue;
            CHECK (version->modulation.macroNames[2] == "CROSSROADS");
            CHECK (version->notes.contains ("CROSSROADS"));
            CHECK (version->parameters.at (ParamIDs::crossOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::crossAmount) == 0.0f);
            CHECK (version->parameters.at (ParamIDs::crossKey) == 4.0f);   // E (minor): the bank's key
            CHECK (std::any_of (version->modulation.routes.begin(), version->modulation.routes.end(), [] (const auto& r)
                                { return r.source == "macro3" && r.destination == ParamIDs::crossAmount && r.amount >= 0.5f; }));
        }
        if (rig.sampled == nullptr)
            continue;
        // The version on a library (0.81.0: one or more): every setting and route a real one, every instrument known.
        ++sampled;
        const auto& s = *rig.sampled;
        CHECK (s.name == rig.name);
        CHECK (s.sampled == nullptr);
        CHECK (s.notes.length() > 100);
        REQUIRE_FALSE (s.sfz.empty());
        for (const auto& [osc, ref] : s.sfz)
        {
            INFO (ref);
            const auto* library = libraries::libraryFor (ref);
            REQUIRE (library != nullptr);
            used.insert (library);
            CHECK (s.notes.contains (library->name));
            CHECK (s.parameters.at (ParamIDs::osc (osc, "Wave")) == (float) synth::OscWave::sfz);
            if (osc > 0)   // (oscillator 1 is on by default)
                CHECK (s.parameters.at (ParamIDs::osc (osc, "On")) == 1.0f);
        }
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            const auto range = parameter->getNormalisableRange();
            CHECK (value >= range.start);
            CHECK (value <= range.end);
        }
        for (const auto& r : s.modulation.routes)
        {
            INFO (r.source << " -> " << r.destination);
            CHECK (synth::mod::sourceFromId (r.source) != synth::mod::Source::none);
            CHECK (ModDestinations::find (r.destination) != nullptr);
        }
        for (int m = 0; m < 3; ++m)
            CHECK (std::any_of (s.modulation.routes.begin(), s.modulation.routes.end(),
                                [&] (const ModRouteData& r) { return r.source == "macro" + juce::String (m + 1); }));
    }
    CHECK (count == 18 + 15 + 11 + 3);   // (1.70.0) Analog Pressure's Wet takes only   // (1.51.0) the bank's own, then Glamour's 15; (1.67.0) Analog Pressure's 22; (1.69.0) three pianos
    CHECK (sampled == 5);
    CHECK (used.size() == 5);   // Shinyguitar, the orchestra, Meatbass, VCSL, the Kay banjo
}

TEST_CASE ("PANGEA's pianos moved out (1.78.0): EPIC 88's thirteen in LAST LIGHT with MACRO 3 GRAVITY resting at its left, bank A's Salamander pianos at ORIGIN's end, Patched Grand in SEVERED", "[rigs][expansions][blackhole]")
{
    ParagonX1AudioProcessor processor;
    static const char* kept[] { "Lone Melody", "Octave Theme", "Halo Lead", "Piano Over Strings", "Reverse Swell",
                                "Cathedral Air", "Low Drone Piano", "Intimate Felt", "Concert Hall Grand", "Epic Grand",
                                "Rising Ostinato", "Cascading Light", "Detuned Upright" };
    int count = 0, classic = 0, patched = 0;
    const auto origin = expansionRigs (39);
    for (size_t i = 0; i < origin.size(); ++i)
        if (origin[i].tags.contains ("Classic") && origin[i].sfz.count (0) > 0)
        {
            // Bank A's Salamander pianos: the last of ORIGIN, as they were.
            ++classic;
            CHECK (i >= origin.size() - 6);
            CHECK (libraries::libraryFor (origin[i].sfz.at (0)) == &libraries::salamanderGrand());
        }
    for (const auto& rig : expansionRigs (20))
        if (! rig.sfz.empty() && libraries::libraryFor (rig.sfz.begin()->second) == &libraries::zamplerPatchedGrand())
        {
            ++patched;
            CHECK (rig.modulation.macroNames[2] == "SORT");
            CHECK (rig.parameters.at (ParamIDs::sortAmount) == 0.0f);
        }
    for (const auto& rig : expansionRigs (5))
    {
        if (std::find_if (std::begin (kept), std::end (kept), [&rig] (const char* n) { return rig.name == n; }) == std::end (kept))
            continue;
        INFO (rig.name);
        CHECK (rig.name == kept[count]);
        ++count;
        {
            // At MACRO 3's left a moved piano is bit for bit itself without the haze (each render in a fresh plugin).
            const auto render = [&rig] (bool effect)
            {
                Plugin fresh;
                fresh.load (rig.name);
                if (! effect)
                    fresh.processor.getParameters().getParameter (ParamIDs::blackholeOn)->setValueNotifyingHost (0.0f);
                Events e;
                chord (e, 0.0, 2.0, { 57, 60, 64 });
                std::vector<float> left, right;
                fresh.play (3.0, e, &left, &right);
                left.insert (left.end(), right.begin(), right.end());
                return left;
            };
            const auto as = render (true), without = render (false);
            REQUIRE (as.size() == without.size());
            CHECK (std::equal (as.begin(), as.end(), without.begin()));
            CHECK (std::any_of (as.begin(), as.end(), [] (float v) { return std::abs (v) > 0.001f; }));
        }
        REQUIRE (rig.sampled != nullptr);
        for (const auto* version : { &rig, rig.sampled.get() })
        {
            CHECK (version->number == rig.number);
            CHECK (version->modulation.macroNames[2] == "GRAVITY");
            CHECK (version->notes.contains ("GRAVITY"));
            CHECK_FALSE (version->notes.contains ("BLOOM"));
            CHECK (version->parameters.count (ParamIDs::bloomOn) == 0);
            CHECK (version->parameters.at (ParamIDs::blackholeOn) == 1.0f);
            CHECK (version->parameters.at (ParamIDs::blackholeMix) == 0.0f);
            for (const auto& r : version->modulation.routes)
                if (r.source == "macro3")
                    CHECK ((r.destination == ParamIDs::blackholeMix || r.destination == ParamIDs::blackholeHold));
        }
        const auto& s = *rig.sampled;
        CHECK (rig.sfz.empty());   // the synthesized piano: no samples
        CHECK (ParagonX1AudioProcessor::libraryOf (s) == &libraries::salamanderGrand());
        for (const auto& [id, value] : s.parameters)
        {
            INFO (id);
            auto* parameter = dynamic_cast<juce::RangedAudioParameter*> (processor.getParameters().getParameter (id));
            REQUIRE (parameter != nullptr);
            CHECK (value >= parameter->getNormalisableRange().start);
            CHECK (value <= parameter->getNormalisableRange().end);
        }
    }
    CHECK (count == 13);
    CHECK (classic == 6);
    CHECK (patched == 9);
    for (const auto& rig : expansionRigs (27))   // PANGEA keeps only the orchestra
    {
        INFO (rig.name);
        CHECK_FALSE (rig.tags.contains ("Classic"));
        CHECK_FALSE (rig.tags.contains ("Patched Grand"));
        CHECK_FALSE (rig.tags.contains ("Revenge Of The Maya Gods"));
    }
}

TEST_CASE ("HELLFORGE: the owner's Viral Injection patches as sampled, no stand-ins, MACRO 3 DESTROY resting at its left", "[rigs][expansions][infernal]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto bank = libraries.getChildFile (libraries::zamplerViralInjection().folder);
    const auto rigs = expansionRigs (1);
    REQUIRE (rigs.size() == 27 + 66 - 1);   // (1.52.0) and Bass Bvrst's basses and pad   // (1.77.0) less UAC Protocol 880088
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        CHECK (fromAny (ref, { &libraries::zamplerViralInjection(), &libraries::zamplerBassBvrst() }));
        if (bank.isDirectory())
            CHECK (libraries.getChildFile (libraries::libraryFor (ref)->folder).getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::delayOn) == 1.0f);
        CHECK (value (ParamIDs::reverbOn) == 1.0f);
        CHECK (value (ParamIDs::infernalOn) == 1.0f);
        CHECK (value (ParamIDs::infernalMix) == 0.0f);   // at the macro's left, nothing added
        CHECK (rig.modulation.macroNames[2] == "DESTROY");
        int mix = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination.startsWith ("infernal"));
                mix += r.destination == ParamIDs::infernalMix ? 1 : 0;
            }
        CHECK (mix == 1);
    }
}

namespace
{
    // A stand-in for a bought bank: a one-second sine and an SFZ for every patch its presets name (the real bank
    // isn't in the repository). Not written when the real one is linked in from PARAGON_LIBRARIES.
    void writeStandInBank (const juce::File& libraries, const libraries::Library& library, const std::vector<Rig>& rigs)
    {
        // (1.52.0) A pack can be shared by two expansions (by type): called once for each, it adds the second's.
        const auto folder = libraries.getChildFile (library.folder);
        folder.createDirectory();
        if (! folder.getChildFile ("sine.wav").existsAsFile())
        {
            juce::WavAudioFormat wav;
            std::unique_ptr<juce::OutputStream> out (folder.getChildFile ("sine.wav").createOutputStream().release());
            auto writer = wav.createWriterFor (out, juce::AudioFormatWriterOptions{}.withSampleRate (48000.0).withNumChannels (1).withBitsPerSample (24));
            juce::AudioBuffer<float> buffer (1, 48000);
            for (int i = 0; i < 48000; ++i)
                buffer.setSample (0, i, 0.5f * (float) std::sin (juce::MathConstants<double>::twoPi * 220.0 * i / 48000.0) * (1.0f - (float) i / 48000.0f));
            writer->writeFromAudioSampleBuffer (buffer, 0, 48000);
        }
        for (const auto& rig : rigs)
            for (const auto& [osc, ref] : rig.sfz)
            {
                if (! ref.startsWith ("{sfz:" + juce::String (library.folder) + "}"))
                    continue;   // another pack's patch in the same bank
                // (1.51.0) A pack's patches can sit a folder down (Brute Factor's "Zampler BruteFactor"): the sine beside them.
                const auto sfz = folder.getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false));
                if (! sfz.getParentDirectory().getChildFile ("sine.wav").existsAsFile())
                {
                    sfz.getParentDirectory().createDirectory();
                    folder.getChildFile ("sine.wav").copyFileTo (sfz.getParentDirectory().getChildFile ("sine.wav"));
                }
                sfz.replaceWithText ("<region> sample=sine.wav lokey=0 hikey=127 pitch_keycenter=57\n");
            }
    }
}

// (1.72.0) In six parts, each its own test case, so the parallel test runner (tools/run_tests.py) can spread them:
// as one case it took 21 minutes alone and held the whole run up. The banks are shared out by size.
struct ZamplerTestBank { int expansion; const libraries::Library* library; std::vector<juce::String> without; };

// Every Zampler pack an expansion plays, with the settings that take its MACRO 3 effect out altogether.
static const std::vector<ZamplerTestBank>& zamplerTestBanks()
{
    static const std::vector<ZamplerTestBank> banks { { 1, &libraries::zamplerViralInjection(), { ParamIDs::infernalOn } },
                         { 4, &libraries::zamplerStarwave(), { ParamIDs::trailOn } },
                         { 16, &libraries::zamplerPolarFox(), { ParamIDs::overchargeOn } },
                         { 21, &libraries::zamplerDeathToTheKore(), { ParamIDs::osc (0, "Insert"), ParamIDs::ins (0, "WahOn") } },
                         { 25, &libraries::zamplerTranceFuture(), { ParamIDs::echoOn } },
                         { 2, &libraries::zamplerStringTheory(), { ParamIDs::afterglowOn } },
                         { 46, &libraries::zamplerAenigma(), { ParamIDs::spectreOn } },
                         { 34, &libraries::zamplerCastor(), { ParamIDs::sweepOn } },
                         { 0, &libraries::zamplerAlphaJuno(), { ParamIDs::blackholeOn } },
                         { 28, &libraries::zamplerTrickster(), { ParamIDs::overchargeOn } },
                         { 20, &libraries::zamplerPatchedGrand(), { ParamIDs::sortOn } },   // SEVERED since 1.78.0 (PANGEA's before)
                         { 27, &libraries::zamplerGrandConcertHarp(), { ParamIDs::bloomOn } },   // (1.65.0) MAESTRO's harps
                         { 30, &libraries::zamplerNeurobass(), { ParamIDs::submergeOn } },
                         { 15, &libraries::zamplerAlchemist(), { ParamIDs::trailOn } },
                         { 10, &libraries::zamplerTitanium(), { ParamIDs::leviathanOn } },
                         { 17, &libraries::zamplerSynthia(), { ParamIDs::infernalOn } },
                         { 5, &libraries::zamplerTheLegend(), { ParamIDs::blackholeOn } },       // LAST LIGHT (1.40.0): two packs
                         { 5, &libraries::zamplerEternalDrones(), { ParamIDs::blackholeOn } },
                         { 46, &libraries::zamplerHarmonyOfRealms(), { ParamIDs::spectreOn } },  // SANCTUM (1.52.0; SANDSEA's until then)
                         { 3, &libraries::zamplerOasisOfPercussion(), { ParamIDs::polyOn } },
                         { 3, &libraries::vikingSandDune(), { ParamIDs::polyOn } },   // SANDSEA (1.57.0): the owner's SAND DUNE
                         // HARDWIRED (1.41.0): three packs, SCRATCH or FLIP (switching off the one that isn't on changes nothing)
                         { 6, &libraries::zamplerAnalogWarrior(), { ParamIDs::scratchOn, ParamIDs::flipOn } },
                         { 25, &libraries::zamplerCorrosive(), { ParamIDs::echoOn } },   // HYPERDRIVE (1.52.0; HARDWIRED's until then)
                         { 25, &libraries::zamplerTrnstr(), { ParamIDs::echoOn } },
                         { 8, &libraries::zamplerModel1978(), { ParamIDs::proximityOn } },   // NEGATIVE SPACE (1.43.0)
                         { 47, &libraries::zamplerBruteMatrix(), { ParamIDs::relentlessOn } },   // CYBERDYNE (1.43.0)
                         { 48, &libraries::zamplerFatFatty(), { ParamIDs::closeOn } },          // PRIME TIME (1.51.0)
                         { 48, &libraries::zamplerSynthMonsters(), { ParamIDs::closeOn } },
                         { 49, &libraries::zamplerDeluxeHouzeJunkie(), { ParamIDs::rushOn } },   // MIDNIGHT SUN (1.56.0)
                         { 49, &libraries::zamplerDeephouseFactory(), { ParamIDs::rushOn } },
                         { 50, &libraries::zamplerTheIcon(), { ParamIDs::dustOn } },   // BALANCE (1.63.0)
                         { 50, &libraries::zamplerMaxifreak(), { ParamIDs::dustOn } },
                         { 26, &libraries::zamplerDarkOrchestra(), { ParamIDs::sealsOn } },   // RAPTURE (1.64.0; 26 since 1.65.0)
                         { 27, &libraries::zamplerHybridOrchestra(), { ParamIDs::legionOn } },   // PANGEA since 1.78.0
                         { 23, &libraries::zamplerSynthMonsters(), { ParamIDs::infernalOn } },   // its FX: MELTDOWN (1.52.0)
                         { 18, &libraries::zamplerBlackHole(), { ParamIDs::colossusOn } },      // DUSTFALL (1.51.0)
                         { 33, &libraries::zamplerElectroTitan(), { ParamIDs::jackinOn } },     // MACHINE SUPREMACY (1.51.0)
                         { 16, &libraries::zamplerElectroTitan(), { ParamIDs::overchargeOn } },  // its keys: PSI STORM (1.52.0)
                         { 1, &libraries::zamplerBassBvrst(), { ParamIDs::infernalOn } },      // its basses: HELLFORGE (1.52.0)
                         { 21, &libraries::zamplerBassBvrst(), { ParamIDs::osc (0, "Insert"), ParamIDs::ins (0, "WahOn") } },   // its leads: SLINGBLADE
                         { 37, &libraries::zamplerDarkModular(), { ParamIDs::gearOn } },       // DARK DESCENT (1.51.0)
                         { 39, &libraries::zamplerEnterTheOverheim(), { ParamIDs::legionOn } }, // OFFWORLD (1.51.0; ORIGIN's since 1.60.0)
                         { 0, &libraries::zamplerEnterTheOverheim(), { ParamIDs::blackholeOn } },   // its leads, pads and FX: NEON RAIN (1.60.0)
                         { 13, &libraries::zamplerBruteFactor(), { ParamIDs::redlineOn } },    // CHROMEFURY (1.51.0)
                         { 13, &libraries::zamplerTremorrr(), { ParamIDs::redlineOn } },
                         { 40, &libraries::zamplerBigRoomSynths(), { ParamIDs::wobbleOn } },  // STEEL TITANS (1.51.0)
                         { 16, &libraries::zamplerEdmBlaster(), { ParamIDs::overchargeOn } },  // PSI STORM (1.52.0)
                         { 45, &libraries::zamplerLofiEdm(), { ParamIDs::cartOn } },          // GAME OVER (1.51.0)
                         { 42, &libraries::zamplerNordicNature(), { ParamIDs::pressOn } },    // RONIN (1.51.0)
                         { 31, &libraries::zamplerTrapEmpire(), { ParamIDs::lockstepOn } },  // NEW EDEN (1.52.0)
                         { 37, &libraries::zamplerMatriark(), { ParamIDs::gearOn } },
                         { 28, &libraries::zamplerMatriark(), { ParamIDs::overchargeOn } },   // its leads and keys: HEXTECH (1.52.0)
                         { 2, &libraries::zamplerSynthClassics(), { ParamIDs::afterglowOn } },
                         { 0, &libraries::zamplerSynthClassics2(), { ParamIDs::blackholeOn } },
                         { 35, &libraries::zamplerZa2600(), { ParamIDs::freezeOn } },
                         { 34, &libraries::zamplerProphet12(), { ParamIDs::sweepOn } },
                         { 34, &libraries::zamplerPro8(), { ParamIDs::sweepOn } },
                         { 10, &libraries::zamplerLocoVocoBass(), { ParamIDs::leviathanOn } },
                         { 47, &libraries::zamplerMagnificentSeven(), { ParamIDs::relentlessOn } },
                         { 4, &libraries::zamplerMagnificentSeven(), { ParamIDs::trailOn } },   // its leads and basses: LIGHTCYCLE (1.52.0)
                         { 23, &libraries::zamplerFxplosion2(), { ParamIDs::infernalOn } },
                         { 8, &libraries::zamplerExplorer(), { ParamIDs::proximityOn } },   // NOWHERE (1.52.0)
                         { 8, &libraries::zamplerRevengeOfTheMayaGods(), { ParamIDs::proximityOn } },   // NOWHERE (1.66.0)
                         { 8, &libraries::zamplerSynthMassive(), { ParamIDs::proximityOn } },           // NOWHERE (1.66.0)
                         { 15, &libraries::zamplerGameOfDrones(), { ParamIDs::trailOn } },   // REFRACTION (1.52.0)
                         { 30, &libraries::zamplerBassThrill(), { ParamIDs::submergeOn } },
                         { 14, &libraries::zamplerHyperVox(), { ParamIDs::legionOn } },
                         { 44, &libraries::zamplerEarthenRituals(), { ParamIDs::talkOn } },
                         { 44, &libraries::zamplerHouseIgnition(), { ParamIDs::talkOn } },
                         { 26, &libraries::zamplerFracturedSymphony(), { ParamIDs::sealsOn } },   // RAPTURE since 1.78.0
                         { 41, &libraries::zamplerLayerz(), { ParamIDs::runnerOn } },
                         { 38, &libraries::zamplerElectricProphet(), { ParamIDs::ragtimeOn } },
                         { 36, &libraries::zamplerGlamour(), { ParamIDs::crossOn } },
                         { 36, &libraries::zamplerAnalogPressure(), { ParamIDs::crossOn } },   // (1.67.0)
                         { 32, &libraries::zamplerAnalogPressure(), { ParamIDs::canyonOn } },  // GUNSLINGER (1.67.0)
                         { 51, &libraries::zamplerAnalogPressure(), { ParamIDs::kickOn } },    // ARCHETYPE (1.67.0)
                         { 51, &libraries::zamplerAnaLogue(), { ParamIDs::kickOn } },
                         { 52, &libraries::zamplerRevengeOfTheMayaGods(), { ParamIDs::warOn } },   // LOST WORLD (1.71.0)
                         { 52, &libraries::zamplerEthnicPads(), { ParamIDs::warOn } },
                         { 53, &libraries::zamplerTraveller(), { ParamIDs::icefireOn } },          // SEVEN KINGDOMS (1.73.0)
                         { 53, &libraries::zamplerEthnicSymphony(), { ParamIDs::icefireOn } },
                         { 54, &libraries::zamplerPeaktime(), { ParamIDs::zerogOn } },             // OASIS (1.74.0)
                         { 54, &libraries::zamplerMelodic(), { ParamIDs::zerogOn } },
                         { 55, &libraries::zamplerLiquidDnB(), { ParamIDs::resleeveOn } },          // AERIUM (1.75.0)
                         { 55, &libraries::zamplerColours(), { ParamIDs::resleeveOn } },
                         { 55, &libraries::zamplerSynthMassive(), { ParamIDs::resleeveOn } },
                         { 29, &libraries::zamplerSolarEclipse(), { ParamIDs::aftermathOn } },
                         { 29, &libraries::zamplerTheLegend(), { ParamIDs::aftermathOn } },   // its basses and keys (1.62.0)
                         { 27, &libraries::zamplerTrapOrchestra(), { ParamIDs::legionOn } },
                         { 52, &libraries::zamplerTrapOrchestra(), { ParamIDs::warOn } },     // (1.78.0) LOST WORLD's beasts
                         { 26, &libraries::zamplerTrapOrchestra(), { ParamIDs::sealsOn } },   // (1.78.0) RAPTURE's two leads
                         { 24, &libraries::zamplerMellotronOrchestra(), { ParamIDs::springOn } },
                         { 24, &libraries::zamplerSpaceTrip(), { ParamIDs::springOn } },   // its pads (1.62.0)
                         { 22, &libraries::zamplerTapeSynths(), { ParamIDs::echoOn } },
                         { 20, &libraries::zamplerEnsoniqSq1(), { ParamIDs::sortOn } },
                         { 19, &libraries::zamplerSpaceTrip(), { ParamIDs::legionOn } },
                         { 19, &libraries::zamplerMorphologies(), { ParamIDs::legionOn } },
                         { 14, &libraries::zamplerMysticVoices(), { ParamIDs::legionOn } },
                         { 31, &libraries::zamplerMysticVoices(), { ParamIDs::lockstepOn } },   // its pads and FX: NEW EDEN (1.52.0)
                         { 7, &libraries::zamplerTheAnalogon(), { ParamIDs::remnantOn } },
                         { 12, &libraries::zamplerVoicesFromTheDark(), { ParamIDs::dilationOn } },
                         { 12, &libraries::zamplerElectroEncounter(), { ParamIDs::dilationOn } },
                         // (1.45.0) CYBERSHRINE, NIGHTDRIVE and GAME OVER's packs
                         { 11, &libraries::zamplerRoboTxtr(), { ParamIDs::spectreOn } },
                         { 11, &libraries::zamplerVoxifyr(), { ParamIDs::spectreOn } },
                         { 9, &libraries::zamplerWaveRunner(), { ParamIDs::hazeOn } },
                         { 17, &libraries::zamplerWaveRunner2(), { ParamIDs::infernalOn } },   // BLOODWAVE (1.52.0)
                         { 45, &libraries::zamplerAmigaFlashback(), { ParamIDs::cartOn } } };
    return banks;
}

static void zamplerBitForBit (int part, int parts)
{
    // The owner's rule ("at the macro's left each preset sounds exactly as you starred it: this is crucial"): each
    // preset rendered as loaded, and again with its MACRO 3 effect switched off altogether; the two must be the same
    // to the last bit, and it must sound. With PARAGON_LIBRARIES holding the real banks, on the real samples.
    // `without`: the settings that take the MACRO 3 effect out altogether (SLINGBLADE's: the patch off bus A and the
    // wah off, as the owner auditioned it).
    using Bank = ZamplerTestBank;
    const auto& banks = zamplerTestBanks();
    std::vector<const Bank*> mine;
    {
        std::vector<std::pair<size_t, const Bank*>> sized;
        for (const auto& bank : banks)
        {
            size_t n = 0;
            for (const auto& rig : expansionRigs (bank.expansion))
                n += ! rig.sfz.empty() && rig.sfz.begin()->second.startsWith ("{sfz:" + juce::String (bank.library->folder) + "}");
            sized.push_back ({ n, &bank });
        }
        std::stable_sort (sized.begin(), sized.end(), [] (const auto& x, const auto& y) { return x.first > y.first; });
        std::vector<size_t> loads ((size_t) parts, 0);
        for (const auto& [n, bank] : sized)
        {
            const auto least = (size_t) (std::min_element (loads.begin(), loads.end()) - loads.begin());
            loads[least] += n;
            if ((int) least == part)
                mine.push_back (bank);
        }
    }
    Plugin p;
    // (1.13.1) Played as a bounce: the samples stream past their first 0.25 s, and live a late disk read is silence,
    // so two live renders on a busy machine could differ by when the disk answered (it failed so in a full run).
    p.processor.setNonRealtime (true);
    p.processor.getLibrariesFolder().createDirectory();
    for (const auto* bank : mine)
        writeStandInBank (p.processor.getLibrariesFolder(), *bank->library, expansionRigs (bank->expansion));
    for (const auto* bankPointer : mine)
    {
        const auto& bank = *bankPointer;
        for (const auto& rig : expansionRigs (bank.expansion))
        {
            if (rig.sfz.empty())
                continue;   // the kept presets: PR7-K's own synth, not a Zampler patch (NEON RAIN's are checked in its own test)
            if (! rig.sfz.begin()->second.startsWith ("{sfz:" + juce::String (bank.library->folder) + "}"))
                continue;   // another pack's patch in the same bank (LAST LIGHT): checked with its own pack
            INFO (rig.name);
            const auto renderIn = [&] (Plugin& q, bool effect)
            {
                q.load (rig.name);
                if (! effect)
                    for (const auto& id : bank.without)
                        q.processor.getParameters().getParameter (id)->setValueNotifyingHost (0.0f);
                Events e;
                chord (e, 0.0, 2.0, { 57, 60, 64 });
                std::vector<float> left, right;
                q.play (3.0, e, &left, &right);
                left.insert (left.end(), right.begin(), right.end());
                return left;
            };
            // (1.65.0) PANGEA's own harps keep the CHORUS and the echoes the first render left running (a load doesn't
            // clear them): each of their renders gets a fresh plugin, the stand-in pack linked in.
            const auto render = [&] (bool effect)
            {
                if (! rig.tags.contains ("Ours"))
                    return renderIn (p, effect);
                Plugin q;
                q.processor.setNonRealtime (true);
                q.processor.getLibrariesFolder().createDirectory();
                p.processor.getLibrariesFolder().getChildFile (bank.library->folder)
                    .createSymbolicLink (q.processor.getLibrariesFolder().getChildFile (bank.library->folder), true);
                return renderIn (q, effect);
            };
            const auto as = render (true);
            const auto without = render (false);
            REQUIRE (as.size() == without.size());
            {
                // Where they part, to tell a timing difference from a level one.
                size_t firstDiff = as.size();
                float biggest = 0.0f;
                for (size_t i = 0; i < as.size(); ++i)
                    if (as[i] != without[i])
                    {
                        firstDiff = juce::jmin (firstDiff, i);
                        biggest = juce::jmax (biggest, std::abs (as[i] - without[i]));
                    }
                INFO ("first difference at sample " << firstDiff << " of " << as.size() / 2 << " a side, largest " << biggest);
                CHECK (std::equal (as.begin(), as.end(), without.begin()));
            }
            float loudest = 0.0f;
            for (const auto v : as)
                loudest = juce::jmax (loudest, std::abs (v));
            CHECK (loudest > 0.01f);
        }
    }
}

TEST_CASE ("Zampler banks: at MACRO 3's left every preset is the sample exactly as starred, bit for bit (part 1 of 6)", "[rigs][expansions]") { zamplerBitForBit (0, 6); }
TEST_CASE ("Zampler banks: at MACRO 3's left every preset is the sample exactly as starred, bit for bit (part 2 of 6)", "[rigs][expansions]") { zamplerBitForBit (1, 6); }
TEST_CASE ("Zampler banks: at MACRO 3's left every preset is the sample exactly as starred, bit for bit (part 3 of 6)", "[rigs][expansions]") { zamplerBitForBit (2, 6); }
TEST_CASE ("Zampler banks: at MACRO 3's left every preset is the sample exactly as starred, bit for bit (part 4 of 6)", "[rigs][expansions]") { zamplerBitForBit (3, 6); }
TEST_CASE ("Zampler banks: at MACRO 3's left every preset is the sample exactly as starred, bit for bit (part 5 of 6)", "[rigs][expansions]") { zamplerBitForBit (4, 6); }
TEST_CASE ("Zampler banks: at MACRO 3's left every preset is the sample exactly as starred, bit for bit (part 6 of 6)", "[rigs][expansions]") { zamplerBitForBit (5, 6); }

TEST_CASE ("PSI STORM: the owner's Polar Fox patches as sampled, no stand-ins, MACRO 3 POWER resting at its left", "[rigs][expansions][overcharge]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto bank = libraries.getChildFile (libraries::zamplerPolarFox().folder);
    const auto rigs = expansionRigs (16);
    REQUIRE (rigs.size() == 28 + 26 + 49 - 2);   // (1.52.0) and Electro Titan's keys and instruments, and EDM Blaster   // (1.77.0) less 1 identical copy   // (1.77.0) and Secret Project Keys
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        CHECK (fromAny (ref, { &libraries::zamplerPolarFox(), &libraries::zamplerElectroTitan(), &libraries::zamplerEdmBlaster() }));
        if (bank.isDirectory())
            CHECK (libraries.getChildFile (libraries::libraryFor (ref)->folder).getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::delayOn) == 1.0f);
        CHECK (value (ParamIDs::reverbOn) == 1.0f);
        CHECK (value (ParamIDs::overchargeOn) == 1.0f);
        CHECK (value (ParamIDs::overchargeCharge) == 0.0f);   // at the macro's left, nothing added
        CHECK (rig.modulation.macroNames[2] == "POWER");
        int charge = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::overchargeCharge);   // MACRO 3 reaches nothing else
                ++charge;
            }
        CHECK (charge == 1);
        CHECK_FALSE (rig.name.containsIgnoreCase ("zelda"));
    }
}

TEST_CASE ("LIGHTCYCLE: the owner's Starwave patches as sampled, no stand-ins, MACRO 3 DATASTREAM resting at its left", "[rigs][expansions][lighttrail]")
{
    const juce::File libraries (juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}));
    const auto bank = libraries.getChildFile (libraries::zamplerStarwave().folder);
    const auto rigs = expansionRigs (4);
    REQUIRE (rigs.size() == 34 + 60 - 1 - 1);   // (1.78.0) Digital Koto to SEVEN KINGDOMS   // (1.52.0) and Magnificent Seven's leads and basses   // (1.77.0) less 1 identical copy
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        CHECK (rig.sampled == nullptr);
        REQUIRE (rig.sfz.size() == 1);
        const auto& ref = rig.sfz.at (0);
        CHECK (fromAny (ref, { &libraries::zamplerStarwave(), &libraries::zamplerMagnificentSeven() }));
        if (bank.isDirectory())
            CHECK (libraries.getChildFile (libraries::libraryFor (ref)->folder).getChildFile (ref.fromFirstOccurrenceOf ("}/", false, false)).existsAsFile());
        const auto value = [&rig] (const juce::String& id) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : -99.0f; };
        CHECK (value (ParamIDs::osc (0, "Wave")) == (float) (int) synth::OscWave::sfz);
        CHECK (value (ParamIDs::osc (0, "Filter")) == 0.0f);
        CHECK (value (ParamIDs::delayOn) == 1.0f);
        CHECK (value (ParamIDs::reverbOn) == 1.0f);
        CHECK (value (ParamIDs::trailOn) == 1.0f);
        CHECK (value (ParamIDs::trailMix) == 0.0f);   // at the macro's left, untouched
        CHECK (rig.modulation.macroNames[2] == "DATASTREAM");
        int trail = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK ((r.destination == ParamIDs::trailMix || r.destination == ParamIDs::trailLength));
                trail += r.destination == ParamIDs::trailMix ? 1 : 0;
            }
        CHECK (trail == 1);
    }
}

TEST_CASE ("Expansion presets come after the user's banks and can't be filed into: a copy goes in A", "[rigs][expansions]")
{
    Plugin p;
    const auto& entries = p.processor.getRigLibrary().getEntries();
    REQUIRE (Rig::displayOrder (entries.back().rig.bank) == Rig::numBanksWithExpansions() - 1);   // (1.42.0) the expansion last A-Z
    CHECK (entries.back().isFactory);

    p.load ("Brass Requiem");
    CHECK (p.processor.getCurrentRig().name == RigLibrary::themedNames().at ("Brass Requiem"));
    REQUIRE (p.processor.saveCurrentRigAs ("My Brass"));
    const auto& saved = p.entryNamed ("My Brass");
    CHECK (saved.rig.bank == 0);
    CHECK (saved.rig.getSlotName() == "A01");   // (1.60.0) bank A holds no factory presets now

    Rig details = saved.rig;
    details.bank = Rig::numBanks;   // asked for an expansion's bank
    REQUIRE (p.processor.updateRigDetails (saved, details));
    CHECK (p.entryNamed ("My Brass").rig.bank == Rig::numBanks - 1);

    // A file never holds an expansion's bank.
    Rig odd;
    odd.bank = Rig::numBanks;
    const auto back = Rig::fromXml (*odd.toXml());
    REQUIRE (back.has_value());
    CHECK (back->bank == Rig::numBanks - 1);

    // < > step on into the expansions after the last user bank, and round.
    p.processor.loadRig (p.entryNamed ("My Brass"));   // A01, the only preset in the user's banks
    p.processor.stepRig (1);   // (1.42.0) into the expansion first A-Z
    int first = 0;
    while (Rig::displayOrder (Rig::numBanks + first) != Rig::numBanks)
        ++first;
    CHECK (p.processor.getCurrentRig().name == RigLibrary::themedNames().at (expansionRigs (first).front().name));
}

// (1.72.0) In six parts (a sixth of the presets each, in order), so the parallel test runner can spread them: as one
// case it took 14 minutes alone.
static void playsInTime (int part, int parts)
{
    Plugin p;
    const auto rigs = makeExpansionRigs();
    const auto from = rigs.size() * (size_t) part / (size_t) parts, to = rigs.size() * (size_t) (part + 1) / (size_t) parts;
    for (size_t index = from; index < to; ++index)   // consecutive, in the old order: each preset after the one it always followed
    {
        const auto& rig = rigs[index];
        INFO (rig.name);
        if (rig.tags.contains ("Classic"))
            continue;   // (1.60.0) bank A's old presets, kept as approved: "Every factory preset plays" (RigTests) checks them
        p.load (rig.name);
        Events e;
        const auto bass = typeOf (rig) == "Bass", lead = typeOf (rig) == "Lead";
        if (p.waitsForOwnLibrary (rig))
        {
            // 1.12.0: no stand-in: silent, and the oscillator names what it needs.
            CHECK (p.processor.missingLibrary (0) == libraries::libraryFor (rig.sfz.at (0)));
            chord (e, 0.0, 1.0, { 60 });
            float loudest = 0.0f;   // (play only raises it)
            p.play (1.5, e, nullptr, nullptr, &loudest);
            CHECK (loudest < 1.0e-6f);
            continue;
        }
        if (bass || lead)
            chord (e, 0.0, 5.0, { lead ? 64 : 40 });
        else
            chord (e, 0.0, 5.0, { 57, 60, 64 });   // A minor
        float loudest = 0.0f;
        bool finite = true;
        const auto started = std::chrono::steady_clock::now();
        p.play (5.0, e, nullptr, nullptr, &loudest, &finite);
        const auto seconds = std::chrono::duration<double> (std::chrono::steady_clock::now() - started).count();
        std::vector<float> left, right;
        p.song.playing = false;   // the song stopped too: a drum sequence plays for as long as the song does
        p.play (14.0, {}, &left, &right, nullptr, &finite);

        CHECK (finite);
        CHECK (juce::Decibels::gainToDecibels (loudest) > -24.0f);   // it sounds
        CHECK (juce::Decibels::gainToDecibels (loudest) < 1.0f);     // and doesn't clip (OUTPUT at its -6 dB)
        float tail = 0.0f;
        for (size_t i = left.size() - (size_t) rate; i < left.size(); ++i)
            tail = juce::jmax (tail, std::abs (left[i]), std::abs (right[i]));
        CHECK (tail < 1.0e-4f);                                      // silent 13 s after the keys are let go
        CHECK (p.processor.getActiveVoices() == 0);
        CHECK (seconds < 5.0 * 0.5);                                 // and plays in well under real time (here, in a debug-free build)
    }
}

TEST_CASE ("Every expansion preset plays in time with a song: it sounds, stays clean, and ends (part 1 of 6)", "[rigs][expansions]") { playsInTime (0, 6); }
TEST_CASE ("Every expansion preset plays in time with a song: it sounds, stays clean, and ends (part 2 of 6)", "[rigs][expansions]") { playsInTime (1, 6); }
TEST_CASE ("Every expansion preset plays in time with a song: it sounds, stays clean, and ends (part 3 of 6)", "[rigs][expansions]") { playsInTime (2, 6); }
TEST_CASE ("Every expansion preset plays in time with a song: it sounds, stays clean, and ends (part 4 of 6)", "[rigs][expansions]") { playsInTime (3, 6); }
TEST_CASE ("Every expansion preset plays in time with a song: it sounds, stays clean, and ends (part 5 of 6)", "[rigs][expansions]") { playsInTime (4, 6); }
TEST_CASE ("Every expansion preset plays in time with a song: it sounds, stays clean, and ends (part 6 of 6)", "[rigs][expansions]") { playsInTime (5, 6); }

// Not run with the others: writes a clip of each expansion preset as a WAV, for listening (the MP3s sent to the owner
// are made from these). Our own phrases, around 85 BPM in A minor. PARAGON_RENDER names the folder.
TEST_CASE ("Render a clip of each expansion preset", "[.render]")
{
    const auto folder = juce::File (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", "/tmp/paragon-render"));
    folder.createDirectory();
    Plugin p;
    // PARAGON_RENDER_ONLY: just the presets whose names contain it; PARAGON_RENDER_PARAMS: "id=value,..." set after
    // loading (to hear what a setting does).
    const auto only = juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER_ONLY", {});
    const auto overrides = juce::StringArray::fromTokens (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER_PARAMS", {}), ",", {});
    for (const auto& rig : makeExpansionRigs())
    {
        if (only == "NEW PLUCKS" && rig.number < 16)   // the plucks of 0.70.0 (slots 16-18) alone
            continue;
        if (only.isNotEmpty() && only != "NEW PLUCKS" && ! rig.name.containsIgnoreCase (only) && ! rig.tags.contains (only, true))   // a name, or a bank (its tag)
            continue;
        p.load (rig.name);
        // NEON RAIN at 85 BPM in A minor; HELLFORGE at 140 in D, heavier and rhythmic.
        const auto hell = rig.bank == Rig::numBanks + 1;
        const auto star = rig.bank == Rig::numBanks + 2;   // STARCOURT: 100 BPM in C minor
        const auto sand = rig.bank == Rig::numBanks + 3;   // SANDSEA: 90 BPM in D, Phrygian dominant
        const auto data = rig.bank == Rig::numBanks + 4;   // LIGHTCYCLE (DATASTREAM's place): 120 BPM in E minor
        const auto last = rig.bank == Rig::numBanks + 5;   // LAST LIGHT: 70 BPM in A minor, slow and sad
        const auto sim = rig.bank == Rig::numBanks + 6;    // HARDWIRED (SIMULACRUM's place): 130 BPM in E minor, big-beat riffs
        const auto dream = rig.bank == Rig::numBanks + 7;  // DREAMSTATE: 80 BPM in G minor, slow and heavy
        const auto negative = rig.bank == Rig::numBanks + 8;   // NEGATIVE SPACE: 85 BPM in D minor
        const auto night = rig.bank == Rig::numBanks + 9;      // NIGHTDRIVE: 100 BPM in A minor, synthwave
        const auto unspoken = rig.bank == Rig::numBanks + 10;  // UNSPOKEN: 70 BPM in B minor, slow and suspended
        const auto shrine = rig.bank == Rig::numBanks + 11;    // CYBERSHRINE: 72 BPM in D minor, ceremonial
        const auto stowaway = rig.bank == Rig::numBanks + 12;  // STOWAWAY: 60 BPM round A, half-step clashes, sparse
        const auto fury = rig.bank == Rig::numBanks + 13;      // CHROMEFURY: 140 BPM in D minor, Phrygian bite
        const auto ascent = rig.bank == Rig::numBanks + 14;    // ASCENSION: 80 BPM in D minor, Dorian chant
        const auto refract = rig.bank == Rig::numBanks + 15;   // REFRACTION: 75 BPM in E minor, uneasy half steps
        const auto psi = rig.bank == Rig::numBanks + 16;       // PSI STORM: 120 BPM, pelog on D (D Eb F A Bb)
        const auto blood = rig.bank == Rig::numBanks + 17;     // BLOODWAVE: 120 BPM in F minor, darksynth
        const auto dust = rig.bank == Rig::numBanks + 18;      // DUSTFALL: 70 BPM in D minor, vast and cold
        const auto super = rig.bank == Rig::numBanks + 19;     // SUPERPOSITION: 90 BPM in C minor, cold and cerebral
        const auto sev = rig.bank == Rig::numBanks + 20;       // SEVERED: 96 BPM, D minor slipping into bright F major
        const auto sling = rig.bank == Rig::numBanks + 21;     // SLINGBLADE: 110 BPM in E minor, Em C D B (industrial)
        const auto para = rig.bank == Rig::numBanks + 22;      // PARADOX: 80 BPM in E minor, with gaps for ECHOES to fill
        const auto melt = rig.bank == Rig::numBanks + 23;      // MELTDOWN: 66 BPM in D minor, slow, with half-step clusters
        const auto atomic = rig.bank == Rig::numBanks + 24;    // ATOMIC AGE: 116 BPM in C major, a cheerful lounge, C6 Fmaj7 Dm7 G7
        const auto hyper = rig.bank == Rig::numBanks + 25;     // HYPERDRIVE: 104 BPM in G minor, heroic and marching
        // GRAND CINEMA / EPIC 88's pianos (MAESTRO's since 1.65.0, with the harps): 72 BPM in D minor, piano with the pedal
        const auto cinema = rig.bank == Rig::numBanks + 27 && rig.number > 91;
        const auto maestro = rig.bank == Rig::numBanks + 27 && ! cinema;   // MAESTRO: 90 BPM in D minor, the wheel riding the dynamics
        const auto twin = rig.bank == Rig::numBanks + 28;      // TWIN SPIRES: 95 BPM in E minor, Em C G D
        const auto stolen = rig.bank == Rig::numBanks + 29;    // STOLEN SKY: 72 BPM in B minor, Bm G D A
        const auto drowned = rig.bank == Rig::numBanks + 30;   // DROWNED DECO: 92 BPM in F minor, Fm7 Dbmaj7 Bbm7 C7
        const auto eden = rig.bank == Rig::numBanks + 31;      // NEW EDEN: 108 BPM in D minor, Dm Bb Gm A (a march)
        const auto gun = rig.bank == Rig::numBanks + 32;       // GUNSLINGER: 96 BPM in A minor, Am G F E
        const auto machine = rig.bank == Rig::numBanks + 33;   // MACHINE SUPREMACY: 128 BPM in F minor, Fm Db Ab Eb
        const auto lastday = rig.bank == Rig::numBanks + 34;   // LAST DAY: 100 BPM in A minor, Am F C G
        const auto play = rig.bank == Rig::numBanks + 35;      // PLAYGROUND: 108 BPM in C, C Am Fm G (sing-song, dread under)
        const auto divide = rig.bank == Rig::numBanks + 36;    // FINAL DIVIDE: 84 BPM in E minor, Em C Am B (a bar a side)
        const auto descent = rig.bank == Rig::numBanks + 37;   // DARK DESCENT: 96 BPM in D minor, Dm Bb Gm A
        const auto noon = rig.bank == Rig::numBanks + 38;      // HIGHNOON: 96 BPM in G major, G Em C D
        const auto steel = rig.bank == Rig::numBanks + 40;     // STEEL TITANS: 140 BPM in F minor, Fm Db Ab Eb (half-time drops)
        const auto wicked = rig.bank == Rig::numBanks + 41;    // WICKED GAME: 128 BPM in D minor, Dm Bb Gm A (held, for RUNNER)
        const auto ronin = rig.bank == Rig::numBanks + 42;     // RONIN: 84 BPM in D "in" (D Eb G A Bb), notes ringing for PRESS
        const auto reign = rig.bank == Rig::numBanks + 43;     // NIGHT REIGN: 112 BPM in D harmonic minor, Dm Bb Gm A
        const auto sun = rig.bank == Rig::numBanks + 44;       // SUNTHRONE: 100 BPM in E minor, Em C Am B, call and response
        const auto game = rig.bank == Rig::numBanks + 45;      // GAME OVER: 150 BPM in A minor, Am F C G (chords held for CARTRIDGE's turns)
        const auto cyber = rig.bank == Rig::numBanks + 47 || rig.bank == Rig::numBanks + 48 || rig.bank == Rig::numBanks + 49 || rig.bank == Rig::numBanks + 50 || rig.bank == Rig::numBanks + 51 || rig.bank == Rig::numBanks + 26;   // CYBERDYNE and PRIME TIME (1.51.0): 95 BPM in F minor, Fm Db Bbm C (held, for RELENTLESS)
        p.song.bpm = hell ? 140.0 : star ? 100.0 : sand ? 90.0 : data ? 120.0 : last ? 70.0 : sim ? 130.0 : dream ? 80.0
                   : night ? 100.0 : unspoken ? 70.0 : shrine ? 72.0 : stowaway ? 60.0 : fury ? 140.0 : ascent ? 80.0 : refract ? 75.0 : psi ? 120.0 : blood ? 120.0 : dust ? 70.0 : super ? 90.0 : sev ? 96.0 : sling ? 110.0 : para ? 80.0 : melt ? 66.0 : atomic ? 116.0 : hyper ? 104.0 : cinema ? 72.0 : maestro ? 90.0 : twin ? 95.0 : stolen ? 72.0 : drowned ? 92.0 : eden ? 108.0 : gun ? 96.0 : machine ? 128.0 : lastday ? 100.0 : play ? 108.0 : divide ? 84.0 : descent ? 96.0 : noon ? 96.0 : steel ? 140.0 : wicked ? 128.0 : ronin ? 84.0 : reign ? 112.0 : sun ? 100.0 : game ? 150.0 : cyber ? 95.0 : 85.0;
        const auto beat = 60.0 / p.song.bpm;
        for (const auto& item : overrides)
            if (auto* parameter = p.processor.getParameters().getParameter (item.upToFirstOccurrenceOf ("=", false, false)))
                parameter->setValueNotifyingHost (parameter->convertTo0to1 (item.fromFirstOccurrenceOf ("=", false, false).getFloatValue()));
        Events e;
        const auto type = typeOf (rig);
        double length = 16.0 * beat;
        const auto at = [&] (double beats) { return beats * beat; };
        const auto pressure = [&] (double from, double to, int peak)
        {
            for (int k = 0; k <= 16; ++k)   // a press after the note, up and down again
            {
                const auto t = from + (to - from) * k / 16.0;
                const auto v = (int) std::round (peak * std::sin (juce::MathConstants<double>::pi * k / 16.0));
                e.push_back ({ at (t), juce::MidiMessage::channelPressureChange (1, v) });
            }
        };
        const auto wheel = [&] (double from, double to, int peak)
        {
            for (int k = 0; k <= 16; ++k)
            {
                const auto t = from + (to - from) * k / 16.0;
                e.push_back ({ at (t), juce::MidiMessage::controllerEvent (1, 1, (int) std::round (peak * std::sin (juce::MathConstants<double>::pi * k / 16.0))) });
            }
        };

        struct N { double on, len; int note; };
        const auto line = [&] (std::initializer_list<N> notes, int velocity = 100)
        {
            for (const auto& n : notes)
                chord (e, at (n.on), at (n.on + n.len), { n.note }, velocity);
        };
        const auto pedal = [&] (double down, double up)   // the sustain pedal
        {
            e.push_back ({ at (down), juce::MidiMessage::controllerEvent (1, 64, 127) });
            e.push_back ({ at (up), juce::MidiMessage::controllerEvent (1, 64, 0) });
        };
        const auto style = juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER_STYLE", {});
        bool firstHalf = true;
        if (type == "Keys" && style == "velocities")
        {
            // A keys preset's range: A1, A2, A3, A4, A5 and A6, each soft, medium and hard, two beats apart.
            int k = 0;
            for (const auto note : { 33, 45, 57, 69, 81, 93 })
                for (const auto velocity : { 35, 75, 120 })
                {
                    chord (e, at (k * 2.0), at (k * 2.0 + 1.6), { note }, velocity);
                    ++k;
                }
            length = (k * 2.0 + 3.0) * beat;
        }
        else if (sand && type == "Pluck")
        {
            // SANDSEA's plucks (1.4.0): notes held a beat or two in D Phrygian dominant, so POLYMETER has notes to strike
            // again, then a three-note chord held a bar.
            line ({ { 0, 1, 62 }, { 1, 1, 63 }, { 2, 2, 66 }, { 4, 1, 67 }, { 5, 1, 69 }, { 6, 2, 70 }, { 8, 1, 69 },
                    { 9, 1, 67 }, { 10, 2, 66 } }, 105);
            chord (e, at (12.0), at (15.8), { 62, 66, 69 }, 105);
            length = 19.0 * beat;
        }
        else if (cyber && type == "FX")
        {
            // BALANCE's risers and downshifters (1.63.0): one note held four bars for the rise or the fall, then let go.
            chord (e, at (0.0), at (16.0), { 53 }, 100);
            length = 22.0 * beat;
        }
        else if (cyber && type == "Pluck")
        {
            // CYBERDYNE's plucks (1.42.0): notes held a beat or two in F minor, so RELENTLESS has notes to strike
            // again, then a three-note chord held a bar.
            line ({ { 0, 1, 65 }, { 1, 1, 68 }, { 2, 2, 72 }, { 4, 1, 70 }, { 5, 1, 68 }, { 6, 2, 65 }, { 8, 1, 63 },
                    { 9, 1, 65 }, { 10, 2, 67 } }, 105);
            chord (e, at (12.0), at (15.8), { 65, 68, 72 }, 105);
            length = 19.0 * beat;
        }
        else if (type == "Pluck")
        {
            // Every bank's plucks (0.70.0): a riff in the bank's key, short notes with gaps (where the centrepiece is
            // heard), accents for the velocity, four bars over a falling bass of the scale, a three-note chord, then
            // a last note left to ring and a bar and a half of tail.
            const int bankIndex = rig.bank - Rig::numBanks;
            struct Key { int root; std::vector<int> scale; };
            const std::vector<int> minor { 0, 2, 3, 5, 7, 8, 10 }, major { 0, 2, 4, 5, 7, 9, 11 },
                                   phrygianDominant { 0, 1, 4, 5, 7, 8, 10 }, pelog { 0, 1, 3, 7, 8 };
            static const int roots[] { 9, 2, 0, 2, 4, 9, 4, 7, 2, 9, 11, 2, 9, 2, 2, 4, 2, 5, 2, 0, 2, 4, 4, 2, 0, 7, 2, 2, 4, 11, 5, 2, 9, 5, 9, 0, 4, 4, 4, 9, 9, 5 };
            const auto root = 57 + ((roots[juce::jlimit (0, 41, bankIndex)] - 9 + 12) % 12);   // A3 to G#4
            const auto& scale = bankIndex == 3 ? phrygianDominant : bankIndex == 16 ? pelog : bankIndex == 24 || bankIndex == 35 ? major : minor;
            const auto degree = [&] (int d)
            {
                const auto n = (int) scale.size();
                const auto octave = (d >= 0 ? d / n : -((-d + n - 1) / n));
                return root + 12 * octave + scale[(size_t) (d - octave * n)];
            };
            const int riff[] { 0, -1, 2, 4, -1, 2, 1, 4, 7, -1, 4, 2, -1, 1, 2, -1 };      // sixteenths, -1 a rest
            const int accent[] { 115, 0, 80, 100, 0, 75, 85, 105, 120, 0, 85, 80, 0, 75, 95, 0 };
            const int shift[] { 0, -2, 3, 1 };                                                // each bar's step of the scale
            for (int bar = 0; bar < 4; ++bar)
                for (int k = 0; k < 16; ++k)
                    if (riff[k] >= 0 && (bar < 3 || k < 12))
                    {
                        const auto start = bar * 4.0 + k * 0.25;
                        chord (e, at (start), at (start + 0.2), { degree (riff[k] + shift[bar]) }, accent[k]);
                    }
            chord (e, at (15.0), at (15.4), { degree (shift[3]), degree (shift[3] + 2), degree (shift[3] + 4) }, 105);
            chord (e, at (16.0), at (16.3), { degree (7) }, 110);                             // left to ring
            length = 22.0 * beat;
        }
        else if (sling)
        {
            // Our own phrases (none from any book or record): E minor, the chords E minor, C, D and B, hard and in time:
            // the sequences held so the machine runs, the stabs short, the leads with a slide.
            const std::vector<std::vector<int>> chords { { 28, 52, 55, 59, 64 }, { 24, 52, 55, 60, 64 },
                                                         { 26, 54, 57, 62, 66 }, { 23, 51, 54, 59, 63 } };
            if (type == "Lead")
            {
                line ({ { 0, 0.5, 64 }, { 0.5, 0.5, 64 }, { 1, 0.5, 67 }, { 1.5, 1, 69 }, { 2.5, 1.5, 67 },
                        { 4, 0.5, 64 }, { 4.5, 0.5, 67 }, { 5, 1, 71 }, { 6, 2, 72 },
                        { 8, 0.5, 74 }, { 8.5, 0.5, 72 }, { 9, 0.5, 71 }, { 9.5, 0.5, 69 }, { 10, 2, 71 },
                        { 12, 1, 67 }, { 13, 1, 66 }, { 14, 2, 64 } }, 110);
                wheel (12.0, 16.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 90);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0] + 12;
                    if (rig.tags.contains ("Sequence"))   // the root held: the machine hammers it
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { r }, 110);
                    else
                    {
                        const int pattern[] { 0, 0, 12, 0, 0, 10, 0, 7 };
                        for (int k = 0; k < 8; ++k)
                            chord (e, at (c * 4.0 + k * 0.5), at (c * 4.0 + k * 0.5 + 0.42), { r + pattern[k] }, k % 2 == 0 ? 115 : 90);
                    }
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    if (rig.tags.contains ("Guitar"))   // power chords (the root; the fifth and octave from the chorder)
                        for (const auto h : { 0.0, 0.5, 1.5, 2.0, 2.5, 3.5 })
                            chord (e, at (c * 4.0 + h), at (c * 4.0 + h + 0.35), { n[0] + 24 }, 115);
                    else
                    {
                        chord (e, at (c * 4.0), at (c * 4.0 + 1.9), std::vector<int> (n.begin() + 1, n.end()), 95);
                        chord (e, at (c * 4.0 + 2), at (c * 4.0 + 3.8), std::vector<int> (n.begin() + 1, n.end()), 80);
                    }
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1], n[2], n[3] }, 105);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
        }
        else if (cinema)
        {
            // Dm Bb F C (i VI III VII), the sustain pedal down through each chord: the film piano's progression.
            if (type == "Lead")
            {
                line ({ { 0, 1.5, 69 }, { 1.5, 0.5, 67 }, { 2, 2, 65 }, { 4, 1, 62 }, { 5, 1, 65 }, { 6, 2, 70 },
                        { 8, 1.5, 69 }, { 9.5, 0.5, 72 }, { 10, 2, 77 }, { 12, 4, 76 } }, 90);
                pedal (0.0, 3.9);
                pedal (4.0, 7.9);
                pedal (8.0, 11.9);
                pedal (12.0, 16.5);
                length = 21.0 * beat;
            }
            else if (type == "Pad")
            {
                chord (e, at (0), at (3.9), { 38, 50, 57, 62, 65 }, 85);
                chord (e, at (4), at (7.9), { 34, 46, 58, 62, 65 }, 85);
                chord (e, at (8), at (11.9), { 41, 53, 57, 60, 65 }, 85);
                chord (e, at (12), at (15.6), { 36, 48, 55, 60, 64 }, 85);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                // Low octaves on each bar's downbeat, then eighths driving the last bar.
                for (int bar = 0; bar < 3; ++bar)
                {
                    const int roots3[] { 26, 22, 29 };   // D1 Bb0 F1
                    chord (e, at (bar * 4), at (bar * 4 + 3.5), { roots3[bar], roots3[bar] + 12 }, 115);
                }
                for (int k = 0; k < 8; ++k)
                    chord (e, at (12 + k * 0.5), at (12 + k * 0.5 + 0.4), { k < 6 ? 36 : 38 }, k % 2 == 0 ? 112 : 88);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                const auto bar = [&] (double at0, std::initializer_list<int> notes, int velocity)
                {
                    chord (e, at (at0), at (at0 + 3.8), notes, velocity);
                    pedal (at0, at0 + 3.9);
                };
                bar (0.0, { 38, 50, 57, 62, 65 }, 70);
                bar (4.0, { 34, 46, 58, 62, 65 }, 80);
                bar (8.0, { 41, 53, 57, 60, 65 }, 95);
                bar (12.0, { 36, 48, 55, 60, 64, 67 }, 115);
                length = 21.0 * beat;
            }
            else
            {
                chord (e, at (0), at (3.9), { 50, 57, 62, 65 }, 100);
                chord (e, at (4), at (7.9), { 46, 58, 62, 65 }, 100);
                chord (e, at (8), at (11.9), { 53, 57, 60, 65 }, 100);
                chord (e, at (12), at (15.9), { 48, 55, 60, 64 }, 100);
                length = 19.0 * beat;
            }
        }
        else if (gun)
        {
            // Our own phrases (none from any film): A minor, the chords A minor, G, F and E (the falling cadence of the
            // southwest), a lonely line with long notes and gaps for CANYON's walls to answer.
            const std::vector<std::vector<int>> chords { { 33, 45, 52, 57, 60 }, { 31, 43, 50, 55, 59 },
                                                         { 29, 41, 48, 53, 57 }, { 28, 40, 47, 52, 56 } };
            if (type == "Lead")
            {
                line ({ { 0, 1.5, 69 }, { 1.5, 0.5, 71 }, { 2, 2, 72 }, { 4, 1, 76 }, { 5, 1, 74 }, { 6, 2, 72 },
                        { 8, 1.5, 71 }, { 9.5, 0.5, 72 }, { 10, 2, 69 }, { 12, 1, 68 }, { 13, 1, 71 }, { 14, 2, 69 } }, 100);
                wheel (12.0, 16.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 85);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                // The walk: A C E G, G B D B, F A C A, E G# B D (quarter notes); the twang a riff on root and fifth an
                // octave up; the gallop holds each bar's root (its arp rides).
                const int walk[4][4] { { 33, 36, 40, 43 }, { 31, 35, 38, 35 }, { 29, 33, 36, 33 }, { 28, 32, 35, 38 } };
                for (int c = 0; c < 4; ++c)
                    if (rig.tags.contains ("Ostinato"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { chords[(size_t) c][0] + 12 }, 105);
                    else if (rig.tags.contains ("Twang"))
                    {
                        chord (e, at (c * 4.0), at (c * 4.0 + 1.4), { chords[(size_t) c][0] + 12 }, 110);
                        chord (e, at (c * 4.0 + 1.5), at (c * 4.0 + 1.9), { chords[(size_t) c][0] + 12 }, 85);
                        chord (e, at (c * 4.0 + 2), at (c * 4.0 + 3.8), { chords[(size_t) c][0] + 19 }, 100);
                    }
                    else
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.85), { walk[c][k] }, k == 0 ? 110 : 90);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                const int tune[] { 76, 74, 72, 71 };
                for (int c = 0; c < 4; ++c)
                {
                    if (rig.tags.contains ("Piano"))
                    {
                        // A rag's left hand (bass on 1 and 3, the chord on 2 and 4) and a tune over it.
                        for (int k = 0; k < 4; ++k)
                            if (k % 2 == 0)
                                chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.8), { chords[(size_t) c][1] }, 90);
                            else
                                chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.6), std::vector<int> (chords[(size_t) c].begin() + 2, chords[(size_t) c].end()), 75);
                        chord (e, at (c * 4.0), at (c * 4.0 + 1.8), std::vector<int> { tune[c] }, 90);
                        chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), std::vector<int> { tune[c] - 3 }, 80);
                    }
                    else if (rig.tags.contains ("Bells"))   // tolls, slowly
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.0), std::vector<int> { chords[(size_t) c][1] + 24 }, 100);
                    else   // the jaw harp: a low note plucked on the beat
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.9), { 45 }, k == 0 ? 110 : 90);
                }
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
        }
        else if (machine)
        {
            // Our own phrases (none from any game): F minor, the chords F minor, D flat, A flat and E flat, hard and in
            // time (sixteenths, syncopated) so JACK-IN has a phrase to cut up.
            const std::vector<std::vector<int>> chords { { 29, 41, 48, 53, 56 }, { 25, 37, 44, 49, 53 },
                                                         { 32, 44, 51, 56, 60 }, { 27, 39, 46, 51, 55 } };
            if (type == "Lead")
            {
                line ({ { 0, 0.75, 65 }, { 0.75, 0.75, 68 }, { 1.5, 0.5, 72 }, { 2, 1, 70 }, { 3, 0.5, 68 }, { 3.5, 0.5, 67 },
                        { 4, 1.5, 65 }, { 5.5, 0.5, 63 }, { 6, 2, 65 },
                        { 8, 0.75, 72 }, { 8.75, 0.75, 75 }, { 9.5, 0.5, 77 }, { 10, 1, 75 }, { 11, 0.5, 72 }, { 11.5, 0.5, 70 },
                        { 12, 1, 68 }, { 13, 1, 67 }, { 14, 2, 65 } }, 105);
                wheel (12.0, 16.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 90);
                wheel (8.0, 15.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Bass")
            {
                // Held roots (the club bass pumps on its own), else a driving eighth-note line with an octave jump.
                for (int c = 0; c < 4; ++c)
                    if (rig.tags.contains ("Pump"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { chords[(size_t) c][0] + 12 }, 105);
                    else
                    {
                        const auto r = chords[(size_t) c][0] + 12;
                        const int pattern[] { 0, 0, 12, 0, 0, 10, 0, 12 };
                        for (int k = 0; k < 8; ++k)
                            chord (e, at (c * 4.0 + k * 0.5), at (c * 4.0 + k * 0.5 + 0.42), { r + pattern[k] }, k % 2 == 0 ? 110 : 85);
                    }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    if (rig.tags.contains ("Guitar"))
                    {
                        // Power chords (root, fifth, octave), eighths with a push before the bar.
                        const std::vector<int> power { n[1], n[1] + 7, n[1] + 12 };
                        const double hits[] { 0, 0.5, 1.5, 2, 2.5, 3.5 };
                        for (auto h : hits)
                            chord (e, at (c * 4.0 + h), at (c * 4.0 + h + 0.4), power, 110);
                    }
                    else
                    {
                        // Chords on the off-beats with a melody note over them.
                        chord (e, at (c * 4.0), at (c * 4.0 + 1.4), std::vector<int> (n.begin() + 2, n.end()), 90);
                        chord (e, at (c * 4.0 + 1.5), at (c * 4.0 + 2.4), std::vector<int> (n.begin() + 2, n.end()), 75);
                        chord (e, at (c * 4.0 + 2.5), at (c * 4.0 + 3.8), std::vector<int> (n.begin() + 2, n.end()), 85);
                        chord (e, at (c * 4.0 + 2.5), at (c * 4.0 + 3.8), std::vector<int> { n.back() + 12 }, 90);
                    }
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
        }
        else if (lastday)
        {
            // Our own phrases (none from any film): A minor, the chords A minor, F, C and G, long notes and slow chords so
            // SWEEP has room to move; the leads glide between long notes.
            const std::vector<std::vector<int>> chords { { 33, 45, 48, 52, 57 }, { 29, 41, 45, 48, 53 },
                                                         { 36, 48, 52, 55, 60 }, { 31, 43, 47, 50, 55 } };
            if (type == "Lead")
            {
                line ({ { 0, 1.5, 69 }, { 1.5, 0.5, 72 }, { 2, 2, 76 }, { 4, 1, 77 }, { 5, 1, 76 }, { 6, 2, 72 },
                        { 8, 3, 79 }, { 11, 1, 76 }, { 12, 1, 74 }, { 13, 1, 72 }, { 14, 2, 71 },
                        { 16, 4, 69 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 23.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 85);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Bass")
            {
                // Held roots (the sequencer bass runs on its own, the drone swells), else a line on the beat with an
                // octave jump.
                for (int c = 0; c < 4; ++c)
                    if (rig.tags.contains ("Sequence") || rig.tags.contains ("Drone"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { chords[(size_t) c][0] + 12 }, 105);
                    else
                    {
                        const auto r = chords[(size_t) c][0] + 12;
                        const int pattern[] { 0, 0, 12, 0, 7, 0, 12, 10 };
                        for (int k = 0; k < 8; ++k)
                            chord (e, at (c * 4.0 + k * 0.5), at (c * 4.0 + k * 0.5 + 0.42), { r + pattern[k] }, k % 2 == 0 ? 110 : 85);
                    }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 1.8), std::vector<int> (n.begin() + 1, n.end()), 95);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), std::vector<int> (n.begin() + 2, n.end()), 80);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), std::vector<int> { n.back() + 12 }, 90);
                }
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (play)
        {
            // Our own phrases (none from the show): C major sing-song, the chords C, A minor, F minor (the minor creeping
            // in) and G; FREEZE TAG freezes the last two beats of every two bars, so notes are held there.
            const std::vector<std::vector<int>> chords { { 36, 48, 52, 55, 60 }, { 33, 45, 48, 52, 57 },
                                                         { 29, 41, 44, 48, 53 }, { 31, 43, 47, 50, 55 } };
            if (type == "Lead")
            {
                line ({ { 0, 1, 67 }, { 1, 1, 64 }, { 2, 0.5, 67 }, { 2.5, 0.5, 67 }, { 3, 1, 69 }, { 4, 1, 67 }, { 5, 1, 64 },
                        { 6, 2, 60 }, { 8, 1, 67 }, { 9, 1, 63 }, { 10, 0.5, 67 }, { 10.5, 0.5, 67 }, { 11, 1, 68 },
                        { 12, 1, 67 }, { 13, 1, 63 }, { 14, 2, 60 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 85);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    if (rig.name == "Debt Collector")
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { r }, 105);
                    else   // an oompah: root on the beat, the fifth between
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + (rig.name == "Toy Tuba" ? 0.45 : 0.6)),
                                   { k % 2 == 0 ? r : r + 7 }, k == 0 ? 110 : 90);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Keys" && rig.name == "Music Box")
            {
                // The tune up high, as a music box plays it.
                line ({ { 0, 1, 79 }, { 1, 1, 76 }, { 2, 0.5, 79 }, { 2.5, 0.5, 79 }, { 3, 1, 81 }, { 4, 1, 79 }, { 5, 1, 76 },
                        { 6, 2, 72 }, { 8, 1, 79 }, { 9, 1, 75 }, { 10, 0.5, 79 }, { 10.5, 0.5, 79 }, { 11, 1, 80 },
                        { 12, 1, 79 }, { 13, 1, 75 }, { 14, 2, 72 } }, 95);
                length = 20.0 * beat;
            }
            else if (type == "Keys")
            {
                // A waltz-like lilt: the bass on the beat, the chord twice after it.
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    for (int k = 0; k < 4; ++k)
                        chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.9),
                               k % 2 == 0 ? std::vector<int> { n[1] } : std::vector<int> (n.begin() + 2, n.end()), k % 2 == 0 ? 100 : 80);
                }
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (eden)
        {
            // Our own phrases (none from the series): D minor, the chords D minor, B flat, G minor and A (the harmonic
            // minor's leading tone: a march's cadence); a dotted, commanding line, a bass on the beat, room between for
            // LOCKSTEP's steps and boots.
            const std::vector<std::vector<int>> chords { { 38, 50, 53, 57, 62 }, { 34, 46, 53, 58, 62 },
                                                         { 31, 43, 55, 58, 62 }, { 33, 45, 52, 57, 61 } };
            if (type == "Lead")
            {
                line ({ { 0, 0.75, 62 }, { 0.75, 0.25, 62 }, { 1, 1, 65 }, { 2, 2, 69 }, { 4, 1.5, 70 }, { 5.5, 0.5, 69 },
                        { 6, 2, 67 }, { 8, 0.75, 67 }, { 8.75, 0.25, 65 }, { 9, 1, 64 }, { 10, 2, 65 }, { 12, 1, 64 },
                        { 13, 1, 61 }, { 14, 2, 62 } }, 100);
                wheel (12.0, 16.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), chords[(size_t) c], 90);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                    if (rig.tags.contains ("Ostinato") || rig.tags.contains ("Sub"))   // an arp drives it / a held sub
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { chords[(size_t) c][0] }, 105);
                    else
                        for (int k = 0; k < 2; ++k)   // the organ's pedals: two half notes a bar, root and fifth
                            chord (e, at (c * 4.0 + 2 * k), at (c * 4.0 + 2 * k + 1.9), { chords[(size_t) c][0] + (k == 1 ? 7 : 0) }, 100);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                // A chord each bar with the pedal, then a slow melody over it (the bells play the tune alone, slowly).
                const int tune[] { 74, 70, 67, 69 };
                for (int c = 0; c < 4; ++c)
                {
                    pedal (c * 4.0 + 0.05, c * 4.0 + 3.9);
                    if (rig.tags.contains ("Piano"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.8), chords[(size_t) c], 75);
                    else
                        chord (e, at (c * 4.0), at (c * 4.0 + 1.9), std::vector<int> { chords[(size_t) c][2] + 12 }, 90);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), std::vector<int> { tune[c] }, 80);
                }
                length = 22.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    auto notes = chords[(size_t) c];
                    notes.erase (notes.begin());
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { notes[0] + 12, notes[1] + 12, notes[2] + 12 }, 100);
                }
                length = 19.0 * beat;
            }
        }
        else if (drowned)
        {
            // Our own phrases (none from the game or its songs): F minor, the chords F minor 7, D flat major 7, B flat
            // minor 7 and C7; a 1940s band leader's line ending on the leading tone, a walking bass, gaps for SUBMERGE's
            // bubbles and sea.
            const std::vector<std::vector<int>> chords { { 41, 53, 56, 60, 63 }, { 37, 49, 53, 56, 60 },
                                                         { 34, 46, 49, 53, 56 }, { 36, 48, 52, 55, 58 } };
            if (type == "Atmos")
            {
                // An atmosphere (1.76.0): one dark chord (F minor 9, low) held 16 seconds, then left to die away.
                chord (e, 0.0, at (24.5), { 41, 48, 56, 60, 67 }, 90);
                wheel (12.0, 20.0, 80);
                length = 31.0 * beat;
            }
            else if (type == "Lead")
            {
                line ({ { 0, 1, 72 }, { 1, 0.5, 70 }, { 1.5, 0.5, 68 }, { 2, 2, 65 }, { 4, 1, 73 }, { 5, 1, 72 }, { 6, 2, 68 },
                        { 8, 1.5, 70 }, { 9.5, 0.5, 68 }, { 10, 2, 65 }, { 12, 4, 64 } }, 95);
                wheel (12.0, 16.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), chords[(size_t) c], 85);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                // A walking bass, a quarter note at a time (F Ab C Eb, Db F Ab F, Bb Db F Ab, C E G Bb).
                const int walk[4][4] { { 41, 44, 48, 51 }, { 37, 41, 44, 41 }, { 34, 37, 41, 44 }, { 36, 40, 43, 46 } };
                for (int c = 0; c < 4; ++c)
                    if (rig.tags.contains ("Drone"))   // a drone holds each bar's root (it swells in over a second and more)
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { walk[c][0] - 12 }, 100);
                    else
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.85), { walk[c][k] - 12 }, k == 0 ? 110 : 90);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                // A chord each bar with the pedal, then a slow melody over it.
                const int tune[] { 72, 68, 65, 67 };
                for (int c = 0; c < 4; ++c)
                {
                    pedal (c * 4.0 + 0.05, c * 4.0 + 3.9);
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.8), chords[(size_t) c], 75);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), std::vector<int> { tune[c] }, 68);
                }
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    auto notes = chords[(size_t) c];
                    notes.erase (notes.begin());
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { notes[0] + 12, notes[1] + 12, notes[2] + 12 }, 95);
                }
                length = 19.0 * beat;
            }
        }
        else if (stolen)
        {
            // Our own phrases (none from the series): B minor, the chords B minor, G, D, A; a lonely, slow line with long
            // notes and gaps for AFTERMATH's room to ring, the pianos with the sustain pedal.
            const std::vector<std::vector<int>> chords { { 35, 47, 54, 59, 62 }, { 31, 43, 55, 59, 62 },
                                                         { 38, 50, 54, 57, 62 }, { 33, 45, 52, 57, 61 } };
            if (type == "Lead")
            {
                line ({ { 0, 1.5, 66 }, { 1.5, 0.5, 69 }, { 2, 2, 71 }, { 4, 1, 74 }, { 5, 1, 73 }, { 6, 2, 71 },
                        { 8, 1.5, 69 }, { 9.5, 0.5, 66 }, { 10, 2, 64 }, { 12, 4, 66 } }, 95);
                wheel (12.0, 16.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), chords[(size_t) c], 85);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                const int roots4[] { 35, 31, 38, 33 };   // B1 G1 D2 A1: steady eighths, a gap at each bar's end
                for (int c = 0; c < 4; ++c)
                    for (int k = 0; k < 8; ++k)
                        if (k != 7)
                            chord (e, at (c * 4.0 + k * 0.5), at (c * 4.0 + k * 0.5 + 0.4), { roots4[c] }, k % 2 == 0 ? 110 : 85);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                // A chord each bar with the pedal, then a slow, sparse melody over it.
                const int tune[] { 74, 71, 69, 66 };
                for (int c = 0; c < 4; ++c)
                {
                    pedal (c * 4.0 + 0.05, c * 4.0 + 3.9);
                    auto notes = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.8), notes, 70);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), std::vector<int> { tune[c] }, 62);
                }
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    auto notes = chords[(size_t) c];
                    notes.erase (notes.begin());
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { notes[0] + 12, notes[1] + 12, notes[2] + 12 }, 95);
                }
                length = 19.0 * beat;
            }
        }
        else if (twin)
        {
            // Our own phrases (none from the series): E minor, the chords E minor, C, G, D; a defiant lead line with a
            // held note at the end, short notes and gaps where OVERCHARGE's crystals and repeats can be heard.
            const std::vector<std::vector<int>> chords { { 40, 52, 59, 64, 67 }, { 36, 52, 55, 60, 64 },
                                                         { 43, 55, 59, 62, 67 }, { 38, 54, 57, 62, 66 } };
            if (type == "Lead")
            {
                line ({ { 0, 0.5, 64 }, { 0.5, 0.5, 67 }, { 1, 1, 71 }, { 2, 0.5, 69 }, { 2.5, 0.5, 67 }, { 3, 1, 66 },
                        { 4, 1.5, 64 }, { 6, 0.5, 71 }, { 6.5, 0.5, 72 }, { 7, 1, 74 }, { 8, 1, 76 }, { 9, 0.5, 74 },
                        { 9.5, 0.5, 72 }, { 10, 1, 71 }, { 12, 4, 71 } }, 105);
                wheel (12.0, 16.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), chords[(size_t) c], 90);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                const int roots4[] { 40, 36, 43, 38 };   // E2 C2 G2 D2: bouncing eighths, accents on the beat
                for (int c = 0; c < 4; ++c)
                    for (int k = 0; k < 8; ++k)
                        if (k != 3 && k != 7)
                            chord (e, at (c * 4.0 + k * 0.5), at (c * 4.0 + k * 0.5 + (rig.name == "Wobble Drop" ? 0.48 : 0.35)),
                                   { roots4[c] - (k % 4 == 0 ? 12 : 0) }, k % 2 == 0 ? 115 : 85);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    auto notes = chords[(size_t) c];
                    notes.erase (notes.begin());
                    chord (e, at (c * 4.0), at (c * 4.0 + 1.6), notes, 95);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 2.4), std::vector<int> { notes[2] + 12 }, 80);
                    chord (e, at (c * 4.0 + 3.0), at (c * 4.0 + 3.4), std::vector<int> { notes[1] + 12 }, 75);
                }
                length = 20.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    auto notes = chords[(size_t) c];
                    notes.erase (notes.begin());
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { notes[0] + 12, notes[1] + 12, notes[2] + 12 }, 100);
                }
                length = 19.0 * beat;
            }
        }
        else if (maestro)
        {
            // Our own phrases (none from any film or trailer): a heroic line of fifths and steps in D minor, the
            // trailer's chords (D minor, B flat, F, C), low hits and a driving ostinato. The mod wheel is the
            // dynamics: it starts at a mezzo-forte and rides up to fortissimo and back.
            const auto dyn = [&] (double from, double to, int a, int b)
            {
                for (int k = 0; k <= 16; ++k)
                    e.push_back ({ at (from + (to - from) * k / 16.0),
                                   juce::MidiMessage::controllerEvent (1, 1, (int) std::round (a + (b - a) * k / 16.0)) });
            };
            e.push_back ({ 0.0, juce::MidiMessage::controllerEvent (1, 1, 80) });
            const std::vector<std::vector<int>> chords { { 38, 50, 57, 62, 65 }, { 34, 50, 58, 62, 65 },
                                                         { 41, 53, 57, 60, 65 }, { 36, 52, 55, 60, 64 } };
            if (type == "Lead")
            {
                line ({ { 0, 1, 62 }, { 1, 0.5, 69 }, { 1.5, 0.5, 67 }, { 2, 2, 69 }, { 4, 1, 65 }, { 5, 1, 67 }, { 6, 2, 62 },
                        { 8, 1, 70 }, { 9, 1, 69 }, { 10, 1, 67 }, { 11, 1, 65 }, { 12, 4, 69 } }, 100);
                dyn (6.0, 12.0, 80, 124);
                dyn (13.0, 16.0, 124, 70);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), chords[(size_t) c], 90);
                dyn (0.0, 12.0, 40, 127);   // the build
                dyn (12.0, 15.5, 127, 60);
                length = 21.0 * beat;
            }
            else if (type == "Bass" && rig.name == "Ostinato Cellos")
            {
                const int roots4[] { 38, 34, 41, 36 };   // D2 Bb1 F2 C2: the arp drives each
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { roots4[c], roots4[c] + 7 }, 100);
                dyn (4.0, 14.0, 70, 127);
                length = 19.0 * beat;
            }
            else if (type == "Bass" && rig.name == "Brass Hits")
            {
                const int roots4[] { 38, 34, 41, 36 };
                for (int c = 0; c < 4; ++c)
                    for (const auto t : { 0.0, 1.5, 3.0 })
                        chord (e, at (c * 4.0 + t), at (c * 4.0 + t + 0.6), { roots4[c] - 12, roots4[c] }, t == 0.0 ? 120 : 95);
                dyn (8.0, 14.0, 80, 127);
                length = 20.0 * beat;
            }
            else if (type == "Bass")
            {
                line ({ { 0, 3.8, 38 }, { 4, 3.8, 34 }, { 8, 3.8, 41 }, { 12, 3.8, 36 } }, 100);
                dyn (4.0, 12.0, 60, 124);
                dyn (12.0, 15.5, 124, 70);
                length = 19.0 * beat;
            }
            else if (type == "Keys" && rig.name == "War Drums Hit")
            {
                // Hits on the beat, then a roll building into the last hit.
                line ({ { 0, 1, 38 }, { 2, 1, 33 }, { 4, 1, 38 }, { 5.5, 0.5, 38 }, { 6, 1, 33 }, { 8, 1, 38 }, { 10, 1, 33 } }, 115);
                for (int k = 0; k < 16; ++k)
                    chord (e, at (12.0 + k * 0.125), at (12.0 + k * 0.125 + 0.1), { k % 2 == 0 ? 38 : 33 }, 60 + k * 4);
                chord (e, at (14.0), at (15.0), { 38 }, 127);
                dyn (8.0, 14.0, 70, 127);
                length = 21.0 * beat;
            }
            else if (type == "Keys" && rig.name == "Trailer Piano")
            {
                line ({ { 0, 3, 26 }, { 0, 3, 38 }, { 4, 3, 22 }, { 4, 3, 34 }, { 8, 3, 29 }, { 8, 3, 41 }, { 12, 4, 24 }, { 12, 4, 36 } }, 110);
                line ({ { 2, 1, 62 }, { 6, 1, 65 }, { 10, 1, 69 }, { 14, 2, 67 } }, 70);
                length = 21.0 * beat;
            }
            else if (type == "Keys")
            {
                line ({ { 0, 0.5, 74 }, { 0.5, 0.5, 77 }, { 1, 0.5, 81 }, { 1.5, 0.5, 79 }, { 2, 1, 77 }, { 4, 0.5, 74 },
                        { 4.5, 0.5, 76 }, { 5, 1, 77 }, { 6, 2, 69 }, { 8, 0.5, 70 }, { 8.5, 0.5, 74 }, { 9, 0.5, 77 },
                        { 9.5, 0.5, 82 }, { 10, 2, 81 }, { 12, 4, 74 } }, 95);
                length = 19.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    auto notes = chords[(size_t) c];
                    notes.erase (notes.begin());   // no bass note: the arp runs the chord
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { notes[0] + 12, notes[1] + 12, notes[2] + 12 }, 100);
                }
                dyn (4.0, 14.0, 70, 127);
                length = 19.0 * beat;
            }
        }
        else if (hyper)
        {
            // Our own phrases (none from the films): a fanfare of fourths and fifths in dotted rhythms, a marching
            // eighth-note ostinato, minor chords moving by thirds, short notes and gaps where MACRO 3 can be heard.
            if (type == "Lead")
            {
                line ({ { 0, 0.75, 62 }, { 0.75, 0.25, 62 }, { 1, 1, 67 }, { 2, 1.5, 74 }, { 3.5, 0.5, 72 }, { 4, 0.75, 70 },
                        { 4.75, 0.25, 69 }, { 5, 1, 70 }, { 6, 2, 67 }, { 8, 0.75, 65 }, { 8.75, 0.25, 67 }, { 9, 1, 70 },
                        { 10, 1, 74 }, { 11, 1, 77 }, { 12, 4, 74 } }, 105);
                wheel (12.0, 16.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                chord (e, at (0), at (3.9), { 43, 55, 58, 62 }, 90);    // G minor
                chord (e, at (4), at (7.9), { 39, 55, 58, 63 }, 90);    // E flat
                chord (e, at (8), at (11.9), { 46, 53, 58, 62 }, 90);   // B flat
                chord (e, at (12), at (15.6), { 38, 54, 57, 62 }, 90);  // D
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                // A marching ostinato in eighths, accented on the beat, moving down by step each bar.
                for (int bar = 0; bar < 4; ++bar)
                {
                    const int roots4[] { 31, 31, 27, 26 };   // G1 G1 Eb1 D1
                    const auto r = roots4[bar] + 12;
                    const std::vector<int> figure { r, r, r + 3, r, r + 1, r, r - 2, r };
                    for (int k = 0; k < 8; ++k)
                        chord (e, at (bar * 4 + k * 0.5), at (bar * 4 + k * 0.5 + 0.4), { figure[(size_t) k] }, k % 2 == 0 ? 115 : 85);
                }
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                const auto comp = [&] (double bar, std::initializer_list<int> notes)
                {
                    chord (e, at (bar), at (bar + 1.4), notes, 100);
                    chord (e, at (bar + 1.5), at (bar + 1.9), notes, 80);
                    chord (e, at (bar + 3.0), at (bar + 3.8), notes, 90);
                };
                comp (0.0, { 43, 55, 58, 62 });
                comp (4.0, { 39, 55, 58, 63 });
                comp (8.0, { 36, 55, 60, 63 });
                chord (e, at (12), at (15), { 38, 54, 57, 62 }, 105);
                length = 19.0 * beat;
            }
            else
            {
                chord (e, at (0), at (3.9), { 55, 58, 62 }, 100);
                chord (e, at (4), at (7.9), { 55, 58, 63 }, 100);
                chord (e, at (8), at (11.9), { 53, 58, 62 }, 100);
                chord (e, at (12), at (15.9), { 54, 57, 62 }, 100);
                length = 19.0 * beat;
            }
        }
        else if (atomic)
        {
            // Short notes and gaps throughout, so NUCLEARSPRING's drip and boing can be heard between them.
            if (type == "Lead")
            {
                // A cheerful tune in C major, a leap up, a held note, an answer.
                line ({ { 0, 0.5, 67 }, { 0.5, 0.5, 69 }, { 1, 1, 72 }, { 2, 0.5, 76 }, { 2.5, 0.5, 74 }, { 3, 1, 72 },
                        { 4, 2.5, 69 }, { 8, 0.5, 65 }, { 8.5, 0.5, 67 }, { 9, 1, 69 }, { 10, 0.5, 74 }, { 10.5, 0.5, 72 },
                        { 11, 1, 71 }, { 12, 3, 72 } }, 100);
                wheel (12.0, 15.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Pad")
            {
                chord (e, at (0), at (3.9), { 48, 60, 64, 67, 69 }, 90);    // C6
                chord (e, at (4), at (7.9), { 41, 57, 60, 64, 65 }, 90);    // Fmaj7
                chord (e, at (8), at (11.9), { 38, 57, 60, 62, 65 }, 90);   // Dm7
                chord (e, at (12), at (15.6), { 43, 59, 62, 65, 67 }, 90);  // G7
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                // A walking line, a note a beat, with a stop at the end.
                line ({ { 0, 0.9, 36 }, { 1, 0.9, 40 }, { 2, 0.9, 43 }, { 3, 0.9, 45 }, { 4, 0.9, 41 }, { 5, 0.9, 45 },
                        { 6, 0.9, 48 }, { 7, 0.9, 47 }, { 8, 0.9, 38 }, { 9, 0.9, 41 }, { 10, 0.9, 45 }, { 11, 0.9, 42 },
                        { 12, 0.9, 43 }, { 13, 0.9, 47 }, { 14, 0.9, 41 }, { 15, 1.5, 36 } }, 105);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Keys")
            {
                // Comping: chords on the beat and the off-beat, then a held chord.
                const auto comp = [&] (double bar, std::initializer_list<int> notes)
                {
                    chord (e, at (bar), at (bar + 0.8), notes, 95);
                    chord (e, at (bar + 1.5), at (bar + 1.9), notes, 85);
                    chord (e, at (bar + 3.0), at (bar + 3.4), notes, 85);
                };
                comp (0.0, { 60, 64, 67, 69 });
                comp (4.0, { 57, 60, 64, 65 });
                comp (8.0, { 57, 60, 62, 65 });
                chord (e, at (12), at (15), { 59, 62, 65, 67 }, 95);
                length = 19.0 * beat;
            }
            else
            {
                chord (e, at (0), at (3.9), { 60, 64, 67, 69 }, 100);
                chord (e, at (4), at (7.9), { 57, 60, 64, 65 }, 100);
                chord (e, at (8), at (11.9), { 57, 60, 62, 65 }, 100);
                chord (e, at (12), at (15.9), { 59, 62, 65, 67 }, 100);
                length = 19.0 * beat;
            }
        }
        else if (melt)
        {
            if (type == "Lead")
            {
                // A grieving line in D minor, a half-step sigh, a long held note.
                line ({ { 0, 2, 62 }, { 2, 1, 65 }, { 3, 1, 64 }, { 4, 3, 62 }, { 8, 1.5, 69 }, { 9.5, 0.5, 70 }, { 10, 2, 69 },
                        { 12, 4, 65 } }, 95);
                wheel (12.0, 16.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Pad")
            {
                // D minor with a clashing half step, then Bb over D.
                chord (e, at (0), at (7.8), { 38, 50, 57, 62, 65 }, 90);
                chord (e, at (8), at (15.8), { 38, 50, 58, 62, 63 }, 90);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Bass")
            {
                line ({ { 0, 3.9, 26 }, { 4, 3.9, 27 }, { 8, 3.9, 26 }, { 12, 3.9, 22 } }, 105);
                wheel (8.0, 15.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Keys")
            {
                line ({ { 0, 2, 62 }, { 2, 2, 69 }, { 4, 2, 65 }, { 6, 2, 63 } }, 90);
                chord (e, at (8), at (12), { 50, 57, 62, 65 }, 90);
                chord (e, at (12), at (15), { 46, 58, 62, 63 }, 90);
                length = 20.0 * beat;
            }
            else
            {
                chord (e, at (0), at (7.9), { 62, 65, 69 }, 100);
                chord (e, at (8), at (15.9), { 62, 63, 70 }, 100);
                length = 19.0 * beat;
            }
        }
        else if (para)
        {
            // Each phrase followed by room for ECHOES to bring it back (a bar or two later, backwards, slowed, looped).
            if (type == "Lead")
            {
                // A sad line in E minor, a bar's rest, its answer, a held note.
                line ({ { 0, 1, 64 }, { 1, 1, 67 }, { 2, 1.5, 71 }, { 3.5, 0.5, 69 }, { 4, 2, 67 }, { 6, 2, 66 },
                        { 12, 1, 64 }, { 13, 1, 62 }, { 14, 2, 60 }, { 16, 4, 59 } }, 95);
                wheel (16.0, 20.0, 90);
                length = 28.0 * beat;
            }
            else if (type == "Pad")
            {
                // E minor, C major, then held while the past comes back.
                chord (e, at (0), at (7.8), { 40, 52, 59, 64, 67 }, 90);
                chord (e, at (8), at (15.8), { 36, 52, 55, 60, 64 }, 90);
                wheel (8.0, 15.0, 90);
                length = 26.0 * beat;
            }
            else if (type == "Bass")
            {
                line ({ { 0, 3.9, 28 }, { 4, 3.9, 24 }, { 8, 3.9, 31 }, { 12, 3.9, 30 } }, 105);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Keys")
            {
                // Broken chords, a bar's rest, then two chords held.
                line ({ { 0, 1, 52 }, { 1, 1, 59 }, { 2, 1, 64 }, { 3, 1, 67 }, { 4, 1, 48 }, { 5, 1, 55 }, { 6, 1, 60 }, { 7, 1, 64 } }, 85);
                chord (e, at (12), at (15.5), { 43, 55, 59, 62 }, 85);
                chord (e, at (16), at (19.5), { 47, 54, 59, 63 }, 85);
                length = 28.0 * beat;
            }
            else
            {
                // Arps: E minor, then C major, a bar's rest.
                chord (e, at (0), at (7.9), { 64, 67, 71 }, 100);
                chord (e, at (8), at (15.9), { 60, 64, 67 }, 100);
                length = 24.0 * beat;
            }
        }
        else
            firstHalf = false;
        if (firstHalf) {}   // MSVC allows only ~128 chained else-ifs: the chain is split in two here
        else if (noon)
        {
            // Our own phrases (none from the series): G major, the chords G, E minor, C and D; held notes so the roll
            // is heard striking them.
            const std::vector<std::vector<int>> chords { { 43, 55, 59, 62, 67 }, { 40, 52, 55, 59, 64 },
                                                         { 36, 48, 52, 55, 60 }, { 38, 50, 54, 57, 62 } };
            if (type == "Lead")
            {
                line ({ { 0, 2, 71 }, { 2, 1, 67 }, { 3, 1, 69 }, { 4, 2, 71 }, { 6, 2, 74 }, { 8, 1, 72 }, { 9, 1, 71 },
                        { 10, 2, 67 }, { 12, 2, 69 }, { 14, 2, 66 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 88);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    if (rig.tags.contains ("Drone"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { r }, 105);
                    else if (rig.tags.contains ("Walking"))   // a walk: root, third, fifth, a step to the next
                    {
                        const int walk[] { 0, 3, 7, 10 };
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.85), { r + walk[k] }, k == 0 ? 110 : 95);
                    }
                    else   // two half notes, root and fifth, sliding between
                        for (int k = 0; k < 2; ++k)
                            chord (e, at (c * 4.0 + 2 * k), at (c * 4.0 + 2 * k + 2.05), { r + (k == 1 ? 7 : 0) }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                    for (const auto t : { 0.0, 2.5 })
                        chord (e, at (c * 4.0 + t), at (c * 4.0 + t + (t == 0.0 ? 2.3 : 1.4)),
                               std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), t == 0.0 ? 100 : 85);
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (reign)
        {
            // Our own phrases (none from any band or film): D harmonic minor, the chords D minor, B flat, G minor and
            // A major at 112 BPM; held notes so ORNAMENT has notes to decorate.
            const std::vector<std::vector<int>> chords { { 38, 50, 57, 62, 65, 69 }, { 34, 46, 53, 58, 62, 65 },
                                                         { 31, 43, 50, 55, 58, 62 }, { 33, 45, 52, 57, 61, 64 } };
            if (type == "Lead")
            {
                line ({ { 0, 1.5, 74 }, { 1.5, 0.5, 76 }, { 2, 2, 77 }, { 4, 1, 76 }, { 5, 1, 74 }, { 6, 2, 70 },
                        { 8, 1, 69 }, { 9, 1, 70 }, { 10, 2, 67 }, { 12, 1, 69 }, { 13, 1, 73 }, { 14, 2.5, 74 } }, 105);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    if (rig.tags.contains ("Choir"))   // the choir's basses sing from A2 up
                    {
                        const int roots[] { 50, 46, 55, 45 };
                        line ({ { c * 4.0, 3.9, roots[c] } }, 100);
                    }
                    else   // the gallops: a note held a bar
                        line ({ { c * 4.0, 3.9, chords[(size_t) c][0] + 12 } }, 105);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Arp" && rig.tags.contains ("Drums"))
            {
                line ({ { 0, 15.9, 60 } }, 110);
                length = 18.0 * beat;
            }
            else if (type == "Keys" || type == "Pluck")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 1.9), std::vector<int> { n[2], n[3], n[4] }, 100);
                    line ({ { c * 4.0 + 2.0, 1.0, n[5] + 12 }, { c * 4.0 + 3.0, 0.9, n[4] + 12 } }, 95);
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else   // the pads and arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 92);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (sun)
        {
            // Our own phrases (none from any film): E minor at 100 BPM, Em C Am B. Call and response: a phrase in a
            // bar, a rest in the next for TALKBACK's drum to answer in, again.
            const std::vector<std::vector<int>> chords { { 40, 52, 55, 59, 64, 67 }, { 36, 48, 52, 55, 60, 64 },
                                                         { 33, 45, 52, 57, 60, 64 }, { 35, 47, 51, 54, 59, 63 } };
            if (type == "Lead")
            {
                line ({ { 0, 0.5, 76 }, { 0.5, 0.5, 79 }, { 1, 1, 81 }, { 2, 1.5, 83 },
                        { 8, 0.5, 86 }, { 8.5, 0.5, 83 }, { 9, 1, 81 }, { 10, 0.5, 79 }, { 10.5, 1, 76 } }, 105);
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Bass")
            {
                line ({ { 0, 1, 40 }, { 1, 0.5, 40 }, { 1.5, 0.5, 43 }, { 2, 1.5, 45 },
                        { 8, 1, 36 }, { 9, 0.5, 35 }, { 9.5, 0.5, 38 }, { 10, 1.5, 40 } }, 110);
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys" || type == "Pluck")
            {
                for (const auto c : { 0, 2 })
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 0.9), std::vector<int> { n[2], n[3], n[4] }, 100);
                    line ({ { c * 4.0 + 1.0, 0.5, n[5] + 12 }, { c * 4.0 + 1.5, 0.5, n[4] + 12 }, { c * 4.0 + 2.0, 1.4, n[3] + 12 } }, 95);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else   // the pads and arps: a chord held most of a bar, a rest, the drum answering over the next
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.5), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 92);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (game)
        {
            // Our own phrases (none from any game): A minor at 150 BPM, Am F C G; chords held a bar or more so
            // CARTRIDGE has notes to take turns between.
            const std::vector<std::vector<int>> chords { { 33, 57, 60, 64, 69 }, { 29, 57, 60, 65, 69 },
                                                         { 36, 55, 60, 64, 67 }, { 31, 55, 59, 62, 67 } };
            if (type == "Lead")
            {
                line ({ { 0, 1, 76 }, { 1, 0.5, 79 }, { 1.5, 0.5, 81 }, { 2, 2, 84 }, { 4, 1, 83 }, { 5, 1, 81 }, { 6, 2, 77 },
                        { 8, 0.5, 79 }, { 8.5, 0.5, 81 }, { 9, 1, 84 }, { 10, 1, 86 }, { 11, 1, 84 }, { 12, 3, 88 } }, 105);
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    line ({ { c * 4.0, 0.45, r }, { c * 4.0 + 0.5, 0.45, r }, { c * 4.0 + 1.0, 0.45, r + 12 }, { c * 4.0 + 1.5, 0.45, r },
                            { c * 4.0 + 2.0, 0.45, r }, { c * 4.0 + 2.5, 0.45, r + 7 }, { c * 4.0 + 3.0, 0.9, r + 12 } }, 110);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys" || type == "Pluck")
            {
                // Each chord struck and held two beats, then three short stabs of its top notes.
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 1.9), std::vector<int> { n[1], n[2], n[3] }, 100);
                    for (const auto s : { 2.0, 2.75, 3.5 })
                        chord (e, at (c * 4.0 + s), at (c * 4.0 + s + 0.4), std::vector<int> { n[2] + 12, n[3] + 12 }, 95);
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else   // the pads and arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 92);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (ronin)
        {
            // Our own phrases (nothing from any series): D "in", the koto's scale (D E-flat G A B-flat); the chords
            // an open D, G minor, E flat and an A with a D and an E flat over it; every note left to ring so a press
            // after it is heard.
            const std::vector<std::vector<int>> chords { { 38, 50, 57, 62, 69 }, { 31, 50, 55, 58, 62 },
                                                         { 27, 51, 55, 58, 63 }, { 33, 50, 57, 63, 69 } };
            if (type == "Lead")
            {
                line ({ { 0, 1.5, 69 }, { 1.5, 0.5, 70 }, { 2, 2, 69 }, { 4, 1, 67 }, { 5, 1, 63 }, { 6, 2, 62 },
                        { 8, 1.5, 74 }, { 9.5, 0.5, 75 }, { 10, 2, 74 }, { 12, 1, 70 }, { 13, 1, 69 }, { 14, 2.5, 67 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    if (rig.tags.contains ("Drone"))
                        line ({ { c * 4.0, 3.9, r } }, 100);
                    else
                        line ({ { c * 4.0, 1.9, r }, { c * 4.0 + 2.0, 1.4, r }, { c * 4.0 + 3.5, 0.45, r + 12 } }, 110);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys" || type == "Pluck")
            {
                // A koto-like figure: the chord's notes one by one up, then back down, each ringing.
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    line ({ { c * 4.0, 1.0, n[1] + 12 }, { c * 4.0 + 1.0, 1.0, n[2] + 12 }, { c * 4.0 + 2.0, 1.0, n[3] + 12 },
                            { c * 4.0 + 3.0, 0.9, n[4] + 12 } }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else   // the pads and arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 92);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (wicked)
        {
            // Our own phrases (none from any film): D minor, the chords D minor, B flat, G minor and A at 128 BPM; every
            // note held a beat or more so RUNNER has something to strike.
            const std::vector<std::vector<int>> chords { { 38, 50, 53, 57, 62 }, { 34, 46, 50, 53, 58 },
                                                         { 31, 43, 46, 50, 55 }, { 33, 45, 49, 52, 57 } };
            if (type == "Lead")
            {
                line ({ { 0, 2, 74 }, { 2, 1, 72 }, { 3, 1, 69 }, { 4, 2, 70 }, { 6, 2, 74 }, { 8, 1.5, 70 }, { 9.5, 0.5, 69 },
                        { 10, 2, 67 }, { 12, 2, 69 }, { 14, 2, 73 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    line ({ { c * 4.0, 1.9, r }, { c * 4.0 + 2.0, 1.4, r }, { c * 4.0 + 3.5, 0.45, r + 12 } }, 110);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const std::vector<int> n (chords[(size_t) c].begin() + 1, chords[(size_t) c].end());
                    chord (e, at (c * 4.0), at (c * 4.0 + 1.9), n, 100);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.9), n, 85);
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Pluck")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    line ({ { c * 4.0, 1.0, n[2] + 12 }, { c * 4.0 + 1.0, 1.0, n[3] + 12 }, { c * 4.0 + 2.0, 1.9, n[4] + 12 } }, 105);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else   // the pads and arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 92);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (cyber)
        {
            // Our own phrases (none from any film): F minor, the chords F minor, D flat, B flat minor and C at 95 BPM;
            // every note held a beat or more so RELENTLESS has something to strike.
            const std::vector<std::vector<int>> chords { { 29, 53, 56, 60, 65 }, { 25, 53, 56, 61, 65 },
                                                         { 34, 53, 58, 61, 65 }, { 36, 52, 55, 60, 64 } };
            if (type == "Lead")
            {
                line ({ { 0, 3, 72 }, { 3, 1, 70 }, { 4, 2, 68 }, { 6, 2, 65 }, { 8, 3, 73 }, { 11, 1, 72 }, { 12, 2, 70 },
                        { 14, 2, 67 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    line ({ { c * 4.0, 2.9, r }, { c * 4.0 + 3.0, 0.9, r + 12 } }, 110);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const std::vector<int> n (chords[(size_t) c].begin() + 1, chords[(size_t) c].end());
                    chord (e, at (c * 4.0), at (c * 4.0 + 2.9), n, 100);
                    chord (e, at (c * 4.0 + 3.0), at (c * 4.0 + 3.9), n, 85);
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Pluck")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    line ({ { c * 4.0, 1.0, n[2] + 12 }, { c * 4.0 + 1.0, 1.0, n[3] + 12 }, { c * 4.0 + 2.0, 1.9, n[4] + 12 } }, 105);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else   // the pads and arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 92);
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (steel)
        {
            // Our own phrases (none from any film or record): F minor, the chords F minor, D flat, A flat and E flat at
            // 140 BPM; the basses held in half-time so a wobble has notes to move, the stabs short, the arps held.
            const std::vector<std::vector<int>> chords { { 29, 53, 56, 60, 65 }, { 25, 49, 53, 56, 61 },
                                                         { 32, 56, 60, 63, 68 }, { 27, 51, 55, 58, 63 } };
            if (type == "Lead")
            {
                line ({ { 0, 1, 72 }, { 1, 0.5, 75 }, { 1.5, 1.5, 77 }, { 3, 1, 75 }, { 4, 1, 73 }, { 5, 0.5, 72 }, { 5.5, 2.5, 68 },
                        { 8, 1, 72 }, { 9, 0.5, 75 }, { 9.5, 1.5, 80 }, { 11, 1, 79 }, { 12, 1, 75 }, { 13, 1, 77 }, { 14, 2, 72 } }, 105);
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 90);
                wheel (8.0, 15.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Bass")
            {
                // Half-time: the root held for most of two beats, a stab, an octave jump into the next chord.
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0] + 12;
                    line ({ { c * 4.0, 1.8, r }, { c * 4.0 + 2.0, 0.9, r }, { c * 4.0 + 3.0, 0.45, r + 12 }, { c * 4.0 + 3.5, 0.45, r } }, 110);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const std::vector<int> n (chords[(size_t) c].begin() + 1, chords[(size_t) c].end());
                    if (rig.tags.contains ("Stab"))
                        for (const auto h : { 0.0, 0.75, 1.5, 3.0 })
                            chord (e, at (c * 4.0 + h), at (c * 4.0 + h + 0.35), n, 110);
                    else
                    {
                        chord (e, at (c * 4.0), at (c * 4.0 + 1.4), n, 100);
                        chord (e, at (c * 4.0 + 1.5), at (c * 4.0 + 1.9), n, 80);
                        chord (e, at (c * 4.0 + 2.5), at (c * 4.0 + 3.8), n, 95);
                    }
                }
                wheel (8.0, 14.0, 90);
                length = 19.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1], n[2], n[3] }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 18.0 * beat;
            }
        }
        else if (descent)
        {
            // Our own phrases (none from the series): D minor, the chords D minor, B flat, G minor and A; held notes so
            // the gears' pattern is heard cutting them.
            const std::vector<std::vector<int>> chords { { 38, 50, 53, 57, 62 }, { 34, 46, 50, 53, 58 },
                                                         { 31, 43, 46, 50, 55 }, { 33, 45, 49, 52, 57 } };
            if (type == "Lead")
            {
                line ({ { 0, 2, 69 }, { 2, 1, 65 }, { 3, 1, 67 }, { 4, 2, 70 }, { 6, 2, 69 }, { 8, 1, 67 }, { 9, 1, 65 },
                        { 10, 2, 62 }, { 12, 2, 64 }, { 14, 2, 61 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 88);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    if (rig.tags.contains ("Drone"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { r }, 105);
                    else if (rig.tags.contains ("Walking"))   // a walk: root, third, fifth, a step to the next
                    {
                        const int walk[] { 0, 3, 7, 10 };
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.85), { r + walk[k] }, k == 0 ? 110 : 95);
                    }
                    else   // two half notes, root and fifth, sliding between
                        for (int k = 0; k < 2; ++k)
                            chord (e, at (c * 4.0 + 2 * k), at (c * 4.0 + 2 * k + 2.05), { r + (k == 1 ? 7 : 0) }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                    for (const auto t : { 0.0, 2.5 })
                        chord (e, at (c * 4.0 + t), at (c * 4.0 + t + (t == 0.0 ? 2.3 : 1.4)),
                               std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), t == 0.0 ? 100 : 85);
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (divide)
        {
            // Our own phrases (none from the series): E minor, the chords E minor, C, A minor and B (the dominant's D#
            // pulled into key by CROSSROADS); held notes so each bar's side is heard, light then dark.
            const std::vector<std::vector<int>> chords { { 40, 52, 55, 59, 64 }, { 36, 48, 52, 55, 60 },
                                                         { 33, 45, 48, 52, 57 }, { 35, 47, 51, 54, 59 } };
            if (type == "Lead")
            {
                line ({ { 0, 2, 71 }, { 2, 1, 67 }, { 3, 1, 69 }, { 4, 2, 72 }, { 6, 2, 71 }, { 8, 1, 69 }, { 9, 1, 67 },
                        { 10, 2, 64 }, { 12, 2, 66 }, { 14, 2, 71 } }, 100);
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else if (type == "Pad")
            {
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), 88);
                wheel (8.0, 15.0, 90);
                length = 22.0 * beat;
            }
            else if (type == "Bass")
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto r = chords[(size_t) c][0];
                    if (rig.tags.contains ("Drone"))
                        chord (e, at (c * 4.0), at (c * 4.0 + 3.9), { r }, 105);
                    else if (rig.tags.contains ("Walking"))   // a walk: root, third, fifth, a step to the next
                    {
                        const int walk[] { 0, 3, 7, 10 };
                        for (int k = 0; k < 4; ++k)
                            chord (e, at (c * 4.0 + k), at (c * 4.0 + k + 0.85), { r + walk[k] }, k == 0 ? 110 : 95);
                    }
                    else   // two half notes, root and fifth, sliding between
                        for (int k = 0; k < 2; ++k)
                            chord (e, at (c * 4.0 + 2 * k), at (c * 4.0 + 2 * k + 2.05), { r + (k == 1 ? 7 : 0) }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
            else if (type == "Keys")
            {
                for (int c = 0; c < 4; ++c)
                    for (const auto t : { 0.0, 2.5 })
                        chord (e, at (c * 4.0 + t), at (c * 4.0 + t + (t == 0.0 ? 2.3 : 1.4)),
                               std::vector<int> (chords[(size_t) c].begin() + 1, chords[(size_t) c].end()), t == 0.0 ? 100 : 85);
                wheel (8.0, 14.0, 90);
                length = 21.0 * beat;
            }
            else   // the arps: chords held a bar each
            {
                for (int c = 0; c < 4; ++c)
                {
                    const auto& n = chords[(size_t) c];
                    chord (e, at (c * 4.0), at (c * 4.0 + 3.9), std::vector<int> { n[1] + 12, n[2] + 12, n[3] + 12 }, 100);
                }
                wheel (8.0, 14.0, 90);
                length = 20.0 * beat;
            }
        }
        else if (sev && type == "Lead")
        {
            // A cheerful phrase in F major, then the same shape turned to D minor, ending on a held note.
            line ({ { 0, 0.5, 65 }, { 0.5, 0.5, 69 }, { 1, 0.5, 72 }, { 1.5, 0.5, 69 }, { 2, 1, 70 }, { 3, 1, 67 },
                    { 4, 0.5, 62 }, { 4.5, 0.5, 65 }, { 5, 0.5, 69 }, { 5.5, 0.5, 65 }, { 6, 1, 64 }, { 7, 1, 61 },
                    { 8, 1, 62 }, { 9, 1, 65 }, { 10, 2, 64 }, { 12, 4, 62 } }, 100);
            wheel (12.0, 16.0, 100);
            length = 20.0 * beat;
        }
        else if (sev && type == "Pad")
        {
            // F major, then D minor: the bright surface and what's under it.
            chord (e, at (0), at (7.8), { 41, 53, 57, 60, 65 }, 90);
            chord (e, at (8), at (15.8), { 38, 50, 57, 62, 65 }, 90);
            wheel (10.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (sev && type == "Bass")
        {
            // Held roots, a bar each: D, Bb, F, A.
            line ({ { 0, 3.9, 38 }, { 4, 3.9, 34 }, { 8, 3.9, 41 }, { 12, 3.9, 33 } }, 105);
            wheel (8.0, 15.0, 90);
            length = 19.0 * beat;
        }
        else if (sev && type == "Keys")
        {
            // The melancholy piano figure: Dm, Bb, F, A, with a high answer.
            const std::initializer_list<int> chords[] = { { 50, 57, 62, 65 }, { 46, 58, 62, 65 }, { 53, 57, 60, 65 }, { 45, 57, 61, 64 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4.0), at (c * 4.0 + 3.0), notes, 90);
                ++c;
            }
            line ({ { 1, 1, 74 }, { 2, 1, 72 }, { 5, 1, 74 }, { 6, 1, 70 }, { 9, 1, 72 }, { 13, 2, 73 } }, 80);
            length = 20.0 * beat;
        }
        else if (sev)
        {
            chord (e, at (0), at (7.9), { 50, 53, 57 }, 100);
            chord (e, at (8), at (15.9), { 53, 57, 60 }, 100);
            length = 19.0 * beat;
        }
        else if (super && type == "Lead")
        {
            // A searching line in C minor: a phrase, the same phrase changed, then a long held note.
            line ({ { 0, 1, 60 }, { 1, 0.5, 63 }, { 1.5, 0.5, 67 }, { 2, 2, 65 }, { 4, 1, 60 }, { 5, 0.5, 63 }, { 5.5, 0.5, 68 },
                    { 6, 2, 67 }, { 8, 1, 70 }, { 9, 1, 68 }, { 10, 2, 67 }, { 12, 4, 72 } }, 100);
            wheel (12.0, 16.0, 100);
            length = 20.0 * beat;
        }
        else if (super && type == "Pad")
        {
            // C minor, then A flat major over C: two versions of the same place.
            chord (e, at (0), at (7.8), { 36, 48, 55, 63, 67 }, 90);
            chord (e, at (8), at (15.8), { 32, 48, 56, 63, 68 }, 90);
            wheel (10.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (super && type == "Bass")
        {
            if (rig.name == "Probability Bass")   // held notes: TRAVEL does the movement
                line ({ { 0, 3.8, 36 }, { 4, 3.8, 32 }, { 8, 3.8, 39 }, { 12, 3.8, 34 } }, 105);
            else   // a pulse on the beat, with gaps, so Event Horizon's fall is heard
            {
                constexpr int roots[] = { 36, 32, 39, 34 };
                for (int k = 0; k < 16; ++k)
                    if (k % 4 != 3)
                        line ({ { k * 1.0, 0.7, roots[k / 4] } }, k % 2 == 0 ? 110 : 90);
            }
            wheel (8.0, 15.0, 90);
            length = 19.0 * beat;
        }
        else if (super && type == "Keys")
        {
            // Cm, Ab, Eb, Bb: sparse chords and a high answer.
            const std::initializer_list<int> chords[] = { { 48, 55, 60, 63 }, { 44, 56, 60, 63 }, { 51, 55, 58, 63 }, { 46, 58, 62, 65 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4.0), at (c * 4.0 + 3.0), notes, 90);
                ++c;
            }
            line ({ { 1, 1, 72 }, { 5, 1, 75 }, { 9, 1, 70 }, { 13, 2, 74 } }, 80);
            length = 20.0 * beat;
        }
        else if (super)
        {
            chord (e, at (0), at (7.9), { 48, 51, 55 }, 100);
            chord (e, at (8), at (15.9), { 48, 51, 56 }, 100);
            length = 19.0 * beat;
        }
        else if (dust && type == "Lead")
        {
            // A slow, lonely line in D minor, rising to a long held note (the wheel late in it).
            line ({ { 0, 1.5, 62 }, { 1.5, 0.5, 65 }, { 2, 2, 69 }, { 4, 1, 67 }, { 5, 1, 65 }, { 6, 2, 64 },
                    { 8, 1.5, 62 }, { 9.5, 0.5, 65 }, { 10, 2, 70 }, { 12, 4, 69 } }, 100);
            wheel (12.0, 16.0, 100);
            length = 20.0 * beat;
        }
        else if (dust && type == "Pad")
        {
            // D minor, then B flat over D: slow and wide.
            chord (e, at (0), at (7.8), { 38, 50, 57, 62, 65 }, 90);
            chord (e, at (8), at (15.8), { 34, 50, 58, 62, 65 }, 90);
            wheel (10.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (dust && type == "Bass")
        {
            // Long low notes: D, B flat, G, A.
            line ({ { 0, 3.5, 26 }, { 4, 3.5, 22 }, { 8, 3.5, 31 }, { 12, 3.5, 33 } }, 110);
            wheel (8.0, 15.0, 90);
            length = 19.0 * beat;
        }
        else if (dust && type == "Keys")
        {
            // Sparse chords and a high answer: Dm, B flat, Gm, A.
            const std::initializer_list<int> chords[] = { { 50, 57, 62, 65 }, { 46, 58, 62, 65 }, { 43, 58, 62, 67 }, { 45, 57, 61, 64 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4.0), at (c * 4.0 + 3.0), notes, 90);
                ++c;
            }
            line ({ { 1, 1, 74 }, { 5, 1, 77 }, { 9, 1, 74 }, { 13, 2, 73 } }, 80);
            length = 20.0 * beat;
        }
        else if (dust)
        {
            chord (e, at (0), at (7.9), { 50, 53, 57 }, 100);
            chord (e, at (8), at (15.9), { 50, 53, 58 }, 100);
            length = 19.0 * beat;
        }
        else if (blood && type == "Lead")
        {
            // A darksynth line in F minor: driving eighths, a climb to a held high note, then a release (Siren
            // Scream dives on each release).
            line ({ { 0, 0.5, 65 }, { 0.5, 0.5, 68 }, { 1, 0.5, 72 }, { 1.5, 0.5, 70 }, { 2, 1, 68 }, { 3, 1, 67 },
                    { 4, 0.5, 65 }, { 4.5, 0.5, 68 }, { 5, 0.5, 72 }, { 5.5, 0.5, 75 }, { 6, 2, 73 }, { 8, 1, 72 },
                    { 9, 1, 70 }, { 10, 2, 68 }, { 12, 4, 77 } }, 105);
            wheel (12.0, 16.0, 100);
            length = 20.0 * beat;
        }
        else if (blood && type == "Pad")
        {
            // F minor, D flat, B flat minor, C: the dark loop.
            const std::initializer_list<int> chords[] = { { 41, 53, 56, 60, 65 }, { 37, 53, 56, 61, 65 }, { 34, 53, 58, 61, 65 }, { 36, 52, 55, 60, 64 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4.0), at (c * 4.0 + 3.9), notes, 90);
                ++c;
            }
            wheel (8.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (blood && type == "Bass")
        {
            if (rig.name == "Pump Bass")   // held notes: the pump does the rhythm
                line ({ { 0, 4, 29 }, { 4, 4, 25 }, { 8, 4, 34 }, { 12, 4, 36 } }, 105);
            else   // driving eighths
            {
                constexpr int roots[] = { 29, 25, 34, 36 };
                for (int k = 0; k < 32; ++k)
                    line ({ { k * 0.5, 0.4, roots[k / 8] + (k % 4 == 3 ? 12 : 0) } }, k % 2 == 0 ? 110 : 90);
            }
            wheel (8.0, 15.0, 90);
            length = 19.0 * beat;
        }
        else if (blood && type == "Keys")
        {
            if (rig.name == "Club Stabs")   // one key a stab (the chorder makes the chord)
            {
                constexpr int roots[] = { 53, 49, 58, 48 };
                for (int c = 0; c < 4; ++c)
                    for (const auto offset : { 0.0, 1.5, 2.5 })
                        line ({ { c * 4.0 + offset, 0.3, roots[c] } }, 110);
            }
            else
            {
                const std::initializer_list<int> chords[] = { { 53, 56, 60 }, { 49, 53, 56 }, { 46, 49, 53 }, { 48, 52, 55 } };
                int c = 0;
                for (const auto& notes : chords)
                {
                    chord (e, at (c * 4.0), at (c * 4.0 + 1.8), notes, 95);
                    chord (e, at (c * 4.0 + 2.0), at (c * 4.0 + 3.8), notes, 80);
                    ++c;
                }
                line ({ { 0, 2, 72 }, { 4, 2, 68 }, { 8, 2, 70 }, { 12, 3, 67 } }, 90);
            }
            wheel (8.0, 15.0, 100);
            length = 20.0 * beat;
        }
        else if (blood)
        {
            chord (e, at (0), at (7.9), { 65, 68, 72 }, 100);
            chord (e, at (8), at (15.9), { 61, 65, 68 }, 100);
            length = 19.0 * beat;
        }
        else if (psi && type == "Lead")
        {
            // A calling line in pelog on D (D Eb F A Bb), rising to a long held note (so Psychic Scream can build).
            line ({ { 0, 1, 62 }, { 1, 1, 63 }, { 2, 2, 65 }, { 4, 1, 69 }, { 5, 1, 70 }, { 6, 2, 69 }, { 8, 1, 65 },
                    { 9, 1, 63 }, { 10, 2, 62 }, { 12, 1, 65 }, { 13, 1, 69 }, { 14, 10, 74 } }, 100);
            wheel (18.0, 24.0, 100);
            length = 28.0 * beat;
        }
        else if (psi && type == "Pad")
        {
            // Open fifths on D, then on B flat: the chant's drone, then the shift.
            chord (e, at (0), at (11.8), { 38, 45, 50, 57, 62, 69 }, 90);
            chord (e, at (12), at (23.8), { 34, 41, 46, 53, 62, 65 }, 90);
            wheel (14.0, 22.0, 100);
            length = 30.0 * beat;
        }
        else if (psi && type == "Bass")
        {
            if (rig.name == "Night Ride")
                line ({ { 0, 8, 38 }, { 8, 4, 34 }, { 12, 4, 33 } }, 110);
            else
                line ({ { 0, 2, 38 }, { 2, 1, 39 }, { 3, 1, 41 }, { 4, 3, 38 }, { 8, 2, 45 }, { 10, 2, 46 }, { 12, 4, 38 } }, 105);
            wheel (8.0, 15.0, 90);
            length = 20.0 * beat;
        }
        else if (psi && type == "Keys")
        {
            if (rig.name == "Temple Gong")
                line ({ { 0, 4, 38 }, { 4, 4, 45 }, { 8, 4, 34 }, { 12, 6, 38 } }, 110);
            else   // a running gamelan figure in pelog on D, in eighths
            {
                constexpr int figure[] = { 62, 63, 65, 69, 70, 69, 65, 63, 62, 65, 63, 62, 57, 58, 57, 62 };
                for (int k = 0; k < 16; ++k)
                    line ({ { k * 0.5, 0.45, figure[k] } }, k % 4 == 0 ? 110 : 90);
                for (int k = 0; k < 8; ++k)
                    line ({ { 8.0 + k, 0.9, figure[k * 2] } }, 100);
            }
            length = 22.0 * beat;
        }
        else if (psi)
        {
            if (rig.name == "Interlock")
                chord (e, at (0), at (15.9), { 62 }, 100);   // one key: the root
            else
            {
                chord (e, at (0), at (7.9), { 62, 65, 69 }, 100);
                chord (e, at (8), at (15.9), { 58, 62, 65 }, 100);
            }
            length = 20.0 * beat;
        }
        else if (refract && type == "Lead")
        {
            // A slow, searching line in E minor that slips by half steps (the F natural, the D sharp), long notes to
            // hear each sound change as it's held.
            line ({ { 0, 3, 64 }, { 3, 1, 65 }, { 4, 4, 67 }, { 8, 2, 71 }, { 10, 1, 72 }, { 11, 1, 71 }, { 12, 2, 67 },
                    { 14, 1, 66 }, { 15, 1, 63 }, { 16, 4, 64 } }, 95);
            wheel (16.0, 20.0, 100);
            length = 24.0 * beat;
        }
        else if (refract && type == "Pad")
        {
            // E minor, then a C major chord with an F natural in it (the half step against E): beautiful, then wrong.
            chord (e, at (0), at (7.8), { 40, 52, 59, 64, 67, 71 }, 90);
            chord (e, at (8), at (15.8), { 36, 52, 55, 60, 65, 72 }, 90);
            wheel (10.0, 15.0, 100);
            length = 24.0 * beat;
        }
        else if (refract && type == "Bass")
        {
            line ({ { 0, 6, 28 }, { 6, 2, 29 }, { 8, 4, 24 }, { 12, 4, 27 } }, 100);
            wheel (8.0, 15.0, 90);
            length = 20.0 * beat;
        }
        else if (refract && type == "Keys")
        {
            if (rig.name == "Folk Pluck")
            {
                // Fingerpicked: a low string and broken chords in eighths, Em - C - Am - B.
                const int roots[] = { 40, 36, 45, 47 };
                const std::initializer_list<int> shapes[] = { { 52, 55, 59, 64 }, { 52, 55, 60, 64 }, { 52, 57, 60, 64 }, { 51, 54, 59, 63 } };
                for (int c = 0; c < 4; ++c)
                {
                    line ({ { c * 4.0, 2.0, roots[c] } }, 80);
                    double t = c * 4.0 + 0.5;
                    for (const auto note : shapes[c])
                    {
                        line ({ { t, 1.4, note } }, 65);
                        t += 0.5;
                    }
                    line ({ { c * 4.0 + 2.5, 1.4, *(shapes[c].begin() + 2) } }, 60);
                }
                length = 20.0 * beat;
            }
            else
            {
                line ({ { 0, 2, 64 }, { 2, 2, 71 }, { 4, 3, 67 }, { 8, 2, 76 }, { 10, 2, 75 }, { 12, 4, 64 } }, 95);
                chord (e, at (0), at (3.8), { 52 }, 70);
                chord (e, at (8), at (11.8), { 48 }, 70);
                length = 22.0 * beat;
            }
        }
        else if (refract)
        {
            chord (e, at (0), at (7.9), { 64, 67, 71 }, 100);
            chord (e, at (8), at (15.9), { 60, 64, 65 }, 100);
            length = 21.0 * beat;
        }
        else if (ascent && type == "Lead")
        {
            // A chant-like line in D Dorian: stepwise, rising to the fifth and settling, with a long held note.
            line ({ { 0, 2, 62 }, { 2, 1, 64 }, { 3, 1, 65 }, { 4, 3, 67 }, { 7, 1, 65 }, { 8, 2, 69 }, { 10, 1, 71 },
                    { 11, 1, 69 }, { 12, 4, 62 } }, rig.name == "Soprano Call" ? 100 : 95);
            if (rig.name == "Soprano Call")
                line ({ { 16, 3, 74 } }, 100);
            wheel (8.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (ascent && type == "Pad")
        {
            // Wide voicings, so the basses sing low and the sopranos high: D minor, then B flat.
            chord (e, at (0), at (7.8), { 38, 50, 57, 62, 65, 69 }, 92);
            chord (e, at (8), at (15.8), { 34, 50, 58, 62, 65, 70 }, 92);
            if (rig.name != "Monk Chant")
                wheel (10.0, 15.0, 100);
            length = 24.0 * beat;
        }
        else if (ascent && type == "Bass")
        {
            if (rig.name == "Battle Strings")
                line ({ { 0, 8, 38 }, { 8, 4, 34 }, { 12, 4, 36 } }, 110);
            else
                line ({ { 0, 6, 38 }, { 6, 2, 36 }, { 8, 4, 34 }, { 12, 4, 33 } }, 100);
            if (rig.name == "Deep Brass")
                pressure (8.0, 15.0, 100);
            length = 21.0 * beat;
        }
        else if (ascent && type == "Keys")
        {
            if (rig.name == "Choir Stabs")
            {
                const std::initializer_list<int> chords[] = { { 38, 50, 57, 62, 69 }, { 34, 46, 58, 62, 70 }, { 36, 48, 55, 60, 67 }, { 33, 45, 57, 61, 69 } };
                int c = 0;
                for (const auto& notes : chords)
                {
                    for (const auto offset : { 0.0, 1.5, 3.0 })
                        chord (e, at (c * 4 + offset), at (c * 4 + offset + 0.5), notes, offset == 0.0 ? 115 : 100);
                    ++c;
                }
            }
            else if (rig.name == "Ancient Bells")
                line ({ { 0, 2, 50 }, { 3, 2, 57 }, { 6, 2, 53 }, { 9, 2, 55 }, { 12, 3, 50 } }, 100);
            else
            {
                const int bass[] = { 38, 34, 41, 33 };
                const std::initializer_list<int> hands[] = { { 50, 53, 57 }, { 50, 53, 58 }, { 48, 53, 57 }, { 49, 52, 57 } };
                for (int c = 0; c < 4; ++c)
                {
                    chord (e, at (c * 4), at (c * 4 + 3.9), { bass[c] }, 60);
                    chord (e, at (c * 4 + 1), at (c * 4 + 3.9), hands[c], 50);
                    pedal (c * 4 + 0.05, c * 4 + 3.95);
                }
                line ({ { 0, 2, 69 }, { 2, 2, 67 }, { 4, 3, 65 }, { 8, 2, 64 }, { 10, 2, 65 }, { 12, 4, 62 } }, 65);
            }
            length = 22.0 * beat;
        }
        else if (ascent)
        {
            chord (e, at (0), at (7.9), { 62, 65, 69 }, 100);
            chord (e, at (8), at (15.9), { 58, 62, 65 }, 100);
            length = 21.0 * beat;
        }
        else if (fury && type == "Lead" && rig.name == "Lone Cello")
        {
            // A slow line over the salt flats, each note bowed long.
            line ({ { 0, 3, 62 }, { 3, 1, 65 }, { 4, 4, 69 }, { 8, 2, 67 }, { 10, 2, 65 }, { 12, 4, 62 } }, 100);
            wheel (4.0, 8.0, 100);
            length = 20.0 * beat;
        }
        else if (fury && type == "Lead")
        {
            // A screaming riff in D minor: a run up through the flat second, a held high note with the wheel,
            // a bend dive at the end.
            line ({ { 0, 0.5, 62 }, { 0.5, 0.5, 63 }, { 1, 0.5, 65 }, { 1.5, 0.5, 67 }, { 2, 2, 69 }, { 4, 0.75, 70 },
                    { 4.75, 0.75, 69 }, { 5.5, 0.5, 67 }, { 6, 2, 69 }, { 8, 1, 74 }, { 9, 1, 72 }, { 10, 4, 74 },
                    { 14, 2, 69 } }, 110);
            wheel (10.0, 14.0, 110);
            for (int k = 0; k <= 16; ++k)   // a whammy dive on the last note
                e.push_back ({ at (14.5 + k * 1.2 / 16.0), juce::MidiMessage::pitchWheel (1, 8192 - k * 512) });
            e.push_back ({ at (16.5), juce::MidiMessage::pitchWheel (1, 8192) });
            length = 19.0 * beat;
        }
        else if (fury && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 38, 50, 57, 62 }, 95);
            chord (e, at (8), at (15.8), { 39, 51, 58, 63 }, 95);   // the flat second, a Phrygian lift
            wheel (8.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (fury && type == "Bass")
        {
            if (rig.name == "Sand Engine")
                line ({ { 0, 8, 26 }, { 8, 4, 27 }, { 12, 4, 24 } }, 110);
            else
                line ({ { 0, 0.75, 26 }, { 0.75, 0.75, 26 }, { 1.5, 0.5, 27 }, { 2, 1.5, 26 }, { 4, 0.75, 26 }, { 4.75, 0.75, 26 },
                        { 5.5, 0.5, 29 }, { 6, 1.5, 27 }, { 8, 0.75, 26 }, { 8.75, 0.75, 26 }, { 9.5, 0.5, 27 }, { 10, 1.5, 26 },
                        { 12, 2, 24 }, { 14, 2, 27 } }, 110);
            wheel (8.0, 15.0, 110);
            length = 19.0 * beat;
        }
        else if (fury && type == "Keys" && rig.name == "Speaker Stack")
        {
            // Power chords from single notes (the chorder holds the fifth and octave): a driving riff on the roots.
            const int roots[] = { 38, 38, 39, 38, 41, 38, 39, 36 };
            for (int k = 0; k < 8; ++k)
                for (const auto offset : { 0.0, 0.75, 1.5 })
                    chord (e, at (k * 2 + offset), at (k * 2 + offset + (offset == 1.5 ? 0.45 : 0.3)), { roots[k] + 12 }, offset == 0.0 ? 120 : 100);
            length = 19.0 * beat;
        }
        else if (fury && type == "Keys" && rig.name != "Mirage Bells")
        {
            chord (e, at (0), at (7.8), { 50, 57, 62, 65 }, 100);
            chord (e, at (8), at (15.8), { 46, 53, 58, 62 }, 100);
            length = 21.0 * beat;
        }
        else if (fury && type == "Keys")
        {
            const std::initializer_list<int> chords[] = { { 50, 57, 62, 65 }, { 51, 58, 63, 67 }, { 48, 55, 60, 64 }, { 50, 57, 62, 65 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                for (const auto offset : { 0.0, 0.75, 1.5, 3.0 })
                    chord (e, at (c * 4 + offset), at (c * 4 + offset + 0.4), notes, offset == 0.0 ? 115 : 100);
                ++c;
            }
            length = 19.0 * beat;
        }
        else if (fury)
        {
            chord (e, at (0), at (7.9), { 62, 65, 69 }, 105);
            chord (e, at (8), at (15.9), { 63, 67, 70 }, 105);
            length = 19.0 * beat;
        }
        else if (stowaway && type == "Lead")
        {
            // Sparse and uneasy: A, a half step up and back, a tritone, long silences between.
            line ({ { 0, 2.5, 69 }, { 3, 1, 70 }, { 4, 3, 69 }, { 8, 2, 75 }, { 10.5, 1.5, 74 }, { 13, 3, 69 } }, 90);
            wheel (8.0, 15.0, 100);
            length = 21.0 * beat;
        }
        else if (stowaway && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 45, 52, 57, 60 }, 85);    // A minor, open
            chord (e, at (8), at (15.8), { 46, 52, 58, 61 }, 85);   // B flat over the E: unresolved
            wheel (10.0, 15.0, 100);
            length = 23.0 * beat;
        }
        else if (stowaway && type == "Bass")
        {
            if (rig.name == "Steam Bass")
                line ({ { 0, 1, 33 }, { 1.5, 0.5, 33 }, { 2, 1, 34 }, { 4, 1, 33 }, { 5.5, 0.5, 39 }, { 6, 2, 33 },
                        { 8, 1, 33 }, { 9.5, 0.5, 33 }, { 10, 1, 34 }, { 12, 1, 33 }, { 13.5, 0.5, 39 }, { 14, 2, 34 } }, 105);
            else
                line ({ { 0, 8, 33 }, { 8, 8, 34 } }, 100);
            if (rig.name == "Dread Brass")
                wheel (8.0, 15.0, 100);
            length = 22.0 * beat;
        }
        else if (stowaway && type == "Keys")
        {
            if (rig.name == "Data Chatter")
                for (int k = 0; k < 24; ++k)
                    chord (e, at (k * 0.5 + (k % 3 == 2 ? 0.25 : 0.0)), at (k * 0.5 + 0.2), { 69 + (k * 5) % 12 }, 90);
            else
            {
                chord (e, at (0), at (3.5), { 45, 52, 57 }, 80);
                line ({ { 4, 2, 70 }, { 6, 2, 69 } }, 70);
                chord (e, at (8), at (11.5), { 46, 52, 58 }, 80);
                line ({ { 12, 3, 63 } }, 70);
            }
            length = 20.0 * beat;
        }
        else if (stowaway)
        {
            if (rig.name == "Proximity Ping")
                chord (e, at (0), at (15.9), { 81 }, 100);
            else
            {
                chord (e, at (0), at (7.9), { 57, 60, 64 }, 95);
                chord (e, at (8), at (15.9), { 58, 61, 64 }, 95);
            }
            length = 20.0 * beat;
        }
        else if (shrine && type == "Lead")
        {
            // D minor with a folk colour: a keening line that leans on the second and the fourth.
            line ({ { 0, 2, 69 }, { 2, 1, 67 }, { 3, 1, 69 }, { 4, 3, 72 }, { 7, 1, 70 }, { 8, 2, 69 }, { 10, 1, 64 },
                    { 11, 1, 65 }, { 12, 4, 62 } }, 95);
            wheel (8.0, 15.0, 100);
            length = 20.0 * beat;
        }
        else if (shrine && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 50, 57, 62, 65 }, 90);   // D minor (open)
            chord (e, at (8), at (15.8), { 46, 58, 62, 65 }, 90);  // B flat
            if (rig.name != "Ancient Chorus")
                wheel (8.0, 15.0, 100);
            length = 24.0 * beat;
        }
        else if (shrine && type == "Bass")
        {
            if (rig.name == "Temple Drum")
                line ({ { 0, 1, 38 }, { 2, 1, 38 }, { 2.5, 1, 33 }, { 4, 1, 38 }, { 6, 1, 34 }, { 8, 1, 38 }, { 10, 1, 38 },
                        { 10.5, 1, 33 }, { 12, 1, 31 }, { 14, 1, 33 } }, 110);
            else
                line ({ { 0, 8, 38 }, { 8, 4, 34 }, { 12, 4, 33 } }, 105);
            length = 20.0 * beat;
        }
        else if (shrine && type == "Keys")
        {
            const std::initializer_list<int> chords[] = { { 50, 57, 62, 65 }, { 46, 58, 62, 65 }, { 48, 55, 60, 64 }, { 45, 57, 61, 64 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4), at (c * 4 + 2.8), notes, 85);
                line ({ { c * 4 + 2.0, 1.5, c % 2 == 0 ? 74 : 72 } }, 70);
                ++c;
            }
            length = 22.0 * beat;
        }
        else if (shrine)
        {
            chord (e, at (0), at (7.9), { 62, 65, 69 }, 95);
            chord (e, at (8), at (15.9), { 58, 62, 65 }, 95);
            length = 21.0 * beat;
        }
        else if (unspoken && type == "Lead")
        {
            // B minor, slow: a questioning line that rises and settles back where it began.
            line ({ { 0, 3, 66 }, { 3, 1, 69 }, { 4, 4, 71 }, { 8, 2, 74 }, { 10, 2, 73 }, { 12, 4, 66 } }, 95);
            if (rig.name != "Glass Voice")
                wheel (8.0, 15.0, 100);
            else
                wheel (4.0, 8.0, 90);
            length = 21.0 * beat;
        }
        else if (unspoken && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 47, 54, 59, 62 }, 90);   // B minor
            chord (e, at (8), at (15.8), { 43, 55, 59, 62 }, 90);  // G major
            if (rig.name == "Low Mist")
                wheel (8.0, 15.0, 110);
            length = 24.0 * beat;
        }
        else if (unspoken && type == "Bass")
        {
            line ({ { 0, 8, 35 }, { 8, 4, 31 }, { 12, 4, 30 } }, 105);
            if (rig.name == "Tidal Swell")
                pressure (8.0, 15.0, 100);
            else if (rig.name == "Vast Hull")
                wheel (6.0, 14.0, 110);
            length = 21.0 * beat;
        }
        else if (unspoken && type == "Keys")
        {
            // Sparse: B minor, G, D, F sharp, a note answered by silence.
            const std::initializer_list<int> chords[] = { { 47, 59, 62, 66 }, { 43, 59, 62, 67 }, { 50, 57, 62, 66 }, { 42, 58, 61, 66 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4), at (c * 4 + 2.8), notes, 80);
                line ({ { c * 4 + 2.0, 1.5, c % 2 == 0 ? 74 : 73 } }, 65);
                if (rig.name == "Memory Loop")
                    pedal (c * 4 + 0.05, c * 4 + 3.95);
                ++c;
            }
            length = 22.0 * beat;
        }
        else if (unspoken)
        {
            chord (e, at (0), at (7.9), { 59, 62, 66 }, 95);
            chord (e, at (8), at (15.9), { 55, 59, 62 }, 95);
            length = 21.0 * beat;
        }
        else if (night && type == "Lead")
        {
            // A minor: a hook over Am - F - C - G.
            line ({ { 0, 1.5, 69 }, { 1.5, 0.5, 72 }, { 2, 2, 76 }, { 4, 1.5, 77 }, { 5.5, 0.5, 76 }, { 6, 2, 72 },
                    { 8, 1.5, 72 }, { 9.5, 0.5, 74 }, { 10, 2, 76 }, { 12, 1, 74 }, { 13, 1, 72 }, { 14, 2, 71 } }, 100);
            if (rig.name != "Tomorrow's Theme")
                wheel (8.0, 14.0, 100);
            length = 19.0 * beat;
        }
        else if (night && type == "Pad")
        {
            const std::initializer_list<int> chords[] = { { 45, 57, 60, 64 }, { 41, 57, 60, 65 }, { 48, 55, 60, 64 }, { 43, 55, 59, 62 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4), at (c * 4 + 3.9), notes, 95);
                ++c;
            }
            if (rig.name == "Starliner Strings")
                pressure (8.0, 15.0, 100);
            length = 21.0 * beat;
        }
        else if (night && type == "Bass")
        {
            const int roots[] = { 33, 29, 36, 31 };
            if (rig.name == "Octave Monorail")
                for (int c = 0; c < 4; ++c)
                    chord (e, at (c * 4), at (c * 4 + 3.9), { roots[c] }, 110);
            else
                for (int c = 0; c < 4; ++c)
                    for (const auto [on, len] : { std::pair { 0.0, 1.4 }, std::pair { 1.5, 0.4 }, std::pair { 2.0, 1.4 }, std::pair { 3.5, 0.4 } })
                        chord (e, at (c * 4 + on), at (c * 4 + on + len), { roots[c] + (on == 3.5 ? 12 : 0) }, on == 0.0 ? 110 : 95);
            length = 18.0 * beat;
        }
        else if (night && type == "Keys")
        {
            const std::initializer_list<int> chords[] = { { 57, 60, 64, 69 }, { 53, 57, 60, 65 }, { 55, 60, 64, 67 }, { 55, 59, 62, 67 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                if (rig.name == "Retro Stab")
                    for (const auto offset : { 0.0, 1.5, 3.0 })
                        chord (e, at (c * 4 + offset), at (c * 4 + offset + 0.6), notes, offset == 0.0 ? 110 : 95);
                else
                {
                    chord (e, at (c * 4), at (c * 4 + 1.9), notes, 95);
                    chord (e, at (c * 4 + 2), at (c * 4 + 3.9), notes, 80);
                }
                ++c;
            }
            length = 20.0 * beat;
        }
        else if (night)
        {
            chord (e, at (0), at (7.9), { 57, 60, 64 }, 100);
            chord (e, at (8), at (15.9), { 53, 57, 60 }, 100);
            length = 20.0 * beat;
        }
        else if (negative && type == "Keys")
        {
            // A quiet, lonely piano: D minor, B flat, F, A in the left hand, a sparse falling line over it, the pedal
            // changed with each chord; softer than LAST LIGHT's clip.
            const int bass[] = { 38, 34, 41, 33 };
            const std::initializer_list<int> hands[] = { { 50, 53, 57 }, { 50, 53, 58 }, { 48, 53, 57 }, { 49, 52, 57 } };
            for (int c = 0; c < 4; ++c)
            {
                chord (e, at (c * 4), at (c * 4 + 3.9), { bass[c] }, 55);
                int k = 0;
                for (const auto n : hands[c])
                    chord (e, at (c * 4 + 1 + k * 0.5), at (c * 4 + 1.4 + k++ * 0.5), { n }, 45);
                pedal (c * 4 + 0.05, c * 4 + 3.95);
            }
            line ({ { 0, 2, 69 }, { 2, 1, 65 }, { 3, 1, 64 }, { 4, 3, 62 }, { 7, 1, 65 }, { 8, 2, 69 }, { 10, 1, 70 },
                    { 11, 1, 69 }, { 12, 4, 64 } }, 65);
            pedal (16.05, 19.0);
            if (rig.name == "Soft Felt Piano")
                wheel (12.0, 16.0, 90);
            length = 22.0 * beat;
        }
        else if (negative && type == "Lead")
        {
            line ({ { 0, 2, 62 }, { 2, 1, 65 }, { 3, 1, 64 }, { 4, 3, 62 }, { 7, 1, 57 }, { 8, 2, 58 }, { 10, 1, 57 },
                    { 11, 1, 55 }, { 12, 4, 57 } }, 90);
            if (rig.name == "Hollow Signal")
                wheel (8.0, 14.0, 110);
            length = 20.0 * beat;
        }
        else if (negative && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 38, 50, 53, 57 }, 90);   // D minor
            chord (e, at (8), at (15.8), { 34, 50, 53, 58 }, 90);  // B flat
            length = 24.0 * beat;
        }
        else if (negative && type == "Bass")
        {
            if (rig.name == "Pulse Bass")
            {
                chord (e, at (0), at (7.9), { 38 }, 110);
                chord (e, at (8), at (15.9), { 34 }, 110);
            }
            else
                line ({ { 0, 4, 26 }, { 4, 4, 22 }, { 8, 4, 29 }, { 12, 4, 21 } }, 105);
            length = 20.0 * beat;
        }
        else if (negative)
        {
            chord (e, at (0), at (7.9), { 62, 65, 69 }, 95);
            chord (e, at (8), at (15.9), { 58, 62, 65 }, 95);
            length = 20.0 * beat;
        }
        else if (dream && type == "Lead")
        {
            // G minor: G Bb D, the flat sixth (Eb) and the raised seventh (F#) for the pull.
            line ({ { 0, 2, 67 }, { 2, 1, 70 }, { 3, 1, 69 }, { 4, 3, 67 }, { 7, 1, 66 }, { 8, 2, 67 }, { 10, 1, 63 },
                    { 11, 1, 62 }, { 12, 4, 62 } }, 95);
            if (rig.name == "Fading Horn")
                pressure (8.0, 12.0, 110);
            length = 20.0 * beat;
        }
        else if (dream && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 43, 55, 58, 62 }, 95);   // G minor
            chord (e, at (8), at (15.8), { 39, 55, 58, 63 }, 95);  // E flat
            if (rig.name == "Folding City")
                wheel (6.0, 15.0, 127);
            length = 24.0 * beat;
        }
        else if (dream && type == "Bass")
        {
            if (rig.name == "Colossus Blast")
            {
                chord (e, at (0), at (3.5), { 31 }, 120);
                chord (e, at (8), at (11.5), { 27 }, 120);
                wheel (8.0, 12.0, 110);
            }
            else if (rig.name == "Ostinato Bass")
            {
                chord (e, at (0), at (7.9), { 31 }, 110);
                chord (e, at (8), at (15.9), { 27 }, 110);
            }
            else
                line ({ { 0, 6, 31 }, { 8, 6, 27 } }, 105);
            length = 20.0 * beat;
        }
        else if (dream && type == "Keys")
        {
            if (rig.name == "Echo Piano")
            {
                line ({ { 0, 2, 67 }, { 2, 2, 70 }, { 4, 2, 74 }, { 6, 2, 72 }, { 8, 3, 70 }, { 11, 1, 69 }, { 12, 4, 67 } }, 75);
                chord (e, at (0), at (7.9), { 43, 50 }, 60);
                chord (e, at (8), at (15.9), { 39, 46 }, 60);
                pedal (0.05, 7.95);
                pedal (8.05, 15.95);
            }
            else if (rig.name == "Glass Memory")
                line ({ { 0, 1, 79 }, { 1, 1, 82 }, { 2, 2, 86 }, { 4, 1, 84 }, { 5, 1, 82 }, { 6, 2, 81 }, { 8, 4, 79 } }, 90);
            else
            {
                chord (e, at (0), at (3.8), { 55, 58, 62 }, 90);
                chord (e, at (4), at (7.8), { 51, 55, 58 }, 90);
                chord (e, at (8), at (11.8), { 50, 54, 57 }, 90);
                chord (e, at (12), at (15.8), { 55, 58, 62 }, 90);
            }
            length = 20.0 * beat;
        }
        else if (dream)
        {
            if (rig.name == "Ostinato Strings")
                wheel (6.0, 15.0, 120);
            chord (e, at (0), at (7.9), { 55, 58, 62 }, 100);
            chord (e, at (8), at (15.9), { 51, 55, 58 }, 100);
            length = 20.0 * beat;
        }
        else if (sim)
        {
            // HARDWIRED: 130 BPM in E minor, big-beat riffs with gaps (so SCRATCH has hits to cut up and FLIP has beats to
            // catch), four bars and a tail.
            // (Its plucks play every bank's pluck riff, above.)
            if (type == "Lead")
            {
                for (int bar = 0; bar < 4; ++bar)
                {
                    const auto b = bar * 4.0;
                    const auto top = bar == 3 ? 67 : 64;
                    line ({ { b, 0.75, top }, { b + 0.75, 0.25, 64 }, { b + 1.5, 0.5, 67 }, { b + 2.0, 0.75, 64 },
                            { b + 2.75, 0.25, 62 }, { b + 3.0, 1.0, bar % 2 == 0 ? 59 : 71 } }, 110);
                }
                wheel (8.0, 14.0, 110);
            }
            else if (type == "Pad")
            {
                chord (e, at (0), at (7.8), { 40, 52, 55, 59 }, 95);   // E minor
                chord (e, at (8), at (11.8), { 36, 48, 52, 55 }, 95);  // C
                chord (e, at (12), at (15.8), { 38, 50, 54, 57 }, 95); // D
            }
            else if (type == "Bass")
            {
                for (int bar = 0; bar < 4; ++bar)
                {
                    const auto b = bar * 4.0;
                    line ({ { b, 0.5, 28 }, { b + 0.75, 0.25, 28 }, { b + 1.0, 0.5, 40 }, { b + 1.5, 0.5, 28 },
                            { b + 2.0, 0.5, 31 }, { b + 2.5, 0.5, 33 }, { b + 3.0, 0.75, 28 }, { b + 3.75, 0.25, bar == 3 ? 35 : 26 } }, 110);
                }
            }
            else if (rig.name == "Rave Stab")
            {
                const int roots[] = { 64, 64, 60, 62 };   // one key, the chorder's minor seventh on it
                for (int bar = 0; bar < 4; ++bar)
                    line ({ { bar * 4.0, 0.4, roots[bar] }, { bar * 4.0 + 1.5, 0.4, roots[bar] }, { bar * 4.0 + 3.0, 0.4, roots[bar] } }, 115);
            }
            else if (type == "Keys")
            {
                const std::vector<int> chords[] = { { 52, 55, 59, 64 }, { 52, 55, 59, 64 }, { 48, 52, 55, 60 }, { 50, 54, 57, 62 } };
                for (int bar = 0; bar < 4; ++bar)
                    for (const auto& [on, len] : { std::pair { 0.0, 0.9 }, std::pair { 1.5, 0.4 }, std::pair { 2.0, 0.9 }, std::pair { 3.5, 0.4 } })
                        chord (e, at (bar * 4.0 + on), at (bar * 4.0 + on + len), chords[bar], 105);
            }
            else if (rig.name == "Acid Sequence" || rig.name == "Machine Gun Arp")
                chord (e, at (0), at (15.9), { 40 }, 110);   // one key: the pattern plays itself
            else
            {
                chord (e, at (0), at (7.9), { 52, 55, 59 }, 100);
                chord (e, at (8), at (11.9), { 48, 52, 55 }, 100);
                chord (e, at (12), at (15.9), { 50, 54, 57 }, 100);
            }
            length = 19.0 * beat;
        }
        else if (last && type == "Keys" && rig.name != "Music Box Elegy")
        {
            // A slow, sad piano: Am, F, C, Em in the left hand, a falling melody over it, the pedal changed with each chord.
            const int bass[] = { 45, 41, 48, 40 };
            const std::initializer_list<int> hands[] = { { 57, 60, 64 }, { 57, 60, 65 }, { 55, 60, 64 }, { 55, 59, 64 } };
            for (int c = 0; c < 4; ++c)
            {
                chord (e, at (c * 4), at (c * 4 + 3.9), { bass[c] }, 70);
                int k = 0;
                for (const auto n : hands[c])
                    chord (e, at (c * 4 + 1 + k * 0.5), at (c * 4 + 1.4 + k++ * 0.5), { n }, 55);
                pedal (c * 4 + 0.05, c * 4 + 3.95);
            }
            line ({ { 0, 2, 76 }, { 2, 1, 74 }, { 3, 1, 72 }, { 4, 3, 72 }, { 7, 1, 71 }, { 8, 2, 72 }, { 10, 1, 74 },
                    { 11, 1, 76 }, { 12, 4, 71 } }, 80);
            pedal (16.05, 19.0);
            if (rig.name == "Felt Memory")
                wheel (12.0, 16.0, 90);
            length = 22.0 * beat;
        }
        else if (last && type == "Keys")
        {
            line ({ { 0, 0.5, 81 }, { 0.5, 0.5, 84 }, { 1, 0.5, 88 }, { 2, 1, 86 }, { 3, 1, 84 }, { 4, 0.5, 83 }, { 4.5, 0.5, 84 },
                    { 5, 1, 81 }, { 6, 2, 79 }, { 8, 0.5, 81 }, { 8.5, 0.5, 76 }, { 9, 3, 81 } }, 85);
            length = 16.0 * beat;
        }
        else if (last && type == "Lead")
        {
            line ({ { 0, 2, 69 }, { 2, 1, 72 }, { 3, 1, 71 }, { 4, 3, 69 }, { 7, 1, 64 }, { 8, 2, 65 }, { 10, 1, 64 },
                    { 11, 1, 62 }, { 12, 4, 64 } }, 90);
            if (rig.name == "Cello Drift")
                pressure (8.0, 12.0, 110);
            length = 20.0 * beat;
        }
        else if (last && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 45, 57, 60, 64 }, 90);   // A minor
            chord (e, at (8), at (15.8), { 41, 57, 60, 65 }, 90);  // F
            if (rig.name == "Cathedral Organ")
                wheel (2.0, 15.0, 127);
            if (rig.name == "Horizon Strings")
                pressure (8.0, 15.0, 100);
            length = 24.0 * beat;
        }
        else if (last && type == "Bass")
        {
            if (rig.name == "Heartbeat")
                for (int bar = 0; bar < 4; ++bar)
                {
                    chord (e, at (bar * 4), at (bar * 4 + 0.3), { 33 }, 110);
                    chord (e, at (bar * 4 + 0.6), at (bar * 4 + 0.9), { 33 }, 80);
                }
            else
                line ({ { 0, 4, 33 }, { 4, 4, 29 }, { 8, 4, 36 }, { 12, 4, 28 } }, 100);
            length = 20.0 * beat;
        }
        else if (last)
        {
            chord (e, at (0), at (7.9), { 57, 60, 64 }, 85);
            chord (e, at (8), at (15.9), { 53, 57, 60 }, 85);
            length = 20.0 * beat;
        }
        else if (data && type == "Lead")
        {
            line ({ { 0, 1, 64 }, { 1, 0.5, 67 }, { 1.5, 0.5, 69 }, { 2, 2, 71 }, { 4, 1, 74 }, { 5, 1, 71 }, { 6, 2, 69 },
                    { 8, 1, 67 }, { 9, 1, 69 }, { 10, 1, 71 }, { 11, 1, 74 }, { 12, 4, 76 } }, 100);
            length = 19.0 * beat;
        }
        else if (data && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 52, 59, 64, 67 }, 95);   // E minor
            chord (e, at (8), at (15.8), { 48, 55, 60, 64 }, 95);  // C
            length = 22.0 * beat;
        }
        else if (data && type == "Bass")
        {
            line ({ { 0, 4, 28 }, { 4, 4, 24 }, { 8, 4, 26 }, { 12, 4, 23 } }, 105);
            length = 18.0 * beat;
        }
        else if (data)
        {
            const std::initializer_list<int> chords[] = { { 64, 67, 71 }, { 60, 64, 67 }, { 59, 62, 67 }, { 62, 66, 69 } };
            int c = 0;
            for (const auto& notes : chords)
            {
                chord (e, at (c * 4), at (c * 4 + 3.8), notes, 95);
                ++c;
            }
            length = 19.0 * beat;
        }
        else if (sand && type == "Lead")
        {
            // D Phrygian dominant: D Eb F# G A Bb C. Long notes (a beat or more), so POLYMETER has held notes to strike.
            if (rig.name == "Fuzz Cello")
                line ({ { 0, 3, 50 }, { 3, 1, 51 }, { 4, 4, 50 }, { 8, 2, 54 }, { 10, 2, 55 }, { 12, 4, 50 } }, 110);
            else
                line ({ { 0, 2, 62 }, { 2, 1, 63 }, { 3, 1, 62 }, { 4, 2, 66 }, { 6, 2, 67 }, { 8, 1, 69 }, { 9, 1, 70 },
                        { 10, 2, 69 }, { 12, 4, 62 } }, 100);
            if (rig.name == "Desert Cry")
                wheel (6.0, 11.0, 110);
            length = 19.0 * beat;
        }
        else if (sand && type == "Pad")
        {
            if (rig.name == "Herald Pipes")
            {
                chord (e, at (0), at (7.8), { 50, 57, 62 }, 95);   // in the chanter's range (from G2)
                chord (e, at (8), at (15.8), { 51, 58, 63 }, 95);
            }
            else
            {
                chord (e, at (0), at (7.8), { 50, 57, 62, 66 }, 95);   // D, its fifth, octave and major third
                chord (e, at (8), at (15.8), { 51, 58, 63, 67 }, 95);  // E flat: the flat second
            }
            length = 22.0 * beat;
        }
        else if (sand && type == "Bass")
        {
            line ({ { 0, 6, 38 }, { 6, 2, 39 }, { 8, 6, 38 }, { 14, 2, 42 } }, 105);
            length = 18.0 * beat;
        }
        else if (sand && type == "Keys")
        {
            if (rig.name == "Prayer Bell")
            {
                chord (e, at (0), at (7.8), { 74 }, 105);
                chord (e, at (8), at (15.8), { 74, 81 }, 100);
            }
            else if (rig.name == "Resonator Plate")
            {
                chord (e, at (0), at (7.8), { 62, 69 }, 100);   // the bowed vibraphone's range (from A3)
                chord (e, at (8), at (15.8), { 63, 70 }, 100);
            }
            else
            {
                chord (e, at (0), at (7.8), { 62 }, 100);
                chord (e, at (8), at (15.8), { 63, 66 }, 100);
            }
            length = 19.0 * beat;
        }
        else if (sand)
        {
            chord (e, at (0), at (15.9), { 38, 45, 50 }, 105);   // D, its fifth and octave: the arp's notes, POLYMETER's keys
            length = 19.0 * beat;
        }
        else if (star && type == "Lead")
        {
            line ({ { 0, 1, 60 }, { 1, 1, 63 }, { 2, 2, 67 }, { 4, 1, 65 }, { 5, 1, 63 }, { 6, 2, 62 }, { 8, 1, 60 }, { 9, 1, 63 },
                    { 10, 1, 67 }, { 11, 1, 70 }, { 12, 4, 72 } }, 100);
            length = 19.0 * beat;
        }
        else if (star && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 48, 55, 60, 63 }, 90);   // C minor
            chord (e, at (8), at (15.8), { 44, 56, 60, 63 }, 90);  // A flat
            length = 22.0 * beat;
        }
        else if (star && type == "Bass")
        {
            if (rig.name == "Eighth Note Pulse")
            {
                const int notes[] = { 36, 36, 48, 36, 36, 46, 36, 43 };
                for (int bar = 0; bar < 4; ++bar)
                    for (int k = 0; k < 8; ++k)
                        chord (e, at (bar * 4 + k * 0.5), at (bar * 4 + k * 0.5 + 0.4), { notes[k] - (bar == 2 ? 4 : 0) }, k % 2 == 0 ? 110 : 90);
            }
            else
                line ({ { 0, 2, 36 }, { 2, 2, 39 }, { 4, 3, 32 }, { 7, 1, 34 }, { 8, 2, 36 }, { 10, 2, 43 }, { 12, 4, 36 } }, 100);
            length = 18.0 * beat;
        }
        else if (star && type == "Keys")
        {
            {
                const std::initializer_list<int> chords[] = { { 60, 63, 67 }, { 56, 60, 63 }, { 55, 58, 63 }, { 58, 62, 65 } };
                int c = 0;
                for (const auto& notes : chords)
                {
                    if (rig.name == "Brass '84" || rig.name == "Neon Stabs")
                        for (const auto offset : { 0.0, 1.5, 2.5 })
                            chord (e, at (c * 4 + offset), at (c * 4 + offset + 0.6), notes, offset == 0.0 ? 115 : 95);
                    else
                        chord (e, at (c * 4), at (c * 4 + 3.8), notes, 95);
                    ++c;
                }
            }
            length = 19.0 * beat;
        }
        else if (star)
        {
            chord (e, at (0), at (15.9), { 60, 63, 67 }, 100);
            length = 19.0 * beat;
        }
        else if (hell && type == "Lead")
        {
            line ({ { 0, 0.5, 50 }, { 0.5, 0.5, 50 }, { 1, 0.5, 53 }, { 1.5, 0.25, 55 }, { 1.75, 0.25, 56 }, { 2, 1.5, 57 },
                    { 3.5, 0.5, 56 }, { 4, 1, 55 }, { 5, 1, 53 }, { 6, 2, 50 }, { 8, 0.5, 62 }, { 8.5, 0.5, 60 }, { 9, 0.5, 58 },
                    { 9.5, 0.5, 57 }, { 10, 2, 56 }, { 12, 4, 57 } }, 110);
            if (rig.name == "Hellfire Lead" || rig.name == "Whammy Wraith")
                for (int k = 0; k <= 16; ++k)   // a whammy dive on the last note
                    e.push_back ({ at (13.5 + k * 0.1), juce::MidiMessage::pitchWheel (1, juce::jlimit (0, 16383, 8192 - k * 512)) });
            else
                wheel (8.0, 12.0, 110);
            e.push_back ({ at (16.5), juce::MidiMessage::pitchWheel (1, 8192) });
            length = 19.0 * beat;
        }
        else if (hell && type == "Pad")
        {
            chord (e, at (0), at (7.8), { 38, 45, 50, 53 }, 100);   // D minor, low
            chord (e, at (8), at (15.8), { 39, 46, 51, 55 }, 100);  // E flat: the dark half-step up
            length = 22.0 * beat;
        }
        else if (hell && type == "Bass")
        {
            if (rig.name == "Tectonic Drop")
            {
                chord (e, at (0), at (3), { 26 }, 120);
                chord (e, at (8), at (11), { 21 }, 120);
                length = 18.0 * beat;
            }
            else if (rig.name == "Gut Chug" || rig.name == "Sine Engine")
            {
                // A syncopated sixteenth-note chug on low D, a half-step up and the octave for accents.
                const int bar[16] = { 26, 26, 26, 0, 26, 26, 0, 27, 26, 26, 26, 0, 26, 0, 38, 38 };
                for (int b = 0; b < 4; ++b)
                    for (int k = 0; k < 16; ++k)
                        if (bar[k] != 0 && ! (b == 3 && k >= 12))
                            chord (e, at (b * 4 + k * 0.25), at (b * 4 + k * 0.25 + 0.2), { bar[k] }, k % 4 == 0 ? 120 : 95);
                chord (e, at (15), at (16), { 26 }, 120);
                length = 18.0 * beat;
            }
            else
            {
                line ({ { 0, 4, 26 }, { 4, 2, 29 }, { 6, 2, 27 }, { 8, 4, 26 }, { 12, 2, 31 }, { 14, 2, 29 } }, 110);
                length = 18.0 * beat;
            }
        }
        else if (hell && type == "Keys")
        {
            if (rig.name == "Anvil Stab")
            {
                // Stabs: short chords on a syncopated rhythm, D minor then E flat, the last let ring.
                const double hits[] = { 0, 0.75, 1.5, 2.5, 3.0 };
                for (int bar = 0; bar < 4; ++bar)
                    for (const auto h : hits)
                    {
                        if (bar % 2 == 0)
                            chord (e, at (bar * 4 + h), at (bar * 4 + h + 0.2), { 50, 53, 57 }, h == 0 ? 120 : 100);
                        else
                            chord (e, at (bar * 4 + h), at (bar * 4 + h + 0.2), { 51, 55, 58 }, h == 0 ? 120 : 100);
                    }
                chord (e, at (16), at (17.5), { 50, 53, 57 }, 120);
            }
            else if (rig.name == "Iron Riff" && juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER_STYLE", {}) == "eighths")
            {
                // PARAGON_RENDER_STYLE=eighths: straight eighth notes, one finger, the power chords changing each half bar.
                const int bars[4][8] = { { 38, 38, 38, 38, 38, 38, 38, 38 }, { 38, 38, 38, 38, 41, 41, 43, 43 },
                                         { 39, 39, 39, 39, 39, 39, 39, 39 }, { 38, 38, 38, 38, 36, 36, 38, 38 } };
                for (int bar = 0; bar < 4; ++bar)
                    for (int k = 0; k < 8; ++k)
                        chord (e, at (bar * 4 + k * 0.5), at (bar * 4 + k * 0.5 + 0.4), { bars[bar][k] }, k % 2 == 0 ? 115 : 100);
                chord (e, at (16), at (18), { 38 }, 120);   // the last chord let ring
            }
            else if (rig.name == "Iron Riff")
            {
                // One finger: palm-muted chugs on low D, then power chords let ring.
                for (int bar = 0; bar < 4; ++bar)
                {
                    const auto b0 = bar * 4.0;
                    for (const auto k : { 0.0, 0.25, 0.5, 1.0, 1.25 })
                        chord (e, at (b0 + k), at (b0 + k + 0.18), { 38 }, k == 0.0 ? 120 : 95);
                    const int ring[] = { 41, 43, 39, 36 };
                    chord (e, at (b0 + 1.5), at (b0 + 2.9), { ring[bar] }, 115);
                    for (const auto k : { 3.0, 3.25, 3.5 })
                        chord (e, at (b0 + k), at (b0 + k + 0.18), { 38 }, 95);
                }
            }
            else
            {
                const std::initializer_list<int> chords[] = { { 50, 53, 57 }, { 46, 50, 53 }, { 48, 52, 55 }, { 45, 49, 52 } };
                int c = 0;
                for (const auto& notes : chords)
                {
                    chord (e, at (c * 4), at (c * 4 + 3.8), notes, 100);
                    ++c;
                }
            }
            length = 19.0 * beat;
        }
        else if (hell)
        {
            if (rig.name == "Gatling Pulse" || rig.name == "Chainsaw Pulse")
                chord (e, at (0), at (15.9), { 38 }, 110);
            else
                chord (e, at (0), at (15.9), { 50, 53, 57 }, 100);
            length = 19.0 * beat;
        }
        else if (type == "Lead")
        {
            // A slow, rising-and-falling line in A minor, the long notes overlapping a little (legato, glide).
            const N leadLine[] = { { 0, 3.1, 64 }, { 3, 1.1, 67 }, { 4, 2.1, 69 }, { 6, 2.1, 67 }, { 8, 3.1, 72 }, { 11, 1.1, 71 },
                               { 12, 4.0, 69 } };
            for (const auto& n : leadLine)
                chord (e, at (n.on), at (n.on + n.len), { n.note }, 96);
            if (rig.name == "Smoke And Reeds")
                wheel (8.0, 12.0, 110);
            else
                pressure (8.5, 11.0, 100);
            length = 20.0 * beat;
        }
        else if (type == "Pad")
        {
            chord (e, at (0), at (7.8), { 45, 57, 60, 64 }, 90);     // Am
            chord (e, at (8), at (15.8), { 41, 57, 60, 65 }, 90);    // F/A over F
            pressure (9.0, 14.0, 90);
            length = 24.0 * beat;
        }
        else if (type == "Bass")
        {
            if (rig.name == "Distant Thunder")
            {
                chord (e, at (0), at (3.5), { 33 }, 120);
                chord (e, at (8), at (11.5), { 29 }, 110);
                length = 20.0 * beat;
            }
            else
            {
                const N bassLine[] = { { 0, 1.5, 33 }, { 1.5, 0.5, 33 }, { 2, 1.0, 45 }, { 3, 1.0, 43 }, { 4, 1.5, 41 },
                                   { 5.5, 0.5, 41 }, { 6, 1.0, 40 }, { 7, 1.0, 38 }, { 8, 1.5, 33 }, { 9.5, 0.5, 36 },
                                   { 10, 1.05, 40 }, { 11, 1.0, 43 }, { 12, 3.5, 33 } };
                for (const auto& n : bassLine)
                    chord (e, at (n.on), at (n.on + n.len), { n.note }, 100);
                length = 18.0 * beat;
            }
        }
        else if (type == "Keys")
        {
            chord (e, at (0), at (3.8), { 57, 60, 64, 67 }, 90);          // Am7
            chord (e, at (4), at (7.8), { 53, 57, 60, 64 }, 80);          // Fmaj7
            chord (e, at (8), at (11.8), { 50, 53, 57, 60 }, 95);         // Dm7
            chord (e, at (12), at (13.8), { 52, 55, 59, 62 }, 85);        // Em7
            chord (e, at (14), at (15.8), { 52, 56, 59, 62 }, 100);       // E7
            if (rig.name == "Glass Chimes")
            {
                e.clear();
                const int notes[] = { 76, 72, 69, 71, 64, 67, 69, 72 };
                for (int k = 0; k < 8; ++k)
                    chord (e, at (k * 1.5), at (k * 1.5 + 1.0), { notes[k] }, 70 + 7 * (k % 3));
            }
            else if (rig.name == "Night Shift Keys")
                pressure (8.5, 11.5, 100);
            length = 22.0 * beat;
        }
        else
        {
            chord (e, at (0), at (15.9), { 57, 60, 64 }, 100);   // hold A minor
            length = 22.0 * beat;
        }

        std::vector<float> left, right;
        // PARAGON_RENDER_SWEEP=macro3: MACRO 3 up from a quarter of the clip to two thirds, then down again (to hear
        // DILATION slide into slow motion and come back, 0.63.0).
        std::function<void (double)> sweep;
        if (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER_SWEEP", {}) == "macro3")
            sweep = [&p, length] (double seconds)
            {
                auto* macro = p.processor.getParameters().getParameter (ParamIDs::macros[2]);
                const auto up = seconds >= 0.25 * length && seconds < 0.66 * length;
                if (macro->getValue() != (up ? 1.0f : 0.0f))
                    macro->setValueNotifyingHost (up ? 1.0f : 0.0f);
            };
        p.play (length, e, &left, &right, nullptr, nullptr, sweep);
        juce::AudioBuffer<float> buffer (2, (int) left.size());
        for (size_t i = 0; i < left.size(); ++i)
        {
            buffer.setSample (0, (int) i, left[i]);
            buffer.setSample (1, (int) i, right[i]);
        }
        const auto file = folder.getChildFile (rig.getSlotName() + " " + rig.name + ".wav");
        file.deleteFile();
        juce::WavAudioFormat wav;
        std::unique_ptr<juce::OutputStream> stream (file.createOutputStream());
        auto writer = wav.createWriterFor (stream, juce::AudioFormatWriterOptions{}.withSampleRate (rate).withNumChannels (2).withBitsPerSample (32)
                                                       .withSampleFormat (juce::AudioFormatWriterOptions::SampleFormat::floatingPoint));
        REQUIRE (writer != nullptr);
        writer->writeFromAudioSampleBuffer (buffer, 0, buffer.getNumSamples());
    }
}

TEST_CASE ("The arp randomizer's added scales: Phrygian dominant, double harmonic and pelog", "[arp][expansions]")
{
    const auto notesOf = [] (const char* name)
    {
        const auto scale = synth::arp::scaleNames.indexOf (name);
        REQUIRE (scale >= 0);
        std::vector<int> notes;
        for (int n = 0; n < 12; ++n)
            if (synth::arp::inScale (scale, n))
                notes.push_back (n);
        return notes;
    };
    CHECK (notesOf ("Phrygian Dominant") == std::vector<int> { 0, 1, 4, 5, 7, 8, 10 });
    CHECK (notesOf ("Double Harmonic") == std::vector<int> { 0, 1, 4, 5, 7, 8, 11 });
    CHECK (notesOf ("Pelog") == std::vector<int> { 0, 1, 3, 7, 8 });
    CHECK (synth::arp::scaleNames.size() == (int) synth::arp::scaleMasks.size());
    CHECK (synth::arp::scaleNames.indexOf ("Whole Tone") == 13);   // the old ones keep their places
}

TEST_CASE ("Expansions: ART STYLE PAINTED shows a bank's painted pictures where it has them, its grid ones where it hasn't", "[expansions][rigs]")
{
    // 1.55.0 (the owner's ask): SETTINGS' ART STYLE, GRID (every bank's neon pictures) or PAINTED (tools/expansion_art/
    // paint3d.py: NEW EDEN first). Not remembered here; put back to GRID after.
    int newEden = -1;
    for (int bank = Rig::numBanks; bank < Rig::numBanksWithExpansions(); ++bank)
        if (Rig::bankName (bank) == "NEW EDEN")
            newEden = bank;
    REQUIRE (newEden >= 0);
    const auto samePicture = [] (const juce::Image& a, const juce::Image& b)
    {
        if (a.getWidth() != b.getWidth() || a.getHeight() != b.getHeight())
            return false;
        for (int y = 0; y < a.getHeight(); y += 37)
            for (int x = 0; x < a.getWidth(); x += 41)
                if (a.getPixelAt (x, y) != b.getPixelAt (x, y))
                    return false;
        return true;
    };
    Finish::setArtStyle (Finish::ArtStyle::grid, false);
    const auto gridTall = RigBrowser::artworkFor (newEden), gridWide = RigBrowser::wideArtworkFor (newEden);
    const auto otherTall = RigBrowser::artworkFor (Rig::numBanks), otherWide = RigBrowser::wideArtworkFor (Rig::numBanks);
    CHECK (RigBrowser::hasPaintedArtwork (newEden));
    CHECK_FALSE (RigBrowser::hasPaintedArtwork (Rig::numBanks));   // NEON RAIN: grid pictures only, so far
    CHECK_FALSE (RigBrowser::hasPaintedArtwork (0));

    Finish::setArtStyle (Finish::ArtStyle::custom, false);
    const auto paintedTall = RigBrowser::artworkFor (newEden), paintedWide = RigBrowser::wideArtworkFor (newEden);
    REQUIRE (paintedTall.isValid());
    REQUIRE (paintedWide.isValid());
    CHECK (paintedTall.getWidth() == 1100);   // the same sizes as the grid pictures
    CHECK (paintedTall.getHeight() == 1260);
    CHECK (paintedWide.getWidth() == 2130);
    CHECK (paintedWide.getHeight() == 428);
    CHECK_FALSE (samePicture (paintedTall, gridTall));
    CHECK_FALSE (samePicture (paintedWide, gridWide));
    CHECK (samePicture (RigBrowser::artworkFor (Rig::numBanks), otherTall));    // a bank without one keeps its grid picture
    CHECK (samePicture (RigBrowser::wideArtworkFor (Rig::numBanks), otherWide));
    CHECK_FALSE (RigBrowser::artworkFor (0).isValid());

    // the preset list follows the setting while it's shown
    ParagonX1AudioProcessor processor;
    RigBrowser browser (processor);
    browser.setSize (1576, 670);
    browser.showFilter (0, newEden);
    const auto paintedShot = browser.createComponentSnapshot (browser.getLocalBounds(), true, 1.0f);
    Finish::setArtStyle (Finish::ArtStyle::grid, false);
    const auto gridShot = browser.createComponentSnapshot (browser.getLocalBounds(), true, 1.0f);
    CHECK_FALSE (samePicture (paintedShot, gridShot));
    CHECK (samePicture (RigBrowser::artworkFor (newEden), gridTall));
}

TEST_CASE ("Expansions: a bank's artwork is shown behind its list, and only for the banks that have one", "[expansions][rigs]")
{
    // (1.25.0) The owner's design: each expansion a picture and its title in the list's empty middle, drawn as approved
    // a batch at a time (tools/expansion_art). Batches 1-6 (1.25.0-1.30.0): all forty-eight expansions; CYBERDYNE (1.42.0).
    const char* drawn[] { "OFFWORLD", "HELLFORGE", "STARCOURT", "SANDSEA", "LIGHTCYCLE", "LAST LIGHT", "HARDWIRED", "DREAMSTATE",
                          "NOWHERE", "TOMORROWLAND", "UNSPOKEN", "CYBERSHRINE", "STOWAWAY", "CHROMEFURY", "ASCENSION", "REFRACTION",
                          "PSI STORM", "BLOODWAVE", "DUSTFALL", "SUPERPOSITION", "SEVERED", "SLINGBLADE", "PARADOX", "MELTDOWN",
                          "ATOMIC AGE", "HYPERDRIVE", "RAPTURE", "PANGEA", "HEXTECH", "STOLEN SKY", "DROWNED DECO", "NEW EDEN",
                          "GUNSLINGER", "WETWARE", "LAST DAY", "PLAYGROUND", "FINAL DIVIDE", "DARK DESCENT", "HIGHNOON", "ORIGIN",
                          "STEEL TITANS", "WICKED GAME", "RONIN", "NIGHT REIGN", "SUNTHRONE", "GAME OVER", "SANCTUM",
                          "MACHINE SUPREMACY", "PRIME TIME", "MIDNIGHT SUN", "BALANCE", "ARCHETYPE" };   // (1.65.0: RAPTURE in EPIC 88's place)   // (1.59.0: CYBERDYNE renamed MACHINE SUPREMACY, the old one WETWARE)
    for (int k = 0; k < 52; ++k)
    {
        const auto bank = Rig::numBanks + k;
        INFO (Rig::bankName (bank));
        CHECK (Rig::bankName (bank) == drawn[k]);
        const auto image = RigBrowser::artworkFor (bank);
        REQUIRE (image.isValid());
        CHECK (image.getWidth() == 1100);
        CHECK (image.getHeight() == 1260);
        // (1.32.0) and its wide picture for the synth's faceplate (tools/expansion_art/wide.py)
        const auto wide = RigBrowser::wideArtworkFor (bank);
        REQUIRE (wide.isValid());
        CHECK (wide.getWidth() == 2130);
        CHECK (wide.getHeight() == 428);
    }
    CHECK_FALSE (RigBrowser::wideArtworkFor (0).isValid());
    CHECK_FALSE (RigBrowser::wideArtworkFor (Rig::numBanks + (int) expansions::list.size()).isValid());
    CHECK_FALSE (RigBrowser::artworkFor (0).isValid());   // banks A-E have none
    CHECK_FALSE (RigBrowser::artworkFor (Rig::numBanks + (int) expansions::list.size()).isValid());   // nor a bank past the last expansion
    CHECK_FALSE (RigBrowser::artworkFor (-1).isValid());

    ParagonX1AudioProcessor processor;
    RigBrowser browser (processor);
    browser.setSize (1576, 670);   // as on the PRESETS page
    const auto shot = [&browser] (int bank)
    {
        browser.showFilter (0, bank);
        return browser.createComponentSnapshot (browser.getLocalBounds(), true, 1.0f);
    };
    const auto brightness = [] (juce::Colour c) { return c.getRed() + c.getGreen() + c.getBlue(); };

    auto withArt = shot (Rig::numBanks);   // NEON RAIN
    REQUIRE (browser.hasArtwork());
    const auto art = browser.getArtworkBounds();
    CHECK (art.getHeight() > 500);
    // The picture's middle is lit (the city and its title), well over the bare list's colour.
    int lit = 0, samples = 0;
    for (int y = art.getY() + art.getHeight() / 5; y < art.getBottom() - art.getHeight() / 5; y += 7)
        for (int x = art.getCentreX() - 60; x <= art.getCentreX() + 60; x += 20, ++samples)
            if (brightness (withArt.getPixelAt (x, y)) > brightness (juce::Colour (0xff0e0e10)) + 60) ++lit;
    CHECK (lit > samples / 6);

    shot (0);   // bank A: no picture, the bare list's colour in the middle
    CHECK_FALSE (browser.hasArtwork());
    shot (-1);  // every bank: none either
    CHECK_FALSE (browser.hasArtwork());
}

TEST_CASE ("Expansions: the browser's list scrolls, so every bank can be reached however many there are", "[expansions][rigs]")
{
    ParagonX1AudioProcessor processor;
    RigBrowser browser (processor);
    browser.setSize (1576, 670);   // as on the PRESETS page

    const auto& view = browser.getExpansionView();
    const auto count = (int) expansions::list.size();
    REQUIRE (view.getHeight() > 100);
    // Every button a full row, none squeezed.
    for (int k = 0; k < count; ++k)
        CHECK (browser.getExpansionButton (k)->getHeight() >= 20);

    // Choosing the last bank scrolls it into view.
    browser.showFilter (0, Rig::numBanks + count - 1);
    const auto last = browser.getExpansionButton (count - 1)->getBounds();
    CHECK (view.getViewArea().contains (last));
}

TEST_CASE ("Expansions are listed A-Z by name, after banks A-E, in the browser and the library", "[expansions][rigs]")
{
    // (1.42.0, the owner's ask) The banks keep their numbers (presets, projects and favourites hold them); only the order
    // they're shown in is alphabetical: the browser's buttons, the list of presets and the RIG keys' steps.
    ParagonX1AudioProcessor processor;
    RigBrowser browser (processor);
    browser.setSize (1576, 670);
    const auto count = (int) expansions::list.size();
    std::vector<std::pair<int, juce::String>> byPlace;
    for (int k = 0; k < count; ++k)
        byPlace.push_back ({ browser.getExpansionButton (k)->getY(), expansions::list[(size_t) k].name });
    std::sort (byPlace.begin(), byPlace.end());
    for (size_t i = 1; i < byPlace.size(); ++i)
    {
        INFO (byPlace[i - 1].second << " then " << byPlace[i].second);
        CHECK (byPlace[i - 1].first < byPlace[i].first);
        CHECK (byPlace[i - 1].second.compareNatural (byPlace[i].second) < 0);
    }
    CHECK (byPlace.front().second == "AERIUM");   // (1.75.0: before ARCHETYPE)

    // The library: A to E, then every expansion in name order, each bank's presets together.
    juce::StringArray banks;
    for (const auto& entry : processor.getRigLibrary().getEntries())
        if (banks.isEmpty() || banks[banks.size() - 1] != Rig::bankName (entry.rig.bank))
            banks.add (Rig::bankName (entry.rig.bank));
    // (1.60.0) none of the user's banks holds presets in a fresh library: bank A's factory ones are ORIGIN's now
    REQUIRE (banks.size() == count);
    CHECK (banks[0] == "AERIUM");
    for (int i = 1; i < banks.size(); ++i)
    {
        INFO (banks[i - 1] << " then " << banks[i]);
        CHECK (banks[i - 1].compareNatural (banks[i]) < 0);
    }
    for (int bank = 0; bank < Rig::numBanksWithExpansions(); ++bank)
        CHECK (Rig::bankName (bank) == (bank < Rig::numBanks ? Rig::bankName (bank) : juce::String (expansions::list[(size_t) (bank - Rig::numBanks)].name)));   // numbers unchanged
}



//======================================================================================================================
// THE AUDIT (run by hand, 1.8.0, the owner's ask: "presets that sound basically identical between different rigs"):
// PARAGON_AUDIT=<folder> "[.audit]". Every expansion preset plays the same probe (A3 alone, then A3 C4 E4, held, then
// let go; the basses an octave down), at 120 BPM, its sound written as 40 log bands (50 Hz-16 kHz, dB) every 1024
// samples to <folder>/<n>.bands (float32), with an index (number, bank, type, name, version) and every preset's
// settings and routes (settings.txt) for comparing by hand. With PARAGON_LIBRARIES the presets that have a version on
// a library play that version instead (written as "lib"); without, the synthesized one ("synth").
TEST_CASE ("Audit: every expansion preset's sound, as bands over time", "[.audit]")
{
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_AUDIT", {}));
    REQUIRE (folder.getFullPathName().isNotEmpty());
    folder.createDirectory();
    const auto withLibraries = juce::SystemStats::getEnvironmentVariable ("PARAGON_LIBRARIES", {}).isNotEmpty();
    const auto version = juce::String (withLibraries ? "lib" : "synth");
    Plugin p;
    p.song.bpm = 120.0;
    // PARAGON_AUDIT_SET: a table of changes to try (rigs/RigPatch.h's format) on top of the built presets; with
    // PARAGON_AUDIT_ONLY set, only the presets it names are rendered.
    const juce::File setFile (juce::SystemStats::getEnvironmentVariable ("PARAGON_AUDIT_SET", {}));
    const auto trial = setFile.existsAsFile() ? setFile.loadFileAsString() : juce::String();
    const auto only = juce::SystemStats::getEnvironmentVariable ("PARAGON_AUDIT_ONLY", {}).isNotEmpty();
    juce::StringArray named;
    for (const auto& line : juce::StringArray::fromLines (trial))
        if (line.trim().isNotEmpty() && ! line.trim().startsWithChar ('#'))
            named.addIfNotAlreadyThere (line.upToFirstOccurrenceOf ("|", false, false).trim());
    juce::String index, settings;
    constexpr int size = 2048, bands = 40;
    juce::dsp::FFT fft (11);
    std::vector<float> work (size * 2), window (size);
    for (int i = 0; i < size; ++i)
        window[(size_t) i] = 0.5f - 0.5f * std::cos (juce::MathConstants<float>::twoPi * (float) i / size);
    std::array<int, bands + 1> edges {};
    for (int b = 0; b <= bands; ++b)
        edges[(size_t) b] = juce::jlimit (1, size / 2, (int) std::round (50.0 * std::pow (16000.0 / 50.0, (double) b / bands) * size / rate));
    int n = 0;
    for (const auto& rig : makeExpansionRigs())
    {
        ++n;
        if (withLibraries && rig.sampled == nullptr)
            continue;
        if (only && ! named.contains (rig.name))
            continue;
        const auto type = typeOf (rig);
        if (trial.isNotEmpty() && named.contains (rig.name))
        {
            auto entry = p.entryNamed (rig.name);
            std::vector<Rig> one { entry.rig };
            const auto unused = rigpatch::apply (one, trial);
            for (const auto& line : unused)
                if (line.startsWith (rig.name + " ") || line.startsWith (rig.name + "|"))
                    WARN ("not used: " << line);
            entry.rig = one.front();
            p.processor.loadRig (entry);
            REQUIRE (p.processor.waitForSfz (180000));
            p.processor.prepareToPlay (rate, block);
            p.processor.finishTableBuilds();
            p.processor.seedRandomForTest (1);
            p.song.ppq = 0.0;
            p.song.playing = true;
        }
        else
            p.load (rig.name);
        const auto low = type == "Bass" ? -12 : 0;
        Events e;
        chord (e, 0.05, 1.55, { 57 + low });
        chord (e, 1.8, 3.8, { 57 + low, 60 + low, 64 + low });
        std::vector<float> left, right;
        p.play (4.8, e, &left, &right);
        if (juce::SystemStats::getEnvironmentVariable ("PARAGON_AUDIT_WAV", {}).isNotEmpty())
        {
            // The probe as heard (PARAGON_AUDIT_WAV: for clips), named by the preset.
            juce::AudioBuffer<float> heard (2, (int) left.size());
            std::copy (left.begin(), left.end(), heard.getWritePointer (0));
            std::copy (right.begin(), right.end(), heard.getWritePointer (1));
            const auto file = folder.getChildFile (rig.name.replaceCharacters ("'/ ", "__-") + "-" + version + ".wav");
            file.deleteFile();
            juce::WavAudioFormat wav;
            std::unique_ptr<juce::AudioFormatWriter> writer (wav.createWriterFor (new juce::FileOutputStream (file), rate, 2, 24, {}, 0));
            REQUIRE (writer != nullptr);
            writer->writeFromAudioSampleBuffer (heard, 0, heard.getNumSamples());
        }
        juce::FileOutputStream out (folder.getChildFile (juce::String (n) + "-" + version + ".bands"));
        out.setPosition (0);
        out.truncate();
        for (size_t at = 0; at + size <= left.size(); at += size / 2)
        {
            for (int i = 0; i < size; ++i)
                work[(size_t) i] = 0.5f * (left[at + (size_t) i] + right[at + (size_t) i]) * window[(size_t) i];
            std::fill (work.begin() + size, work.end(), 0.0f);
            fft.performFrequencyOnlyForwardTransform (work.data(), true);
            for (int b = 0; b < bands; ++b)
            {
                double power = 0.0;
                for (int k = edges[(size_t) b]; k < juce::jmax (edges[(size_t) b] + 1, edges[(size_t) b + 1]); ++k)
                    power += (double) work[(size_t) k] * work[(size_t) k];
                const auto db = (float) (10.0 * std::log10 (power + 1.0e-20));
                out.write (&db, sizeof (float));
            }
        }
        double side = 0.0, mid = 0.0;
        for (size_t i = 0; i < left.size(); ++i)
        {
            mid += 0.25 * (left[i] + right[i]) * (left[i] + right[i]);
            side += 0.25 * (left[i] - right[i]) * (left[i] - right[i]);
        }
        index << n << "\t" << rig.bank << "\t" << Rig::bankName (rig.bank) << "\t" << type << "\t" << rig.name << "\t" << version << "\t"
              << juce::String (10.0 * std::log10 ((side + 1e-20) / (mid + 1e-20)), 1) << "\n";
        {
            const auto& shown = withLibraries ? *rig.sampled : rig;
            settings << n << "\t" << rig.name << "\tP\t";
            for (const auto& [id, value] : shown.parameters)
                settings << id << "=" << juce::String (value, 4) << ";";
            settings << "\tR\t";
            for (const auto& r : shown.modulation.routes)
                settings << r.source << ">" << r.destination << "@" << juce::String (r.amount, 3) << ";";
            settings << "\tS\t";
            for (const auto& [osc, ref] : shown.sfz)
                settings << osc << "=" << ref << ";";
            settings << "\n";
        }
    }
    folder.getChildFile ("index-" + version + ".tsv").replaceWithText (index);
    folder.getChildFile (withLibraries ? "settings-lib.txt" : "settings.txt").replaceWithText (settings);
}

//======================================================================================================================
// NO TWO ALIKE (1.8.0, the owner's ask after the audit found 57 presets that sounded like another bank's): every
// expansion preset's synthesized version plays the audit's probe (A3 alone, then A3 C4 E4; the basses an octave
// down; 120 BPM; macros at rest), its sound as 40 log bands (50 Hz-16 kHz) every 1024 samples; every pair is compared
// as the audit does: the mean dB apart of each moment's spectrum shape (its own loudness taken out, floored 50 dB
// under it), where both are within 40 dB of their loudest, plus half the mean dB apart of the level (from each
// one's loudest, floored at -60). Unrelated presets measure about 19; under 3 sounds like the same preset. A new
// bank's presets must be their own too. (The library versions are checked by hand: [.audit] with PARAGON_LIBRARIES.)
namespace
{
    struct Probe
    {
        std::vector<float> shape, level;   // frames x 40, frames
        std::vector<char> active;
        int frames = 0;
        bool silent = true;
    };

    Probe probeOf (Plugin& p, const Rig& rig, int frames)
    {
        constexpr int size = 2048, bands = 40;
        static juce::dsp::FFT fft (11);
        std::vector<float> work (size * 2), window (size);
        for (int i = 0; i < size; ++i)
            window[(size_t) i] = 0.5f - 0.5f * std::cos (juce::MathConstants<float>::twoPi * (float) i / size);
        std::array<int, bands + 1> edges {};
        for (int b = 0; b <= bands; ++b)
            edges[(size_t) b] = juce::jlimit (1, size / 2, (int) std::round (50.0 * std::pow (16000.0 / 50.0, (double) b / bands) * size / rate));
        p.load (rig.name);
        const auto low = typeOf (rig) == "Bass" ? -12 : 0;
        Events e;
        chord (e, 0.05, 1.55, { 57 + low });
        chord (e, 1.8, 3.8, { 57 + low, 60 + low, 64 + low });
        std::vector<float> left, right;
        p.play (4.8, e, &left, &right);
        Probe probe;
        probe.frames = frames;
        std::vector<double> db ((size_t) frames * bands), total ((size_t) frames);
        for (int f = 0; f < frames; ++f)
        {
            const auto at = (size_t) f * size / 2;
            for (int i = 0; i < size; ++i)
                work[(size_t) i] = 0.5f * (left[at + (size_t) i] + right[at + (size_t) i]) * window[(size_t) i];
            std::fill (work.begin() + size, work.end(), 0.0f);
            fft.performFrequencyOnlyForwardTransform (work.data(), true);
            double sum = 0.0;
            for (int b = 0; b < bands; ++b)
            {
                double power = 0.0;
                for (int k = edges[(size_t) b]; k < juce::jmax (edges[(size_t) b] + 1, edges[(size_t) b + 1]); ++k)
                    power += (double) work[(size_t) k] * work[(size_t) k];
                // As the audit: the band's dB kept as a float before anything is worked out from it.
                const auto d = (double) (float) (10.0 * std::log10 (power + 1.0e-20));
                db[(size_t) (f * bands + b)] = d;
                sum += std::pow (10.0, d / 10.0);
            }
            total[(size_t) f] = 10.0 * std::log10 (sum + 1.0e-20);
        }
        const auto loudest = *std::max_element (total.begin(), total.end());
        probe.silent = loudest < -100.0;
        probe.shape.resize ((size_t) frames * bands);
        probe.level.resize ((size_t) frames);
        probe.active.resize ((size_t) frames);
        for (int f = 0; f < frames; ++f)
        {
            for (int b = 0; b < bands; ++b)
                probe.shape[(size_t) (f * bands + b)] = (float) juce::jmax (-50.0, db[(size_t) (f * bands + b)] - total[(size_t) f]);
            probe.level[(size_t) f] = (float) juce::jmax (-60.0, total[(size_t) f] - loudest);
            probe.active[(size_t) f] = (char) (total[(size_t) f] - loudest > -40.0);
        }
        return probe;
    }

    double apart (const Probe& a, const Probe& b)
    {
        if (a.silent || b.silent)
            return 99.0;
        double tone = 0.0, level = 0.0;
        int both = 0, either = 0;
        for (int f = 0; f < a.frames; ++f)
        {
            if (a.active[(size_t) f] && b.active[(size_t) f])
            {
                for (int k = 0; k < 40; ++k)
                    tone += std::abs ((double) a.shape[(size_t) (f * 40 + k)] - (double) b.shape[(size_t) (f * 40 + k)]);
                ++both;
            }
            if (a.active[(size_t) f] || b.active[(size_t) f])
            {
                level += std::abs ((double) a.level[(size_t) f] - (double) b.level[(size_t) f]);
                ++either;
            }
        }
        if (both < 10)
            return 99.0;
        return tone / (both * 40.0) + 0.5 * level / juce::jmax (1, either);
    }
}

TEST_CASE ("No two expansion presets sound alike: every pair at least 3 apart on the audit's probe", "[rigs][expansions][distinct]")
{
    // The distinct pass's table names only presets and library versions that exist.
    {
        auto rigs = makeExpansionRigs();
        const auto unused = rigpatch::apply (rigs, distinctPassTable());
        INFO (unused.joinIntoString ("\n"));
        CHECK (unused.isEmpty());
    }
    Plugin p;
    p.song.bpm = 120.0;
    auto rigs = makeExpansionRigs();
    // 1.12.0: LIGHTCYCLE's presets play the owner's own Starwave, silent without it (and Zampler's patches as they
    // are): left out unless it's here.
    rigs.erase (std::remove_if (rigs.begin(), rigs.end(), [&p] (const Rig& r) { return p.waitsForOwnLibrary (r); }), rigs.end());
    const int frames = (int) ((4.8 * rate / block * block - 2048) / 1024) + 1;
    std::vector<Probe> probes;
    probes.reserve (rigs.size());
    for (const auto& rig : rigs)
        probes.push_back (probeOf (p, rig, frames));
    juce::StringArray alike;
    double closest = 99.0;
    for (size_t i = 0; i < probes.size(); ++i)
        for (size_t j = i + 1; j < probes.size(); ++j)
        {
            if (rigs[i].tags.contains ("Classic") && rigs[j].tags.contains ("Classic"))
                continue;   // (1.60.0) bank A's old presets among themselves: kept as approved (Mastered Supersaw is Supersaw Lead mastered)
            const auto d = apart (probes[i], probes[j]);
            closest = juce::jmin (closest, d);
            if (d < 3.0)
                alike.add (rigs[i].name + " (" + Rig::bankName (rigs[i].bank) + ") and " + rigs[j].name + " ("
                           + Rig::bankName (rigs[j].bank) + "): " + juce::String (d, 2));
        }
    WARN (rigs.size() << " presets, the closest pair " << closest << " apart");
    INFO (alike.joinIntoString ("\n"));
    CHECK (alike.isEmpty());
}

//======================================================================================================================
// A PHRASE (run by hand, for sketches): PARAGON_PHRASE_PRESET=<name> PARAGON_PHRASE="beat:beats:note:velocity;..."
// PARAGON_PHRASE_BPM (default 96) PARAGON_PHRASE_SECONDS (default the phrase + 3 s) PARAGON_RENDER=<file.wav>: the
// preset plays those notes (beats from the clip's start), the song running, written as a 24-bit stereo WAV.
TEST_CASE ("A phrase on a preset, written as audio", "[.phrase]")
{
    const auto preset = juce::SystemStats::getEnvironmentVariable ("PARAGON_PHRASE_PRESET", {});
    const juce::File out (juce::SystemStats::getEnvironmentVariable ("PARAGON_RENDER", {}));
    REQUIRE (preset.isNotEmpty());
    REQUIRE (out.getFullPathName().isNotEmpty());
    Plugin p;
    p.song.bpm = juce::SystemStats::getEnvironmentVariable ("PARAGON_PHRASE_BPM", "96").getDoubleValue();
    p.load (preset);
    const auto beat = 60.0 / p.song.bpm;
    Events e;
    double end = 0.0;
    for (const auto& item : juce::StringArray::fromTokens (juce::SystemStats::getEnvironmentVariable ("PARAGON_PHRASE", {}), ";", ""))
    {
        const auto f = juce::StringArray::fromTokens (item, ":", "");
        if (f.size() < 3)
            continue;
        const auto on = f[0].getDoubleValue() * beat, off = on + f[1].getDoubleValue() * beat;
        chord (e, on, off, { f[2].getIntValue() }, f.size() > 3 ? f[3].getIntValue() : 100);
        end = juce::jmax (end, off);
    }
    REQUIRE (! e.empty());
    const auto seconds = juce::SystemStats::getEnvironmentVariable ("PARAGON_PHRASE_SECONDS", juce::String (end + 3.0)).getDoubleValue();
    std::vector<float> left, right;
    p.play (seconds, e, &left, &right);
    juce::AudioBuffer<float> b (2, (int) left.size());
    std::copy (left.begin(), left.end(), b.getWritePointer (0));
    std::copy (right.begin(), right.end(), b.getWritePointer (1));
    out.deleteFile();
    juce::WavAudioFormat wav;
    std::unique_ptr<juce::AudioFormatWriter> w (wav.createWriterFor (new juce::FileOutputStream (out), rate, 2, 24, {}, 0));
    REQUIRE (w != nullptr);
    w->writeFromAudioSampleBuffer (b, 0, b.getNumSamples());
}

TEST_CASE ("LO-FI switched off by the next preset fades out without its hiss", "[rigs][expansions]")
{
    // (1.24.0) Detuned Upright's LO-FI (NOISE 0) into a preset without LO-FI: NOISE returns to its default (3) as LO-FI
    // fades out, and the fade hissed at about -55 dB over silence. Off, LO-FI now adds no hiss.
    Plugin p;
    p.load ("Detuned Upright");
    Events e0;
    chord (e0, 0.0, 1.0, { 60 });
    p.play (14.0, e0, nullptr, nullptr, nullptr);
    p.load ("Alienated");   // (waiting for its library: silent)
    float after = 0.0f;
    Events none;
    p.play (1.5, none, nullptr, nullptr, &after);
    CHECK (after < 1.0e-6f);
}

TEST_CASE ("Every expansion's preset count: our own and Zampler's (a report for the owner)", "[.bankcounts]")
{
    // A preset counts as Zampler's when its oscillator plays a personal library (the owner's own Zampler packs);
    // everything else is our own synthesized preset (a library version of one of ours stays ours).
    const auto all = makeExpansionRigs();
    std::vector<int> order ((size_t) expansions::list.size());
    for (size_t i = 0; i < order.size(); ++i)
        order[i] = (int) i;
    std::sort (order.begin(), order.end(), [] (int a, int b)
               { return Rig::displayOrder (Rig::numBanks + a) < Rig::displayOrder (Rig::numBanks + b); });
    int own = 0, zampler = 0;
    for (const auto x : order)
    {
        int ours = 0, theirs = 0;
        for (const auto& rig : all)
            if (rig.bank == Rig::numBanks + x)
            {
                bool personal = false;
                for (const auto& [osc, ref] : rig.sfz)
                    if (const auto* library = libraries::libraryFor (ref); library != nullptr && library->personal)
                        personal = true;
                ++(personal ? theirs : ours);
            }
        std::cout << "COUNT|" << expansions::list[(size_t) x].name << "|" << ours << "|" << theirs << "|" << ours + theirs << "\n";
        own += ours;
        zampler += theirs;
    }
    std::cout << "COUNT|TOTAL|" << own << "|" << zampler << "|" << own + zampler << "\n";
}

TEST_CASE ("The owner's rejected presets are in no bank, and their banks are numbered without gaps", "[rigs][expansions]")
{
    const auto all = makeExpansionRigs();
    std::set<juce::String> names;
    for (const auto& rig : all)
        names.insert (rig.name);
    CHECK_FALSE (rejectedPresets().empty());
    for (const auto& r : rejectedPresets())
    {
        INFO (r.bank << " " << r.name);
        CHECK (names.count (r.name) == 0);
        CHECK (std::any_of (expansions::list.begin(), expansions::list.end(), [&r] (const auto& e) { return juce::String (e.code) == r.bank; }));
    }
    std::map<int, std::vector<int>> numbers;
    for (const auto& rig : all)
        numbers[rig.bank].push_back (rig.number);
    for (auto& [bank, list] : numbers)
    {
        std::sort (list.begin(), list.end());
        for (size_t k = 0; k < list.size(); ++k)
            CHECK (list[k] == (int) k + 1);
    }
}

TEST_CASE ("LOST WORLD: MACRO 3 is WAR DRUMS on every preset and nothing else", "[rigs][expansions][wardrums]")
{
    const auto rigs = expansionRigs (52);
    REQUIRE (rigs.size() == 8 + 50 + 7 + 4 + 9);   // (1.72.0) the owner's starred 65; (1.78.0) PANGEA's jungle pads and beasts
    std::set<int> patterns;
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        const auto value = [&rig] (const juce::String& id, float fallback) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : fallback; };
        CHECK (value (ParamIDs::warOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::warAmount, -1.0f) == 0.0f);   // at the macro's left, nothing added
        CHECK (rig.modulation.macroNames[2] == "WAR DRUMS");
        patterns.insert ((int) value (ParamIDs::warPattern, 0.0f));
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::warAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
        CHECK_FALSE (rig.name.contains ("Kong"));   // the built-in names stay our own
    }
    CHECK (patterns.size() == 4);   // every pattern used
}

TEST_CASE ("SEVEN KINGDOMS: MACRO 3 is ICE AND FIRE on every preset and nothing else, each taking its place's side", "[rigs][expansions][icefire]")
{
    const auto rigs = expansionRigs (53);
    REQUIRE (rigs.size() == 6 + 62 + 12 + 12);   // (1.78.0) RAPTURE's 12 world instruments and 12 scattered ones   // (1.74.0) the owner's 68
    int frozen = 0, burning = 0, ourFrozen = 0;
    for (size_t i = 0; i < rigs.size(); ++i)
    {
        const auto& rig = rigs[i];
        INFO (rig.name);
        const auto value = [&rig] (const juce::String& id, float fallback) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : fallback; };
        CHECK (value (ParamIDs::icefireOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::icefireAmount, -1.0f) == 0.0f);   // at the macro's left, untouched
        CHECK (rig.modulation.macroNames[2] == "ICE AND FIRE");
        const auto side = (int) value (ParamIDs::icefireSide, 0.0f);
        (side == 0 ? frozen : burning) += 1;
        if (i < 6 && side == 0)
            ++ourFrozen;
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::icefireAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
    }
    CHECK (ourFrozen == 5);   // beyond the Wall, the Vale, the Iron Islands, the Trident, Braavos (Valyria burns)
    CHECK (frozen == 5 + 23);
    CHECK (burning == 1 + 39 + 24);   // (1.78.0) the 24 moved in burn (Essos and the east)
}

TEST_CASE ("OASIS: MACRO 3 is ZERO G on every preset and nothing else", "[rigs][expansions][zerog]")
{
    const auto rigs = expansionRigs (54);
    REQUIRE (rigs.size() == 18 + 33 + 35);
    std::set<int> cycles;
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        const auto value = [&rig] (const juce::String& id, float fallback) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : fallback; };
        CHECK (value (ParamIDs::zerogOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::zerogAmount, -1.0f) == 0.0f);   // at the macro's left, untouched
        CHECK (rig.modulation.macroNames[2] == "ZERO G");
        cycles.insert ((int) value (ParamIDs::zerogCycle, -1.0f));
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::zerogAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
    }
    CHECK (cycles == std::set<int> { 0, 1, 2 });   // every cycle used
}

TEST_CASE ("AERIUM: MACRO 3 is RESLEEVE on every preset and nothing else", "[rigs][expansions][resleeve]")
{
    const auto rigs = expansionRigs (55);
    REQUIRE (rigs.size() == 18 + 9 + 13 + 31);
    std::set<int> counts;
    for (const auto& rig : rigs)
    {
        INFO (rig.name);
        const auto value = [&rig] (const juce::String& id, float fallback) { const auto it = rig.parameters.find (id); return it != rig.parameters.end() ? it->second : fallback; };
        CHECK (value (ParamIDs::resleeveOn, 0.0f) == 1.0f);
        CHECK (value (ParamIDs::resleeveAmount, -1.0f) == 0.0f);   // at the macro's left, untouched
        CHECK (rig.modulation.macroNames[2] == "RESLEEVE");
        counts.insert ((int) value (ParamIDs::resleeveSleeves, -1.0f));
        int toAmount = 0;
        for (const auto& r : rig.modulation.routes)
            if (r.source == "macro3")
            {
                CHECK (r.destination == ParamIDs::resleeveAmount);
                CHECK (r.amount == 1.0f);
                ++toAmount;
            }
        CHECK (toAmount == 1);
    }
    CHECK (counts == std::set<int> { 1, 2 });   // 3 and 4 sleeves used
}

//======================================================================================================================
// SOUND-ALIKE AUDIT (1.77.0, the owner's ask: find presets across the expansions that sound the same, so the banks can
// be trimmed to sounds of their own). Every expansion preset plays the "no two alike" check's probe as it really plays
// (its Zampler pack linked in from PARAGON_LIBRARIES), and its probe is written to PARAGON_SOUNDALIKE as raw floats
// for a script to compare every pair the same way (`apart`). PARAGON_SOUNDALIKE_PLAN=1 writes plan.tsv instead: each
// preset's bank, slot, built-in name, type and SFZ references, so a script knows which packs a bank needs.
// PARAGON_SOUNDALIKE_BANKS=n,m renders only those banks (expansion numbers); PARAGON_SOUNDALIKE_ONLY=<file> only the
// slots it lists (tools/soundalike.py runs it a pack at a time, the pack fetched and deleted around it).
TEST_CASE ("Sound-alike audit: every expansion preset's probe as it plays", "[.soundalike]")
{
    const juce::File folder (juce::SystemStats::getEnvironmentVariable ("PARAGON_SOUNDALIKE", {}));
    REQUIRE (folder.getFullPathName().isNotEmpty());
    folder.createDirectory();
    const auto rigs = makeExpansionRigs();
    if (juce::SystemStats::getEnvironmentVariable ("PARAGON_SOUNDALIKE_PLAN", {}).isNotEmpty())
    {
        juce::String plan;
        for (const auto& rig : rigs)
        {
            plan << (rig.bank - Rig::numBanks) << "\t" << Rig::bankName (rig.bank) << "\t" << rig.getSlotName() << "\t"
                 << rig.name << "\t" << typeOf (rig) << "\t";
            for (const auto& [osc, ref] : rig.sfz)
                plan << ref << "|";
            plan << "\n";
        }
        folder.getChildFile ("plan.tsv").replaceWithText (plan);
        return;
    }
    std::set<int> wanted;
    for (const auto& b : juce::StringArray::fromTokens (juce::SystemStats::getEnvironmentVariable ("PARAGON_SOUNDALIKE_BANKS", {}), ",", {}))
        wanted.insert (b.getIntValue());
    // PARAGON_SOUNDALIKE_ONLY: a file of slot names, one a line (a pack's presets, so packs can be fetched one at a time).
    const juce::File onlyFile (juce::SystemStats::getEnvironmentVariable ("PARAGON_SOUNDALIKE_ONLY", {}));
    juce::StringArray onlySlots;
    if (onlyFile.existsAsFile())
        onlySlots.addLines (onlyFile.loadFileAsString());
    Plugin p;
    p.song.bpm = 120.0;
    const int frames = (int) ((4.8 * rate / block * block - 2048) / 1024) + 1;
    for (const auto& rig : rigs)
    {
        const auto x = rig.bank - Rig::numBanks;
        if (! wanted.empty() && wanted.count (x) == 0)
            continue;
        if (onlyFile.existsAsFile() && ! onlySlots.contains (rig.getSlotName()))
            continue;
        const auto file = folder.getChildFile (rig.getSlotName() + ".probe");
        juce::String status = "ok";
        if (p.waitsForOwnLibrary (rig))
            status = "missing";
        else
        {
            const auto probe = probeOf (p, rig, frames);
            status = probe.silent ? "silent" : "ok";
            juce::FileOutputStream out (file);
            out.setPosition (0);
            out.truncate();
            out.write (probe.shape.data(), probe.shape.size() * sizeof (float));
            out.write (probe.level.data(), probe.level.size() * sizeof (float));
            out.write (probe.active.data(), probe.active.size());
        }
        folder.getChildFile (rig.getSlotName() + ".status").replaceWithText (status + "\t" + juce::String (frames) + "\n");
    }
}
