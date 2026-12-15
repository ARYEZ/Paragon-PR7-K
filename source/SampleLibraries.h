#pragma once

#include <juce_core/juce_core.h>

#include <atomic>
#include <functional>
#include <memory>
#include <vector>

// SAMPLE LIBRARIES (0.71.0, the owner's choice: "GET THE PIANO" in the plugin). Free sample libraries the factory
// presets play, downloaded by PR7-K itself into the presets folder's "Libraries" (never shipped with the plugin, so
// the release stays small): the archive fetched from its publisher, unpacked, and found by the presets'
// "{sfz:<folder>}/<file>" references.
namespace libraries
{
    struct Library
    {
        juce::String name;          // as the plugin says it
        juce::String url;           // the archive (.tar.gz)
        juce::int64 bytes = 0;      // its size (checked: a cut-off download isn't unpacked)
        juce::String folder;        // the folder it unpacks into
        juce::String sfz;           // the instrument file presets name, inside `folder`
        juce::String credit;        // its licence's credit (ABOUT shows it)
        juce::String what;          // what the plugin calls it in short ("PIANO": GET THE PIANO)
        bool exactSize = true;      // `bytes` is exact (a cut-off download is caught by it); else about (progress only)
        int unpackedMb = 0;         // what it takes on disk once unpacked
        // (0.81.0) Paths in the archive (under `folder`) not unpacked: a prefix, or a part of a name (" - Legacy").
        // VCSL's pianos and harpsichords are most of its 6 GB and PR7-K has its own.
        juce::StringArray skipPrefixes, skipContaining;
        bool keeps (const juce::String& pathInFolder) const
        {
            for (const auto& p : skipPrefixes)
                if (pathInFolder.startsWith (p))
                    return false;
            for (const auto& p : skipContaining)
                if (pathInFolder.contains (p))
                    return false;
            return true;
        }
        // (0.89.1) Where each file can be fetched as stored ("<base><path in folder>", e.g. GitHub's raw files), for a
        // library whose archive alters its audio: GitHub makes archives with `git archive`, which applies the
        // repository's line-ending rules, and Black And Green Guitars' (`* text eol=crlf`) mark every file as text, so
        // a CR goes in before every lone LF byte of its WAVs. Empty: the archive is as stored.
        juce::String rawBase;
        // (1.2.0) What the download is: a .tar.gz (the rest), or a RAR archive (Unreal Instruments' koto), unpacked by
        // dmc_unrar (source/thirdparty).
        enum class Archive { tarGz, rar, zip };
        Archive archive = Archive::tarGz;
        // (1.6.0) More archives after `url`, unpacked into the same folder (epic-choir: a zip per section).
        juce::StringArray moreUrls;
        // (1.6.0) The archives hold the library's files at their top (no folder of their own): unpacked into `folder`.
        bool flat = false;
        // (1.6.0) Files besides `sfz` it isn't complete without (one from each of `moreUrls`' archives).
        juce::StringArray alsoNeeds;
        // (1.12.0, the owner's rule for Zampler banks) A library the owner buys and puts in the Libraries folder
        // themselves: no `url`, never downloaded or offered for download. A preset on it plays nothing until its
        // folder is there, and PR7-K says what it needs (NEEDS STARWAVE). Its files never go in this repository.
        bool personal = false;
    };

    // (0.89.1) Written into a library's folder once its audio has been put back as stored (`rawBase`): without it the
    // library counts as not installed, and the download fetches only the audio again.
    inline const char* const exactMarker = ".pr7k-exact";
    // Is the library complete in `folder` (its instrument there, and for a `rawBase` library, put back as stored)?
    bool isComplete (const Library&, const juce::File& folder);
    // What git's CRLF conversion does to a file: a CR before every LF not already after one (tests and the check).
    juce::MemoryBlock withCrlf (const juce::MemoryBlock&);

    // The Salamander Grand Piano (Yamaha C5, 16 velocity layers, by Alexander Holm, CC-BY 3.0), the FreePats project's
    // SFZ + FLAC edition (about 740 MB to download, 714 MB unpacked).
    const Library& salamanderGrand();

