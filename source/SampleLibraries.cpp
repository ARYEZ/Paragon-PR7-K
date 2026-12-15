#include "SampleLibraries.h"

#include "RarArchive.h"

#include <cstring>

namespace libraries
{
    const Library& salamanderGrand()
    {
        static const Library library {
            "Salamander Grand Piano",
            "https://freepats.zenvoid.org/Piano/SalamanderGrandPiano/SalamanderGrandPiano-SFZ+FLAC-V3+20200602.tar.gz",
            741757374,
            "SalamanderGrandPiano-SFZ+FLAC-V3+20200602",
            "SalamanderGrandPiano-V3+20200602.sfz",
            "Salamander Grand Piano by Alexander Holm (CC-BY 3.0), FreePats edition by Roberto (freepats.zenvoid.org)",
            "PIANO",
            true,
            714
        };
        return library;
    }

    const Library& sonatinaOrchestra()
    {
        static const Library library {
            "Sonatina Symphonic Orchestra",
            "https://github.com/peastman/sso/archive/refs/tags/v4.0.tar.gz",
            1377280000,                 // (measured from the same tag's git archive: GitHub's is about this)
            "sso-4.0",
            "Sonatina Symphonic Orchestra/Brass - Notation/Horns Sustain.sfz",
            "Sonatina Symphonic Orchestra by Mattias Westlund and Peter Eastman (Creative Commons Sampling Plus 1.0), "
            "github.com/peastman/sso",
            "ORCHESTRA",
            false,
            1420
        };
        return library;
    }

    const Library& versilianCollection()
    {
        static const Library library {
            "Versilian Community Sample Library",
            "https://github.com/sgossner/VCSL/archive/dfcf4a4918771eee884b96ad4493de82ef84daf6.tar.gz",
            3900000000,
            "VCSL-dfcf4a4918771eee884b96ad4493de82ef84daf6",
            "Aerophones/Edge-blown Aerophones/Pipe Organ - Loud.sfz",
            "Versilian Community Sample Library by Versilian Studios (CC0; its pipe organ sampled by Simon Dalzell of Ivy Audio), github.com/sgossner/VCSL",
            "COLLECTION",
            false,
            2500,
            { "Chordophones/Zithers/Grand Piano", "Chordophones/Zithers/Upright Piano", "Chordophones/Zithers/Harpsichord",
              "Electrophones/", "Aerophones/Reed Aerophones/", "Assets/" },
            { " - Legacy" }
        };
        return library;
    }

    const Library& samsSonor()
    {
        static const Library library {
            "Sam's Sonor",
            "https://github.com/sfzinstruments/SamsSonor/archive/ef3e32058924ed1c3335e86d03094d3f310a9104.tar.gz",
            36400000,
            "SamsSonor-ef3e32058924ed1c3335e86d03094d3f310a9104",
            "SamsSonor.sfz",
            "Sam's Sonor by Sam Greene, SFZ mapping by kinwie (CC BY-SA 4.0), github.com/sfzinstruments/SamsSonor",
            "DRUM KIT",
            false,
            36
        };
        return library;
    }

    // Karoryfer Samples' free libraries (0.82.0, for SANDSEA; CC0: public domain), each at a fixed commit of its
    // GitHub repository.
    const Library& bigRustyDrums()
    {
        static const Library library {
            "Big Rusty Drums",
            "https://github.com/sfzinstruments/karoryfer.big-rusty-drums/archive/f07ce00df34a46b6b08375be56fe116cf15782bc.tar.gz",
            730000000,
            "karoryfer.big-rusty-drums-f07ce00df34a46b6b08375be56fe116cf15782bc",
            "Programs/01-full.sfz",
            "Big Rusty Drums by Karoryfer Samples (CC0), github.com/sfzinstruments/karoryfer.big-rusty-drums",
            "BIG DRUMS",
            false,
            710
        };
        return library;
    }

    const Library& gogodzePhu()
    {
        static const Library library {
            "Gogodze Phu Vol I",
            "https://github.com/sfzinstruments/karoryfer.gogodze-phu-vol-i/archive/7452f62060cd3a468c78bc361d96a4dfb30879c9.tar.gz",
            85000000,
            "karoryfer.gogodze-phu-vol-i-7452f62060cd3a468c78bc361d96a4dfb30879c9",
            "Programs/Bobobo.sfz",
            "Gogodze Phu Vol I by Karoryfer Samples (CC0), github.com/sfzinstruments/karoryfer.gogodze-phu-vol-i",
            "HAND DRUMS",
            false,
            90
        };
        return library;
    }

    const Library& squidpipes()
    {
        static const Library library {
            "Squidpipes",
            "https://github.com/sfzinstruments/karoryfer.squidpipes/archive/b258528c8f49d6389ec2b4ec04a8b10013169dd9.tar.gz",
            50000000,
            "karoryfer.squidpipes-b258528c8f49d6389ec2b4ec04a8b10013169dd9",
            "Programs/01-squidpipes.sfz",
            "Squidpipes by Karoryfer Samples (CC0), github.com/sfzinstruments/karoryfer.squidpipes",
            "BAGPIPES",
            false,
            53
        };
        return library;
    }

    // The western bank's guitars, bass and banjos (0.84.0), each at a fixed commit of its GitHub repository.
    const Library& blackAndGreenGuitars()
    {
        static const Library library {
            "Black And Green Guitars",
            "https://github.com/sfzinstruments/karoryfer.black-and-green-guitars/archive/b3b3249d37dc977a1a297bd2dc053e6d9b6b805c.tar.gz",
            560000000,
            "karoryfer.black-and-green-guitars-b3b3249d37dc977a1a297bd2dc053e6d9b6b805c",
            "Programs/04-green_twang.sfz",
            "Black And Green Guitars by Karoryfer Samples (CC0), github.com/sfzinstruments/karoryfer.black-and-green-guitars",
            "TWANG GUITARS",
            false,
            600,
            {}, {},
            // (0.89.1) Its archive alters the WAVs (see `rawBase`): each is fetched again as stored.
            "https://raw.githubusercontent.com/sfzinstruments/karoryfer.black-and-green-guitars/b3b3249d37dc977a1a297bd2dc053e6d9b6b805c/"
        };
        return library;
    }

    const Library& shinyguitar()
    {
        static const Library library {
            "Shinyguitar",
            "https://github.com/sfzinstruments/karoryfer.shinyguitar/archive/57243cca85277dbcc120ce17c6178032f93c80f3.tar.gz",
            440000000,
            "karoryfer.shinyguitar-57243cca85277dbcc120ce17c6178032f93c80f3",
            "Programs/main.sfz",
            "Shinyguitar by Karoryfer Samples (CC0), github.com/sfzinstruments/karoryfer.shinyguitar",
            "ARCHTOP GUITAR",
            false,
            480
        };
        return library;
    }

    const Library& meatbass()
    {
        static const Library library {
            "Meatbass",
            "https://github.com/sfzinstruments/karoryfer.meatbass/archive/ac9e859564bda286ab5ec672d00ff1aa2fef2895.tar.gz",
            280000000,
            "karoryfer.meatbass-ac9e859564bda286ab5ec672d00ff1aa2fef2895",
            "Programs/04_pizz.sfz",
            "Meatbass by Karoryfer Samples (CC0), github.com/sfzinstruments/karoryfer.meatbass",
            "UPRIGHT BASS",
            false,
            310
        };
        return library;
    }

    const Library& ganjo()
    {
        static const Library library {
            "ganjo",
            "https://github.com/sfzinstruments/ganjo/archive/ccff5cd5cd3b513873a48994c07724d9d3c39e1c.tar.gz",
            25000000,
            "ganjo-ccff5cd5cd3b513873a48994c07724d9d3c39e1c",
            "ganjo.sfz",
            "ganjo by itsclipping (CC0), github.com/sfzinstruments/ganjo",
            "GUITAR BANJO",
            false,
            27
        };
        return library;
    }

