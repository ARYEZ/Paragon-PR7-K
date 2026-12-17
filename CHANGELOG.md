## 1.81.0

The approximate pass: lighter, with maths a hair different (your yes). Each change was measured against 1.80.0's renders: how loud the difference is compared to the sound, the overall level, and the level in each third-of-an-octave band.

- **WAR DRUMS: 57% lighter** (instruction count, the drums' own work on a held chord with the circle at full).
  - Each drum's decays are now a number multiplied by a fixed factor every sample, worked out when the drum is struck, instead of an `exp` of its age every sample.
  - Its sines come from a short polynomial (within about 1e-11) instead of the library's `sin`.
  - Measured: the difference is 148 dB under the sound, far below anything audible, and the level and spectrum are unchanged.
- **AEON: 14% lighter.**
  - Its four clip stages use the table version of their curve that the drives have used since 1.21.0 (within 2.2e-10).
  - Its diode limiter's solve stops once a step moves under a nanovolt (most samples settle in one or two of its four steps), and reuses the last step's `exp` instead of computing a fifth.
  - Measured: the level is within 0.002 dB and no third-of-an-octave band moves more than 0.64 dB on a loud saw chord.
  - Sample by sample the output differs more (16 dB under the sound). That's AEON's own sensitivity on loud bright input: the clip table alone, a change of 2e-10, gives exactly the same figures. It's the same sound with its fine detail landing slightly differently, as HALO already does.
- **Tried and left as it was:** stopping HALO's solve at 1 mV instead of 0.1 mV saved only 6%, not worth even a quarter-dB band change. The other drives' solves already take about two steps a sample, and most of their work is the circuit maths that makes their sound, so there was nothing worth taking there without changing them audibly.

## 1.80.0

An optimization pass: lighter on the CPU, the sound exactly the same.

- **The pitch shifter is about 40% lighter.** Nine effects use it to move the sound up or down an octave: RESLEEVE, ZERO G, ICE AND FIRE, SEVEN SEALS, CROSSROADS, REDLINE, OVERCHARGE, COLOSSUS and LIGHTTRAIL. Each time its read head jumps, it searches about 600 places for the one where the waveform lines up. It now copies the samples it compares into a straight line first and scores sixteen places at once in the processor's wide registers. Every score is the same number as before, so it picks the same place.
- **Measured by instruction count** (callgrind, a held chord with the effect on): RESLEEVE 25% lighter, ICE AND FIRE (fire) 18%, ZERO G 17%, SEVEN SEALS 14%.
- **Smaller savings:**
  - ICE AND FIRE works out FIRE's drive scale once per sample instead of once per side.
  - ICE AND FIRE and SEVEN SEALS work the scale out again only when the drive moves.
  - SCRATCH works out the logarithms of its fixed speeds once, not four times a sample.
- **Checked:** 75 renders compared byte for byte against 1.79.0's, all identical. They cover every heavy effect, every signature effect added since 1.21.0, the sends, a sampled bank and three factory presets.
- **Not done, because it would change the sound slightly:** WAR DRUMS' drum voices, AEON, and the circuit drives (HALO, CHIMERA, COSMONAUT, ABYSS, RABID) spend their time in maths-library calls (`sin`, `exp`, `pow`). Faster approximations would make them lighter, but the output would differ by tiny amounts.

## 1.79.0

### Twelve near-identical presets removed

Your word, from the fresh sound-alike audit of 1.78.0 (5,154 presets measured, no identical copies left): of each near-identical pair, the second goes onto the rejected list, so it won't come back.

- **Second takes in the same bank:** Rusted Hub Pad (DARK DESCENT), Polecat Haze (CHROMEFURY), Eagan Heresy Keys (SEVERED), Sonic Spear Static Wide (SUNTHRONE), and the plain JP-8000 Supersaw Lead (ORIGIN). You kept Mastered JP Supersaw, with its mastering rack, in its place.
- **Basses:** PPG Bit Step Bass and 808 Sine Sub (ORIGIN), Cohen's Piano Bass and Fleet Hall Jazz Bass (DROWNED DECO), Beast From The Sea (RAPTURE).
- **Across banks:** Home Video Of Before (STOLEN SKY) and Finale Of Tomorrow (TOMORROWLAND).
- Their banks are renumbered with no gaps; every preset keeps its themed name. A favourite or project that used one of these won't find it.

### Protected banks

Your rule: ORIGIN, PANGEA, SLINGBLADE, HEXTECH, OFFWORLD, ARCHETYPE, SANCTUM, BALANCE, SEVEN KINGDOMS and DROWNED DECO lose no preset unless you name the bank and the presets, and confirm when asked. It's written in the project notes, and a test now holds every protected bank's presets by name: a change that removes or moves one fails and can't be released. Renames, level changes, fixes and new presets are still fine.

## 1.78.0

### RAPTURE becomes the evil orchestra; Hybrid Orchestra goes to PANGEA

Your word: one bank for the "evil" orchestra, and the blockbuster-trailer orchestra with the heroic one.

- **RAPTURE: 128 presets** (was 91). Zampler's Fractured Symphony (74, NIGHT REIGN's until now) joins Dark Orchestra
  beside RAPTURE's own 18, each with MACRO 3 SEVEN SEALS at 0 and a new end-times name.
- **PANGEA: 177 presets** (was 140). Zampler's Hybrid Orchestra (37, RAPTURE's until now) comes after the jungle pads,
  each with MACRO 3 LEGION at 0 and a new Jurassic Park name.
- **NIGHT REIGN: 18 presets**, its own (the gothic choir, strings and harpsichord), MACRO 3 ORNAMENT.
- The moved presets still sound as sampled at MACRO 3's left; favourites and projects find them by their built-in names.

### PANGEA keeps only the orchestra

Your word: PANGEA's 58 non-orchestral presets go where they fit. PANGEA is now **119 presets**: our own 18, Trap
Orchestra's orchestral side, the harps and Hybrid Orchestra.

- **LAST LIGHT (104):** EPIC 88's 13 cinematic pianos (Lone Melody, Epic Grand, Reverse Swell...), their Salamander
  versions too, MACRO 3 GRAVITY in place of BLOOM.
- **ORIGIN (128):** bank A's six Salamander pianos, back with bank A's other sounds at the end of the bank.
- **SEVERED (92):** Patched Grand's nine prepared and odd pianos, MACRO 3 SORT.
- **LOST WORLD (78):** the four jungle pads, and Trap Orchestra's roars, hits, FX and congas, MACRO 3 WAR DRUMS.
- **SUNTHRONE (149):** Trap Orchestra's electronic basses, keys and a lead, beside its trap side, MACRO 3 TALKBACK.
- **RAPTURE (130):** Trap Orchestra's two apocalyptic leads, MACRO 3 SEVEN SEALS.
- Each takes a themed name for its new bank. At MACRO 3's left each sounds as it did.

### RAPTURE keeps the dark orchestra; world instruments gathered in SEVEN KINGDOMS

Your word: RAPTURE's 29 non-orchestral presets moved where they fit, and the world instruments that didn't quite fit
their banks went to SEVEN KINGDOMS.

- **RAPTURE: 101 presets**: our own 18 and the dark, fractured orchestra.
- **SEVEN KINGDOMS: 92 presets** (was 68):
  - RAPTURE's 12 world instruments: sarangi, sitars, sarods, a lute, chimes, a flute, a koto, a shamisen, the sitar
    crash.
  - 12 scattered ones: LIGHTCYCLE's Digital Koto, NEW EDEN's Gamelan Prism, WETWARE's Djembe and Electric Tabla,
    HIGHNOON's Synth Bagpipe, STEEL TITANS' Da Gong and Koto Strings, and WICKED GAME's Koto Hammer, Floating Dulcimer,
    Gongbass, Marimbass and Bellsngongs.
  - All 24 burn under ICE AND FIRE.
- **Other moves from RAPTURE:**
  - NOWHERE gets two dark pianos.
  - GUNSLINGER gets the twelve-string.
  - PLAYGROUND gets the music box.
  - DUSTFALL gets 13 synth chords, keys and hits.
- Each takes its new bank's MACRO 3 (at 0) and a themed name.

## 1.77.0

### ORCHESTRA: PR7-O in PR7-K

Your ask: PR7-O, the family's orchestra instrument, folded into PR7-K so there's one instrument, and every orchestral instrument in one bank. This is the first step.

- **ORCHESTRA** (OR01-OR25), a new expansion: PR7-O's presets. Whole string, brass and woodwind sections, choirs, timpani and harp from **VSCO 2 Community Edition**, the **Sonatina Symphonic Orchestra** and **Virtual Playing Orchestra 3**, and your own copy of Decent Samples' **Pyle violin**.
- **Sections:** each instrument on its own stretch of the keyboard (basses at the bottom, up to the violins), as in PR7-O. Their playing styles (sustain, non-vibrato, tremolo, spiccato, staccato, pizzicato) are on shared switch keys over the section's top note; an instrument without a style is silent under it. The SFZ menu lists them.
- **GET VSCO ORCHESTRA and GET VIRTUAL ORCHESTRA:** PR7-K offers to download them the first time an ORCHESTRA preset needs them, as it does the Sonatina orchestra. The Pyle violin isn't shared by its maker: put its "Lewis E Pyle Violin (Lite) [SFZ]" folder in the Libraries folder.
- **For now:** PR7-O's stage rooms are the REVERB (studio, scoring stage, concert hall, cathedral); its octave doubling a second oscillator an octave down; its ENSEMBLE players MACRO 3 **LEGION** (more players join the section). PR7-O's own STAGE, ENSEMBLE and LEGATO come next, then its Decent Sampler presets and STRUM.
- **MACROS:** HALL (a bigger room), SPACE (more of the room), LEGION.
- Levels set from renders of the three libraries; I haven't heard them.

### Fixed: an instrument file that changes DEFAULT_PATH between its styles

PR7-K kept only a file's last DEFAULT_PATH (the folder its samples are in). VSCO 2's keyswitch files put each playing style's samples in a folder of its own, so every sample was looked for in the last style's folder and only pizzicato played. Each part of a file now uses the folder set above it. No other library PR7-K plays does this, so no other preset changes.

### 38 near-identical presets removed (your picks from the audit)

- **DARK DESCENT:** the 29 dry ("raw") takes of Dark Modular's patches. Their FX takes stay, now shown without "FX" in their names (Judicial Enforcer, Founders' Organ, Martha's Lullaby...).
- **MACHINE SUPREMACY:** Ashes Of Angels, Playground Dream, Orbital Satellite and Resistance Fanfare (each the same sound as a lead beside it).
- **Four plain tones close to many presets:** Referee's Whistle (PRIME TIME), Secret Project Keys (PSI STORM), Calm Before Retirement (OFFWORLD), UAC Protocol 880088 (HELLFORGE).
- **The One Bass** (HARDWIRED): the same sound as HELLFORGE's Wraith Magic Bass, which stays.

All are on the rejected list; the banks are renumbered.

### 61 identical copies removed

The new sound-alike audit played every expansion preset on the same test notes and found 61 pairs that measure
exactly the same: one recording that Zampler filed in two packs, so two banks played it under different names. Of
each pair the copy in the larger bank was taken out (onto the rejected list, so it won't come back) and the smaller
bank keeps it: ARCHETYPE 16, PRIME TIME 17, UNSPOKEN 11, HARDWIRED 7, HYPERDRIVE 2, and one each from STARCOURT,
LIGHTCYCLE, ORIGIN, GAME OVER, PSI STORM, MIDNIGHT SUN, ATOMIC AGE and SANDSEA. Those banks are renumbered without
gaps; a favourite or project that used a removed copy won't find it (the other copy plays the same sound).

### BALANCE: your 71 starred presets

BALANCE keeps the 71 presets you starred (BL01-BL71, renumbered without gaps): six of our own synth presets (Fury's
Pager, Fourteen Million Futures, Ruins Of Titan, Grateful Universe, Thanos's Farm, Don't Feel So Good), the three
risers, 27 from The Icon and 35 from Maxifreak. The other 71, the three downshifters among them, are on the rejected
list so they won't come back. A favourite or project that used one of them won't find it.

## 1.76.0

### DROWNED DECO: nine atmospheres of our own (DD94-DD102)

Your ask ("10 atmosphere presets for drowned deco"; nine kept after hearing them, Dying Neon dropped). Synthesized,
no library needed, each built a different way, to hold for 10-30 seconds rather than play:

- **Ballroom Through The Walls:** a 1940s swing chord muffled behind steel, pulsing on a slow triplet bounce, the
  tape wowing (AFTERGLOW).
- **Hull Groan:** low FM metal at a struck plate's ratio, its pitch dragged slowly round, rivets ticking (CRACKLE).
- **Crushing Depth:** a sub and a dark rumble swelling and falling like a slow breath.
- **Leviathan Call:** a hollow, sung moan gliding up and back down on a looping pitch envelope, a deeper voice
  under it (LEVIATHAN).
- **Splicer Whispers:** breath shaped into vowels in gusts, wandering side to side, a ghost trailing (SPECTRE) and
  some coming back reversed (ECHOES).
- **Broken Gramophone:** a sweet old chord through a horn (LO-FI's AM radio), warped and crackling, a fragment
  caught and repeating (ECHOES' LOOP).
- **Bathysphere Descent:** the chord sinking a whole octave over twelve seconds and darkening, a sonar ping every two.
- **Atrium Leak:** a glassy chord, water gusting behind it, drops ringing on the notes held (DOWNPOUR).
- **Lighthouse Beacon:** a tall bell struck over wind, the light's slow turn as a swell, drawn into a haze
  (BLACKHOLE).

MACRO 3 SUBMERGE on every one, as the rest of the bank; levelled from renders (within about 1 dB at full SUBMERGE).
DROWNED DECO now has 102 presets.

### Offline renders no longer cut sampled notes short

When a DAW bounced a project offline and the computer was busy, PR7-K could start notes faster than its
background loader freed up the sample slots of notes already finished. A note that found no free slot then
played only its first quarter of a second of sample. Rendering offline, PR7-K now frees a finished slot itself,
so a bounce is the same every time however busy the computer is. (Found by one of PR7-K's own checks, which
failed about one run in fourteen under load.)

## 1.75.0

### AERIUM, a new expansion (AE01-AE71)

Your theme (Altered Carbon: minds stored on stacks and moved between bodies, Bay City's streets, the Meths' towers
above the clouds) and name. 18 presets of our own in three columns: Bay City (Envoy Lead, a hard, focused lead swept
on the Hard Sync wavetable; Bay City Rain, a dark digital pad; Neurachem Bass, a snarling drum-and-bass reese; Raven
Hotel Keys, an old-world FM piano; Street Chase, a rolling arp; Sleeve Snap), the Aerium (Bancroft's Fanfare, cold
FM brass; Above The Clouds, a glassy, weightless pad; Meth Money, a smooth sub; Head In The Clouds, a decadent
electric piano; Sky Traffic, smooth air-car pulses; Champagne Glass) and the stack (Poe's Voice, a synthetic singing
lead; Needlecast, a flickering data pad; Real Death, a crushing drop; Virtual Interrogation, glitching keys; Stack
Data, a ticking stream of code; Spinal Click). Kept clear of OFFWORLD: no warm 1980s polysynth brass or misty pads.
Then your picks of Zampler's Liquid DnB (9), Colours (13) and Synth Massive (31), as sampled, named for the series'
world (Envoy Fury Bass, Psychasec Operator, Miriam's Pearls, Kawahara Uberkiller...). They need the folders
"Zampler Liquid DnB", "Zampler Colours" and "Zampler Synth Massive" in your Libraries folder.

The patches you didn't star (13 Liquid DnB, 11 Colours, 11 Synth Massive) and all 71 of Deep Horizons (every one
the same recordings other banks already play) are on the rejected list. Pictures: night above a sea of cloud lit
from below by Bay City, the Meths' towers rising out of it, an air-car's light trail between them, and a cortical
stack hung in the sky like a second moon.

### RESLEEVE, a new signature effect (MACRO 3 on every AERIUM preset)

The same notes jump into a new body at each turn, in time with the song.

- AMOUNT sets how often (every 4 bars, then every 2, then every bar as it rises) and how far each sleeve goes from
  your sound.
- The sleeves, in turn: ORIGINAL (your sound: every turn comes home), HEAVY (PITCH down to an octave, darkened by
  TONE), SYNTHETIC (up to an octave higher, thinned), SCARRED (driven and held: GRIT). SLEEVES chooses 2, 3 or 4 of
  them; GLIDE crosses each swap over 5 to 250 ms.
- The level is kept; silence stays silent; it follows the song while it plays and keeps its own count while it's
  stopped; at 0 it rests and passes the sound untouched, bit for bit.
- AMOUNT, PITCH and GRIT are matrix destinations; its page shows the four bodies in a row with the stack moving
  into the one wearing your sound, and the turn's bars.

## 1.74.0

### OASIS, a new expansion (OA01-OA86)

Your theme (Ready Player One: the grim Stacks of 2045, the dazzling virtual world of the OASIS, and the hunt for
Halliday's egg) and name. 18 presets of our own in three columns: the Stacks (Trailer Tower, a lonely gritty lead;
Stacks Smog; Junkyard Bass; Hideout Keys, a cheap '80s home keyboard; Power Rig Arp; Scrap Pluck), the OASIS
(Parzival, the hero's anthem supersaw; Planet Incipio, a glittering festival pad; Distracted Globe, the zero-gravity
club's pumping bass; Halliday's Keys, arcade bells; Zero-G Dance, a euphoric trance arp; Copper Key Pluck) and the
Hunt (DeLorean Run, a racing sync lead; Castle Anorak, a dark build; Sixers, IOI's marching bass; Orb Of Osuvox;
Backwards Race, an arp that runs in reverse; Crystal Key Pluck). Then Zampler's Peaktime (33) and Melodic (35), as
sampled, named for the film's worlds, games and characters (Mechagodzilla Bass, Aech's Garage Lead, Sorrento's Acid
I, Easter Egg Bells...). 88 of the two packs' 156 patches are the same recordings other banks already play, so
they're left out. They need the folders "Zampler Peaktime" and "Zampler Melodic" in your Libraries folder.
Pictures: the Stacks on the left, the OASIS over them (floating worlds, the Distracted Globe with dancers floating
weightless round it), the Easter egg glowing on the horizon, and a racing car on THE GRID heading for it.

### ZERO G, a new signature effect (MACRO 3 on every OASIS preset)

The zero-gravity club, in time with the song: at the end of every CYCLE (1, 2 or 4 bars) the sound loses gravity,
and on the next bar line it lands.

- AMOUNT sets how much of each cycle floats, up to its whole second half. As the weight goes, the lows fall away,
  the sound drifts up (RISE: up to 12 semitones by the float's end), spreads wider (WIDTH) and a shimmer an octave up
  rises behind it (AIR, ringing 2-8 s into the landing).
- The landing, on the bar line: gravity back at once, a boom, and a pump on each beat of the next bar (DROP).
- It follows the song while it plays and keeps its own count while it's stopped; silence stays silent; the rise,
  shimmer and spread keep the level (only the lost lows make the float lighter); at 0 it rests and passes the sound
  untouched, bit for bit.
- AMOUNT, RISE and DROP are matrix destinations; its page shows a dancer rising off the floor as the weight goes, the
  cycle with its float raised, and the floor flashing on each landing.

### SEVEN KINGDOMS trimmed to your stars

The 68 presets you starred of 99 stay (KG01-KG68, renumbered without gaps): 6 of our own and 62 sampled. The other
31 are taken out and on the rejected list, so they won't be used again.

The sounds are our own designs, levelled by measurement; not checked by ear.

## 1.73.0

### SEVEN KINGDOMS, a new expansion (KG01-KG99)

Your theme (the world of A Song Of Ice And Fire and Game Of Thrones, Westeros and Essos place by place) and name.
Each of our 18 presets is one place, in three columns: the North (the Night's Watch horn on the Wall, the frozen
lands beyond it with a choir of the dead, Winterfell's crypts, the Eyrie's glass bells, the Iron Fleet's oars, a
hammered dulcimer on the Trident), the South (Lannister gold brass, Dorne's Water Gardens, smouldering Dragonstone,
the Red Keep's harpsichord court, Storm's End, Highgarden's harp) and Essos (a duduk over Meereen, the Doom of
Valyria, the Dothraki Sea's galloping throat bass, a santur in Volantis, a koto on the Jade Sea, a Braavosi water
dancer's mandolin tremolo). Then the living-world picks from Zampler's Traveller (51) and Ethnic Symphony (30), as
sampled, each named for the place its sound is closest to (Dornish Oud Bass, Horn Of Joramun, Yi Ti Koto, Qarth
Sitar...). They need the folders "Zampler Traveller" and "Zampler Ethnic Symphony" in your Libraries folder.
Pictures: the Wall of ice on the left, Dragonstone burning on the right with two dragons over it, the throne of
swords in the middle on THE GRID.

### ICE AND FIRE, a new signature effect (MACRO 3 on every SEVEN KINGDOMS preset)

One knob, and a side each preset takes by its place: the North's sounds freeze, the dragons' lands burn.

- ICE: the sound thins and turns glassy, a frozen cloud (the sound an octave up, ringing 3-12 s) hangs behind it,
  and ice cracks (sharp, glassy bursts with a falling ping, up to 8 a second).
- FIRE: the lows warm, the top darkens, the sound is driven and shimmers in the heat, under a roar of flames and
  burning wood's pops (up to 25 a second).
- The cracks, pops and roar follow your level, so silence stays silent; the level is kept within about 3 dB; turned
  back to 0 the cloud melts within 2 s, and then the sound passes untouched, bit for bit.
- AMOUNT, AIR and CRACKLE are matrix destinations; its page shows a crystal and a flame and where the sound is, from
  FROZEN to BURNING.

The sounds are our own designs, levelled by measurement; not checked by ear.

## 1.72.0

### LOST WORLD trimmed to your stars

The 65 presets you starred of 89 stay (LW01-LW65, renumbered without gaps); the other 24 (10 of our own, 13 Revenge
Of The Maya Gods patches, 1 Ethnic Pads patch) are taken out and on the rejected list, so they won't be used again.
Your favourites and projects find the kept ones by their built-in names, as before.

### The PRESETS page

- NOW PLAYING sits centred between the panel's top and the picture (it sat high).
- The list's scroll bar is in the family's neon, pink through red to orange (it was JUCE's blue).

### Faster builds and releases

- A new version no longer recompiles the whole plugin: the version number reaches only the few files that show it,
  so a version bump rebuilds 13 files (about 5 minutes) instead of everything (18-35).
- The tests run in parallel (four at a time on GitHub), the speed checks afterwards on their own. On Linux GitHub's
  test step went from 33 minutes to about 15-20; on Windows from 71 to about 50 (GitHub's Windows machines are the
  slow part).
- Your choice: the four heaviest preset checks (the Zampler banks bit for bit, every preset playing in time, no two
  presets alike, PANGEA's pianos) run on Linux only. They check preset data, the same on both systems, and took about
  30 minutes of GitHub's Windows test step; Windows still builds and runs every other test.

## 1.71.0

### LOST WORLD, a new expansion (LW01-LW89)

Your theme (the 1930s pulp adventure of an uncharted island, after the old King Kong films) and name. Three columns
in every category: the voyage (a fog horn, the fog, the steamer's engine, the cabin's upright, the radio's Morse,
the rigging), the island (a bone flute, the canopy, the great wall, a temple marimba, the ritual fire, a kalimba)
and the beast (its roar, the mountain, its footfalls, the theatre organ on opening night, the chase, the chains).
Then Zampler's Revenge Of The Maya Gods (63 patches: NOWHERE keeps its sixteen, PANGEA its four jungle pads, and
the fifteen whose recordings other banks play are left out) and your eight Ethnic Pads picks, as sampled. They
need the folders "Zampler Revenge Of The Maya Gods" and "Zampler Ethnic Pads" in your Libraries folder. Pictures:
the island at night, the skull-faced mountain, the wall and its gate, the steamer, the drum fires.

### WAR DRUMS, a new signature effect (MACRO 3 on every LOST WORLD preset)

A ritual drum circle under what you play, in time with the song: a war drum, low and high toms, slaps, a shaker
and a log, all synthesized. AMOUNT brings the drums in a tier at a time (DISTANT, NEARER, THE CHASE) and brings
the circle nearer: far off it's quiet, muffled and echoes through the jungle; near it's loud, bright and dry.
PATTERN: RITUAL, MARCH, GALLOP, THUNDER. The drums follow your level, so silence stays silent; at 0 the sound is
untouched. In the FX page's SIGNATURE slot for any preset.

### PANGEA: four jungle pads

Revenge Of The Maya Gods' Primeval Forest, Foggy Island, New Day In The Bush and Swamp, as sampled, with BLOOM
(PA137-PA140).

### OFFWORLD and SLINGBLADE: only the presets you starred

OFFWORLD keeps 59 of 98, SLINGBLADE 67 of 87. The ones you didn't star are on a new rejected list in the code:
taken out of their banks (the rest renumbered, so some slot numbers move; your favourites and projects find
presets by name) and never to be used in a bank again (a test checks).

### The PRESETS page

The list in Bebas Neue, NOW PLAYING larger, and neon accents round the artwork panel (never on the picture itself):
a neon edge, corner brackets, a glow behind the picture and a stage light under it.

## 1.70.0

### NEON RAIN is now OFFWORLD

Your ask. The bank's sounds, MACRO 3 GRAVITY and every preset's name are unchanged; only the bank's name, its
slots (NR01 is now OW01) and the title on its two pictures (the same rainy megacity) change. Your projects and
favourites still find every preset. A YOUR ART picture named for NEON RAIN needs renaming to OFFWORLD
(for example `OFFWORLD tall.jpg`).

### The PRESETS page in three panels

Your design, from the mock-ups:

- **The list is three panels of its own:** the numbers and names on the left, the bank's picture in the middle, each preset's type, bank and FACTORY or USER on the right. The name panel is just wide enough for the longest name (Whatever Happened Happened), so none is cut off.
- **The bank's picture is centred in a neon frame** (pink to orange, as the faceplate's), as big as the middle panel allows, under a **NOW PLAYING** sign in Bebas Neue in the same glow. Your own CUSTOM pictures sit in the same frame.
- **The rows' tag lists are gone:** just the type (Lead, Pad, Bass...), the bank, and FACTORY or USER.
- **The details panel no longer says factory presets can't be changed.** Renaming one works as before.

### Analog Pressure: the Wet takes only

Your ask. Zampler's Analog Pressure records every patch twice, dry and through its own effects (shown "Wet"). Only the
Wet takes are kept now, without "Wet" in their names: ARCHETYPE has 105 presets (was 148), GUNSLINGER 30 (was 40),
FINAL DIVIDE 47 (was 58). A favourite or project that pointed at a dry take no longer finds it.

## 1.69.0

### DREAMSTATE re-themed to The Sandman

Your ask: DREAMSTATE (keeping its name) inspired by The Sandman rather than Inception.

- **All 84 presets have Sandman names** (Twang Guitar is Corinthian's Twang, Echo Piano is Lucienne's Library Piano, Layers Deep is Dreams Within The Dreaming, Hypnotic Arp is Sandman's Lullaby Arp...); Preset Renames.txt lists them.
- **The bank's story on the PRESETS page** now tells The Sandman's.
- **The sounds and MACRO 3 DREAM are unchanged.**
- **New pictures (approved):** the King of Dreams' gothic palace on a floating rock under a vast crescent moon, a road of light to it, a cloaked figure seen from behind with sand streaming from his hand into the sky, a raven on a dead branch; the title in Cinzel Decorative.

### PANGEA's trap side and lo-fi pianos moved to banks they suit

Your ask: PANGEA keeps the heroic orchestra, the trailer pianos, the harps and the creature hits; the rest goes where it fits.

- **SUNTHRONE (now 134 presets) takes Trap Orchestra's trap side**, 26 presets: the twelve 808s, the trap keys (Aphix, Belly Beast, Bellyman, Cpt Spooky, Ninja, Shorty and Plump Keys, Sweeties), Trap Marimba, Trap Bassoon, the two Singing Snares, Cowbell Groove and Pumped Triangle. Its films' scores set trap 808s beside African drums and marimba.
- **Patched Grand's lo-fi and odd pianos, and bank A's Tape Piano, spread by character:** Tonky and Slick to GUNSLINGER (the saloon, now 40), Toy Ensemble to PLAYGROUND (81), Taped, Vinylized and Tape Piano to FINAL DIVIDE (58), Synthesized Piano, Alienated and Multimode to SUPERPOSITION (92).
- **PANGEA is now 136 presets.** It keeps Trap Orchestra's orchestral parts and its creature hits, and Pop Grand.
- **Each moved preset takes its new bank's MACRO 3** (TALKBACK, CANYON, FREEZE TAG, CROSSROADS, SPLIT), resting at the left: all the way left it sounds exactly as before. Tape Piano keeps its MACRO 1 WEAR.
- **Each has a new themed name for its new bank** (808 Basics is now 808 Vibranium Floor, Tonky is Saloon Honky Tonk, Toy Ensemble is Dalgona Toy Piano...); Preset Renames.txt lists them all. Your projects and favourites still find them (they keep their original names inside).

## 1.68.1

### The PRESETS page opens on the preset you're playing

Your report: on Reaper's Fury (SLINGBLADE), clicking the front panel's screen or the PRESETS tab opened the page at its first bank, as if the plugin had just opened.

- **Now it opens on the preset playing:** its bank is chosen on the left (scrolled into view among the expansions), the preset is selected in the list and scrolled into view, and its details show on the right. It does this every time the page opens, so after changing presets on the front panel the page follows.
- **Your FAVOURITES / MY PRESETS / FACTORY choice and the search box stay**, unless they would hide the preset playing; then the page shows all presets (and clears the search) so it can be seen.
### Each expansion's story on the PRESETS page

Your ask: instead of each preset's own long description, a summary of what the expansion is about.

- **The panel on the right now tells the bank's story:** for any factory expansion preset, a short summary of the film, series, book, game or idea the expansion is based on and how the bank turns it into sound, the same for every preset in the bank (52 summaries, written for this copy, with the real titles).
- **Under it, that preset's MACROS line** (what MACRO 1-3 do on it), kept as you asked. The "Needs ... folder" sentences are gone from it: loading a preset that needs a library still asks for it.
- **Your own presets** (banks A-E) still show the notes saved with them.

- **The rename hint** under a factory preset now names its themed name (what clearing your own name puts back), not the original one.

# Changelog

Each version's notes appear on its GitHub Release page.

## 1.68.0

### Every factory preset renamed for its bank's theme

Your ask: rename every preset to fit the theme of the expansion it's in, and keep a list of each original name and what it became.

- **All 5,176 expansion presets** show a new name drawn from their bank's film, show or game (SLINGBLADE's first is Reaper's Fury, as you named it). Names were chosen from each preset's type, its description and its original name; they weren't picked by ear.
- **Nothing you've saved breaks.** Each preset keeps its original name inside the plugin as its identity: projects, favourites and the names you give presets yourself (which still win over these) all find it as before. A bank rebuilt from the same pack gets the same names back.
- **The list:** "Preset Renames.txt" in the presets folder (beside your own presets) lists every preset's bank, slot, original name and the name it shows now. The plugin writes it each time it opens, and again when you rename one.

## 1.67.0

### ARCHETYPE, and its signature effect, SIDEKICK

Your theme and name: a superhero city of the 2000s, played as techno and acid (nothing from the game on the plugin).
ARCHETYPE has 148 presets, AR01-AR148:

- **AR01-AR18: 18 of our own**, in three columns:
  - **The heroes:** Energy Blast, Force Field, Super Strength, Hero Stab, Super Speed, Lightning Strike.
  - **The villains:** Mind Control, Dark Portal, Acid Henchman, Lair Organ, Doom Machine, Ice Blast.
  - **The city:** Flight Path, Skyline Patrol, Street Level, Signal Tower, Night Watch, Teleport.
- **Then Zampler's Analog Pressure (86) and Ana Logue (44)**, each patch as sampled. They need the folders
  "Zampler Analog Pressure" and "ZAMPLER ANA LOGUE" (as the pack names it) in your Libraries folder.
  - Analog Pressure files every patch twice: as recorded and through the pack's effects. Both are kept; the second is
    shown "Wet".
  - Ana Logue less the 33 patches whose recordings other banks already play (checked sample by sample).
  - Renamed off products, a film, a band and songs: Micky Mono, Velvet Operator, Mad Mountains, Use Me Lead, Dolphin
    Pad, Zed Bassment, Jumping Jack Bass, Raw Data Bass, Unsettled Stack, Cake Layers; a word added where another bank
    has the name.
- **New pictures:** a caped hero on a rooftop at night, looking out over a neon city, searchlights, a flyer's trail and a
  bolt of energy between the towers.

### SIDEKICK (MACRO 3 on every ARCHETYPE preset)

A partner plays along: an acid line in sixteenths on the notes you hold, in time with the song, with its own squelching
voice (a saw or square through a resonant filter swept on every note, accents and slides). MACRO 3 brings its steps in:
the strongest first, all sixteen at the top. Its level follows yours, so silence stays silent; all the way down, it
changes nothing. Four patterns: CLASSIC, ROLLING, BOUNCE and MACHINE. It's also in the FX page's SIGNATURE slot.

### Analog Pressure in GUNSLINGER and FINAL DIVIDE

Your ask: the patches that fit those banks better than ARCHETYPE. Picked by name and description; I haven't heard them.
- **GUNSLINGER (18 to 38):** the flutes, whistles and lone leads (Analog Flute, Fluty Loops, Sharpshooter Lead, Will There
  Be Hope, True Survivor), Mad Mountains, Birdie, Sweepa Pad, Lowlander Bass and Down Low, each as recorded and wet.
  MACRO 3 CANYON, as the bank.
- **FINAL DIVIDE (33 to 55):** With Soul, So Sweet, Velvet Operator, Purely Magic, Life Is Just A Game, You Are Doomed, Use
  Me Lead, Tastes Good, Superstar Bass, Mister House Bass and Instant House Synth, each as recorded and wet. MACRO 3
  CROSSROADS, as the bank.

## 1.66.0

### NEGATIVE SPACE becomes NOWHERE

Your ask: the bank re-themed after the eerie, threatening side of a long-running island-mystery series, no strings or
brass, orchestral-style percussion yes, MACRO 3 still CLOSER. Nothing from the series is named on the plugin.

- **NW01-NW07:** the seven presets you kept, unchanged.
- **NW08-NW25: 18 new presets** in three columns:
  - **The jungle:** Night Bird, Canopy Fog, Island Pulse, Bone Marimba, Jungle Heartbeat, Vine Pluck.
  - **The station:** Station Alarm, Fluorescent Hum, Generator Room, Empty Record Room, Reset Timer, Teletype Pluck.
  - **The whispers:** Whisper Voice, Voices In The Trees, Deep Current, Static Celesta, Clicking Shadow, Hollow Pluck.
  - MACRO 1 is DREAD on these (darker or more threatening, each its own way); their levels are set from measurements.
- **Model 1978 and Explorer** as before.
- **New: 21 atmospheres and drums as sampled**, 16 from Zampler's Revenge Of The Maya Gods and 5 from Synth Massive
  (checked sample by sample: none of them is a recording another bank already plays). They need the folders
  "Zampler Revenge Of The Maya Gods" and "Zampler Synth Massive" in your Libraries folder. Renamed: Frozen Halls (a film's
  title), Dark Matter Drone (another bank has a Dark Matter).
- **New pictures:** a beach at night, a wrecked airliner, the jungle wall, dark smoke rising from the trees and a steel
  door in the ground, open, its light pouring out.
- Your own pictures for NEGATIVE SPACE (YOUR ART) need renaming to NOWHERE.

## 1.65.0

### MAESTRO becomes PANGEA, with EPIC 88's pianos and Zampler's Grand Concert Harp

Your ask and name: a lost world of giants, scored as a heroic adventure with its moments of quiet wonder (nothing from
any film on the plugin). The harps added to the piano bank, and the piano bank merged into MAESTRO, renamed PANGEA:
the big scenes are MAESTRO's heroic orchestra, the quiet wonder its pianos and harps. It keeps everything MAESTRO had
(its 18 orchestral presets and Trap Orchestra's 99, MACRO 3 LEGION) and grows from 117 presets to 171, PA01-PA171:

- **The pianos (PA118-PA154):** EPIC 88's thirty (thirteen cinematic pianos on the Salamander Grand, 17 from Zampler's
  Patched Grand) and the seven Salamander pianos that were bank A's, as they were, MACRO 3 BLOOM.
- **The harps (PA155-PA171):** Zampler's Grand Concert Harp. Its 76 patches turn out to be eleven instruments: the pack
  files one program under up to 35 names (its 10 Concert, 5 Folk, 10 Space and 10 Strummed harps are one file; its
  Plucked, Reversed and Looped harps one file each), and its 16 atmospheres are recordings other banks already play.
  So the eleven, each exactly as sampled: Concert Harp, Plucked Harp, Reversed Harp, Looped Harp, Celtic Harp, Harp
  Choir Male, Harp Choir Mixed, Harp Duet Three, Five and Seven, Harp Strings. Then six harps of our own on its concert
  harp: Folk Harp (warmer, a small room), Cosmic Harp (dotted echoes and a vast reverb), Strummed Harp (hold a chord and
  it's strummed on every beat), Glissando Harp (a chord swept up three octaves), Dream Harp (a slow chorus and a soft
  hall) and Echo Harp (dotted-eighth echoes). MACRO 3 BLOOM. They need your copy: the folder "Zampler Grand Concert
  Harp" in the Libraries folder.
- **New pictures:** dusk in a lost valley on THE GRID, a volcano smoking under a red sun with lava running down
  its sides, three long-necked giants wading across, winged creatures above, a glowing river winding to you, giant
  ferns framing the corners; the title in a chunky adventure font.
- **Your own pictures:** a YOUR ART picture named for MAESTRO (or EPIC 88) needs renaming to PANGEA.
- **EPIC 88 is gone from the list**, and RAPTURE takes its place in PR7-K's numbering (nothing you see changes: the
  expansions are listed A-Z). Your projects, favourites and renamed presets still find the pianos, which kept their
  names; their slots are now PA numbers.

## 1.64.0

### A new expansion: RAPTURE

Your theme and name: the end of days in the books' three acts, the faithful vanishing in an instant, the world left
behind living through the tribulation, and the return. No book, character, place or quote on the plugin. 91 presets
(RP01-RP91):

- **18 of our own** in three columns. The vanishing (light, wonder, a sudden emptiness): Twinkling, Vanished Choir,
  Taken Up, Empty Church, Blink Of An Eye, Empty Seats. The tribulation (a false peace, then dread): Silver Tongue,
  Wormwood, Pale Horse, World Broadcast, Doomsday Clock, Locust Swarm. The return (triumph): Last Trumpet, Golden City,
  Cornerstone, Heaven's Bells, Morning Star, Harp Of Gold.
- **Then Zampler's Dark Orchestra (36) and Hybrid Orchestra (37)**, each exactly as sampled. Like the other Zampler
  banks they need your own copies: put the folders "Zampler Dark Orchestra" and "Zampler Hybrid Orchestra" in the
  Libraries folder.
  - Left out are the patches whose recordings another bank already plays: Dark Orchestra's atmospheres and FX (REFRACTION
    and MELTDOWN have them), its C-bass legato, acoustic guitar, bells, English horn, French horns and harp (NEW EDEN),
    and its congas and timpani (SANDSEA); Hybrid Orchestra's Big Section, Lowender, Staccato Trap, Wooden Chest II,
    Brass Drop, Fanbrasstic, Lead Piano, Shami Zen, Harp Insects, Hyperborea and Malletrition (NEW EDEN and RONIN).
    Some of your 35 Dark Orchestra picks are among them (Ghosts Everywhere, Moving Mountains, The Darkness, Infected
    Core, Stuck In A Loop, C-Bass Legato, Acoustic Guitar, Bells): they're still in PR7-K, in those banks.
  - Renamed: Sweet Brute Bass, EDM Hook Lead, Hunter's Horn, Brass No. 5, Female Hum, Dark Bassoon, Dark Concert Piano,
    Dark Grand II.
- **New pictures:** a town at night on THE GRID, a church in its middle, beams of light rising from its streets into a
  break in the storm clouds; an arc of seven seals across the sky, the first broken open and blazing, the rest still
  shut; burning stars falling on the right. The title in a blackletter, the lettering of old printed bibles.

### SEVEN SEALS, the new signature effect (RAPTURE's MACRO 3)

Seven stages of the end of the world, opened one at a time as MACRO 3 (AMOUNT) rises, each over its own seventh of the
knob. All the way left nothing happens; each seal adds its layer to the one before:

1. **RUMBLE:** a deep rumble under the sound, as loud as your playing lets it be.
2. **DARKNESS:** the top falls away (DARKNESS sets how far: 4 kHz down to 500 Hz).
3. **QUAKE:** the ground shakes: the pitch wanders a little and the level trembles.
4. **TRUMPETS:** a brassy herald an octave above what you play.
5. **CHOIR:** the sound sung, through a choir's vowels.
6. **STORM:** a vast dark space (3 to 12 seconds) and a wind that follows the music.
7. **JUDGMENT:** the sound driven hard, and thunder on every bar line, in time with the song.

- The level is kept as the seals open, so the sound doesn't jump in volume. Silence stays silent: nothing is added
  when you're not playing.
- It's in the SIGNATURE slot (OMEN / WRATH / JUDGMENT keys open three, five or all seven; AMOUNT and STORM knobs), with
  its own page: seven wax seals on a scroll, broken and glowing as they open, the storm's clouds and a flash on each
  thunder strike. AMOUNT, CHOIR and STORM are matrix destinations.

### Fixed: the orchestra's grand piano leaned to the left

On presets playing the orchestra library's grand piano (HEXTECH's Heartbreak Piano and MAESTRO's Trailer Piano, with the
library installed) about three quarters of the sound came from the left speaker. The piano's file starts its pan control
in the middle, but writes that in the high-resolution form of the setting (`set_hdcc10=0.5`, a fraction from 0 to 1
rather than a step from 0 to 127), which PR7-K didn't read, so the control started at 0: hard left. PR7-K now reads both
forms, and the piano is centred.

## 1.63.0

### A new expansion: BALANCE

Your theme and name: cold, certain and unfeeling, the sound of a titan who means to balance everything by ending half
of it. No orchestra: synthetic, hard-edged sounds, glassy digital tones, metallic FM, pure sines and steely squares,
slow and certain, with a lot of empty space. 142 presets (BL01-BL142):

- **18 of our own** in three columns. The plan: Cold Arithmetic, Frozen Calculus, Zero Sum, Glass Machine, Cold
  Countdown, Shard. The titan: Iron Will, Barren Throne, Inevitable, Black Organ, Gathering Steps, Cold Iron. The
  aftermath: Last Signal, Hollow World, Empty Orbit, Fading Keys, Last Heartbeat, Ash Pluck. (Countdown and Ash Fall
  were already taken by other banks, so they're Cold Countdown and Ash Pluck.)
- **Three risers and three downshifters**, all from the synth, filed as FX. Hold one note:
  - Gathering Storm: noise and detuned saws climb an octave over 8 seconds, spreading wider as they go.
  - Final Ascent: a sine and a hollow square climb two octaves over 6 seconds, the filter opening.
  - Rising Will: a saw stuttering in sixteenths, in time with the song, climbs a fifth over 8 seconds.
  - Collapse: a wide wall of saws falls two octaves in 3 seconds, the filter closing on it.
  - Freefall: a sine and a rush of air fall four octaves in 4 seconds.
  - Worlds Fall: an impact, a deep sine dropping two octaves under a burst of noise into a vast cathedral.
- **Then every patch of Zampler's The Icon (63) and Maxifreak (55)**, each exactly as sampled. Like the other Zampler
  banks they need your own copies: put the folders "Zampler The Icon" and "Zampler MaxiFreak" in the Libraries folder.
  The Icon's Weighty Drum is left out (SANDSEA already plays the same recording). Renamed off songs, products and other
  banks' presets: Rafter Lead, Candle Flicker, Talking Machine FX, Funk Machine Lead, Machinery Keys, and a word added
  where a name clashed (Critical Mass Lead, Fatboy Bass, Underwater Pad, Freak Crusher Bass...).
- **New pictures:** a colossal ancient balance scale on THE GRID under a dead, ringed planet; one pan holds a small city,
  lit and whole, the other the same city crumbling into dust that drifts away; the skyline behind it whole on the left
  and fading to ash on the right.

### DUST, the new signature effect (BALANCE's MACRO 3)

A share of the notes you play crumble away to dust, in time with the song. MACRO 3 is AMOUNT: nothing happens at the
left; at the right, half of the notes go.

- **Which notes:** fixed by the note and where it falls in the song, so the same passage always loses the same notes.
  Turning AMOUNT up over a held chord takes more of it; turning it back down brings the notes back.
- **WHEN:** a chosen note plays whole until the next grid line (1/4, 1/2, 1 BAR or 2 BARS), then crumbles.
- **CRUMBLE:** how long it takes to be gone (0.2 to 6 seconds). It breaks into grains, fewer and fewer of them sounding
  as it fades. **GRAIN** sets their size, fine sand to coarse chunks.
- **ASH:** the fine crackle of ash it leaves as it goes. None when nothing is crumbling, so silence stays silent.
- It's in the SIGNATURE slot (FEW / MANY / HALF keys, AMOUNT and CRUMBLE knobs), with its own page: a field of points,
  one for each note, the share that goes drifting away as ash. AMOUNT, CRUMBLE and ASH are matrix destinations.
- Off, or AMOUNT at 0, nothing is touched (checked sample for sample). The notes that aren't chosen play on untouched.

## 1.62.0

### Two more packs shared between expansions

Your pick of the splits offered, so the thinner themed banks get closer to about 100 presets each:

- **Space Trip's 31 pads move to ATOMIC AGE** (its '50s space-age dream), with MACRO 3 SPRING. ATOMIC AGE 69 > 100 presets,
  SUPERPOSITION 120 > 89 (it keeps Space Trip's leads, basses and keys, and Morphologies).
- **The Legend's 28 basses and keys move to STOLEN SKY** (the bunker under the false sky), with MACRO 3 AFTERMATH.
  STOLEN SKY 69 > 97 presets, LAST LIGHT 119 > 91 (it keeps The Legend's leads, pads and effects, and Eternal Drones).

The moved presets keep their names, so favourites and your renames still find them; each sounds exactly as sampled
with its new bank's MACRO 3 all the way left. The banks after them are renumbered (LAST LIGHT's Eternal Drones,
SUPERPOSITION's Morphologies).

## 1.61.0

1.60.0 never published (GitHub's Windows build machine had lost its unzip command, so the plug-in checker
couldn't be fetched; every test passed). This release carries both: 1.60.0's notes follow TOMORROWLAND's.

### NIGHTDRIVE is now TOMORROWLAND

Your re-theme: the bank now takes its spirit from the old optimistic retro-future rides of the early '80s, a gentle
glide through tomorrow to warm, hopeful synths, instead of the neo-noir night drive. The sounds are unchanged.

- **The bank is TOMORROWLAND**, its slots TL01, TL02... (they were ND01...). New description.
- **New pictures:** from a ride car at dusk, the glowing track curving towards a city of tomorrow (a great lattice
  dome, needle towers with saucers, a monorail sweeping in, a robot farm's glass domes, a wheel-shaped colony in the
  summer sky), over THE GRID's floor; the title in a thin geometric '80s-future face.
- **Eight presets renamed** (the same sounds): Night Cruise is Tomorrow's Theme, Neon Haze is Glowing Dome, Midnight
  Strings is Starliner Strings, Octave Drive is Octave Monorail, Highway Lights is Skyway Lights, Night Runner is Ride
  Into Tomorrow, Dashboard Pulse is Control Room Pulse, Tail Light Bell is Space Colony Bell. Their notes, and MACRO 3
  HAZE's (now scenes gliding past the ride car), follow the new theme.
- If you'd favourited or renamed any of those eight, do it again: favourites and your own names are kept by a preset's
  built-in name. Projects using one of them load its sound as saved but won't find it in the browser by its old name.
  YOUR ART pictures for the bank want the new name ("TOMORROWLAND faceplate.png").

### From 1.60.0

### Bank A, ORIGIN and OFFWORLD are one bank now: the new ORIGIN

Your ask: bank A, ORIGIN and OFFWORLD combined into a new ORIGIN. Every preset sounds exactly as it did, macros and
all; only where it's filed changed.

- **ORIGIN (OG01-OG123):** ORIGIN's own 18 first (OG01-OG18), then OFFWORLD's 18 two-line presets (OG19-OG36), then
  bank A's sounds (OG37-OG88: Init, the starting points, the showcases and the twelve ORBIT presets), then Enter The
  Overheim's 35 basses and keys (OG89-OG123).
- **NEON RAIN (NR01-NR98):** Enter The Overheim's 22 leads, 12 pads and 4 effects moved here (NR61-NR98), your split:
  they have NEON RAIN's MACRO 3, GRAVITY (none at all at the left, so each sounds exactly as sampled).
- **EPIC 88 (EP01-EP37):** bank A's seven Salamander pianos (Salamander Grand, Felt Grand, Pop Grand, Tape Piano,
  Ambient Piano, Piano And Pad, Starlight Piano) are EP31-EP37, keeping their own macros.
- **OFFWORLD is gone from the list**, and bank A holds no built-in presets now: it's yours, like B-E. A preset you
  save goes in A01 onwards.

Your projects, favourites and renamed presets still find every preset: they keep the preset's name, not its slot.
OFFWORLD's artwork went with it (if you gave OFFWORLD pictures of your own, they're no longer shown).

## 1.59.0

### Two expansions renamed

- **CYBERDYNE is now MACHINE SUPREMACY.** Its presets show as MS01, MS02... (they were CY01...). Its pictures carry
  the new name: on two lines in the preset list's picture, so it fits.
- **The old MACHINE SUPREMACY (the neon megacity: the street, the towers and the net, MACRO 3 JACK-IN) is now
  WETWARE**, the old cyberpunk word for the human brain wired to machines. Its presets show as WW01, WW02... and its
  pictures carry the new name.
- Nothing about the sounds changes. Projects, favourites and your renamed presets still find every preset: they're
  kept by the preset's own name, not the bank's.
- If you've loaded YOUR ART pictures for either bank, rename the files to the new bank names ("MACHINE SUPREMACY
  faceplate.png", "WETWARE tall.jpg"...).

## 1.58.0

### YOUR ART finds your pictures in a folder of your own

- **FOLDER...** in SETTINGS > FINISH's YOUR ART row chooses the folder PR7-K looks in for your pictures (or goes back to
  the Artwork folder in the presets folder, or opens it). Set it once: every picture in it named for a bank,
  "<BANK> faceplate" and "<BANK> tall" (PNG or JPEG, for example "SLINGBLADE faceplate.png", "NEON RAIN tall.jpg"),
  shows under CUSTOM by itself, with nothing to load one by one. Choosing a folder switches ART STYLE to CUSTOM.
- Names are matched loosely: any mix of capitals, and "_" or "-" for spaces ("slingblade_faceplate.JPG" works).
- Pictures added, replaced or deleted in the folder while PR7-K is open show within about two seconds.
- The folder is remembered on this computer. If it can't be found (an unplugged drive), the row says so in red and the
  Artwork folder is used until it's back. FACEPLATE... and TALL... now copy into your chosen folder.

## 1.57.0

**SANDSEA gets the Viking Vocals SAND DUNE presets** (your ask: "add them to SANDSEA"). Your five held voices and nine phrase sets are now built-in SANDSEA presets, SS115-SS128, after Oasis Of Percussion.

- **They work the way the Zampler presets do.** PR7-K ships none of Viking Vocals' audio, only the presets' settings. They play the "Viking Sand Dune" folder that make_sand_dune_sfz.py made from your own SAND DUNE, in PR7-K's Libraries folder. Without that folder they're silent and say what they need.
- **The voices** (Ethereal Choir, Sands Of Time, Lyric Desert, Banshee, Forgotten Cries) are held notes that keep singing while you hold the key.
- **The phrases** put one whole recorded phrase on each key from C2.
- **MACRO 3 is POLYMETER**, as on the rest of SANDSEA. All the way left, it changes nothing. Turned up, it strikes the held voices, or the phrases, again in several meters at once. In your bank E presets MACRO 3 was ENSEMBLE (more singers); that's gone here.
- **The copies in bank E (86-99) can be deleted.** The built-in ones play the same files with the same settings.

**ART STYLE: CUSTOM replaces PAINTED, so you can use your own pictures** (your ask). SETTINGS > FINISH has a new row, YOUR ART:

- **FACEPLATE...** loads a picture for the faceplate. Best at 2130 x 428, about 5 to 1. Other shapes are filled and cropped from the centre.
- **TALL...** loads a picture for behind the preset list. Best at 1100 x 1260.
- **REMOVE** takes both away again.
- **Each picture is for the bank of the preset that's loaded**, banks A-E included. The key lights up while that bank has one.
- **Where they're kept:** your pictures are copied into the Artwork folder inside the presets folder (for example "SLINGBLADE faceplate.png"), so they stay if you move the originals. You can also put files there yourself under those names.
- **Under CUSTOM, each bank shows** your own picture where you've loaded one, else its built-in painted picture (NEW EDEN, MIDNIGHT SUN, SLINGBLADE's faceplate), else its grid picture.
- **If you had PAINTED chosen,** PR7-K opens with CUSTOM chosen.

## 1.56.0

**MIDNIGHT SUN** (your theme and name): a new expansion, a dark late-'90s club night in the rain with something dangerous in the crowd. It has 123 presets.

- **18 of PR7-K's own sounds**, in three columns:
  - **the club:** Strobe Lead, Rain Haze, Warehouse Bass, Midnight Stab, Rave Pulse, Laser Blip;
  - **the coven:** Velvet Lead, Blood Choir, Silk Sub, Coven Organ, Moonlight Arp, Chalice Pluck;
  - **the lycans:** Howl Lead, Tunnel Drone, Feral Bass, Subway Keys, Lycan Chase, Claw Pluck.
- **Then Zampler's Deluxe Houze Junkie (62) and Deephouse Factory (43)**, each patch as it was sampled. They need your own copies: the folders "Zampler Deluxe Houze Junkie" and "Zampler Deephouse Factory" in PR7-K's Libraries folder. Without them those presets are silent and say what they need. Patches whose recordings another bank already plays were left out.
- **Its pictures:** both styles, GRID and PAINTED (the painted one is the dramatic version you chose), with the title in the font you picked.

**SLINGBLADE's PAINTED faceplate picture** (your picture): a 1950s pulp science-fiction comic cover, shown on the faceplate when ART STYLE is PAINTED. The preset list keeps SLINGBLADE's GRID picture until it has a painted one too.

**BLOODRUSH, the new signature effect** (your name; MACRO 3 on every MIDNIGHT SUN preset). It strikes the notes you hold again in swung house and rave rhythms, in time with the song.

- **As you turn MACRO 3 up:** first the offbeats, then the groove, then rolling sixteenths.
- **PATTERN:** CLUB (the sketch you heard), STAB, ROLL or SKIP.
- **STEP:** 1/16, 1/8 or 1/32.
- **SWING** pushes every other step late.
- **ACCENT** softens the strikes that aren't on the main hits.
- **LIFT** dips the sound just before each strike, so it hits harder.
- At AMOUNT 0 (MACRO 3 all the way left) every preset sounds exactly as it was built.
- AMOUNT, SWING and LIFT can be moved from the mod matrix. Its page is in the SIGNATURE slot on the FX page.

## 1.55.0

**ART STYLE: GRID or PAINTED** (your ask): the expansions' pictures now come in two styles. Choose one in SETTINGS > FINISH, under FACEPLATE ART.

- **GRID** is the neon grid pictures every expansion has had until now.
- **PAINTED** is a painted, concept-art version. NEW EDEN is the first expansion to have one.
  - A storm sky, rain and fog over the town.
  - Wet ground that reflects the searchlights, with the grid kept on it.
  - Dark buildings where neon is kept to a few lamps and fires.
  - Lightning, and a lone watcher caught in a searchlight.
- The choice applies to both the faceplate and the picture behind the preset list.
- An expansion without a painted picture yet keeps showing its grid one.
- The choice is saved on this computer, like the finish.

## 1.54.0

**SFZ ONE-SHOTS** (your ask, for phrase instruments): an SFZ instrument's regions marked `loop_mode=one_shot` now play their whole recording from a tap. Before, PR7-K read the setting but played such regions like any other: letting go of the key cut the phrase short with the AMP's release.

- Let go early and the sample plays on to its end at the level it had reached, through the same filter, effects and output as before.
- Hold the key past the sample's end and it simply ends with the recording.
- Instruments without `loop_mode=one_shot` sound exactly as before.

## 1.53.0

**FACEPLATE ART** (your ask): a new choice in SETTINGS > FINISH, under the finishes.

- **BANK ARTWORK** (as before, and the default): an expansion's preset shows its bank's picture behind the faceplate's glass.
- **THE GRID**: the faceplate always shows THE GRID, the envelopes drawn as walls of light, whatever preset is loaded.

Saved on this computer, so every PR7-K window you open follows it. The sound is unchanged.

## 1.52.0

**The expansions balanced: about 100 presets each where the sounds fit.** Some expansions had grown far past the rest (MACHINE SUPREMACY had 237, SANDSEA 185) while others had barely any. Fourteen of the Zampler packs (or, where a pack suits two places, its presets of some types) have moved from the expansions with the most to ones with few, chosen by theme. No expansion with fewer than 55 presets gave any away.

| Moved | From | To |
|---|---|---|
| Bass Bvrst's basses (66) | MACHINE SUPREMACY | HELLFORGE |
| Bass Bvrst's leads (33) | MACHINE SUPREMACY | SLINGBLADE |
| Electro Titan's keys and instruments (26) | MACHINE SUPREMACY | PSI STORM |
| EDM Blaster (49) | STEEL TITANS | PSI STORM |
| Harmony Of Realms (71) | SANDSEA | SANCTUM |
| Magnificent Seven's leads and basses (60) | CYBERDYNE | LIGHTCYCLE |
| Corrosive (32) and TRNSTR (31) | HARDWIRED | HYPERDRIVE |
| Matriark's leads and keys (46) | DARK DESCENT | HEXTECH |
| Trap Empire (34) | MAESTRO | NEW EDEN |
| Mystic Voices' choir pads and effects (42) | ASCENSION | NEW EDEN |
| Wave Runner II (60) | NIGHTDRIVE | BLOODWAVE |
| Game Of Drones (50) | DUSTFALL | REFRACTION |
| Synth Monsters' effects (23) | PRIME TIME | MELTDOWN |
| Explorer (28) | OFFWORLD | NEGATIVE SPACE |

Now: MACHINE SUPREMACY 112, SANDSEA 114, CYBERDYNE 108, HARDWIRED 103, STEEL TITANS 110, DARK DESCENT 109, MAESTRO 117, NIGHTDRIVE 90, DUSTFALL 98, PRIME TIME 118, ASCENSION 97, OFFWORLD 91; PSI STORM 103, SANCTUM 107, HYPERDRIVE 99, BLOODWAVE 96, NEW EDEN 94, LIGHTCYCLE 94, HELLFORGE 93, HEXTECH 93, MELTDOWN 89, SLINGBLADE 87, REFRACTION 83, NEGATIVE SPACE 73.

- **A moved preset keeps its name**, so your projects, favourites and renames still find it. Its slot number changes, and it now has its new expansion's MACRO 3 (Bass Bvrst's basses have DESTROY in HELLFORGE, for example). At the macro's left each still plays exactly as sampled (tested bit for bit).
- **NEW EDEN** gains its first Zampler presets, with MACRO 3 LOCKSTEP: the brass and leads march in eighths, the choirs and slow sounds in gentle quarters.
- GUNSLINGER, EPIC 88, FINAL DIVIDE and ORIGIN stay as they are: none of the packs here suits a western, a piano bank or FINAL DIVIDE's two sides, and ORIGIN is plain synth waves by design. They'll grow from new packs.

## 1.51.0

**A new expansion, PRIME TIME, with its own signature effect CLOSING IN; and 43 more of your Zampler packs added to the expansions they suit.**

- **CLOSING IN** (in the SIGNATURE slot): a hunter's copy of what you play creeps nearer through each cycle of 1, 2 or 4 bars, in time with the song. Far off, it's quiet, muffled and to one side. As it nears, it grows loud, clear, driven and centred, while your sound ducks a little under it. On the cycle's bar line it strikes, a boom and a crack, then starts again from the other side. There's no strike in silence. Its rack unit has STALK / HUNT / KILL keys, and its page shows an arena from above, the hunter coming in towards YOU. AMOUNT, GROWL and STRIKE can be moved by the mod matrix. At AMOUNT 0 it leaves the sound exactly as it was.
- **PRIME TIME** (PT01-PT141), inspired by a televised manhunt played as a game show. It has three columns: the studio (brass fanfare, the set's glitter, a showtime bass, the game show's organ, applause in sequence, a stinger), the arena (a buzzsaw lead, smoke and searchlights, a chainsaw bass, voltage keys, the hunt's sequence, a flare) and the runner (a lone melody, a haze in exile, a fugitive's bass, a last-chance piano, an escape, a heartbeat). These 18 are our own sounds. After them come all 32 of Zampler's Fat Fatty and 91 of Synth Monsters, played as sampled. **MACRO 3 is CLOSING IN** on every preset, and the bank has its own artwork.
- **Your Zampler packs in the expansions** (each patch plays as sampled, after the bank's own presets, with the bank's MACRO 3 effect sitting at its left, where the recording is heard exactly as it is):

| Expansion | Packs added | Presets added | MACRO 3 effect |
|---|---|---|---|
| ASCENSION | Mystic Voices, Hyper Vox | 66 + 55 | LEGION |
| ATOMIC AGE | Mellotron Orchestra | 51 | NUCLEARSPRING |
| CHROMEFURY | Brute Factor, Tremorrr | 35 + 30 | REDLINE |
| CYBERDYNE | Magnificent Seven | 99 | RELENTLESS |
| DARK DESCENT | Dark Modular, Matriark | 70 + 67 | GEARWORKS |
| DREAMSTATE | The Analogon | 66 | REMNANT |
| DROWNED DECO | Bass Thrill | 67 | SUBMERGE |
| DUSTFALL | Black Hole, Game Of Drones | 80 + 50 | COLOSSUS (as WEIGHT) |
| FINAL DIVIDE | Glamour | 15 | CROSSROADS |
| GAME OVER | LoFi EDM | 42 | CARTRIDGE |
| HIGHNOON | Electric Prophet | 80 | RAGTIME |
| LAST DAY | Pro-8, Prophet-12 | 52 + 1 | SWEEP |
| MACHINE SUPREMACY | Electro Titan, Bass Bvrst | 120 + 99 | JACK-IN |
| MAESTRO | Trap Orchestra, Trap Empire | 99 + 34 | LEGION |
| MELTDOWN | FXplosion II | 48 | INFERNAL (as CORRODE) |
| NEON RAIN | Synth Classics II | 15 | BLACKHOLE (GRAVITY) |
| NIGHT REIGN | Fractured Symphony | 74 | ORNAMENT |
| OFFWORLD | Enter The Overheim, Explorer | 73 + 28 | LEGION |
| PARADOX | Tape Synths | 66 | ECHOES |
| PLAYGROUND | ZA2600 | 62 | FREEZE TAG |
| RONIN | Nordic Nature | 63 | PRESS |
| SEVERED | Ensoniq SQ-1 | 65 | SORT |
| STARCOURT | Synth Classics | 47 | AFTERGLOW (GLOW) |
| STEEL TITANS | Big Room Synths, EDM Blaster | 92 + 49 | WOBBLE |
| STOLEN SKY | Solar Eclipse | 51 | AFTERMATH |
| STOWAWAY | Voices From The Dark, Electro Encounter | 58 + 26 | DILATION |
| SUNTHRONE | Earthen Rituals, House Ignition | 78 + 12 | TALKBACK |
| SUPERPOSITION | Space Trip, Morphologies | 42 + 60 | LEGION |
| UNSPOKEN | Loco Voco Bass | 60 | LEVIATHAN |
| WICKED GAME | Layerz | 69 | RUNNER |

- **No sound twice.** A patch whose recordings another expansion already plays is left out, found by comparing the recordings themselves, so each recording lives in one bank.
- **Names:** patches named after real synths, products, songs, films or characters got names of their own (for example "Telstar" is Satellite Lead), and names another bank already uses got a type word or "II" added (Out of Pitch Keys, Bright Eight Pad, Metallicum Bass II, Otherworld Pad II, Nice And Warm Bass, Collateral Lead II, Power Bass II, Universal Lead II, among others), so every preset name is unique.
- Each of these packs is your own copy, never shipped with PR7-K: a preset waiting for its folder says NEEDS and the pack's name, and plays once you copy the folder into Libraries.
- **Also in this release, from 1.36.1 and 1.36.2** (made on another branch and missing from every release since): CHECK FOR UPDATES reads GitHub's web pages when GitHub's API says it's been asked too often, and the header shows the PR7-K mark alone where the word PARAGON was.

## 1.50.0

**The last two expansions have their new artwork**, both the picture behind the preset list and the one on the front panel, in 3D like the rest: black gloss shapes with glowing neon edges, true perspective and depth. Every expansion's pictures are now in this style.

- **NIGHTDRIVE**: a 1970s fastback from behind on a highway at night, the driver's elbow out of the window, rain, streetlights and their pools on the wet road, an overhead sign gantry, oncoming headlights, light trails and a striped moon over the city.
- **NEGATIVE SPACE**: a grand piano's keyboard close in the dark, one key pressed and lit, the lid and the music on its stand, a beam of light with dust, ghost keys and rings of sound.
- Only the pictures change: no sound, preset or setting is different.

## 1.49.0

**Every expansion now has its new artwork.** The last twenty-four are redrawn, both the picture behind the preset list and the one on the front panel, in 3D like 1.47.0's and 1.48.0's: black gloss shapes with glowing neon edges, true perspective and depth.

- **ATOMIC AGE, HYPERDRIVE, EPIC 88, MAESTRO, HEXTECH, STOLEN SKY, DROWNED DECO, NEW EDEN, GUNSLINGER, MACHINE SUPREMACY, LAST DAY, FINAL DIVIDE, DARK DESCENT, HIGHNOON, ORIGIN, OFFWORLD** are redrawn, each as approved one by one.
- **STEEL TITANS**: two giant machines squaring off in the city, helicopters and searchlights overhead.
- **WICKED GAME**: the maze from above, its walls running to the horizon, a wall sliding shut across the corridor, the clearing's doors glowing.
- **RONIN**: a bay at sunset, a village and an arched bridge on the shore, boats with lanterns, the ship, a castle keep on the hill in front.
- **NIGHT REIGN**: a castle on a cliff under a huge moon, a graveyard of candlelit headstones and a coffin behind iron railings, dead trees and bats.
- **SUNTHRONE**: a woven throne on a stepped dais under a great woven sun, towers with banners, a lane of fire bowls, acacias, a far city and a maglev track.
- **GAME OVER**: a pixel world in blocks: an amp stack and a guitar, a lit path to an open chest of coins, question blocks, a warp pipe, hearts, hills and a castle.
- **SANCTUM**: a candlelit nave of pointed arches down to a stained-glass window with a rose, a pipe organ, pews with candles, a chandelier and banners.
- **CYBERDYNE**: ranks of machines marching at you down a scorched road, a reticle on the nearest, a tracked war machine, gunships, searchlights and a burning skyline.
- Only the pictures change: no sound, preset or setting is different.

## 1.48.0

**Six more expansions have new artwork**, both the picture behind the preset list and the one on the front panel, drawn in 3D like 1.47.0's: black gloss shapes with glowing neon edges, true perspective and depth.

- **DUSTFALL**: the hologram over a walkway above a hazed city, a figure in a long coat, ash and snow falling.
- **SUPERPOSITION**: a man in the corridor of doors, copies of him peeling off either side, doors standing open down the length of it, his reflection in the glossy floor.
- **SEVERED**: one island of desks lit in a vast empty office, a lone worker at his terminal, the way out glowing at the far wall; the title cut in half.
- **SLINGBLADE**: the pyramid of rank in 3D, stepped, lit towards Mars, its capstone glowing, iron rain striking it in sparks; more wolves, Mars's two moons and warships in orbit.
- **PARADOX**: the rock and its cave of rings with a figure at the mouth, pines, the cooling tower with lit windows, a moon and mist, the cave's light and rings on the lake, all mirrored in it.
- **MELTDOWN**: the reactor hall torn open with the light rising out of it, the stack in its lattice, a cooling tower, emergency lights, smoke, power lines, a fire engine by the fence and a figure in a hazard suit.
- Only the pictures change: no sound, preset or setting is different.

## 1.47.0

**Sixteen expansions have new artwork**, both the picture behind the preset list and the one on the front panel, now drawn in 3D in the style of CHROMEFURY's chase: black gloss shapes with glowing neon edges, true perspective and depth.

- **NEON RAIN, HELLFORGE, STARCOURT, SANDSEA, LIGHTCYCLE, LAST LIGHT, HARDWIRED, DREAMSTATE, UNSPOKEN, CYBERSHRINE, STOWAWAY, ASCENSION, REFRACTION, PSI STORM, BLOODWAVE and PLAYGROUND** are redrawn, each as approved one by one.
- **PSI STORM**: a figure close in the foreground with his fist raised to a psychic storm over the city, a pack of motorbikes racing down the highway.
- **BLOODWAVE**: a neon motel at night, a wedge sports car with underglow angled towards you, a man lighting a cigarette, a glowing pool, rain, and old-TV scan lines.
- **NEGATIVE SPACE**'s front-panel picture no longer has a band behind its title.
- Only the pictures change: no sound, preset or setting is different.

## 1.46.0

- **CHROMEFURY has new artwork**, both the picture behind its preset list and its picture on the front panel. The truck is drawn in 3D from a low camera, so its perspective is true: black gloss bodywork with glowing neon edges (pink at the tanker, through red, to orange at the plough), a spiked plough, fire roaring back from its stacks and engine, sand thrown off its wheels and plough, and sparks.
- Behind it a wall of storm towers over the desert, lit from inside by lightning, and pursuers (buggies, a spiked car, bikes) chase it out of the dust.
- Only the pictures change: no sound, preset or setting is different.

## 1.45.0

**Five more Zampler packs, each in the bank it was planned for.**

- **CYBERSHRINE** (96 presets): its 18, then all 34 of **RoboTxtr** and all 44 of **Voxifyr** (robot voices, choirs and talking synths), each as sampled. MACRO 3 SPECTRE: none at the left, so each sounds exactly as sampled there.
- **NIGHTDRIVE** (150 presets): its 18, then **Wave Runner** (72: its other ten patches are the same recordings STARCOURT already has from String Theory, so they're left out) and all 60 of **Wave Runner II**. MACRO 3 HAZE, none at the left.
- **GAME OVER** (84 presets): its 18, then all 66 of **Amiga Flashback**. MACRO 3 CARTRIDGE, none at the left.
- Each needs its pack's folder in PR7-K's Libraries folder: "Zampler RoboTxtr", "Zampler Voxifyr", "Zampler Wave Runner", "Zampler Wave Runner II", "Zampler Amiga Flashback". Without it a preset is silent and its screen says what it needs.
- Names that borrowed real products, characters or titles were changed (Akai and Emu to Sampler, PD Vader to Iron Mask Pad, CMI 6 to Sampler Six, Dark Matter to Black Matter, Undertaker to Gravedigger Bass and a few more). Rename any you like in the preset browser.
- Fat Fatty isn't in yet: it has no bank chosen.

## 1.44.0

**NEGATIVE SPACE: your keepers.**

- **NEGATIVE SPACE** (45 presets): the 7 of its own presets you starred (Hollow Signal, Low Hum, Cold Room, Broken Signal, Soft Felt Piano, Ghost Piano, Hypnotic Motion), then the 38 Model 1978 patches you starred, renumbered NS01-NS45. Each sounds exactly as before. The other 36 are gone.
- Pittsburgh Raw won't be added (your word: the bank has plenty).

## 1.43.0

**NEGATIVE SPACE and CYBERDYNE grow with Zampler packs.**

- **NEGATIVE SPACE** (81 presets): its 18 presets, all kept for now (star the ones you want to keep and the rest can go), then all of Zampler's **Model 1978** (63), each exactly as sampled. Its SY Niceguy is left out: it's the very same recording as LIGHTCYCLE's Niceguy. MACRO 3 CLOSER on every one (the sound of playing up close: nothing at the macro's left). Renamed on the plugin (trademarks, or names another bank already has): Battery Bass, Axe Hero, Brute Lead, Chomper On Acid, Fairy Bell, Droid Chatter, Acid Aunt, Bouncer Lead, Direct Out Lead, Sober Lead, Pianesque Keys. You can rename any of them.
- **CYBERDYNE** (69 presets): its 18 presets, then all 51 of Zampler's **Brute Matrix** (16 leads, 7 pads, 5 effects, 15 basses, 8 keys), each exactly as sampled, with MACRO 3 RELENTLESS (nothing at the macro's left; leads and keys march in 1/16, basses in 1/8, pads and effects on the HEARTBEAT). Renamed: Beasty Bass, Swine In Space, Energy Burst, Ladderheimer, Class Of A11.
- **Analog Titans adds nothing:** every one of its 102 patches is the very same recording as Analog Warrior's, which HARDWIRED already has. Drumz wasn't in either upload.
- They need your own copies in PR7-K's Libraries folder: "Zampler Model 1978" and "Zampler Brute Matrix".

## 1.42.0

**CYBERDYNE, a new expansion, with its own signature effect RELENTLESS; expansions listed A-Z.**

- **CYBERDYNE** (18 presets, CY01-CY18): a war against the machines, three of each kind across three columns (the machines, the resistance, the chase). Leads: Endo Lead, Last Hope, Pursuit Lead. Pads: Chrome Horizon, Ash Lullaby, Burning Sky. Basses: Hydraulic Bass, Bunker Bass, Freeway Bass. Keys: Steel Piano, Campfire Keys, Motel Organ. Arps: Targeting Arp, Signal Arp, Chase Sequence. Plucks: Servo Pluck, Cinder Pluck, Shrapnel Pluck. Each is built from the synth (no samples needed). More presets from Zampler's Analog Titans and Brute Matrix will follow once you upload them.
- **MACRO 3 RELENTLESS** on every CYBERDYNE preset: nothing at the macro's left, then the held notes are struck again in a limping march that stays locked to the bar.
- **RELENTLESS** (the new signature effect, FX page > SIGNATURE): it isn't a sound on top. Each strike is a real new hit of the notes you're holding. PATTERN MARCH (3+3+3+3+4: four even strikes, then a longer step onto the bar line) or HEARTBEAT (3+3+2 twice). STEP 1/16, 1/8 or 1/32. AMOUNT brings the strikes in by thirds: the landings first, then the strike before each, then all of them. ACCENT makes the strikes off the landings softer. LIFT dips the sound just before each strike, so even a held pad is struck. It follows the song's position while the song plays, so it never drifts. AMOUNT, ACCENT and LIFT can be moved by the mod matrix ("FX Relentless").
- **CYBERDYNE's artwork:** the war to come, a ruined city burning, a gunship and the machines marching at you. It's behind the preset list and on the front panel.
- **Expansions are listed A-Z by name** (after banks A-E), on the PRESETS page and when stepping with the PRESET and RIG keys. Nothing about your saved projects or favourites changes.

## 1.41.0

**HARDWIRED rebuilt with Zampler packs, whole.**

- **HARDWIRED** (166 presets): your 11 kept presets (Siren Lead, Acid Line, Razor Riff, Warehouse Haze, Static Choir, Reese Snarl, Cold Steel Bass, Crate Keys, Distortion Organ, Hardcore Arp, Acid Sequence), then all of **Analog Warrior** (92), **Corrosive** (32) and **TRNSTR** (31), each exactly as sampled.
- Left out of Analog Warrior: 18 patches that are the very same recordings as presets already in LIGHTCYCLE, HYPERDRIVE or UNSPOKEN, its Noisy Saw (Corrosive's is the same; that one is kept) and its pad copy of In Space (the lead is kept).
- MACRO 3 as the bank's rule: SCRATCH (a turntablist cutting up what you just played) on the leads and effects, FLIP (a sampler flipping a beat of it) on the pads, basses, keys and drum kits; nothing at all at the macro's left.
- Renamed on the plugin: Inside My Chip, Ladder Boogie, Murmux Keys, Eight Voice Bass, Harpsi Ladder, Planet Bass, Cartoon Mouse (trademarks); TRNSTR's kits without "909" and "BPB" (Kick Selector, Cassette Kit 1...); Sloppy x0x, Retro Tape Lead / Pad, and a word added where another bank has the name (Justice Bass, Power Pad II, Hybrid Bass...). You can rename any of them.
- They need your own copies in PR7-K's Libraries folder: "Zampler Analog Warrior", "Zampler Corrosive" and "Zampler TRNSTR".

## 1.40.0

**LAST LIGHT and SANDSEA rebuilt with Zampler packs, whole; rename factory presets; bigger INSERTS.**

The new way for every bank (your choice): the presets you kept from the bank first, then every patch of the Zampler packs chosen for it, each exactly as sampled, with the bank's MACRO 3. Copies of recordings that live in another bank are left out, so nothing appears twice.

- **LAST LIGHT** (119 presets): your 11 kept presets (Lonely Signal, Wordless Elegy, Cathedral Organ, Horizon Strings, Fading Light, Gravity Well, Felt Memory, Distant Felt, Ticking Clock, Docking, Tesseract), then all of **The Legend** (54) and **Eternal Drones** (54). Left out: Eternal Drones' 20 patches that are the very same recordings as Castor's, Neurobass's or Oasis Of Percussion's, and The Legend's Up To The Sky (the same recordings and settings as its Instant Tech). MACRO 3 GRAVITY (BLACKHOLE's sinking haze) on every one. "Bells From Behind The Moog" is called Bells From Behind (a trademark), and Deep Space is Deep Space Pad (NEON RAIN has a Deep Space).
- **SANDSEA** (185 presets): your 8 kept presets (Desert Cry, Chromatic Reed, E-Bow Strings, Herald Pipes, Monk Drone, Resonator Plate, Ostinato Engine, Fretless Slide), then all of **Harmony Of Realms** (71) and **Oasis Of Percussion** (106). Harmony Of Realms files ten patches twice under two types with the same recordings and settings (Duduk, Fairy Harps, Kalimba...): each is in once. Oasis keeps its copies of other packs' patches, as you decided. MACRO 3 POLYMETER (held notes struck again in 4, 3, 5 and 7 at once) on every one. Renamed on the plugin: Tube Scream, Singing Imps, Imp Monks, Throat Tyrant, Metallic Hit (trademarks), Elven Choir Pad, Mars Mouse, Bursts Pad and Airy Guitar (names already taken).
- They need your own copies in PR7-K's Libraries folder: "Zampler The Legend", "Zampler Eternal Drones", "Zampler Harmony Of Realms" and "Zampler Oasis Of Percussion" (each preset says NEEDS ... until its folder is there).
- An expansion can now hold more than 99 presets (slots LL100, SS185...).

**Rename any factory preset.** Select it on the PRESETS page, type a new name in the name box and press SAVE DETAILS. The new name shows everywhere (the list, the header, the front panel's screen, search) and is remembered in your presets folder (`factory-names.txt`), so it survives updates. Clear the name and press SAVE DETAILS to put the original back. Favourites and saved projects keep finding a renamed preset (each keeps its original name underneath).

**The INSERTS page's five effects are bigger.** Each is now the size four would be, and the page scrolls down to the fifth (LO-FI).

## 1.39.0

**Updates install by themselves, even from Program Files.**

- When PR7-K sits in a folder only an administrator may change (usually `C:\Program Files\Common Files\VST3`), UPDATE used to download and unzip the new version, then leave you to copy it in by hand. Now Windows asks once for permission (the usual "Do you want to allow this app to make changes" prompt) when you press UPDATE; say yes, and the update installs by itself as soon as you close your DAW. A small window named UPDATE waits for that; closing it cancels the update.
- Say no to the prompt and nothing changes: the folder opens as before for copying by hand, and the message says you can press UPDATE again and choose yes.
- This takes effect from the next update on: going to 1.39.0 itself is done by the 1.38.0 updater, so copy it in by hand this one last time.

## 1.38.0

**No more duplicate presets across the expansions.**

- Some Zampler banks hold the very same recordings under the same names, so eight presets were really one sound in two expansions. Each now lives in one bank only:
  - **LAST DAY** keeps Drone Bass, Raw Skin and Gravitas; HEXTECH's copies (Drone Bass II, Raw Skin II, Gravitas Prism) are gone.
  - **LIGHTCYCLE** keeps Monster Pulse and Warmpad; HYPERDRIVE's Monster Pulse Lead and UNSPOKEN's Titan Warmpad are gone.
  - **STARCOURT** keeps Air Stringz Pad, Combined Choir Pad and Atoms of Atoms Synth; HYPERDRIVE's copies are gone.
- HEXTECH now has 47 presets, HYPERDRIVE 36 and UNSPOKEN 46; the rest move up a slot.

## 1.37.0

**New artwork for SLINGBLADE and NEON RAIN, and a stronger hologram for DUSTFALL.**

- **SLINGBLADE** (the preset browser's picture and the faceplate's): the sickle sword, drawn from your reference, now lies on a diagonal behind the title in the title's own colours, its hook breaking out at the top with a glint, the letters cut over it. Mars sits low on the left, partly behind the pyramid; a rain of iron (drop capsules trailing fire) falls across it; the wolves stay at the pyramid's foot. The old blade through the pyramid is gone.
- **DUSTFALL**: the hologram is much stronger: harder scan lines, a wider pink-and-orange colour split, two echoes, a see-through wash of light filling her, a beam rising into her from below, more sparkles and glitches (kept off her face so it stays readable).
- **NEON RAIN**: a new picture, more cyberpunk: the megacity from above at night, towers rising out of a sea of lit windows, flare stacks bursting fire into the smoke, searchlights, hovercars streaking past, all under sheets of rain. On the faceplate the rain falls behind the title. The title is unchanged.
- HARDWIRED was looked at and kept as it was.

## 1.36.2

- **The header shows the PR7-K mark alone**, at the left where the word PARAGON was: PARAGON is off every family app's header (the owner's choice). The plug-in's name (how DAWs find it) and the pedal's badge are unchanged.

## 1.36.1

- **CHECK FOR UPDATES works when GitHub is asked too often.** GitHub answers its update address only 60 times an hour per internet connection, and every Paragon app and plug-in on the computer (and PR7-U, which asks for all of them at once) counts against the same 60, so the check stopped at "GitHub answered 403 (asked too often)". When GitHub's API says no, the newest release is now read from GitHub's web pages instead (its page, its files list, and every newer version's notes from its CHANGELOG.md), which that limit doesn't cover (`Updates.cpp`, the family's copy).

## 1.36.0

**CHECK FOR UPDATES: PR7-K can now tell you when a new version is out, show what's new, and install it for you when you close your DAW.**

- **CHECK FOR UPDATES** (SETTINGS, at the top right of ABOUT) asks GitHub for PR7-K's releases. It says UP TO DATE, or "x.y.z IS READY" with the notes of every version newer than yours, newest first, and three choices: UPDATE, DOWNLOAD ONLY, LATER.
- **A quiet check once a day.** When PR7-K's window opens, at most once a day, it asks by itself. Nothing pops up: if a newer version is out, SETTINGS gets an orange dot, the key reads UPDATE READY, and the front panel's screen says so for a moment. Switch it off with ONCE A DAY beside the key.
- **DOWNLOAD ONLY** downloads the zip into Documents/Paragon/Paragon PR7-K/Updates, with a progress bar and CANCEL, and shows it. A download that's cancelled, fails or comes up short is deleted.
- **UPDATE** downloads and unpacks it, then gets it ready to install. A plug-in can't replace itself while your DAW has it loaded (Windows locks the file), so a small window called "update" waits for your DAW to close, then copies the new `Paragon PR7-K.vst3` over the one your DAW loaded. The screen says "THE UPDATE INSTALLS WHEN YOU CLOSE" and your DAW's name. Nothing restarts by itself: open your DAW again afterwards. Closing the small window cancels the update.
- **Without admin rights** (PR7-K in `C:\Program Files\Common Files\VST3`) it can't copy the files in itself: it says so and opens the unpacked folder, so you can copy the new `Paragon PR7-K.vst3` over the old one with your DAW closed.
- **After an update**, the first time the new version opens it says "UPDATED TO x.y.z", once.
- The update code is the studio's (PR7-S), shared unchanged, so the family's plug-ins all update the same way.

## 1.35.0

**BLOODWAVE rebuilt with your eleven keepers plus 25 patches from Zampler's Synthia; PRESET and RIG keys on the front panel; a smaller opening size.**

BLOODWAVE now has 36 presets:

- **BW01-BW11, kept exactly as approved:** Neon Blade, Fever Lead, Siren Scream, Pink Haze, Night Static, Comedown, Darkgrind Bass, Woozy Keys, VHS Bells, Rampage Arp, Hypno Loop.
- **BW12-BW36, the Synthia patches you starred, each exactly as sampled:** 11 leads (Bright Future, Grittysaw, Leading The Game, Leado, Might And Magic, Power Of Life, Retrooo, Scream And Shout, Sober, Stronghearted, Ultranator), 6 pads (Dreamers Choice, Hollower, Moody, Nelly The Bell, Supermeng, Whistling Ghosts), 7 basses (Baby Got Oomph, Mister Nice, Pumpkin, Rozzboxx, Shut It, Smorgasbord, Sub Urban) and 1 synth (Accord Neon).
- **MACRO 3 RAGE on the Synthia patches:** INFERNAL's parallel distortion (drive, fuzz, a little crush) brought in as you turn it, none at all at the left. The kept eleven keep their own RAGE.
- The Synthia patches need your own copy of Zampler's Synthia: put the "Zampler Synthia" folder in PR7-K's Libraries folder (your presets folder's Libraries). Without it they stay silent and say what they need.

- **PRESET ▲▼ and RIG ▲▼** now sit in a row in the space right of the screen, as in the mock-up you chose. PRESET steps one preset at a time, as the old keys beside the screen did. RIG jumps to the first preset of the next or previous bank (A to E, then the expansions as the browser lists them), going round at the ends.
- **The window opens at 1536 x 864** (it was up to 1824 x 1026), smaller only on a screen too small for that. You can still drag it to any size from 960 x 540 to 1920 x 1080. Where the window appears on screen is chosen by the host app, not the plugin.

## 1.34.0

**UNSPOKEN rebuilt: your twelve keepers plus 35 patches from Zampler's Titanium.**

The bank now has 47 presets:

- **UN01-UN12, kept exactly as approved:** Glass Voice, Distant Call, Signal Tone, Breathing Choir, Circle Drone, Low Mist, Vast Hull, Tidal Swell, Memory Loop (with its version on the piano), Circular Time, Breath Pulse, Hummed Pluck.
- **UN13-UN47, the Titanium patches you starred, each exactly as sampled:** 11 leads (Captain, Classic Ensemble, In Sync With Life, Metallic, Richy Rich, Swarm, Synthetique, Ultraclean, Vintage Mono Lead, Wave On Me, Width Of Pulse), 9 pads (Power Pad, Remember The Time, Soft Glasses, Stalker, Stringer, Synthvoice, Tapemaker, Titan Warmpad, Washed Out), 10 basses (Bazz Stringz, Horrorist, Justice, Metalwerx, Pure Saw Bass, Rawness, Reso Traktor, Short Bursts, Vanilla Sky, Virtual Analog) and 5 synths (Destruction, Moodmaker, SQ-True, Scary Chord, Chip Pal).

**MACRO 3 stays LEVIATHAN** on all of them: a vast wordless voice singing beneath your notes. At the macro's left each Titanium patch sounds exactly as you starred it, which a test checks bit for bit.

Five names changed on the plugin. Classic Solina, Vintage SH-2 and Sid Pal carried makers' names, so they are now Classic Ensemble, Vintage Mono Lead and Chip Pal. Warmpad and Pure Saw were already taken in other banks, so they are now Titan Warmpad and Pure Saw Bass.

The Titanium presets need your own copy of the bank: put the **Zampler Titanium** folder in PR7-K's Libraries folder. Without it they're silent and say NEEDS TITANIUM.

The other six presets of the old bank are gone.

## 1.33.0

**REFRACTION rebuilt: your eight keepers plus 25 patches from Zampler's Alchemist.**

The bank now has 33 presets:

- **RF01-RF08, kept exactly as approved:** Refraction, Mirror Voice, Prism Veil, Overgrowth, Spore Drift, Bloom Keys, Fungal Kalimba, Bloom Formant, each with its own MUTATE on MACRO 3 as before.
- **RF09-RF33, the Alchemist patches you starred, each exactly as sampled:** 5 leads (Double Oh Fun, Heavy Synth, Midnight Feeling, Sly Is Watching, Vanilla), 11 pads (Cloudy Pad, Drifffffter, Falling Stars, Hollow Glass, Noise Gof, Pulse Pulse Pulse, Pure Eighties, Starlight, Strange Phases, These Damn Flies, Zyclops Cycle), 1 FX (Mothermodder), 3 basses (Bowed Future, Raspy Unit, Rusty) and 5 synths (Bed Time Tones, Dream Of Being Awake, During The Rain, Matrix Blopper, Sprinkles).

On the Alchemist presets **MACRO 3 is PRISM**, your choice: echoes that climb in pitch as they repeat, like light splitting through a prism. At the macro's left each patch sounds exactly as you starred it, which a test checks bit for bit. MACRO 1 ECHO and MACRO 2 SPACE are as on the other Zampler banks.

The Alchemist presets need your own copy of the bank: put the **Zampler Alchemist** folder in PR7-K's Libraries folder (inside your presets folder). Without it they're silent and say NEEDS ALCHEMIST.

The other ten presets of the old bank are gone.

## 1.32.0

**The faceplate shows each expansion's own picture.**

With the rack hidden, the lower half of the SYNTH page (where THE GRID draws the envelopes) now shows the bank's picture whenever an expansion's preset is loaded, laid out wide for that panel:

- **On the left:** the bank's title, in its own font and style, as large as the panel allows.
- **On the right:** the heart of the bank's approved picture.
- **Across the panel:** the scene's own sky, stars and grid floor.

SLINGBLADE has its own layout, the one you approved: a big, crisp Mars in the middle of the sky, the pyramid, blade and wolves on the right. All 48 expansions have one. PLAYGROUND's red glare is kept to its scene, MACHINE SUPREMACY's title stands on two lines, and FINAL DIVIDE shows both sides of its crossroads.

When you move to a preset of another bank, its picture fades in over a quarter of a second (and THE GRID fades back the same way).

Your own banks A to E, and unsaved sounds, keep THE GRID with its envelopes and sparks. Showing the rack is unchanged.

## 1.31.0

**SLINGBLADE's artwork, redrawn.**

The mock-up you approved, exactly: the great curved blade as before, the headframe's wheel and the pistons gone. Behind the blade, a pyramid of rank in line work only, its tiers stepping up from a broad base, the upper ones cut into triangles, its apex glowing. Behind that, Mars rising in a starry sky beside the title. At the pyramid's foot, wolves silhouetted in reddish pink, the nearest one howling.

The other 47 pictures are unchanged.

## 1.30.0

**Artwork for batch 6: every expansion now has its own picture.**

The mock-ups you approved, exactly:

- **OFFWORLD**: an alien plain on the grid under a ringed planet rising, two small moons, a colony of domes and spires, a shuttle climbing away on a trail of light; a wide 1970s title.
- **STEEL TITANS**: two giant machines of our own squaring off in a city at night, one lit pink, one orange: a lunging punch met by a raised forearm, sparks and lightning where they meet, towers and smoke behind, low buildings round their feet; a heavy condensed title.
- **WICKED GAME**: a vast walled maze seen from above at dusk (our own layout), towering ivy-hung walls round a grassy clearing with a fire and a lookout, one great door open with light spilling out and a runner heading in; the title in a maze typeface.
- **RONIN**: a castle keep against a red sun with cranes flying across it, a mountain behind, a village of tiled roofs and lanterns, a torii gate in the bay among woodblock-print waves, a foreign ship with its lanterns lit, a cherry branch, and on the hill a swordsman by a stone lantern, a windswept pine and plain war banners; a brush-cut title.
- **NIGHT REIGN**: a vampire's castle on a cliff, its windows and rose window burning blood red, bats swarming across the moon, red mist, empty battlements in front and a graveyard below with a coffin standing open and glowing; a gothic title.
- **SUNTHRONE**: a throne on a stepped dais under a great sun disc patterned like woven cloth, flared towers either side, a maglev arc, acacia trees on the savanna; a geometric title.
- **GAME OVER**: a pixel world: stepped hills and clouds, a life bar of hearts, coins, a treasure chest, an amp stack and an electric guitar standing on brick ground, a castle far off; a pixel title.
- **SANCTUM**: a candlelit stone nave of pointed arches going back to a tall stained-glass window, shafts of its light through the incense, rows of hooded figures, candles on their stands; an uncial title.

Batches 1 to 5 are unchanged.

## 1.29.0

**Artwork for batch 5: forty expansions now have their own picture.**

The mock-ups you approved, exactly:

- **GUNSLINGER**: high noon on the plain: the sun high over the mesas, a frontier town on the horizon (false fronts, a water tower, a church steeple), heat haze and cacti; a wanted-poster title.
- **MACHINE SUPREMACY**: a rain-soaked neon street at night, towers covered in signs and windows, cables overhead, and at its end a colossal sentinel machine rising behind the buildings, its eye slit burning red; the wet street reflecting it all; a heavy block title.
- **LAST DAY**: a sealed 1970s city of the future: domes joined by tubes and a monorail, a glowing sun-disc over a pyramid, ruins overgrown outside; a squared retro-future title.
- **PLAYGROUND**: a children's playground made evil: a blood-red sky, a barbed-wire fence with crows, a watchtower's searchlight, a swing hanging from a broken chain and another moving on its own, a cracked slide into a black pit, a tilted merry-go-round, the red light glaring, and far out of reach a clear piggy bank full of money hanging on a chain; a rounded title dripping red.
- **FINAL DIVIDE**: heaven against hell at a crossroads: dawn farmland on one side, on the other a hellish casino city under a red sky with smoke, flames, a blood moon and a welcome sign reading SIN CITY; an old engraved title.
- **DARK DESCENT**: a buried silo cut away, floor after floor going down into the dark, a spiral stair through them and a lone figure with a lamp; a terminal title.
- **HIGHNOON**: the old West from the operators' side: a control room at night, the moonlit mesas under the lattice of a dome through its window, and on the table the frontier town as a glowing hologram model (contour-line land, mesas, the street, a railroad and train, a rider still being made), two operators silhouetted against it; a clean technical title breaking into scan lines.
- **ORIGIN**: back to where it began: the grid, a horizon and one perfect saw wave of light running across it, its echoes stacked behind it like unison voices; a clean, simple title.

Batches 1 to 4 are unchanged. The rest of the expansions follow once you approve their mock-ups.

## 1.28.0

**Artwork for batches 3 and 4: thirty-two expansions now have their own picture.**

1.27.0 (batch 3) was never published on its own; it's in this release. Batch 3: PSI STORM, BLOODWAVE, DUSTFALL (its giant hologram traced from a free Pexels photo), SUPERPOSITION, SEVERED, SLINGBLADE, PARADOX and MELTDOWN, as described under 1.27.0 below.

Batch 4, the mock-ups you approved, exactly:

- **ATOMIC AGE**: the bright 1950s future: a space-age diner with a boomerang roof and a starburst sign, a needle tower crowned by an atom, a flying saucer, a rocket on the horizon; a rounded retro title in chrome stripes.
- **HYPERDRIVE**: the jump to light speed as a trance drop: stars streaking from a blazing point, rings of a tunnel rushing past, a deck's grid below; a bold neon title.
- **EPIC 88**: a concert grand side-on, alone on a dark stage under one spotlight, its lid raised, light rising off the strings; a heavy serif title.
- **MAESTRO**: the conductor from behind, baton raised, the orchestra fanned out before him in arcs of stands and bows; a decorative Roman title.
- **HEXTECH**: a glowing hexagonal crystal in a brass ring between turning gears, gilded spires above, chimneys below; an engineered neon title.
- **STOLEN SKY**: a perfect suburb under a false sky of painted panels inside the mountain, one panel fallen out to show the dark rock, a lone figure by the picket fence; a light, friendly title.
- **DROWNED DECO**: art deco towers under the sea, a great deco arch with a sunburst, light falling through the water, bubbles, a diver's lamp; a thin deco title.
- **NEW EDEN**: the church and the regime: a cathedral with its rose window, banners with a winged emblem, watchtowers' searchlights crossing above, ranks of soldiers with rifles, guards at the doors, barbed wire in front; a heavy stencil title.

Batches 1 and 2 are unchanged. The rest of the expansions follow once you approve their mock-ups.

## 1.27.0

**Artwork for the next eight expansions: batch 3.**

These are the mock-ups you approved, exactly:

- **PSI STORM**: a city at the end of a night highway under a psychic storm: a blazing orb in rings of light, lightning forking down to the towers, a lone figure raising a hand to it; a squared neon title.
- **BLOODWAVE**: Florida, 1989, after midnight: a two-storey motel under its MOTEL / VACANCY sign, palms, a low moon, a long car out front, VHS tracking lines slipping through it; a hot-pink brush script with a red ghost beside it.
- **DUSTFALL**: a giant hologram of a woman leaning over the hazy city, her hand reaching down to a lone figure on a walkway, scan lines, colour-split edges, an echo, light streaking through her and glitches as she flickers. She is traced from a free photo (Pexels, whose licence allows changing a photo and using it in a product), not drawn from the film; a thin, widely spaced title.
- **SUPERPOSITION**: a corridor of frames running to a point of light, one door ajar, the same figure standing there three times; the title doubled.
- **SEVERED**: a vast empty office floor, fluorescent panels overhead, one island of four desks with glowing terminals; a typewriter terminal title.
- **SLINGBLADE**: a great curved blade standing point-down in a mine's forge light, its edge white-hot, sparks where it meets the ground, a headframe wheel and pistons behind; heavy industrial letters in hot metal.
- **PARADOX**: a dark pine forest, a cave in the rock with a glowing door of rings at its heart, a cooling tower rising behind the rock with its top behind the title, all of it (the title too) mirrored in a still lake.
- **MELTDOWN**: a power station broken open at night, a column of light rising from it, a tall banded stack, a fence and a radiation sign in front, the air full of specks; a bold stencil title.

Batches 1 and 2 are unchanged. This batch adds about 1.1 MB to the plugin. The rest follow once you approve their mock-ups.

## 1.26.0

**Artwork for the next eight expansions: batch 2.**

These are the mock-ups you approved, exactly:

- **NEGATIVE SPACE**: a piano's keys running away into the dark, one key lit, dust in a single beam of light; a thin, airy title.
- **NIGHTDRIVE**: a highway at night, the road's dashes racing to the skyline, streetlights passing, tail lights ahead under a low moon; a hot-pink neon script.
- **UNSPOKEN**: from inside a dark chamber, a vast glass wall of tall panes, a huge shape half seen in the glowing mist beyond it, a lone figure with a hand raised to the glass. This one is painted, with soft mist, as you chose; the others are line art.
- **CYBERSHRINE**: a great machine ring over a city of glyph-signed towers, cables hanging from it, a calm android face of light inside with its eyes glowing, and a lone figure on a rooftop looking up. Inspired by the layout of the poster you sent; nothing taken from its character.
- **STOWAWAY**: a ship's dark corridor of ribs, steam, a motion scanner's sweep with something on it, getting closer.
- **CHROMEFURY**: a war rig charging across the desert under a lightning storm: long-nosed cab, spiked ram, twin stacks throwing fire, a spiked tanker; a rough, rusted title.
- **ASCENSION**: ancient spires under a vast ring arching across the sky, a beam of light rising from the tallest; carved letters.
- **REFRACTION**: a shimmering dome over a forest of crystal trees, light split into bands, the title split into three colours as light through a prism.

Batch 1's eight pictures are unchanged. This batch adds about 1.1 MB to the plugin. The next eight follow once you approve their mock-ups.

## 1.25.0

**The expansions get their own artwork in the preset list: batch 1, the first eight banks.**

The empty space between the presets' names and their tags now shows a picture for the expansion you're browsing, in the Tron look, with the bank's name as its title in a font that suits it. These are the mock-ups you approved, exactly:

- **NEON RAIN**: a rain-soaked neon city, the title a neon sign with one letter half lit.
- **HELLFORGE**: a horned stone gate over a burning ring of runes, lava pouring out across the grid, spiked towers; the title in heavy forged metal.
- **STARCOURT**: a striped 80s sun on the grid, neon star signs and palms; a chrome-striped title.
- **SANDSEA**: glowing dunes and a colossal statue against a red sun; carved letters.
- **LIGHTCYCLE**: two light trails racing across the grid; squared digital neon.
- **LAST LIGHT**: a black hole's glowing ring over a lone figure on a planet's edge; a thin elegant serif.
- **HARDWIRED**: falling code parting into a corridor that leads to a door of light; a terminal title with a cursor.
- **DREAMSTATE**: a city on the floor and another hanging from the ceiling, an endless staircase between them; a thin dream font.

The picture stays put while the list scrolls, and fades out before the names and tags so they read as before. Banks A-E and All Banks show the plain list. The pictures are made by a script in the repository (with free, open-licence fonts) and added as images, about 140 KB a bank: this batch adds about 1.1 MB to the plugin. The other expansions follow, a batch at a time, as you approve them.

## 1.24.0

**GRAND CINEMA becomes EPIC 88: one piano bank, thirteen of its cinematic pianos kept, then 17 pianos from your Zampler Patched Grand. MACRO 3 is still BLOOM.**

- **EP01-EP13, the thirteen you kept**, exactly as you approved them: Lone Melody, Octave Theme, Halo Lead, Piano Over Strings, Reverse Swell, Cathedral Air, Low Drone Piano, Intimate Felt, Concert Hall Grand, Epic Grand, Rising Ostinato, Cascading Light and Detuned Upright. Each still plays the Salamander Grand once it's downloaded, and PR7-K's own piano until then. Trailer Boom, Muted Ostinato Bass, Tension Pulse, Prepared Grand and Muted Grand are gone.
- **EP14-EP30, the 17 Patched Grand pianos you starred**, each exactly as it was sampled, with the echoes and reverb on (MACRO 1 ECHO, MACRO 2 SPACE), as in every Zampler bank. They need your own copy: put the folder "Zampler Patched Grand" in PR7-K's Libraries folder. Without it they're silent and say NEEDS PATCHED GRAND.
- **MACRO 3 BLOOM on all 30**: the piano's strings ringing along and a hall opening out. At the macro's left it adds nothing at all, so every preset is exactly as you starred or approved it, checked bit for bit.
- **Names on the plugin**: the "PI" prefix is left off. Four names were already taken in other banks and gain "Piano": Plucky Piano, Prepared Piano, Synthesized Piano, Vintage Piano. The files keep their names.

- **DROWNED DECO rebuilt: five of its own presets kept, then 21 basses from your Zampler Neurobass. MACRO 3 is still SUBMERGE.**
  - **DD01-DD05, the five you kept**, as you approved them: Chandelier Strings, Flooding Halls, Abyssal Choir, Trench Drone and Sonar Sweep. Chandelier Strings and Abyssal Choir still play the Sonatina orchestra once it's downloaded. The other thirteen are gone.
  - **DD06-DD26, the 21 Neurobass basses you starred**, each exactly as it was sampled, with the echoes and reverb on. They need your own copy: the folder "Zampler Neurobass" in PR7-K's Libraries folder. Without it they're silent and say NEEDS NEUROBASS.
  - **MACRO 3 SUBMERGE on all 26**: the sound sinking under water. On the basses the water is darker and narrower. At the macro's left it adds nothing at all, checked bit for bit.
  - **Names**: the "BS" prefix is left off. Alpha Animal was already PSI STORM's name (a different patch), so here it's Alpha Animal Bass.
- **Fixed: a moment of hiss when leaving a preset that uses LO-FI.** A preset with LO-FI on and its NOISE at 0 (GRAND CINEMA's Detuned Upright was one), followed by a preset that doesn't use LO-FI, gave a split second of quiet hiss (about -55 dB): NOISE went back to its default as LO-FI faded out. LO-FI now adds no hiss once it's switched off.

## 1.23.0

**TWIN SPIRES becomes HEXTECH: seven of its own presets kept, then 43 patches from your Zampler Trickster, with MACRO 3 still OVERCHARGE.**

- **HX01-HX07, the seven you kept**, exactly as you approved them: Spire Fanfare, Fuse Lead, Toxic Fog, Blue Glow Choir, Salon Harpsichord, Heartbreak Piano and Gear Pluck. Spire Fanfare, Salon Harpsichord and Heartbreak Piano still play the Sonatina orchestra's trumpets, harpsichord and grand once it's downloaded. The other eleven of the old bank are gone.
- **HX08-HX50, the 43 Trickster patches you starred**: 16 leads (toy pianos, pocket keyboards, brass, bells), 5 pads, 1 effect, 12 basses and 9 synths. Each is exactly as it was sampled, with the echoes and reverb on (MACRO 1 ECHO, MACRO 2 SPACE), as in every Zampler bank. Like the others they need your own copy: put the folder "Zampler Trickster" in PR7-K's Libraries folder. Without it those presets are silent and say NEEDS TRICKSTER.
- **MACRO 3 OVERCHARGE on all 50**, as before: crystal tones over your notes, then, past halfway, the overload's burn and bursts. Pads get more glow, basses less; the settings are the same as PSI STORM's. At the macro's left it adds nothing at all: every preset is exactly as you starred or approved it, checked bit for bit.
- **Names on the plugin**: the type prefixes (LD, PD, KY, BS, SY, FX) are left off. The keyboard model codes and two makers' names are taken out:
  - Casiopaya 3-8 [MA120] are Pocket Lead 3-8.
  - Celesta, Piano, Honky Piano, E-Piano and Electric Piano lose [SHS10] / [SA10], becoming Keytar Celesta, Mini Piano, Mini Honky Piano, Mini E-Piano and Keytar Electric Piano.
  - Radias Ring Bass is Ring Bass.
  - Brass is Brass Lead.
  - "1 Welcome" and "2 BS Your Last Wish" are Welcome and Your Last Wish.
- **Three of your picks are the very same recordings as LAST DAY's**: Drone, Raw Skin and Gravitas - Prism. Zampler put them in both Castor and Trickster, and their files match byte for byte. They're in both banks, named Drone Bass II, Raw Skin II and Gravitas Prism here. Say if you'd rather drop the copies.

## 1.22.0

**NEON RAIN rebuilt: seven of its own presets kept, then 38 patches from your Zampler Alpha Juno, and MACRO 3 is now GRAVITY.**

- **NR01-NR07, the seven you kept**, as you approved them: Brass Requiem, Smoke And Reeds, Ion Mist, Memory Strings, Distant Thunder, Night Shift Keys, Skyline Sequence. The other eleven of the old bank are gone.
- **NR08-NR45, the 38 Alpha Juno patches you starred**: 6 leads, 14 pads, 2 effects, 9 basses and 7 synths, each exactly as it was sampled, with the echoes and reverb on (MACRO 1 ECHO, MACRO 2 SPACE), as every Zampler bank. Like the others they need your own copy: put the folder "Zampler Alpha Juno" in PR7-K's Libraries folder; without it those presets are silent and say NEEDS ALPHA JUNO.
- **MACRO 3 GRAVITY on all 45, in place of STORM** (your word). It's BLACKHOLE, LAST LIGHT's effect: turned up, the sound freezes into a haze behind you that slowly sinks and fades (pads and effects a longer, bigger haze; basses a short, dark one). At the macro's left it adds nothing at all: every preset is exactly as you starred or approved it, checked bit for bit (the seven kept ones included: their old MACRO 3 jobs, GROWL, BRASS and so on, still ride along with GRAVITY as they did with STORM). DOWNPOUR itself stays in the SIGNATURE slot.
- **Names on the plugin**: the files' type prefixes (LD, PD, BS, SY, FX) left off; a trademark and two people's names taken out: Nord Chorus is Chorus Lead, Moogy I-III are Ladder Bass I-III, Vangelic is Angelic Pad, Froese is Berlin Keys. Floating and Silk Strings were already taken (Floating Pad, Silk String Pad); Sweep Pad 1 is Sweep Pad. The files keep their names.
- **SFZ files that name their samples in different letter case** now load on Linux too (Alpha Juno's programs ask for ".WAV" where the files are ".wav"; Windows never minded).

## 1.21.0

**The insert drives and DOMINION made lighter, at your word: their maths changed very slightly, far below hearing.**

1.20.0 sped up everything that could go faster with the sound bit for bit the same. What was left heavy, the five circuit drives on the insert buses and DOMINION, could only go faster by changing how exactly they work their sums out. You said yes, so this does, each change measured against the old sound on held chords in the plugin and on chords from quiet to loud with every knob range in a test bench.

- **ABYSS about half the work, COSMONAUT and RABID about 45% less, CHIMERA about a quarter less.** Each solves its diodes (and COSMONAUT its transistors) every sample at 8x (4x) the rate by Newton's method: guess, measure how wrong the guess is, correct, repeat. Two changes. The first guess is now where the last two samples were heading, not where the last one ended, held to a small move so a bad guess costs at most one more step. And the solving stops once a correction is under a microvolt (it went on to a thousandth of that): each step doubles the digits that are right, so what's left after a microvolt step is about a hundred-thousandth of a microvolt. About two steps a sample instead of three or four. And the op-amps' swing curve (ABYSS, CHIMERA, COSMONAUT), which called the maths library's slowest function up to three times a sample, is read from a table with a smooth curve between its points, within a billionth of the formula. The sound: the difference from 1.20.0 measures 158 to 180 dB under the sound (16-bit audio's own noise is 96 dB under), the same level and spectrum to four decimal places.
- **DOMINION 17% lighter (L/R), 30% (M/S).** Its bells overlap, so each one's cut is worked out from all its neighbours', about 35,000 multiply-adds every 32 samples, each waiting on the one before: that's now added up in four running parts at once. And both channels now go through each of its up to 120 bells together, two numbers worked on at once; the sound also stays in double precision from the first bell to the last instead of being rounded to single precision between bells. The difference from 1.20.0: 117 to 136 dB under the sound (it's the rounding taken out).
- **HALO about 10% lighter**, the solving stopping at a tenth of a millivolt. HALO is a special case, and here's the honest picture: on loud or bright notes its solver doesn't always settle (the junk noted before, offered as a fix and not done), and that makes its output unrepeatable to the sample: changing its input by a millionth of a millionth already moves its output by 20 to 80 dB under the sound. The change measures the same as that nudge: the same level within 0.01 dB and the same spectrum within 0.1 dB. On quiet notes it settles on, the difference is over 150 dB down. Making HALO really fast means fixing that settling, which changes its sound (the junk would go): yours to decide.
- Nothing else changed: the other 33 sounds in the speed tests render bit for bit as in 1.20.0. AEON, which shares the swing curve, keeps the formula.
- What I can't do here is listen. The measurements say these are far below anything audible, but it's worth a play of a driven preset or two.

## 1.20.0

**An optimization pass: lighter on CPU, and every sound exactly as it was.**

The same rule as the earlier speed passes: nothing may change what you hear, not by a single bit. Each change does exactly the same sums in exactly the same order; only work that was repeated or made to wait is gone. To prove it, 40 renders of heavy sounds (every heavy effect on its own, the insert drives, the Zampler-style sampled set-up and three factory presets) came out byte-for-byte identical before and after.

- **NUCLEARSPRING about 40% lighter.** Its six springs each pass through 40 all-pass stages, and each stage waits for the one before. They used to run one spring after another; now all six step through the stages together, so the processor works on them at the same time.
- **The pitch shifter 8-15% lighter** in everything that uses it: LIGHTTRAIL, REDLINE, CROSSROADS, OVERCHARGE, COLOSSUS and the DELAY's pitch modes. When it looks for where to splice, it compares about 320 samples for each possible jump; it now scores four jumps at once instead of one after another.
- **HALO about 10% lighter.** Its circuit solver rebuilt the resistors' and capacitors' part of its equations on every step, up to 12 times a sample at 8x oversampling. It's now built once a sample, from the same numbers.
- **The REVERB about 5% lighter.** Delay lengths and rates that only change once a block are no longer worked out again at every sample.
- **The LIMITER a little lighter.** It found its place in its look-ahead buffers with eight 64-bit divisions a sample, per side, at up to 8x the rate; those are now counters that wrap. AEON's buffer lost its division too.
- **What's still heavy, and why:** the insert drives (HALO about 33% of a core with a chord held, COSMONAUT and ABYSS about 15%, CHIMERA 11%, RABID 9%) and DOMINION (6-9%). They solve their circuits' transistors and diodes with exponentials every oversampled sample, and making them much faster means changing that maths, which changes the sound, however slightly. I haven't done that without asking you. I also tried reordering DOMINION's filters: the sound came out the same, but it was slower, so it was put back.
- The timings on this machine vary by about 5% from run to run, so the percentages are the best of several runs each.

## 1.19.0

**LAST DAY rebuilt: the seven presets you kept, then your Castor patches.**

- **LAST DAY** (LD01-LD34) starts with the seven old presets you kept, exactly as they were: Golden Glide, Pursuit Sync, Overgrown Sunrise, Pleasure Pulse, Pedal Drone, Sample And Hold and Berlin Run (LD01-LD07). After them come the 27 patches you starred from Zampler's Castor (LD08-LD34), each exactly as it was sampled, with the DELAY and REVERB on: 2 leads, 8 pads, 1 effect, 2 atmospheres, 8 basses and 6 synths. The other 11 old presets are gone, with the orchestra versions of String Machine, Tape Choir and Ruin Harp.
- **MACRO 3 is still SWEEP**, the bank's resonant analogue sweep locked to the song (slower on the pads and atmospheres, lower and quicker on the basses). On the Castor presets it sits at 0 and changes nothing at the macro's left, so each preset is the patch exactly as you starred it; the test that requires that sample for sample now covers LAST DAY too (checked on your real samples). MACRO 1 is ECHO, MACRO 2 SPACE.
- **Names:** Castor's file names end in a second word after a dash (" - Photone", " - The Beast", " - Carbon" and so on). I've left those off the plugin, because I can't tell whether they're other products' names. Where the name alone was too plain I added a word: Fire Lead, Deep House Pad, Dream Drone, Road Drone, Drone Bass, Jazzy Bass, Saw Bass. "Fallout" is the title of a game series, so that pad is Ash Fall. The files keep their names.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "Zampler Castor" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there those 27 presets are silent and PR7-K says NEEDS CASTOR; the seven kept presets play as always.
- I can't listen here: the levels are the ones measured for the audition presets you starred.

## 1.18.0

**SANCTUM, a new expansion: your Aenigma patches.**

- **SANCTUM** (SN01-SN36) is the 36 patches you starred from Zampler's Aenigma, each exactly as it was sampled, with the DELAY and REVERB on: 4 leads, 23 pads, 3 atmospheres, 4 basses and 2 instruments (Bells Of Perception and Harmony, filed as keys). It's a bank of its own, after GAME OVER; no other bank changed.
- **MACRO 3 is SPECTRE**, as you chose: a breathy ghost of the sound following it, keeping its vowel and brightness but not its pitch. At the macro's left SPECTRE sits at MIX 0 and adds nothing at all, so each preset is the patch exactly as you starred it; the test that requires that sample for sample covers SANCTUM too (checked on your real samples). Turned up it's a whisper on the leads, pads and bells, a little larger on the pads, and louder and higher on the basses (most of a bass sits below the ghost). MACRO 1 is ECHO, MACRO 2 SPACE.
- **Names:** "Nothing Else Matters" (a famous song's title) is Nothing Else, "Avengers Revenge" (a film trademark) is Revenge Bass, and two spellings are put right: Ancient Nightlife, Connoisseur. The files keep their names. "Aenigma" isn't the bank's name on the plugin because it echoes a band's: SANCTUM is your choice.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "AENIGMA" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there the presets are silent and PR7-K says NEEDS AENIGMA.
- I can't listen here: the levels are the ones measured for the audition presets you starred.

## 1.17.0

**STARCOURT rebuilt: the five presets you kept, then your String Theory patches.**

- **STARCOURT** (SC01-SC50) starts with the five old presets you kept, exactly as they were: Arcade Hero, Basement Glow, Polysynth Dream, Lantern Keys and Rising Arp (SC01-SC05). After them come the 45 patches you starred from Zampler's String Theory (SC06-SC50), each exactly as it was sampled, with the DELAY and REVERB on: 38 pads and 7 synths. None of the Nord keys. The other 13 old presets are gone.
- **MACRO 3 is still GLOW**, the bank's AFTERGLOW: the glow of an old polysynth (each note a little its own, drifting, through an ensemble and onto tape). On the String Theory presets it sits at 0 and adds nothing at all at the macro's left, so each preset is the patch exactly as you starred it; the test that requires that sample for sample now covers STARCOURT too (checked on your real samples). MACRO 1 is ECHO, MACRO 2 SPACE.
- **Names:** three String Theory patches are the very same recordings as HYPERDRIVE's (Zampler put them in both packs), so they're called Air Stringz Pad, Combined Choir Pad and Atoms of Atoms Synth here. Its Warmpad is a different recording from LIGHTCYCLE's Warmpad: String Warmpad. "Brass" is String Theory Brass, and "String Machine" (LAST DAY has one) String Machine Pad. Trademarks are taken off the plugin: Akai 05 is Sampler 05, Boards Of Solina is Ensemble Boards, and the three Mellotrons are Tape Strings 300B, Tape Flute and Tape Violins. The files keep their names.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "Zampler String Theory" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there those 45 presets are silent and PR7-K says NEEDS STRING THEORY; the five kept presets play as always.
- I can't listen here: the levels are the ones measured for the audition presets you starred.

## 1.16.0

**HYPERDRIVE rebuilt on your own copy of Zampler's Trance Future; HYPERJUMP and NAVICOMPUTER removed.**

- **HYPERDRIVE** (HD01-HD40) is now the 40 Trance Future patches you starred after playing all 101, each exactly as it was sampled, with the DELAY and REVERB on: 21 leads, 6 pads, 10 basses and 3 synths. None of the arps. The old space-opera presets, and their orchestra and piano versions, are gone.
- **MACRO 3 is ECHOES**, as you chose from the SIGNATURE list: what you played comes back in time with the song (a beat later on the leads and synths, two beats on the pads and basses, with a few quieter echoes of echoes). At the macro's left ECHOES sits at MIX 0 and adds nothing at all, so each preset is the patch exactly as you starred it. The test that renders every Zampler preset with and without its MACRO 3 effect, and requires the two to match sample for sample, now covers HYPERDRIVE too (checked on your real samples). MACRO 1 is ECHO, MACRO 2 SPACE.
- **HYPERJUMP and NAVICOMPUTER are removed**, at your word: no preset used them once the old HYPERDRIVE went. They're gone from the SIGNATURE slot and the plugin, as LIGHTSPEED was. A project that had one switched on opens without it. Every other sound in PR7-K is unchanged (14 test renders came out byte-identical to before).
- **Names:** "Kung Fury" (a film's title) is called Kung Fu Bass. "Monster Pulse" is called Monster Pulse Lead, because LIGHTCYCLE already has a Monster Pulse. In fact it's the very same patch: Zampler put it in both Starwave and Trance Future, so the two presets sound the same. The files are unchanged.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "Zampler Trance Future" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there the presets are silent and PR7-K says NEEDS TRANCE FUTURE.
- I can't listen here: the levels are the ones measured for the audition presets you starred.

## 1.15.0

**SLINGBLADE rebuilt on your own copy of Zampler's Death To The Kore.**

- **SLINGBLADE** (SB01-SB54) is now the 54 Death To The Kore patches you starred after playing all 128, each exactly as it was sampled, with the DELAY and REVERB on: 12 leads, 3 pads, 9 effects, 6 plucks, 6 vocals, 3 basses, 3 synths and 12 extras. None of the kicks. The old SLINGBLADE presets are gone.
- **MACRO 3 is still WAH**, as you asked, with one change so your "exactly as starred" rule holds: before, every SLINGBLADE preset ran through the wah all the time. Now the wah rests at MIX 0, so at the macro's left you hear only the patch. Turning MACRO 3 up fades the wah in (to 75%, keeping some of the dry sound, which the old bank needed too) and rocks the pedal from heel to toe. Basses use the wah's LOW range; pads, effects and vocals WIDE; the rest CLASSIC. A test renders every preset as loaded and again with no wah or bus at all, and requires the two to match sample for sample (checked on your real samples too). The old bank's MACRO 3 also pushed a shaper's drive and the filter's resonance; these patches play with neither, so only the wah is kept. MACRO 1 is ECHO, MACRO 2 SPACE.
- **The wah's MIX can now be moved by the macros and the mod matrix** (on all four insert buses), which is what lets MACRO 3 fade it in.
- **Names:** "S1000" (a sampler's model name) is dropped from the extras ("Bad One", "Brazzl"...), "Formula1" is called Grand Prix, and "Bells" is Pluck Bells (another bank has a Bells). The files are unchanged.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "Zampler Death To The Kore" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there the presets are silent and PR7-K says NEEDS DEATH TO THE KORE.
- I can't listen here: the levels are the ones measured for the audition presets you starred.

## 1.14.0

**PSI STORM rebuilt on your own copy of Zampler's Polar Fox.**

- **PSI STORM** (PS01-PS28) is now the 28 Polar Fox patches you starred after playing all 74, each exactly as it was sampled, with the DELAY and REVERB on: 11 leads (Alpha Animal, Andy Calling, Direct Out, Dreaming Of Ambience, Facepalm, Fire Guitar, Instant Hardtrance, Nervesaw, Quirky, Stampede, Wave Of Clouds), 5 pads (Humanasia, Middlewarm Pad, Ninth Jungle, Pads Piazza, Taped Strings), 5 basses (Boosta, Fatneck, On Point, Pure Taurin, Zipfel) and 7 synths (Console Music, Lotos Flower, Plain Flute, Sunshiner, Ultra Drama, Z-Magic, Legend Flute). The old Akira-themed presets are gone.
- **"Zeldas Flute" is called Legend Flute** on the plugin: the original name is a video-game series, and PR7-K keeps trademarked names off the plugin. The file is unchanged.
- **MACRO 3 keeps the bank's old name, POWER**, now driven by OVERCHARGE: crystal tones over your notes and climbing repeats, then past halfway an overload's burn and bursts. At the macro's left OVERCHARGE rests and adds nothing at all, so each preset is the patch exactly as you starred it. The test that renders every Zampler preset with and without its MACRO 3 effect, and requires the two to match sample for sample, now covers PSI STORM too. MACRO 1 is ECHO, MACRO 2 SPACE.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "Zampler Polar Fox" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there the presets are silent and PR7-K says NEEDS POLAR FOX.
- I can't listen here: the levels are the ones measured for the audition presets you starred.

## 1.13.1

A speed pass: PR7-K does the same work with less of your computer, and **the sound is unchanged, bit for bit** (14 test renders, from the plain synth to the heavy effects, a sampled bank and three factory presets, came out byte-identical to 1.13.0's).

- **Sampled presets (the Zampler banks, the libraries) are about 20% lighter.** A long sample streamed from disk was read through a careful function that checked, for every sample of every note, where the next piece of the file had landed. Now each note looks once a block and then reads the samples straight from where they wait. The same samples, the same order of sums.
- **The LIMITER's true-peak meter is worked out only while you can see it** (the LIMITER page or the MASTER unit). It's a meter only: the limiting itself, true peak included, works exactly as before. Mastered Supersaw (with the LIMITER on) went from about 5.7% of a core to 3.5%.
- **Settings are found faster.** Each block PR7-K looks up a few hundred of its settings; each lookup now remembers where it found its answer, so the next one is a single step. The plain synth is about 12% lighter.

Measured here (a held four-note chord, % of one core): Mastered Supersaw 5.7 to 3.5, a sampled bank 3.9 to 3.1, plain synth 1.4 to 1.25, INFERNAL 4.3 to 4.0, SPECTRE 4.2 to 3.7, Unison Strings 1.7 to 1.5.

## 1.13.0

**HELLFORGE rebuilt on your own copy of Zampler's Viral Injection.**

- **HELLFORGE** (HF01-HF27) is now the 27 Viral Injection patches you starred after playing all 77, each exactly as it was sampled, with the DELAY and REVERB on: 13 leads (Afterburner, Biting, Delirius, Filterizer, Hyper, Kraftprotz, Meet Her, No Glitter Needed, Oxygenic, Passive Aggressive, Pullover, Ultra, What You Want), 4 pads (Drivers Pad, Lonelyness, Simple Sweeper, That String), 2 effects (From None To Nothing, Metallator) and 8 synths (Arpish I, Bright Bells, Emblem Ensemble, Glass Piano, Glassy Classic, Snowflakes I, Tree Oh Tree, White Line). The old HELLFORGE presets are gone; INFERNAL stays in the SIGNATURE slot.
- **MACRO 3 is still DESTROY**: INFERNAL's parallel distortion. At the macro's left INFERNAL sits at MIX 0 and adds nothing at all, so each preset is the sample exactly as you starred it. A new test renders every preset of HELLFORGE and LIGHTCYCLE with and without its MACRO 3 effect and requires the two to match sample for sample. MACRO 1 is ECHO, MACRO 2 SPACE.
- **Your Zampler rules apply:** no synthesized stand-ins. Put the "Zampler Viral Injection" folder (the one holding the .sfz files) in PR7-K's Libraries folder. Until it's there the presets are silent and PR7-K says NEEDS VIRAL INJECTION.
- I can't listen here: the levels are the ones measured for the presets you approved.

## 1.12.0

**LIGHTCYCLE: a new expansion in DATASTREAM's place, playing your own copy of Zampler's Starwave.**

- **LIGHTCYCLE** (LC01-LC34) replaces DATASTREAM: the 34 Starwave patches you picked after playing all 97, each exactly as it was sampled, with the DELAY and REVERB on. 16 leads (2 Much Saw, Uplift Lead, Bassbath, Briar Patch, Bright Lead, Bright Side, Hard For The Core, Inside Job, Jump Higher, Monster Pulse, Piccardy, Chip Guitar, Sharp Lead, Squarestack, Sync Pulse, Waveshaper), 8 pads (80ies Pad, Bright Pad, Intro Maker, Luxor Pad, Moving Elements, Old Strings, Rich Strings, Warmpad), 7 basses (Atlantis, Brightfull, Casablanca, Delta Bass, Heavy Bass, Prodigious, Synthwave Classic) and 3 synths (Crystalline, Digital Koto, Niceguy). Four names lose a trademark or a person's name (Starwave's "DX7 Hard For The Core", "SID Guitar", "DX7 Koto IV" and "Armins Lead"). DATASTREAM's presets are gone; LIGHTTRAIL stays in the SIGNATURE slot.
- **MACRO 3 is DATASTREAM** on every preset: LIGHTTRAIL's tempo-synced echo, each repeat climbing in pitch (leads a fifth every eighth, pads an octave every quarter, basses an octave every sixteenth, synths a fourth every eighth-note triplet). At the macro's left the preset sounds exactly as you approved it. MACRO 1 is ECHO (more and longer echoes), MACRO 2 SPACE (more and bigger reverb).
- **The rule for Zampler banks: no synthesized stand-ins.** Starwave isn't shipped or downloaded: it's yours. Put the "Zampler Starwave" folder in PR7-K's Libraries folder (your presets folder's Libraries). Until it's there the presets are silent, the oscillator and the front panel's screen say NEEDS STARWAVE, and loading one tells you where the folder goes (with a button that opens the Libraries folder). Once it's there, PR7-K finds it within two seconds, no restart.
- **SFZ fix:** 25 of Starwave's patches store their loop right after an odd-sized audio chunk without the pad byte the WAV format asks for, so their loops were missed and those notes ended when the recording did. PR7-K now finds such a loop.
- I can't listen here: the levels are the ones measured for the presets you approved.

## 1.11.0

**HARDWIRED: a new expansion in SIMULACRUM's place, and two new signature effects, SCRATCH and FLIP.**

- **HARDWIRED** (HW01-HW18) replaces SIMULACRUM: late-'90s cyberpunk as its records sounded. Three columns in every category: the rave (Siren Lead, Warehouse Haze, Reese Snarl, Rave Stab, Hardcore Arp, Hoover Pluck), the block party (Acid Line, Phase Trip, Block Rocker Bass, Crate Keys, Acid Sequence, Scratch Pluck) and the machine (Razor Riff, Static Choir, Cold Steel Bass, Distortion Organ, Machine Gun Arp, Crunch Pluck). Razor Riff, Static Choir and Machine Gun Arp also have versions on real recordings (Black And Green Guitars, the orchestra's choir, Big Rusty Drums) when those libraries are installed. SIMULACRUM's presets are gone; DILATION stays in the SIGNATURE slot.
- **SCRATCH** (MACRO 3 on the nine that hit): a turntablist cutting up what you just played, in time with the song. Baby scratches, chirps, flares, crabs, tears, transformers, scribbles, juggles and rewinds into the bar line, through a mixer pushed into the red. AMOUNT takes a fill every other bar, then the end of every bar, then whole bars. **DIRT** pushes the mixer harder; **MIX** lets the scratches sit over your playing instead of replacing it. Its page: a deck from above, the record turning with the hand, the crossfader and the bar's routine.
- **FLIP** (MACRO 3 on the nine that groove): a 90s sampler catching a beat of the bar you just played and flipping it on the pads: looped, pitched up, pitched down, reversed, re-chopped and stuttered, with 12-bit crunch and a pumping compressor. CRUNCH, PUMP, PITCH and MIX to taste. Its page: a grey sampler with an LCD and sixteen pads.
- Both are our own designs, built from sketches you approved; the same place in the song always gets the same routine. Nothing is touched outside the bars they take.

## 1.10.0

GAME OVER, a new expansion built round CARTRIDGE, which forces the synth through an old game console's sound chip. Also: a fix for FREEZE TAG.

- **CARTRIDGE**, in the SIGNATURE slot: one knob, AMOUNT (MACRO 3 on GAME OVER), takes your sound into the chip a limit at a time. Just above 0, the notes snap to the chip's coarse tuning (low notes barely move, high ones come out audibly off) and their loudness moves in 16 small steps. From a quarter, a held chord plays one note at a time, lowest first, in time with your song (RATE: 1/16, 1/32 or 1/64), the way old consoles faked chords. From half, the output gets the chip's crunch. From three quarters, the notes take turns 60 times a second, the buzzing "chip chord"; only the newest few notes sound (CHANNELS, 2 to 8), and now and then the sound skips like a wiggled cartridge (GLITCH). The chords and arps are moved inside the synth, so it works on held chords and on the arpeggiator alike. At 0 your sound is untouched. Its page shows a pixel screen, with the four stages lit as AMOUNT passes them and the notes in the chip, the one sounding now lit.
- **GAME OVER**, a pixel world where 8-bit chiptune crashes into garage rock (GO01-GO18), in three columns: the console (Pulse Hero, Save Room, Triangle Bass, Pixel Organ, Overworld Run, Coin Pickup), the garage (Fuzz Hook, Amp Hum Wall, Garage Fuzz Bass, Practice Amp Keys, Power Chord Chug, Garage Pluck) and the boss fight, both at once (Combo Breaker, Level Map, Boss Bass, Coin Keys, Rival Battle, Extra Life). MACRO 3 is CARTRIDGE on every preset. Fuzz Hook and Garage Pluck play a real Gretsch guitar (Black And Green Guitars) once it's downloaded. Our own sounds; no film, game, character or music named.
- **FREEZE TAG fix:** turning FREEZE TAG up during the frozen beats of a cycle (MACRO 3 on a PLAYGROUND preset, at the wrong moment) switched to the frozen sound with nothing caught: the first time the sound could cut out, after that it replayed an old moment. It now waits for the next freeze.
- I can't listen here: the levels are measured, not heard (the presets about the same loudness as the other banks; full CARTRIDGE takes held chords 4 to 6 dB down, since one note of the chord sounds at a time).

## 1.9.0

SUNTHRONE, a new expansion built round TALKBACK, a talking drum that answers what you play. Also: MIMIC copies each round of a slowly moving sound as it was recorded.

- **TALKBACK**, in the SIGNATURE slot: play a phrase and rest, and on the next bar line (or the next beat, with WAIT) a synthesized talking drum plays it back in the same rhythm. Each stroke rises and falls with your melody, gliding between notes as a player squeezes the drum's cords, and long notes bend up as they're held. AMOUNT answers some of your phrases up to halfway (the same phrase in the same place always gets the same decision, so a song plays back the same every time), every phrase from halfway, and at the top the drummer adds his own grace notes and a falling tag. Its page shows your phrase (CALL) over the drum's reply (ANSWER). It listens to the notes you play, not the sound, so chords and bright patches can't confuse it. While the drum is silent your sound passes through untouched.
- **SUNTHRONE**, an Afrofuturist kingdom (SU01-SU18), in three columns: the kingdom (Griot Voice, Throne Room, Court Drum Bass, Kora Court, Balafon Run, Kora Pluck), the technology (Sonic Spear, Glowstone Haze, Throne 808, Kinetic Keys, Maglev Arp, Circuit Mbira) and the ritual (Spirit Flute, Night Savanna, Heartbeat Bass, Elder Bells, Fire Circle, Thumb Piano). MACRO 3 is TALKBACK on every preset. Throne Room, Court Drum Bass and Kora Court play the orchestra (horns and strings, timpani, the concert harp) once it's downloaded. Our own sounds; no film, character, place or music named.
- **MIMIC and slow movement:** when a recording sweeps or pulses in rounds that differ from each other, MIMIC now copies up to four of its rounds in turn, as recorded, instead of one averaged round repeated exactly.
- I can't listen here: the levels are measured, not heard (the presets about the same loudness as the other banks, the drum about 3 dB under the music).

## 1.8.0

Every expansion preset its own sound (your ask: "presets that sound basically identical between some different rigs"), and MIMIC learns sounds that move.

- **The audit:** every one of the 810 expansion presets (synthesized and library versions) played the same test: a note, then a chord. Each was measured as its tone and loudness moment by moment. Two unrelated presets typically measure about 19 apart. 57 measured under 3, which means near-copies by ear, and some under 1. Most were built from one shared recipe (the felt and soft pianos, the sine leads) or used the same library recording with almost the same settings.
- **The rebuild:** each of those 57 was changed to sound like itself, in the direction its name and bank already pointed. For example, Saloon Piano is now honky-tonk with a second string 22 cents sharp, Unwound Piano drifts out of tune, Rationed Piano rings like worn metal, Elevator Muzak became an electric piano's bell, Host Signal is machine-made with no vibrato, and Mad Theremin warbles wide and unstable. Library versions moved to other recordings where the library has one (Sanctuary Organ now plays VCSL's little Renaissance organ, Founder's Organ the pipe organ's quiet stops, Gospel Choir and Choir of Thousands real singers from epic-choir). Each rebuilt preset was set back to the same loudness as before, within 1 dB. Every pair now measures at least 3 apart (the closest is 3.04).
- **A test keeps it that way:** the automatic tests now play every expansion preset and fail if any two measure under 3 apart, so a new bank can't bring back a copy of an old sound.
- **MIMIC and slow movement:** a recording that sweeps or pulses slowly (a filter opening and closing over a few seconds, like your low lead) is now heard as a moving sound, not a decay. MIMIC finds how long one round of the movement is, builds a wavetable of one round, and loops through it in time. A MOVEMENT switch on the panel turns this off. Its tables keep their top end, because the frames line up before they are blended. A wide recording is rebuilt with each side on its own oscillator, so the two sides move independently as in the original.
- I can't listen here: these are measured, not heard. The clips compare the rebuilt presets with the ones they were near.

## 1.7.0

The TRANCE GATE (your ask: a proper trance gate, as its own effect).

- **TRANCE GATE**, in the SIGNATURE slot: the whole sound chopped in time with your song by a pattern of steps. It sits at the very end of the effects, so the reverb, the echoes and every signature effect are chopped with the sound (the STEP SEQUENCER works inside the synth, before the effects, so its gaps fill up with the reverb; this one cuts them).
- **The pattern:** up to 32 steps on its page. Click a step to open or close it, drag across steps to paint them, hold SHIFT (or drag with the right mouse button) to set a step's level by height: a soft step lets some sound through for accents. START FROM loads a pattern: CLASSIC, SIXTEENTHS, EIGHTHS, OFFBEAT, STUTTER, ACCENTS, BROKEN, PING-PONG.
- **STEREO:** a second row for the right side, so the gate can bounce between the speakers (PING-PONG sets it up).
- **The controls:** STEP (1/8, 1/16, 1/32 and triplets), LENGTH (1 to 32 steps), GATE (how much of each step is open), ATTACK and RELEASE (from a hard chop to a soft pump), SWING, and MIX (how deep it cuts). MIX and GATE can be moved by the mod matrix (a macro, an LFO, the mod wheel).
- Off by default: every preset and project sounds exactly as before. Our own design.

## 1.6.0

NIGHT REIGN, the gothic symphonic-metal bank, with its choir and its signature effect.

- **NIGHT REIGN** (your theme and name): a vampire's castle played as symphonic metal, a huge gothic choir at its heart. 18 presets in three columns. The cathedral: Soprano Aria, Cathedral Choir (the centrepiece), Basso Profondo, Pipe Organ Mass, Choir Ostinato, Bell Tower. The ballroom: Vampire Violin, Velvet Strings, Gallop Cellos, Harpsichord Duel, Neoclassical Run, Pizzicato Masque. The crypt: Night Shred, Crypt Requiem, Iron Gallop, Coffin Organ, Blast Beat, Raven Pluck. MACROS: 1 is each preset's own (BRIGHT, VOWEL, HALL), 2 SPACE, 3 ORNAMENT.
- 15 of the 18 have a version on real recordings, played once the libraries are downloaded: the choirs on epic-choir (Cathedral Choir's basses, tenors, altos and sopranos each sing the notes in their own range, held with SFZ HOLD, the mod wheel their dynamics), the orchestra's violin, strings, cellos, harpsichord, pizzicato and harp, VCSL's pipe organ and tubular bells, a real Gretsch for the guitars, and Big Rusty Drums for the blast beat. Without them, each plays PR7-K's own synthesized version.
- **ORNAMENT** (MACRO 3 on every NIGHT REIGN preset, in the SIGNATURE slot): a baroque player's ornaments on what you play. Held notes get trills, mordents (a quick flick up and back) and turns, always in key (D harmonic minor in NIGHT REIGN) and in time with your song. AMOUNT is how many notes get one: the same passage in the same place always gets the same ornaments. STYLE, SPEED (1/16 to 1/64), LENGTH (how long a trill goes on), KEY and SCALE. At 0 nothing changes at all. Our own design.
- Levels set by measurement against RONIN's approved clips; every preset stays under -1 dBFS with ORNAMENT at full. I can't listen here, so judge the sounds by ear.

- **GET THE CHOIR:** PR7-K can now download epic-choir (free, CC BY 4.0, about 700 MB), a wordless choir of real singers: sopranos, altos, tenors and basses, each a section of 3 to 10 voices, singing AH, OH, OO, EE and EH, soft to loud on the mod wheel. It comes from GitHub as four zip files (one per section); the plugin fetches and unpacks all four into one folder, and counts it installed only when all four are there. Credited in ABOUT.
- **SFZ HOLD:** a new switch for each sampled oscillator (in its SFZ menu): notes last as long as you hold the key, even when the recordings are short. Free libraries are often recorded without loops (epic-choir's notes fade after about 6 seconds); with HOLD on, PR7-K finds a steady stretch in each recording, loops it, and blends the seam so it doesn't click or dip. Plucked and struck sounds (pianos, bells, plucks) are left alone, since a loop would freeze their decay. Off by default, so every existing preset sounds exactly as before. Our own design; I can't hear the loops, so tell me if any seam is audible.

## 1.5.0

MIMIC's PICK A NOTE (your ask, for building sounds from your synth stems).

- MIMIC now takes a whole stem (a loop, a riff, a phrase, up to 3 minutes), not just one note. It cuts the stem into its notes and shows them in a strip along the top of the panel, each named.
- It picks the best note for MIMIC on its own (marked with a gold dot) and makes the sound from it: a long, clean, steady note that rings out on its own scores highest; short notes, notes cut off by the next one and unclear pitches score lower.
- Click any other note in the strip to make the sound from that one instead. PLAY ORIGINAL plays just the chosen note.
- How notes are told apart: a silence, a fresh attack (even on the same pitch), or a jump to a new pitch. Vibrato and slow slides stay inside one note.
- Limits: it follows one line at a time. A chord, a dense pad or a noisy loop has no single pitch to follow, so it will say there is nothing to follow, or find poor notes. A one-note file works exactly as before.

## 1.4.0

**SANDSEA rebuilt from how the desert film's score was really made, round a new signature: POLYMETER.**

- **POLYMETER** (MACRO 3 on every SANDSEA preset, and in the SIGNATURE slot for any sound). The notes you hold are struck again in several meters at once, in time with your song: 4, 3, 5 and 7 strikes a cycle, all lining up at its start.
  - **AMOUNT** brings the meters in one at a time: 4 alone (the pulse), then 4 against 3, then 5, then 7. At 0 the sound is exactly as it was.
  - **Which note plays which meter:** the lowest note you hold takes 4, the next 3, then 5 and 7. A single note plays every meter at once, so even a lead turns into a rhythm no foot can follow.
  - **CYCLE** (1 beat to 2 bars) is the span the meters share; **DENSITY** strikes every meter 1, 2 or 4 times as often; **ACCENT** softens the in-between strikes; **LIFT** dips the sound just before each strike so held sounds are struck too.
  - Its page shows the meters as rings on a wheel and as lanes across the cycle, each named with the note playing it.
- **SANDSEA** (18 presets, all new). Built after researching how the score was made: no strings-and-brass orchestra, the human voice at its heart, real instruments pushed to their extremes, and inhuman, synthesized rhythms. Three columns:
  - *The heat:* Desert Cry, Sisterhood, Magnet Drone, Prayer Bell, Breath Grooves, Breath Hit.
  - *The cold:* Fuzz Cello, E-Bow Strings, Black Bow, Resonator Plate, Anti-Groove, Struck Sculpture.
  - *The dream:* Chromatic Reed, Herald Pipes, Monk Drone, Quarter Clusters, Ostinato Engine, Fretless Slide.
  - Six have versions on the free libraries PR7-K downloads: Fuzz Cello (a real cello into fuzz), Sisterhood (a choir far under the voices), Herald Pipes (real bagpipes), Prayer Bell (hand chimes), Resonator Plate (a bowed vibraphone), Anti-Groove (Big Rusty Drums).
  - The previous SANDSEA presets (MACRO 3 COLOSSUS) are gone; COLOSSUS itself stays in the SIGNATURE slot.

## 1.3.0

**RONIN, a feudal Japan bank, and PRESS, its signature: a koto player's left hand on every note.**

- **PRESS** (MACRO 3 on every RONIN preset, and in the SIGNATURE slot for any sound). After a note is struck, it's pressed up to the next note of the scale, the way a koto player presses the string behind its bridge:
  - **AMOUNT** is how many notes are pressed: none at 0 (the sound exactly as it was), every one at the top. The same passage at the same place in the song presses the same notes every time.
  - **WHEN:** the press waits for the next 1/16, 1/8, 1/4 or 1/2 of your song, so it lands in time.
  - **It always lands in key** (KEY and SCALE), one or two notes up, and never goes flat: a koto string is only ever pressed sharp.
  - **STYLE:** PUSH (up and back), PRESS (up and held), RELEASE (struck already pressed, let down onto the note), WOBBLE (a slow swing above the note), MIXED (each note one of those). **SPEED:** how long a press takes, 40 to 400 ms.
  - Its page shows a koto from above, the last string pressed bending under the hand.
  - A note that rings on after you let go (a bell, a koto) keeps its press as it rings.
- **Three Japanese scales** in every scale menu (PRESS, the arp's randomizer, SIROCCO, NAVICOMPUTER, CROSSROADS): hirajoshi, in and yo.
- **RONIN** (18 presets): the court, the battlefield, and the foreign ship wrecked on its coast.
  - *The court:* Bamboo Flute, Mouth Organ, Temple Drone, Court Koto, Plum Blossom, Falling Petal.
  - *The battlefield:* Shamisen Fury, Battle Smoke, Taiko Bass, War Koto, Taiko Ensemble, Bowstring.
  - *The foreign ship:* Foreign Viol, Chant at Sea, Ship's Hull, Harpsichord Mass, Rigging, Ship's Bell.
  - The four koto presets play the real koto once it's downloaded (GET THE KOTO), PR7-K's own koto until then. Fourteen presets have a version on a downloadable library (the koto, the orchestra, VCSL, Big Rusty Drums); without it each plays its synthesized version, levelled to match.
  - Every preset is in D "in", the koto's own scale; MACRO 1 BRIGHT, MACRO 2 SPACE, MACRO 3 PRESS.
- Already-released sounds are unchanged.

## 1.2.0

**Groundwork for the koto bank: a free sampled koto the plugin can download, with its pressed-string bends.**

- **A koto.** The free 13-string koto by Unreal Instruments, a Japanese developer: about 650 recordings, C3 to C6, with its playing styles on key switches (G1 to B2). It's free to use, needs no credit, and music made with it can be sold. Its maker doesn't allow its files to be passed on, so PR7-K fetches it from the maker's own download link (282 MB on disk). The presets that use it come with the koto bank, next.
- **The koto's bends play.** Its best styles are a koto player's left-hand presses, made in the file by bending the plain notes with pitch envelopes, which the SFZ reader didn't play until now:
  - *tsuki-iro*: a quick push up and back;
  - *ato-oshi*: plucked, then pressed up;
  - *oshi-hanashi*: plucked pressed, then released down;
  - *yuri-iro*: a slow wobble;
  - *hiki-iro*: pulled down;
  - two depths of vibrato.
- **More SFZ.** Besides those pitch envelopes, the reader now plays an instrument's own vibrato (PITCHLFO) and pitch envelope (PITCHEG), and notes that start a moment late (DELAY: the koto starts its string a few milliseconds after the pick's click).
- **Up to 8 recordings per note** (was 4): a koto note layers up to 7 (pick, pick noise, the string, two microphones). With 4, the string itself was dropped.
- **RAR archives.** The koto is published as a RAR file, so the plugin can now unpack those too, with dmc_unrar, a free RAR reader by Sven Hesse (GPL). Every file is checked as it comes out.
- **If Google Drive is busy.** The koto lives on Google Drive, which sometimes holds a file back for up to a day when many people have fetched it. The plugin now says so plainly; try again later.
- Already-released sounds are unchanged: the new SFZ features only act on instruments that use them.
- **On-screen keys start on time.** Notes played on the plugin's own keyboard now all start at the beginning of the audio block they arrive in. Before, JUCE spread them across the block by the millisecond each was pressed, so notes pressed together could start a few milliseconds apart. MIDI from your DAW is unchanged.

## 1.1.0

**The neon keyboard: the on-screen keys in THE GRID's colours, and back under the full faceplate.**

- **Neon keys.** The white keys glow in the pink -> red -> orange gradient across the keyboard, dim at the back and bright at the front; the black keys are black with a thin neon rim. Keys being played glow nearly white-hot, so you can see the chord. Playing it works exactly as before. The same keyboard shows on every page.
- **Back under the full faceplate.** With the rack hidden, the keyboard sits in its own strip at the bottom, the full width of the window; the faceplate and OUTPUT end just above it. THE GRID redraws itself at its new height, so the envelope walls keep their shape.
- **The mod sources' row stays with the rack** (SHOW RACK), above the same keys.

## 1.0.0

**Version 1.0: WICKED GAME, a new expansion, and RUNNER, every note you hold struck again in time with your song, faster with every fifth of the knob.**

- **RUNNER** (a new signature effect, on the FX page's MOD / LO-FI view): every note you hold is struck again in time with the song. AMOUNT is off at 0, then each fifth of the knob is the next speed: 1/4, 1/8, 1/16, 1/32, 1/64 (about 34 strikes a second at 128 BPM: a roll).
  - Each strike is a real new hit: the note's envelopes start again, and a sampled instrument plays its recording again from the start.
  - Every speed is a whole division of the beat, so moving the knob mid-phrase lands straight on the new grid.
  - ACCENT softens the strikes between the beats; LIFT dips the sound just before each strike, so held pads are struck too.
  - It strikes the keys you hold, not the arpeggiator's notes. AMOUNT, ACCENT and LIFT can be moved by the mod matrix (FX Runner).
  - Its page: a stone corridor flashing with each strike, the five speeds as gates, the beat cut into its strikes.
- **WICKED GAME** (WG01-WG18), 18 new presets, our own sounds: trapped in a glade inside a giant maze whose walls move every night, the run through it, and the cold laboratory behind it. Three columns in every category:
  - The camp: Lonely Flute, Firelight Dusk, Earth Drum Bass, Campfire Piano, Woodcut Ostinato, Rope Pluck.
  - The maze: Runner Lead, Shifting Walls, Stone Grinder, Wall Clock, Chase Ostinato, Steel Trap.
  - The lab: Clinical Signal, Observation Room, Cold Pulse Bass, Glass Lab Keys, Data Trickle, Needle Pluck.
- **MACRO 3 RUNNER** on every preset: the macro is RUNNER's AMOUNT, so its fifths are the speeds. MACRO 1 BRIGHT, MACRO 2 SPACE.
- Every WICKED GAME preset keeps a little sustain (a note that fades to silence can't be struck again), and each arp holds a sound on the keys for RUNNER to strike.
- Eight presets have a version on a sample library, played when it's installed: the orchestra's solo flute (with the synth's flute under it: a recorded flute speaks too slowly for the fastest strikes), strings, choir, and short cellos and basses; the Salamander piano; a plucked double bass.
- Levels measured: about -17 loudness, the percussive by their peaks. At full RUNNER the short, percussive presets come up as much as 7 dB (struck 64 times a bar, they never decay: Wall Clock most); every clip stays under -1 dBFS.

## 0.99.0

**THE GRID: the front panel becomes one full faceplate, its lower half a glowing grid where your envelopes stand as walls of light, with a spark that follows every note.**

- **One faceplate, top to bottom.** With the rack hidden, the front panel now runs from the header to the bottom of the window. Its top half is as before; under a glowing seam is THE GRID, in the look of PR7-D's kit: a red grid floor running to a glowing horizon.
- **Your envelopes as walls of light.** The filter envelope (pink) and the amp envelope (orange) stand on the floor in the preset's real shape: a pluck's sharp spike, a pad's slow rise. Over them, their values and the play mode, voices and notes playing.
- **The spark.** While a note sounds, a spark runs along each wall exactly where that envelope is: up the attack, down the decay, breathing on the sustain, sliding down the release when you let go, with a short light trail. It follows the newest note (keys or arps).
- **SHOW RACK holds the controls.** The envelopes, AMP and PLAY panels and the on-screen keyboard now come with the rack, so the faceplate is all picture. Play from your keyboard or DAW; SHOW RACK brings the on-screen keyboard back.
- The sound is unchanged: THE GRID only shows what the synth is doing.

## 0.98.0

**SLINGBLADE, rebuilt from the ground up: violent, aggressive, heavy 1990s industrial, with the WAH at its centre.**

- **SLINGBLADE** (SB01-SB18), 18 new presets in place of the old 18, our own sounds. Three columns in every category:
  - The mines: Wah Scream, Rust Choir, Piston Sequence, Broken Piano, Pit Sequence, Shrapnel Pluck.
  - The war games: Razor Wire, Smoke Over Ash, Bonegrinder, Hammer Stab, War March, Wire Pluck.
  - The gilded: Gilded Knife, Cold Throne, Slaughter Reese, Steel Organ, Static Arp, Blade Pluck.
- Every preset runs through the WAH on insert bus A, each set its own way: a pedal parked half down, an auto-wah following your playing, or a wah moving in time with the song.
- **MACRO 3 WAH** on every preset: rocks the pedal from heel to toe, drives it harder and makes the filter sing. MACRO 1 BRIGHT, MACRO 2 SPACE.
- Levels measured: about -17 loudness, the stabs and plucks by their peaks; full WAH keeps the loudness within about 1.5 dB on most (Wire Pluck about 3 dB thinner at the toe).
- Presets saved from the old SLINGBLADE in your own banks keep their sound; the old factory presets are gone.

## 0.97.0

**STEEL TITANS, a new expansion: dubstep and festival anthems, with giant machines, and WOBBLE, the dubstep wobble locked to your song.**

- **WOBBLE** (a new signature effect, in the FX page's SIGNATURE slot): a resonant filter that opens and closes in time with your song, changing speed beat by beat as a dubstep bass does. Our own design.
  - PATTERN, the speeds over two bars: STEADY eighths, HALF-TIME, TRIPLETS, DROP (eighths into a triplet and sixteenth fill), ROLLS (speeding up to 32nds), TALKER, STUTTER, BOUNCE.
  - SHAPE: SMOOTH (the classic wub), SNAP (open at once, punchy), RISE (opening across each wobble, the "yoi").
  - TALK: a vowel moving with the wobble, OO shut to AH open (the "wow"). DRIVE: grit going in. LOW, RANGE and RESONANCE set the filter.
  - The level is kept as it opens and shuts. At AMOUNT 0 your sound passes untouched. AMOUNT, TALK and RESONANCE can be moved by the mod matrix.
- **STEEL TITANS** (ST01-ST18), our own sounds, no film, artist or song named. Three columns in every category:
  - The heroes (the anthem side): Anthem Lead, Rise Of Titans, Titan Drop, Anthem Piano, Pump Saw Arp, Vocal Chop.
  - The villains (dark and aggressive): Screech Lead, Fallen City, Growl Bass, Metal Stab, Stutter Arp, Metal Pluck.
  - The machines: Servo Whine, Spark Core, Gearshift Reese, Cockpit Keys, Gear Sequence, Laser Pluck.
- **MACRO 3 WOBBLE** on every preset, each with its own pattern, shape, vowel and drive: from the preset as built to the full wobble. MACRO 1 BRIGHT, MACRO 2 SPACE.
- Levels measured: about -17 loudness (the plucks by their peaks); full WOBBLE changes the loudness by under 1 dB on most, Growl Bass 3 dB quieter.

## 0.96.0

**OFFWORLD, a new expansion built on a two-line vintage polysynth, and FILTER 2: a second filter path in the synth.**

- **FILTER 2** (a new tab on the FILTER panel): a second filter with its own envelope (shown in the envelope panel while its tab is open). Each oscillator chooses it with its FILTER 2 switch, so two groups of oscillators can each have their own filter, the way the classic two-line polysynths stack two complete synths. Both filters' cutoff, resonance, drive, keytrack, envelope and LOW CUT can be moved by the mod matrix.
- **LOW CUT** on both filters: a resonant low cut in front of the filter, following its keytrack and envelope, 12 or 24 dB with the filter's slope. At its lowest setting it reads OFF and does nothing.
- Your sounds and projects are unchanged: with FILTER 2 off or nothing routed to it, and LOW CUT off, the synth is identical to before, bit for bit.
- **OFFWORLD** (OW01-OW18), our own sounds, modelled on how the famous two-line polysynth of the late 1970s is built (from its published design; no recordings of one were compared). Every preset is two lines: line I through FILTER 1, line II through FILTER 2, each with its low cut, its own filter envelope and a sine added after the filter. Pressing harder on a held key opens both filters and adds vibrato; the pitch wheel plays like a ribbon (the bend down falls far further than up). Some add ring modulation.
  - Leads: Offworld Brass, Ribbon Singer, Night Flute.
  - Pads: Two-Line Brass, Starlight Strings, Slow Horizon.
  - Basses: Rainy Brass Bass, Hollow Bass, Soft Pluck Bass.
  - Keys: Velvet Tines, Ring Bells, Bright Clav.
  - Arps: Brass Stabs, Ring Mod Arp, Glass Lines.
  - Plucks: Koto Pluck, Wood Mallet, Offworld Harp.
- **MACRO 3 LINES** on every preset: detunes line II against line I and brings it up, from one clean line to the wide, beating two-line sound. MACRO 1 BRIGHT opens both filters, MACRO 2 SPACE brings in the reverb.
- Levels measured: about -17 loudness, the plucks, bells and stabs by their peaks; full LINES adds 0.2-3 dB.

## 0.95.0

**ORIGIN, a new expansion: back to where it started, in the spirit of bank A's Supersaw Lead and Unison Strings.**

- **ORIGIN** (OG01-OG18), our own sounds. What makes those two presets so good is how plain they are: one oscillator, one idea, done carefully. Every ORIGIN preset keeps to that:
  - One or two oscillators of the plain waves: saw, pulse, triangle, sine. No wavetables, FFT editing, sync, FM or shapers.
  - The movement comes from the oscillator itself: unison detune and spread, and vibrato that fades in as you hold a note. On the pads, the cellos and the flute lead each copy drifts on its own vibrato, like separate players in a section.
  - One filter and one amp envelope, tuned with care. No effects stacked on top: the reverb and delay come in only with MACRO 2 SPACE.
- The presets:
  - Leads: Origin Lead (Supersaw Lead's big brother, every other saw an octave up), Singing Pulse, Glass Flute.
  - Pads: Cello Section (Unison Strings an octave down), Square Drift, Octave Horizon.
  - Basses: Wide Saw Bass, Square Punch, Pure Sub.
  - Keys: Saw Bloom Keys, Pulse Organ, Soft Tines.
  - Arps: Supersaw Arp, Pulse Run, Glass Ladder (hold chords).
  - Plucks: Supersaw Pluck, Pulse Pluck, Triangle Bell.
- **MACRO 3 WIDTH** on every preset: opens up the unison (more detune and spread), from focused to huge. Nothing else moves.
- Levels measured: about -17 loudness, the plucks by their peaks.

## 0.94.0

**SEVERED, rebuilt from the ground up round SORT: the office's tidy, pointless work done to what you play.**

- **SEVERED** (SV01-SV18), our own sounds and phrases, replacing the 15 presets it had since 0.48.0 (a preset you saved from one of them is kept in your own banks). Three in every category: the floor, outside, the founder's church.
  - Leads: Desk Whistle, Winter Cello, Founding Brass.
  - Pads: Drop Ceiling, Snowfall Strings, Portrait Choir.
  - Basses: Office Walk, Frozen Lake, Procession Pedal.
  - Keys: Elevator Muzak, Cold Morning Piano, Founder's Organ.
  - Arps: Number Cascade, Night Commute, Ceremony Bells.
  - Plucks: Desk Toy, Filing Pizzicato, Music Box Award.
- **MACRO 3 SORT** on every preset: turned up, what you played comes back a window later re-filed (lowest note first, highest first, rising to a peak, or shuffled), each preset its own way: the pads and drones re-file whole two-bar windows, the basses and keys eighths, the arps and plucks sixteenths. At the macro's left the presets play exactly as they are.
- **11 have a version on the free libraries**, played once they're downloaded: the orchestra's solo cello, solo trumpet, strings, choir and pizzicato strings; a real upright bass (Meatbass); the Salamander Grand; a real pipe organ, hand chimes, marimba and glockenspiel (VCSL).
- Levels measured: about -17 loudness, the plucks, piano and bass by their peaks; every version under -3.5 dBFS at full SORT.

## 0.93.0

**SORT, a new signature effect: the phrase you played, re-filed in order.** It's the centrepiece for the coming rebuild of SEVERED; this release has the effect on its own (SEVERED's presets are unchanged for now).

- **SORT** (FX page, SIGNATURE slot), our own design: in time with the song it cuts the sound into pieces and, a window at a time, plays back the window before re-filed. Played G C C E A D B F, the next bar comes back C D E F G A B C.
  - **ORDER**: UP (lowest note first), DOWN (highest first), PEAK (rising to the top and back), LOUDEST (loudest first), SHUFFLE (a new order every window).
  - **SLICE** (quarters, eighths, sixteenths, eighth triplets) and **LENGTH** (half a bar, one bar or two bars: how much is re-filed at a time, and how far behind it comes back).
  - **GAPS**: your rests go to the end, or stay where you played them.
  - **EDGE**: how cleanly one piece cuts to the next (1 to 30 ms). **STRIKE**: a fresh hit at the start of each piece, since they're cut out of ringing notes.
  - **AMOUNT**: from the live sound to the re-filed one. At 0 the sound passes exactly untouched. AMOUNT, EDGE and STRIKE can be moved by the mod matrix (FX Sort).
  - Each piece is filed by the note the synth was playing, not by guessing the pitch from the sound (guessing slipped octaves on a piano). A chord is filed by its average pitch.
  - It can only re-file what it has already heard, so what you hear is always a window behind what you play.
- Its page shows two rows of index cards: the last window as played, and the same cards re-filed, the one playing now lit.

## 0.92.0

**HIGHNOON, a new expansion built round a new signature effect, RAGTIME: the park's player piano striking every note you hold.**

- **HIGHNOON** (HN01-HN18), our own sounds and phrases: a story of a frontier theme park run by machines and the hosts who wake inside it. Three in every category: the park, under the park, waking up.
  - Leads: Frontier Fiddle, Host Signal, Awakening Cello.
  - Pads: Frontier Dawn, Synthetic Choir, Memory Haze.
  - Basses: Saloon Upright, Servo Bass, Fault Line.
  - Keys: Player Piano, Calibration Bells, Unwound Piano.
  - Arps: Stagecoach, Fabrication, Loop Break (hold chords).
  - Plucks: Dusty Strum, Wind-Up Box, Broken String.
- **MACRO 3 RAGTIME** on every preset: turned up, a player piano's roll strikes the notes you hold again, in time with the song: the beats first, then the syncopations, then the pickups. At the macro's left the presets play exactly as they are. On the arps it strikes the layer your keys hold under the arp (the arp's own notes keep their rhythm).
- **10 have a version on the free libraries**, played once they're downloaded: the orchestra's solo violin, solo cello, strings and choir; a real upright bass (Meatbass); the Salamander Grand twice over for Player Piano (the honky-tonk) and Unwound Piano; a real banjo (the Kay banjo); a real archtop guitar (Shinyguitar); a real glockenspiel for the music box (VCSL).
- **RAGTIME** (FX page, SIGNATURE slot), our own design, and not an echo: each strike is a real new hammer blow in the synth (the note's envelopes start again, a sampled instrument plays a fresh recording), a quick damper LIFT just before it so even a held pad is struck. PATTERN (STRIDE, RAG, CAKEWALK, MARCH, ROLL), STRIDE (the lowest note you hold as the left hand's "oom", the rest as the right's "pah"), DIVISION, SWING, ACCENT, LIFT. Your vibrato and pitch are left alone, and a note the pedal holds is struck and still lets go when the pedal comes up. Its page shows the paper roll, the holes punched as AMOUNT rises and the step playing lit.
- Levels measured: about -17 loudness, the pianos, bells and plucks by their peaks; every version under -3.5 dBFS at full RAGTIME.

## 0.91.0

**DARK DESCENT, a new expansion built round a new signature effect, GEARWORKS: industrial and mechanical from the oscillators up.**

- **DARK DESCENT** (DK01-DK18), our own sounds and phrases: a story of the last people living in a buried tower a hundred levels deep. Three in every category: the machine depths, the stairs, the outside.
  - Leads: Pressure Valve, Stairwell Whistle, Helmet Radio.
  - Pads: Generator Hall, Hundred Levels, Ash Horizon.
  - Basses: Piston Bass, Down Deep, Airlock Seal.
  - Keys: Foundry Bells, Rationed Piano, Wall Screen.
  - Arps: Assembly Line, Spiral Steps, Suit Telemetry (hold chords).
  - Plucks: Bolt Driver, Mended Strings, Frost Glass.
- **MACRO 3 GEARWORKS** on every preset: turned up, the sound is caught in the machinery. Two gears turn in time with the song and cut the sound wherever a tooth comes round, grinding out an interlocking pattern; the sound rings as metal, and steam and clanks hit on every tooth. At the macro's left the presets play exactly as they are.
- **5 have a version on the free libraries**, played once they're downloaded: the orchestra's choir and strings for Hundred Levels, a real upright bass for Down Deep (Meatbass), real tubular bells for Foundry Bells (VCSL), the Salamander Grand on two strings pulled apart for Rationed Piano, and a real guitar for Mended Strings (the Gretsch of Black And Green Guitars).
- **GEARWORKS** (FX page, SIGNATURE slot), our own design: AMOUNT, RATIO (the two gears' teeth: 3 : 4, 2 : 3, 3 : 5, 5 : 7), DIVISION (1/16, 1/8, 1/16 T), BITE (how deep a tooth cuts), METAL (ring modulation at 2.76 times the lowest note, a struck bar's first overtone), GRIND (held samples and fewer bits), STEAM (a hiss on every cut) and CLANK (struck metal on every tooth). The cut's loss is made up from the pattern itself, so the level holds; silence stays silent. Its page shows the two gears meshing and a whole turn of steps.
- Levels measured: about -17 loudness, the bells, piano, plucks and Suit Telemetry by their peaks; every version under -3.5 dBFS at full GEARWORKS.

## 0.90.0

**FINAL DIVIDE, a new expansion built round a new signature effect, CROSSROADS. This release also carries 0.89.2's fixes (GUNSLINGER's sampled presets play again), since 0.89.2 itself was held up by GitHub's Linux build machines.**

- **FINAL DIVIDE** (FD01-FD18), our own sounds and phrases: a story of a plague and the survivors who split into two camps. Three in every category: the plague, the free side, the dark side.
  - Leads: Dead Air, Porch Slide, Desert Lounge.
  - Pads: Empty City, Gospel Choir, Neon Mirage.
  - Basses: Quarantine, Walking Gospel, Velvet Menace.
  - Keys: Hospital Bells, Revival Organ, Casino Keys.
  - Arps: Ticking Fever, Hand Clap Revival, Slot Machine (hold chords).
  - Plucks: Broken Radio, Front-Porch Banjo, Snake Rattle.
- **MACRO 3 CROSSROADS** on every preset: turned up, the sound is pulled between light and dark in time with the song. On the dark side every note is pulled down the scale but always lands in key (E minor: a bent note never goes flat), with a growl an octave down; the light side shimmers an octave up. At the macro's left the presets play exactly as they are.
- **5 have a version on the free libraries**, played once they're downloaded: a real archtop guitar for Porch Slide (Shinyguitar), the orchestra's large choir for Gospel Choir, a real upright bass for Walking Gospel (Meatbass), real hand claps for Hand Clap Revival (VCSL) and a real 5-string banjo for Front-Porch Banjo.
- **CROSSROADS** (FX page, SIGNATURE slot), our own design: AMOUNT (nothing pulled below halfway, then one step up to PULL's STEP / THIRD / FIFTH), LENGTH of each side (1/2 bar to 4 bars), KEY and SCALE, BEND (how fast notes slide), LIGHT and DARK (each side's colour). Its page shows a road forking into the light way and the dark way.
- Levels measured: about -17 loudness, the bells, claps, plucks and Ticking Fever by their peaks; every preset under -3.5 dBFS at full CROSSROADS (the banjo and archtop recordings touch the -1 dBFS ceiling limiter on hard plucks).
- **From 0.89.2:** instrument files now load in a fraction of a second (Meatbass took about 70 seconds, the guitars about 77), moving to another preset stops a load still running for the old one, a half-downloaded library plays the synthesized version and offers the download again instead of silence, and downloads unpack beside the library's folder and are renamed into place only when complete (a first try nested them a folder deeper, which passed Windows' 260-character path limit; caught by the Windows tests).

## 0.89.2

**GUNSLINGER's sampled presets play again: the libraries' instruments load in a fraction of a second, and a slow load no longer leaves the next preset silent.**

- **What was wrong:** reading an instrument file, PR7-K stripped its comments one character at a time in a way that grew with the square of the file's length. Karoryfer's libraries have very large instrument files, so loading one took over a minute: Meatbass (Dusty Upright) about 70 seconds, the two guitar libraries about 77 seconds each. Instruments load one at a time, and a load kept going even after you'd moved to another preset, so everything after Dusty Upright (Saloon Piano, Mission Bells, Hoofbeats) sat silent in line behind it.
- **What changed:** that step now reads the file once, start to finish: Meatbass loads in 0.2 seconds, the guitars in about a quarter of a second, with exactly the same notes as before. And moving to another preset now stops a load still running for the old one at once, so the preset you're on loads straight away.
- **A library that only half downloaded no longer plays silence.** If a download or its unpacking stopped part way (the DAW closed, a full disk), the library's folder could hold its instrument but not all its samples, and its presets played nothing. Now such a library counts as not installed: its presets play their synthesized versions and offer the library again. New downloads unpack beside the library's folder (as "<its name>.partial") and are renamed into place only when complete. (A first build unpacked them inside a folder of their own, which put the library's long name into every path twice and passed Windows' 260-character limit for Black And Green Guitars' samples; caught by the Windows tests before release.)
- **CROSSROADS** (FX page, SIGNATURE slot), the next bank's signature effect, is in this build: the sound pulled between light and dark in time with the song, the dark side pulling every note down the scale, in key. Its bank, FINAL DIVIDE, comes in the next release.

## 0.89.1

**Black And Green Guitars now downloads exactly as recorded.**

- **What was wrong:** GitHub builds the library's download with git, and that library's settings tell git to treat every file as text and change its line endings. Git did that to the audio files too, putting an extra byte into each sample wherever one particular byte value appeared. The samples PR7-K downloaded were damaged, so the guitar versions of six presets (Baritone Twang, Twang Picking and Twang Pluck in GUNSLINGER, Punk Riff in MACHINE SUPREMACY, Flame Guitar and Spark Riff in CHROMEFURY) played a damaged copy. The other libraries weren't affected: git leaves their audio alone.
- **What changed:** after unpacking, PR7-K fetches each of the guitars' samples again from GitHub's original files, checks it against the download (git's change applied to it must give exactly the downloaded copy), and only then puts it in place.
- **If you already downloaded the guitars:** the plugin now counts that copy as unfinished. Those six presets play their synthesized version and offer the library again. Say yes and it fetches only the samples (about 480 MB, roughly ten minutes), not the whole download.
- The four GUNSLINGER and MACHINE SUPREMACY guitar versions were re-levelled on the repaired samples (the damage had made them sound louder than they are): Baritone Twang +6.6 dB, Twang Picking +4.4 dB, Twang Pluck +0.8 dB, Punk Riff +1.9 dB. CHROMEFURY's two measured within their targets on the repaired samples and were left as they were.

## 0.89.0

**PLAYGROUND, a new expansion: sweet children's tunes with dread underneath, built round a new signature effect, FREEZE TAG.**

- **PLAYGROUND** (PG01-PG18), our own sounds and phrases: a child's recorder, toy instruments, a music box and clapping games beside a cold masked trumpet, a guards' march and a salon waltz, and outside a lonely harmonica, a warm night market and a pawn-shop piano. Three in every category: the playground, the masked staff, the debt outside. **MACRO 3 FREEZE TAG** on every preset.
  - Leads: Recorder Tune, Masked Trumpet, Empty Pockets.
  - Pads: Painted Stairs, Dormitory Rows, Night Market.
  - Basses: Toy Tuba, Guard March, Debt Collector.
  - Keys: Music Box, Salon Waltz, Pawn Shop Piano.
  - Arps: Clapping Game, Marching Numbers, Countdown Clock (hold chords; the drums and ticks keep their own rhythm).
  - Plucks: Marble Drop, Glass Step, Paper Flip.
- **11 have a version on the free libraries**, played once they're downloaded: a real recorder, harmonica, marimba and claps, snare and xylophone, woodblock and glockenspiel (VCSL); a real trumpet, strings, tuba, plucked basses and harpsichord (the orchestra); the pawn-shop piano on the Salamander Grand.
- **FREEZE TAG** (FX page, SIGNATURE slot), our own design: the playground freeze game, in time with the song.
  - Each CYCLE (1, 2 or 4 bars) plays, then freezes for its last HOLD (1, 2 or 4 beats): the live sound stops and a ghost of the moment it froze hangs in the silence (SLICE: how much of that moment it holds).
  - TREMBLE: the ghost can't keep still. FROST: it darkens. CAUGHT: the chance a freeze gets caught moving, and the ghost sinks an octave and crumbles. LEVEL: how loud the ghost is.
  - AMOUNT brings it in; while it plays, your sound is untouched, and at AMOUNT 0 it's untouched throughout.
  - AMOUNT, TREMBLE and CAUGHT can be moved from the mod matrix (FX Freeze Tag). Its page shows the cycle beat by beat and a figure that runs on green and freezes on red.
- **CHROMEFURY's description** in the preset browser now describes the rebuilt bank (0.88.0 still showed the old one's).

## 0.88.0

**CHROMEFURY rebuilt from the ground up, round a new signature effect, REDLINE.**

- **CHROMEFURY** (CF01-CF18): all 18 presets are new (the old ones are gone), our own sounds and phrases: war drums, sawing string ostinatos, brass blasts, a screaming guitar on a truck of speakers, a war-chant choir, engines, dust and fire. Three in every category: the war convoy, the fortress, the wasteland. **MACRO 3 REDLINE** on every preset. It now has three of each kind like the other banks (it used to be six leads).
  - Leads: Flame Guitar, Warlord Brass, Lone Cello.
  - Pads: Dust Wall, Pale Choir, Salt Flats.
  - Basses: V8 Growl, Iron Pipes, Sand Engine.
  - Keys: Speaker Stack (every key a power chord), Fortress Organ, Mirage Bells.
  - Arps: Convoy Drums (hold any key: war drums), Spiccato Chase, Night Crossing.
  - Plucks: Spark Riff, Chain Pizzicato, Barbed Wire.
- **11 have a version on the free libraries**, played once they're downloaded: Flame Guitar and Spark Riff on a real Gretsch (Black And Green Guitars), Warlord Brass, Lone Cello, Pale Choir, Salt Flats, Iron Pipes, Spiccato Chase and Chain Pizzicato on the orchestra, Fortress Organ on VCSL's pipe organ, Convoy Drums on Big Rusty Drums.
- **REDLINE** (FX page, SIGNATURE slot), our own design: the sound becomes a revving engine, in time with the song.
  - THROB: the cylinders. The sound pulses at half the pitch of the note you play, so every note growls with a throb an octave down.
  - The revs climb across each GEAR (half a bar to 4 bars) and drop back on its line: the gear change (SHIFT sets how hard it hits).
  - SCREAM: the sound an octave up through a hard drive, climbing RISE (up to 12 semitones) as it revs. WHINE: a supercharger's whine rising with the revs. TONE: the scream's top.
  - THROTTLE brings it all in; the level is kept. At THROTTLE 0 your sound passes untouched.
  - THROTTLE, THROB and SCREAM can be moved from the mod matrix (FX Redline). Its page is a tachometer: the needle climbs through each gear and drops at the change.

## 0.87.0

**LAST DAY, a new expansion: 1970s dystopian science fiction, built round a new signature effect, SWEEP.**

- **LAST DAY** (LD01-LD18), our own sounds and phrases: huge resonant sweeps, gliding monophonic leads, sync screams, string machines, a choir played back from tape, Berlin-school sequencer basses, ring-modulated bells, sample-and-hold bleeps, phaser and tape echo. Three in every category: the sealed city, the system that runs it, and outside. **MACRO 3 SWEEP** on every preset.
  - Leads: Golden Glide, Pursuit Sync, Theremin Wind.
  - Pads: String Machine, Tape Choir, Overgrown Sunrise.
  - Basses: Pleasure Pulse (hold a note: a sequencer bass runs), Enforcer Bass, Pedal Drone.
  - Keys: Phaser Piano, Ring Mod Bells, Rusted Organ.
  - Arps: Sample And Hold, Mainframe Chatter, Berlin Run.
  - Plucks: Glass Pluck, Tracer Ping, Ruin Harp.
- **3 have a version on the free orchestra** (the Sonatina Symphonic Orchestra), played once it's downloaded: String Machine (the whole string section over the string machine), Tape Choir (the large choir, worn by tape) and Ruin Harp (the concert harp).
- **SWEEP** (FX page, SIGNATURE slot), our own design: the 1970s analogue filter sweep as a performance, locked to the song.
  - SHAPE: UP, DOWN or UP-DOWN, over LENGTH (half a bar to 8 bars). CENTER and RANGE set where it sweeps and how wide (2 to 9 octaves).
  - RESONANCE rises with the sweep to all of itself at the top: the near-scream at the peak. FILTER: LOW-PASS (24 dB) or BAND-PASS (a narrower, vocal sweep). PHASER: a phaser riding the cutoff.
  - AMOUNT brings the filter in from fully open; the level is kept, so turning it up sweeps the sound without making it quieter. At AMOUNT 0 your sound passes untouched.
  - AMOUNT, RESONANCE and CENTER can be moved from the mod matrix (FX Sweep). Its page shows the sweep's path in time with the cutoff now, and the filter's response.

## 0.86.0

**HYPERDRIVE gets two new signature effects, HYPERJUMP and NAVICOMPUTER, in place of LIGHTSPEED, which is gone.**

- **LIGHTSPEED is removed** (your call: it didn't add anything musical). Projects that had it switched on load without it.
- **HYPERJUMP** (FX page, SIGNATURE slot), our own design: a build and a drop in time with the song, always landing on the bar line.
  - Through the build (LENGTH: 1, 2 or 4 bars) the sound climbs a step each beat up to RISE (up to +12 semitones), is chopped faster and faster (quarters, eighths, sixteenths, thirty-seconds: CHOP sets how deep), thins out and narrows to the middle.
  - On the bar line it snaps back, full and wide, with a HIT: a deep boom and a burst of space. The boom follows the music, so silence stays silent.
  - MODE: LOOP builds in the second half of every 2 x LENGTH bars and drops on the next; ONCE builds once from the next bar line after you turn it up, then stays landed.
  - AMOUNT, RISE and CHOP can be moved from the mod matrix (FX Hyperjump). Its page shows the build as a warp tunnel closing in, the beats counting to the drop, and a flash as it lands.
- **NAVICOMPUTER** (FX page, SIGNATURE slot), our own design: every note you play moves through a 16-step pattern, in time with the song and in your KEY and SCALE. A held chord becomes a riff; a held note becomes a computer's line.
  - Each note moves by its own steps of the scale, so a chord stays in key (in C major, B's fifth is F, not F#).
  - Eight PATTERNS (ASCEND, DESCEND, FIFTHS, OCTAVES, TRILL, GALLOP, COMPUTER, SIGNAL); DIVISION 1/16, 1/8, 1/16 T or 1/4.
  - AMOUNT brings the steps in a few at a time (the pickups first, the downbeats last): a little, an occasional jump; all the way, the whole pattern. CHAOS gives steps other moves, a new choice each bar; GLIDE slides between moves.
  - It moves the synth's notes themselves, not the audio, so nothing smears. AMOUNT, CHAOS and GLIDE can be moved from the mod matrix (FX Navicomputer).
- **HYPERDRIVE's MACRO 3** is now NAVICOMPUTER on the held sounds (the leads, pads and keys: G minor) and HYPERJUMP on the rhythmic ones (the basses, arps and plucks). At the macro's left every preset sounds as before. Hero's Fanfare, Starbound Choir, Galaxy Strings and Elder Hum carry the LIMITER at -1 dBFS as a ceiling (moving their notes onto their brightest pitches jumped up to 9 dB).

## 0.85.0

**MACHINE SUPREMACY, a new expansion: a neon megacity's street, towers and net, built round a new signature effect, JACK-IN.**

- **MACHINE SUPREMACY** (MS01-MS18), our own sounds and phrases. Three in every category: the street, the towers, the net. **MACRO 3 JACK-IN** on every preset: something breaks into the sound and takes the phrase over.
  - Leads: Gutter Snarl, Chrome Executive, Ghost Signal.
  - Pads: Smog Cloud, Penthouse Glass, Corrupted Choir.
  - Basses: Club Pump (pumping in time with the song), Corporate Reese, Flatline Growl.
  - Keys: Punk Riff (play power chords), Elevator Bells, Dead Pixel Keys.
  - Arps: Gang Drums, Boardroom Sequence, Packet Storm.
  - Plucks: Street Stab, Tower Ping, Bitrot Pluck.
- **3 have a version on the free libraries**, played once the library is downloaded: Corrupted Choir (the orchestra's choir, crushed), Punk Riff (a Gretsch, Black And Green Guitars) and Gang Drums (Big Rusty Drums).
- **JACK-IN** (FX page, SIGNATURE slot), our own design: it keeps listening and, in time with the song, takes slices of what you play over.
  - SLICE: eighths, sixteenths, thirty-seconds or sixteenth triplets. AMOUNT: how many are taken (at full nearly all).
  - A taken slice comes back from the last beat to two bars (REACH): replayed, reversed, stuttered, an octave up or down; CRUSH grinds some of them; DROPS ends a beat now and then in a tape stop.
  - CHAOS: low keeps to replays and stutters from whole beats back (the rhythm holds); high brings reverses and octaves from anywhere.
  - Every change crossfades, so nothing clicks; at AMOUNT 0 your sound passes untouched.
  - AMOUNT, CHAOS and CRUSH can be moved from the mod matrix (FX Jack-In). Its page shows the phrase as a grid of slices, each lit by what it became.

## 0.84.0

**GUNSLINGER, a new expansion: the spaghetti-western sound, built round a new signature effect, CANYON; five more free libraries to download in the plugin.**

- **GUNSLINGER** (GS01-GS18), our own sounds and phrases. **MACRO 3 CANYON** on every preset: the sound sent into a canyon, its walls answering.
  - Leads: Lonesome Whistle, Duel Trumpet, Harmonica Wind.
  - Pads: Prairie Dusk, Men's Chant, Heat Shimmer.
  - Basses: Dusty Upright, Baritone Twang, Gallop Bass.
  - Keys: Saloon Piano (a honky-tonk: two strings to every note pulled apart), Mission Bells, Jaw Harp.
  - Arps: Hoofbeats, Banjo Roll, Twang Picking.
  - Plucks: Twang Pluck, Archtop Strum, Spur Jangle.
- **14 have a version on the free libraries**, played once the library is downloaded; until then the synthesized version plays. A Gretsch Anniversary and a Hofner Club (twang), an archtop guitar, a 1958 double bass, a 5-string banjo and a 6-string banjo; VCSL's harmonica, tubular bells, woodblock and claves; the orchestra's trumpet, strings and choir; the Salamander (twice, for the honky-tonk). Lonesome Whistle, Heat Shimmer, Gallop Bass and Jaw Harp are synthesized only (no free whistling or jaw harp could be found).
- **CANYON** (FX page, SIGNATURE slot), our own design: AMOUNT sends the sound into a canyon.
  - Three near walls slap it back (SIZE: the first 45 to 200 ms after the sound), each from its own side and darker the further it is.
  - The far wall replies in time with the song (FAR: a quarter note to two bars), bouncing from side to side, darker each time (REPEATS: how many come back).
  - TONE (how much top the rock gives back) and WIDTH.
  - Turned down, the echoes already out there still come back; at 0, once they've died, your sound passes untouched.
  - AMOUNT, SIZE and REPEATS can be moved from the mod matrix (FX Canyon). Its page shows a canyon at sundown, each wall lighting up as its echo returns.
- **Five more free libraries to download in the plugin**, credited in ABOUT:
  - **Black And Green Guitars** (Karoryfer Samples, CC0, about 560 MB): a Gretsch Anniversary and a Hofner Club.
  - **Shinyguitar** (Karoryfer Samples, CC0, about 440 MB): an archtop guitar.
  - **Meatbass** (Karoryfer Samples, CC0, about 280 MB): a 1958 double bass.
  - **ganjo** (itsclipping, CC0, 25 MB): a 6-string banjo.
  - **Kay 5-String Banjo** (FlameStudios, SFZ by S. Christian Collins, GPL-3.0, about 400 MB to download; the author's editing files in it are skipped, so it takes 20 MB on disk).
- **SFZ reading:**
  - Key switches given as a range (`sw_lolast` / `sw_hilast`, used by the Kay banjo) work now.
  - A library's Sforzando bank file can name its sample folder (Shinyguitar does); PR7-K reads it now. Without it, Shinyguitar found none of its samples.

## 0.83.0

**SANDSEA rebuilt: 18 new presets round COLOSSUS, 15 of them with versions on the free sample libraries.**

- **SANDSEA, rebuilt from the ground up** (SS01-SS18; the old presets are gone). Three columns in every category: the deep desert, the desert people and the invaders. **MACRO 3 COLOSSUS** on every preset: from the sound as it is to enormous (an octave under it, a vast hall, a boom under each new note), keeping its loudness within about 3 dB.
  - Leads: Keening Voice, Duduk Lament, Colossus Horn.
  - Pads: Sand Sea, Chant Circle, Pipes of Arrival.
  - Basses: Worm Rumble, Didgeridoo Bass, Iron Engine.
  - Keys: Sun Gong, Kanun, Spice Bells.
  - Arps: Thumper, Hand Drum Rite, War Drums.
  - Plucks: Mbira Dune, Desert Oud, Frame Drum Strike.
- **15 have a version on the free libraries**, played automatically once the library is downloaded; until then the synthesized version plays. The libraries: the orchestra's choir and brass, the Versilian collection (ocean drum, didgeridoo, gong, zither, finger cymbals and bell tree, slit drum, darbuka, frame drum, mbira), Squidpipes, Big Rusty Drums and Gogodze Phu. Duduk Lament, Iron Engine and Desert Oud are synthesized only (no free duduk or oud can be downloaded without an account).
  - The pitches of the untuned instruments (the gong, frame drum, slit drum, didgeridoo and finger cymbals) were measured or estimated here, not given by the libraries: tell us if one sounds out of key.
- **SFZ KEY TRACK** (per oscillator, set by presets): a sample chosen by SFZ KEY can now follow the keyboard from that key, so one recorded drum, gong or didgeridoo can be played as a tuned instrument.
- **SFZ reading:**
  - Fixed: Big Rusty Drums didn't load. Its files include others by a path from the main file's folder; PR7-K now looks there.
  - Fixed: its kick played about six semitones sharp. Libraries can pass a controller through a curve before it sets tuning or level (`<curve>`); those curves are read now.
  - A library's filter set by a controller other than the mod wheel (Squidpipes' drones) takes the controller's starting value: it sounded muffled.
  - Legato layers (played only when one note slides into the next) are left out: they used to sound with every note, doubling it.
- **Fixed: the HALO drive could become dangerously loud.** On loud, bright sound HALO's circuit model sometimes fails to settle, and when it did, the error carried on from sample to sample and kept growing: one of our random-settings tests reached +120 dB. Now no point in its 9-volt circuit can go past 45 volts, so the worst it can do is distort; the sound whenever it settles (normal playing) is exactly as before, checked sample for sample.

## 0.82.1

**A crash fix for presets on looped samples.**

- **Fixed: the plugin could crash the studio when you changed presets while a looped sampled note was still sounding** (reported on Sanctuary Organ, whose orchestra choir loops). When a preset changes, notes already sounding keep playing from the old preset's samples. PR7-K used to free those samples a fixed time later (the longest sample's length plus 2 seconds), which is safe for a piano but not for a looped sound: a held chord or the sustain pedal can keep it going for ever, and it then read memory that had been freed. Now old samples are kept until no note is reading them. The sound is unchanged.

## 0.82.0

**COLOSSUS, a new signature effect: the sound made enormous; three more free sample libraries.**

- **COLOSSUS** (FX page, SIGNATURE slot): one knob, SIZE, takes your sound from as it is to colossal. It's the centrepiece of the rebuilt SANDSEA expansion, which comes in a later release.
  - An octave under the sound (DEPTH), darkened by TONE.
  - The sound and its octave driven heavier (WEIGHT).
  - A vast hall behind it, ringing 2 to 10 seconds (HALL), as wide as WIDTH.
  - A deep boom under each new note you play (BOOM): one per chord, and only from notes played, so a held pad never sets one off.
  - The level is kept as SIZE rises: bigger, not just louder. At SIZE 0 your sound passes through untouched.
  - Its page shows dunes at dusk, a vast shape rising over the horizon as SIZE grows, the hall's rings spreading behind it and the ground jumping with each boom. Our own design.
- **Three more free libraries to download in the plugin** (all by Karoryfer Samples, public domain):
  - **Big Rusty Drums** (about 710 MB): an oversized drum kit, recorded huge.
  - **Gogodze Phu Vol I** (about 90 MB): Ghanaian bobobo hand drums and a cajon.
  - **Squidpipes** (about 53 MB): bagpipes.
  - Credited in ABOUT.
- **SFZ:** a library's own controller settings are used now. Drum libraries mix their microphones (close, overhead, room) on MIDI controllers with starting values set in the file; PR7-K ignored them, so every microphone layer would have played at once. Controllers other than the mod wheel and the sustain pedal now sit at the library's starting values, which choose the layers and set their level, tuning and pan.

## 0.81.0

**NEW EDEN, an expansion of a theocracy that took power by force, built round LOCKSTEP; two new free sample libraries.**

- **NEW EDEN** (NE01-NE18): a near-future theocracy, its church, its regime and the women who keep their own voice. Every category has three sides. Our own sounds and phrases.
  - The church: Cantor, Sanctuary Organ, Pedal Bourdon, Chapel Bells, Psalm Chimes, Handbell Choir.
  - The regime: Command Brass, State Anthem, Iron Boots, Toll, Drum Roll, Drill Snare.
  - The women: Lone Hymn, Glass Prayer, Undertone Bass, Contraband Piano, Hidden Letters, Thread Pluck.
  - **MACRO 3 is LOCKSTEP on every preset.** At its left the sound plays as built; turned up, it's drilled into a march. MACRO 2 is SPACE as always.
  - **The libraries (13 presets):** the organ and pedal stops, tubular bells, hand chimes, glockenspiel and rope-tension snare play the Versilian Community Sample Library; the snare roll plays Sam's Sonor; the brass, choir, strings and horns, low-string ostinato and harp play the orchestra; Contraband Piano plays the Salamander Grand. Sanctuary Organ uses two (the organ with the orchestra's choir under it) and switches once both are in.
  - Glass Prayer stays on PR7-K's own glasses: the library's wine glasses only go down to D5, too high for its chords.
  - Until the libraries are downloaded, every preset plays PR7-K's own synthesized version.
  - Levelled by measurement to sit with the other banks, both versions.
- **LOCKSTEP**, a new signature effect (FX page, SIGNATURE slot): one knob, AMOUNT, forces your sound into lockstep.
  - It's cut into steps in time with the song (STEP: 1/4, 1/8, 1/16 or eighth-note triplets), each open for GATE of the step, the steps off the beat lower by ACCENT. The level lost to the cut is made up from the pattern itself, so it doesn't pump.
  - SQUEEZE flattens it, every note the same, its level kept.
  - STAMP puts a boot on stone on every step (a crack and a low thud), only while you play, so silence stays silent.
  - At AMOUNT 0 your sound passes through untouched.
  - Its page shows a parade ground: the steps of two bars, the one now lit, ranks of figures lining up as AMOUNT rises. Our own design.
- **Two more free libraries to download in the plugin:**
  - **The Versilian Community Sample Library** (public domain; about 2.5 GB once unpacked): pipe organ, bells, chimes, mallets, percussion, harps and more. Its pianos, harpsichord, electric instruments and reeds are skipped (the Salamander and the orchestra already cover them).
  - **Sam's Sonor** (CC BY-SA; about 36 MB): a real drum kit.
  - Credited in ABOUT.
- **SFZ:** AMP_VELCURVE_N is played now (a sample's level by velocity, point by point), so the libraries' soft notes are as quiet as their makers set them.
- **SFZ KEY** (new, per oscillator): play one key's samples from every key, at their recorded pitch. Drum libraries put each drum on one key; with this, a snare plays from any key. PLAYED (the default) is as before.
- A preset's library version can now use more than one library; it plays once all of them are downloaded.

## 0.80.0

**DROWNED DECO, an expansion of a city under the sea falling into madness, built round SUBMERGE.**

- **DROWNED DECO** (DD01-DD18): a city built under the sea in the 1940s, from its last party to the silence after. Every category has three sides, in time. Our own sounds and phrases.
  - The last party (1940s jazz, already a little warped): Ballroom Clarinet, Chandelier Strings, Upright Swing Bass, Cocktail Piano, Gin Fizz Swing, Vibraphone Toast.
  - The fall into madness: Mad Theremin, Flooding Halls, Pressure Groan, Broken Record Piano, Panic Pulse, Snapped Strings.
  - The silence after: Drowned Trumpet, Abyssal Choir, Trench Drone, Sunken Celesta, Sonar Sweep, Bubble Pluck.
  - **MACRO 3 is SUBMERGE on every preset.** MACRO 2 is SPACE as always.
  - **The libraries:** Cocktail Piano and Broken Record Piano play the Salamander Grand once it's downloaded; Ballroom Clarinet (solo clarinet), Chandelier Strings (the string section), Abyssal Choir (the large choir), Upright Swing Bass (solo bass, plucked), Sunken Celesta (celeste), Gin Fizz Swing (vibraphone) and Snapped Strings (the section's pizzicato) play the orchestra once it's downloaded.
  - Until the libraries are downloaded, every preset plays PR7-K's own synthesized version.
  - Levelled by measurement to sit with the other banks, both versions.
- **SUBMERGE**, a new signature effect (FX page, SIGNATURE slot): one knob, DEPTH, sinks your sound from dry land to the sea floor.
  - The water closes over it: the top goes, as dark as MURK says.
  - The pressure bends the pitch, unevenly, never in a steady rhythm (CURRENT, up to about 16 cents either way).
  - Bubbles rise, each a little note climbing as it goes (BUBBLES). They only rise while you play, so silence stays silent.
  - The sea's dark wash surrounds it (SEA), as wide as WIDTH.
  - The level is kept, and at DEPTH 0 your sound passes through untouched.
  - Its page shows a ballroom's arched window going under: the water rising up the glass, the light fading to the sea's, the bubbles rising, the glass swaying with the pressure. Our own design.

## 0.79.0

**STOLEN SKY, an expansion of a perfect town under a false sky, built round AFTERMATH.**

- **STOLEN SKY** (SK01-SK18): a hidden town built inside a mountain after the world ended. Every category has three sides. Our own sounds and phrases.
  - The perfect town: Picket Fence Whistle, Painted Sky, Cul-de-Sac Bass, Quiet Kitchen Piano, Sprinkler Arp, Lullaby Box.
  - The truth underneath: Vent Shaft Lead, Concrete Lung, Generator Bass, Underground Piano, Surveillance Arp, Steel Drip.
  - The end of the world: Last Broadcast, Ash Snow, Countdown Bass, Final Morning Piano, Evacuation Arp, Falling Ash Piano.
  - **MACRO 3 is AFTERMATH on every preset.** MACRO 2 is SPACE as always.
  - **Cold, sad pianos at its heart:** Quiet Kitchen Piano, Underground Piano, Final Morning Piano, Sprinkler Arp and Falling Ash Piano play the Salamander Grand once it's downloaded.
  - **The orchestra:** Picket Fence Whistle on a solo flute, Last Broadcast on a solo violin, Ash Snow on the full string section, Countdown Bass on celli and basses, once the orchestra is downloaded.
  - Until the libraries are downloaded, every preset plays PR7-K's own synthesized version.
  - Levelled by measurement to sit with the other banks, both versions.
- **AFTERMATH**, a new signature effect (FX page, SIGNATURE slot): one knob, SEAL, takes your sound from under an open sky into a sealed concrete room.
  - The room closes in and its walls ring (ROOM sets its size, RING how long it rings).
  - The top of the sound darkens (DARK).
  - A mains hum and a ventilation shaft's air rise underneath (HUM, at 50 or 60 Hz). They only sound while you play, so silence stays silent.
  - The level is kept, and at SEAL 0 your sound passes through untouched.
  - Its page shows the sky being sealed over: concrete walls slide in, the ceiling comes down over the stars, the room rings, a vent glows with the hum. Our own design.

## 0.78.0

**ORBIT: 12 presets in bank A (A48-A59) built on your Orbit wavetables.**

- **The presets:** Orbit Lead, Orbit Reed and Comet Lead (leads); Gravity Bass, Ellipse Bass and Hollow Moon Bass (basses); Orbit Pad, Nebula Pad and Halo Pad (pads); Satellite Keys and Moonlight Keys (keys); Orbit Arp.
- **Every one circles its table.** The Orbit tables come back round to where they started, so TRAVEL loops through each one with no jump, in time with your song: some turn every eighth note, others once every four bars.
  - On Nebula Pad each note starts its own turn, so a chord's notes drift apart and back.
  - On Orbit Arp the whole run turns together, once a bar.
- **Macros:** MACRO 1 BRIGHT, MACRO 2 SPACE, MACRO 3 ORBIT (how far round the table the tone travels).
- **The tables stay on your computer.** Their licence isn't known, so they're not in the plugin. Put the 17 WAV files in a folder named **Orbit Wavetables** inside the **Libraries** folder in your PR7-K presets folder. Without it, each preset plays one of PR7-K's own tables instead and shows MISSING.
- **Some of the tables are very thin on their own:** almost nothing at the note's own pitch, their energy high up. So the leads carry a quiet sine at the note's pitch and darker filters.
- Levelled by measurement to sit with the other presets. Our own settings, not tuned by ear.
- **Your own presets in bank A** now start from A60, after the factory ones. Any you'd already saved at A48-A59 are all still there: each shares its slot number with the new factory preset and is listed just after it.

## 0.77.0

**TWIN SPIRES, an expansion of two sister cities, built round OVERCHARGE.**

- **TWIN SPIRES** (TS01-TS18): a gilded city of inventors above and a grimy, chemical one below, with sounds for each and for where they meet. Our own sounds and phrases.
  - The city above: Spire Fanfare (bright brass), Gilded Strings, Clockwork Bass (staccato), Salon Harpsichord, Clockwork Gears (a ticking arp), Gear Pluck.
  - The city below: Fuse Lead (a punk lead with grit and glide), Toxic Fog (a smoky, chemical haze), Pipe Growl (a distorted machine bass), Broken Music Box, Fuse Countdown (a fizzing randomized arp), Spark Pluck.
  - Where they meet: Crystal Whistle, Blue Glow Choir, Wobble Drop (a synced wobble bass), Heartbreak Piano, Neon Alley (a gated chord pulse), Glass Shard.
  - **MACRO 3 is OVERCHARGE on every preset.** MACRO 2 is SPACE as always.
  - Spire Fanfare, Gilded Strings, Clockwork Bass, Salon Harpsichord and Heartbreak Piano play the free orchestra library's recordings (trumpets and horns, the string section, celli and basses, its harpsichord, its grand piano) once it's downloaded, and PR7-K's own synthesized versions until then.
  - Levelled by measurement to sit with the other banks; full OVERCHARGE keeps the loudness within about 1 dB.
- **OVERCHARGE**, a new signature effect (FX page, SIGNATURE slot): unstable magic. One knob, CHARGE:
  - **Its first half charges the sound:** crystal tones ring above whatever you play (an octave, an octave and a fifth, and two octaves up, always in tune with your notes), and shimmering repeats climb an octave each.
  - **Its second half overloads it:** the energy breaks up in bursts at random moments (short stutters, crushed digital steps, the pitch jolting up or down), with a burn and crackling sparks, more often and more violently with CHAOS.
  - GLOW sets how much of the crystal tones, TONE their brightness, WIDTH how far they spread.
  - The level is kept, so it gets wilder, not louder. At CHARGE 0 your sound passes through untouched.
  - Its page shows a glowing crystal that cracks and throws arcs of energy as it overloads. Our own design.

## 0.76.0

**MAESTRO, an epic trailer-orchestra expansion, built round LEGION; wavetable packs from your own computer.**

- **MAESTRO** (MA01-MA18): the orchestra of a film trailer's big moments. Leads: Hero Horns, Soaring Violins, Lone Trumpet. Pads: Rising Strings (trembling tremolo), Choir of Thousands, Dark Low Strings. Basses: Brass Hits, Ostinato Cellos (a driving sixteenth-note arp), Tuba Weight. Keys: Trailer Piano, Celesta Wonder, War Drums Hit (timpani). Arps: Racing Spiccato, Pulse Brass (a galloping rhythm), Rising Tension (ticking col legno). Plucks: War Pizzicato, Harp Fall, Clock Strings. Our own sounds and phrases.
  - **Every preset plays the orchestra library's own recordings** (the free Sonatina Symphonic Orchestra, the one HYPERDRIVE uses) once it's downloaded, and PR7-K's own synthesized orchestra until then.
  - **The mod wheel is the dynamics on every preset.** On the recordings it fades between their soft and loud playing; on the synthesized versions it makes them brighter and a little louder.
  - **MACRO 3 is LEGION on every preset**: from one player to a full section. MACRO 2 is SPACE as always.
  - Levelled by measurement to sit with the other banks; full LEGION keeps the level within about 1 dB, and every preset has the LIMITER at -1 dBFS as a ceiling (a full section's stacked attacks can add up).
  - The orchestra's section-string recordings fade after about five seconds, so Soaring Violins and Rising Strings keep PR7-K's own strings quietly underneath to hold long notes.
- **LEGION**, a new signature effect (FX page, SIGNATURE slot): SIZE takes a sound from one player to a section of nine. Each added player plays a little late (LOOSE), drifts slowly in and out of tune (DETUNE), stands at its own place across the stage (SPREAD) and is a touch darker (TONE). The sound stays the same loudness as players join: bigger, not louder. At SIZE 0 your sound passes through untouched. Its page shows the stage from above, each player lighting up as it joins. Our own design.
- **Wavetable packs.** A preset can now use a wavetable from a pack on your computer without carrying the file itself, for packs whose licence doesn't allow passing their files on. Put the pack's folder in the presets folder's **Libraries** folder. Without the pack, the oscillator plays one of PR7-K's own tables and its TABLE box says which file is missing; its menu names the pack and can look for it again once it's in place. Your own presets and projects still carry any table you've loaded inside them.
- **Fixed: some SFZ libraries loaded silent.** A library that builds the names of the files it includes from its own shorthand (as the orchestra library's grand piano does for its velocity layers) loaded nothing; it now loads (358 regions for that piano).

## 0.75.0

**Orchestral dynamics on the mod wheel, the libraries' own filters, and key switches.**

- **The mod wheel plays dynamics on sampled instruments.** The orchestra library's "Performance" patches (in its *Brass - Performance*, *Strings - Performance* and other folders) now play as their makers meant: every layer of a note starts together, and the mod wheel fades between the soft, medium and loud recordings while the note holds, and raises the level as it goes. On the violins the wheel spans about 25 dB from bottom to top. Until you first move the wheel, each patch sits where its makers set it (most at about three quarters).
- **The libraries' own filters now play**, for every SFZ sound: softer notes and a lower wheel are darker, louder ones brighter, as each library's makers set them. A soft trumpet is mellow, a loud one bright, instead of the same recording only quieter.
- **Key switches.** The orchestra's "KS" patches hold several playing styles in one instrument (for the horns: sustain, marcato, staccato, legato), chosen by keys below or above the playing range (C6-F6 for the horns, C0-A0 for the full strings). Pressing one switches the style and plays nothing, not even the other oscillators. The oscillator's SFZ line shows the style chosen ("Horns KS · MARCATO"), and its menu lists them all, so you can pick one with the mouse too.
- **Levels the libraries set per group now count** (SFZ's GROUP_VOLUME, MASTER_VOLUME, GLOBAL_VOLUME, GROUP_TUNE).
- **HYPERDRIVE's orchestra versions**, which use these libraries, are re-levelled to the loudness you approved where the libraries' own levels moved them. Played softly they're now darker, as the library intends.
- Not played yet: the libraries' own envelopes (PR7-K's AMP shapes every note), legato transitions, and controllers other than the mod wheel and the sustain pedal.

## 0.74.1

**A new look for the neon finishes, and a FINISH chooser in SETTINGS.**

- **Black keys and knobs in neon rings** (the same look as PR7-G 0.59.0). On Pearl Black and Pearl White + Neon, every key and knob is now black, as on Pearl White, and the pink-to-red-to-orange moves to the rings round them:
  - the bezels round the FX page's footswitches and the surrounds of the small keys (lit along the top and darker at the front, as the chrome is);
  - the glowing ring round each knob on the front panel (a little brighter, since it's a light);
  - the MOD and EXPR wheels, now black rubber with the neon in their ribs.
- **Pearl White doesn't change**, apart from the fix below (compared pixel for pixel before and after).
- **The front panel's knob names are readable on the white finishes.** CUTOFF, RESONANCE, MACRO 1-3, ATTACK and RELEASE were printed in white, which vanished into Pearl White and Pearl White + Neon; they're now in the unit's dark ink there. Pearl Black is unchanged.
- **SETTINGS > FINISH**: choose Pearl White, Pearl White + Neon or Pearl Black, as in PR7-G. PR7-K had the three finishes but no way to pick one (it stayed on Pearl Black). Your choice is saved on this computer, so every PR7-K you open uses it, and the window redraws as soon as you click.

## 0.74.0

**GRAND CINEMA, a cinematic piano expansion, built round BLOOM.**

- **GRAND CINEMA (GC01-GC18)**, the modern film and trailer piano in a balanced mix of intimate, vast, epic and dark: Lone Melody, Octave Theme and Halo Lead (leads); Piano Over Strings, Reverse Swell (the piano heard backwards, swelling up and cut off) and Cathedral Air (pads); Trailer Boom, Low Drone Piano and Muted Ostinato Bass (basses); Intimate Felt (the centrepiece: a thick felt, heard from inside the lid, hammers and pedal audible), Concert Hall Grand and Epic Grand (keys); Rising Ostinato, Tension Pulse and Cascading Light (arps); Prepared Grand, Muted Grand and Detuned Upright (plucks). Our own sounds and phrases.
- **Every preset plays the real piano** once the free Salamander Grand is downloaded (the same download as the bank A pianos), keeping its extra parts: octaves, a synth halo, strings, a drone, the boom, a detuned second string. Until then each plays PR7-K's own synthesized piano.
- **MACRO 3 is BLOOM on every GRAND CINEMA preset**: at the left the piano as built, turning it up brings in the strings ringing along and the hall opening out.
- **BLOOM, a new signature effect** (the SIGNATURE slot's seventeenth): a piano's undamped strings ringing in sympathy with what you play (tuned to the notes sounding, an octave below, an octave and an octave and a fifth above, ringing on after the keys let go for as long as RING says; a note a half step off sets nothing ringing), and a hall that opens out the longer you hold (SWELL). AMOUNT, STRINGS, RING, SIZE, SWELL, TONE, WIDTH; AMOUNT, STRINGS and SIZE can be moved by the mod matrix. Its page shows a piano's strings from above, the ringing ones shimmering, the hall glowing behind. At AMOUNT 0 it leaves the sound untouched. Our own design, about 1.3% of a CPU core.
- Levels set by measurement: about -17 loudness, full BLOOM adds about 2.5 dB; the percussive presets are set by their peaks. Reverse Swell on the real piano is the quietest (a recorded note fades as the backwards swell rises).

## 0.73.1

**You can now see the orchestra (or piano) downloading.**

- In 0.73.0, clicking DOWNLOAD on a HYPERDRIVE preset showed nothing: the download's progress was only on an oscillator's SFZ line, which the front panel hides and which those presets don't have until the orchestra is in. The download itself ran; you just couldn't tell.
- Now the front panel's screen shows DOWNLOADING THE ORCHESTRA with the percentage and a bar (then UNPACKING), and the header shows ORCHESTRA n% on every page.
- If a download fails, the screen says why, and PR7-K offers it once more with the reason.

## 0.73.0

**HYPERDRIVE, a new expansion with a real orchestra: GET THE ORCHESTRA, looping samples, and LIGHTSPEED.**

- **HYPERDRIVE (HD01-HD18)**, inspired by the late-'70s and early-'80s space-opera film scores: heroic brass fanfares (Hero's Fanfare), a lonely horn at sunset (Desert Horizon), a robot's chirping whistle (Cockpit Chirp), a men's choir (Starbound Choir), shimmering strings (Galaxy Strings), an old mystical hum (Elder Hum), a marching low-brass ostinato (Iron March), a starfighter's idling engines (Sublight Drone), a spaceport dance band's plucked bass, combo organ and riff in seven (Dive Bar Bass, Spaceport Organ, Seven Step Band), a twinkling celesta (Starfield Celesta), a dark low piano (Ominous Piano), racing strings (Racing Strings), a navigation computer (Navigation Beeps), and three plucks (Royal Harp, Battle Pizzicato, Moon Tines). Our own sounds and phrases; nothing from the films is named.
- **MACRO 3 is LIGHTSPEED on every HYPERDRIVE preset**: at the left the sound as built, turning it up makes the jump to lightspeed and back.
- **LIGHTSPEED, a new signature effect** (the SIGNATURE slot's sixteenth): JUMP sends streaks of the sound up in pitch (up to two octaves, spooling up like engines and falling back), out to the sides, with a whoosh sweeping up behind them that follows how loud you play, while the sound itself rushes past. RISE, STREAKS, WHOOSH, WIDTH and TONE shape it; JUMP, RISE and WHOOSH can be moved by the mod matrix. Its page draws a starfield stretching into streaks. At JUMP 0 it leaves the sound untouched.
- **GET THE ORCHESTRA.** Twelve HYPERDRIVE presets play real recordings once the free Sonatina Symphonic Orchestra (about 1.4 GB, by Mattias Westlund and Paul Eastman, CC Sampling Plus 1.0) is downloaded, the same way the piano presets use the Salamander: trumpets and horns, a solo horn, a large choir, the string section, trombones and tuba, a solo double bass, celesta, staccato strings, clarinet, harp and pizzicato (Ominous Piano uses the Salamander). Until then they play PR7-K's own synthesized orchestra. Loading one asks once whether to get it; once it's in, a preset you haven't edited switches over by itself. Galaxy Strings keeps its synth strings underneath, quieter: the library's section strings stop after about four seconds, so the synth layer carries long chords.
- **SFZ: looped samples and velocity crossfades.** Samples with loop points (in the SFZ file or the WAV itself) now hold for as long as you hold the key, and loop-sustain ones stop looping when you let go. Instruments that blend velocity layers into each other (xfin/xfout) blend smoothly. Still not played: the files' own filters and envelopes (soft notes are quieter, not darker) and mod-wheel crossfades.
- Every level was set by measurement (about -17 loudness, peaks under -3 dBFS at rest and under -2 at full LIGHTSPEED).

## 0.72.0

**The real piano in the expansions: seven expansion piano presets play the Salamander Grand once it's downloaded.**

- **Seven expansion presets now have two versions.** Felt Memory and Tesseract (LAST LIGHT), Echo Piano (DREAMSTATE), Memory Loop (UNSPOKEN), Lament Piano (ASCENSION), Distant Piano (DUSTFALL) and Home Piano (SUPERPOSITION) play the sampled Salamander Grand when it's on your computer, with everything else about the preset kept: its echoes, reverbs and other effects, its macros, and its MACRO 3 centrepiece (GRAVITY, DREAM, LEVIATHAN and so on). Each is a little darker or brighter to suit its mood (the FILTER follows the keys, so BRIGHT and the other filter macros still work).
- **Without the piano, nothing changes.** Until the Salamander is downloaded, these seven play PR7-K's own synthesized piano, exactly as before (checked: every one renders byte for byte as in 0.71.0). Loading one asks once whether to get the piano; once the download finishes, a preset you haven't edited switches over by itself.
- **Levels.** The sampled versions were set by measurement to sit where the synthesized ones do (about -17 to -18.5 loudness). Where a real hammer strike would have peaked over -2 dBFS, they sit up to 1.5 dB quieter instead. The LIMITER holds a -1 dBFS ceiling.
- A project or a saved preset keeps whichever version was playing when it was saved.

## 0.71.0

**A sampled grand piano: the new SFZ oscillator, seven piano presets, and GET THE PIANO.**

Built for Windows and Linux; there's no macOS build from this version on.

- **SFZ, a new oscillator WAVE.** Any oscillator can now play a multi-sampled instrument from an SFZ file (the open format many free and paid sample libraries come in). Each key plays its own recording, and it goes through the FILTER, VOICE, SHAPERs, sends, insert buses and every effect like any other wave; TRANSPOSE, FINE, the pitch wheel, glide, vibrato and the PITCH envelope move it too. Load one from the oscillator's SFZ line (or drop an .sfz file on the oscillator); the picture shows its key map. What it reads:
  - each sample's keys and the key it was recorded at, its tuning, volume and pan;
  - velocity layers, and how much softer notes get inside a layer;
  - round-robins and random alternates;
  - **release samples**, played when a key lets go (after the pedal), quieter the longer the note was held;
  - samples that ring on after the key (a piano's undamped top strings), and the sustain pedal's own sounds;
  - regions that play only with the pedal down or up.
  What it leaves out (loops, the file's own filters and envelopes, key switches) is listed in the SFZ line's menu; the AMP shapes the notes instead.
- **Streamed from disk.** Only the first quarter second of each sample is kept in memory; the rest is read from disk as it plays, so a big library loads in seconds and fits easily. Live, PR7-K never waits for the disk; a bounce always does, so it comes out whole.
- **Presets and projects remember where the file is**, never the samples. If you move a library to another drive, load any SFZ from its new folder once and your presets find it again. One that can't be found says NOT LOADED and plays nothing.
- **Seven piano presets, A41-A47**, on the Salamander Grand Piano (a Yamaha C5 recorded at 16 strengths, by Alexander Holm, free under CC-BY): Salamander Grand, Felt Grand, Pop Grand, Tape Piano, Ambient Piano, Piano And Pad and Starlight Piano. Each has MACRO 1 (ROOM, FELT, GRIT, WEAR, HAZE, PAD, TRAIL) and MACRO 2 SPACE. Their levels keep the piano's real dynamics: a medium touch sits a little under the synth presets, and the LIMITER stops the hardest chords at -1 dBFS.
- **GET THE PIANO.** The piano isn't inside the plugin (it would make every download about 750 MB). The first time you load a piano preset, PR7-K offers to download it from freepats.zenvoid.org: about 742 MB, unpacked to about 714 MB in PR7-K's presets folder, once per computer. The oscillator's SFZ line shows the progress and can cancel it. ABOUT credits the library.
- Linux builds now use libcurl for the download (Windows and macOS use their own).

## 0.70.0

**Plucks: three new plucks in every expansion, 75 in all.**

Every expansion now has a sixth kind of preset, PLUCK, in slots 16-18 (NR16-NR18, HF16-HF18 and so on). Your existing presets keep their slot numbers.

- **Built round each bank's centrepiece.** A pluck's short notes leave gaps, and MACRO 3's effect lives in them: the rain's drops land on NEON RAIN's plucks, SIROCCO answers SANDSEA's, LIGHTTRAIL's trails climb behind DATASTREAM's, ECHOES plays PARADOX's back in reverse, as tape or as a loop, and the spring tank clangs under ATOMIC AGE's.
- **Built the way real plucked things sound.** Each one has its own attack (a pick, a finger, a hammer, a mallet or a breath), its brightness fades faster than its loudness as a real string's does, and harder playing is brighter.
- **Built differently from each other.** No bank's three use the same method, and the methods are spread across all 25 banks: filter snaps, FM strikes (kalimbas, mallets, bells, a toy piano), harps made of separate overtones, plucked strings struck from noise, sync and wavetable sweeps, pitch chirps, sung syllables through the VOICE filter, one-key chords, pizzicato sections, palm mutes, ring-modulated metal, an FFT brick-wall sweep, formant and crush sweeps, a wah and drives.
- **The 75:**
  - **NEON RAIN:** Wet Neon Pluck, Street Zither, Glass Rain Taps.
  - **HELLFORGE:** Rivet Gun, Hellwire Pick, Ember Pluck.
  - **STARCOURT:** Bike Spokes, Cassette Harp, Funhouse Mallet.
  - **SANDSEA:** Desert Oud, Sandglass Kanun, Heat Shimmer Pluck.
  - **DATASTREAM:** Gridline Pluck, Pixel Ping, Laser Lattice.
  - **LAST LIGHT:** Starlight Harp, Ticking Pizzicato, Orbit Kalimba.
  - **SIMULACRUM:** Code Drip, Rooftop Pick, Glyph Ring.
  - **DREAMSTATE:** Sinking Harp, Staccato Horns, Folding Guitar.
  - **NEGATIVE SPACE:** Muted Felt, Server Clicks, Prepared Strings.
  - **NIGHTDRIVE:** Chrome Pluck, Dashboard Pulse, Tail Light Bell.
  - **UNSPOKEN:** Hummed Pluck, Shell Harp, Deep Pizzicato.
  - **CYBERSHRINE:** Wire Shamisen, Lantern Pluck, Glass Ghost.
  - **STOWAWAY:** Sonar Ping, Hull Pizzicato, Condensation Drip.
  - **CHROMEFURY:** Spark Plug, Chain Snap, Exhaust Stab.
  - **ASCENSION:** Choir Pluck, Ancient Harp, Monastery Mallet.
  - **REFRACTION:** Prism Pluck, Fungal Kalimba, Bloom Formant.
  - **PSI STORM:** Chant Pluck, Neon Spoke, Psychic Ping.
  - **BLOODWAVE:** VHS Pluck, Rage Stab, Neon Ping Pong.
  - **DUSTFALL:** Snowflake Pluck, Wasteland Pick, Hologram Pluck.
  - **SUPERPOSITION:** Either Way, Probability Pluck, Observer Mallet.
  - **SEVERED:** Desk Toy Piano, Corridor Pick, Cubicle Pizzicato.
  - **SLINGBLADE:** Gilded Harp, Slingshot Wah, Iron Pick.
  - **PARADOX:** Cave Drip, Pendulum Clock, Tape Loop Pluck.
  - **MELTDOWN:** Dosimeter Ping, Rusted Wire, Control Room Mallet.
  - **ATOMIC AGE:** Tank Twang, Luau Ukulele, Rocket Ping.
- **Levels:** balanced by measurement against the banks' other presets. The most percussive (pizzicato, clicks, chord stabs) sit a few dB lower so their peaks stay safe.

## 0.69.0

**NUCLEARSPRING, and a new expansion: ATOMIC AGE.**

**NUCLEARSPRING** (a new signature effect, our own design, in the SIGNATURE slot): a vintage spring reverb tank, the drippy, twangy reverb of 1950s and 60s guitar amps and home organs.
- **DRIP:** how wet and chirpy the springs sound: from a plain echo to the "boing-drip" of surf guitar. A real spring sends the high notes through faster than the low ones; this copies that.
- **BOING:** how hard a sudden hit kicks the tank, like knocking an amp with a spring reverb in it.
- **DECAY** (0.8 to 5 seconds), **TONE** (springs are dark), **SIZE** (a small amp's short tank to a long organ tank), **WIDTH**.
- **MIX:** how much of the tank under your sound. At 0 your sound passes untouched.
- Springs don't like bass, so the lows are cut going in, as on the real thing: on a bass sound you mostly hear the tank's upper twang.
- AMP, ORGAN and SURF on its unit set the tank's size, decay and drip together. Its page shows the tank opened up, the six springs shaking as your sound runs through them, the frame flashing on a hard hit.
- MIX, DRIP and BOING can be moved by the mod matrix (FX Nuclearspring). About 3% of a core.

**ATOMIC AGE** (AA01-AA15, a new expansion): bright, cheerful 1950s atomic-age optimism, the retro-futurist, mid-century-modern side of a post-nuclear world (our own sounds; nothing from any show or game is named).
- **Leads:** Saucer Song (a B-movie sci-fi singing sine, wide and wobbly), Surf Baritone (a twangy guitar: a pick click, each note starting a hair sharp like a struck string, a little tube amp; the mod wheel is a whammy bar), Harmon Horn (a muted jazz trumpet; the mod wheel is the hand over the mute, for the wah-wah).
- **Pads:** Doo-Wop Oohs (a vocal group on "ooh", each singer with their own vibrato, sliding up into each chord), Sunday Strings (violins and cellos, each player with their own vibrato, the bow biting in), Atomic Dawn (a gleaming sunrise shimmer).
- **Basses:** Walking Upright, Pedal Organ, Tube Swing.
- **Keys:** Spinning Vibes (a vibraphone with its motor on), Cocktail Organ, Jukebox Celesta.
- **Arps:** Jingle Sparkle (an advertising-jingle glockenspiel), Punch Card Brain (a retro computer thinking out loud, a new pattern every pass), Tiki Marimba.
- **MACRO 3 is SPRING on every preset:** NUCLEARSPRING brought in, each preset with its own tank. At 0 there's no tank; at full it sits under the sound like a real amp's reverb, adding less than 1 dB.

**Also:** long effect names on the rack units (NUCLEARSPRING) now fit their title and the small screen under EDIT, instead of running into the lights or being cut off.

## 0.68.0

**LEVIATHAN, UNSPOKEN gets its centrepiece, and PR7-K runs lighter with the sound unchanged.**

**LEVIATHAN** (a new signature effect, our own design, in the SIGNATURE slot): a vast, slow, wordless voice singing far beneath what you play, like something answering from the fog. It's a new voice, not a copy of your sound.
- **Its note:** the lowest note the synth is playing, one or two octaves down (DEPTH), sliding slowly to each new note. It takes the note from the synth itself, so a chord gets one deep voice under its lowest note and nothing can fool it.
- **Its throat:** a soft buzz shaped into vowels that wander on their own between OO and EE (DRIFT). SIZE makes the throat bigger.
- **GROWL:** rougher, creaking, with clicks in its throat. **DELAY:** it answers up to 1.5 s behind you.
- **MIX:** how loud it is. Its level follows yours, so it breathes with your playing, and silence stays silent. At 0 your sound passes untouched.
- DISTANT, CALLING and RISING on its unit set how near it comes. Its page shows the voice as a vast shape in the dark, the note it's singing and its vowel.
- MIX, GROWL and DRIFT can be moved by the mod matrix (FX Leviathan). About 0.8% of a core.

**UNSPOKEN: MACRO 3 is now LEVIATHAN on all 15 presets.**
- At 0 every preset sounds exactly as before.
- Turning it up brings in each preset's voice beneath it, some one octave down, some two, each with its own vowel, roughness and delay.
- At full it adds about 0.5 to 1.5 dB. Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

**Lighter on your computer, the sound unchanged.** Five parts now do the same work with less waiting. Recordings of each, made before and after, are identical sample for sample. Measured on a held chord (share of one processor core, including the synth):
- **DOMINION:** 12.2% down to 6.5% (in Hard mode with Mid/Side, 15.7% to 11.1%).
- **LIMITER with true peak:** 7.2% to 5.6%.
- **Everything, always:** settings are now found through a quick index instead of a search, 1.28% to 0.96% for a plain chord. This also removes a rare cause of glitches when the mod matrix moved an effect knob.
- **INFERNAL:** about 15-20% lighter. **SPECTRE** at DRIFT 0 a little lighter.
- Your own computer's numbers will differ, but the proportions should hold.

## 0.67.0

**SPECTRE, and CYBERSHRINE gets its centrepiece.**

**SPECTRE** (a new signature effect, our own design, in the SIGNATURE slot): a whispered ghost following your sound. Each note leaves a shadow of itself made of breath: the shape of its tone (its vowel, its brightness) without its pitch.
- **MIX:** how loud the ghost is, under your sound (which passes unchanged).
- **TRAIL:** how far behind it follows, up to 800 ms. **LINGER:** how long it stays after the sound has gone, 0.1 to 4 seconds.
- **AIR:** hollow and whistling, or wide and breathy. **DRIFT:** how far the ghost wanders between the sides.
- **SHIFT:** the ghost's outline moved up or down to an octave: a smaller ghost or a larger one.
- At 0 your sound passes untouched, and silence stays silent. WHISPER, SHADOW and WRAITH on its unit set how strongly it haunts. Its page shows your sound's outline with its ghost as a pale veil around it.
- MIX, LINGER and SHIFT can be moved by the mod matrix (FX Spectre).
- About 3% of a core: more than most signature effects (it reads and rebuilds the sound in 24 bands on each side).

**CYBERSHRINE: MACRO 3 is now SPECTRE on all 15 presets.**
- At 0 every preset sounds exactly as before.
- Turning it up brings in each preset's ghost: the choirs a larger, lower shadow choir, the pads long drifting ghosts, the basses' ghosts lifted above them so the whisper can be heard.
- At full it adds about 0.5 to 1.5 dB: a whisper under the sound, not a second sound.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.66.0

**HAZE, and NIGHTDRIVE gets its centrepiece.**

**HAZE** (a new signature effect, our own design, in the SIGNATURE slot): streetlights passing a car at night. In time with the song, your sound sweeps past you, left to right, then back right to left on the next pass.
- **DEPTH:** how much it moves. As it passes it's nearer, brighter and louder; out at the edges it's further, darker and quieter. It slows as it turns at each edge, so nothing jumps. A whole pass stays as loud as your sound.
- **PASS:** half a bar, 1 bar, 2 bars or 4 bars a pass, following the song (its own count while stopped).
- **DOPPLER:** the pitch bends a little up as it comes and down as it goes (up to 40 cents), from its distance changing, as in the air.
- **WIDTH:** how far it leans to each side. **TONE:** how dark it gets far off.
- **WHOOSH:** a breath of wind as it goes by, only while you play, so silence stays silent.
- At 0 your sound passes untouched. CRUISE, PASSING and RUSH on its unit set how much. Its page shows a night road with streetlights and the headlights where your sound is.
- DEPTH, DOPPLER and WHOOSH can be moved by the mod matrix (FX Haze).

**NIGHTDRIVE: MACRO 3 is now HAZE on all 15 presets.**
- At 0 every preset sounds exactly as before.
- Turning it up sends the sound past you: leads and keys a pass a bar, pads every two bars, arps and Retro Stab every half bar, the basses moving less so the low end stays centred.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.65.0

**PROXIMITY, and NEGATIVE SPACE gets its centrepiece.**

**PROXIMITY** (a new signature effect, our own design, in the SIGNATURE slot): the sound of playing, heard up close. Every noise is made by the synth itself (no recordings), on the exact moment of each note, the arpeggiator's included.
- **NOISE:** the touches of playing. A felt hammer's thump as each note starts (lower and longer on low notes, louder the harder you play), a key's click and the damper settling as you let go, the sustain pedal's thud going down and the dampers' hush coming back up.
- **TONE:** the felt and clicks soft or crisp. **WIDTH:** each note's noises placed where it is on the keyboard, low notes left, high notes right.
- **ROOM:** the room's air and a mains **HUM** (off, 50 or 60 Hz), rising with the music and stopping a moment after it, so silence stays silent.
- **CLOSE:** the extra bass a microphone picks up close to an instrument (up to +6 dB).
- At 0 your sound passes untouched. DISTANT, NEAR and INSIDE on its unit set how close. Its page shows a keyboard from above, each touch lighting its key, with a microphone that lowers as CLOSE rises.
- NOISE, ROOM and CLOSE can be moved by the mod matrix (FX Proximity).

**NEGATIVE SPACE: MACRO 3 is now CLOSER on all 15 presets.**
- At 0 every preset sounds exactly as before.
- Turning it up brings you up close: the pianos' soft felt and room, the electronics' clicks and hum, a little of the close-up low end on the basses.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.64.0

**REMNANT, and DREAMSTATE gets its centrepiece.**

**REMNANT** (a new signature effect, our own design, in the SIGNATURE slot): dreams within dreams. Your sound plays exactly as you play it; beneath it, up to three layers of what you just played, each a level deeper: slower and lower than the one above, all running at once.
- Each layer is a dream of the one above it: the second hears the first, not you, so each deeper one is slower and more smeared again.
- **LAYERS:** one to three. **STEP:** how much slower and lower each layer is than the one above: an octave (half speed), a fifth or a fourth.
- **LENGTH:** how long a stretch of the past each layer replays (0.4 to 4 seconds) before renewing itself, smoothly, from the present. Nothing slides or jumps: unlike DILATION, your sound is never slowed or held back.
- **TAPER:** each deeper layer quieter. **TONE:** each deeper layer darker. **WIDTH:** the layers leaning to alternate sides. **MIX:** how loud the layers are; at 0 nothing at all is added.
- SHALLOW, DEEPER and DEEPEST on its unit set how many layers. Its page shows nested rings: your sound outside, each layer further in, turning slower.
- MIX, TONE and TAPER can be moved by the mod matrix (FX Remnant).

**DREAMSTATE: MACRO 3 is now DREAM on all 15 presets.**
- At 0 every preset sounds exactly as before.
- Turning it up brings the layers in beneath: deep stacks on the pads, keys and arps, a single layer a fourth or fifth down on the basses so the low end stays clean.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

**Also:** a test that throws random settings at the synth now allows extreme but stable loudness (it failed 0.63.0's first build without anything being wrong); no sound changed.

## 0.63.0

**DILATION, and SIMULACRUM gets its centrepiece.**

**DILATION** (a new signature effect, our own design, in the SIGNATURE slot): time slowing down. Not a haze or an echo added to your sound: the sound itself is played back slower, pitch and speed dropping together like a tape winding down, so what you play comes out stretched, lower and dragging behind real time.
- **SLOW:** how slow, down to a quarter speed (two octaves down).
- **RAMP:** how long the slide into slow motion (and back) takes, from a sudden lurch to a four-second wind-down.
- **RETURN:** how time catches up when SLOW comes back. GLIDE speeds up past real time (the pitch rises a little) until it's caught up; SNAP jumps straight back to the present.
- **REACH:** how far behind real time it can fall (1 to 8 seconds). There it fades back to the present and starts slowing again: it can't stay behind for ever.
- **TONE:** slowed tape loses its top; low, the slower it goes the darker it gets. **MIX:** the slowed sound against the sound as played.
- Your reverb and echoes slow down too. At SLOW 0 your sound passes untouched.
- DRIFT, SLOWMO and CRAWL on its unit set how slow. Its page is a clock: the dim hand keeps real time, the bright hand is what you hear, trailing behind with ghost hands as it slows.
- SLOW, TONE and MIX can be moved by the mod matrix (FX Dilation).

**SIMULACRUM: MACRO 3 is now DILATE on all 15 presets.**
- At 0 every preset sounds exactly as before.
- Turning it up slows time: the leads and pads an octave or more with slow slides, the basses only about half an octave so the low end stays usable, the arps snapping back in time.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.62.0

**BLACKHOLE, and LAST LIGHT gets its centrepiece.**

**BLACKHOLE** (a new signature effect, our own design, in the SIGNATURE slot): the last moments of your sound caught and stretched into a haze that hangs under the next notes, as if time were slowing down.
- Short slices of what you've just played are lifted out, overlapped and blurred into a steady haze, which goes on after you let go.
- **HOLD:** how long the haze hangs, from half a second to twenty. It always dies away in the end.
- **PULL:** the haze sinks in pitch a little more each time round, falling in.
- **SIZE:** how far back it reaches. **TONE:** darker or brighter. **WIDTH:** each side its own haze, or both alike. **MIX:** how much haze.
- The sound itself passes unchanged; at MIX 0 nothing at all is added.
- FAINT, DEEP and ENDLESS on its unit set how long it hangs. Its page shows the slices circling a dark disc, drawn inward as they play.
- HOLD, PULL, TONE and MIX can be moved by the mod matrix (FX Blackhole).

**LAST LIGHT: MACRO 3 is now GRAVITY on all 15 presets.**
- At 0 every preset sounds exactly as before: no haze at all.
- Turning it up pulls each preset into its own haze: long and barely sinking behind the pianos, deep wide clouds that sink further on the pads, a light dark haze on the basses so the low end stays clear.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.61.0

**LIGHTTRAIL, and DATASTREAM gets its centrepiece.**

**LIGHTTRAIL** (a new signature effect, our own design, in the SIGNATURE slot): every note leaves a glowing trail behind it, in time with your song.
- **DIVISION:** how far apart the repeats come (1/32 to a quarter note, triplets too).
- **RISE:** each repeat steps up or down in pitch: up, the trail climbs; down, it falls away; at 0 it stays on the note.
- **SPREAD:** each repeat swings to the other side, so the trail crosses the stereo field.
- **LENGTH:** from a short flick to a long streak. **TONE:** each repeat darker, or keeping its shine. **MIX:** how loud the trail is under your sound.
- The sound itself passes unchanged; at MIX 0 nothing at all is added.
- FLAT, CLIMB (a fifth a repeat) and FALL (an octave down) on its unit set the direction. Its page draws the trail as it's set.
- LENGTH, RISE, TONE and MIX can be moved by the mod matrix (FX Lighttrail).
- One limit: when RISE is on, the pitch step makes each repeat land a few milliseconds behind the beat.

**DATASTREAM: MACRO 3 is now TRAIL on all 15 presets.**
- At 0 every preset sounds exactly as before: no trail at all.
- Turning it up brings each preset's own trail in and lengthens it: Light Trail climbs a fifth every sixteenth, Bitfall Bass falls an octave, Grid Horizon rises an octave every quarter note, Digital Sky swings side to side on the note.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.60.0

**AFTERGLOW, and STARCOURT rebuilt to exaggerate the 1980s synths.**

**AFTERGLOW** (a new signature effect, our own design, in the SIGNATURE slot): the glow of an old 1980s polysynth, in the notes themselves and after them.
- **AGE:** every note gets its own slightly different tuning (up to 14 cents either way), filter brightness and envelope timing, the way an old polysynth's voices never quite matched. A chord breathes and shimmers on its own.
- **DRIFT:** each held note's tuning and brightness wander slowly, differently from every other note's, as old circuits did while they warmed up.
- **ENSEMBLE:** a lush three-voice chorus, as the era's string machines and polysynths had, spreading the sound wide.
- **TAPE:** as if the whole sound went down to a cassette: a slow pitch sway (about 10 cents), warm saturation and a softer top.
- It keeps the level: turning it up changes the character, not the volume. Off, or at 0, the sound is exactly as before.
- FRESH, WORN and RELIC on its unit set all four at once (RELIC is the exaggerated end). Its page shows eight voice cards set apart by AGE and DRIFT, the ensemble's voices circling, and the tape's sway.
- AGE, DRIFT, ENSEMBLE and TAPE can be moved by the mod matrix (FX Afterglow).

**STARCOURT, rebuilt round AFTERGLOW** (your ask: "exaggerate the 1980s glorious synths"). MACRO 3 is now GLOW on all 15: from tight and modern to a huge, glowing, wobbly old polysynth.
- **Kept:** Arcade Hero, Basement Glow, Night Drive Sub, Brass '84 and Dark Ostinato. With GLOW at 0 they sound exactly as before; turning it up brings AFTERGLOW in, along with each one's old MACRO 3 job (Dark Ostinato's extra resonance is a little gentler now, since GLOW adds level of its own).
- **New:**
  - Leads: **Mixtape Lead** (the big soaring score lead: two saws and a square, a lazy glide, vibrato blooming late), **Radio Ghost** (a thin, haunted triangle drifting out of tune).
  - Pads: **Dusk Strings** (a string machine, its pulses shimmering, through the ensemble), **Polysynth Dream** (the full-blown polysynth chord, swelling open, every voice its own).
  - Basses: **Eighth Note Pulse** (the driving eighth-note bass), **Saw Wall Bass** (a wide wall of saws holding the chords up).
  - Keys: **Lantern Keys** (a warm, glassy FM electric piano), **Neon Stabs** (bright polysynth stabs).
  - Arps: **Rising Arp** (a minor chord climbing over two octaves in sixteenths, the filter slowly opening), **Cassette Arp** (a bright arpeggio worn and wobbling on tape).
- Gone: Static Wail, Phantom Sync, Other Side, Cassette Choir, Pulse Runner, Gated Octave, VHS Piano, Lab Chimes, Gated Sequence and Midnight Run. A project that used one of them keeps its sound: the settings are saved in the project.

## 0.59.0

**INFERNAL, and HELLFORGE rebuilt as a premiere bank.**

**INFERNAL** (a new signature effect, our own design, in the SIGNATURE slot): parallel destruction, after the way the industrial-metal game scores you pointed to were described being made: plain synth sounds sent through several chains of pedals at once and mixed back together.
- **TIGHT** keeps everything under it clean (30 to 400 Hz), so the sub stays solid under the dirt.
- Everything above goes through four chains side by side, each with its own blend:
  - **FUZZ:** a hard, lopsided fuzz that buzzes rather than fizzes.
  - **CRUSH:** few bits and a lowered sample rate, a digital grind.
  - **AMP:** a guitar amp's two gain stages into a speaker cabinet (**CAB** sets dark to bright). This is what makes a synth lead sound played on a guitar. **FEEDBACK** makes held notes bloom an octave up, as a guitar feeds back.
  - **NOISE:** noise pulsed at the pitch of the notes you play, so it growls in tune and in time with the riff instead of hissing.
- **DRIVE** pushes every chain, a glue compressor holds them together, **MIX** blends the whole (at 0 the sound passes exactly as it was), **LEVEL** sets the destroyed part.
- Its page shows each chain's level, the feedback bloom and the glue compressor's work.
- DRIVE, MIX, NOISE and FEEDBACK can be moved by the mod matrix (FX Infernal).

**HELLFORGE, rebuilt round INFERNAL** (your ask: "a premiere rig for us"). MACRO 3 is DESTROY on all 15.
- **Kept:** Gut Chug, Tectonic Drop, Iron Riff and Gatling Pulse. With MACRO 3 at 0 they sound exactly as before; turning it up now also brings INFERNAL in.
- **New:**
  - Leads: **Hellfire Lead** (played like a guitar through the AMP and cabinet, feedback blooming on held notes, the pitch wheel diving an octave, the MOD WHEEL feeding back harder), **Whammy Wraith** (a squealing fuzz lead), **Plasma Scream** (a hard-synced scream through broken electronics).
  - Pads: **Screamer Choir** (voices scooping up into pitch, the vowel tearing open, rasping), **Hellfire Drone** (clean sines, noise growling in tune), **Riff Shadow** (a layer to sit under a down-tuned guitar).
  - Bass: **Sine Engine** (two pure sines, the sub clean, the upper one fuzzed and crushed, with noise growling on top).
  - Keys: **Profane Organ** (a clean cathedral organ that DESTROY drags through INFERNAL), **Anvil Stab** (hammer-hit chords).
  - Arps: **Chainsaw Pulse** (a sine kick on every beat, a buzzing saw idling between), **Berserk Run** (shredding runs over two octaves through the AMP).
- Gone: Molten Riff, Warning Siren, Signal Scream, Ash Choir, Furnace Drone, Corrupted Signal, Grinder Bass, Rust Organ, Ritual Bells, Shrapnel Grid and War Machine. A project that used one of them keeps its sound: the settings are saved in the project.

## 0.58.0

**SIROCCO, the SIGNATURE slot, and SANDSEA gets its centrepiece.**

**The SIGNATURE slot** (your design): the FX page's MOD / LO-FI tab is four units again, at full size. The fourth is the SIGNATURE slot: click the small screen under its EDIT to pick ECHOES, CRACKLE, DOWNPOUR or SIROCCO. Each keeps its own POWER, so presets that use two at once (MELTDOWN's Warning Tone and Distant Siren) are unchanged; the screen shows "+1", "+2" when others are also on. Loading a preset shows its own signature effect.

**SIROCCO** (a new signature effect, our own design): a harmony that answers every note you play, and the arps' notes, kept to a scale.
- **KEY** and **SCALE** (every scale the arp randomizer has: Phrygian dominant, double harmonic, pelog and the rest). A note outside the scale is answered in parallel.
- **INTERVAL:** a 3rd, 4th, 5th, 6th or octave, above or below, in steps of the scale (in D Phrygian dominant, D is answered by F#, E-flat by G).
- **VOICES:** up to three answers stacked in 3rds, a small choir. **LEVEL** brings them in one at a time.
- **DELAY:** the answer comes a moment after the note, like a reply. **DETUNE** and **SPREAD** make the answers wider and more human.
- The answers are played by the synth itself (the same oscillators, filter and envelopes as your note), so they sound as clean as the note. They glide with a mono lead and let go with their note. Turn LEVEL (or MACRO 3) up while holding a chord and the answers come in.
- Its page shows a keyboard: the scale marked, the notes you play in orange, the answers in blue.
- LEVEL, DETUNE and SPREAD can be moved by the mod matrix (FX Sirocco).

**SANDSEA: MACRO 3 is now SIROCCO on all 15 presets**, in D Phrygian dominant.
- At 0, every preset sounds exactly as before: no answers at all.
- Turning it up brings the answers in and spreads them wider, each preset its own way: horns joining below, a second flute a breath behind, a choir of three on Mirage, a second gong struck after the first, runs in 3rds on Sand Ripple.
- Each preset's old MACRO 3 job still comes with it, and the preset notes say so.

## 0.57.0

**DOWNPOUR, and NEON RAIN gets its centrepiece.** The first of the early expansion banks to get one sound idea running through every preset, as the newer banks have.

**DOWNPOUR** (a new effect, our own design: the sixth unit on the FX page's MOD / LO-FI tab): rain on the glass, added to your sound.
- **Patter:** a bed of tiny droplets, like rain on a window. RAIN sets how hard it falls, from nothing at all to a downpour.
- **Drops that play your notes:** now and then a big drop rings out on one of the notes you're holding (OCTAVE: one, two or three octaves up). Each starts a little flat and slides up onto its note, as a real water drop does. Hold a chord and the rain picks out its notes, never in rhythm.
- **DISTANCE** moves the rain from right on the glass (sharp, bright) to out in the street (dull, soft). **SPACE** sends some of it into the preset's own reverb. **WIDTH** spreads it, **LEVEL** sets how loud.
- **FOLLOW:** the rain falls only while you play, and stops about a second after you let go, so sounds still end in silence.
- Its page is a window: each drop a ripple where it lands, named by the note it rang on.
- RAIN, DROPS, DISTANCE and LEVEL can be moved by the mod matrix (FX Downpour).

**NEON RAIN: MACRO 3 is now STORM on all 15 presets.**
- At 0, every preset sounds exactly as before: no rain at all.
- Turning it up brings the rain, from a few drops to a downpour, coming closer as it builds, with its drops ringing on your notes.
- Each preset's old MACRO 3 job (GROWL, SCOOP, VOWEL, FAT and so on) still comes with it, and the preset notes say so.

## 0.56.0

**MELTDOWN**, a new expansion (MD01-MD15), and **CRACKLE**, the effect it's built round.

### CRACKLE (new effect)
The crackle of a radiation counter, added on top of your sound (which passes through unchanged). Like a real counter, the clicks come at random moments and never fall into a rhythm.
- **RATE:** how many clicks a second, from one every two seconds to a 2,000-a-second roar.
- **CLUSTER:** bunches them into bursts and lulls.
- **TONE:** a dull tick or a sharp snap.
- **WIDTH:** spreads each click across left and right.
- **FOLLOW:** clicks only while the sound plays, so it falls silent when you stop.
- **LEVEL:** how loud the clicks are.

It's the fifth unit on the FX page's MOD / LO-FI tab (the units there are a little smaller now so all five fit), with a counter page showing every click in the last 2.5 seconds. The mod matrix can move RATE, CLUSTER and LEVEL. Switched off it changes nothing; it uses about 0.4% of a core even at 2,000 clicks a second. Our own design.

### MELTDOWN (expansion)
Inspired by the score of a 2019 series about a nuclear disaster, made almost entirely from the sounds of a power plant: pressure drones, groaning and ringing metal, pumps breathing, a counter's crackle, a lone voice rising out of the noise. Invisible danger, dread and grief. Built from the synth (no recordings); our own sounds, nothing from the series on the plugin.

- **Leads:** Lone Voice, Warning Tone, Bowed Rim
- **Pads:** Pressure Front, Glass Partials, Mourning Choir
- **Basses:** Turbine Hum, Coolant Pump, Stressed Steel
- **Keys:** Struck Pipes, Abandoned Upright, Tolling Bell
- **Arps:** Counter Ticks, Relay Bank, Distant Siren

**MACRO 3 is DOSE** on every preset. At 0 there's just a rare, faint tick. Turn it up and the clicks thicken into a roar while the sound corrodes, each preset its own way: crushed, driven, drifting out of tune, worn like old tape, or ringing harsher.

Levels are measured, not set by ear.

## 0.55.0

**Four presets get their movement back.** After the drums moved to PR7-D, these four sat in their banks' arp slots but only held a chord. Each now plays a real arp of its own:

- **Battle Cry** (CHROMEFURY): hammers the chord you hold in sixteenths over two octaves, up and down, on driven saws. Accents land on the beat, and quick bursts of 2 to 3 repeated hits come before each bar turns.
- **Festival Bronze** (PSI STORM): a fast gamelan figure in sixteenths that leaps up an octave and back. Two strikes a bar are left out so it breathes, and each bronze strike rings over the next.
- **Ritual Choir** (CYBERSHRINE): sings the chord one voice at a time, a note a beat, climbing and falling over two octaves. Each note swells from "oo" to "ah" and keeps ringing, so the choir builds as it climbs.
- **Sacred Chant** (ASCENSION): a monks' chant in eighths, walking up the notes you hold with a repeating fifth-and-octave figure. Every syllable opens from a hum into "ah". Hold one note for a plain chant.

Levels are measured, not set by ear.

## 0.54.0

**PR7-K is now purely a synth.** The drums have moved out: PR7-D is the family's drum plugin.

### Removed
- The DRUMS tab and page: the 12-slot kit, the drum sequencer, the sample editor, kit and sequence files, and MIDI export of beats. The other tabs now share its space in the header.
- The on-screen keyboard no longer tints the kit's keys.

### Your songs and presets
- Anything saved with the drums still opens: the synth part loads as before, and the drum settings and samples are simply left out (and not saved again).

### Presets
- Bank A's three drum presets (Kit And Bass, Beat And Bass, Tight Kit) are gone. **Sung Vowels moves from A43 to A40.**
- The 18 expansion presets that played a beat keep their synth part, without the beat. Their descriptions are rewritten and their levels re-measured. Six were renamed:
  - War Drums is now **War Pulse** (SANDSEA)
  - Ritual Drums is now **Ritual Choir** (CYBERSHRINE)
  - Battle Drums is now **Battle Cry** (CHROMEFURY)
  - Sacred Drums is now **Sacred Chant** (ASCENSION)
  - Festival Drums is now **Festival Bronze** (PSI STORM)
  - Drum Machine Run is now **Offbeat Run** (BLOODWAVE)
- The others keep their names: Alarm Pulse, Bootstrap Sequence, System Breach, Machine City, Ticking Clock, Cold Corridor, Countdown, Steady Rows, Midnight Run, Night Runner, Machine Shift and Threshold.

Levels are measured, not set by ear.

## 0.53.0

**PARADOX**, a new expansion (PX01-PX15), and **ECHOES**, the effect it's built round.

### ECHOES (new effect)
Your own playing comes back from the past, in time with your song. ECHOES keeps a running recording of what you play (up to 32 seconds) and plays it back under what you're playing now, from a set distance in the song: 1 beat to 8 bars. Four modes:
- **ECHO:** the sound from that distance ago, exactly (a long, bar-synced echo). FEEDBACK gives echoes of echoes.
- **REVERSE:** each stretch comes back backwards while the next plays, so it swells into its own start.
- **TAPE:** the start of each phrase comes back at half speed, an octave down.
- **LOOP:** a stretch is caught and repeated 1 to 8 times (or forever) while you play on over it.

AGE wears each pass down (darker, a little saturated), so older echoes sound older. It's the fourth unit on the FX page's MOD / LO-FI tab, with its own page showing the recording and the part coming back. The mod matrix can move MIX, FEEDBACK and AGE. Switched off it changes nothing; it uses about 0.2% of a core. Our own design.

### PARADOX (expansion)
Inspired by the score of a German series about a small town where time runs in a loop: crushing sub drones, walls of noise, bowed strings, a choir, ticking clocks and rain, rumbling underground passages, melancholy glitchy electronica. Our own sounds; nothing from the series on the plugin.

Every preset hears its own past come back through ECHOES, each in its own way: Yesterday's Voice (answered backwards), Caught In The Loop, Slow Tape Ghost, Wall Of Static, Bowed In Reverse, Choir Of Ages, Pressure Below, Decay Pulse, Underground Rumble, Worn Upright, Music Box Memory, Chapel Organ, Second Hand, Rain On The Window and Bootstrap Sequence (with a drum beat; the kit on C2 to B2).

**MACRO 3 is ERA** on every preset, and loads in the middle: the present. Turn it left to go back in time (a worn cassette, a slow tape wobble, older, darker echoes) and right to go forward (crushed, colder, sharper, a glassy edge). The left end plays a few dB quieter, as an old tape does.

Levels are measured, not set by ear.

## 0.52.0

**A switch for the EXPR wheel's volume** (your ask). In SETTINGS, under TUNE, there's a new **EXPR WHEEL** section with a **CONTROLS VOLUME** switch.

- **On** (as before, and the default): on presets that don't use EXPRESSION, the EXPR wheel (or your keyboard's expression pedal) is a volume pedal. Left at the bottom, those presets are silent.
- **Off:** on those presets the wheel and pedal do nothing, so a pedal left at the heel (say after rocking a SLINGBLADE wah) can never silence the next preset.
- Presets that use EXPRESSION, like the SLINGBLADE wahs, follow the wheel either way.
- Like TUNE, it's your setting, not the sound's: it stays as you set it when you change presets, and it's saved with your project.

## 0.51.0

**The WAH** (your ask): a wah on every insert bus (FX > INSERTS, buses A to D), first in line, before the DRIVE, so a drive works on the swept peak like a wah into a distortion pedal.

- **Our own design**, starting from PR7-G's wah but in stereo, and fuller: the resonant peak plus some of the low end under it, so the heel sounds dark and throaty rather than thin.
- **Three modes:** PEDAL (you rock it), AUTO (it opens with how hard you play, then falls back), LFO (it sweeps by itself, free or in time with your song).
- **Three ranges:** CLASSIC (350 Hz to 2.2 kHz, the classic pedal), WIDE (220 Hz to 3.5 kHz) and LOW (90 to 900 Hz, for basses).
- **Knobs:** RESONANCE, plus SENS, SPEED and DEPTH for AUTO, RATE or a note length for the LFO, MIX and LEVEL.
- **Works with the EXPR wheel:** each bus's wah pedal can be moved by the MOD matrix. Route EXPRESSION to "FX Insert A > Wah Pedal" and the EXPR wheel, or your keyboard's expression pedal, rocks it. While EXPRESSION is routed there, it no longer changes the volume. Until you first move the wheel or pedal, it counts as all the way up, as the wheel is drawn.
- **Its page** shows the filter's curve where the wah is now (orange), and at the heel and the toe (grey), moving as you play.
- **Nothing changes in your projects:** the wah is off by default.

**New expansion: SLINGBLADE** (SB01 to SB15), your theme and name: brutal heaviness, soaring epicness and gilded opulence, in three acts. Every category has one sound from each act: the mines below, the gilded court at war, the dawn of the rebellion. MACRO 3 is **RISE** on every preset, taking each sound from held down to defiant. Our own sounds; nothing from the books on the plugin.

- **Leads:** Drillbit Scream (a hard-synced saw through the wah on EXPR into a RAT-style drive), Gilded Fanfare (regal brass with the fifth stacked), Dawnbreaker (a supersaw anthem scooping into each note, the wah on EXPR).
- **Pads:** Under The Crust (a dark drone, an FM rumble and tunnel wind), Glass Palace (a shimmering wavetable pad), Rising Tide Choir (the VOICE choir swelling from a hum to "ah").
- **Basses:** Pick And Hammer (the AUTO wah opening on every note, into an overdrive), Warship Hull (a huge drifting reese), Uprising (a pumping step-sequenced bass).
- **Keys:** Lullaby Below (a fragile FM music box), Ballroom Harpsichord, Victory Bells (bells built from a bell's partials, with a major third for triumph).
- **Arps:** Machine Shift (a heavy drum beat and clanging metal through the LFO wah), Siege Clock (a ticking pattern rolled from the minor scale), Fleet Assault (three arps locked together, the wah on EXPR).

## 0.50.0

**The front panel now matches PR7-G** (your four tweaks, with PR7-G as the reference):

- **PR7-G's pearl black.** The face was painted in a dark purple-grey of my own. It's now drawn by PR7-G's own code for the unit: the same pearl black rim and satin plate, its sheen and grain, and the red light around the edge.
- **PR7-G's logo.** "PR7-K" was typed in an ordinary italic font. The badge is now PR7-G's: PARAGON stamped over the PR7-K mark in the slanted, speed-cut letters with the red 7.
- **The wheels have the expression pedal's tread.** MOD and EXPR are now neon pink-to-orange rubber with fine ribs, as on PR7-G's pedal. They're shaded where the wheel curves away, and the ribs roll as you turn them.
- **Gradient knobs.** PR7-K had no finish setting, so it fell back to pearl white with black knobs. It's now a pearl black unit, so the big knobs have PR7-G's neon gradient. The same finish lights the FX page's power switches, small keys and knobs neon, as on PR7-G's pearl black unit.

The knobs and wheels also sit a little higher, so their values no longer touch the bottom rim.

## 0.49.0

**A new face for the SYNTH page: the PR7 front panel** (your design). Where the OSCILLATORS and FILTER panels were, PR7-K now opens on a PR7 unit's front panel, a cleaner look for playing:

- **The LCD screen** in the middle (the floor unit's screen: chrome frame, black bezel, orange glow): the preset's slot and bank (SV01 · SEVERED), its name in big letters, and its notes scrolling along the bottom; EDITED lights when you've changed the sound. Click it to open the preset browser; the ▲ ▼ keys beside it step through the presets.
- **The three macros** as big red pedal knobs under the screen, named after the preset's own macros (BRIGHT / SPACE / DREAD...).
- **Four hero knobs:** CUTOFF and RESONANCE (FILTER) on the left, ATTACK and RELEASE (AMP) on the right. Like every knob, they take MIDI learn and dropped modulation, and show their modulation rings.
- **Two wheels** at the far left: **MOD**, the mod wheel (MIDI controller 1, as your keyboard's), and **EXPR**, an expression pedal (controller 11). Drag them; double-click returns them to rest. They follow your keyboard's own wheel and pedal.
- **SHOW RACK / HIDE RACK** (under OUTPUT) swaps the front panel for the full OSCILLATORS and FILTER panels in the same space, and back. PR7-K remembers which you left it on. The envelopes, AMP, PLAY and the keyboard stay as they are.

**Expression now swells the volume.** Controller 11 (the EXPR wheel, or an expression pedal on your keyboard) sets the whole sound's volume, as on most synths, unless the preset routes EXPRESSION in its mod matrix (then it drives those routes) or EXPRESSION is sent to the mod wheel (SETTINGS). Full until any comes. Note: a DAW track or MIDI file that sends expression at 0 will now quiet the synth until it comes back up.

## 0.48.0

**SEVERED**, the twenty-first expansion: a bank of its own under EXPANSIONS (SV01 to SV15), named by you. Inspired by the score of a 2022 series about office workers whose work memories are split from their home lives: a cheerful, sterile corporate surface (muzak, chimes, retro screens, humming lights, long white corridors) over quiet dread and a melancholy piano. Our own sounds; no title, company, departments, characters, terms or music from the series.

- **MACRO 3 is DREAD on every preset**: the cheerful surface turns uneasy (a tritone or half-step clash creeps in, the sound grits up, the tape wobbles). MACRO 1 brightens, MACRO 2 is SPACE as in every expansion.
- **Each preset is built round a different part of the synth**, so no two are made alike:
  - **Leads:** Cheerful Memo (a hand-drawn wave evened out by EDGE's SYMMETRY), Number Sorter (a stepped retro-screen lead: CRUSH in RATE mode), Hallway Whistle (FORMANT's X-FADE through a band-pass on the note, long echoes).
  - **Pads:** Fluorescent Hum (harmonics flickering: the FFT editor's VSPEED / VSTRENGTH, with ECHELON's dynamic band), Wellness Room (soothing, but leaning out of shape: SKEW and PINCH moved by slow LFOs), Elevator Descent (the Organ Stack table through a rotary speaker, sinking slowly).
  - **Basses:** Quarterly Bass (the step sequencer with tied steps), Severed Sub (a clean sub, and a saw above it chopped by GLITCH's KILLSWITCH), Break Room Bass (a bark at every note from SYNC's own envelope).
  - **Keys:** Lobby Piano (the felt piano as muzak through LO-FI's AM RADIO), Incentive Marimba (a bright FM marimba), Memo Chimes (chimes whose colour changes as they ring: TRAVEL's strength curves).
  - **Arps:** Data Refinement (two arps together: CHORDS-mode stabs and picked notes between them), Sorting Pulse (ratchets and slides), Cold Corridor (reversed drum hits swelling into each beat, kit on C2 to B2, under a cold pulse).
- **Levels** were balanced by measurement, not by ear: listen and adjust to taste.

**The expansions now scroll.** The EXPANSIONS list in the preset browser is a scrolling list (your choice), so there's room for any number of banks. The buttons are back to full-size rows (with 21 banks they had shrunk to 16 px), a thin scroll bar appears when they don't all fit, and the list keeps the bank you chose in view.

## 0.47.0

**SUPERPOSITION**, the twentieth expansion: a bank of its own under EXPANSIONS (SP01 to SP15), named by you. Inspired by the score of a 2024 science-fiction series about a physicist thrown into other versions of his own life, searching for the way home: cold, cerebral and quietly dreadful, the same sound in many versions (copies drifting apart, notes never the same twice, patterns that never repeat), and under it the warm thread of home. Our own sounds; no title, characters, places, terms or music from the series.

- **MACRO 3 is SPLIT on every preset**: the sound pulled into more, and more different, versions of itself (copies further out of tune, a second voice, more unison, a wider roll). MACRO 1 brightens, MACRO 2 is SPACE as in every expansion.
- **Leads:** Other Self (a second voice arriving a moment late, nine cents apart, on the other side), Collapse Lead (hard sync rolled at random on every note: never the same twice), Lucid Line (a hand-drawn wave, clean and close).
- **Pads:** Interference (a chord flickering between two colours), Quantum Fog (breath sung through VOICE, its vowel drifting), Infinite Echo (trailing off into echoes of itself).
- **Basses:** Probability Bass (TRAVEL changing its colour beat by beat, with your song), Event Horizon (a deep FM growl; each note falls an octave when you let go), Fracture Bass (crushed and gritty).
- **Keys:** Home Piano (the warm felt piano), Many Worlds Keys (each key three copies, a little out of tune, spread wide), Lab Glass (a cold struck-glass tone).
- **Arps:** Branching Paths (a new pattern every pass), Countdown Pulse (a ticking sixteenth pulse), Threshold (a slow heartbeat on the drums, C2 to B2, under a dark throb, with your song).
- **Levels** were balanced by measurement, not by ear: listen and adjust to taste. Countdown Pulse sits a few dB quieter, so its sharp ticks stay under the peak limit.

**Fixed: clicks when the FFT editor's LP or HP moves with SLOPE turned up.** The cutoff blends two of the wave's levels; with SLOPE above 0 that pair moved one level at a time, so a sweeping cutoff jumped each time it crossed one (heard as faint clicking or zipper noise, in DUSTFALL's Searchlight for one). The pair now moves so the sound changes smoothly. With SLOPE at 0 nothing changes; with SLOPE up, a cutoff sitting still sounds very slightly different from before.

## 0.46.0

**DUSTFALL**, the nineteenth expansion: a bank of its own under EXPANSIONS (DF01 to DF15), named by you. Inspired by the score of a 2017 science-fiction film, a sequel set thirty years on: colder, bigger and more brutal, with colossal distorted brass blasts and crushing sub drones, orange dust and grey snow over empty cities, machines at work, and, in between, fragile, lonely beauty. Our own sounds; no title, characters, places, terms or music from the film.

- **MACRO 3 is WEIGHT on every preset**: more low end (a clean sub an octave down on most), more distortion or a bigger space. MACRO 1 brightens, MACRO 2 is SPACE as in every expansion.
- **Leads:** Hologram Voice (sung by the VOICE filter, a glassy "ee" opening to "ah", flickering faintly), Warning Blast (an enormous distorted brass blare lurching up into each note), Memory Thread (a fragile sine wavering like an old recording, long echoes).
- **Pads:** Orange Haze (the Analog Morph table drifting, worn by cassette dust), Grey Snowfall (a thin, glassy wave from the FFT editor with bright noise flakes falling through it), Monolith (a vast low distorted drone: play it low).
- **Basses:** Sub Collapse (sags in pitch after each hit), Engine Throb (throbs like an idling machine, slower low and faster high), Iron Wall (a fuzzed wall through BANSHEE and a hard shaper).
- **Keys:** Ghost Keys (a glassy FM electric piano, half there), Distant Piano (NEGATIVE SPACE's soft felt piano, darkened as if from far away), Cold Bells (a struck metal bar's own overtones: it rings, not sings).
- **Arps:** Data Pulse (cold, precise sixteenths), Searchlight (slow swells with a sweep passing over them), Machine City (heavy low industrial drums on C2 to B2 under a pulsing low synth, with your song).
- **Levels** were balanced by measurement, not by ear: listen and adjust to taste.

## 0.45.0

**MIMIC, part 2: the MATCH and REFINE.** MIMIC now plays what it made and compares it with your recording, then improves it on its own.

- **MATCH:** when you MAKE THIS SOUND, MIMIC plays the made sound in the background (on a private copy of the synth, so what you're playing isn't touched), the note it was recorded at, held as long, and compares it with the recording: the **tone** (the spectrum, moment by moment, as a shape) and the **loudness** over time, each as how many dB apart on average. The MATCH percentage sums them up (1 dB apart is 90%, 3 dB 74%, 6 dB 55%: our own scale). The volume is matched for you (the made sound's LEVEL is set so it's as loud as the recording), so PLAY ORIGINAL and PLAY RESULT compare fairly.
- **The picture** draws the made sound's loudness (dashed, white) over the recording's, so you can see where they part.
- **REFINE:** nudges, one at a time, what MIMIC had to estimate (the attack, decay, sustain and release and the shapes of their falls, the noise's level, unison's detune, vibrato's depth, how fast the tone moves), each up and down, keeping a nudge only if the match improves; three passes, finer each time (about 30 to 50 plays, a few seconds). The refined sound is put in place (one undo takes you back to the first one), the match shown before and after.
- **Honest limits:** REFINE improves the sound, not necessarily each setting: some settings can trade off against each other (a slightly lower sustain making up for a different decay shape). The match is our own measure, not your ears: trust what you hear over the number. Tested on sounds PR7-K made with known settings: the match rose (82% to 87% on a straight-line envelope MIMIC first guessed as natural curves), the attack and release came nearer the truth, and the volume matched within 1.5 dB.

## 0.44.0

**MIMIC**: make a sound from a recording of one (your ask and name, like the "preset cloners" for other synths). On the PRESETS page: **MIMIC A SOUND...** in the right column. Load a recording of one note (or drop it on the panel) and MIMIC listens to it, then builds a sound for PR7-K from what it heard. Our own design: it measures, nothing is learned from other people's presets.

- **What it takes from the recording:**
  - **its tone**: its own waves, cycle by cycle, as a wavetable (up to 64 frames from the start of the note to where it settles), walked by TRAVEL as the note plays, so a sound that brightens, darkens or changes as it goes does the same.
  - **its loudness**: attack, decay, sustain and release fitted to how its level moves (held sounds and dying ones, like plucks and bells).
  - **its movement**: vibrato (how fast, how deep, how late it starts), a swoop into the note (the PITCH envelope), unison (copies a little out of tune: heard from how its harmonics beat), noise or breath (oscillator 2), and stereo width.
- **The panel** shows the recording's loudness with where the note starts, settles and is let go, the stretch its tone is taken from, its pitch, and what was found (the note to play it at, the envelope times, vibrato, swoop, unison, noise). Toggles choose what to take (TONE, LOUDNESS, VIBRATO, SWOOP, UNISON, NOISE; what wasn't found is greyed). **MAKE THIS SOUND** puts it in place as a new sound (one undo takes it back; save it like any other). **PLAY ORIGINAL** and **PLAY RESULT** let you compare (the result plays the note it was recorded at, held as long).
- **Best on** one note, held, fairly dry: leads, basses, pads, plucks, keys. Chords, drums and whole mixes have no single pitch to follow (it says so). Reverb and echoes are taken as part of the sound. Play the result near the note it was recorded at: far from it, its tone moves with the keys.
- **Honest limits:** it's close, not a copy (our oscillators and envelopes are our own), and some figures are estimates (how unison's beating maps to detune, how loud the noise should be). Checked by measurement on sounds made with known settings (pitch within 3 cents, tone within 1.5 dB harmonic by harmonic, sustain, release, vibrato, swoop, unison, noise); not by ear here. **MIMIC's second part** will play the result back, score how close it is, and refine it automatically.

## 0.43.0

**BLOODWAVE**, the eighteenth expansion: a bank of its own under EXPANSIONS (BW01 to BW15), named by you. Inspired by the soundtrack of a 2012 top-down action game set in a neon-soaked 1989 city: the dark, dirty side of the '80s, with driving distorted synths at club tempos, basses pumping under a drum machine, hazy, feverish detuned loops, worn tape and bit-crushed grit. Our own sounds; no title, characters, masks, the city, artists or music from the game.

- **MACRO 3 is RAGE on every preset**: more drive, crush or wobble.
- Leads: **Neon Blade** (a bit-crushed square through a screaming drive), **Fever Lead** (warbles like a stretched tape), **Siren Scream** (a distorted saw that dives an octave every time you let go of a note).
- Pads: **Pink Haze** (a very wide, detuned haze on worn tape), **Night Static** (a chord heard down a crackling phone line), **Comedown** (a dark drone that sags flat and closes over eight seconds).
- Basses: **Pump Bass** (ducks on every beat, the club's breathing: hold the notes), **Darkgrind Bass** (filthy and distorted, the filter chewing in sixteenths with your song), **Sub Thump** (a sine that drops into every hit, like a drum-machine bass).
- Keys: **Woozy Keys** (an electric piano whose pitch swims), **VHS Bells** (glassy bells off a worn tape), **Club Stabs** (one key plays a whole minor-seventh chord).
- Arps: **Rampage Arp** (fast and driven, the odd glitch stutter), **Hypno Loop** (two triangles pulled out of tune, spinning echoes), **Drum Machine Run** (four-on-the-floor kick, claps, hats and an offbeat bass: play above C3, the kit is on C2 to B2).
- Levels balanced by measurement against the other expansions (Club Stabs set so a three-key chord, twelve notes, doesn't clip). Made without listening here, so your ears decide.

## 0.42.0

**PSI STORM**, the seventeenth expansion: a bank of its own under EXPANSIONS (PS01 to PS15), named by you. Inspired by the score of a 1988 animated cyberpunk film about a biker gang and a boy whose psychic power breaks loose: shimmering bronze gamelan and deep bamboo, hypnotic group chant and slow monks' chant, a neon city at night, light trails, and power swelling out of control. Our own sounds; no title, characters, the city, the band, terms or music from the film.

- **MACRO 3 is POWER on every preset**: more drive, clang, swell or a sharper voice: the energy breaking loose.
- Leads: **Chant Leader** (a man's voice calling out, its vowel stepping through syllables in time with your song), **Tail Light Streak** (drops into every note from an octave up, fast echoes trailing behind), **Psychic Scream** (grows the longer you hold it: the pitch climbs a whole step, it tears and distorts, then cracks at the top).
- Pads: **Requiem Chant** (low monks chanting in parallel fifths), **Ruined City** (cold, shifting metal with wind through it), **Power Surge** (swells over six seconds into a bright, unstable roar).
- Basses: **Bamboo Bass** (hollow struck tubes in beating pairs), **Night Ride** (a chase bass jumping octaves in sixteenths with your song: hold a note), **Mutant Flesh** (a bloated, uneven wobble).
- Keys: **Bronze Gamelan** (each note on two instruments tuned slightly apart, so they shimmer, as gamelan pairs do), **Temple Gong** (blooms after the strike and sags in pitch: play low), **Bamboo Marimba** (woody and bright).
- Arps: **Interlock** (two bronze parts filling each other's gaps in the pelog scale: hold just the root key), **Chant Rhythm** (barked shouts in a 3-3-2 rhythm), **Festival Drums** (big low drums with rolls under the bronze: play above C3, the kit is on C2 to B2).
- **New scale for the arp's RANDOMIZER: Pelog**, the gamelan's own five notes (its common form, to the nearest semitones). Added at the end of the list, so no existing preset changes.
- **The preset browser fits more expansions**: with 17, PSI STORM's button was cut off at the bottom; the rows now pack tighter when space runs short (about 21 fit).
- Levels balanced by measurement against the other expansions. The gamelan, gong and bamboo are synthesized, not recorded instruments. Made without listening here, so your ears decide.

## 0.41.0

**REFRACTION**, the sixteenth expansion: a bank of its own under EXPANSIONS (RF01 to RF15), named by you. Inspired by the score of a 2018 science-fiction film about an expedition into a zone where everything is refracted and copied: a quiet fingerpicked string, light bending into colours, sounds that mutate and double as you hold them, and a vast, wailing alien swell. Otherworldly, as you asked. Our own sounds; no title, characters, places, terms or music from the film.

- **MACRO 3 is MUTATE on every preset**: it pushes each sound from lovely to wrong in its own way (pitch pulled into microtones, a bent wave, a stranger voice, more crunch, more twinkles).
- **Each preset is built round a different part of the synth**, so the leads and pads don't sound like the other banks'.
- Leads: **Refraction** (one note splitting like light as you hold it: a fifth fading in on the left and an octave on the right, each sliding into tune from a little off), **Mirror Voice** (a double that copies you a moment late, sliding up from a half step under, sung as an inhuman "ee" by the VOICE filter), **Hollow Wail** (the vast alien swell: a saw whose SYNC opens as the note grows, scooping into every note and gliding slowly between them, through a drive).
- Pads: **Prism Veil** (glass from the FFT editor, swinging slowly between two versions of itself so its overtones rise and fall), **Overgrowth** (a wavetable that keeps turning into something else over about twelve seconds, starting somewhere different on every note), **Spore Drift** (whispered noise drifting through vowels, high tones twinkling on and off at random).
- Basses: **Mutation** (each note starts plain and turns strange over three seconds), **Root Rot** (a sub with a damp, off-pitch growl breathing in a hand-drawn, irregular shape), **Cell Division** (a pulse in eighths with your song that splits off an octave copy on every beat: hold a note).
- Keys: **Folk Pluck** (a quiet fingerpicked string: guitar-like, not a sampled guitar), **Bloom Keys** (bells that open up after you strike them, into a reverse reverb that swells behind each note), **Crystal Trees** (brittle, grainy chimes, a little out of tune with each other).
- Arps: **Doubling** (two arps mirroring each other, one climbing, one falling, a slow flanger through both), **Bioluminescence** (random blips in a dreamy whole-tone scale, each chirping down into its pitch, a new pattern every pass), **Pulse Garden** (a slow pulse that breathes a vowel on every note, with the odd flutter).
- Levels balanced by measurement against the other expansions. Made without listening here, so your ears decide.

## 0.40.0

**ASCENSION**, the fifteenth expansion: a bank of its own under EXPANSIONS (AS01 to AS15), named by you. Inspired by the score of a 2001 science-fiction game about an ancient ring-shaped world: a monks' chant growing into a vast, epic choir, heroic strings and brass, big drums, mystery and awe. Our own sounds; no title, characters, factions, places, terms or music from the game.

- **Built on the new VOICE filter** (0.39.0) for choirs that sound human: buzzy sources sung into vowels whose resonances stay fixed whatever note is sung, each section's voices with their own vibrato drifting against each other, every chord opening from a hummed "oo" into the vowel, a breath of air through it. In **Grand Choir** and **Choir Stabs** the singer's size follows the keys: low notes sung by basses, high notes by sopranos, so a wide chord sounds like a four-part choir.
- Leads: **Monk Solo** (a single low chanting voice), **Soprano Call** (a soaring soprano with an operatic vibrato), **Hero Theme** (brass and strings together, a horn's body from the VOICE filter).
- Pads: **Monk Chant** (low voices in slow unison), **Grand Choir** (the full four-part choir), **Angel Choir** (airy, breathy sopranos).
- Basses: **Low Chant** (a dark "oo" voice over a clean sub), **Battle Strings** (a driving sixteenth-note ostinato with your song: hold a note), **Deep Brass** (a low swell: press into the keys to push it).
- Keys: **Choir Stabs** (short "ah!" shouts), **Ancient Bells** (built from a real church bell's partials, each fading at its own pace), **Lament Piano** (a sad piano far back in a hall).
- Arps: **String Charge** (a racing string ostinato), **Sacred Drums** (huge slow drums under a chanting choir: play above C3, the kit is on C2 to B2), **Signal Pulse** (a pulsing electronic arp).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character (mostly VOWEL on the choirs, so they can "speak"; POWER, BITE, BLARE, AIR, HUM, ECHO, GLOW on the others). Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions (Choir Stabs, Ancient Bells and Sacred Drums by their peaks). Synthesis, not a recorded choir: made without listening here, so your ears decide.

## 0.39.0

**The VOICE filter**, for choirs and voices that sound human (your ask, before the ASCENSION expansion). A new tab, **VOICE**, beside FILTER and SHP 1-4.

- **Why it was needed:** a real voice gets its vowel from resonances of the throat and mouth ("formants") that stay at the same frequencies whatever note is sung. Our choirs so far came from the Vowels wavetable, whose vowels move with the note: thin and chipmunky up high, muddy down low. That's the main thing that made them sound synthetic.
- **What it does:** five resonances at a vowel's formants, fixed in frequency, shape whatever goes in (feed it something buzzy: a saw or a narrow pulse) into a sung vowel. **VOWEL** moves smoothly through OO, OH, AH, EH and EE; **SIZE** goes from a bass singer's voice through tenor and alto to a soprano's; **SHARP** makes the vowel softer and breathier or sharper and more nasal; **MIX** blends it with the sound going in. The oscillators ticked on the page go through it (all of them, unless you untick some). It comes after the FILTER, before the effects, so the reverb and echoes hear the sung vowel too.
- **Made to sound even:** narrow formants make some notes jump out (when a harmonic lands right on one, up to 10 dB louder) and others drop away; as a sampled choir's notes are levelled, so is each note here, within a few dB. And as sopranos open a vowel on high notes (singers call it vowel modification), the first formant moves up when a note goes above it, so high notes on OO and OH don't vanish.
- **Playable:** VOWEL, SIZE, SHARP and MIX are in the mod matrix: route the mod wheel or a macro to VOWEL and it speaks.
- The formant data (each vowel's frequencies, levels and widths for a bass and a soprano) is the widely published table from sound-synthesis textbooks; the blending, levelling and vowel modification are our own. Synthesis, not a recorded choir: made without listening here, so your ears decide.
- New starting preset **A43 Sung Vowels**: a small choir singing AH, the MOD WHEEL moving it towards EE.
- About half a percent of one core more for a four-note unison chord.

## 0.38.0

**CHROMEFURY**, the fourteenth expansion: a bank of its own under EXPANSIONS (CF01 to CF15), named by you. Inspired by the score of a 2015 post-apocalyptic chase film: relentless war drums, sawing string ostinatos, guitar-like screaming leads over growling low synths, engines, speed, dust and fire. Our own sounds; no title, characters, vehicles, places, phrases or music from the film.

- **Lead-heavy, as you asked: 6 leads** (and 3 pads, 3 basses, 1 keys, 2 arps), heavier than HELLFORGE's. Distortion is stacked like a guitar rig: in series (a gritty wave, a shaper before the filter and another after it, an insert drive) and in parallel (two layers through two different drive models on two buses, like two amps on one guitar), with a power chord inside each note and a clean sub kept out of the distortion so the low end stays solid. Every lead dives an octave on the pitch bend.
- Leads: **Highway Scream** (a screaming, guitar-like solo lead: RABID and BANSHEE in parallel), **Chrome Howl** (a sync howl through two shapers and COSMONAUT's fuzz), **Fury Saw** (the thickest lead in the plugin: twelve saws over two octaves through CHIMERA and SKYLINE; plays chords too), **Nitro Wail** (a hard FM scream, wave-folded into RABID), **Iron Throat** (a distorted lead that talks: the MOD WHEEL moves the vowel like a talk box), **Thunder Octave** (an octave-fuzz snarl through COSMONAUT).
- Pads: **Sand Storm** (a distorted, wind-blown pad), **Burning Horizon** (a heavy pad rising for four seconds), **Dust Choir** (a driven choir).
- Basses: **Engine Growl** (the MOD WHEEL revs it), **Diesel Sub** (a clean sub with a distorted growl on top), **Piston Drive** (pumping eighths with your song: hold a note).
- Keys: **Rust Stabs** (big driven chord stabs).
- Arps: **Battle Drums** (pounding low toms under a driven chord: play above C3, the kit is on C2 to B2), **Pursuit** (a sawing string ostinato with a Phrygian bite).
- Macros: 1 BRIGHT, **2 SPACE** and **3 FURY** (more gain) on every preset. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions (Battle Drums by its peaks); made without listening here, so your ears decide.

## 0.37.0

**STOWAWAY**, the thirteenth expansion: a bank of its own under EXPANSIONS (SW01 to SW15), named by you. Inspired by the score and sound of a 1979 science-fiction horror film about something hiding aboard a ship in deep space, leaning into suspense and tension as you asked: half-step clashes, pitches that creep and sag, uneven swells, and dread that never resolves. Our own sounds; no title, characters, ship, creature, company or music from the film.

- **Leads and pads built differently**, as you asked: none is the mono glide-and-vibrato lead or the unison / choir pad the earlier banks lean on. Each is built round a part of the synth no expansion had used: a hand-drawn wave, the FFT editor, drawn LFO shapes and envelopes, band-pass and notch filters, ring-style AM.
- Leads: **Echo Flute** (a breathy drawn-wave flute, played straight, into long dark repeating echoes), **Bone Horn** (a primitive rasping horn: a saw cut to its odd harmonics in the FFT editor, roughened by ring-style AM), **Cold Whistle** (a thin whistle through a narrow ringing band-pass, sagging a quarter-tone flat as you hold it).
- Pads: **Hull Hum** (a ship's room tone: a notch filter wandering through a low buzz, vents breathing above), **Cluster Strings** (a half step inside every chord, swelling unevenly: the MOD WHEEL adds a tritone), **Harmonic Shiver** (only the high, glassy partials, trembling).
- Basses: **Dread Brass** (a low half-step cluster that blasts, falls back and swells into a bigger blast), **Pressure Drone** (a sub that creeps up a semitone over twenty seconds of holding), **Steam Bass** (a bent square bass with a hiss of steam on every note).
- Keys: **Bowed Metal** (a metal ring that flares, falls back, then swells as if bowed), **Data Chatter** (crushed computer blips, each at a random pitch), **Dread Piano** (a muffled piano with a buzzing rattle in its strings).
- Arps: **Proximity Ping** (hold one note: the pings come faster and faster), **Vent Crawl** (random chromatic scratching in the walls), **Alarm Pulse** (a whooping tritone alarm over a ticking beat from the drum sequencer: play above C3, the kit is on C2 to B2).
- Macros: 1 BRIGHT, **2 SPACE** and **3 TENSION** on every preset: a clashing half step or tritone, a deeper creep or sag, or a rougher sound. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions (Vent Crawl, Dread Piano, Harmonic Shiver, Data Chatter and Alarm Pulse by their peaks); made without listening here, so your ears decide.

## 0.36.0

**CYBERSHRINE**, the twelfth expansion: a bank of its own under EXPANSIONS (CS01 to CS15), named by you. Inspired by the score of a 1995 animated cyberpunk film about a mind that may be a ghost in a machine: an ancient chorus of women's voices in close, clashing harmony, ornamented like a folk ritual, huge slow drums and deep temple bells, and a cold, rainy, reverberant machine world. Our own sounds; no title, characters, places, terms or music from the film.

- Leads: **Folk Voice** (a keening "ah" voice flicking up into every note from just below, like a folk singer's ornament: the MOD WHEEL adds vibrato), **Wire Song** (a glassy synced digital lead), **Half There** (a lead that drifts in and out of hearing).
- Pads: **Ancient Chorus** (the centrepiece: a choir with a fifth above each note and a second choir a whole step up rubbing against it), **Rain City** (a dark, wet pad with rain falling through it), **Deep Dive** (a pad that sinks from bright to dark over ten seconds of each chord: the MOD WHEEL brings it back up).
- Basses: **Temple Drum** (a huge drum you play as a bass, dropping an octave into each note), **Cold Current** (a dark bass pulsing in sixteenths with your song: hold a note), **Machine Heart** (a slow, low heartbeat with your song).
- Keys: **Temple Bell** (deep bells that beat and shimmer for eight seconds), **Silk Strings** (zither-like plucks, each pressed up a semitone just after it sounds), **Glass Net** (cold digital keys).
- Arps: **Ritual Drums** (slow, booming low drums and a deep bell each bar from the drum sequencer, with your chord above C3 sung by a choir; the kit is on C2 to B2), **Signal Ghost** (random glassy blips with long echoes, a new pattern every pass), **Dive Sequence** (a rising, watery arpeggio).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: ORNAMENT, SYNC, SHIMMER, CLASH, RAIN, DEPTH, BOOM, PULSE, GROWL, BEAT, BEND, BITS, VOWEL, ECHO. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions (Silk Strings and Ritual Drums by their peaks); made without listening here, so your ears decide.

## 0.35.0

**UNSPOKEN**, the eleventh expansion: a bank of its own under EXPANSIONS (UN01 to UN15), named by you. Inspired by the score of a 2016 film about first contact and a language that changes how you see time: human voices breathing, murmuring and stuttering in eerie layers, vast swelling drones, circular phrases that run forwards and back, cold fog, quiet awe and grief. Our own sounds; no title, characters, terms or music from the film.

- Leads: **Glass Voice** (a clear, wordless "eh" voice drifting on its own, with a slow glide: the MOD WHEEL adds vibrato), **Distant Call** (a long call like a whale's, bending up into every note and sliding between them: the MOD WHEEL adds a growl), **Signal Tone** (a pure tone that won't quite hold still, with a slow tremolo: the MOD WHEEL deepens it).
- Pads: **Breathing Choir** (a vowel choir rocking between "oo" and "oh", breath swelling through it), **Circle Drone** (a drone whose colour keeps turning while it circles the room), **Low Mist** (a cold fog through a backwards reverb, so each chord seems to arrive before it's played).
- Basses: **Vast Hull** (a low ring like a struck metal hull), **Tidal Swell** (strings and brass rising and sinking every two bars: press into the keys to push it), **Deep Murmur** (a sub with a dark "oo" voice on top).
- Keys: **Ink Bells** (a bell strike with a soft tone blooming in after it), **Memory Loop** (NEGATIVE SPACE's felt piano, every note answered backwards), **Fog Glass** (cold, glassy keys in a cathedral).
- Arps: **Stutter Choir** (vowel syllables broken into bursts of two, three and four: hold a chord), **Circular Time** (a pattern that reads the same forwards and backwards), **Breath Pulse** (voices and breath cut into a rhythm with your song).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: VOWEL, SCOOP, WOBBLE, BREATH, MOTION, FOG, METAL, BRASS, MOUTH, BLOOM, ECHO, SHINE, GLOW. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions (Stutter Choir and Breath Pulse by their peaks); made without listening here, so your ears decide.

## 0.34.0

**NIGHTDRIVE**, the tenth expansion: a bank of its own under EXPANSIONS (ND01 to ND15), named by you. Inspired by the score and soundtrack of a 2011 neo-noir film about a getaway driver: late-night retro synthwave, turned all the way up as you asked, with chorus on everything, big reverbs and long echoes. Our own sounds; no title, characters, songs or artists.

- Leads: **Night Cruise** (a smooth, singing lead with a slow glide), **Chrome Whistle** (a glassy, whistling square: the MOD WHEEL deepens the vibrato), **Romance Sync** (a soaring sync lead for big hooks: the MOD WHEEL pushes the sync).
- Pads: **Neon Haze** (a lush polysynth through two choruses), **Midnight Strings** (dreamy string-machine strings: press into the keys after playing to swell), **Afterglow** (a slow, warm swell with a gently gated shimmer).
- Basses: **Octave Drive** (the classic synthwave octave bass in sixteenths with your song: hold a note), **Velvet Bass** (round and warm), **Rubber Pulse** (bouncy, with a resonant snap).
- Keys: **Glass Tine** (the '80s digital electric piano: a glassy FM tine over a soft body), **Retro Stab** (a big, chorused chord stab), **Cassette Keys** (soft keys from an old tape).
- Arps: **Highway Lights** (sixteenths streaming up three octaves with dotted echoes), **Night Runner** (a drum-machine beat under a driving saw arpeggio: hold notes above C3, the kit is on C2 to B2), **Heartline** (a slow, emotional arpeggio with ping-pong echoes).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: VIBRATO, OCTAVE, SOAR, LUSH, ENSEMBLE, GATE, SNAP, WARMTH, BOUNCE, BARK, PUNCH, WOBBLE, SPARKLE, ECHO. Each preset's notes say what they do.
- Every factory and expansion preset now has a name of its own (a test checks it): the first draft of Night Runner shared STARCOURT's Pulse Runner name.
- Levels balanced by measurement against the other expansions (Night Runner by its drum peaks); made without listening here, so your ears decide.

## 0.33.0

**NEGATIVE SPACE**, the ninth expansion: a bank of its own under EXPANSIONS (NS01 to NS15), named by you. Inspired by the modern dark-ambient film and TV scores of the 2010s: a fragile, intimate piano close up over cold, rumbling electronics, hypnotic analog pulses, glitchy broken textures and buzzing grit. Cold, tense, quietly melancholy. Our own sounds; no titles, composers, products or music.

- Keys, three pianos: **Soft Felt Piano** (the centrepiece: a soft, intimate felt piano heard up close; each note built harmonic by harmonic, the higher ones fading first as a real string's do, two strings a hair apart, the soft thump of felt, brighter and louder the harder you play, ringing on with the sustain pedal; the MOD WHEEL adds the keys' mechanical noise), **Broken Upright** (the same piano worn and out of tune, warbling like old tape, a distorted drone rising under each note), **Ghost Piano** (the same piano dissolving through a backwards reverb, a shimmer rising above it).
- Leads: **Static Lead** (a buzzing, lonely lead), **Hollow Signal** (a thin, filtered line: the MOD WHEEL sweeps it), **Glass Tone** (a pure, cold tone).
- Pads: **Low Hum** (a distorted drone rumbling under everything), **Cold Room** (a sterile, airy ambience), **Broken Signal** (a pad that keeps dropping out, in time with your song).
- Basses: **Grit Rumble** (a distorted, rumbling low end), **Pulse Bass** (a hypnotic sequenced bass in sixteenths with your song: hold a note), **Sub Throb** (a deep sub pulsing in half notes).
- Arps: **Hypnotic Motion** (a driving analog pulse building over four bars), **Glitch Pulse** (a chopped, stuttering pattern), **Steady Rows** (a metronomic beat from the drum sequencer under a rowing figure: hold notes above C3, the kit is on C2 to B2).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: BUZZ, RESONANCE, FIFTH, GRIT, AIR, DROPOUT, SNAP, BODY, FELT, DRONE, SHIMMER, CRUSH, DRIVE. Each preset's notes say what they do.
- The pianos are made by synthesis, not recorded: an impression of a soft felted upright, not a copy of any instrument; checked by measurement from soft to hard across six octaves.
- **The preset browser:** banks A to E now sit on one row, and the expansion buttons shrink a little when there are many, so every expansion fits (the ninth had run off the bottom).
- Levels balanced by measurement against the other expansions; made without listening here, so your ears decide.

## 0.32.0

**DREAMSTATE**, the eighth expansion: a bank of its own under EXPANSIONS (DR01 to DR15), named by you. Inspired by the score of a 2010 film about dreams within dreams: a huge low brass blast, time slowed to a crawl and running at different speeds at once, relentless string ostinatos over heavy minor chords, a twangy reverb-soaked guitar, sparse piano and ticking clocks. Our own sounds; no title, characters, places, terms or music from the film.

- Leads: **Twang Guitar** (a twangy baritone-guitar-like pluck with a slow tremolo), **Fading Horn** (a soft, noble horn: press into the keys after playing for more brass), **Weightless** (a floating, breathy, hollow-voiced lead on a slow glide).
- Pads: **Folding City** (the MOD WHEEL folds the tone and pulls the upper layer down an octave), **Time Dilation** (chords swelling in backwards and sinking as they hold), **Heavy Chords** (dark, massive brass and strings).
- Basses: **Colossus Blast** (the huge, low brass blast: play one low note, C1 to C2, and let it ring; the MOD WHEEL adds grit), **Undertow** (a deep sub swelling up from nothing), **Ostinato Bass** (a driving low string bass in sixteenths with your song: hold a note).
- Keys: **Echo Piano** (LAST LIGHT's felt piano, darker, with long echoes), **Slowed Chorale** (keys that sag and warble like a tape slowing down), **Glass Memory** (cold, glassy bells).
- Arps: **Ostinato Strings** (relentless string sixteenths: push the MOD WHEEL to build), **Layers Deep** (three arpeggiators on one chord at three speeds at once), **Countdown** (a ticking clock from the drum sequencer under a pulsing figure: hold notes above C3, the kit is on C2 to B2).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: TWANG, BRASS, VOICE, FOLD, DRAG, WEIGHT, SAG, SURGE, BITE, FELT, WARBLE, SHIMMER, DEPTH, TENSION. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions; made without listening here, so your ears decide.

## 0.31.0

**SIMULACRUM**, the seventh expansion: a bank of its own under EXPANSIONS (SM01 to SM15), named by you. Inspired by the score and soundtrack of a 1999 science-fiction film about a simulated world: a dark, atonal orchestra with brass in clashing keys, late-'90s industrial and big-beat basses and breaks, fast trance arpeggios, falling digital rain and time slowing down. Our own sounds; no title, characters, places, phrases or music from the film.

- Leads: **Rooftop Chase** (a screaming hard-synced lead through drive; the MOD WHEEL pushes the sync), **Phantom Line** (a cold, hollow lead with long echoes), **Slow Time** (every note sags as it holds, smeared through a backwards reverb; the MOD WHEEL makes it sag further).
- Pads: **Green Rain** (a tone falling over and over like digital rain, with random sparkles), **Brass Cluster** (a dark brass swell in two keys at once), **Endless Field** (a cold drone pumping slowly with your song).
- Basses: **Industrial Pulse** (a distorted bass chugging in sixteenths with your song: hold a note), **Breakbeat Bass** (a growling bass wobbling in eighths; the MOD WHEEL opens it up), **Mainframe Sub** (a deep sub that stutters like a failing machine).
- Keys: **Terminal** (cold digital chimes), **Glass Code** (brittle bit-crushed keys), **Warped Keys** (keys that melt out of shape on the MOD WHEEL).
- Arps: **System Breach** (a big-beat breakbeat from the drum sequencer under a driven bass riff: hold notes above C3, the kit is on C2 to B2), **Rain Cascade** (fast falling runs in the dark Phrygian scale: hold one key), **Firefight** (a relentless trance arpeggio building over four bars).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: SCREAM, ECHO, SAG, GLITTER, CLASH, PUMP, DESTROY, GROWL, MALFUNCTION, RATIO, CRUSH, WARP, BITE. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions (System Breach by its drums' peaks); made without listening here, so your ears decide.

## 0.30.0

**LAST LIGHT**, the sixth expansion: a bank of its own under EXPANSIONS (LL01 to LL15), named by you. Inspired by the score of a film about space, time and leaving the people you love: sad, longing and melancholy, built round a soft, cinematic felt piano, with an enormous church organ, aching strings, a ticking clock and vast cold spaces. Our own sounds; no title, characters, places or music from the film.

- Keys: **Felt Memory** (the felt piano: a dark, rounded tone, the bright strike of the hammer dying away, the soft thump of felt on each note, brighter and louder the harder you play, ringing on with the sustain pedal; the MOD WHEEL adds the keys' mechanical noise), **Distant Felt** (the felt piano far away and long ago, on worn cassette in a vast hall), **Music Box Elegy** (a fragile music box: play it high).
- Leads: **Lonely Signal** (a pure, lonely lead with a slow glide and a late vibrato), **Cello Drift** (a slow, bowed cello-like lead: press into the keys after playing to bow harder), **Wordless Elegy** (a soft wordless voice).
- Pads: **Cathedral Organ** (an enormous pipe organ: the MOD WHEEL is its swell), **Horizon Strings** (slow, aching string swells: press into the keys to swell louder), **Fading Light** (a dark, breathing pad drifting slowly).
- Basses: **Organ Pedal** (deep organ pedal notes), **Gravity Well** (a sub rising slowly out of nothing), **Heartbeat** (a soft, low pulse: play two notes close together).
- Arps: **Ticking Clock** (a clock ticking from the drum sequencer under a quiet felt-piano figure: hold notes above C3, the kit is on C2 to B2), **Docking** (an organ figure climbing in sixteenths, building over four bars), **Tesseract** (a slow felt-piano arpeggio through a backwards reverb).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: VIBRATO, BOW, VOWEL, STOPS, SWELL, DRIFT, RANKS, WARMTH, THUMP, FELT, WEAR, TINE. Each preset's notes say what they do.
- The felt piano is made by synthesis, not recorded: an impression of a felt piano, not a copy of one. Checked by measurement from soft to hard across six octaves; your ears decide.
- **0.29.0 was never published:** its Linux build passed every check, then crashed while closing (it didn't happen again in six runs here), so nothing went out. DATASTREAM was already inside 0.28.0; its notes are under 0.29.0 below, and everything in it is in this version.
- Levels balanced by measurement against the other expansions; made without listening here, so your ears decide.

## 0.29.0 (not published: see 0.30.0)

**DATASTREAM**, the fifth expansion: a bank of its own under EXPANSIONS (DS01 to DS15), named by you. Inspired by the scores of a digital-world science-fiction film and its sequel: precise glowing pulses locked to the beat, huge throbbing basses, orchestral-electronic swells, clean leads with long glides, a robotic voice and crisp digital bleeps. Cold and exact: no tape, no wobble. Our own sounds; no title, characters, places, terms or music from the films.

- Leads: **Light Trail** (a bright synced lead streaking between notes on a long glide), **Vector Voice** (a robotic, talk-box-like vowel lead, a little bit-crushed), **Data Burst** (a crisp square lead with a quick blip into each note).
- Pads: **Grid Horizon** (a vast, cold orchestral-synth swell), **Neon Cathedral** (an organ-like pad slowly opening its harmonics), **Digital Sky** (a shimmering pad cut into exact sixteenths, bouncing left and right).
- Basses: **Pulse Engine** (a huge bass throbbing in sixteenths with your song), **Bitfall Bass** (a digital bass that bit-crushes as you push the mod wheel), **Deep Lattice** (a deep, round octave bass).
- Keys: **Glass Console** (cold, glassy FM keys), **Brass Protocol** (a big orchestral-synth brass stab), **Bit Chimes** (crisp, bit-crushed digital bleeps).
- Arps: **Overclock** (a held chord driven up in tight sixteenths, its filter opening over four bars), **System Pulse** (whole chords chopped into sixteenths that bounce left and right), **Circuit Run** (fast random digital runs with ratchets and glitch stutters: hold one key).
- Macros: 1 BRIGHT, **2 SPACE** on every preset, 3 its character: GLOW, ROBOT, BLIP, SWELL, HARMONICS, SMOOTH, GROWL, CRUSH, WEIGHT, SHIMMER, BITE, RESONANCE. Each preset's notes say what they do.
- Also: a CPU test that failed on GitHub's slower Mac machines now allows for a machine's speed (it checks the same thing).
- Levels balanced by measurement against the other expansions; made without listening here, so your ears decide.

## 0.28.0

**SANDSEA**, the fourth expansion: a bank of its own under EXPANSIONS (SS01 to SS15), named by you. Inspired by the score of an epic desert science-fiction film: vast low drones, chant, keening voices with wide ornamented vibrato, enormous horn blasts, ritual percussion, wind and sand, melodies in the Phrygian dominant scale. Our own sounds; no title, characters, places or music from the film.

- Leads: **Desert Voice** (a keening vowel voice, scooping into each note; the MOD WHEEL widens its vibrato), **Sand Horn** (an enormous, gritty horn blast scooping up into pitch), **Bone Flute** (a breathy flute falling into each note like a grace note).
- Pads: **Deep Desert** (a vast low drone with a wind of noise gusting through it), **Throat Chant** (a low chant whose vowel sweeps slowly, so its overtones sing), **Mirage** (a shimmering, trembling pad swelling in through a backwards reverb).
- Basses: **Worm Sign** (a clean sub and a groaning saw rising out of the depths), **Quake Pulse** (a deep, dropping hit with a rumble), **Iron Ritual** (a distorted, metallic ostinato bass).
- Keys: **Copper Bells** (dark, harsh metal bells), **Stone Harp** (a plucked, oud-like string), **Ritual Gong** (a deep, clanging gong: play low).
- Arps: **War Drums** (tribal toms from the drum sequencer under a low pulse: hold notes above C3, the kit is on C2 to B2), **Sand Ripple** (fast random runs in the desert scale: hold one key), **Caravan** (a held chord walked in triplets, swaying left and right).
- Macros: 1 BRIGHT (or METAL, CLANG), **2 SPACE** on every preset, 3 its character: VOWEL, GRIT, BREATH, WIND, GROWL, SHIMMER, GROAN, DESTROY, TWANG, PULSE, SPARKLE, WARMTH. Each preset's notes say what they do.
- **The arp's randomizer has two new scales:** Phrygian Dominant and Double Harmonic (the desert scales: a flat second and a wide step up to the third). Your presets keep their scales.
- NEON RAIN's **Rain Cathedral** and **Ion Mist** sound exactly as before; only their descriptions are corrected. Their vowel and comb sweeps follow your song's beat (they move within each quarter note), not the slow seconds-long sweeps the notes described.
- Levels balanced by measurement against the other expansions; made without listening here, so your ears decide.

## 0.27.0

**STARCOURT**, the third expansion: a bank of its own under EXPANSIONS (SC01 to SC15), named by you. Inspired by the dark '80s analog-synth score of a supernatural mystery series: rising arpeggios over minor chords, detuned saws and squares, chorused polysynth pads, simple haunting leads, cassette and VHS wobble, big '80s drums. Our own sounds; no title, characters or music from the series.

- Leads: **Arcade Hero** (a bright square lead with its pulse width slowly sweeping), **Static Wail** (a gliding saw-and-sine lead into tape echo and a worn cassette), **Phantom Sync** (a thin, eerie sync lead whose sync drifts).
- Pads: **Basement Glow** (a warm, chorused '80s polysynth pad), **Other Side** (a dark pad whose second layer sinks out of tune over each chord, into a reverb that swells in backwards), **Cassette Choir** (a vowel pad on wobbling tape).
- Basses: **Night Drive Sub** (a round analog-style bass with its sub), **Pulse Runner** (a plucky bass for eighth-note lines), **Gated Octave** (a bass and its octave chopped into sixteenths, in time with your song).
- Keys: **VHS Piano** (an FM electric piano on worn video tape), **Lab Chimes** (cold, glassy FM chimes with ping-pong echoes), **Brass '84** (a punchy polysynth brass for chord stabs).
- Arps: **Dark Ostinato** (a minor chord climbing in steady eighths while the filter opens over four bars), **Gated Sequence** (whole chords in a chopped sixteenth rhythm: our imitation of a gated '80s reverb), **Midnight Run** (a sixteenth-note bass line with an '80s beat from the drum sequencer under it: hold chords above C3, the kit is on C2 to B2).
- Macros: 1 BRIGHT (or BARK, METAL), **2 SPACE** on every preset, 3 its character: WOBBLE (more tape: LO-FI and MOD), CHORUS, DRIFT, HOLLOW, HAUNT, GROWL, SNAP, SMOOTH, BITE, RESONANCE, SHIMMER, DRIVE. Each preset's notes say what they do.
- Levels balanced by measurement against the other expansions; made without listening here, so your ears decide.

## 0.26.0

**HELLFORGE**, the second expansion: a bank of its own under EXPANSIONS (HF01 to HF15). Inspired by modern industrial-metal game scores: synths played like down-tuned guitars through heavy distortion, sub drops, noise walls, a dark choir and syncopated chugs. Our own sounds; no game, composer or music from the scores.

- Leads: **Molten Riff** (a supersaw lead guitar through RABID, the pitch wheel set to dive an octave), **Warning Siren** (a sync lead winding up into each note), **Signal Scream** (a howling FM lead chopped by GLITCH).
- Pads: **Ash Choir** (a dark, distorted vowel choir), **Furnace Drone** (a wall of detuned saws and noise through ABYSS), **Corrupted Signal** (a stepping, bit-crushed wavetable through GLITCH and LO-FI, in time with your song).
- Basses: **Gut Chug** (a palm-muted chug: each hit dies inside its sixteenth), **Tectonic Drop** (a two-octave sub drop), **Grinder Bass** (a folding, chewing wavetable bass in sixteenths).
- Keys: **Rust Organ** (an overdriven organ through a rotary speaker), **Ritual Bells** (dark, clanging FM bells), **Iron Riff** (one finger plays a whole power chord with a clean sub under it: Gatling Pulse played by hand).
- Arps: **Gatling Pulse** (syncopated power-chord chugs: hold one low key), **Shrapnel Grid** (random ratcheted Phrygian fragments that never quite repeat), **War Machine** (a pumping root-octave-fifth sequence, ducked on every beat).
- Macros: 1 BRIGHT (or METAL), **2 SPACE** on every preset, 3 DESTROY (more drive) or SCREAM, HEAT, CORRUPT. Each preset's notes say what its macros and mod wheel do.
- Each uses at most one of the heavier drive models (none uses HALO), so they stay light on CPU. Levels are balanced by measurement against NEON RAIN; they were made without listening here, so your ears decide.

## 0.25.0

Expansions, and effects in the mod matrix.

- **Expansions: themed preset banks.** The preset browser has a new **EXPANSIONS** section under Bank E. Each expansion is a bank of its own with 15 presets: 3 leads, 3 pads, 3 basses, 3 keys and 3 arps. Their slots are named by two letters (NR01 to NR15).
  - You can't save into an expansion's bank: a copy you save goes into Bank A, so the built-in sounds stay as shipped.
  - < > step on from your banks into the expansions, and round.
- **NEON RAIN**, the first expansion: inspired by the 1982 neo-noir sci-fi film score. Polysynth brass, rain-soaked pads, smoky leads, glassy keys and slow neon pulses. Our own sounds; no names or music from the film.
  - Leads: Brass Requiem, Smoke And Reeds, Wire Ribbon. Pads: Rain Cathedral, Ion Mist, Memory Strings. Basses: Undercity Pulse, Distant Thunder, Velvet Noir. Keys: Electric Rain Piano, Glass Chimes, Night Shift Keys. Arps: Neon Grid, Raindrop Machine, Skyline Sequence.
  - Each uses a different mix of the synth: TRAVEL, FM from another oscillator, the PITCH envelope, shapers, aftertouch and mod-wheel routes, the arpeggiator (randomizer, chords), the step sequencer, insert buses, sends and the rack.
  - Every preset's three macros: 1 brightness, **2 SPACE** (more reverb, and more and longer echoes where the preset has them), 3 its character. Each preset's notes say what its macros and mod wheel do.
  - Levels are balanced by measurement (about the same loudness, peaks under -3 dBFS). They were made without listening here: your ears decide.
- **The mod matrix can now move the effects.** New destinations, under FX in the destination menu: DELAY's MIX, FEEDBACK, TONE and TO REVERB; REVERB's MIX, SIZE, TONE and PRE-DELAY; MOD's and MOD 2's MIX, DEPTH and RATE; LO-FI's MIX and AMOUNT. On the FX page's DELAY, REVERB, MOD and LO-FI pages their knobs show the ring of how far the matrix moves them, and take a source dragged onto them, as the synth's knobs do.
  - The effects are shared by every note, so the whole synth's sources move them: the macros and buttons, the mod wheel, pitch bend, aftertouch, breath, expression, the sustain pedal, and LFOs and envelopes not set to VOICE.
  - A note's own source (velocity, keytrack, random, the pitch envelope, the step sequencer) can't, and a route from one is greyed out in the matrix.
  - The moves are smoothed (30 ms, or the route's LAG if longer), so turning a macro doesn't step or click. Loading a preset sets them at once.
  - An effect that's off stays off: switch it on (with its MIX at 0 if you want the macro to bring it in).
  - Not yet: the insert buses' and the rack's settings.
- **Arpeggiator fix:** with the song playing, a chord written exactly on the beat waited for the next step, so the arp lost its first note. A key on a step, or up to 30 ms late (a quarter of a step if that's shorter), now plays that step.
- The browser's "n oscillators" line now counts oscillator 1 (it read one short for every preset).

## 0.24.0

**This release also brings everything in 0.23.0** (the sample editor: drawn envelopes, GAIN, MONO / POLY, DELAY with the anchor, LP / HP; preset A42 Tight Kit; and MIDI export on whole ticks). 0.23.0 was never published: its build passed every test, but GitHub's Linux plugin check (pluginval) crashed twice in a row while shutting down after its last test. It passed 12 out of 12 runs here under a debugger, and the crash is in pluginval's own Linux host, so it was released as part of this one instead. Its notes are below.

Stage 6, part 3 (second half): the rest of the drum section from Avenger's manual (page 67), as you chose. **Stage 6 is now complete.** Next come the bigger kit (your option 2: ride, a second crash, a china and more) and then the groove player.

- **Save and load kits and sequences:**
  - **KITS** on the kit's title line saves the whole kit as a file: every drum's settings, samples and drawn envelope, plus the kit's LEVEL and VELOCITY. It goes in the presets folder's "Drum Kits" folder. The same menu loads kits back and shows the folder.
  - **SEQUENCES** does the same for the drum sequencer: all four patterns and SPEED, TIMING, LENGTH and VEL AMOUNT, in "Drum Sequences".
  - **LINK** (on at first): saving or loading a kit takes the sequence of the same name with it, and the other way round, so a song's kit and beat travel together.
  - A load is one undo step. It leaves the synth, the effects and how the kit is played (DRUMS ON, ROOT) alone.
  - The buttons show the kit and sequence last loaded or saved.
  - SHUFFLE isn't saved with a sequence, because it's the synth's one swing setting, shared with the arpeggiator.
- **Several drums at once:**
  - CTRL-click rows to add or remove drums; SHIFT-click to choose a run of them. The chosen drums are outlined, and the one shown brightest.
  - A change to the bottom row (CHOKE, INSERT, TO DELAY, TO REVERB, MONO, DELAY, LP, HP) then goes to every chosen drum. For example, a high-pass on all the cymbals in one move.
  - Only changes you make on the page are copied. Automation from your song still moves just its own drum.
- **< >** next to LOAD SAMPLE load the previous or next audio file from the same folder, so you can run through a folder of kicks one by one.
  - Files go in number order ("Kick 2" before "Kick 10"), as sample packs number them.
  - Each new file plays whole.
  - Samples now remember which file they came from, in presets and projects too. Samples loaded before 0.24.0 don't know their file, so load them again once to use < >.
- **Playheads:** a line moves across each kit row's picture while that drum plays.
- **Tests:**
  - kits and sequences surviving saving and loading;
  - what a kit or sequence load changes and what it leaves alone;
  - LINK both ways;
  - undo;
  - names cleaned for the file system;
  - < > in number order, round and round;
  - several drums getting a page change but not automation;
  - the row playhead following a hit.

## 0.23.0

Stage 6, part 3 (first half): **THE SAMPLE EDITOR**, inspired by Avenger's drum sample editor (its manual's page 66). As you chose, it works on **every slot**, the drum synths as well as samples. Kit and sequence saving, choosing several drums at once, the < > sample arrows and a playhead in the rows come next, in 0.24.0.

- **Where:** the DRUMS page's DRUM view, for the chosen drum.
- **ENVELOPE:** the drum's level across its hit, drawn in a strip above the hit's picture, as on Avenger.
  - It works like the MOD page's envelopes: drag a point; drag a line up or down to curve it; double-click to add a point, or on a point to delete it.
  - Right-click for ready shapes: flat, back to front, upside down, fade in, fade out, a gate (cut halfway), a swell.
  - **A drum synth's** envelope spans its hit, from the start to where it has died away, lined up under the picture. Change DECAY and the hit gets longer or shorter, and the envelope stretches with it.
  - **A sample's** envelope spans START to END and follows the sample itself, so it stays put when you change the pitch. The file's picture draws the curve over that part.
  - New, it's flat at the top, which changes nothing (tested: exactly the same sound as before). Drawn down to nothing, the hit ends there.
- **GAIN:** more (or less) level than VOLUME gives, up to ±24 dB, for samples recorded very loud or very quiet.
- **MONO / POLY:** MONO cuts the drum's last hit short (a 2 ms fade) when a new one starts. POLY, the default, lets fast hits like a snare roll ring on over each other.
- **DELAY:**
  - **Right of centre:** the hit comes that much later, up to 1 s.
  - **Left of centre:** the **anchor**, a green line on the picture. The sequencer starts the hit that much early, so that point of it lands on the step: a clap's main slap after its flams, the peak of a swoosh.
  - **EXPORT MIDI** writes those drums early too, so played back from a track the anchor still lands on the beat.
  - As you chose, **keys you play** still start the hit at once (nothing can start in the past).
- **LP and HP:** a simple 6 dB-an-octave low-pass and high-pass per drum, as on Avenger: damp a kick, thin the hats.
  - My first version's HP came out 6 dB down at its own setting when set high (5 kHz), instead of the expected 3. The filters are now the kind that are exact at any setting (tested at 1 kHz and 5 kHz).
- **Not repeated from Avenger:** its fine PITCH (ours already goes to hundredths of a semitone) and SPIKE (our SNAP adds a spike above its middle on a sample).
- **New parameters** for each drum: GAIN, MONO, DELAY, LP, HP (automatable). The envelopes are kept in the preset, the project and undo, like the MOD page's.
- **A 0.22.0 fix:** a reversed drum synth had its VOLUME applied twice (the recording it plays backwards had VOLUME in it). Only noticeable with VOLUME away from 0 dB; fixed.
- **New preset A42, Tight Kit:**
  - A41's beat and bass;
  - the clap anchored 18 ms in, alongside the snare;
  - the open hat cut short by its envelope;
  - the kick MONO and a little darker;
  - the hats thinned with HP.
  - Our own settings, not tuned by ear.
- **Tests:**
  - what each control does to the sound:
    - the envelope's level a quarter of the way through a sample, and where it ends (also an octave up);
    - a drum synth's silent first half;
    - GAIN's level;
    - MONO against POLY on overlapping hits;
    - DELAY to the sample, and the anchor's start in the sequencer;
    - LP and HP at their settings and five times past them;
  - presets, the project and undo keeping the envelopes;
  - the page's envelope menu;
  - the strip lining up with the picture.
  - I can't listen here: how the shaped drums sound is for your ears.

## 0.22.0

Stage 6, part 2: **THE DRUM SEQUENCER**, beats for the kit, inspired by Avenger's drum sequencer (its manual's pages 81-82). Our own design and numbers where the manual gives none.

- **Where:** the DRUMS page's right-hand panel now switches between **DRUM** (the chosen drum, as before) and **SEQUENCER**.
- **The grid:** a row for each of the kit's 12 drums, level with the kit's rows on the left, so you read each row's drum off the kit list. Steps run left to right, lines brighter on each beat and each bar.
  - **PEN:** click to add a note; drag along a row to add several; drag notes to move them (hold ALT to place them off the grid, in 16ths of a step); right-click a note to remove it.
  - **SELECT:** drag a frame round notes to choose them. SHIFT adds to the choice; DELETE removes the chosen notes; CTRL+A chooses all.
  - Adding or clicking a note plays its drum and chooses it on the left.
  - A line shows where the beat is playing.
  - Notes are drawn brighter the harder they hit; rolls show as ticks; reversed notes are amber with a backwards arrow; a short gate is a line under the note.
- **Four patterns, A to D,** each up to 16 beats, polyphonic (any number of drums on one step).
- **The sequencer's settings:**
  - **TRIGGER SONG:** the chosen pattern plays while your song plays, in time with its bars (it counts from the song's start, so jumping around the song keeps it in place). Stopped, it's silent.
  - **TRIGGER KEY** (your choice): the four keys just below the kit play patterns A to D while held (with the kit on C2: G#1 A, A1 B, A#1 C, B1 D). The pattern starts from the key; pressing another while one is held switches to it on the same clock; letting go goes back to the one still held, or stops. Those four keys no longer play the synth while KEY is on. The kit's own 12 keys still play single drums over the beat.
  - **SPEED** (1/16 is four steps a beat) and **TIMING** (straight, triplet, dotted), **LENGTH** (1 to 16 beats).
  - **SHUFFLE:** every second step late, up to half a step. It's the synth's one SHUFFLE, shared with the arpeggiator and the step sequencer. The grid shows notes on their steps, not shuffled.
  - **VEL AMOUNT** (KEY): how much the key's velocity scales the pattern's.
- **Each note's own settings** (the chosen notes, in the CHOSEN NOTES box: drag up and down, double-click for the default):
  - **VELOCITY** (the level goes with its square: half is 12 dB down; drawn velocities always count, whatever the kit's VELOCITY knob says), **PAN** (from the drum's own place), **PITCH** (semitones from the drum's).
  - **GATE:** RING lets the hit ring out; lower cuts it after that much of a beat (an open hat closed early), with a 3 ms fade.
  - **ROLL:** the hit 2, 3 (a triplet), 4, 6 or 8 times within its step.
  - **REVERSE:** the hit backwards. **END SYNC** starts it early so that it ends where its step does (a swell into the beat). A SAMPLE slot plays its file (START to END) backwards; a drum synth plays a recording of its hit made when you set the note (with its pitch, decay, tone and snap in it; made again when you change them).
- **EXPORT MIDI** (your choice): click to save the pattern as a MIDI file, or drag the button onto a track. One time through, on the kit's keys, at the song's tempo. Velocities and rolls are written; pan, pitch and reverse can't be as MIDI notes, so they aren't.
- **Saved with the preset**, the project and undo, like the arpeggiator's patterns. New parameters: ON, TRIGGER, PATTERN, SPEED, TIMING, LENGTH, VEL AMOUNT (all automatable). Old presets load with the sequencer off and empty.
- **New preset A41, Beat And Bass:** A40's kit and bass with four beats: A straight, B busier (ghost snares, sixteenth hats), C half time, D a fill with a tom roll and a reversed cymbal into the next bar. Our own beats, not tuned by ear.
- **Tests** check that each hit lands on the exact sample it should (at 120 and 90 BPM, from any song position, with shuffle, rolls, triplet speed and end-synced reverses), each note setting's effect on the sound (level, left/right, pitch by counting the waveform, where a gate cuts, a reversed hit swelling to its end), the KEY keys starting, switching and stopping patterns without reaching the synth, the patterns kept by presets, the project and undo, the page's editing, and the MIDI file's notes and timing. I can't listen here: how the beats groove is for your ears.
- **Not built yet:** copying a pattern to another, and clearing one at a stroke (choose all, DELETE does it for now). Next: 6c, the sample editor (drawn envelope, filters, more).

## 0.21.1

**Choose one hit out of a sample** (your ask): many sample packs put several versions of a drum in one file, such as a kick played nine ways. Now you can play just the one you want.

- **The DRUM picture shows the whole file** when a slot is a SAMPLE, with each hit in it found and numbered (1, 2, 3...) along the top.
- **Click a hit to choose it:** the slot plays from that hit's start to just before the next one. The part that plays is bright, the rest dimmed, and the title says which it is ("0.45 s of 4.0 s (hit 4 of 9)"). You hear it straight away.
- **Fine-tune with the S (start) and E (end) handles:** drag them anywhere.
- **WHOLE FILE** plays the whole sample again.
- **A cut end fades over its last 3 ms**, so it doesn't click; the start isn't faded, so the hit's attack stays sharp (SNAP can still soften it).
- The choice is two new settings per slot, **SAMPLE START** and **SAMPLE END**. They're saved with the preset, can be undone, and can be automated. Loading a new file resets them to the whole file.
- **How the hits are found:** where the level jumps well above the quiet just before it, at least 40 ms after the last hit, moved back to where the hit's rise begins. In a test file of nine kicks, each was found within a millisecond of where it really starts.
  - Hits that run into each other with no gap may not all be found. Then drag S and E by hand.
- This is the START / END part of the sample editor (6c), brought forward because you need it now.

## 0.21.0

Stage 6, part 1: **THE DRUMS**, a kit of 12 drums on 12 keys, each one of our own drum synths or a sample you load, with its own page. (The drum sequencer is part 2, the sample editor part 3: the order you chose.)

- **How it plays:**
  - **DRUMS ON** (on the new **DRUMS** page) gives the 12 keys from **ROOT** (C2 to B2 at first) to the kit, in the General MIDI order Avenger uses: C the kick, C# the rim, D the snare, D# the clap, the toms on F, G and A, the hats on F#, G# and A#, the cymbal on B. Every other key still plays the synth, so a kit and a bass or lead share one preset.
  - The kit's keys are tinted on the on-screen keyboard while it's on.
  - **Off by default:** nothing changes until you switch it on. With the kit on, the notes outside its keys sound exactly as before (tested, sample for sample).
  - The hits are one-shots: letting go of the key doesn't cut them (as on a drum machine).
  - **VELOCITY** sets how much your playing changes the level: at 100%, a half-velocity hit is 12 dB softer; at 0 every hit is the same.
- **Each slot: one of nine drum synths, or SAMPLE.** The synths are our own designs from the classic analog ideas, not copies of any drum machine's circuit:
  - KICK: a sine whose pitch falls to 52 Hz, with a beater click;
  - SNARE: two drumhead tones and the wires (filtered noise);
  - CLAP: noise in three quick slaps and a ring;
  - CLOSED HAT, OPEN HAT and CYMBAL: six square waves at clashing pitches (that's the metal) plus noise, high-passed;
  - TOM: a falling sine with a stick click;
  - RIM: a short high and low ring;
  - COWBELL: two square waves through a band-pass.
- **Each slot's knobs:**
  - **PITCH** in semitones (and hundredths), **VOLUME**, **PAN**.
  - **DECAY:** how long it rings.
  - **TONE:** its brightness. On KICK and TOM, how far the pitch drops at the hit.
  - **SNAP:** its attack: the beater, the wires, the slaps, the sizzle.
  - **MUTE** and **SOLO** on each row.
  - **CHOKE:** a hit stops the other drums in its group. The closed and pedal hats stop the open hat, as on a real hi-hat.
- **SAMPLE: your own sounds.** Click LOAD SAMPLE, or drop a WAV, AIFF or FLAC on a drum's row or on its picture.
  - Mono or stereo, any sample rate, up to 30 seconds. It's saved inside the preset (and the project), so it plays on another computer.
  - DECAY, TONE and SNAP sit neutral at the middle on a sample. Below the middle, DECAY cuts it shorter, TONE darkens it and SNAP softens its attack; above, TONE thins it and SNAP adds a spike.
  - Loading into a drum-synth slot sets those to neutral, so the sample plays as recorded.
  - Samples from your Avenger folder work like any WAV. None ship with PR7-K: they're Vengeance's.
- **Routing, like the oscillators:** each drum goes straight into the mix (with its own TO DELAY and TO REVERB sends) or through insert bus A to D. So you could run the snare through a bus with a DRIVE and leave the kick clean.
- **The DRUMS page** (a new tab between ARP and FX):
  - **On the left, the KIT:** ON, ROOT, LEVEL, VELOCITY, then a row per drum: its key, its name, a picture of its hit, MUTE and SOLO. A row lights when its drum plays; click it to choose that drum and hear it.
  - **On the right, the chosen DRUM:** what it is, PLAY, LOAD SAMPLE and CLEAR, a large picture of its hit (drawn from a copy of it, as DRIVE's page does, with its length in seconds), its knobs, then CHOKE, INSERT and its sends.
- **A new factory preset: Kit And Bass** (A40). The kit on C2 to B2, a saw bass above. A small room on everything but the kick and the bass. Our own settings, not tuned by ear.
- **Levels and CPU, measured:** every drum peaks at about -3 dBFS at its default settings. The whole kit hit on every sixteenth note at 120 BPM costs about 4% of a core.
  - On the way I found and fixed a slowdown: fading envelopes were sinking into "denormal" numbers, which most processors handle very slowly. Fixed before release.
- I can't listen here. The drum synths' character is the part most worth your ears: tell me which drums sound wrong and how, and I'll reshape them.

## 0.20.2

**COSMONAUT runs at 4x instead of 8x: about 40% less CPU** (your choice, after 0.20.1).

- **What changed:** the drives work out their circuits at several times the sample rate, so the new high harmonics that distortion makes don't fold back down as harsh, out-of-tune tones (aliasing). COSMONAUT now works at 4 times the rate instead of 8. The other drives stay at 8x.
- **What I measured before changing it:** at 4x, COSMONAUT's aliasing was the same as at 8x (both under my measurement's floor, about 47 dB down), and its harmonics were within 0.2 dB. PR7-G's own COSMONAUT test (odd harmonics, the scooped mids) still passes.
- **Not sample-identical to 8x:** it's a different oversampling filter, so the output differs very slightly, mostly at the very top of the range. I can't listen here; if COSMONAUT sounds different to you, tell me and it goes back to 8x.
- **CPU on a bus (both sides), a played saw chord:** COSMONAUT 30% → about 17%. DRIVE's page shows the new figure.
- **Not changed:** RABID and ABYSS aliased audibly more at 4x, and CHIMERA moved one high harmonic by 6 dB, so they stay at 8x. HALO is as before (its fix is still offered).
- **PR7-G** still runs COSMONAUT at 8x; if you want this there too, it goes in PR7-G's own chat.

## 0.20.1

**Faster drives: RABID, CHIMERA, COSMONAUT and ABYSS use about a third less CPU, with exactly the same sound.**

- **What changed:** these four circuits model their diodes, and every step of the circuit solve needed two slow maths functions per diode (sinh and cosh). Both come from the same exponential, so now it's worked out once and both are made from it. Nothing else changed.
- **Same sound, checked:** I ran each changed drive against PR7-G's original code on saw chords, quiet and loud, at low and high DRIVE: the output is identical, sample for sample (not just close).
- **CPU on a bus (both sides, % of one core), a played saw chord, before and after:**

  | Model | 0.20.0 | 0.20.1 |
  |---|---|---|
  | RABID | 17% | 11% |
  | CHIMERA | 17% | 11% |
  | ABYSS | 22% | 18% |
  | COSMONAUT | 43% | 30% |
  | BANSHEE, SKYLINE | about 3.5% | unchanged |
  | HALO | about 33% | unchanged |

- **DRIVE's page now quotes these figures** (a played chord; 0.20.0's were measured on loud noise, the worst case). HALO's also says it can climb to about **120% on loud, bright sound**.
- **HALO: not sped up, and why.** HALO solves the whole fuzz circuit at once, and on loud, bright input (loud high notes, noise) its solver often doesn't settle within the steps it's given. That's what makes it heavy there, and it leaves a faint grainy residue in the sound, about 16 dB below the note on a loud high sine. Letting it take more steps fixes most of that but changes HALO's sound on those notes (and costs more), so it isn't a pure speed-up. I've left HALO exactly as PR7-G has it; fixing it is offered as a choice for both plugins, since it needs your ears.

## 0.20.0

Stage 7, part 4: **THE INSERTS**: four insert buses, A to D, each running PR7-G's **DRIVE** (all seven pedals), **GLITCH**, **MOD** and **LO-FI** on the oscillators you send to it. This is the insert-bus design you chose. It completes stage 7's effects.

- **How it works** (like a mixer's subgroups):
  - Each oscillator has an **INSERT**: NONE (straight into the mix, as before) or bus A, B, C or D. It's on the WAVE page (OUT, beside its sends) and on the new INSERTS view.
  - A bus runs DRIVE, then GLITCH, MOD and LO-FI on everything routed to it, after those oscillators' filter, AMP and pan. So a drive works on that oscillator's whole chord, as a pedal would.
  - Several oscillators can share a bus. Two oscillators on different buses never touch each other: a drive on A leaves B's oscillator clean (tested).
  - **One rule to remember:** a bus feeds DELAY and REVERB with its own two send knobs, after its effects, so the echoes carry the drive. An oscillator on a bus therefore uses the bus's sends, not its own. That's how a mixer's subgroup works, and it's the reason echoes of a distorted sound are distorted too.
  - This is also the way to put a MOD before the delay and reverb (the whole-sound MOD on the MOD / LO-FI view comes after them).
- **The FX page's new INSERTS tab** (first, as the sound goes through it):
  - **The bus strip:** BUS A to D, the oscillators on the bus shown (click 1 to 8 to route one here, again to take it off), and the bus's sends TO DELAY and TO REVERB.
  - **Four rack units for that bus:**
    - **DRIVE:** BANSHEE / RABID / COSMONAUT keys (the others on its page), DRIVE and LEVEL knobs, the bus's level on the ladder.
    - **GLITCH:** SEQUENCE / INTERFERE / KILLSWITCH keys, DENSITY and MIX knobs, LENGTH in big digits.
    - **MOD and LO-FI:** as on the MOD / LO-FI view.
  - **DRIVE's page:** its screen runs a separate copy of the chosen pedal, at your settings, on a 120 Hz sine. It shows one cycle in and out, the harmonics it adds, and what the model costs on a bus. The controls are the model's own: SKYLINE's ATTACK and GATE, ABYSS's EQ, and no TONE on HALO (the original has none).
  - **GLITCH's page:** a separate copy chops a plain riff of eighth notes at the song's tempo, so you see what it will do: the level in and out over two bars.
- **The drives and GLITCH are PR7-G 0.52.0's own code, unchanged.** I checked all seven drives against PR7-G's code, sample for sample: identical (one case differed by 0.000000007, rounding).
  - **Stereo:** they're mono pedals on PR7-G, so here each bus runs one per side. GLITCH's two copies make the same random choices, so both sides chop together. A sound on the left stays on the left through everything on a bus (tested).
- **One addition: a DC blocker after each bus's DRIVE** (5 Hz, only while the drive is on).
  - **Why:** RABID's circuit can leave its coupling capacitor charged after loud playing, a steady offset that never drains. On PR7-G the amp after the pedal blocks it; here nothing would. A real pedal's output capacitor does the same job.
  - It affects only what's below 5 Hz. Switched off, it fades out in about 50 ms (no click).
- **CPU, measured here: the drives are heavy, HALO very heavy.** PR7-G's drives solve their circuits part by part at 8 times the sample rate, and a stereo bus runs two. On a bus (both sides):

  | Model | CPU on a bus (% of one core) |
  |---|---|
  | SKYLINE | about 3% |
  | BANSHEE | about 4% |
  | CHIMERA | about 22% |
  | RABID | about 24% |
  | ABYSS | about 28% |
  | COSMONAUT | about 38% |
  | **HALO** | **about 124%: very heavy** |

  - **HALO** solves its whole germanium fuzz circuit at once, every sample. It already costs about 62% on PR7-G, which is mono; here, in stereo, it can be enough to cause dropouts.
  - DRIVE's page shows each model's cost, in red for HALO.
  - As you chose, they ship exactly as on PR7-G. A separate pass will speed up the drive circuits for PR7-G and PR7-K together. Faster solving can change the sound slightly on very loud, bright input (as I found with AEON in 0.19.0), so you'll want to check it by ear.
  - GLITCH, MOD and LO-FI are light.
  - **A bus nothing is routed to costs nothing**, whatever is switched on in it (tested).
- **Nothing changes until you use them:** with every oscillator on NONE, the sound is exactly as in 0.19.0, sample for sample. An oscillator on a bus with its effects off sounds as it did.
- **A new factory preset: Driven Lead** (A39).
  - A saw lead on bus A through RABID and a CARBONITE chorus, with ping-pong echoes taken after the drive.
  - A sine sub an octave down goes straight into the mix, so the low end stays clean.
  - Our own settings, not tuned by ear.
- **In the tests:**
  - PR7-G's own drive and GLITCH tests, run as they are (through a stand-in for PR7-G's plugin, using bus A's settings). Left out: GLITCH's expression pedal, its PRE / POST, and PR7-G's noise gate, none of which PR7-K has.
  - And, from the sound:
    - unused buses change nothing;
    - a drive works only on its oscillators (measured by what the drive adds, with a windowed measurement);
    - a bus's sends carry the driven sound into the echoes;
    - left stays left through everything on a bus;
    - buses are independent of each other;
    - no offset is left behind;
    - each model's CPU, the page, DRIVE's screen (BANSHEE's odd harmonics, HALO's strong 2nd), and the new preset.
- **Left in PR7-G,** as planned: the NAM amp and cab, the expression-pedal wah, the talk box and the XP-100 bends. Ask if you want any of them.
- **Next:** stage 6, the drums (you asked for them after stage 7). Then the drive speed-up pass, and in time the `.avxp2` import.
- I can't listen here. If a drive sounds different from PR7-G's, tell me which one and what you hear.

## 0.19.0

Stage 7, part 3: **MOD, MOD 2 and LO-FI**: PR7-G's modulation block (twice, as on PR7-G) and its lo-fi, ported from PR7-G 0.52.0 as you asked. The same code, with two kinds of change, both explained below: each side now kept on its own, and AEON made cheaper to run.

- **The FX page has a third view,** between SENDS and MASTER, in the order the sound goes through them:
  - **MOD / LO-FI:** three rack units, MOD, MOD 2 and LO-FI.
- **Where they sit:** after the sends come back, before the MASTER rack.
  - So the echoes and the reverb are chorused, panned or sent "through the phone" with everything else, as PR7-G's LO-FI does (it's last there, after the reverb).
  - The LIMITER still catches whatever comes out of them.
  - **One trade-off:** a tremolo or auto-pan chops the reverb's tail too. On PR7-G the modulation comes *before* the delay and reverb. Here the delay and reverb are sends taken from each oscillator inside the synth, so there's no single point "before" them to insert into. Effects on single oscillators, before their sends, are coming in 7d (inserts).
- **MOD and MOD 2: all twelve of PR7-G's types:**
  - Vortex, AEON, Hadron, Razor, Prism, Nebula, Rotary, Vibrato, Harmonic Tremolo, Auto-Pan, Doubler, Carbonite.
  - Each has PR7-G's own controls: SYNC to the song, AEON's MANUAL and RES, Hadron's SCRIPT / BLOCK, Razor's WAVE, the Vortex's EQ and STEREO.
  - MOD 2 starts on AEON, to pair with MOD's Vortex, as on PR7-G.
- **On each unit:**
  - **MOD and MOD 2:** < TYPE / TYPE > and SYNC keys, RATE and DEPTH knobs, the rate in big digits, the type's own settings beside it, and a ladder that rises and falls with the sweep.
  - **LO-FI:** TELEPHONE, CASSETTE and BITCRUSHER keys, AMOUNT and MIX knobs, the band it lets through (or the bitcrusher's bits and rate), and its output on the ladder.
- **On each page:**
  - **MOD:** the next two cycles of what the sweep moves, scrolling as it plays (the chip clock, the delay, the volume, the pan...), and only the controls the chosen type uses, as on PR7-G's panel.
  - **LO-FI:** its filters' response from 20 Hz to 20 kHz, or for the bitcrusher, a sine as it comes out, stepped and held.
- **Stereo, kept.** PR7-G's chain is mono up to its modulation, so a few types there summed or crossed the two sides. Here each side runs on its own:
  - **AEON:** one pedal per side, sweeping in step.
  - **Rotary:** one cabinet per side, the rotors turning together.
  - **Doubler:** each side's take comes from that side.
  - **LO-FI's TELEPHONE, AM RADIO and MEGAPHONE:** each side through its own speaker. They're mono on PR7-G, as real phones and radios are. NOISE is still one hiss, in the middle.
  - **The Vortex's STEREO** needed an adaptation of our own. On the pedal it puts the chorus alone on the left and the dry sound alone on the right. That needs a single input, and the synth's sound is already stereo. So here each side keeps its own sound, and its chorus is added on the left and taken away on the right. The chorus still sits between the speakers, and summed to mono it folds back to the dry sound.
  - **Checked against PR7-G's own code, sample for sample:** for a sound in the middle, every type comes out exactly as on PR7-G. A sound on the left stays exactly silent on the right.
- **AEON made cheaper (about 45% less CPU).**
  - PR7-G's AEON models the pedal's circuit part by part, at twice the sample rate. Two of them (one a side) cost about 17% of a core here.
  - I changed only how the maths is done, not what it computes: the op-amps' clipping curve with one power instead of two, the diode limiter's sinh and cosh from one shared exp, and three sums that never changed worked out once.
  - Now about 9%. The same sound: bit for bit identical to PR7-G's on saws, from quiet to full scale.
- **Something I found in PR7-G's AEON (and so here too):** very loud, very bright input becomes unpredictable inside its diode limiter.
  - For example, white noise above about a third of full scale, or a full-scale saw at 1760 Hz.
  - A one-in-ten-million change to the input then changes the output completely. It can come out much louder than it went in (white noise at 0.3 came out peaking near 1.9).
  - The cause: the limiter's solver takes four fixed steps per sample, and with that much treble they aren't enough to settle.
  - Ordinary playing levels are perfectly steady.
  - I haven't changed it, because it's PR7-G's sound and should change in both plugins together. If you hear crackle from AEON on hot, bright sounds, say so and I'll give the solver as many steps as it needs, in PR7-G and here.
- **CPU:** every type except AEON costs under 1% of a core, and LO-FI about 1%. A chord through AEON, the Rotary and the cassette together cost about 11%. Switched off, they cost nothing.
- **A new factory preset:** **Tape Keys** (A38): soft keys through the Vortex in STEREO, a slow auto-pan in half notes, and a lightly worn cassette, with a little room.
  - Its cassette has no hiss, because hiss would keep playing when no notes do. Turn NOISE up on the LO-FI page if you want it.
  - Our own settings, not tuned by ear.
- **Not yet:** the drives and glitch, and inserts on single oscillators (7d).
- **In the tests:**
  - PR7-G's own MOD, LO-FI and AEON tests, run as they are, through a stand-in for PR7-G's plugin. The Vortex's STEREO tests read the pedal's two outputs back from PR7-K's sides.
  - And, from the sound:
    - each side stays its own in every type;
    - switched off, they change nothing;
    - the reverb's tail goes through the phone;
    - the LIMITER holds LO-FI turned all the way up;
    - the sweep's marker moves at RATE;
    - the speakers' band edges are where the page draws them;
    - the bitcrusher holds for as long as drawn;
    - CPU, the page, and the new preset.
- I can't listen here. If a type sounds different from PR7-G's, tell me which and what you hear.

## 0.18.0

Stage 7, part 2: **THE SENDS**: PR7-G's **DELAY** and **REVERB**, fed by a send from each oscillator. They're PR7-G 0.52.0's own effects, the same code ported, as you asked.

- **The FX page now has two views,** with tabs along the top:
  - **SENDS:** DELAY and REVERB as two rack units, and a send matrix under them.
  - **MASTER:** 0.17.0's rack (ECHELON, DOMINION, CONSTRICTOR, LIMITER), unchanged.
- **How the sends work** (as on a mixing desk):
  - Each oscillator has a **DELAY** and a **REVERB** send: on its WAVE page (SENDS, beside NOTES), on the matrix, and on each effect's page.
  - The sound itself plays as before. A copy of each oscillator, at its send amount, goes to the effect, which gives back only its echoes or reverb, at its MIX.
  - So you can keep a sub dry and tight while the lead swims in reverb, or echo just one layer.
  - The sends are taken after the AMP and the note's pan, so each echo follows the note's envelope and position.
  - Sends are 100% by default, so switching DELAY or REVERB on just works on everything.
- **DELAY > REVERB** (on the matrix and the DELAY page): an amount of the echoes goes on into the reverb, so they get a space of their own.
- **The returns** come back in before the MASTER rack, so ECHELON, CONSTRICTOR and the LIMITER treat the echoes and reverb as part of the sound (the LIMITER holds them under its ceiling too).
- **DELAY**, PR7-G's, in all its types:
  - Digital, Analog, Tape, Mod, Reverse, Multi-Tap, Shimmer, Ducking;
  - TIME or SYNC to the song, FEEDBACK, TONE, MIX, PING-PONG, DUCK;
  - **on the unit:** PING-PONG, SYNC and DUCK keys, FEEDBACK and MIX knobs, the echo time in big digits, the return's level on the meter;
  - **its page** draws the echoes on a timeline: where each comes and how far down it is in dB, left above and right below with PING-PONG.
- **REVERB**, PR7-G's:
  - Classic, Room, Hall, Cathedral, Plate, Spring, Digital, Reverse;
  - SIZE, PRE-DELAY, TONE, MIX, DUCK;
  - **on the unit:** ROOM, HALL and PLATE keys to pick those quickly, SIZE and MIX, the tail's length in big digits;
  - **its page** draws the tail: silence for PRE-DELAY, then the fall to -60 dB.
- **Stereo:**
  - A sound on the left echoes on the left. It's exactly silent on the right; only TAPE's own hiss is on both sides.
  - PING-PONG takes what's sent as one sound and bounces it left, right, left, as on PR7-G. Otherwise a sound in the middle would echo on both sides at once and never bounce.
  - The reverb spreads what it's given across both sides, as a room does.
- **Nothing changes until you use them:**
  - With DELAY and REVERB off, the sound is exactly as in 0.17.0, sample for sample.
  - Switching one on while a note plays doesn't re-route the note (no click).
- **One trade-off:** oscillators with *different* send amounts each get their own copy of the filter and shapers. That's the same rule as routing them to different shapers. If the filter's DRIVE or a SHAPER is on, distorting them separately sounds a little different from distorting them together.
- **CPU:** DELAY and REVERB on a two-oscillator chord added about 2% of a core here; off, nothing.
- **A new factory preset:** **Echo Pluck** (A37). A pluck with ping-pong dotted-eighth echoes and a hall, over a sub that sends nothing. Our own settings, not tuned by ear.
- **Not yet:** inserts (effects on single oscillators: 7d), modulation and lo-fi (7c).
- **In the tests:**
  - PR7-G's own delay and reverb tests, run as they are (through a stand-in for PR7-G's plugin);
  - and, in the synth, from the sound:
    - an oscillator at 0% gets no echoes and changes nothing in them;
    - 50% gives echoes 6 dB down;
    - the reverb's tail comes only from what's sent, and DELAY > REVERB carries the echoes in;
    - left stays left (and PING-PONG bounces);
    - switching DELAY on mid-note, or different sends while it's off, changes nothing, sample for sample;
    - the LIMITER holds the echoes;
    - CPU;
    - the SENDS view, its pages and the echo timeline;
    - the new preset.
- I can't listen here. If an echo or a reverb sounds different from PR7-G's, tell me which type and what you hear.

## 0.17.0

Stage 7, part 1: **THE RACK**, a new **FX** page (in the header, after ARP) with PR7-E's four effects after the synth. They're PR7-E 0.18.1's, as you asked, with the same sound and controls: the same code, ported, not new versions.

- **The four rack units,** drawn as on PR7-E (after your rack photo), one to a row in the order the sound goes through them:
  - **ECHELON**, the EQ (inspired by FabFilter Pro-Q): up to 24 bands, dynamic bands, the analyser, and **EQ Match**.
  - **DOMINION**, the resonance smoother (inspired by soothe).
  - **CONSTRICTOR**, the compressor, with its up to six bands.
  - **The LIMITER** (inspired by Pro-L 2): its styles, look-ahead, true peak, loudness meters and dither, and 0.18.1's cleaner bass.
- **On each unit:** POWER, its meter, its screen, three keys, two knobs, and EDIT, which opens its big page in the rack's place (**BACK TO RACK** comes back).
- **Where they sit:** after the synth (its oscillators, filter, shapers and amp); then the preset's level and OUTPUT; then the LIMITER, last, so turning OUTPUT up drives into it as into a mastering limiter; then BYPASS.
- **In your presets:** the rack is saved with each preset (all four are off in the presets made before, so they sound as they did).
  - CONSTRICTOR and DOMINION also have **their own presets**, as on PR7-E. They're the same files (the "Comp Presets" and "Dominion Presets" folders in PR7-K's presets folder), so a preset saved in PR7-E can be copied over and loads the same.
  - Their parameters have PR7-E's names, so DAW automation reads the same too.
- **EQ Match on a synth:** "your sound" is the synth going into ECHELON.
  - **RECORD SYNTH** records the synth itself as the reference: play one preset as the reference, switch presets, and match the new one to it.
  - **LOAD FILE** matches to a song file.
- **Delay:** the LIMITER's look-ahead (1 ms by default, about 3.3 ms with TRUE PEAK) and CONSTRICTOR's LOOK-AHEAD (20 ms) make the sound a little late. Your DAW makes up for it on playback, but you'll feel it when playing live. Switched off, nothing is late. With the LIMITER's LOOKAHEAD at 0, TRUE PEAK and OVERSAMPLING off, it adds no delay either.
- **CPU, measured on a four-note saw chord** (one core of this machine; yours will differ):
  - the synth alone 0.7%;
  - ECHELON with six bands +0.4% (dynamic bands +0.9%);
  - CONSTRICTOR +0.3% (with three bands +1.3%);
  - the LIMITER with TRUE PEAK +3.9%;
  - **DOMINION +10.6%: by far the heaviest.** It listens with about 120 detectors and works out its cuts all the time; it costs the same on PR7-E. Switch it on where it's needed. Off, every unit costs nothing. If its weight bothers you, tell me: it could be made lighter, at some risk of changing its sound.
- **Changes from PR7-E:**
  - DOMINION's right-hand column is a little tighter, to fit PR7-K's page.
  - The text talks about the rack, presets and your sound instead of stomps, rigs and your track.
- **A new factory preset:** **Mastered Supersaw** (A36). Supersaw Lead with a low cut, a small dip in the boxy low mids, air on top, CONSTRICTOR's glue and the LIMITER at -1 dB. Our own settings, not tuned by ear.
- **Not yet:** inserts (effects on single oscillators) and sends, which come with PR7-G's delay and reverb (7b), modulation and lo-fi (7c), drives and glitch (7d).
- **In the tests:**
  - PR7-E's own tests for each effect (the limiter's came with it; the others were already here);
  - and, in the synth, from the sound:
    - off, the rack changes nothing, sample for sample;
    - ECHELON cuts exactly the band it's set to;
    - CONSTRICTOR turns a loud chord down;
    - the LIMITER holds its ceiling;
    - left and right stay apart (a note on one side leaves the other exactly silent through all four), and LINK turns both down together;
    - the delay reaches the DAW;
    - presets keep the rack;
    - the effects' own presets load;
    - the new preset;
    - CPU;
    - the FX page's layout, POWER and EDIT;
    - no parameter ID shared.
- I can't listen here. If something about the rack sounds or behaves differently from PR7-E, tell me.

## 0.16.0

Stage 5, part 2 (stage 5 complete): **chords, fixed note, the note randomizer, MIDI export, arp-note triggers and arps together**, modelled on Avenger's arpeggiator (the manual's pages 74-80; our own design and code).

**This release also brings 0.15.0's ARPEGGIATOR (stage 5a), which was never published:** the eight arps, patterns A to D, the ARP page and the preset Arp Over Pad (A34); see 0.15.0 below for all of it.
- **Why 0.15.0 never appeared:** the arp patterns made each preset's data 40 KB bigger. The plugin copies that data (for undo, loading presets, comparing) in places that use the thread's stack, which Windows keeps at 1 MB (Linux 8 MB). On Windows the tests crashed, so CI didn't publish it.
- **The fix:** the patterns now live on the heap (the copies are 7 KB again), and a new test keeps those sizes small. All the tests also pass here with Windows' stack size.

- **CHORDS mode** (MODE: CHORDS): each block plays a chord on the next key in turn. In this mode the pattern gets three more lanes:
  - **CHORD:** click for its type: Single, Major, Minor, Sus2, Sus4, Dim, Aug, 6, Min6, 7, Maj7, Min7, Min7b5, Dim7, Add9, 9, Maj9, Min9, Power, Octave.
  - **TONES:** a small switch per tone of the chord (root lit orange): click one to leave it out, e.g. a 7th without its fifth.
  - **SUB:** click for a note under the chord (an octave down); right-click for how far: 5, 7, 12, 17, 19 or 24 semitones.
  - The block's transposition moves the whole chord, so a pattern can be a progression.
- **NOTE SOURCE** (the new NOTES column, right of the pattern):
  - **KEYS:** as before.
  - **FIXED NOTE:** the arp takes the chord you hold and plays from its root alone (in your lowest key's octave), so the pattern's blocks make the tune. One key: that key.
  - **FIXED NOTE +:** the same, and the pattern follows the chord. A pattern is written as if over a minor chord; hold a major one and its minor third, sixth and seventh (+3, +8, +10, in any octave) become major (+4, +9, +11).
- **The RANDOMIZER:**
  - **ROLL** makes a new pattern from chances you set: which notes (by semitones above the key, kept to a **SCALE**: 14 to choose from, notes outside it dim), which octaves (-2 to +2), lengths (1 to 4 steps), and how likely a rest, a slide or a ratchet is, with the velocity's range.
  - **ROLLS** chooses what a roll changes (notes, octaves, lengths, velocities, rests): the rest of the pattern stays, so you can keep a rhythm and roll new notes, or the reverse.
  - Each roll has a **SEED** (shown, with - and +): the same seed and chances always make the same pattern. Undo brings the last pattern back.
  - **SYMMETRY:** the second half of a roll is the first half backwards.
  - **AUTODICE:** a new pattern rolled at the start of every time through, from the pattern written and the chances. It's the same every time you play the song (each pass has its own seed), so a bounce matches what you heard. Not with CHAIN.
- **EXPORT MIDI:** click to save the arp's notes as a MIDI file, or **drag the button onto a track** in your song.
  - It writes what the arp plays over the keys you hold on the on-screen keyboard (none held: C4), at the song's tempo.
  - Length: one time through (CHAIN: each pattern; AUTODICE: four passes).
  - It uses the same note code as the sound, so the file matches. A slide becomes notes that overlap, which most synths glide on.
- **ARP NOTES** trigger, for the LFOs and the mod envelopes (TRIGGER: ARP NOTES): restarted by every note any arp plays. One envelope shared by all notes; it lets go when no arp note sounds.
- **ARPS TOGETHER** (in the NOTES column): every arp counts its steps from the first key held, so an arp started later (a second key zone) comes in on the next step, in time with the others. Off: each arp runs from its own first key, as before.
- **Ours, where the manual says nothing:**
  - Avenger's chord types and scales aren't listed in the manual: these are the common ones.
  - How a held chord is recognised (each held note tried as the root against each chord type: most tones matched, fewest left over; the lowest key wins a tie).
  - The "+" mapping above.
  - The randomizer's chances, its defaults and how SYMMETRY mirrors.
  - That AUTODICE repeats the same passes each time you play.
- **Saved** with the preset and the project; undo covers chords, rolls and the randomizer. Presets from 0.15.0 load unchanged.
- **A new factory preset:** **Chord Stabs** (A35). Hold a chord or one key: a four-chord progression (i, VI, III, VII), stabbed in sixteenths with a sub note on each beat. Our own, not tuned by ear.
- In the tests, from the sound (each note's pitch and level) where it plays:
  - chord types, tones left out, the sub note, chords on each key in turn;
  - FIXED NOTE and "+" over major and minor chords, chord detection;
  - rolls kept to the scale and chances, the same seed giving the same pattern, ROLLS keeping what isn't rolled, SYMMETRY;
  - AUTODICE changing each pass and repeating;
  - an envelope restarted by each arp note;
  - ARPS TOGETHER's later arp waiting for the step;
  - the MIDI file's notes, times, lengths and velocities, and chords in it;
  - saving (and 0.15.0's patterns still reading);
  - the page's layout, lanes and ROLL with undo.

## 0.15.0

Stage 5, part 1: **the ARPEGGIATOR**, modelled on Avenger's (the manual's pages 74-80; our own design and code). A new **ARP** page (in the header, between MOD and PRESETS).

- **Eight arps.** Each oscillator chooses where its notes come from:
  - **OFF** (straight from the keys) or **ARP 1** to **8**. Set it on the oscillator's WAVE page (NOTES: ARP), or with the ARP page's **OSCILLATORS** buttons.
  - So one arp can run a pluck while another runs a bass, and an oscillator left off plays the chord itself.
- **Patterns A to D**, each up to 32 steps. Play the one chosen, or **CHAIN** them (those with blocks, one after another).
- **The blocks**, on a grid (steps across, transposition up and down; octaves orange, the rest amber):
  - click to put one, drag it up or down to transpose it (up to two octaves either way), drag its right edge to make it longer, right-click to delete it;
  - under each: its **VELOCITY** (drag), **SLIDE** (click: it glides into the next block with PLAY's GLIDE time, no new note) and **RATCHET** (click for up to 8 repeats in its length, right-click for fewer);
  - **-1 / +1** move every block a semitone; **START FROM** gives ready-made patterns (every step, eighths, octave bounce, up the scale, trance off-beats, slides, ratchets, long notes, clear).
- **The controls:**
  - **ON**, **MODE**, **SPEED** and **TIMING** (straight, triplet, dotted), **OCTAVES** (1 to 4), **GATE**, **LENGTH** (2 to 32 steps).
  - **MODE:** UP, DOWN, UP/DOWN, DOWN/UP, AS PLAYED, RANDOM, or POLY (every held note on each block).
  - **VELOCITY:** each note's own, the first key's, the last key's or the lowest key's, times each block's.
  - The key zone (**START NOTE** to **END NOTE**: keys outside it don't play the arp's oscillators).
  - **HUMANIZE** (each block late by up to a quarter step, at random), **STRUM** (POLY's notes one after another, over up to half a step).
  - **TRIGGER:** SONG keeps in time with your song while it plays (starting from the first key when it's stopped); KEY starts from the first key, always.
  - **SHUFFLE:** the synth's, shared with the step sequencer.
  - The sustain pedal keeps the arp going after you let go.
- **Timing:** the notes start and stop on their exact samples, wherever they fall in the DAW's audio blocks.
- **Ours, where the manual says nothing:**
  - The manual names UP, POLY and CHORDS: DOWN, UP/DOWN, DOWN/UP, AS PLAYED and RANDOM are the usual others.
  - How far HUMANIZE and STRUM go.
  - With the song playing, a first key waits for the next step (so the arp stays on the beat).
- **Not yet (stage 5b):**
  - CHORDS mode;
  - FIXED NOTE chord detection and the scale-aware "+" mode;
  - the note randomizer;
  - MIDI export;
  - envelopes and LFOs triggered by arp notes;
  - starting every arp together.
- Saved with the preset and the project; undo covers the patterns.
- **A new factory preset:** **Arp Over Pad** (A34). Hold a chord: a pluck arpeggiates through ARP 1 while a pad plays the chord. Our own, not tuned by ear.
- In the tests, from the sound (each note's pitch and level):
  - UP and GATE; every mode and OCTAVES;
  - rests, TRANSPOSE, long blocks, VELOCITY, RATCHET and SLIDE's glide;
  - the chosen pattern and CHAIN;
  - the velocity modes, SHUFFLE, HUMANIZE, STRUM;
  - routing (an unrouted oscillator playing the key under the arp), the arp switched off, the key zone, the sustain pedal;
  - SONG timing;
  - the plugin playing from a fresh start;
  - presets, projects and undo;
  - the page's layout and editing.

## 0.14.0

Stage 4, part 6 (stage 4 complete): **MIDI learn, controller to mod wheel, modulation on the knobs, drag and drop routing, and more for the matrix to move**, modelled on Avenger's (the manual's pages 106-108; our own design and code).

- **The strip above the keyboard:** every modulation source as a chip: LFO 1-4, ENV 1-8, MACRO 1-3 and the two buttons, the wheel, bend, velocity, aftertouch, keytrack, breath, expression, sustain, random, the pitch envelope, the step sequencer.
  - **Drag a chip onto a knob** to route that source to it (at +50%: change it in the MOD page's matrix).
- **The modulation ring:** a knob the matrix moves shows a white ring outside its own, from where the knob is to where the routes can take it.
  - **Right-click a knob:** its routes, each to remove, and MIDI learn.
- **MIDI learn:**
  - Right-click a knob, choose **MIDI learn**, and move a knob or fader on your controller: they're linked. Or drag the strip's **CC** chip (the last controller you moved) onto a knob.
  - A linked knob shows its controller's number beside it. The controller turns it straight away (in the same block of audio), and it's recorded as automation.
  - The links are kept with the project. **SETTINGS** lists them, each with a button to remove it, and has **SAVE AS DEFAULT** (every new PR7-K starts with them), **EXPORT**, **IMPORT** and **CLEAR ALL**.
  - One controller per knob and one knob per controller: linking either again moves the link.
- **Controller to mod wheel:** the **MW** switches on aftertouch, breath, expression and sustain make that controller drive the mod wheel too, so every sound made for the wheel follows your pedal or breath (whichever is higher, the wheel or the controller). They stay set when you change presets.
- **More the matrix can move:**
  - **SKEW** and **PINCH**. A note moved by the matrix works out its own curve every 16 samples, from curves worked out ahead at 65 settings of each. It's within a hair of the exact curve: the difference measured 66 to 72 dB down.
  - The shapers' **EQ** bands (gain, frequency, Q of both): a modulated note works out its own EQ.
  - The PITCH module's **RANGE** and **KEYTRACK**.
  - TRAVEL's **STRENGTH** and **PHASE**.
  - The step sequencer's **VOL MIX**.
  - Sounds that don't use them are exactly as before.
- **Not movable** (why, honestly):
  - **FFT SWEEP, FLIP and VSTRENGTH:** each new setting rebuilds the oscillator's tables in the background, which takes milliseconds. Too slow to follow an LFO, and per note it would need a table for every note.
  - **The LFOs', envelopes' and step sequencer's own speeds and shapes:** these are worked out before the routes, or once for every note. Moving them needs a deeper change, offered for later.
- **CPU:** SKEW moved by an LFO on every note of a 14-saw chord adds about half a point here.
- In the tests:
  - every new destination routed against the same value simply set (the same sound);
  - SKEW's curve accuracy;
  - the expression pedal driving the wheel's route;
  - MIDI learn (learning, turning, moving a link, the project, the default file, forgetting);
  - dropping a source and a controller on knobs;
  - the ring's range;
  - removing a route;
  - the strip's layout;
  - SETTINGS' list;
  - CPU.

## 0.13.0

Stage 4, part 5: **TRAVEL**, each oscillator's own movement through its wavetable, modelled on Avenger's wavetable envelope, pattern editor and strength editor (the manual's pages 48-51; our own design and code). It's on the oscillator panel's new **TRAVEL** page, separate for each of the 8 oscillators. It moves an oscillator playing a WAVETABLE.

- **The envelope (ENV):** a path through the table, drawn over one cycle: bottom is the first frame, top the last.
  - Double-click to add points, drag lines to curve them; its ends don't have to meet.
  - A new one is a straight ramp from the first frame to the last.
- **The pattern (SEQ):** up to 16 steps, each a SPEED period long, or two. Each plays the envelope its own way:
  - **x** (normal): the whole envelope, 1/2 to 16 times in the step;
  - **t** (trigger): its first part, restarted that many times;
  - **PP** (ping pong half): up its first half and back;
  - **R** (reverse) and **U** (flip, upside down);
  - **S** (silence): the oscillator goes quiet for the step (a millisecond's fade, so it doesn't click);
  - **H**, **M**, **L**: straight to the last, middle or first frame.
  - Drag a step up or down for more or fewer iterations, right-click it for its mode and length, double-click to make it one or two periods long.
- **The strengths (MOD):** under each step, a curve for how far that step moves (start, an optional middle point, end, bent).
  - Drag its left, middle or right; shift-drag bends it; double-click adds or removes the middle point.
- **The controls:**
  - **EDITORS** (Env, Env+Seq, Env+Seq+Mod).
  - **TRIGGER** (Voice, First Note, Last Note).
  - **MODE** (the envelope's: Loop, Ping Pong, One Shot) and **PATTERN** (the pattern's, the same three).
  - **STEPS**, **PHASE** (where it starts), **FLIP**.
  - **STRENGTH** (-100% to +100%), **VELOCITY** and its **VEL CURVE** (softer notes travel less far), **SMOOTH** (slows its moves, up to half a second).
  - **SPEED:** a note length at your song's tempo (1/4 to start) or **FREE** in cycles a second.
- **How it moves INDEX:** the frame played is INDEX + STRENGTH x the envelope (H, M and L set it outright). The INDEX knob, and the matrix routes on it, still work on top.
- **Our choices** (the manual doesn't give these):
  - an envelope cycle (or a step) is one SPEED period;
  - a step's iterations divide its own length;
  - PING PONG on the pattern runs it backwards, steps and all;
  - SMOOTH is up to 500 ms.
  - Avenger's fourth trigger, "global first", is the same as FIRST NOTE here: PR7-K's oscillators don't have key zones (yet).
- Saved with the preset and the project; unlike Avenger's editors, undo covers all three; its knobs can be automated.
- **A new factory preset:** **Talking Bass** (A33). The Vowels table moved by an eight-step pattern in sixteenths: sweeps, quick retriggers, a reverse, a jump to the last vowel, a silent step. Our own, not tuned by ear.
- **CPU:** TRAVEL is worked out every 16 samples per note: 16 travelling wavetable oscillators add about 0.3% of a core here.
- In the tests, measured on a two-frame table (a sine and its octave, so the octave's share is where in the table the note is):
  - the envelope's ramp and drawn shapes;
  - STRENGTH with INDEX, FLIP, PHASE, the three modes, FREE speed;
  - every step mode, iterations (2 and 1/2), SILENCE, a two-period step;
  - MOD's strength curve;
  - VELOCITY;
  - SMOOTH;
  - VOICE, FIRST NOTE and LAST NOTE with two notes;
  - the plugin moving a factory table from a fresh start;
  - presets, projects and undo;
  - the page's layout and its drags and clicks;
  - CPU.
- Not checked here: how it sounds (I can't listen).

## 0.12.0

Stage 4, part 4: **the STEP SEQUENCER** (the trance gate), modelled on Avenger's (our own design and code). It's on the MOD page, under the new **STEP** tab.

- **The steps:** up to 32 blocks.
  - Click a step to set its height; drag across to draw several.
  - Right-click a step to delete it (a rest).
  - Click the arrow under a step to link it to the next: the gate stays open from one to the other, moving to each one's height.
  - The line over the steps is the gate as it will play, so you can see GATE, CONTOUR, DECAY and SHUFFLE change it.
  - **START FROM:** an every-step trance gate, off-beats, on the beats, 3 + 3 + 2, accents, a rise, a fall, long and short (linked), a stereo ping-pong.
- **The controls:**
  - **ON:** the trance gate on the volume. **VOL MIX** sets how deep it cuts (100%: silence between steps).
  - **SPEED** (a step's length, 8 bars to 1/64) and **TIMING** (straight, triplet, dotted), at your song's tempo.
  - **TRIGGER:**
    - SONG (the default) stays in time with your song while it plays, and starts from your first note when it's stopped.
    - VOICE gives every note its own gate, from its start.
    - FIRST NOTE and LAST NOTE work as on the LFOs.
  - **MODE:** MONO, or STEREO with two rows (the top lane for the left channel, the bottom for the right), and **WIDTH** from fully apart to the same.
  - **LENGTH** (2 to 32 steps), **GATE** (how much of each step it's open), **CONTOUR** (soft edges, up to half a step), **DECAY** (each block fades out).
  - **DELAY** and **FADE IN** (from each note's start), and the key zone (**START NOTE** to **END NOTE**: other notes are left alone).
  - **SHUFFLE:** a swing. Every second step starts late, up to half a step (75% swing). It's the synth's shuffle: the arpeggiator and drums will share it when they come.
- **A matrix source, STEP SEQ** (0 to 1): the steps can move any knob, with or without the gate on the volume.
- **Our choices** (the manual doesn't give these numbers):
  - the edge is a raised-cosine fade;
  - CONTOUR 0 still has a 0.5 ms edge, so a hard gate doesn't click;
  - DECAY is the time to fall 60 dB;
  - SHUFFLE moves a step up to half a step;
  - in STEREO the matrix hears the two rows' average.
- Saved with the preset and the project; undo covers the steps; its knobs can be automated.
- **A new factory preset:** **Trance Gate** (A32). A wide supersaw cut in sixteenths: accents on the beats, off-beats bouncing left and right, a long linked step closing each bar, the filter opening on the loud steps. Our own, not tuned by ear.
- **CPU:** a step sequencer on each of 8 notes of a 14-saw chord adds well under 1% of a core here.
- **A test fix:** the shaper CPU test now keeps the fastest of three timings. A busy build machine had failed 0.11.0's first build on it; the limit is unchanged.
- In the tests:
  - the gate open for GATE of each step and shut for the rest;
  - heights, deleted and linked steps;
  - VOL MIX, LENGTH, CONTOUR's edge, DECAY's fall;
  - SHUFFLE's late steps, triplet and dotted steps;
  - STEREO's rows and WIDTH;
  - DELAY, FADE IN and the key zone;
  - SONG following the song's beats, and VOICE, FIRST NOTE and LAST NOTE with two notes;
  - STEP SEQ as a matrix source;
  - the plugin gating from a fresh start and keeping the steps through presets, projects and undo;
  - clicks in the editor;
  - the tab's layout;
  - CPU.
- Not checked here: how it sounds (I can't listen).

## 0.11.0

Stage 4, part 3: **the PITCH module**, modelled on Avenger's (our own design and code). It's on the MOD page, under the new **PITCH** tab.

- **The pitch envelope:** a multipoint envelope on the oscillators' pitch, drawn and edited like the modulation envelopes.
  - Its middle line is no change; **RANGE** (up to ±24 semitones) is how far its top and bottom go.
  - **ON**, **MODE** (one shot, sustain, sus jump, loop, ping pong and their +REL versions), **SPEED** (x0.1 to x10), **STEPS** (stepped, for arcade and FX sounds), **FLIP**.
  - **FOLLOWING IT:** which oscillators it moves (all to start with). In Avenger an oscillator is routed to a pitch module; here each has a switch.
  - It's also a source in the matrix, **PITCH ENV**, even with the envelope itself off.
  - **START FROM:** a drop, a kick-drum drop, a rise, a fall away, arpeggio steps, a wobble.
  - A new sound starts with a short drop (+6 semitones to none in 150 ms), switched off.
- **KEYTRACK:** how far the pitch follows the keys, from middle C. 100% is normal; 0% plays every key as middle C; -100% turns the keyboard upside down.
- **BEND LAG:** smooths the pitch wheel (and its automation), so jumps glide.
- **GLIDE CURVE:** the glide's path.
  - 0 is the straight glide as before (unchanged, sample for sample).
  - Below 0 it gets most of the way at once and settles (the manual's siren-like swoop); above 0 it starts slowly.
  - GLIDE's time and modes stay on the PLAY panel.
- **GLIDE SPLIT:** notes below this one never glide and aren't glided from, so a bass line can sit under a gliding lead (the manual's "split zone").
- Saved with the preset and the project; undo covers the pitch envelope's points; its knobs can be automated.
- **A new factory preset:** **Zap Bass** (A31): a fast two-octave pitch drop on each note. Our own, not tuned by ear.
- In the tests:
  - the pitch envelope moving a note by the right number of semitones over time;
  - RANGE, FLIP, STEPS;
  - an oscillator not following it staying put;
  - KEYTRACK at 0%, 50% and -100%;
  - BEND LAG easing a jump;
  - GLIDE CURVE's path, and CURVE 0 identical to before;
  - GLIDE SPLIT;
  - PITCH ENV as a matrix source;
  - the plugin playing the envelope from a fresh start and keeping it through presets, projects and undo;
  - the tab's layout.
- Not checked here: how it sounds (I can't listen).

## 0.10.0

Stage 4, part 2: **8 modulation envelopes** and **3 drawn LFO shapes**, modelled on Avenger's multipoint envelopes (our own design and code).

- **The MOD page has a new layout:** a wide **MODULATORS** panel on top with tabs **LFO 1-4**, **ENV 1-8** and **SHAPE 1-3**. The macros and the matrix are below it.
- **The multipoint editor** (for envelopes and shapes alike):
  - drag a point to move it;
  - drag a line up or down to curve it;
  - double-click empty space to add a point, or double-click a point to delete it;
  - right-click a point for its menu: delete it, put **SUSTAIN** (S) there, or put the **LOOP** points (L1 and L2) there.
  - Up to 64 points.
  - **START FROM** gives ready-made shapes to begin from:
    - envelopes: ADSR, ramps, pluck, swell, gate, wobble;
    - LFO shapes: triangle, ramps, square, steps, bounce, spike.
- **Modulation envelopes** (sources **ENV 1-8** in the matrix):
  - **MODE**, as the manual describes them:
    - **ONE SHOT:** once through, then it holds the last point.
    - **SUSTAIN:** holds at S while the key is down; let go earlier and it jumps to S.
    - **SUS JUMP:** the same, but it jumps to where the level matches, so nothing jumps.
    - **LOOP:** round L1 to L2 for ever.
    - **LOOP+REL:** loops while the key is down, then runs on to the end.
    - **PING PONG** and **PINGPONG+REL:** back and forth instead of round.
  - **TRIGGER:** **VOICE** (every note its own), **FIRST NOTE**, **LAST NOTE**. The arpeggiator and drum sequencer triggers come with those stages.
  - **SYNC:** times in beats of your song instead of seconds.
  - **SPEED** (x0.1 to x10), **STEPS** (stepped, for arcade and FX sounds), **FLIP**.
  - **OFFSET:** the level counted as zero; at 50% it pushes both ways, as the manual's "bipolar" offset does.
- **Drawn LFO shapes:** choose **CUSTOM 1, 2 or 3** as any LFO's WAVE to play the shape drawn on that SHAPE tab. Its two ends are kept level, so it loops without a click.
- Envelopes and shapes are **saved with the preset** (and the project), and undo covers them. Their knobs (MODE, SPEED...) can be automated.
- A modulator nothing uses costs nothing. The test chord with six routes per note still costs what it did.
- **Not yet:**
  - The manual says the drawn shapes can also drive the oscillators' vibrato and FM. Here they drive the LFOs only; vibrato and FM can follow in a later part.
  - Avenger's envelope "scale" control: a route's AMOUNT does that job here.
- **Two new factory presets:**
  - **Gated Pad** (A29): a looping, synced envelope chopping a pad in time.
  - **Swell Lead** (A30): a multipoint envelope on the filter, and a drawn bounce wobbling the pitch.
  - Our own, not tuned by ear.
- In the tests:
  - curved and straight lines;
  - every mode stepped through, with its release;
  - SPEED, SYNC, STEPS, FLIP, OFFSET;
  - an envelope moving a note's pitch exactly as drawn;
  - VOICE against LAST NOTE measured as level;
  - a drawn shape playing as an LFO;
  - presets, projects and undo;
  - the editor's mouse actions.
- Not checked here: how it sounds (I can't listen).

## 0.9.0

Stage 4, part 1: **modulation**: the MOD MATRIX, 4 LFOs, macros and your keyboard's controllers, modelled on Avenger's (our own design and code). Everything else in stage 4 (modulation envelopes, the pitch envelope, the step sequencer, the wavetable travel envelope, MIDI learn) plugs into this matrix.

- **The MOD page** (the new **MOD** tab beside SYNTH):
  - **LFO 1 to 4**, each with a picture of its wave:
    - **WAVE**: sine, triangle, saw up, saw down, square, S&H (a random level each cycle), smooth random.
    - **SYNC**: FREE (RATE in Hz) or locked to your song's tempo in note LENGTHS from 8 bars to 1/64, straight, **triplet** or **dotted**.
    - **TRIGGER**: **VOICE** (every note its own LFO, starting with the note), **GLOBAL** (one for all, always running, in step with the song's beats when it plays), **FIRST NOTE** (restarted when you play with no other key down), **LAST NOTE** (restarted by every note).
    - **PHASE**, **OFFSET** (moves the wave up or down and fits it in: at +100% it only ever pushes up), **DELAY**, **FADE IN**, **ONE SHOT** (once through, then it holds: an envelope).
  - **MACROS**: three knobs (double-click a name to rename it, saved with the preset) and two buttons. They're DAW parameters, so you can automate them or map hardware knobs to them.
  - An on-screen **MOD WHEEL**, for trying mod wheel routes without a keyboard.
  - **The MOD MATRIX**: up to 64 routes. Each: **ON**, a **SOURCE**, a **DESTINATION**, an **AMOUNT** (-100% to +100% of the knob's travel), **+/%**, **LAG** and **CURVE**.
    - Sources: the LFOs, macros and buttons, **mod wheel, pitch bend, velocity, aftertouch** (channel and per note), **keytrack, breath, expression, sustain pedal** and **random** (a new value for each note).
    - **+** adds the amount to the knob; **%** moves it by a share of the travel it has left, so it always reaches the end exactly at 100% (as the manual describes).
    - **LAG** slows the source down, smoothing jumps (a stepped LFO, a pressed button).
    - **CURVE** bends the source: below 0 it does most of its work early, above 0 late. (Avenger draws a curve per route; ours is a knob.)
    - Several routes to the same knob add up.
- **Every note is modulated on its own:** a velocity or a VOICE LFO moves each note's knobs separately, worked out every third of a millisecond.
- **Destinations:** every knob the synth follows live while a note plays (the oscillators' level, pan, pitch, shape, wavetable index, noise, sub, SYNC/FM/AM, unison, vibrato and the FFT editor's LP/HP; the filter; the shapers' DRIVE, MIX and OUTPUT; the AMP's volume and pan).
  - Not yet: SKEW and PINCH (their curve is built ahead of time), the FFT editor's SWEEP, FLIP and VSTRENGTH, and the shapers' EQ bands (both worked out ahead too), menus and switches. Those need changes inside the engine; I'll offer them later.
- **Saved with the preset** (and the project), and undo covers the matrix. Routes are stored by name, so presets keep working as later versions add sources and destinations.
- **CPU:** six routes on every note of the test chord cost about as much as none (4.7% against 5.1% of a core: within measuring noise). A sound with no routes runs exactly as before.
- **Three new factory presets:**
  - **Wobble Bass** (A26): a synced LFO on the filter.
  - **Mod Wheel Pad** (A27): the wheel opens the filter and adds vibrato.
  - **Velocity Keys** (A28): velocity on the filter and a shaper, and a TONE macro.
  - Our own, not tuned by ear.
- In the tests:
  - the LFOs measured as pitch: a 2 Hz square moving a note exactly 100 cents at the right times, synced and dotted rates, PHASE, OFFSET, DELAY, FADE IN, ONE SHOT;
  - the trigger modes measured as level;
  - every source;
  - + and %, CURVE, LAG, routes adding up;
  - velocity brightening the filter;
  - the plugin keeping the matrix through presets, projects and undo;
  - the page's layout and editing a route;
  - CPU.
- Not checked here: how it sounds (I can't listen).

## 0.8.0

Stage 3, part 5: **the SHAPER**, a distortion on each note, modelled on Avenger's shaper section (our own design and code). This finishes stage 3.

- **Where it is:** the FILTER panel now has tabs: **FILTER**, **SHP 1**, **SHP 2**, **SHP 3**, **SHP 4**. Each tab's light is on while that filter or shaper is.
- **What each shaper has**, as the manual describes it:
  - **MODEL** and **DRIVE** (up to +36 dB into the distortion; the level is kept about the same, so more drive means more grit, not just louder). **DRIVE VEL**: softer notes are driven less.
  - **Two EQ bands before the distortion** (GAIN, FREQ, Q each; at 0 dB a band is off): boost a band and that part distorts first.
  - **EQ SPLIT**: band 1 on the left channel only and band 2 on the right only, so the two sides distort differently and the sound gets much wider.
  - **PLACE**: before the filter (the filter then tames the buzz) or after it. Up to 4 shapers, run in number order on each side of the filter.
  - **OSCILLATORS 1 to 8**: which oscillators go through it. All of them are ticked to start with, so switching a shaper on is heard at once; untick the ones you want clean.
- **Ours, not Avenger's:**
  - **The 10 models** (the manual doesn't list Avenger's): SOFT, SMOOTH and CUBIC round off gently; HARD clips flat; TUBE and DIODE lean to one side (warmer, with even harmonics); SINE FOLD and TRI FOLD fold the wave back on itself (metallic); RECTIFY flips the bottom half up (an octave up); HALF RECT cuts it off.
  - **MIX** (below 100%: the clean and distorted sound together) and **OUTPUT**. The manual lists neither.
- **Each note is distorted on its own** (as on Avenger, "on an oscillator level"), so chords stay clean of the harsh tones you get distorting several notes at once. Oscillators on different routes each get their own filter and shapers, so a clean oscillator stays clean beside a distorted one (tested: playing both is exactly each alone, added).
- **Clean at the top:** distortion makes harmonics far above the note, and those past the top of what the sample rate can hold fold back down as harsh, out-of-tune tones. Each shaper runs at twice the sample rate, with the anti-aliasing the filter's DRIVE uses on top. Measured on a hard-driven 1.76 kHz tone: folded noise about -55 to -65 dB, against -26 to -32 dB for a plain distortion.
  - Two costs: half a millisecond of delay through a shaper (its MIX's clean sound is delayed to match), and a very gentle top roll-off from the anti-aliasing (-0.5 dB at 10 kHz, -1.6 dB at 18 kHz).
  - The FOLD models, pushed hard on high notes, still make more harmonics than this can hold. Use them lower down, or with less DRIVE, for the cleanest result.
- **CPU:** a shaper costs nothing while it's off. On the test chord (8 notes, 2 supersaws of 7 copies, through the filter): 4.5% of a core with none, 9.3% with one, 15% with two.
- **Your old sounds are untouched:** with no shaper on, the synth's output is identical, sample for sample, to 0.7.0 (checked on a test sound with three oscillators, a driven filter and chords).
- **Changing MODEL while a note plays** switches the curve at once, so it can click, like switching any waveform.
- **Two new factory presets:** Tube Bass (A24) and Wide Fold Lead (A25, EQ SPLIT). Our own, not tuned by ear.
- In the tests: every model's maths, harmonics (SOFT odd only, TUBE and DIODE adding even ones, RECTIFY an octave up), level kept as DRIVE rises, aliasing against a plain distortion for every model, the oversampling's flatness and delay, the EQ bands against their picture, SPLIT, routing, separate paths, PLACE, DRIVE VEL, MIX, OUTPUT, saving, the page's layout and CPU. Not checked here: how it sounds (I can't listen).

## 0.7.0

Stage 3, part 4b: **FREEFORM** (draw a wave by hand) and **the resampler** (choosing how a long sample is cut into wavetable frames), both modelled on Avenger's (our own design and code).

- **FREEFORM**, a new WAVE choice, and **the DRAW page** (each oscillator: WAVE, SHAPE, FM, FFT, **DRAW**, VOICES): drag to draw one cycle of the wave; hold **SHIFT** for a straight line. Drawing switches the oscillator to FREEFORM so you hear it straight away. The thin line is what you drew, the bright one what plays.
  - **START**: begin again from a flat line (Avenger's start), or a sine, saw, square or triangle to change.
  - **SMOOTH A** and **SMOOTH B** round off sharp corners (sharp corners are what sound bright and buzzy): A before **SPLIT**, B after it (SPLIT at 100%: A everywhere).
  - **EDGE** joins the end of the cycle back to its start, so there's no jump (a click on every cycle, heard as buzz). Its modes: **ADAPT** moves both ends to meet in the middle, **ZERO** fades them to silence, **SYMMETRY** blends the wave with its mirror image.
  - **NORMALIZE** makes it as loud as it can go without clipping (off: as loud as drawn).
  - **WAV** exports the cycle as it plays (2048 samples), to load anywhere as a wavetable.
  - It plays as cleanly as the basic waves (no aliasing, high up included), and everything else works on it: unison, SHAPE, SYNC / FM / AM, and the FFT editor.
  - Saved with the preset and the project; undo takes back each stroke.
  - **What's ours, not Avenger's:** the smoothing and edge maths are our own guesses at what the manual describes; the controls are as the manual lists them.
- **The resampler:** loading a WAV, AIFF or FLAC that's longer than one cycle (from TABLE's menu or by dropping it on the oscillator) now asks how to cut it:
  - **Frame length:** as the file says (if another wavetable synth marked it), or 256 to 4096 samples, or **the note it's played at** (each frame is one cycle of that note: load a sustained C2 and set C2, and every frame is exactly one cycle, so it plays in tune with no buzz).
  - **Which frames:** one after another, every 2nd / 3rd / 4th, or 16 to 256 spread evenly through the file.
  - **Start** and **End**: just a part of the file.
  - Files of one cycle or less load straight away, as before.
- **A new factory preset:** Drawn Growl (A23), a bass from a hand-drawn cycle. Our own, not tuned by ear.
- In the tests: a drawn sine plays one harmonic and a drawn saw a saw's; SMOOTH takes the high harmonics away, and SPLIT gives each half its own; each EDGE mode closes the jump; saving; no aliasing at C7; the plugin playing the drawing and keeping it through presets, projects and undo; the FFT editor on a drawing; the resampler cutting by note, every nth, spread and part; drawing on the page with the mouse. Not checked here: how it sounds (I can't listen), and the resampler's question window itself (it opens on its own, so the screenshots can't show it).

## 0.6.0

Stage 3, part 4a: **the FFT editor**, modelled on Avenger's (our own design and code). **This release also brings 0.5.0's SYNC, FM and AM** (the FM page: see 0.5.0's notes in the changelog), which didn't publish on its own: one older test, which hears random choices, failed on Windows. The tests now make the same random choices every time, on every computer.

- **The FFT page** (each oscillator: WAVE, SHAPE, FM, **FFT**, VOICES): draw how loud each of the wave's first 256 harmonics is, from +24 dB down to gone. Drag to draw; hold **SHIFT** for a straight line from where you started. The wave's own harmonics are drawn faintly behind, and what comes out over them.
  - Three views, as Avenger's: **FREE** (each octave the same width), **HARMONIC** (the first 24 harmonics as wide bars, each named by the interval it makes with the note: root, octave, fifth, third, b7..., and one bar for all the rest; our layout) and **BIN** (all 256 side by side).
  - **RANDOM** (every harmonic a random level, leaning towards cuts so it stays usable) and **RESET**.
  - **SWEEP** moves your drawing up or down the harmonics (up to 4 octaves): phasing and morphing sounds. **FLIP** turns it upside down (cuts become boosts).
  - **LP** and **HP** take away the harmonics above (or below) a given one: a filter that follows the note exactly, and **SLOPE** makes it a gentle shelf instead of a steep cut.
  - **VSPEED** and **VSTRENGTH** make the harmonics pulse, each swelling and fading at its own depth, some against the others.
  - Works on every wave, wavetables included (INDEX still moves through the edited frames). The wave picture shows the edited wave, marked (FFT).
- **How it stays light:**
  - Your drawing, SWEEP and FLIP are baked into a rebuilt copy of the wave, in the background (about a millisecond for a basic wave, a few dozen for a wavetable), so playing an edited wave costs what playing a wavetable does: the test chord, 3.3% of a core against 3.1% plain.
  - LP, HP and SLOPE are live instead, so they can move as fast as you like (and take an envelope once stage 4's modulation is in). The test chord costs about 15% with LP on.
  - VSPEED's pulsing swings between two rebuilt copies: about 24% with LP, HP and pulsing all on.
  - One thing to know: while you drag SWEEP, the rebuilt wave follows a few times a second rather than instantly (a wavetable's rebuild takes longest). LP and HP have no such lag.
- **Your curves are saved** with the preset and the project, and undo covers them.
- **Two new factory presets:** Hollow Reed (A21: every even harmonic drawn out) and Spectral Shimmer (A22: pulsing harmonics). Our own, not tuned by ear.
- In the tests: the curve, SWEEP and FLIP exact; a cut harmonic gone and the rest where they were; a flat curve the same as the plain wave (every harmonic within 0.05 dB); LP and HP cutting at the right harmonics, blending between, SLOPE's shelf, and no aliasing; the pulsing swinging as set; the plugin building in the background and keeping curves through presets, projects and undo; the page's layout; CPU. Not checked here: how it sounds (I can't listen).

## 0.5.0

(Not published on its own: its Windows build failed one older test. Everything here is in 0.6.0.)

Stage 3, part 3: **SYNC, FM and AM**, modelled on Avenger's (our own design and code). Each oscillator has a new **FM** page, between **SHAPE** and **VOICES**.

- **SYNC**: a copy of the wave restarted at the start of every cycle of the note, running faster, from the note's own pitch up to 5 octaves above: the classic tearing "sync" sound. **MODE**: **PURE** (the copy alone), **ADD** (the copy with the wave), and **PURE WIN** / **ADD WIN**, which fade the copy in and out each cycle so there's no hard edge (smoother, more vocal).
- **SYNC ENVELOPE**: SYNC's own little envelope, as on Avenger: **ENV** (how far it sweeps SYNC up, or down, from each note's start), **LENGTH** (50 ms to 3.5 s to fall back) and **CURVE**.
- **FM**: the wave read ahead and behind as a modulator swings (phase modulation, as most "FM" synths do it). **SOURCE**: a sine, triangle, saw or square at **RATE** times the note, or **another oscillator**, which then only modulates and isn't heard itself (as on Avenger, "real FM").
- **AM**: the wave's level swung by the modulator (**SHAPE**); at 100% it's ring modulation.
- **The modulator: RATE** and **GRID**, Avenger's eight: **FREE** (1/16 to 16 times the note), **HARMONIC** (octaves and fifths), **SEMI** (semitones), **OCTAVE**, and octaves with a minor third, major third, fourth or fifth. The grids step from 1 (the middle of the knob) up to 16 times the note. **LOCK** starts the modulator in step with the wave on every note, so every note sounds the same; off, each starts anywhere. The display under the controls shows the result and the ratio RATE has landed on.
- **Kept clean without oversampling**, measured on a saw at A5 (880 Hz), loudest between its harmonics: SYNC -51 dB (WIN -93), FM -119 dB, AM -116 dB, where doing it the plain way leaves -13 to -33 dB. Avenger's FM has four quality modes, the cleanest of which oversamples (its manual warns it's CPU-heavy); ours has one, which reads band-limited tables chosen with room for FM's side tones. Its table-based FM modes aren't built: tell me if you hear FM getting harsh up high and I'll add one.
- **CPU:** nothing at all until you turn SYNC, FM or AM up. The supersaw test chord (2 oscillators x 7 copies x 8 keys) took about 3% of one core plain, 9% with SYNC, 12% with AM, 14% with FM and 19% with all three. Your computer will differ.
- **Three new factory presets:** Sync Sweep (A18), FM Bell (A19, oscillator 2 modulating oscillator 1) and Ring Mod (A20). Our own, not tuned by ear.
- In the tests: SYNC at twice the note is exactly the octave, at 2.5 times only the note's harmonics; ADD half and half; the WIN modes never jump; the envelope sweeps from far up back to the note; FM matches the textbook formula sample for sample (within 1%), from a shape and from another oscillator (which isn't heard); AM at full gives just the sum and difference tones, at half the right mix; the grids' ratios; LOCK makes every note the same; how much less folds back than the plain way; CPU; the FM page's layout. Not checked here: how it sounds (I can't listen).

## 0.4.0

Stage 3, part 2: **SHAPE**, bending each oscillator's wave while it plays, modelled on Avenger's shape controls (our own design and code: the manual says what each does, not how). Each oscillator has a new **SHAPE** page, between **WAVE** and **VOICES**.

- **BEND: SKEW** squashes one side of the wave and stretches the other (right of centre the left side, left of centre the right side): the rounded, buzzy sound of a "phase distortion" synth. **PINCH** zooms into the middle of the wave (right, smoothing it there and sharpening its edges) or out of it (left).
- **FORMANT** plays the wave faster with a gap after it (left, up to 8x), which gives a fixed, vocal resonance that stays put as you play up and down; or slower (right, up to 4x), so only its start fits in each cycle. Its **MODE** says what happens where the wave is cut: **CUT** leaves a hard edge (a buzzy click, as the manual describes Avenger's), **FADE** fades its end to silence, **X-FADE** fades both ends, **X-FADE 2** fades its end into its start, so it never jumps. The default is FADE (our choice).
- **CRUSH** for lo-fi: **RATE** holds the wave in steps (down to 3 a cycle), **BIT** rounds it to fewer levels (down to a square), **BOTH** does both.
- Works on every wave, wavetables included, and on unison copies and chord notes. The oscillator's wave picture shows the bent wave; the SHAPE page also shows the plain and the bent wave side by side, large.
- **Our names:** SKEW and PINCH are what Avenger calls XCITE side and mid (that's its own name, so not used here). Tell me if you'd like other names. The four FORMANT modes are our reading of the manual's short description.
- **Kept clean without oversampling** (what makes Avenger heavy):
  - SKEW and PINCH bend the wave with curves that are smooth all the way round, and read a table level with room for how much faster they play parts of the wave. Measured at A5 (880 Hz) on a saw: nothing between its harmonics above -116 dB, where doing it the plain way leaves -22 to -32 dB.
  - FORMANT and CRUSH make hard edges on purpose. Each edge is smoothed over the two samples around it, the way a clean edge would be. At A5: FORMANT 43 to 61 dB down, CRUSH 43 to 46 dB down, 8 to 18 dB cleaner than the plain way. Near the top of the keyboard (E7) hard edges are harder to keep clean (a cut saw is about 35 dB down there): CUT's clicks are the sound it's meant to make, and the fades are cleaner.
- **CPU:** nothing at all until you turn a SHAPE control. A supersaw chord of 2 oscillators x 7 copies x 8 keys took about 3% of one core plain, 6 to 10% with one SHAPE control on, and about 19% with SKEW, FORMANT and CRUSH all on at once. Your computer will differ.
- **Three new factory presets:** Formant Vox (A15), Phase Bass (A16) and Crushed Keys (A17). Our own, not tuned by ear.
- In the tests: SKEW moves a sine's peak (earlier or later), PINCH makes its middle gentler or steeper, FORMANT plays it faster with silence after (or only its first part), each MODE's edges (only CUT jumps), RATE's 3 steps a cycle, BIT's square (its 3rd harmonic at a third, no 2nd), the curves smooth and never running backwards, how much less folds back than the plain way, wavetables and copies bent too, and the CPU figures. Not checked here: how it sounds (I can't listen).

## 0.3.0

Stage 3, part 1: **wavetables**, modelled on Avenger's wavetable oscillator (our own design and code). Stage 3 comes in parts, each its own release: next are the wave-bending controls, then sync, FM and AM, then the FFT and freeform editors, then the shaper.

- **WAVETABLE**, a new choice in each oscillator's **WAVE** menu: a row of up to 256 single-cycle waves ("frames") that **INDEX** moves through, morphing the sound as it goes.
  - **TABLE** (in place of WIDTH) chooses the table: one of ours, or **Load WAV file...** to load your own (WAV, AIFF or FLAC). You can also drop a file straight onto the oscillator panel.
  - **INDEX**: where in the table. **MODE**: **SMOOTH** blends between neighbouring frames, **STEPPY** jumps from one to the next. **FRAMES**: how many of the table's frames INDEX moves through, spread evenly from the first to the last (fewer makes broader, simpler steps).
  - The wave picture shows the frames stacked from front to back, with the one INDEX points at drawn bright, and the table's name and frame number above.
  - Unison, vibrato, the chorder, the sub and noise all work with wavetables as with the other waves.
- **Ten factory tables of our own** (generated, not copied from anyone's): Analog Morph (sine, triangle, saw, square), Pulse Width, Harmonic Rise (harmonics added one by one), Vowels (a sung "ah eh ee oh oo"), Hard Sync, Wavefold, FM Sweep, Bit Steps, Comb Sweep and Organ Stack.
- **Your own tables:** a file written by another wavetable synth is cut into frames the size it says (the "clm" marker most of them write). Otherwise a short file (4,096 samples or fewer) is taken as a single cycle, and anything longer is cut into frames of 2,048 samples, the size most wavetable packs use. Files with more than 256 frames keep 256, spread through the file. Avenger's own tables can't ship with PR7-K, but any WAV wavetable you have will load.
- **Saved with your sound:** a loaded table is kept inside the preset and the DAW project (16-bit, compressed: a 64-frame table adds about 330 KB), so it plays the same on another computer even without the file. Undo covers loading and changing tables too.
- **No aliasing, no extra CPU for it:** every frame is stored at the same 28 brightness levels as the saw, so a wavetable stays clean right up the keyboard with no oversampling (measured: a very bright frame at 2.6 kHz is 96 dB down between its harmonics). A wavetable supersaw chord (2 oscillators x 7 copies x 8 keys) took about 3.4% of one core in the tests, against 2.5% for the same chord with saws. Tables take memory instead: about 16 MB for a 64-frame table (64 MB for a full 256-frame one), built when you choose it.
- **Three new factory presets:** Vowel Pad (A12), Sync Lead (A13) and Bit Bass (A14). Our own, not tuned by ear. Nothing moves INDEX by itself yet: modulation is stage 4, so for now INDEX is a knob to set or automate from your DAW.
- Not in this part: Avenger's wavetable envelope and step pattern that move INDEX (they're modulators, so they come with stage 4), and its resampler options for loading long samples at a chosen root note (with the FFT editor, part 4).
- In the tests: each frame keeps its own harmonics, each level only the harmonics it's allowed, INDEX picks and blends frames at the right levels, SMOOTH, STEPPY and FRAMES, INDEX moving without clicks, every factory table, cutting files into frames, saving and loading, and the plugin keeping a loaded table through the project, presets and undo. Not checked here: how it sounds (I can't listen).

## 0.2.0

Stage 2: **unison and the chorder**, modelled on Avenger's V-Saw and Chorder (our own design and code). Each oscillator has a new **VOICES** page: switch between **WAVE** and **VOICES** at the right of the oscillator tabs.

- **UNISON** (the "supersaw"): up to 7 copies of each note.
  - **VOICES** (2 to 7, the note itself included) and **MIX** (the extra copies' level). At MIX 0 it's off and costs nothing: the sound is exactly as before (tested sample for sample).
  - **DETUNE**: how far apart the copies are tuned; the value shows how far the outer copies are from the note, up to a semitone. It's squared, so the low end of the knob gives fine control for subtle thickening. The copies sit evenly either side of the note (for 7: a third, two thirds and all of the detune, up and down).
  - **SPREAD**: how wide across the stereo field, the sharp copies one way and the flat ones the other.
  - **OCTAVES**: stacks the extra copies up to 3 octaves above the note, in turn.
  - Every extra copy starts at a random point in its wave, which keeps them from lining up and sounding hollow. The sub and noise stay with the note itself, not copied.
- **VIBRATO** on every copy: **GLOBAL** (all together) or **INDEP.** (each copy on its own, a little faster or slower, for a wider, livelier sound); **SHAPE** (sine, triangle, square, saw, random), **RATE**, **AMOUNT** (cents), **FADE IN** and its **CURVE**.
- **CHORDER**: up to 4 extra notes for every key, each with **ON**, **COARSE** (±2 octaves), **FINE**, **PAN** and **VOL**. Each chord note gets its own unison copies too, as on Avenger (notes x copies).
- **The copies display**, left of the VOICES page: every copy of the key and of each chord note, placed by where it sits in the stereo field and by its pitch, brighter the louder, and how many copies that makes per key.
- **Three new factory presets**: Supersaw Lead (A09), Unison Strings (A10, independent vibrato) and Fifth Stab (A11, the chorder). Our own, not tuned by ear.
- **Faster, also for stage 1's sounds:** each copy now works out its table and samples in a way the computer can do several at a time. In the tests: a 7-copy supersaw chord (8 keys, 56 copies) takes about 2.6% of one core; the worst case of 4 oscillators x 3 chord notes x 7 copies x 8 keys (672 copies) about 17%; stage 1's 8-notes-of-4-saws test went from about 3.5% to 2.9%. Your computer will differ; the tests fail if these ever reach 25% and 60%.
- Our choices, where Avenger's manual gives no numbers: the detune range and curve, what OCTAVES does exactly, the vibrato shapes and how much independent copies differ in speed (up to 15% either way).
- In the tests: copies at the pitches and levels DETUNE and MIX say, SPREAD placing them, OCTAVES stacking them, each chord note at its interval, level and pan with its own copies, vibrato's depth, rate and fade-in, global copies moving together and independent ones apart, and the CPU figures above. Not checked here: how it sounds (I can't listen).

## 0.1.0

The synthesizer of the PR7 family, based on Paragon PR7-E 0.15.0. Stage 1 of the plan: the core synth. Inspired by VPS Avenger (our own design and code: none of Avenger's presets, samples or wavetables), and built to be light on CPU.

- **An instrument:** PR7-K loads as a VST3 instrument (MIDI in, stereo out), installs beside the other PR7 plugins and keeps its own presets (in a "Paragon PR7-K" folder) and settings.
- **8 oscillators per note**, each on its own tab with an on/off LED, as on Avenger:
  - **Waves:** saw, pulse (with WIDTH), triangle and sine, all band-limited: nothing folds back below 20 kHz, on any note, without oversampling (measured: more than 110 dB down on a high saw, where a plain one is 21 dB down).
  - **Pitch:** TRANSPOSE (±4 octaves), FINE, and RANDOM (each note a little out of tune, at random or alternately sharp and flat).
  - **Start:** a fixed PHASE (the same attack every time) or a random one, a tiny FADE IN against clicks, and INVERT.
  - **NOISE** (white, pink, brown or between; stereo, half or mono) and a **SUB** (sine, triangle, square or saw, one or two octaves down, or at the note).
  - VOLUME, PAN, its own VOICES limit (1 keeps just that oscillator to one note, e.g. a bass under chords) and TO FILTER.
- **FILTER:** low-pass, high-pass, band-pass and band-stop at 6, 12, 18 and 24 dB per octave (a zero-delay state-variable design that stays clean when swept fast; our own, not a copy of any of Avenger's filter types). CUTOFF, RESONANCE (none on the 6 dB types), DRIVE (smooth saturation going in, with anti-aliasing: about 10 dB less harshness than a plain clipper on high notes), KEYTRACK, its envelope's amount (up or down), and velocity for the cutoff, the resonance and the envelope. Its display shows the response, and the tests check the sound matches it (within 0.75 dB).
- **Envelopes** for the filter and the amp: attack, hold, decay, sustain, release, with a curve for each moving stage. A retriggered note starts from where it was, never from silence, so it doesn't click.
- **AMP:** volume, velocity, pan, pan keytrack, spread (alternating or random per note) and SPIKE (an extra click of level for the first 20 ms).
- **Playing:** poly up to 64 notes (VOICES sets how many; over it, the quietest fading note makes way, with a 3 ms fade), or mono (last, lowest or highest key) with legato; glide (always, or only between overlapping notes); pitch wheel range up and down; the sustain pedal.
- **Light on CPU:** a switched-off oscillator, sub, noise, drive or filter costs nothing, and so does silence. A note ends when it decays to zero sustain, when every oscillator in it has been taken by newer notes, or when its release falls below -90 dB (that last one saves only the end of a long, curved release; most of the saving is from the others). In the tests, 8 notes of 4 saws each through a driven 24 dB filter take about 3.5% of one core on the build machine; the tests fail if it ever passes 25%.
- **The page**, in the PR7 look: oscillators, filter, the two envelopes, amp, play, OUTPUT and its meter, and a keyboard you can play with the mouse (C1 to B7). Two-way knobs (pan, envelope amount, curves) light from the centre.
- **Presets:** the family's preset browser, undo and redo. A new PR7-K is the **Init** preset (one saw, no filter). Eight starting points in bank A: Init, Classic Bass, Saw Pluck, Square Lead, Warm Pad, Sub Bass, Noise Sweep and Saw Brass. Our own, from common synth recipes, and not tuned by ear: the full factory set comes later, once there's unison, wavetables, modulation and effects to build them with.
- **OUTPUT** starts at -6 dB, for headroom when chords stack up. **TUNE** (SETTINGS) tunes the whole synth in cents; it and OUTPUT stay put when you change presets.
- PR7-E's EQ, compressor, resonance control (DOMINION) and limiter are kept in the code, still tested, for the effects rack (stage 7). They aren't in the sound yet.
- Not checked here: how it sounds (I can't listen). Everything above is measured in the tests: pitch, levels, harmonics, folded tones, envelope timing, filter response, voice counts and CPU.