    // The Sonatina Symphonic Orchestra (0.73.0; Mattias Westlund, Peter Eastman; Creative Commons Sampling Plus 1.0),
    // version 4.0: GitHub's archive of its release (about 1.4 GB; GitHub makes it, so its exact size isn't fixed).
    const Library& sonatinaOrchestra();

    // The Versilian Community Sample Library (0.81.0; Versilian Studios, CC0: public domain), its SFZ edition at a fixed
    // commit: two pipe organs, tubular bells, handbells, a rope-tension field drum and other snares, timpani, gongs,
    // a siren, harps, harpsichords, pianos, recorders, wine glasses and more. GitHub makes the archive (no exact size).
    const Library& versilianCollection();

    // Sam's Sonor (0.81.0; Sam Greene, mapped by kinwie, CC BY-SA 4.0): a Sonor Force 3001 kit, its snare with a left
    // and a right hand for rolls, at a fixed commit of the SFZ Instruments edition.
    const Library& samsSonor();
    // Karoryfer Samples' Big Rusty Drums (an oversized kit), Gogodze Phu Vol I (Ghanaian bobobo drums and a cajon) and
    // Squidpipes (bagpipes) (0.82.0, CC0), each at a fixed commit.
    const Library& bigRustyDrums();
    const Library& gogodzePhu();
    const Library& squidpipes();
    // (0.84.0, for the western bank) Karoryfer Samples' Black And Green Guitars (a Gretsch Anniversary and a Hofner
    // Club, with twang programs), Shinyguitar (an archtop, acoustic and electric) and Meatbass (a 1958 double bass),
    // CC0; itsclipping's ganjo (a 6-string banjo, CC0); FlameStudios' Kay 5-String Banjo (GPL-3.0-or-later, SFZ by
    // S. Christian Collins). Each at a fixed commit of its SFZ Instruments repository.
    const Library& blackAndGreenGuitars();
    const Library& shinyguitar();
    const Library& meatbass();
    const Library& ganjo();
    const Library& kayBanjo();

    // (1.2.0, for the koto bank) Unreal Instruments' 13Strings KOTO: a 13-string koto, 48 kHz FLAC, C3-C6, key-switched
    // styles (its bends modelled from the sustains with pitch envelopes). Free, no credit needed; its maker forbids
    // altering or passing on its files, so PR7-K fetches it from the maker's own link (a Google Drive file, a RAR).
    const Library& unrealKoto();

    // Every library PR7-K can download.
    std::vector<const Library*> all();

