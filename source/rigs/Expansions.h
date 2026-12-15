#pragma once

#include <array>

// The built-in expansions: themed sets of presets (3 leads, 3 pads, 3 basses, 3 keys, 3 arps), each in a bank of
// its own after the user's banks A-E (bank Rig::numBanks + its index here). Only factory presets live there: a
// preset the user saves is always filed in A-E. Never reorder: a preset's bank is its place in this list (the
// browser and the slot names read it; saved files never hold an expansion bank).
namespace expansions
{
    struct Expansion
    {
        const char* name;          // the bank's name, shown in the browser
        const char* code;          // two letters for the slot name ("NR01")
        const char* description;
    };

    inline constexpr std::array<Expansion, 57> list
    {{
        { "OFFWORLD", "OW",   // (1.70.0: NEON RAIN renamed, the owner's ask; was code NR)
          "Four neo-noir presets of PR7-K's own (a big polysynth brass lead, a turning drone, string-machine strings and a "
          "slow chord sequence), then the patches you starred (1.71.0: 59 of 98 kept) from Zampler's Alpha Juno, Synth "
          "Classics II and Enter The Overheim, each exactly as it was sampled, with echoes and reverb. Needs your own copies "
          "of those packs in PR7-K's Libraries folder (their own folders). MACRO 3, GRAVITY: the sound frozen into a slowly "
          "sinking haze behind you (BLACKHOLE); none at all at the left." },
        { "HELLFORGE", "HF",
          "Zampler's Viral Injection (1.13.0): 27 of its leads, pads, effects and synths, chosen by ear, each exactly as "
          "it was sampled, with echoes and reverb. Needs your own copy of Viral Injection in PR7-K's Libraries folder "
          "(silent without it). MACRO 3, DESTROY: INFERNAL's parallel distortion, none at all at its left." },
        { "STARCOURT", "SC",
          "Five '80s synth presets of PR7-K's own (a pulse lead, two polysynth pads, an FM electric piano, a rising arp), "
          "then 45 patches from Zampler's String Theory, the pads and synths you chose, each exactly as it was sampled, "
          "with echoes and reverb. Needs your own copy of String Theory in PR7-K's Libraries folder (those 45 are silent "
          "without it). MACRO 3, GLOW: AFTERGLOW's old-polysynth glow, none at all at its left." },
        { "SANDSEA", "SS",
          "Inspired by how an epic desert science-fiction film's score was made: no strings-and-brass orchestra, the "
          "human voice at its heart, real instruments pushed to their extremes (a guitar standing in for the strings, a fuzzed cello, "
          "magnet-driven bass strings, bowed metal, a giant reed) and inhuman, synthesized rhythms. Three columns: the "
          "heat, the cold, the dream. Built round POLYMETER (1.4.0) and MACRO 3, POLYMETER: the held notes struck "
          "again in 4, 3, 5 and 7 at once. Some play free sample libraries (Squidpipes, VCSL, Big Rusty Drums, the "
          "Sonatina orchestra's cello and choir). Our own sounds. Then Zampler's Oasis Of Percussion, as sampled, and (1.57.0) "
          "Viking Vocals' SAND DUNE: five held voices and nine phrase sets, made from your own copy by make_sand_dune_sfz.py "
          "(the \"Viking Sand Dune\" folder in PR7-K's Libraries folder; without it, silent)." },
        { "LIGHTCYCLE", "LC",
          "Zampler's Starwave (1.12.0): 34 of its '80s and synthwave synth patches, chosen by ear, each exactly as it was "
          "sampled, with echoes and reverb. Needs your own copy of Starwave in PR7-K's Libraries folder (silent without "
          "it). MACRO 3, DATASTREAM: every note's echo climbing in time with the song (LIGHTTRAIL)." },
        { "LAST LIGHT", "LL",
          "Inspired by the score of a film about space, time and leaving the people you love: a soft cinematic felt "
          "piano, an enormous church organ, aching strings, a ticking clock and vast cold spaces. Sad and longing. "
          "Built round BLACKHOLE (0.62.0), the last moments stretched into a haze, and MACRO 3, GRAVITY. Since 1.40.0 "
          "also Zampler's The Legend (its leads, pads and effects; its basses and keys are STOLEN SKY's) and Eternal Drones, each patch as sampled (needs your own copies in PR7-K's "
          "Libraries folder)." },
        { "HARDWIRED", "HW",
          "Late-'90s cyberpunk as its records sounded: rave breakbeat punk (sirens, hoovers, reese basses, chord "
          "stabs), big beat (acid lines, fuzz-funk basses, phased loops, dusty keys) and industrial rock (crunchy "
          "guitars, cold steel, a screaming organ, a gang of drums). Built round SCRATCH, a turntablist cutting up what "
          "you play, and FLIP, a 90s sampler flipping a beat of it: MACRO 3. Our own sounds." },
        { "DREAMSTATE", "DR",
          "Inspired by a series about the King of Dreams: his realm of sleep fallen to ruin while he was held captive, "
          "rebuilt, its runaway nightmares hunted, his strange siblings met. Slow, heavy dream music, time crawling, "
          "sparse piano and bells, nightmares beneath the surface. Built round REMNANT (0.64.0), layers of your sound "
          "beneath it, each deeper one slower, and MACRO 3, DREAM. Our own sounds." },
        { "NOWHERE", "NW",   // (NEGATIVE SPACE, "NS", until 1.66.0: the owner's re-theme)
          "Inspired by the eerie, threatening side of a long-running island-mystery TV series: something moving in the "
          "jungle at night, ritual drums getting closer, buried 1970s rooms with their hum, alarms and a record left "
          "playing, and whispers just out of reach. No strings or brass. Fragile felt pianos for the quiet griefs, cold "
          "electronics, and MACRO 3, CLOSER, bringing it all right up to you. Then Zampler's Model 1978 and Explorer, and "
          "atmospheres and drums from Revenge Of The Maya Gods and Synth Massive, as sampled (your own copies)." },
        { "TOMORROWLAND", "TL",   // (NIGHTDRIVE, "ND", until 1.61.0: the owner's re-theme)
          "Inspired by the old optimistic retro-future rides of the early '80s: a gentle glide through tomorrow, past "
          "glowing homes of the future, a city under the sea, a farm run by robots in the desert and a colony among the "
          "stars, all to warm, hopeful synths. Lush chorused polysynths, glassy keys, pulsing octave basses and soaring "
          "themes in big reverbs and echoes, the sound of a summer night at the park. Built round HAZE (0.66.0), "
          "scenes gliding past the ride car, and MACRO 3, HAZE. Our own sounds." },
        { "UNSPOKEN", "UN",
          "Inspired by the score of a 2016 film about first contact and a language that changes how you see time: "
          "human voices breathing, murmuring and stuttering in eerie layers, vast swelling drones, circular phrases "
          "that run forwards and back, cold fog, quiet awe and grief. Built round LEVIATHAN (0.68.0), a vast voice "
          "singing beneath what you play, and MACRO 3, LEVIATHAN. Our own sounds." },
        { "CYBERSHRINE", "CS",
          "Inspired by the score of a 1995 animated cyberpunk film about a mind that may be a ghost in a machine: an "
          "ancient chorus of women's voices in close, clashing harmony, a huge, slow temple drum played as a bass, deep temple bells, and "
          "a cold, rainy, reverberant machine world. Built round SPECTRE (0.67.0), a whispered ghost following your "
          "sound, and MACRO 3, SPECTRE. Our own sounds." },
        { "STOWAWAY", "SW",
          "Inspired by the score and sound of a 1979 science-fiction horror film about something hiding aboard a ship "
          "in deep space: echoing woodwinds, primitive horns, trembling string harmonics, low brass clusters, the "
          "ship's hum, hiss, chatter and alarms, and dread that never resolves. Our own sounds." },
        { "CHROMEFURY", "CF",
          "Inspired by the score of a 2015 post-apocalyptic chase film: war drums, sawing string ostinatos, brass blasts, "
          "a screaming guitar on a truck of speakers, a war-chant choir, engines, dust and fire. Three columns: the war "
          "convoy, the fortress and the wasteland. Rebuilt in 0.88.0 round REDLINE and MACRO 3, REDLINE: the sound as a "
          "revving engine in time with the song. Its guitar plays Black And Green Guitars, its drums Big Rusty Drums, "
          "its organ VCSL and its brass, choir and strings the Sonatina Symphonic Orchestra, once downloaded (free). Our "
          "own sounds." },
        { "ASCENSION", "AS",
          "Inspired by the score of a 2001 science-fiction game about an ancient ring-shaped world: a monks' chant "
          "growing into a vast, epic choir, heroic strings and brass, mystery and awe. Built on the VOICE "
          "filter for choirs that sound human. Our own sounds." },
        { "REFRACTION", "RF",
          "Inspired by the score of a 2018 science-fiction film about an expedition into a zone where everything is "
          "refracted and copied: a quiet fingerpicked string, light bending into colours, sounds that mutate and double "
          "as you hold them, and a vast, wailing alien swell. Otherworldly. Our own sounds." },
        { "PSI STORM", "PS",
          "Your own copy of Zampler's Polar Fox: the 28 patches you starred, each exactly as it was sampled, with the "
          "DELAY and REVERB on. MACRO 3 is POWER: OVERCHARGE's crystal tones and overload, none at all at the left. "
          "Needs the \"Zampler Polar Fox\" folder in PR7-K's Libraries folder." },
        { "BLOODWAVE", "BW",
          "Inspired by the soundtrack of a 2012 top-down action game set in a neon-soaked 1989 city: the dark, dirty "
          "side of the '80s, with driving distorted synths at club tempos, pumping basses, hazy, "
          "feverish detuned loops, worn tape and bit-crushed grit. Our own sounds." },
        { "DUSTFALL", "DF",
          "Inspired by the score of a 2017 science-fiction film, the sequel to a classic set thirty years on: colder, "
          "bigger and more brutal, with colossal distorted brass blasts and crushing sub drones, orange dust and grey "
          "snow over empty cities, machines at work, and, in between, fragile, lonely beauty. Our own sounds." },
        { "SUPERPOSITION", "SP",
          "Inspired by the score of a 2024 science-fiction series about a physicist thrown into other versions of his "
          "own life, searching for the way home: cold, cerebral and quietly dreadful, the same sound in many versions "
          "(copies drifting apart, notes never the same twice, patterns that never repeat), and under it the warm "
          "thread of home. Our own sounds, then Zampler's Space Trip (less its pads, which are ATOMIC AGE's) and "
          "Morphologies (needs your own copies in PR7-K's Libraries folder)." },
        { "SEVERED", "SV",
          "Inspired by a series about office workers whose work memories are split from their home lives, in three "
          "columns: the floor (bright and sterile), outside (the cold, grieving town in winter) and the founder's "
          "church (the company as a religion). Built round SORT (0.93.0) and MACRO 3 SORT: the phrase you played, "
          "re-filed in order a window later. Our own sounds." },
        { "SLINGBLADE", "SB",
          "Your own copies of Zampler's Death To The Kore and Bass Bvrst's leads: the patches you starred (1.71.0: 67 "
          "kept), each exactly as it was sampled, with the DELAY and REVERB on. MACRO 3 is WAH: a wah pedal faded in and "
          "rocked from heel to toe, none at all at the left. Needs the packs' folders in PR7-K's Libraries folder." },
        { "PARADOX", "PX",
          "Inspired by the score of a German series about four families in a small town where time runs in a loop, and "
          "past, present and future are tied together: crushing sub drones, walls of noise, bowed strings, a choir, "
          "ticking clocks and rain, rumbling underground passages, melancholy glitchy electronica. Built round ECHOES "
          "(your own playing coming back from the past) and MACRO 3, ERA: left the past (worn tape), right the future "
          "(cold and digital). Our own sounds." },
        { "MELTDOWN", "MD",
          "Inspired by the score of a 2019 series about a nuclear disaster, made almost entirely from the sounds of a "
          "power plant: pressure drones, groaning and ringing metal, pumps breathing, a counter's crackle, a lone voice "
          "rising out of the noise. Invisible danger, dread and grief. Built round CRACKLE, a counter's random clicks, "
          "and MACRO 3, DOSE: turn it up and the clicks thicken into a roar as the sound corrodes. Our own sounds." },
        { "ATOMIC AGE", "AA",
          "Inspired by the retro-futurist mid-century look of a 2024 series, played for its bright side: 1950s "
          "atomic-age optimism, space-age lounge and exotica, doo-wop \"oohs\", a B-movie sci-fi singing sine, cheerful "
          "jingles and a dusty desert-western twang. Built round NUCLEARSPRING (0.69.0), a vintage spring reverb tank, "
          "and MACRO 3, SPRING. Our own sounds, then Zampler's Tape Orchestra and the pads of its "
          "Space Trip (needs your own copies in PR7-K's Libraries folder)." },
        { "HYPERDRIVE", "HD",
          "Your own copy of Zampler's Trance Future: the 40 patches you starred, each exactly as it was sampled, with the "
          "DELAY and REVERB on. MACRO 3 is ECHOES: what you played coming back in time with the song, none at all at the "
          "left. Needs the \"Zampler Trance Future\" folder in PR7-K's Libraries folder." },
        // (1.65.0) RAPTURE in EPIC 88's place: EPIC 88's pianos went into MAESTRO.
        { "RAPTURE", "RP",
          "The end of days in three acts: the vanishing (a bell of a lead gone in an instant, a choir rising away, a "
          "sub lifted up, an empty church, a blink of sparks, a harp in an emptied room), the tribulation (a silver "
          "tongue promising peace, a bitter star, a pale horse, the news on every screen, a ticking clock, a swarm of "
          "locusts) and the return (the last trumpet, a golden city, a cornerstone, every bell ringing, a morning star, "
          "harps of gold). Built round SEVEN SEALS (1.64.0) and MACRO 3, SEALS: seven stages of the end of the world "
          "opened one at a time, rumble, darkness, quake, trumpets, choir, storm and judgment. Our own sounds. Then "
          "Zampler's Dark Orchestra and Hybrid Orchestra, as sampled (your own copies)." },
        { "PANGEA", "PA",   // (1.65.0) MAESTRO renamed, with EPIC 88's pianos and the harps
          "A lost world of giants, scored as a heroic adventure with its moments of quiet wonder (the owner's theme). The "
          "big scenes: heroic horns, soaring violins, a lone trumpet, trembling strings, a vast choir, brass hits, driving "
          "cello ostinatos, timpani, celesta and ticking strings, the mod wheel the dynamics on every one, MACRO 3 LEGION "
          "(from one player to a full section); each plays the Sonatina Symphonic Orchestra once it's downloaded (free) "
          "and PR7-K's own orchestra until then. Then Zampler's Trap Orchestra, as sampled. The quiet wonder: pianos "
          "(thirteen cinematic pianos on the Salamander Grand, 17 from Zampler's Patched Grand, the seven Salamander "
          "pianos that were bank A's) and harps (Zampler's Grand Concert Harp: its eleven instruments as sampled, then "
          "six of our own made from them), MACRO 3 BLOOM. Our own sounds." },
        { "HEXTECH", "HX",
          "The city of inventors above and the chemical city below, rebuilt in 1.23.0 on the owner's own copy of "
          "Zampler's Trickster: seven of the old bank's presets (the gilded fanfare, the punk fuse lead, the toxic fog, "
          "the glowing choir, the salon harpsichord, the heartbroken piano, the gear pluck), then 43 Trickster patches as "
          "they were sampled: toy pianos and pocket keyboards, music boxes, brass and strings, choirs, and a wall of "
          "heavy basses. MACRO 3, OVERCHARGE: unstable magic, charging the sound then breaking it apart (none at all at "
          "the left). The Trickster presets need its folder in PR7-K's Libraries; the kept orchestral ones play the "
          "Sonatina Symphonic Orchestra once downloaded (free)." },
        { "STOLEN SKY", "SK",
          "Inspired by a series about a hidden town built inside a mountain after the world ended, a perfect suburb under "
          "a false sky: sweet whistles, warm pads, clean basses and a gentle piano for the town; concrete drones, "
          "machine basses, cold arps and steel drips for the truth underneath; grieving strings, a lonely lead, urgent "
          "arps and cold, emotional pianos for the end of the world. Built round AFTERMATH (0.79.0) and MACRO 3, "
          "AFTERMATH: from under the open sky into a sealed concrete bunker. Its pianos play the Salamander Grand, and its "
          "strings, solo violin, flute and low strings the Sonatina Symphonic Orchestra, once downloaded (free). Our own "
          "sounds, then Zampler's Solar Eclipse and the basses and keys of its The Legend (needs your own copies in "
          "PR7-K's Libraries folder)." },
        { "DROWNED DECO", "DD",
          "A city built under the sea in the 1940s, sunk: rebuilt in 1.24.0 as five of its own presets (the chandelier "
          "strings, the flooding halls, the abyssal choir, the trench drone, the sonar sweep) and then 21 basses from the "
          "owner's own copy of Zampler's Neurobass, as they were sampled (needs its folder in PR7-K's Libraries). MACRO "
          "3, SUBMERGE: the sound sinking under water (none at all at the left). The strings and choir play the Sonatina "
          "Symphonic Orchestra once downloaded (free)." },
        { "NEW EDEN", "NE",
          "Inspired by a series about a near-future theocracy that took power by force: the church (a cantor, a "
          "sanctuary organ, pedal bourdon, chapel bells, psalm chimes, handbells), the regime (command brass, a state "
          "anthem, iron boots marching, a tolling bell, a snare roll, a drill snare) and the women who keep their own "
          "voice (a lone hymn, glass prayer, an undertone, a hidden piano, hidden letters, a thread of harp). Built round "
          "LOCKSTEP (0.81.0) and MACRO 3, LOCKSTEP: the sound drilled into a march. Its organ, bells, chimes, glockenspiel and "
          "snare play the Versilian Community Sample Library, its snare roll Sam's Sonor, its brass, choir, strings and "
          "harp the Sonatina Symphonic Orchestra and its piano the Salamander Grand, once downloaded (free). Our own "
          "sounds." },
        { "GUNSLINGER", "GS",
          "Inspired by the spaghetti-western sound: a lonesome whistle, a high-noon trumpet, a harmonica, the plain at "
          "dusk, men chanting, heat shimmer, an upright bass, a baritone twang, a galloping bass, a saloon piano, mission "
          "bells, a jaw harp, hoofbeats, a banjo roll, twang guitars, an archtop and spurs. Built round CANYON (0.84.0) "
          "and MACRO 3, CANYON: the sound's echoes off rock walls, the far wall replying in time with the song. Its "
          "guitars play Black And Green Guitars and Shinyguitar, its bass Meatbass, its banjos the Kay 5-String Banjo "
          "and ganjo, its harmonica, bells and woodblocks the Versilian Community Sample Library, its trumpet, strings "
          "and choir the Sonatina Symphonic Orchestra and its piano the Salamander Grand, once downloaded (free). Our "
          "own sounds and phrases." },
        { "WETWARE", "WW",   // (MACHINE SUPREMACY, "MS", until 1.59.0: the owner's rename)
          "Inspired by the sound of a neon megacity's future: a street lead's sneer, a cold corporate sync lead, a signal "
          "breaking up in the wires; smog, penthouse glass and a corrupted choir; a pumping club bass, a smooth reese and "
          "an FM growl; a punk guitar, glass-elevator keys and dead-pixel keys; a street beat, a boardroom sequence and a "
          "packet storm. Three columns: the street, the towers and the net. Built round JACK-IN (0.85.0) and MACRO 3, "
          "JACK-IN: something breaks into the sound and takes the phrase over, slice by slice in time with the song. Its "
          "guitar plays Black And Green Guitars, its beat Big Rusty Drums and its choir the Sonatina Symphonic "
          "Orchestra, once downloaded (free). Our own sounds and phrases." },
        { "LAST DAY", "LD",
          "Seven 1970s science-fiction synth presets of PR7-K's own (a golden gliding lead, a sync scream, a sunrise pad, a "
          "sequencer bass, a pedal drone, sample-and-hold bleeps and a Berlin-school run), then 27 patches from Zampler's "
          "Castor, the ones you chose, each exactly as it was sampled, with echoes and reverb. Needs your own copy of "
          "Castor in PR7-K's Libraries folder (those 27 are silent without it). MACRO 3, SWEEP: a huge resonant analogue "
          "sweep locked to the song, none at all at its left." },
        { "PLAYGROUND", "PG",
          "Inspired by a survival drama played as children's games: a child's recorder, a cold masked trumpet and a "
          "lonely harmonica; a pastel toy organ, sterile dormitory rows and a warm night market; an oompah toy tuba, a "
          "guards' march and a debt collector's sub; a music box, a salon waltz on harpsichord and a pawn-shop piano; a "
          "clapping game, marching numbers and a countdown clock. Sweet sing-song tunes with dread underneath. Three "
          "columns: the playground, the masked staff and the debt outside. Built round FREEZE TAG (0.89.0) and MACRO 3, "
          "FREEZE TAG: in time with the song the sound plays, then freezes, a trembling ghost of the moment holding the "
          "silence. Its recorders, glockenspiel, xylophone, claps and harmonica play VCSL, its trumpet, harpsichord and "
          "strings the Sonatina Symphonic Orchestra and its piano the Salamander Grand, once downloaded (free). Our own "
          "sounds." },
        { "FINAL DIVIDE", "FD",
          "Inspired by a story of a plague and the survivors who split into two camps: a lonely tone on a dying radio, a "
          "porch slide guitar and a smoky desert-lounge reed; wind in an empty city, a gospel choir and a neon mirage; a "
          "respirator's drone, a walking church bass and a velvet menace; hospital intercom bells, a revival organ and "
          "casino electric piano; a fever's clock, a hand-clap revival and a slot machine; a broken radio, a front-porch "
          "banjo and a rattlesnake. Three columns: the plague, the free side and the dark side. Built round CROSSROADS "
          "(0.90.0) and MACRO 3, CROSSROADS: the sound pulled between light and dark in time with the song, the dark "
          "side pulling every note down the scale, in key. Its guitar, choir, bass, claps and banjo play Shinyguitar, the "
          "Sonatina Symphonic Orchestra, Meatbass, VCSL and the Kay banjo once downloaded (free). Our own sounds." },
        { "DARK DESCENT", "DK",
          "Inspired by a story of the last people living in a buried tower a hundred levels deep: a pressure valve's "
          "screaming sync lead, a whistle up the stairwell and a voice on a suit's helmet radio; the generator hall, the "
          "people of the levels singing and the grey horizon outside; a piston bass, a bass walking down the levels and "
          "an airlock sealing; foundry bells, a worn piano on a landing and the great wall screen; an assembly line, "
          "footsteps down the spiral stairs and a suit's telemetry; a bolt driver, mended strings and frost on the "
          "glass. Three columns: the machine depths, the stairs and the outside. Built round GEARWORKS (0.91.0) and "
          "MACRO 3, GEARWORKS: the sound caught in the machinery, two gears in time with the song cutting it, ringing it "
          "as metal, steam and clanks on every tooth. Its choir, bass, bells, piano and guitar play the Sonatina "
          "Symphonic Orchestra, Meatbass, VCSL, the Salamander Grand and Black And Green Guitars once downloaded (free). "
          "Our own sounds." },
        { "HIGHNOON", "HN",
          "Inspired by a story of a frontier theme park run by machines and the hosts who wake inside it: a fiddle at "
          "the saloon door, the pure voice of the machine and a lonely cello slipping out of tune; dawn over the town, "
          "a choir that's human but not quite and a memory on warped tape; the saloon's upright, a servo bass and the "
          "ground giving way; the saloon's player piano, calibration bells and a piano coming apart; a galloping banjo, "
          "a body being made and a loop breaking; a dusty guitar, a wind-up music box and a string giving out. Three "
          "columns: the park, under the park and waking up. Built round RAGTIME (0.92.0) and MACRO 3, RAGTIME: the "
          "park's player piano striking every note you hold on a roll in time with the song, stride bass and all. Its "
          "fiddle, cello, strings, choir, bass, pianos, banjo, guitar and music box play the Sonatina Symphonic "
          "Orchestra, Meatbass, the Salamander Grand, the Kay banjo, Shinyguitar and VCSL once downloaded (free). Our "
          "own sounds." },
        { "ORIGIN", "OG",   // (1.60.0: bank A's presets and OFFWORLD's combined into it; OFFWORLD's place removed)
          "Where PR7-K started, all in one bank (1.60.0). First ORIGIN's own 18: plain waves, one idea each, in the "
          "spirit of Supersaw Lead and Unison Strings (MACRO 3, WIDTH: the unison opened up). Then OFFWORLD's 18, our "
          "emulation of a famous 1970s two-line polysynth: two complete lines of synthesis in every voice, each through "
          "its own resonant high-pass and low-pass, line II detuned against line I (MACRO 3, LINES: line II detuned "
          "further and brought up). Then the plugin's first sounds, bank A's until 1.60.0: Init, the starting points, "
          "the wavetable, FM, drawn and formant showcases, the effects demos and the twelve ORBIT presets (each keeps "
          "its own macros). Last, the basses and keys of Zampler's Enter The Overheim, as they were sampled (needs your "
          "own copy in PR7-K's Libraries folder; its leads, pads and effects are OFFWORLD's (was NEON RAIN)). Our own sounds; no "
          "product named." },
        { "STEEL TITANS", "ST",
          "Giant machines and the drop: dubstep and festival anthems in one bank. The heroes: a huge supersaw anthem "
          "lead, chords pumping on every beat, a bright house piano and chopped vocals. The villains: a screeching FM "
          "lead, a talking growl bass, distorted brass stabs and stuttering arps. The machines: a servo's whine, a "
          "reese that drops a gear on every note, ring-modulated sparks, cockpit bleeps and lasers. MACRO 3, WOBBLE: "
          "the dubstep wobble locked to your song, changing speed beat by beat, from a gentle pulse to talking filth. "
          "Our own sounds; no film, artist or song named." },
        { "WICKED GAME", "WG",
          "Trapped in a glade inside a giant maze whose walls move every night, the run through it, and the cold "
          "laboratory behind it all. The camp: a lonely flute, warm strings by the fire, a drum and a bass struck on the "
          "earth, a felt piano, a woody ostinato, a plucked rope. The maze: a driving lead, grinding stone walls, a "
          "reese like machinery, a ticking clock, the chase's string ostinato, a trap snapping shut. The lab: a clinical "
          "tone, a glass room, a cold pulse, glassy keys, data trickling, a needle. MACRO 3, RUNNER: every note you hold "
          "struck again in time with your song, each fifth of the knob the next speed: quarters, eighths, sixteenths, "
          "32nds, 64ths. Our own sounds; no film, book or music named." },
        { "RONIN", "RN",
          "Feudal Japan: the court, the battlefield, and the foreign ship wrecked on its coast. The court: a bamboo flute, "
          "the mouth organ's breathing clusters, a temple drone over a gong, the koto plain and as a running pattern, a soft "
          "falling touch. The battlefield: a shamisen struck hard, horns in the smoke, a great drum tuned as a bass, a koto "
          "driven for war, the taiko ensemble, an archer's bow. The foreign ship: a viol, plainchant, the hull groaning, a "
          "harpsichord brought ashore for mass, the rigging, the ship's bell. MACRO 3, PRESS: a koto player's left hand, "
          "every note pressed up the old scale after it's struck, in time with your song. The koto presets play a real koto "
          "when it's downloaded (free, from its maker's own link). Our own sounds; no series, character or music named." },
        { "NIGHT REIGN", "NG",
          "A vampire's castle played as symphonic metal, a huge gothic choir at its heart. The cathedral: a soprano's aria, "
          "the great choir, the deepest basses, the organ at midnight mass, the choir's ostinato, the bell tower. The "
          "ballroom: the count's violin, velvet strings, galloping cellos, a harpsichord duel, a masked pizzicato, a "
          "neoclassical sweep. The crypt: a shredding lead guitar, a requiem, the guitar's gallop, a coffin organ, a blast "
          "beat, a raven's harp. MACRO 3, ORNAMENT: a baroque player's trills, mordents and turns on what you play, in D "
          "harmonic minor and in time with your song. The choirs play real singers when they're downloaded (free). Our own "
          "sounds; no film, game, band or song named." },
        { "SUNTHRONE", "SU",
          "An Afrofuturist kingdom hidden from the world, its court, its glowing city and its night ceremonies. The "
          "kingdom: a griot's sung story, the throne room's horns and strings, a bass like the court drum, the kora, the "
          "balafon. The technology: a synced lead like a spear of light, a glowing wavetable haze, a trap 808, electric "
          "keys, a maglev sequence, a thumb piano made of circuits. The ritual: a wooden flute, the savanna at night, a "
          "heartbeat, deep bells, the fire circle's chant and hand drum, a warm thumb piano. MACRO 3, TALKBACK: a talking "
          "drum answering each phrase you play on the next bar line, following its rise and fall. Our own sounds; no film, "
          "character, place or music named." },
        { "GAME OVER", "GO",
          "A pixel world where 8-bit chiptune crashes into garage rock. The console: a thin square hero's theme, a quiet "
          "save room, the triangle bass, a square organ, a run across the overworld, a coin. The garage: a fuzz guitar "
          "hook, a wall of amp hum, a fuzz bass played with a pick, an electric piano through a practice amp, power-chord "
          "chugs, a muted strum. The boss fight, both at once: a power-up lead, a hazy level map, the boss's bass, bells "
          "over squares, a rival's race, an extra life. MACRO 3, CARTRIDGE: the synth forced through an old game "
          "console's sound chip a limit at a time, up to chords played as buzzing 60 Hz arpeggios and a glitching "
          "cartridge. Our own sounds; no game, film, character or music named." },
        { "SANCTUM", "SN",
          "36 patches from Zampler's Aenigma, the ones you chose: Gregorian chant and monks, mixed choirs, sacred pads, "
          "dark atmospheres, basses and bells, each exactly as it was sampled, with echoes and reverb. Needs your own copy "
          "of Aenigma in PR7-K's Libraries folder (silent without it). MACRO 3, SPECTRE: a whispered ghost following the "
          "sound, none at all at its left." },
        { "MACHINE SUPREMACY", "MS",   // (CYBERDYNE, "CY", until 1.59.0: the owner's rename)
          "Inspired by a story of a machine sent back in time to hunt one woman, the war it came from and the people who "
          "fight it: a hard-synced lead with a servo's settle, one lonely melody left in the ruins and a driving chase "
          "lead; a field of chrome machines at dawn, a lullaby in a bunker and the night the sky caught fire; a hydraulic "
          "press, the bombardment overhead and a freeway sequencer bass; a steel-framed piano, an electric piano by the "
          "fire and a motel bar's organ; a red eye scanning, a dying radio and the chase through the city; a twitching "
          "servo, a string by the fire and flying shrapnel. Three columns: the machines, the resistance and the chase. "
          "Built round RELENTLESS (1.42.0) and MACRO 3, RELENTLESS: the notes you hold struck again in a limping march "
          "locked to the bar, coming in by thirds. Our own sounds. Then Zampler's Brute Matrix, as sampled (your own copy)." },
        { "PRIME TIME", "PT",
          "Inspired by a televised manhunt played as a game show: the studio (a fanfare of brass, the glitter of the "
          "set, a showtime bass, the game show's organ, applause in sequence, a stinger), the arena (a buzzsaw lead, "
          "smoke and searchlights, a chainsaw bass, keys crackling with voltage, the hunt's sequence, a flare) and the "
          "runner (a lone melody, a haze in exile, a fugitive's bass, a last-chance piano, an escape, a heartbeat). "
          "Built round CLOSING IN (1.51.0) and MACRO 3, CLOSING IN: a hunter's copy of what you play creeps nearer bar "
          "by bar, louder, closer and darker, then strikes on the bar line. Our own sounds. Then Zampler's Fat Fatty, "
          "as sampled (your own copy)." },
        { "MIDNIGHT SUN", "MN",
          "A dark late-'90s club night in the rain, with something dangerous in the crowd: the club (an acid line through "
          "the strobes, rain on the skylights, a warehouse bass, a minor chord stab, rave sixteenths, a laser), the "
          "coven (a velvet lead, a blood-red choir, a silk sub, a cold organ, moonlight bells, a wine glass flicked) and "
          "the lycans (a howl, the subway tunnels, a feral bass, a battered electric piano, the chase, claws on steel). "
          "Built round BLOODRUSH (1.56.0) and MACRO 3, BLOODRUSH: the notes you hold struck again in swung house and "
          "rave rhythms, the offbeats first, then the groove, then rolling sixteenths. Our own sounds. Then Zampler's "
          "Deluxe Houze Junkie and Deephouse Factory, as sampled (your own copies)." },
        { "BALANCE", "BL",
          "Cold, certain and unfeeling, the sound of a titan who means to balance everything by ending half of it: the "
          "plan (a glassy FM lead, frozen wavetable sums, a pure sine sub, a glass machine, a ticking count, a shard), the "
          "titan (a hard square gliding slowly, a barren metal throne, a stone-heavy bass, a black organ, footsteps "
          "coming nearer, struck iron) and the aftermath (a last thin signal, a hollow world, an empty orbit, worn keys, "
          "a heartbeat slowing, ash). Then three risers and three downshifters, all from the synth. Built round DUST "
          "(1.63.0) and MACRO 3, DUST: a share of the notes you play crumble away on the song's grid lines, half of them "
          "at full. Our own sounds. Then Zampler's The Icon and Maxifreak, as sampled (your own copies)." },
        { "ARCHETYPE", "AR",
          "A superhero city at night, played as techno and acid: the heroes (an energy blast, a force field, a punch "
          "that cracks pavement, the hero's stab, super speed, lightning), the villains (mind control, a dark portal, an "
          "acid henchman, a lair's organ, a doom machine, an ice blast) and the city (a flight over the rooftops, the "
          "skyline on patrol, the street, a signal tower, the night watch, a teleport). Built round SIDEKICK (1.67.0) and "
          "MACRO 3, SIDEKICK: a partner's acid line in sixteenths on the notes you hold, in time with the song. Our own "
          "sounds. Then Zampler's Analog Pressure and Ana Logue, as sampled (your own copies)." },
        { "LOST WORLD", "LW",
          "A 1930s expedition to an uncharted island: the voyage (a fog horn on the swell, a steamer's engine, the "
          "radio's Morse, the cabin's upright), the island (a bone flute, the jungle canopy, the great wall, temple "
          "marimbas, the ritual fire) and the beast (its roar, the mountain of skulls, giant footfalls, the theatre organ "
          "on opening night in the city, the chase, the chains snapping). Built round WAR DRUMS (1.71.0) and MACRO 3, WAR "
          "DRUMS: a ritual drum circle under what you play, coming nearer through the jungle, in time with the song. Our "
          "own sounds. Then Zampler's Revenge Of The Maya Gods and the Ethnic Pads you chose, as sampled (your own copies). "
          "(1.72.0) The 65 you starred of 89." },
        { "SEVEN KINGDOMS", "KG",
          "Westeros and Essos, place by place, each of our presets one corner of the known world: the North (the Night's "
          "Watch horn on the Wall, the frozen lands beyond it, Winterfell's crypts, the Eyrie's bells, the Iron Fleet's "
          "oars, a dulcimer on the Trident), the South (Lannister gold, Dorne's Water Gardens, smouldering Dragonstone, "
          "the Red Keep's court, Storm's End, Highgarden's harp) and Essos (a duduk over Meereen, the Doom of Valyria, the "
          "Dothraki Sea, a santur in Volantis, a koto on the Jade Sea, a Braavosi water dancer). Built round ICE AND FIRE "
          "(1.73.0) and MACRO 3, ICE AND FIRE: each preset takes its place's side, the North's sounds freezing and "
          "cracking, the dragons' lands warming, burning and roaring. Our own sounds. Then Zampler's Traveller and Ethnic "
          "Symphony, as sampled (your own copies), each named for the place its sound is closest to." },
        { "OASIS", "OA",
          "Ready Player One's two worlds and the hunt between them: the Stacks (a lonely, gritty lead from a trailer "
          "tower, dirty smog, a junkyard bass, a hideout's cheap keyboard, a power rig's buzzing arp, a scrap-metal "
          "tick), the OASIS (Parzival's anthem supersaw, Planet Incipio's glittering pad, the Distracted Globe's pumping "
          "club bass, Halliday's arcade bells, a zero-gravity trance arp, the copper key's festival pluck) and the Hunt "
          "(a DeLorean racing lead, Castle Anorak's dark build, IOI's marching Sixers, the Orb of Osuvox, a race run "
          "backwards, the crystal key). Built round ZERO G (1.74.0) and MACRO 3, ZERO G: the sound floats at the end of "
          "every cycle and lands on the bar line with a boom and a pump. Our own sounds. Then Zampler's Peaktime and "
          "Melodic, as sampled (your own copies)." },
        { "AERIUM", "AE",
          "Altered Carbon's world of minds stored on stacks and moved between bodies: Bay City's streets (an Envoy's "
          "hunting lead, rain-dark air, a snarling neurachem bass, the Raven's old piano, a street chase, a sleeve's "
          "snap), the Meths' towers above the clouds (cold regal brass, weightless glass, a smooth expensive sub, a "
          "decadent electric piano, air-car pulses, a champagne glass) and the stack itself (the hotel AI's singing "
          "voice, a mind needlecast across space, real death's drop, glitching interrogation keys, a stream of code, a "
          "stack clicking home). Built round RESLEEVE (1.75.0) and MACRO 3, RESLEEVE: at each turn the same notes jump "
          "into a new body. Our own sounds. Then the owner's picks of Zampler's Liquid DnB, Colours and Synth Massive, "
          "as sampled (your own copies)." },
        { "ORCHESTRA", "OR",
          "The orchestra: whole sections and solo instruments from open sample libraries (VSCO 2 Community Edition, the "
          "Sonatina Symphonic Orchestra, Virtual Playing Orchestra 3, which PR7-K offers to download, and your own copy of "
          "Decent Samples' Pyle violin), each instrument on its own stretch of the keyboard with its articulations on "
          "shared switch keys. PR7-O, the family's orchestra instrument, folded into PR7-K (1.78.0). MACRO 3, LEGION: "
          "more players join the section." },

    }};
}