    const Library& kayBanjo()
    {
        static const Library library {
            "Kay 5-String Banjo",
            "https://github.com/sfzinstruments/FlameStudios.Kay5StringBanjo/archive/a773f1625db53a8a4d1bc10098d867561e21fd09.tar.gz",
            400000000,
            "FlameStudios.Kay5StringBanjo-a773f1625db53a8a4d1bc10098d867561e21fd09",
            "FS KayBanjo (release mw1).sfz",
            "Kay 5-String Banjo by FlameStudios, SFZ by S. Christian Collins (GPL-3.0-or-later), github.com/sfzinstruments/FlameStudios.Kay5StringBanjo",
            "BANJO",
            false,
            21,
            { "work/" }   // the author's editing stages (386 MB); the samples played are in samples/ (20 MB)
        };
        return library;
    }

    const Library& unrealKoto()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Unreal Instruments Koto";
            // The maker's own link (unreal-instruments.wixsite.com/unreal-instruments/koto): Google Drive asks a browser
            // to confirm a file it can't scan for viruses; confirm=t says yes at once.
            l.url = "https://drive.usercontent.google.com/download?id=1gJLM4OhADQoTSusjra23xM1NIb2s5WFK&export=download&confirm=t";
            l.bytes = 222005533;            // as of November 2026 (about: the maker may update it; each file's CRC is checked)
            l.folder = "Ui_KOTO";
            l.sfz = "KOTO/#KOTO.sfz";
            l.credit = "13Strings KOTO by Unreal Instruments (free, no credit asked), unreal-instruments.wixsite.com";
            l.what = "KOTO";
            l.exactSize = false;
            l.unpackedMb = 282;
            l.archive = Library::Archive::rar;
            return l;
        }();
        return library;
    }

    const Library& epicChoir()
    {
        static const Library library = []
        {
            Library l;
            l.name = "epic-choir";
            const juce::String base = "https://github.com/thepok/epic-choir/releases/download/v1.0/epic-choir-v1.0-";
            l.url = base + "S.zip";
            l.moreUrls = { base + "A.zip", base + "T.zip", base + "B.zip" };
            l.bytes = 695596194;            // the four together (each about 170 MB)
            l.folder = "epic-choir";
            l.sfz = "S_ah.sfz";
            l.alsoNeeds = { "A_ah.sfz", "T_ah.sfz", "B_ah.sfz" };
            l.credit = "epic-choir by thepok (CC BY 4.0): choir samples derived from VocalSet (Wilkins, Seetharaman, Wahl, Pardo 2018), "
                       "CC BY 4.0, doi.org/10.5281/zenodo.1442513";
            l.what = "CHOIR";
            l.exactSize = false;
            l.unpackedMb = 740;
            l.archive = Library::Archive::zip;
            l.flat = true;
            return l;
        }();
        return library;
    }

    // (1.78.0, PR7-O's orchestra in PR7-K) VSCO 2 Community Edition (Versilian Studios, CC0): its SFZ edition, the
    // GitHub branch "SFZ" pinned to the commit PR7-O was built and checked on (it has no release of its own).
    const Library& vsco()
    {
        static const Library library = []
        {
            Library l;
            l.name = "VSCO 2 Community Edition";
            l.url = "https://github.com/sgossner/VSCO-2-CE/archive/6dd651d55dde97fd4028699be9d4481f26917891.tar.gz";
            l.bytes = 2400000000;           // (about: its 16-bit WAVs, 2.5 GB unpacked, hardly compress)
            l.folder = "VSCO-2-CE-6dd651d55dde97fd4028699be9d4481f26917891";
            l.sfz = "ViolinEns-KS.sfz";
            l.credit = "VSCO 2 Community Edition by Versilian Studios (CC0), github.com/sgossner/VSCO-2-CE";
            l.what = "VSCO ORCHESTRA";
            l.exactSize = false;
            l.unpackedMb = 2600;
            return l;
        }();
        return library;
    }

    // (1.78.0) Virtual Playing Orchestra 3.2.1.1 (Paul Battersby; free, its sources' licences: see its license.htm): a
    // copy on GitHub (open-soundfonts), pinned to its commit (as PR7-O 0.17.0).
    const Library& virtualPlayingOrchestra()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Virtual Playing Orchestra 3";
            l.url = "https://github.com/open-soundfonts/Virtual_Playing_Orchestra_3/archive/b0afa0f570e0e33c83da9bc4e626a4a239714dff.tar.gz";
            l.bytes = 690000000;            // (about: its 1637 WAVs, 700 MB unpacked, hardly compress)
            l.folder = "Virtual_Playing_Orchestra_3-b0afa0f570e0e33c83da9bc4e626a4a239714dff";
            l.sfz = "Strings/1st-violin-SEC-PERF-KS-C2.sfz";
            l.credit = "Virtual Playing Orchestra 3 by Paul Battersby, virtualplaying.com (free; built from the Sonatina Symphonic "
                       "Orchestra, VSCO 2 CE, No Budget Orchestra, the Philharmonia Orchestra's and Mattias Westlund's samples, the "
                       "University of Iowa's and stamperadam's: each under its own licence, credited there)";
            l.what = "VIRTUAL ORCHESTRA";
            l.exactSize = false;
            l.unpackedMb = 700;
            return l;
        }();
        return library;
    }

    // (1.78.0) The Lewis E. Pyle Violin (Lite) by Decent Samples: free from its maker, its licence doesn't allow sharing the
    // samples, so the owner's own copy (as PR7-O 0.22.0): its SFZ zip's folder in Libraries.
    const Library& pyleViolin()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Lewis E. Pyle Violin (Lite)";
            l.folder = "Lewis E Pyle Violin (Lite) [SFZ]";
            l.sfz = "Lewis E Pyle Violin (Lite).sfz";
            l.credit = "Lewis E. Pyle Violin by Decent Samples (Dave Hilowitz), decentsamples.com (your own copy: not shipped with PR7-K)";
            l.what = "PYLE VIOLIN";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    std::vector<const Library*> all()
    {
        return { &salamanderGrand(), &sonatinaOrchestra(), &versilianCollection(), &samsSonor(),
                 &bigRustyDrums(), &gogodzePhu(), &squidpipes(),
                 &blackAndGreenGuitars(), &shinyguitar(), &meatbass(), &ganjo(), &kayBanjo(), &unrealKoto(), &epicChoir(), &vsco(), &virtualPlayingOrchestra() };
    }

    const Library& zamplerStarwave()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Starwave";
            l.folder = "Zampler Starwave";
            l.sfz = "LD Sharp Lead.sfz";
            l.credit = "Starwave by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "STARWAVE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerViralInjection()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Viral Injection";
            l.folder = "Zampler Viral Injection";
            l.sfz = "LD Hyper.sfz";
            l.credit = "Viral Injection by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "VIRAL INJECTION";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerPolarFox()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Polar Fox";
            l.folder = "Zampler Polar Fox";
            l.sfz = "LD Alpha Animal.sfz";
            l.credit = "Polar Fox by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "POLAR FOX";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerDeathToTheKore()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Death To The Kore";
            l.folder = "Zampler Death To The Kore";
            l.sfz = "LD Big Rumours.sfz";
            l.credit = "Death To The Kore by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "DEATH TO THE KORE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTranceFuture()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Trance Future";
            l.folder = "Zampler Trance Future";
            l.sfz = "LD 101 Brass.sfz";
            l.credit = "Trance Future by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TRANCE FUTURE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerStringTheory()
    {
        static const Library library = []
        {
            Library l;
            l.name = "String Theory";
            l.folder = "Zampler String Theory";
            l.sfz = "PD Air Stringz.sfz";
            l.credit = "String Theory by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "STRING THEORY";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAenigma()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Aenigma";
            l.folder = "AENIGMA";
            l.sfz = "PD Gregorian Mantras.sfz";
            l.credit = "Aenigma by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "AENIGMA";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerCastor()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Castor";
            l.folder = "Zampler Castor";
            l.sfz = "PD Pad - Deep House.sfz";
            l.credit = "Castor by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "CASTOR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAlphaJuno()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Alpha Juno";
            l.folder = "Zampler Alpha Juno";
            l.sfz = "PD Cosmos.sfz";
            l.credit = "Alpha Juno by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ALPHA JUNO";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTrickster()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Trickster";
            l.folder = "Zampler Trickster";
            l.sfz = "LD Brass.sfz";
            l.credit = "Trickster by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TRICKSTER";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerPatchedGrand()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Patched Grand";
            l.folder = "Zampler Patched Grand";
            l.sfz = "PI Wood Piano.sfz";
            l.credit = "Patched Grand by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "PATCHED GRAND";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerNeurobass()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Neurobass";
            l.folder = "Zampler Neurobass";
            l.sfz = "BS Wraith.sfz";
            l.credit = "Neurobass by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "NEUROBASS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAlchemist()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Alchemist";
            l.folder = "Zampler Alchemist";
            l.sfz = "LD Vanilla.sfz";
            l.credit = "Alchemist by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ALCHEMIST";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSynthia()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Synthia";
            l.folder = "Zampler Synthia";
            l.sfz = "LD Leado.sfz";
            l.credit = "Synthia by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SYNTHIA";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTitanium()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Titanium";
            l.folder = "Zampler Titanium";
            l.sfz = "LD Captain.sfz";
            l.credit = "Titanium by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TITANIUM";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTheLegend()
    {
        static const Library library = []
        {
            Library l;
            l.name = "The Legend";
            l.folder = "Zampler The Legend";
            l.sfz = "LD Got Five.sfz";
            l.credit = "The Legend by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "THE LEGEND";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEternalDrones()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Eternal Drones";
            l.folder = "Zampler Eternal Drones";
            l.sfz = "PD Evermelody.sfz";
            l.credit = "Eternal Drones by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ETERNAL DRONES";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerHarmonyOfRealms()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Harmony Of Realms";
            l.folder = "Zampler Harmony Of Realms";
            l.sfz = "IN Duduk.sfz";
            l.credit = "Harmony Of Realms by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "HARMONY OF REALMS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerOasisOfPercussion()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Oasis Of Percussion";
            l.folder = "Zampler Oasis Of Percussion";
            l.sfz = "DR Tabla.sfz";
            l.credit = "Oasis Of Percussion by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "OASIS OF PERCUSSION";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAnalogWarrior()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Analog Warrior";
            l.folder = "Zampler Analog Warrior";
            l.sfz = "LD Big Lead.sfz";
            l.credit = "Analog Warrior by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ANALOG WARRIOR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerCorrosive()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Corrosive";
            l.folder = "Zampler Corrosive";
            l.sfz = "BS AcidBass.sfz";
            l.credit = "Corrosive by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "CORROSIVE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTrnstr()
    {
        static const Library library = []
        {
            Library l;
            l.name = "TRNSTR";
            l.folder = "Zampler TRNSTR";
            l.sfz = "BS Clean x0x.sfz";
            l.credit = "TRNSTR by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TRNSTR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerModel1978()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Model 1978";
            l.folder = "Zampler Model 1978";
            l.sfz = "LD Big Mama.sfz";
            l.credit = "Model 1978 by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MODEL 1978";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerBlackHole()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Black Hole";
            l.folder = "Zampler Black Hole";
            l.sfz = "PD Europa.sfz";
            l.credit = "Black Hole by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "BLACK HOLE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerElectroTitan()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Electro Titan";
            l.folder = "Zampler Electro Titan";
            l.sfz = "LD Retrolead.sfz";
            l.credit = "Electro Titan by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ELECTRO TITAN";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerBassBvrst()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Bass Bvrst";
            l.folder = "Zampler Bass Bvrst";
            l.sfz = "BS Reese.sfz";
            l.credit = "Bass Bvrst by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "BASS BVRST";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerDarkModular()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Dark Modular";
            l.folder = "Zampler Dark Modular";
            l.sfz = "AT Acid Drone - raw.sfz";
            l.credit = "Dark Modular by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "DARK MODULAR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEnterTheOverheim()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Enter The Overheim";
            l.folder = "Zampler Enter The Overheim";
            l.sfz = "LD Acid Saw.sfz";
            l.credit = "Enter The Overheim by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ENTER THE OVERHEIM";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerBruteFactor()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Brute Factor";
            l.folder = "Zampler Brute Factor";
            l.sfz = "Zampler BruteFactor/LD Virgo.sfz";
            l.credit = "Brute Factor by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "BRUTE FACTOR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTremorrr()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Tremorrr";
            l.folder = "Zampler Tremorrr";
            l.sfz = "BS Proton.sfz";
            l.credit = "Tremorrr by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TREMORRR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerBigRoomSynths()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Big Room Synths";
            l.folder = "Zampler Big Room Synths";
            l.sfz = "LD Avantus.sfz";
            l.credit = "Big Room Synths by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "BIG ROOM SYNTHS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEdmBlaster()
    {
        static const Library library = []
        {
            Library l;
            l.name = "EDM Blaster";
            l.folder = "Zampler EDM Blaster";
            l.sfz = "LD Magnetic.sfz";
            l.credit = "EDM Blaster by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "EDM BLASTER";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerLofiEdm()
    {
        static const Library library = []
        {
            Library l;
            l.name = "LoFi EDM";
            l.folder = "Zampler LoFi EDM";
            l.sfz = "AR Kasumi.sfz";
            l.credit = "LoFi EDM by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "LOFI EDM";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerNordicNature()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Nordic Nature";
            l.folder = "Zampler Nordic Nature";
            l.sfz = "PD Glider.sfz";
            l.credit = "Nordic Nature by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "NORDIC NATURE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerVoicesFromTheDark()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Voices From The Dark";
            l.folder = "Zampler Voices From The Dark";
            l.sfz = "PD Vargor.sfz";
            l.credit = "Voices From The Dark by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "VOICES FROM THE DARK";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerElectroEncounter()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Electro Encounter";
            l.folder = "Zampler Electro Encounter";
            l.sfz = "LD Hackbrett.sfz";
            l.credit = "Electro Encounter by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ELECTRO ENCOUNTER";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTheAnalogon()
    {
        static const Library library = []
        {
            Library l;
            l.name = "The Analogon";
            l.folder = "Zampler The Analogon";
            l.sfz = "LD Bite.sfz";
            l.credit = "The Analogon by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "THE ANALOGON";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMysticVoices()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Mystic Voices";
            l.folder = "Zampler Mystic Voices";
            l.sfz = "LD Almighty Voice.sfz";
            l.credit = "Mystic Voices by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MYSTIC VOICES";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSpaceTrip()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Space Trip";
            l.folder = "Zampler Space Trip";
            l.sfz = "LD Bottle Lead.sfz";
            l.credit = "Space Trip by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SPACE TRIP";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMorphologies()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Morphologies";
            l.folder = "Zampler Morphologies";
            l.sfz = "LD Chippy.sfz";
            l.credit = "Morphologies by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MORPHOLOGIES";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEnsoniqSq1()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Ensoniq SQ-1";
            l.folder = "Zampler Ensoniq SQ-1";
            l.sfz = "LD Analog Power.sfz";
            l.credit = "Ensoniq SQ-1 by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ENSONIQ SQ-1";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTapeSynths()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Tape Synths";
            l.folder = "Zampler Tape Synths";
            l.sfz = "LD Frontier.sfz";
            l.credit = "Tape Synths by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TAPE SYNTHS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMellotronOrchestra()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Tape Orchestra";
            l.folder = "Zampler Mellotron Orchestra";
            l.sfz = "LD Flute.sfz";
            l.credit = "Tape Orchestra by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TAPE ORCHESTRA";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTrapOrchestra()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Trap Orchestra";
            l.folder = "Zampler Trap Orchestra";
            l.sfz = "IN Fluto.sfz";
            l.credit = "Trap Orchestra by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TRAP ORCHESTRA";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSolarEclipse()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Solar Eclipse";
            l.folder = "Zampler Solar Eclipse";
            l.sfz = "PD Spacetime.sfz";
            l.credit = "Solar Eclipse by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SOLAR ECLIPSE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerGlamour()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Glamour";
            l.folder = "Zampler Glamour";
            l.sfz = "BS A Welcome To You.sfz";
            l.credit = "Glamour by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "GLAMOUR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerElectricProphet()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Electric Prophet";
            l.folder = "Zampler Electric Prophet";
            l.sfz = "BA Basstastic.sfz";
            l.credit = "Electric Prophet by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ELECTRIC PROPHET";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerLayerz()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Layerz";
            l.folder = "Zampler Layerz";
            l.sfz = "AT Alien Ship.sfz";
            l.credit = "Layerz by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "LAYERZ";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerFracturedSymphony()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Fractured Symphony";
            l.folder = "Zampler Fractured Symphony";
            l.sfz = "CH Cloud Nine.sfz";
            l.credit = "Fractured Symphony by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "FRACTURED SYMPHONY";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEarthenRituals()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Earthen Rituals";
            l.folder = "Zampler Earthen Rituals";
            l.sfz = "CMB Asia Snack.sfz";
            l.credit = "Earthen Rituals by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "EARTHEN RITUALS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerHouseIgnition()
    {
        static const Library library = []
        {
            Library l;
            l.name = "House Ignition";
            l.folder = "Zampler House Ignition";
            l.sfz = "BS All About The Bass.sfz";
            l.credit = "House Ignition by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "HOUSE IGNITION";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerHyperVox()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Hyper Vox";
            l.folder = "Zampler Hyper Vox";
            l.sfz = "LD Horus.sfz";
            l.credit = "Hyper Vox by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "HYPER VOX";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerBassThrill()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Bass Thrill";
            l.folder = "Zampler Bass Thrill";
            l.sfz = "BS Vintage - Bass 1.sfz";
            l.credit = "Bass Thrill by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "BASS THRILL";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerGameOfDrones()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Game Of Drones";
            l.folder = "Zampler Game Of Drones";
            l.sfz = "PD Eternity.sfz";
            l.credit = "Game Of Drones by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "GAME OF DRONES";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerExplorer()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Explorer";
            l.folder = "Zampler Explorer";
            l.sfz = "LD Borealis.sfz";
            l.credit = "Explorer by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "EXPLORER";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerFxplosion2()
    {
        static const Library library = []
        {
            Library l;
            l.name = "FXplosion II";
            l.folder = "Zampler FXplosion II";
            l.sfz = "FX Trauma.sfz";
            l.credit = "FXplosion II by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "FXPLOSION II";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMagnificentSeven()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Magnificent Seven";
            l.folder = "Zampler Magnificent Seven";
            l.sfz = "SY Gort _ JT4k.sfz";
            l.credit = "Magnificent Seven by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MAGNIFICENT SEVEN";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerLocoVocoBass()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Loco Voco Bass";
            l.folder = "Zampler Loco Voco Bass";
            l.sfz = "BS Godlike.sfz";
            l.credit = "Loco Voco Bass by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "LOCO VOCO BASS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerPro8()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Pro-8";
            l.folder = "Zampler Pro-8";
            l.sfz = "LD Falcon.sfz";
            l.credit = "Pro-8 by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "PRO-8";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerProphet12()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Prophet-12";
            l.folder = "Zampler Prophet-12";
            l.sfz = "BS Sloppy.sfz";
            l.credit = "Prophet-12 by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "PROPHET-12";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerZa2600()
    {
        static const Library library = []
        {
            Library l;
            l.name = "ZA2600";
            l.folder = "Zampler ZA2600";
            l.sfz = "LD Hypa Hypa.sfz";
            l.credit = "ZA2600 by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ZA2600";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSynthClassics2()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Synth Classics II";
            l.folder = "Zampler Synth Classics II";
            l.sfz = "BS Almost Acid.sfz";
            l.credit = "Synth Classics II by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SYNTH CLASSICS II";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSynthClassics()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Synth Classics";
            l.folder = "Zampler Synth Classics";
            l.sfz = "BS 1OscBass.sfz";
            l.credit = "Synth Classics by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SYNTH CLASSICS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMatriark()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Matriark";
            l.folder = "Zampler Matriark";
            l.sfz = "BS Big And Juicy.sfz";
            l.credit = "Matriark by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MATRIARK";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTrapEmpire()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Trap Empire";
            l.folder = "Zampler Trap Empire";
            l.sfz = "BS Addendum - Lazerbass.sfz";
            l.credit = "Trap Empire by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TRAP EMPIRE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerDeluxeHouzeJunkie()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Deluxe Houze Junkie";
            l.folder = "Zampler Deluxe Houze Junkie";
            l.sfz = "CH Feel The Tension.sfz";
            l.credit = "Deluxe Houze Junkie by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "DELUXE HOUZE JUNKIE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& vikingSandDune()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Viking Sand Dune";
            l.folder = "Viking Sand Dune";
            l.sfz = "Banshee Voice.sfz";
            l.credit = "SAND DUNE by Viking Vocals (your own copy, made into instruments on your computer: not shipped with PR7-K)";
            l.what = "VIKING SAND DUNE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerDeephouseFactory()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Deephouse Factory";
            l.folder = "Zampler Deephouse Factory";
            l.sfz = "BS Basement Shaker.sfz";
            l.credit = "Deephouse Factory by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "DEEPHOUSE FACTORY";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTheIcon()
    {
        static const Library library = []
        {
            Library l;
            l.name = "The Icon";
            l.folder = "Zampler The Icon";
            l.sfz = "LD White Dove.sfz";
            l.credit = "The Icon by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "THE ICON";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMaxifreak()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Maxifreak";
            l.folder = "Zampler MaxiFreak";
            l.sfz = "LD Leader.sfz";
            l.credit = "Maxifreak by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MAXIFREAK";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerRevengeOfTheMayaGods()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Revenge Of The Maya Gods";
            l.folder = "Zampler Revenge Of The Maya Gods";
            l.sfz = "AT Creepy Rocks.sfz";
            l.credit = "Revenge Of The Maya Gods by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "REVENGE OF THE MAYA GODS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSynthMassive()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Synth Massive";
            l.folder = "Zampler Synth Massive";
            l.sfz = "AT Endless Space.sfz";
            l.credit = "Synth Massive by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SYNTH MASSIVE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAnalogPressure()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Analog Pressure";
            l.folder = "Zampler Analog Pressure";
            l.sfz = "BS Acidica.sfz";
            l.credit = "Analog Pressure by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ANALOG PRESSURE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerPeaktime()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Peaktime";
            l.folder = "Zampler Peaktime";
            l.sfz = "SY Festival.sfz";
            l.credit = "Peaktime by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "PEAKTIME";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerMelodic()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Melodic";
            l.folder = "Zampler Melodic";
            l.sfz = "SY Fomp.sfz";
            l.credit = "Melodic by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "MELODIC";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerLiquidDnB()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Liquid DnB";
            l.folder = "Zampler Liquid DnB";
            l.sfz = "BS Fury.sfz";
            l.credit = "Liquid DnB by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "LIQUID DNB";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerColours()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Colours";
            l.folder = "Zampler Colours";
            l.sfz = "LD Glittah.sfz";
            l.credit = "Colours by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "COLOURS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerTraveller()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Traveller";
            l.folder = "Zampler Traveller";
            l.sfz = "BS Ambassador.sfz";
            l.credit = "Traveller by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "TRAVELLER";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEthnicSymphony()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Ethnic Symphony";
            l.folder = "Zampler Ethnic Symphony";
            l.sfz = "BS Big Bottom.sfz";
            l.credit = "Ethnic Symphony by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ETHNIC SYMPHONY";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerEthnicPads()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Ethnic Pads";
            l.folder = "Zampler Ethnic Pads";
            l.sfz = "PD Big Choir.sfz";
            l.credit = "Ethnic Pads by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ETHNIC PADS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAnaLogue()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Ana Logue";
            l.folder = "ZAMPLER ANA LOGUE";   // as the pack names its folder
            l.sfz = "BS Awesome.sfz";
            l.credit = "Ana Logue by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ANA LOGUE";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerGrandConcertHarp()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Grand Concert Harp";
            l.folder = "Zampler Grand Concert Harp";
            l.sfz = "Concert Harp 01 Yenera.sfz";
            l.credit = "Grand Concert Harp by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "GRAND CONCERT HARP";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerDarkOrchestra()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Dark Orchestra";
            l.folder = "Zampler Dark Orchestra";
            l.sfz = "PD Choir Ahs I.sfz";
            l.credit = "Dark Orchestra by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "DARK ORCHESTRA";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerHybridOrchestra()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Hybrid Orchestra";
            l.folder = "Zampler Hybrid Orchestra";
            l.sfz = "PD Majestic Choir.sfz";
            l.credit = "Hybrid Orchestra by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "HYBRID ORCHESTRA";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerSynthMonsters()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Synth Monsters";
            l.folder = "Zampler Synth Monsters";
            l.sfz = "XW Heaven.sfz";
            l.credit = "Synth Monsters by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "SYNTH MONSTERS";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerFatFatty()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Fat Fatty";
            l.folder = "Zampler Fat Fatty";
            l.sfz = "BS Boing.sfz";
            l.credit = "Fat Fatty by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "FAT FATTY";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerBruteMatrix()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Brute Matrix";
            l.folder = "Zampler Brute Matrix";
            l.sfz = "BS All In.sfz";
            l.credit = "Brute Matrix by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "BRUTE MATRIX";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerRoboTxtr()
    {
        static const Library library = []
        {
            Library l;
            l.name = "RoboTxtr";
            l.folder = "Zampler RoboTxtr";
            l.sfz = "PD Vader.sfz";
            l.credit = "RoboTxtr by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "ROBOTXTR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerVoxifyr()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Voxifyr";
            l.folder = "Zampler Voxifyr";
            l.sfz = "PD Basic Choir.sfz";
            l.credit = "Voxifyr by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "VOXIFYR";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerWaveRunner()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Wave Runner";
            l.folder = "Zampler Wave Runner";
            l.sfz = "PD Up.sfz";
            l.credit = "Wave Runner by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "WAVE RUNNER";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerWaveRunner2()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Wave Runner II";
            l.folder = "Zampler Wave Runner II";
            l.sfz = "PD Day Ends.sfz";
            l.credit = "Wave Runner II by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "WAVE RUNNER II";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    const Library& zamplerAmigaFlashback()
    {
        static const Library library = []
        {
            Library l;
            l.name = "Amiga Flashback";
            l.folder = "Zampler Amiga Flashback";
            l.sfz = "LD Flute.sfz";
            l.credit = "Amiga Flashback by Zampler (your own copy: not shipped with PR7-K)";
            l.what = "AMIGA FLASHBACK";
            l.exactSize = false;
            l.personal = true;
            return l;
        }();
        return library;
    }

    std::vector<const Library*> personal()
    {
        return { &zamplerStarwave(), &zamplerViralInjection(), &zamplerPolarFox(), &zamplerDeathToTheKore(), &zamplerTranceFuture(),
                 &zamplerStringTheory(), &zamplerAenigma(),
                 &zamplerCastor(), &zamplerAlphaJuno(), &zamplerTrickster(), &zamplerPatchedGrand(), &zamplerNeurobass(),
                 &zamplerAlchemist(), &zamplerTitanium(), &zamplerSynthia(), &zamplerTheLegend(), &zamplerEternalDrones(),
                 &zamplerHarmonyOfRealms(), &zamplerOasisOfPercussion(),
                 &zamplerAnalogWarrior(), &zamplerCorrosive(), &zamplerTrnstr(), &zamplerModel1978(), &zamplerBruteMatrix(),
                 &zamplerRoboTxtr(), &zamplerVoxifyr(), &zamplerWaveRunner(), &zamplerWaveRunner2(), &zamplerAmigaFlashback(), &zamplerFatFatty(), &zamplerBlackHole(), &zamplerElectroTitan(), &zamplerBassBvrst(), &zamplerSynthMonsters(), &zamplerDarkModular(), &zamplerEnterTheOverheim(), &zamplerBruteFactor(), &zamplerTremorrr(), &zamplerBigRoomSynths(), &zamplerEdmBlaster(), &zamplerLofiEdm(), &zamplerNordicNature(), &zamplerVoicesFromTheDark(), &zamplerElectroEncounter(), &zamplerTheAnalogon(), &zamplerMysticVoices(), &zamplerSpaceTrip(), &zamplerMorphologies(), &zamplerEnsoniqSq1(), &zamplerTapeSynths(), &zamplerMellotronOrchestra(), &zamplerTrapOrchestra(), &zamplerSolarEclipse(), &zamplerGlamour(), &zamplerElectricProphet(), &zamplerLayerz(), &zamplerFracturedSymphony(), &zamplerEarthenRituals(), &zamplerHouseIgnition(), &zamplerHyperVox(), &zamplerBassThrill(), &zamplerGameOfDrones(), &zamplerExplorer(), &zamplerFxplosion2(), &zamplerMagnificentSeven(), &zamplerLocoVocoBass(), &zamplerPro8(), &zamplerProphet12(), &zamplerZa2600(), &zamplerSynthClassics2(), &zamplerSynthClassics(), &zamplerMatriark(), &zamplerTrapEmpire(), &zamplerDeluxeHouzeJunkie(), &zamplerDeephouseFactory(), &zamplerTheIcon(), &zamplerMaxifreak(), &zamplerDarkOrchestra(), &zamplerHybridOrchestra(), &zamplerGrandConcertHarp(), &zamplerRevengeOfTheMayaGods(), &zamplerSynthMassive(), &zamplerAnalogPressure(), &zamplerAnaLogue(), &zamplerEthnicPads(), &zamplerTraveller(), &zamplerEthnicSymphony(), &zamplerPeaktime(), &zamplerMelodic(), &zamplerLiquidDnB(), &zamplerColours(), &vikingSandDune(), &pyleViolin() };
    }

    juce::String refFor (const Library& library)
    {
        return refFor (library, library.sfz);
    }

    juce::String refFor (const Library& library, const juce::String& sfzPath)
    {
        return "{sfz:" + library.folder + "}/" + sfzPath;
    }

    const Library* libraryFor (const juce::String& ref)
    {
        if (isSectionRef (ref))   // (1.78.0) a section: its first part's library
        {
            const auto parts = sectionParts (ref);
            return parts.empty() ? nullptr : libraryFor (parts.front().ref);
        }
        for (const auto* library : all())
            if (ref.startsWith ("{sfz:" + library->folder + "}/"))
                return library;
        for (const auto* library : personal())
            if (ref.startsWith ("{sfz:" + library->folder + "}/"))
                return library;
        return nullptr;
    }

    namespace
    {
        // A tar header's number: octal text (GNU's base-256 form for big files too).
        juce::int64 tarNumber (const char* field, int length)
        {
            if ((std::uint8_t) field[0] & 0x80)
            {
                juce::int64 value = 0;
                for (int i = 1; i < length; ++i)
                    value = (value << 8) | (std::uint8_t) field[i];
                return value;
            }
            juce::int64 value = 0;
            for (int i = 0; i < length && field[i] != 0; ++i)
                if (field[i] >= '0' && field[i] <= '7')
                    value = value * 8 + (field[i] - '0');
            return value;
        }

        juce::String tarText (const char* field, int length)
        {
            int n = 0;
            while (n < length && field[n] != 0)
                ++n;
            return juce::String::fromUTF8 (field, n);
        }

        // A path from the archive, inside `destination`, or none if it would lead anywhere else.
        juce::File safeChild (const juce::File& destination, juce::String path)
        {
            path = path.replaceCharacter ('\\', '/');
            while (path.startsWith ("./"))
                path = path.substring (2);
            if (path.isEmpty() || path.startsWithChar ('/') || path.containsChar (':'))
                return {};
            for (const auto& part : juce::StringArray::fromTokens (path, "/", {}))
                if (part == "..")
                    return {};
            return destination.getChildFile (path);
        }
    }

    bool extractTarGz (const juce::File& archive, const juce::File& destination, std::function<void (float)> progress,
                       const std::atomic<bool>* cancel, juce::String& error, std::function<bool (const juce::String&)> keep,
                       std::function<juce::String (const juce::String&)> place)
    {
        auto file = std::make_unique<juce::FileInputStream> (archive);
        if (! file->openedOk())
        {
            error = "Couldn't open " + archive.getFileName();
            return false;
        }
        const auto total = juce::jmax<juce::int64> (1, file->getTotalLength());
        auto* raw = file.get();
        juce::GZIPDecompressorInputStream tar (file.release(), true, juce::GZIPDecompressorInputStream::gzipFormat);
        if (! destination.createDirectory())
        {
            error = "Couldn't make " + destination.getFullPathName();
            return false;
        }
        std::vector<char> buffer (1 << 16);
        juce::String longName;
        auto files = 0;
        for (;;)
        {
            if (cancel != nullptr && cancel->load())
            {
                error = "Cancelled";
                return false;
            }
            char header[512];
            if (tar.read (header, 512) != 512)
                break;
            if (std::all_of (header, header + 512, [] (char c) { return c == 0; }))
                break;   // the end (two empty blocks)
            if (std::memcmp (header + 257, "ustar", 5) != 0 && tarNumber (header + 148, 8) == 0)
            {
                error = archive.getFileName() + " isn't a tar archive";
                return false;
            }
            const auto size = tarNumber (header + 124, 12);
            const auto type = header[156];
            auto name = tarText (header, 100);
            if (std::memcmp (header + 257, "ustar", 5) == 0)
                if (const auto prefix = tarText (header + 345, 155); prefix.isNotEmpty())
                    name = prefix + "/" + name;
            if (longName.isNotEmpty())
            {
                name = longName;
                longName = {};
            }
            const auto padded = (size + 511) / 512 * 512;

            if (type == 'L' || type == 'x' || type == 'g')
            {
                // A long name (GNU) or extended header (POSIX: "length path=...\n"): for the next entry.
                juce::MemoryBlock data;
                if (size > (1 << 20) || (juce::int64) tar.readIntoMemoryBlock (data, (juce::pointer_sized_int) padded) != padded)
                {
                    error = "A damaged entry in " + archive.getFileName();
                    return false;
                }
                const auto* bytes = (const char*) data.getData();
                auto length = (int) size;
                while (length > 0 && bytes[length - 1] == 0)   // (a long name ends with a NUL)
                    --length;
                const auto text = juce::String::fromUTF8 (bytes, length);
                if (type == 'L')
                    longName = text;
                else if (type == 'x')
                    for (const auto& line : juce::StringArray::fromLines (text))
                        if (line.contains (" path="))
                            longName = line.fromFirstOccurrenceOf (" path=", false, false);
                continue;
            }

            auto target = safeChild (destination, place ? place (name) : name);
            if (keep && ! keep (name))
                target = juce::File();   // read past, not written
            if (type == '5')
            {
                if (target != juce::File())
                    target.createDirectory();
            }
            else if (type == '0' || type == 0)
            {
                std::unique_ptr<juce::FileOutputStream> out;
                if (target != juce::File())
                {
                    target.getParentDirectory().createDirectory();
                    target.deleteFile();
                    out = target.createOutputStream();
                    if (out == nullptr || ! out->openedOk())
                    {
                        error = "Couldn't write " + target.getFullPathName();
                        return false;
                    }
                }
                for (juce::int64 left = size; left > 0;)
                {
                    const auto n = (int) juce::jmin<juce::int64> (left, (juce::int64) buffer.size());
                    if (tar.read (buffer.data(), n) != n)
                    {
                        error = archive.getFileName() + " ends early";
                        return false;
                    }
                    if (out != nullptr && ! out->write (buffer.data(), (size_t) n))
                    {
                        error = "Couldn't write " + target.getFullPathName() + " (is the disk full?)";
                        return false;
                    }
                    left -= n;
                }
                tar.skipNextBytes (padded - size);
                ++files;
            }
            else
                tar.skipNextBytes (padded);   // links and the like: left out
            if (progress)
                progress ((float) juce::jlimit (0.0, 1.0, (double) raw->getPosition() / (double) total));
        }
        if (files == 0)
        {
            error = archive.getFileName() + " holds no files";
            return false;
        }
        return true;
    }

    bool extractRar (const juce::File& archive, const juce::File& destination, std::function<void (float)> progress,
                     const std::atomic<bool>* cancel, juce::String& error, std::function<bool (const juce::String&)> keep,
                     std::function<juce::String (const juce::String&)> place)
    {
        RarArchive rar;
        // (UTF-8 paths: dmc_unrar opens them through the Windows API on Windows)
        if (const auto why = rar.open (archive.getFullPathName().toStdString(), [cancel] { return cancel != nullptr && cancel->load(); });
            ! why.empty())
        {
            error = archive.getFileName() + " isn't a readable RAR archive (" + juce::String (why) + ")";
            return false;
        }
        if (! destination.createDirectory())
        {
            error = "Couldn't make " + destination.getFullPathName();
            return false;
        }
        const auto count = rar.count();
        juce::int64 total = 0, done = 0;
        for (size_t i = 0; i < count; ++i)
            if (! rar.isFolder (i))
                total += (juce::int64) rar.size (i);
        auto files = 0;
        for (size_t i = 0; i < count; ++i)
        {
            if (cancel != nullptr && cancel->load())
            {
                error = "Cancelled";
                return false;
            }
            const auto path = juce::String::fromUTF8 (rar.name (i).c_str()).replaceCharacter ('\\', '/');
            if (path.isEmpty() || rar.isFolder (i))
                continue;
            const auto bytes = (juce::int64) rar.size (i);
            auto target = safeChild (destination, place ? place (path) : path);
            if ((keep && ! keep (path)) || target == juce::File())
            {
                done += bytes;   // (left out: nothing written)
                continue;
            }
            target.getParentDirectory().createDirectory();
            target.deleteFile();
            auto out = target.createOutputStream();
            if (out == nullptr || ! out->openedOk())
            {
                error = "Couldn't write " + target.getFullPathName();
                return false;
            }
            const auto why = rar.extract (i, [&out] (const void* data, size_t n) { return out->write (data, n); });
            out.reset();
            if (! why.empty())
            {
                target.deleteFile();
                error = why == "cancelled" ? juce::String ("Cancelled")
                      : why == "write failed" ? "Couldn't write " + target.getFullPathName() + " (is the disk full?)"
                      : path + ": " + juce::String (why);
                return false;
            }
            ++files;
            done += bytes;
            if (progress)
                progress ((float) juce::jlimit (0.0, 1.0, (double) done / (double) juce::jmax<juce::int64> (1, total)));
        }
        if (files == 0)
        {
            error = archive.getFileName() + " holds no files";
            return false;
        }
        return true;
    }

    bool extractZip (const juce::File& archive, const juce::File& destination, std::function<void (float)> progress,
                     const std::atomic<bool>* cancel, juce::String& error, std::function<bool (const juce::String&)> keep,
                     std::function<juce::String (const juce::String&)> place)
    {
        juce::ZipFile zip (archive);
        if (zip.getNumEntries() == 0)
        {
            error = archive.getFileName() + " isn't a readable zip archive";
            return false;
        }
        if (! destination.createDirectory())
        {
            error = "Couldn't make " + destination.getFullPathName();
            return false;
        }
        juce::int64 total = 0, done = 0;
        for (int i = 0; i < zip.getNumEntries(); ++i)
            total += zip.getEntry (i)->uncompressedSize;
        std::vector<char> buffer (1 << 16);
        auto files = 0;
        for (int i = 0; i < zip.getNumEntries(); ++i)
        {
            if (cancel != nullptr && cancel->load())
            {
                error = "Cancelled";
                return false;
            }
            const auto* entry = zip.getEntry (i);
            const auto path = entry->filename.replaceCharacter ('\\', '/');
            if (path.isEmpty() || path.endsWithChar ('/') || entry->isSymbolicLink)
                continue;
            auto target = safeChild (destination, place ? place (path) : path);
            if ((keep && ! keep (path)) || target == juce::File())
            {
                done += entry->uncompressedSize;
                continue;
            }
            std::unique_ptr<juce::InputStream> in (zip.createStreamForEntry (i));
            if (in == nullptr)
            {
                error = path + " couldn't be read from the archive";
                return false;
            }
            target.getParentDirectory().createDirectory();
            target.deleteFile();
            auto out = target.createOutputStream();
            if (out == nullptr || ! out->openedOk())
            {
                error = "Couldn't write " + target.getFullPathName();
                return false;
            }
            juce::int64 written = 0;
            for (;;)
            {
                if (cancel != nullptr && cancel->load())
                {
                    out.reset();
                    target.deleteFile();
                    error = "Cancelled";
                    return false;
                }
                const auto n = in->read (buffer.data(), (int) buffer.size());
                if (n <= 0)
                    break;
                if (! out->write (buffer.data(), (size_t) n))
                {
                    out.reset();
                    target.deleteFile();
                    error = "Couldn't write " + target.getFullPathName() + " (is the disk full?)";
                    return false;
                }
                written += n;
                if (progress)
                    progress ((float) juce::jlimit (0.0, 1.0, (double) (done + written) / (double) juce::jmax<juce::int64> (1, total)));
            }
            out.reset();
            if (written != entry->uncompressedSize)
            {
                target.deleteFile();
                error = path + " is damaged in the archive (" + juce::String (written) + " of " + juce::String (entry->uncompressedSize) + " bytes)";
                return false;
            }
            ++files;
            done += entry->uncompressedSize;
        }
        if (files == 0)
        {
            error = archive.getFileName() + " holds no files";
            return false;
        }
        if (progress)
            progress (1.0f);
        return true;
    }

    //==========================================================================
    Download::Download() : juce::Thread ("PR7-K library download") {}

    Download::~Download()
    {
        cancelled = true;
        stopThread (10000);
    }

    bool isComplete (const Library& library, const juce::File& folder)
    {
        for (const auto& needed : library.alsoNeeds)
            if (! folder.getChildFile (needed).existsAsFile())
                return false;
        return folder.getChildFile (library.sfz).existsAsFile()
            && (library.rawBase.isEmpty() || folder.getChildFile (exactMarker).existsAsFile());
    }

    juce::MemoryBlock withCrlf (const juce::MemoryBlock& in)
    {
        juce::MemoryOutputStream out (in.getSize() + in.getSize() / 64 + 16);
        const auto* b = static_cast<const char*> (in.getData());
        for (size_t i = 0; i < in.getSize(); ++i)
        {
            if (b[i] == '\n' && (i == 0 || b[i - 1] != '\r'))
                out.writeByte ('\r');
            out.writeByte (b[i]);
        }
        return out.getMemoryBlock();
    }

    void Download::start (const Library& toFetch, const juce::File& folder, const juce::String& url, const juce::String& raw,
                          const juce::StringArray& more)
    {
        if (isRunning() || isThreadRunning())
            return;
        library = toFetch;
        destination = folder;
        sourceUrl = url.isNotEmpty() ? url : toFetch.url;
        moreSources = url.isNotEmpty() ? more : toFetch.moreUrls;
        rawUrl = raw.isNotEmpty() ? raw : toFetch.rawBase;
        cancelled = false;
        progress = 0.0f;
        {
            const juce::ScopedLock lock (messageLock);
            message = {};
        }
        state = State::downloading;
        startThread (juce::Thread::Priority::low);
    }

    void Download::cancel()
    {
        cancelled = true;
    }

    juce::String Download::getMessage() const
    {
        const juce::ScopedLock lock (messageLock);
        return message;
    }

    bool Download::waitUntilFinished (int timeoutMs)
    {
        return waitForThreadToExit (timeoutMs) && ! isRunning();
    }

    void Download::fail (const juce::String& why)
    {
        {
            const juce::ScopedLock lock (messageLock);
            message = cancelled.load() ? juce::String ("Cancelled") : why;
        }
        state = State::failed;
    }

    void Download::run()
    {
        // (0.89.1) A `rawBase` library already unpacked but not yet put back as stored (an earlier version's
        // download): only its audio is fetched again.
        if (rawUrl.isNotEmpty())
        {
            const auto folder = destination.getChildFile (library.folder);
            if (folder.getChildFile (library.sfz).existsAsFile() && ! folder.getChildFile (exactMarker).existsAsFile())
            {
                state = State::unpacking;
                progress = 0.0f;
                if (fetchExact())
                {
                    progress = 1.0f;
                    state = State::done;
                }
                return;
            }
        }

        destination.createDirectory();
        const auto isRar = library.archive == Library::Archive::rar;
        const auto isZip = library.archive == Library::Archive::zip;
        const auto extension = isRar ? juce::String (".rar") : isZip ? juce::String (".zip") : juce::String (".tar.gz");
        juce::StringArray sources { sourceUrl };
        sources.addArray (moreSources);
        const auto parts = sources.size();
        // Unpacked beside the library as "<folder>.partial", then renamed into place whole (0.89.2: unpacked
        // straight into place, a stop part way (the host closed, two copies of the plugin at once, a full disk) left
        // a folder holding its instrument but not all its samples, which counted as installed and played silence).
        // A sibling, not a folder holding the library: that added the long folder name to every path a second time
        // and passed Windows' 260-character limit (0.89.2's first build failed so). (1.6.0) A library in several
        // archives (epic-choir's sections) has each fetched and unpacked in turn into the same place.
        const auto partial = destination.getChildFile (library.folder + ".partial");
        partial.deleteRecursively();
        for (int part = 0; part < parts; ++part)
        {
            const auto url = sources[part];
            const auto archive = destination.getChildFile (library.folder + (parts > 1 ? "." + juce::String (part + 1) : juce::String())
                                                           + extension + ".download");
            archive.deleteFile();
            state = State::downloading;
            // 1. The archive, read in pieces (so it can be cancelled and its progress shown).
            {
                int status = 0;
                std::unique_ptr<juce::InputStream> in (juce::URL (url).createInputStream (
                    juce::URL::InputStreamOptions (juce::URL::ParameterHandling::inAddress)
                        .withConnectionTimeoutMs (20000)
                        .withStatusCode (&status)
                        .withNumRedirectsToFollow (5)));
                if (in == nullptr || (status != 0 && status != 200))
                {
                    partial.deleteRecursively();
                    return fail ("Couldn't reach " + juce::URL (url).getDomain() + (status != 0 ? " (" + juce::String (status) + ")" : juce::String())
                                 + ". Check the internet connection and try again.");
                }
                auto out = archive.createOutputStream();
                if (out == nullptr)
                {
                    partial.deleteRecursively();
                    return fail ("Couldn't write to " + destination.getFullPathName());
                }
                const auto expected = in->getTotalLength() > 0 ? in->getTotalLength() : library.bytes / parts;
                std::vector<char> buffer (1 << 16);
                juce::int64 got = 0;
                for (;;)
                {
                    if (cancelled.load() || threadShouldExit())
                    {
                        out.reset();
                        archive.deleteFile();
                        partial.deleteRecursively();
                        return fail ("Cancelled");
                    }
                    const auto n = in->read (buffer.data(), (int) buffer.size());
                    if (n <= 0)
                        break;
                    if (! out->write (buffer.data(), (size_t) n))
                    {
                        out.reset();
                        archive.deleteFile();
                        partial.deleteRecursively();
                        return fail ("Couldn't save the download (is the disk full? It needs about " + juce::String (2 * library.bytes / 1000000000.0 + 0.1, 1)
                                 + " GB free while it unpacks).");
                    }
                    got += n;
                    progress = (float) (((double) part + juce::jlimit (0.0, 1.0, (double) got / (double) juce::jmax<juce::int64> (1, expected)))
                                        / (double) parts);
                }
                out.reset();
                // (1.2.0) Google Drive answers with a web page, not the file, when too many people fetched it lately.
                if (isRar)
                {
                    juce::FileInputStream head (archive);
                    char magic[4] {};
                    if (head.read (magic, 4) != 4 || std::memcmp (magic, "Rar!", 4) != 0)
                    {
                        const auto page = archive.getSize() < 1000000 ? archive.loadFileAsString() : juce::String();
                        archive.deleteFile();
                        partial.deleteRecursively();
                        return fail (page.containsIgnoreCase ("quota") || page.containsIgnoreCase ("too many users")
                                         ? juce::String ("Google Drive, where its maker keeps it, is holding back downloads of this file: too many "
                                                         "people fetched it lately. Try again later (it can take up to a day).")
                                         : juce::String ("The download wasn't the library (its maker's link may have changed). Try again later."));
                    }
                }
                if (library.exactSize && library.bytes > 0 && got != library.bytes && url == library.url && parts == 1)
                {
                    archive.deleteFile();
                    partial.deleteRecursively();
                    return fail ("The download stopped part way (" + juce::String (got / 1000000) + " of " + juce::String (library.bytes / 1000000)
                                 + " MB). Try again.");
                }
            }

            // 2. Unpacked into "<folder>.partial", then the archive goes.
            state = State::unpacking;
            juce::String error;
            const auto& lib = library;
            const auto unpack = isRar ? extractRar : isZip ? extractZip : extractTarGz;
            const auto ok = unpack (archive, destination,
                                    [this, part, parts] (float p) { progress = ((float) part + p) / (float) parts; }, &cancelled, error,
                                    [&lib] (const juce::String& path)
                                    {
                                        // Only the library's own folder (anything else in the archive is left out).
                                        if (lib.flat)
                                            return lib.keeps (path);
                                        return path.startsWith (lib.folder + "/") && lib.keeps (path.substring (lib.folder.length() + 1));
                                    },
                                    [&lib] (const juce::String& path)
                                    {
                                        return lib.flat ? lib.folder + ".partial/" + path : lib.folder + ".partial" + path.substring (lib.folder.length());
                                    });
            archive.deleteFile();
            if (! ok)
            {
                partial.deleteRecursively();
                return fail ("Couldn't unpack it: " + error);
            }
        }
        state = State::unpacking;
        for (const auto& needed : library.alsoNeeds)
            if (! partial.getChildFile (needed).existsAsFile())
            {
                partial.deleteRecursively();
                return fail ("The download doesn't hold " + needed);
            }
        if (! partial.getChildFile (library.sfz).existsAsFile())
        {
            partial.deleteRecursively();
            return fail ("The download doesn't hold " + library.sfz);
        }
        destination.getChildFile (library.folder).deleteRecursively();   // a folder left from an earlier try
        if (! partial.moveFileTo (destination.getChildFile (library.folder)))
        {
            partial.deleteRecursively();
            return fail ("Couldn't move the library into " + destination.getFullPathName());
        }
        // 3. (0.89.1) Audio the archive altered, fetched again as stored.
        if (rawUrl.isNotEmpty())
        {
            progress = 0.0f;
            if (! fetchExact())
                return;
        }
        progress = 1.0f;
        state = State::done;
    }

    bool Download::fetchExact()
    {
        const auto folder = destination.getChildFile (library.folder);
        juce::Array<juce::File> audio;
        for (const auto& entry : juce::RangedDirectoryIterator (folder, true, "*", juce::File::findFiles))
        {
            const auto extension = entry.getFile().getFileExtension().toLowerCase();
            if (extension == ".wav" || extension == ".flac" || extension == ".ogg" || extension == ".aif" || extension == ".aiff")
                audio.add (entry.getFile());
        }
        auto checked = 0;
        for (const auto& file : audio)
        {
            if (cancelled.load() || threadShouldExit())
            {
                fail ("Cancelled");
                return false;
            }
            juce::MemoryBlock have;
            if (! file.loadFileAsData (have))
            {
                fail ("Couldn't read " + file.getFullPathName());
                return false;
            }
            // Only a file holding a CR LF pair can have been altered (a CR goes in before each lone LF).
            const auto* b = static_cast<const char*> (have.getData());
            auto altered = false;
            for (size_t i = 1; i < have.getSize() && ! altered; ++i)
                altered = b[i] == '\n' && b[i - 1] == '\r';
            if (altered)
            {
                const auto relative = file.getRelativePathFrom (folder).replaceCharacter ('\\', '/');
                juce::StringArray parts;
                for (const auto& part : juce::StringArray::fromTokens (relative, "/", {}))
                    parts.add (juce::URL::addEscapeChars (part, false));
                const auto url = rawUrl + parts.joinIntoString ("/");
                int status = 0;
                std::unique_ptr<juce::InputStream> in (juce::URL (url).createInputStream (
                    juce::URL::InputStreamOptions (juce::URL::ParameterHandling::inAddress)
                        .withConnectionTimeoutMs (20000)
                        .withStatusCode (&status)
                        .withNumRedirectsToFollow (5)));
                if (in == nullptr || (status != 0 && status != 200))
                {
                    fail ("Couldn't fetch " + relative + " from " + juce::URL (url).getDomain()
                          + (status != 0 ? " (" + juce::String (status) + ")" : juce::String()) + ". Check the internet connection and try again.");
                    return false;
                }
                juce::MemoryBlock stored;
                in->readIntoMemoryBlock (stored);
                // The check: git's change applied to what came back must give exactly the archive's copy.
                if (withCrlf (stored) != have)
                {
                    fail ("A sample didn't match its stored copy (" + relative + "). Try again.");
                    return false;
                }
                if (! file.replaceWithData (stored.getData(), stored.getSize()))
                {
                    fail ("Couldn't write " + file.getFullPathName());
                    return false;
                }
            }
            progress = (float) ++checked / (float) juce::jmax (1, audio.size());
        }
        folder.getChildFile (exactMarker).replaceWithText ("The audio here was checked against the stored copies by Paragon PR7-K.\n");
        return true;
    }

    //==========================================================================
    // SECTIONS (1.78.0)
    bool isSectionRef (const juce::String& ref)
    {
        return ref.trimStart().startsWith ("<Section");
    }

    juce::String sectionRef (const std::vector<SectionPartRef>& parts)
    {
        juce::XmlElement xml ("Section");
        for (const auto& p : parts)
        {
            auto* e = xml.createNewChildElement ("Part");
            e->setAttribute ("ref", p.ref);
            e->setAttribute ("low", p.low);
            e->setAttribute ("high", p.high);
        }
        return xml.toString (juce::XmlElement::TextFormat().singleLine().withoutHeader());
    }

    std::vector<SectionPartRef> sectionParts (const juce::String& ref)
    {
        std::vector<SectionPartRef> parts;
        if (! isSectionRef (ref))
            return parts;
        if (const auto xml = juce::XmlDocument::parse (ref))
            for (const auto* e : xml->getChildWithTagNameIterator ("Part"))
                parts.push_back ({ e->getStringAttribute ("ref"), juce::jlimit (0, 127, e->getIntAttribute ("low", 0)),
                                   juce::jlimit (0, 127, e->getIntAttribute ("high", 127)) });
        return parts;
    }
}