    // (1.12.0) Zampler's Starwave (bought by the owner from Zampler; SampleRobot SFZ, 97 synth patches): LIGHTCYCLE
    // plays it. Personal: it's never downloaded, the folder "Zampler Starwave" goes in the Libraries folder by hand.
    const Library& zamplerStarwave();
    // (1.13.0) Zampler's Viral Injection (bought by the owner; SampleRobot SFZ, 77 patches): HELLFORGE plays it.
    const Library& zamplerViralInjection();
    // (1.14.0) Zampler's Polar Fox, the owner's own copy: PSI STORM's presets play it.
    const Library& zamplerPolarFox();
    // (1.15.0) Zampler's Death To The Kore, the owner's own copy: SLINGBLADE's presets play it.
    const Library& zamplerDeathToTheKore();
    // (1.16.0) Zampler's Trance Future, the owner's own copy: HYPERDRIVE's presets play it.
    const Library& zamplerTranceFuture();
    const Library& zamplerStringTheory();
    const Library& zamplerAenigma();
    // (1.57.0) The owner's own Viking Vocals SAND DUNE, made into SFZ instruments by the owner's make_sand_dune_sfz.py
    // (its five held voices and nine phrase sets): folder "Viking Sand Dune". Personal: never shipped or downloaded (the
    // pack's licence forbids passing its samples on); SANDSEA's SS115-SS128 need it.
    const Library& vikingSandDune();
    const Library& zamplerCastor();
    const Library& zamplerAlphaJuno();   // (1.22.0) NEON RAIN's
    const Library& zamplerTrickster();   // (1.23.0) HEXTECH's
    const Library& zamplerPatchedGrand();   // (1.24.0) EPIC 88's
    const Library& zamplerNeurobass();   // (1.24.0) DROWNED DECO's
    const Library& zamplerAlchemist();   // (1.33.0) REFRACTION's
    const Library& zamplerTitanium();   // (1.34.0) UNSPOKEN's
    const Library& zamplerSynthia();    // (1.35.0) BLOODWAVE's
    const Library& zamplerTheLegend();      // (1.40.0) LAST LIGHT's
    const Library& zamplerEternalDrones();  // (1.40.0) LAST LIGHT's
    const Library& zamplerHarmonyOfRealms();     // (1.40.0) SANDSEA's
    const Library& zamplerOasisOfPercussion();   // (1.40.0) SANDSEA's
    const Library& zamplerAnalogWarrior();       // (1.41.0) HARDWIRED's
    const Library& zamplerCorrosive();           // (1.41.0) HARDWIRED's
    const Library& zamplerTrnstr();              // (1.41.0) HARDWIRED's
    const Library& zamplerModel1978();           // (1.43.0) NEGATIVE SPACE's
    const Library& zamplerBruteMatrix();         // (1.43.0) CYBERDYNE's
    const Library& zamplerFatFatty();            // (1.51.0) PRIME TIME's
    const Library& zamplerSynthMonsters();       // (1.51.0) PRIME TIME's
    const Library& zamplerDeluxeHouzeJunkie();   // (1.56.0) MIDNIGHT SUN's
    const Library& zamplerDeephouseFactory();    // (1.56.0) MIDNIGHT SUN's
    const Library& zamplerTheIcon();             // (1.63.0) BALANCE's
    const Library& zamplerMaxifreak();
    const Library& zamplerGrandConcertHarp();    // (1.65.0) MAESTRO's harps
    const Library& zamplerRevengeOfTheMayaGods();   // (1.66.0) NOWHERE's jungle atmospheres and drums
    const Library& zamplerSynthMassive();        // (1.66.0) NOWHERE's station atmospheres
    const Library& zamplerAnalogPressure();      // (1.67.0) ARCHETYPE's acid and techno (some in GUNSLINGER and FINAL DIVIDE)
    const Library& zamplerAnaLogue();            // (1.67.0) ARCHETYPE's acid and techno
    const Library& zamplerEthnicPads();          // (1.71.0) LOST WORLD's choirs and island pads
    const Library& zamplerTraveller();           // (1.73.0) SEVEN KINGDOMS' places across the world
    const Library& zamplerPeaktime();        // (1.74.0) OASIS
    const Library& zamplerMelodic();
    const Library& zamplerLiquidDnB();       // (1.75.0) AERIUM (with Colours and Synth Massive)
    const Library& zamplerColours();
    const Library& zamplerEthnicSymphony();      // (1.73.0) SEVEN KINGDOMS' too
    const Library& zamplerDarkOrchestra();       // (1.64.0) RAPTURE's
    const Library& zamplerHybridOrchestra();
    const Library& zamplerTrapEmpire();          // (1.51.0)
    const Library& zamplerMatriark();            // (1.51.0)
    const Library& zamplerSynthClassics();       // (1.51.0)
    const Library& zamplerSynthClassics2();      // (1.51.0)
    const Library& zamplerZa2600();              // (1.51.0) PLAYGROUND's
    const Library& zamplerProphet12();           // (1.51.0)
    const Library& zamplerPro8();                // (1.51.0)
    const Library& zamplerLocoVocoBass();        // (1.51.0)
    const Library& zamplerMagnificentSeven();    // (1.51.0)
    const Library& zamplerFxplosion2();          // (1.51.0) MELTDOWN's
    const Library& zamplerExplorer();            // (1.51.0)
    const Library& zamplerGameOfDrones();        // (1.51.0)
    const Library& zamplerBassThrill();          // (1.51.0)
    const Library& zamplerHyperVox();            // (1.51.0)
    const Library& zamplerHouseIgnition();       // (1.51.0) SUNTHRONE's
    const Library& zamplerEarthenRituals();      // (1.51.0) SUNTHRONE's
    const Library& zamplerFracturedSymphony();   // (1.51.0) NIGHT REIGN's
    const Library& zamplerLayerz();              // (1.51.0) WICKED GAME's
    const Library& zamplerElectricProphet();     // (1.51.0) HIGHNOON's
    const Library& zamplerGlamour();             // (1.51.0) FINAL DIVIDE's
    const Library& zamplerSolarEclipse();        // (1.51.0) STOLEN SKY's
    const Library& zamplerTrapOrchestra();       // (1.51.0) MAESTRO's
    const Library& zamplerMellotronOrchestra();  // (1.51.0) ATOMIC AGE's
    const Library& zamplerTapeSynths();          // (1.51.0) PARADOX's
    const Library& zamplerEnsoniqSq1();          // (1.51.0) SEVERED's
    const Library& zamplerMorphologies();        // (1.51.0) SUPERPOSITION's
    const Library& zamplerSpaceTrip();           // (1.51.0) SUPERPOSITION's
    const Library& zamplerMysticVoices();        // (1.51.0) ASCENSION's
    const Library& zamplerTheAnalogon();         // (1.51.0) DREAMSTATE's
    const Library& zamplerElectroEncounter();    // (1.51.0) STOWAWAY's
    const Library& zamplerVoicesFromTheDark();   // (1.51.0) STOWAWAY's
    const Library& zamplerDarkModular();         // (1.51.0) DARK DESCENT's
    const Library& zamplerEnterTheOverheim();    // (1.51.0) OFFWORLD's
    const Library& zamplerBruteFactor();         // (1.51.0) CHROMEFURY's
    const Library& zamplerTremorrr();            // (1.51.0) CHROMEFURY's
    const Library& zamplerBigRoomSynths();       // (1.51.0) STEEL TITANS'
    const Library& zamplerEdmBlaster();          // (1.51.0) STEEL TITANS'
    const Library& zamplerLofiEdm();             // (1.51.0) GAME OVER's
    const Library& zamplerNordicNature();        // (1.51.0) RONIN's
    const Library& zamplerBlackHole();           // (1.51.0) DUSTFALL's
    const Library& zamplerElectroTitan();        // (1.51.0) MACHINE SUPREMACY's
    const Library& zamplerBassBvrst();           // (1.51.0) MACHINE SUPREMACY's
    const Library& zamplerRoboTxtr();              // (1.45.0) CYBERSHRINE's
    const Library& zamplerVoxifyr();               // (1.45.0) CYBERSHRINE's
    const Library& zamplerWaveRunner();            // (1.45.0) NIGHTDRIVE's
    const Library& zamplerWaveRunner2();           // (1.45.0) NIGHTDRIVE's
    const Library& zamplerAmigaFlashback();        // (1.45.0) GAME OVER's
    // Every library a preset can need that PR7-K doesn't download (personal ones).
    std::vector<const Library*> personal();

    // "{sfz:<folder>}/<sfz>": how presets name the library's instrument; with `sfzPath`, another instrument in it.
    juce::String refFor (const Library&);
    juce::String refFor (const Library&, const juce::String& sfzPath);

    // The library a preset's SFZ reference is in (null: none PR7-K knows; personal ones included, 1.12.0).
    const Library* libraryFor (const juce::String& ref);

    // (1.78.0) A SECTION's reference: several instruments on their own keys, played as one (synth::sfz::loadSection):
    // <Section><Part ref="{sfz:...}/..." low="24" high="35"/>...</Section>, kept where an instrument's reference goes.
    struct SectionPartRef { juce::String ref; int low = 0, high = 127; };
    bool isSectionRef (const juce::String& ref);
    juce::String sectionRef (const std::vector<SectionPartRef>& parts);
    std::vector<SectionPartRef> sectionParts (const juce::String& ref);

    // Unpacks a .tar.gz into `destination` (regular files and folders; links and anything naming a place outside it
    // are skipped). `progress` 0-1 by the compressed bytes read. False (and why, in `error`) if it isn't a readable
    // tar.gz or `cancel` was set.
    // (0.81.0) `keep`, when given, decides per path (as in the archive) whether it's unpacked.
    // (0.89.2) `place`, when given, maps a path (as in the archive) to where it's written under `destination`.
    bool extractTarGz (const juce::File& archive, const juce::File& destination, std::function<void (float)> progress,
                       const std::atomic<bool>* cancel, juce::String& error,
                       std::function<bool (const juce::String&)> keep = {},
                       std::function<juce::String (const juce::String&)> place = {});

    // (1.2.0) Unpacks a RAR archive (dmc_unrar: RAR 1.5 to 5) as extractTarGz does a .tar.gz: the same `keep` and
    // `place`, paths outside `destination` refused, each file's CRC checked. `progress` 0-1 by the bytes unpacked.
    bool extractRar (const juce::File& archive, const juce::File& destination, std::function<void (float)> progress,
                     const std::atomic<bool>* cancel, juce::String& error,
                     std::function<bool (const juce::String&)> keep = {},
                     std::function<juce::String (const juce::String&)> place = {});

    // (1.6.0) Unpacks a zip archive as extractTarGz does a .tar.gz: the same `keep` and `place`, paths outside
    // `destination` refused, each file's size checked against the archive's. `progress` 0-1 by the bytes unpacked.
    bool extractZip (const juce::File& archive, const juce::File& destination, std::function<void (float)> progress,
                     const std::atomic<bool>* cancel, juce::String& error,
                     std::function<bool (const juce::String&)> keep = {},
                     std::function<juce::String (const juce::String&)> place = {});

    // epic-choir (1.6.0; thepok, CC BY 4.0, from the VocalSet singing dataset): a wordless SATB vowel choir, each part
    // a section of 3-10 real singers, AH OH OO EE EH at p / mf / f on the mod wheel. Its v1.0 release: one zip per
    // section (about 700 MB in all), its files at the zips' top.
    const Library& epicChoir();
    // (1.78.0, PR7-O's orchestra) VSCO 2 Community Edition and Virtual Playing Orchestra 3 (downloaded); the Lewis E. Pyle
    // Violin (personal: the owner's own copy).
    const Library& vsco();
    const Library& virtualPlayingOrchestra();
    const Library& pyleViolin();

    // Fetches and unpacks a library on a thread of its own: `destination` / library.folder once it's done.
    class Download final : private juce::Thread
    {
    public:
        enum class State { idle, downloading, unpacking, done, failed };

        Download();
        ~Download() override;

        // Starts (if not already running). `url` overrides the library's (tests: a file:// URL).
        // `rawUrl` overrides the library's `rawBase` (tests).
        void start (const Library&, const juce::File& destination, const juce::String& url = {}, const juce::String& rawUrl = {},
                    const juce::StringArray& moreUrls = {});
        void cancel();

        State getState() const noexcept { return state.load(); }
        const Library& getLibrary() const noexcept { return library; }   // the one it's fetching (or last fetched)
        float getProgress() const noexcept { return progress.load(); }   // of the step it's on, 0-1
        juce::String getMessage() const;                                   // why it failed
        bool isRunning() const noexcept { const auto s = state.load(); return s == State::downloading || s == State::unpacking; }
        bool waitUntilFinished (int timeoutMs);                            // tests
        // Snapshots: as if `library` were at `state`, `progress` of the way (nothing is fetched).
        void showForTest (const Library& l, State s, float p) { library = l; progress = p; state = s; }

    private:
        void run() override;
        void fail (const juce::String&);
        Library library;
        juce::File destination;
        juce::String sourceUrl, rawUrl;
        juce::StringArray moreSources;   // (1.6.0) the archives after the first
        bool fetchExact();   // (0.89.1) the `rawBase` step: false (after `fail`) if it couldn't
        std::atomic<State> state { State::idle };
        std::atomic<float> progress { 0.0f };
        std::atomic<bool> cancelled { false };
        mutable juce::CriticalSection messageLock;
        juce::String message;
    };
}
