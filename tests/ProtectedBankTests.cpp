// The owner's protected banks (1.79.0): a preset in these banks is never removed, rejected, trimmed or moved out unless the
// owner names that bank and those presets, and confirms when asked. This test is the lock: each bank's presets by their
// built-in names. A change that takes one out fails here; when the owner approves a removal, update the list in the same
// change. Renames, levels and fixes don't touch it, and new presets may be added (the lock only checks that none left).

#include <catch2/catch_test_macros.hpp>
#include "rigs/Expansions.h"
#include "rigs/FactoryRigs.h"
#include "rigs/Rig.h"
#include <map>
#include <set>

namespace
{
    struct Locked
    {
        const char* code;
        std::vector<const char*> names;
    };

    const std::vector<Locked>& lockedBanks()
    {
        static const std::vector<Locked> list {
            { "OG", {
                "Origin Lead", "Singing Pulse", "Glass Flute", "Cello Section", "Square Drift", "Octave Horizon",
                "Wide Saw Bass", "Square Punch", "Pure Sub", "Saw Bloom Keys", "Pulse Organ", "Soft Tines",
                "Supersaw Arp", "Pulse Run", "Glass Ladder", "Supersaw Pluck", "Pulse Pluck", "Triangle Bell",
                "Offworld Brass", "Ribbon Singer", "Night Flute", "Two-Line Brass", "Starlight Strings",
                "Slow Horizon", "Rainy Brass Bass", "Hollow Bass", "Soft Pluck Bass", "Velvet Tines", "Ring Bells",
                "Bright Clav", "Brass Stabs", "Ring Mod Arp", "Glass Lines", "Koto Pluck", "Wood Mallet",
                "Offworld Harp", "Init", "Classic Bass", "Saw Pluck", "Square Lead", "Warm Pad", "Noise Sweep",
                "Saw Brass", "Unison Strings", "Fifth Stab", "Vowel Pad", "Sync Lead", "Formant Vox", "Phase Bass",
                "Crushed Keys", "Sync Sweep", "FM Bell", "Ring Mod", "Hollow Reed", "Spectral Shimmer", "Drawn Growl",
                "Tube Bass", "Wide Fold Lead", "Wobble Bass", "Mod Wheel Pad", "Velocity Keys", "Gated Pad",
                "Swell Lead", "Zap Bass", "Trance Gate", "Talking Bass", "Arp Over Pad", "Chord Stabs",
                "Mastered Supersaw", "Echo Pluck", "Tape Keys", "Driven Lead", "Sung Vowels", "Orbit Lead",
                "Orbit Reed", "Comet Lead", "Gravity Bass", "Ellipse Bass", "Hollow Moon Bass", "Orbit Pad",
                "Nebula Pad", "Halo Pad", "Satellite Keys", "Moonlight Keys", "Orbit Arp", "Analogos", "Atlantis Bass",
                "Bangin Bass", "Believe In Squash", "Big Reese", "Boxy Bass", "Crawler Bass", "Deep Down In Hell",
                "Dicker Brummer", "Dynamic Bass", "Fat Filter I", "Fat Filter II", "Fatboy", "Nice And Strong",
                "No Mercy", "Passive Aggressive Bass", "Sattbass", "Slap Bass", "Sweeper Bass", "The Dark Cult",
                "Thick Bass", "Thin Synth Bass", "Vintage Bass", "Accident Keys", "Bells With Balls", "Belly Keys",
                "Key Command", "Klimbimbette", "Pearly Bells", "Rave Saw", "Reso Voice", "Roma Keys", "Synthz Stringz",
                "Thick Click", "Salamander Grand", "Felt Grand", "Pop Grand", "Ambient Piano", "Piano And Pad",
                "Starlight Piano",
            } },
            { "PA", {
                "Hero Horns", "Soaring Violins", "Lone Trumpet", "Rising Strings", "Choir of Thousands",
                "Dark Low Strings", "Brass Hits", "Ostinato Cellos", "Tuba Weight", "Trailer Piano", "Celesta Wonder",
                "War Drums Hit", "Racing Spiccato", "Pulse Brass", "Rising Tension", "War Pizzicato", "Harp Fall",
                "Clock Strings", "Digi Flute", "Fluto Lead", "Dem Nice String", "Harmless Strings", "Heavy Stringz",
                "In Your Face", "Oldstrinz", "String Ensemble", "Tremolator", "Unika", "Contra Bass",
                "Contra Tremolo Bass", "Artificial Violin", "Bottom Trumpet", "Flute Stab", "Fluto Stab",
                "Frontal Pizzi", "Hammer Stringz", "Harp Bass Attack", "Horn Stab", "Hot Viola", "Lowender Stab",
                "Neon Pizz", "Nioliv", "Panic Flutey", "Picked Cello", "Picky Pizz", "Pizza Viola", "Pleasant Tuba",
                "Regular Trumpet", "Serious Trombone", "Solid Cello", "Spicy Violin", "Stabberwocky", "Stabinette",
                "Staccator", "Strictly Harp", "String Splash", "Sub Horn", "Superheavy Stringz", "Tenor Trombone",
                "Trumpet Stab", "Unserious Trombone", "Viola Ensemble", "Viola Tremola", "Weighty Pizz",
                "Vibrating Timpani", "Concert Harp", "Plucked Harp", "Reversed Harp", "Looped Harp", "Celtic Harp",
                "Harp Choir Male", "Harp Choir Mixed", "Harp Duet Three", "Harp Duet Five", "Harp Duet Seven",
                "Harp Strings", "Folk Harp", "Cosmic Harp", "Strummed Harp", "Glissando Harp", "Dream Harp",
                "Echo Harp", "Airy Baritone", "Assault Trumpets", "Brass No. 5", "Drumaphon", "EDM Hook Lead",
                "Foghorn", "French Ethics", "Grand Swarm", "Growling Brass", "Neurobrass", "Hunter's Horn",
                "Rainy Cellos", "Tromdrone", "Violent Viola", "Wave Horns", "Big Bell Strings", "Blinkstringz",
                "Cicadas", "East Coast Ensemble", "Elementals", "Enhanced Stringz", "Female Bells",
                "Fully Analog Choir", "Majestic Choir", "Moving Brass", "Visionary Strings", "Bass Box", "Brain Tines",
                "Contra Collage", "Digital Pizz", "Enhanced Contra", "Sweet Brute Bass", "Analog Trumpet",
                "Picky Pizzy", "Pizzy Bells", "Rumble Mallet", "Wooden Chest I",
            } },
            { "SB", {
                "Big Rumours", "Eat This", "Hands Up Now", "Hyper Actyve", "Main Time And Stage", "Mind Bender",
                "Roll On", "Scream Louder", "Think Dark Green", "Virtual Guitar", "Work That", "Deep Diver",
                "Dirt Boy", "Apocalyptica", "Blank Metal", "Creeping Reaper", "Downside", "Evils Mouth",
                "Growling Giant", "Hooverize", "Ultra Extreme", "Ziga Zigah", "Happy Hippie",
                "Exit The World You Know", "Honest To Yourself", "Listen Up", "Mankind", "Drilla", "Tiki Taka", "Honk",
                "The Magnat", "Kore Signal 01 Alpha", "Kore Signal 02 Beta", "Kore Signal 03 Gamma",
                "Kore Signal 05 Epsilon", "Kore Signal 09 Iota", "Bad One", "Brazzl", "Cooking Hot", "Destroyed",
                "Knarz", "Krankomat", "Agro Botanic Lead", "Basement Rocker", "Blaster", "Casseopaya",
                "Collateral Lead", "Dis Sonant", "Energy Eater", "Enforcer", "Excited", "Game On", "Hooray Hoover",
                "Lead Machine", "Made For Reverb", "Meet Me There", "Neuropleaser", "Parasitic", "Pluck4Chords",
                "Power Pulse", "Pure Instability", "Rockrohr", "Rusher", "Sirius", "Speckle", "Splitter Lead",
                "Swing Thing",
            } },
            { "HX", {
                "Spire Fanfare", "Fuse Lead", "Toxic Fog", "Blue Glow Choir", "Salon Harpsichord", "Heartbreak Piano",
                "Gear Pluck", "Bigger Than That", "Brass Lead", "Canzone Strings", "Pocket Lead 3", "Pocket Lead 4",
                "Pocket Lead 6", "Pocket Lead 7", "Pocket Lead 8", "Keytar Celesta", "Da Piano", "Heavens Bells",
                "Mini Honky Piano", "Mixed Brass", "Mini Piano", "Toy Piano Guitar", "Universal Lead",
                "Audience At Abyss", "Icy Pad", "Mixed Choir", "Power Strings", "Strings Chamber", "Loominescence XL",
                "Boss Level", "Heartbreaker", "House Buster", "Knarzcore", "Massacre", "Pulsebass", "Purgatory",
                "Ring Bass", "Wobwob", "Your Last Wish", "Mini E-Piano", "El Music Box", "Keytar Electric Piano",
                "Toy Piano Beta", "Toy Piano Organ", "Caught In A Loop", "Release Me", "Welcome", "Collateral Lead II",
                "Constant Instability Lead", "Crystal Rocker Lead", "Deep To Raw", "Dirty Hippie Lead",
                "Disharmonica Lead", "Doubtless Lead", "Ear Candy Lead", "Everydays Sound Lead", "Fonker Lead",
                "Frog Hop Lead", "Generica Lead", "Heavy Pressure Lead", "Hold The Line", "Itchy Lead", "Knorke Lead",
                "Little Raver Lead", "Ladder Organ Lead", "Ping Pong Lead", "Pulse Control Lead", "Quickstarter Lead",
                "Radiant Lead", "Ratchet Lead", "Resonant Bird Lead", "Retro Power Lead", "Rough Stuff Lead",
                "Royal Concert Lead", "Snow Lead", "Speckig Lead", "Strong Softy Lead", "Zulu Rocker Lead",
                "Big Bottleneck Keys", "Bomber Keys", "Exotic Organ Keys", "Hugger Keys", "Ladder Up Keys",
                "Laughing Bells Keys", "Over And Over", "Sad Trumpet Keys", "Storyteller Keys", "Strong Movement Keys",
                "Sweetie Keys", "The Medic Keys", "They Attack Keys", "Top Flopper Keys", "Twitches Keys",
            } },
            { "OW", {
                "Brass Requiem", "Ion Mist", "Memory Strings", "Skyline Sequence", "Dreamer", "Poly Noise",
                "Sonic State", "Ambient Pad", "Dark Strings", "Deep Space", "Doom Pad", "Floating Pad", "Hi Strings",
                "Silk String Pad", "Space Probe", "String Pad", "Sweep Pad", "Tangerines", "Universe", "Angelic Pad",
                "Stepper", "Electric Bass", "Growling", "Ladder Bass III", "Noise Bass", "Synth Bass", "Berlin Keys",
                "Noisy Synth", "Reso Stab", "Filteria Lead", "Ecstatic Lead", "Dantes Pad", "Rumbling Space Pad",
                "Smoothness Pad", "Aquaria Keys", "Lonely Isle Keys", "Acid Saw", "Always In Place", "Crispee",
                "Eighties Pop", "Heavy Stuff", "Kreissaege", "Pulse Lead", "Sine Flute", "The Captain", "The Fatness",
                "The Sentinel", "Tronica", "Undisputed King", "Under Lead", "Bright Future Pad", "Deep Pad",
                "Distrance", "Mighty Pad", "Moody Night", "Overswell", "The Runner", "Drum Expander",
            } },
            { "AR", {
                "Energy Blast", "Mind Control", "Flight Path", "Force Field", "Dark Portal", "Skyline Patrol",
                "Super Strength", "Acid Henchman", "Street Level", "Hero Stab", "Lair Organ", "Signal Tower",
                "Super Speed", "Doom Machine", "Night Watch", "Lightning Strike", "Ice Blast", "Teleport",
                "Bed Of Brosis Wet", "Dropout Wet", "Funky Wet", "Insectizide Wet", "Instant Electro Wet",
                "Instant Techno Wet", "Micky Mono Wet", "Synth Rocker Wet", "System Critical Wet", "The Motor Wet",
                "Tube Tackler Wet", "AAA Battery Wet", "Acidica Wet", "Baddy Wet", "Bouncer Wet", "Brazzl Wet",
                "Capricorn Wet", "Carlo Wet", "Cyclone Wet", "Megalo Wet", "Rabbit Hole Wet", "Solid Structure Wet",
                "Square Root Wet", "Steep Deepness Wet", "Sub Ultra Wet", "Sub Whistler Wet", "Take The Reesk Wet",
                "This Is Fine Wet", "This Is Funky Wet", "True Clone Wet", "You Will Love It Wet", "Yummy Wet",
                "Analogue Rumble Wet", "Barking Boy Wet", "En Sync Wet", "Filter Jam Wet", "Hyper Ugly Wet",
                "Rise Of The Dragon Wet", "Snappa Wet", "Yah Filtah Wet", "Analog Snare Wet", "Instabil Wet",
                "Rumble Wet", "Unsettled Stack", "Donought", "Funk Master", "Cake Layers", "Polygon", "Schlumbo",
                "These Phases", "Dolphin Pad", "Awesome", "Bad Azz", "False Alarm", "Glider II", "Jumping Jack Bass",
                "Modularity", "Organ Bass II", "Outsider", "Popper II", "Raw Data Bass", "Venomous Bass", "Whiney",
                "Wider", "Zed Bassment", "Omikron", "Synth Piano", "Waulmurf", "Bubblebath Drums",
                "Short Bursts Drums", "Lamentator",
            } },
            { "SN", {
                "Gregorians", "Lonely Chanter", "Ohonis", "Teutonic Flush", "Akkon Will Fall", "Ancient Nightlife",
                "Angels In Anger", "Aquatica", "Connoisseur", "Deep Meditation", "Deep Sea", "Eleyson", "Floating",
                "Freedom Arrives", "Gregorian Mantras", "Mantra Mentor", "Midnight Mass", "Mixed Choir Beta",
                "Mixed Choir Centauri", "Monk Ceremony", "Nighttime Prayer", "Nothing Else", "Power Flutes",
                "Raving Monks", "Relief", "Tamed Time", "Zar Pulsar", "Almost A Pad", "Ghostly Monks", "Positivity",
                "Revenge Bass", "Goth In The Machine", "Sacral Union", "Spaghetti Bass", "Bells Of Perception",
                "Harmony", "Chanting Fly", "Computed Angels", "From Nature To Machine", "Lead Trumpet", "Motor Horns",
                "Pure Synthetics", "Tube Scream", "Ahohe", "Bells N Fairies", "Chirp Machine", "Ciccio Robo",
                "Ciccio Voco", "Cloned Males", "Elven Choir", "Humming Breath", "Lonely Wolfess", "Loreley",
                "Metronomicon", "Neural Stripes", "Singing Imps", "Uncontrolled Bursts", "Voicy Bells",
                "Elven Choir Pad", "Ravers Legacy", "Throat Tyrant", "Bowing Hard", "Changing My Mind", "Crying Bellz",
                "Depressed Stone", "Furrr", "Metallicum", "Mood", "Imp Monks", "They Came From Outer Space",
                "Whales In Wales", "Tonkori Bassist", "Airy Guitar", "Bamboo Pizzi", "Bathroom Brass", "Bended Shaki",
                "Double Tonkori", "Duduk", "Fairy Harps", "Fluffy Flute", "Fluto To Mars", "Fly Inside",
                "Intricate Flute", "Introvert", "Kalimba", "Mars Mouse", "Organic Organ", "Pianesque", "Saw Vox Horn",
                "Shakuhachi", "Synthetic Sithar", "The Blue Guys Flute", "Tonkori", "Tu Whit To Whoo", "Vocaflute",
                "Wood Concert", "Crystal Organ", "Dafty Keys", "Electro Bird", "Intimate Error", "Misses Bender",
                "Overstretched Strings", "Science Fiction", "Strange Synth Strings", "Xylovox", "Takka Takka",
                "Tank Drum",
            } },
            { "BL", {
                "Last Signal", "Frozen Calculus", "Barren Throne", "Hollow World", "Fading Keys", "Last Heartbeat",
                "Gathering Storm", "Final Ascent", "Rising Will", "Broken Hifi", "Destroya", "Flutey", "Less Glitter",
                "Loud Whispers", "The Drone I", "The Drone II", "Beach Ball", "Butter Me", "Cleaned Up",
                "Digital Nature", "Going Easy", "Hectorette", "Resonating 432", "Wayfarer", "Candle Flicker",
                "The Drone III", "Fatboy Bass", "KO Punch", "The Icon Of Synth", "Unstable System", "Autoplay",
                "Butter Belly", "Delicate Keys", "Flexible Brain", "Retro Maniac", "12AX7 Kick", "As Cold As Nice",
                "Bella Famosa Lead", "Brutal Bells", "Corde", "Evoked Emotion", "Groooooowl", "Hi-Fi VHS",
                "Misunderstood", "Moio", "No Justice", "Panja Banjo", "So Nineties Lead", "Splittah",
                "The Fatness Lead", "Thunky", "Turbulency", "Very Indirect", "Viralo", "What Is It", "Digital Snow",
                "On The Edge", "Roompler", "Simplicity", "Spacious Tale", "The Abyss", "Triumph", "Underwater Pad",
                "Vapor", "Freak Crusher Bass", "Cuttah", "Doubler Bass", "Glidah", "Freak Heavy Bass", "Vocab", "Vult",
            } },
            { "KG", {
                "Beyond The Wall", "Doom Of Valyria", "Eyrie Bells", "Iron Fleet Oars", "Trident Dulcimer",
                "Water Dancer", "Ambassador", "Bash Bass", "Belly Bottom", "Big And Bold", "Incoming",
                "Wants To Be A Drum", "Bummer II Drums", "Down Under Drums", "Jungle Drum", "Tank Girl",
                "Bell Booster", "Brasso", "Flute Brass", "Flutey Loop", "Full Phuket", "Traveller Guitaresque",
                "Half Synth Half Harp", "Hang Guitar", "Morning Glory", "Open Field", "Rhythmic Dreamer",
                "Another Era", "Cafe Del Tea", "Enigmatic", "Fantasia", "Happy Bells", "Hollow Stringz",
                "The Beginning", "We Come In Peace", "Hammered", "Metalator", "Palim Palim", "Vanilla Pluck", "Zitha",
                "Congo Carl", "Gebell", "Glass Ratchet", "Short Pipes", "The Timer", "Wood Drum", "Big Bottom",
                "Oudbass", "Singbass", "Ethnic Bongos", "Inner Congas", "Tambura", "Tuned Timbales", "Bagla",
                "Cymbalium Lead", "Hollow Spirit", "Angels Sing", "Barkalla", "Celebration Pad", "Garden Of Lust",
                "Sea Of Glitter", "Synth Choir", "Woodklang", "Chakra Flute", "Electro Shaku", "Horns Of J",
                "Nthetic Sitar", "Solar Nexus", "Artefacted Sarangi", "Asian Duck Flute", "Looped Chikari",
                "Synthesized Sitar", "Bowed Sitar", "Chikari", "Kotomio", "Picked Tsugaru", "Quduc", "Sarod I",
                "Sarod II", "Sitar Crash", "Digital Koto", "Gamelan Prism", "Djembe", "Electric Tabla",
                "Synth Bagpipe", "Da Gong", "Koto Strings", "Koto Hammer", "Floating Dulcimer", "Gongbass",
                "Marimbass", "Bellsngongs",
            } },
            { "DD", {
                "Chandelier Strings", "Flooding Halls", "Abyssal Choir", "Trench Drone", "Sonar Sweep",
                "Alpha Animal Bass", "Birds", "Bishop", "Black Cloud", "Boggle", "Chicken", "Darkstar", "Format C",
                "Harald", "Ibis", "Moaning", "Mover I", "Neuro 12", "Neurosis", "Orion", "Overweight", "Prankster",
                "Transmitter", "Vermin", "Wobbo", "Wraith", "Cellobass", "Cleaned Up Bass", "Disintegrate Bass",
                "Faceslap Bass", "Foundation Bass", "Overweight Upright Bass", "Pizzibass", "Pleasant Bass",
                "Stringbass", "Analogo Bass", "Buzz Pulse Bass", "Classic Pulse Bass", "Digi Bass", "Fat Bass",
                "Finger Bass", "One Man Bass", "Bonkbass", "Boomerang Bass", "Doctor Heavy Bass", "Eric The Flat Bass",
                "Evil Bass", "Extensile Bass", "Funk Off Bass", "Harmonics Bass", "Jade Bass", "Sixties Electric Bass",
                "Aggregant Bass", "Retro 303 Bass", "Retro Bip Bass", "Retro Chime Bass", "Retro Fart Bass",
                "Retro FdBack Bass", "Retro Maniac Bass", "Retro Raw Bass", "Retro Sweep Bass", "Retro Wobble Bass",
                "Arpy Synth Bass", "Vintage Bass 1", "Vintage Bass 2", "Bass Clarinet I", "Bass Clarinet II",
                "Bass Guitar", "Vintage Bass Organ", "Bass Synth I", "Bass Synth II", "Deep Fret Bass", "Double Bass",
                "Vintage Electric Bass", "Freq Bass", "Fretless Bass", "Fretmetal Bass", "Funk Bass", "Gritty Bass",
                "Groove Bass", "Intimate Bass", "Jazz Chorus Bass", "Jazz Funk Bass", "Ladder Growl Bass",
                "Heim Bass 1", "Heim Bass 2", "Heim Bass 3", "Overweight Vintage Bass", "Magic Bass", "Lazer Bass",
                "Thunder Thrill Bass", "Ballroom Through The Walls", "Hull Groan", "Crushing Depth", "Leviathan Call",
                "Splicer Whispers", "Broken Gramophone", "Bathysphere Descent", "Atrium Leak", "Lighthouse Beacon",
            } },
            { "SS", {   // (1.80.0)
                "Desert Cry", "Chromatic Reed", "E-Bow Strings", "Herald Pipes", "Monk Drone", "Resonator Plate",
                "Ostinato Engine", "Fretless Slide", "All Chimes", "Bassy Bells", "Black Glass", "Black Noise",
                "Bursts Pad", "Cymbalium", "Drum Pad", "Earth Flute", "El Basso", "Endless Malletts", "Forest",
                "Glitter Chimes", "Inner Peace", "Instant Wellness", "Magnetic Sanza", "Organia Percussiva",
                "Otherworld", "Pick Color", "Rubber Duck", "Sensual Sphere", "Sentimenta", "Strobinski", "Sub Massage",
                "Cerebrus", "Corresponder", "Down Under", "Ghosts", "Multi Atmosphere", "Phantom", "Bash",
                "Chakra Bells", "Chineso Dong", "Endless Drumofon", "Psychedelic Rainmaker", "Trap Burundi",
                "Banghra Style", "Big Whistle", "Bigger Whistle", "Chimes", "Detuned Plate", "Empty Shadow",
                "Glass Drum", "Hybrid Flute Loop", "Little Big Whistle", "Paraflute", "Plucked Stringz",
                "Synthetic Banjo", "Zupf", "African Flair", "Ascendant", "Balian Percussion", "Barrells", "Big Gong",
                "Bingobongo", "Blip", "Bongo Kick", "Boom Bong", "Boomer I", "Boomer II", "Bowed", "Bummer I",
                "Burundi", "Chinese Gong", "Clapper", "Conga Carl", "Congas", "Deep Conga", "Drum Synth",
                "Exotic Percussion", "Flutter", "Frantic", "Ghost Drummer", "Giant Bell", "Giant Cymbal", "Glassmetal",
                "Heavy Cymbal", "Hollow Log", "Hollow Tree", "Huge Cinema", "Melodic Hammer", "Metal Perc",
                "Metal Tambourine", "Metallic Hit", "Noise In A Tank", "Noisefool", "Oversaturated Tin", "Pot Drum",
                "Pseudo Bongo", "Raindrop Drum", "Rubber Kick", "Sacred Bells", "Sick Bongos", "Spine", "Sploosh",
                "Sploosh Max", "Strong Tin Drum", "Tabla", "Thump Bong", "Timpan I", "Timpani II", "Vatulu",
                "Water Drum", "Weighty Drum", "Wooden Clap", "Woodworm", "Ethereal Choir Voice", "Sands Of Time Voice",
                "Lyric Desert Voice", "Banshee Voice", "Forgotten Cries Voice", "Breathless Phrases",
                "Ethereal Choir Phrases", "Banshee Phrases", "Desert Witch Phrases", "Forgotten Cries Phrases",
                "Lyric Desert Phrases", "Sands Of Time Phrases", "Vocal Extras Phrases", "Vocal Whisper Phrases",
            } },
            { "SC", {   // (1.80.0)
                "Arcade Hero", "Basement Glow", "Polysynth Dream", "Lantern Keys", "Rising Arp", "Air Stringz Pad",
                "Sampler 05", "Ambi Strings", "Ambient Mood", "Analog Strings", "Aurora", "Ensemble Boards",
                "Breath Pad", "Cloudrunner", "Combined Choir Pad", "Dream Ballad", "Eternal III", "Fat In The Middle",
                "Ice Palace", "La Luna", "Mello Choir", "Mello Strings", "Tape Strings 300B", "Tape Flute",
                "Tape Violins", "Near The Beach", "Phazey Strings", "Plain Choir", "Pling And Hold",
                "Polysynth String", "Pulstrings", "Saw Strings", "Silver Strings", "Spaceport", "String Hole",
                "String Machine Pad", "String Mood", "Synthpad", "Thin Strings", "Vox Morphing", "String Warmpad",
                "Xpressive", "Atoms of Atoms Synth", "Ball Wintersun", "Beach Light", "String Theory Brass",
                "Sweet Dreams", "Thing Supermodel", "Warm Blanket", "Classic Bell Lead", "House Party Lead",
                "Hyp Fuzz Lead", "Nosebleed Lead", "Pfeifen Lead", "Quid Lead", "Satellite Lead", "Messer Lead",
                "Rotzgidda Lead", "Avalanche Pad", "Bubble Pad", "Classic Choir Pad", "Hybrid Atmosphere Pad",
                "Morgan Pad", "OuterPlanet Pad", "Rich Pad", "Soft Digital Pad", "Stonehench Pad", "Spooky FX",
                "Noizz FX", "Amazing Bass", "Bass City", "CombiDance Bass", "Artificial Bass", "Depressed Bass",
                "Destroyer Bass", "Phat Split Bass", "Earthbound Bass", "Ringmod Bass", "Wet Bass", "Blechpiano Keys",
                "Wire Keys", "Desolation Sea Keys", "Down Keys", "Filmscore Keys", "Northern Monk",
                "Out of Pitch Keys", "Digi Groove Keys", "Reyn Phaser Keys", "Robodog Keys", "Shapemax Keys",
                "Softy Keys", "StereoMaker Keys", "Word Keys", "Dunno Keys", "Modelled Bell", "ZerrerB Keys",
            } },
            { "NW", {   // (1.80.0)
                "Hollow Signal", "Low Hum", "Cold Room", "Broken Signal", "Soft Felt Piano", "Ghost Piano",
                "Hypnotic Motion", "Night Bird", "Station Alarm", "Whisper Voice", "Canopy Fog", "Fluorescent Hum",
                "Voices In The Trees", "Island Pulse", "Generator Room", "Deep Current", "Bone Marimba",
                "Empty Record Room", "Static Celesta", "Jungle Heartbeat", "Reset Timer", "Clicking Shadow",
                "Vine Pluck", "Teletype Pluck", "Hollow Pluck", "Bad Badass", "Big Mama", "Direct Out Lead",
                "Axe Hero", "Harmonics", "Heart Flutter", "Brute Lead", "Like A Rockstar", "Retrologic",
                "Roaring Tiger", "Rocker20", "So What", "Sober Lead", "Supakleen", "Fairy Bell", "Flashing",
                "Like Silk", "Lushy", "Movement", "Pulsating Pad", "Ultimate Nicepad", "Ultra Resonant", "Absence",
                "Bruzzler", "Degraded", "Battery Bass", "Filteria", "Full On Energy", "Gritty", "Huge Basement",
                "Jimminy", "Long Gone", "Resonator", "Swuper Bwad Bwoy", "Analogica", "Pianesque Keys", "Pure Techno",
                "Thynthethither", "Aggressivity Lead", "Analog Aura", "Borealis", "Cabinet Session", "Cluster Lead",
                "Dirty Dragon", "Huge Sliver", "Lonely Funker", "Moonshine Lead", "Spark Lead", "Crunchy Pad",
                "Elementary Pad", "False Protection", "Perceptive Pad", "Servant Pad", "Sonic Pad", "The Jinx Pad",
                "Domino Bass", "Optical Bass", "Reese Giant", "Vortex Bass", "Bionice Chords", "Brain Attack Keys",
                "Gnarly Keys", "Slicky Keys", "Subtle Sines", "Tracker Keys", "Badass Drum", "Creepy Rocks",
                "Fade Into Mist", "Mystic Abyss", "Evoking Spirits", "Growing Plants", "Tribe On The Run",
                "Riding On A String", "Rolling Thunder", "Java Drum", "Java Drum Godlike", "Native Drum",
                "Noisy Native", "Aztec Drums", "Distorted Reality", "Bone Bowl", "Wooden Log", "Endless Space",
                "Dark Matter Drone", "Frozen Halls", "Underwater Organ", "Talking Aliens", "Dark Concert Piano",
                "Dark Grand II",
            } },
            { "HW", {   // (1.80.0)
                "Siren Lead", "Acid Line", "Razor Riff", "Warehouse Haze", "Static Choir", "Reese Snarl",
                "Cold Steel Bass", "Crate Keys", "Distortion Organ", "Hardcore Arp", "Acid Sequence", "Aerobique",
                "Big Lead", "Cycling", "Downgrade", "Dwarves Home", "For The Masses", "In Space", "Iridium",
                "Ironesque", "Live In Sync", "Multitudes", "Murmux Keys", "Phaseman", "Poly Chord", "Retro Tape Lead",
                "Rider", "Spontanique", "Syncopath", "Timemachine", "Travelizer", "Tunnel Force", "Bright Cycles",
                "Etherea", "Ice Fairy", "In The Woods", "Martian Sunset", "Night Drops", "Power Pad II",
                "Remember The Time II", "Synthvoice II", "Tapemaker II", "Damaged Foghorn", "Effective", "Hook Spook",
                "Machinegun", "Resomatic", "The Haunting", "Warhead", "Zaps", "Agro Botanic", "Agro Charge",
                "Another World", "Arpme", "Artifact", "Bassive", "Bouncer", "Collateral", "Deep Bass 9", "Filthy",
                "Funmaker", "Inside My Chip", "Justice Bass", "Metalwerx Bass", "Ladder Boogie", "Murmux Acid",
                "Nu Edge", "Oomph", "Eight Voice Bass", "Pulsator", "Rawness Bass", "Vanilla Sky Bass", "Video Bass",
                "Virtual Analog Bass", "Wet Bacon", "Wombomb", "Bedtime Bells", "Curly Wurly", "Mercury",
                "Missing In Action", "Parish", "Piano-12", "Spook Sines", "Tric Piano", "Cellistic", "Chorder",
                "Crystals", "Detroit Calling", "Dreamers Choice Keys", "Funky Brother", "House Chords", "Polynomials",
                "Power Horse", "Operator", "Perc Parade",
            } },
            { "HD", {   // (1.80.0)
                "101 Brass", "Accento", "Age Of Trance", "Big Up PLUR", "Crispy Clean", "Digital Warmth", "Dropper",
                "Fatique", "Galaxies", "Gotcha", "In Da Hut", "Noise Bell", "Phasing The Truth", "Power Station",
                "Snow And Clouds", "Sweeper", "The Saw Is The Law", "Trance Pluck", "Tuuriicaan",
                "You Cannot Bandpass", "Nature", "New Universe", "There Is Hope", "Thick Fog", "Apex Sync",
                "Chorus Bass", "Grinder", "Junautica", "Kung Fu Bass", "Multiplikator", "Pure Saw", "Redfields",
                "Squirrel", "Pluck Empire", "Vibrafoam", "AcidBass", "Acidic", "Acustica", "Analogics",
                "Analogue Style", "Brumft", "Danger Approach", "Destabilisator", "Destroyer", "Dropper Bass",
                "Earthshaker", "Elector", "Electro Zap", "Froggy", "Funky", "Harpsi Ladder", "Hoodlum", "Hybrid Bass",
                "Planet Bass", "Kammerkamm", "Lowender", "Manchild", "Mechano", "Mighty-FM", "Noisy Saw", "Powerhouse",
                "Proglead", "Slap-FM", "Spacebass", "Synthfreak", "The Fly", "Clean x0x", "Destruction Bass",
                "Direct Out Bass", "Groundshaker", "Hardy", "Hear Them Scream", "Hottanaka", "Hrdflr", "Cartoon Mouse",
                "Mostly Harmless", "Muffled", "Overdriven", "Overweight Bass", "Sharpened", "Sloppy x0x", "Snap In",
                "Stronghold", "Tied Soul", "Wet Stuff", "What Dem Want", "4x Cruncher Kit", "4x Foursome Kit",
                "4x Kitzzz", "4x Traveller Kit", "Kick Selector", "Snare Selector", "X-Kits 1", "X-Kits 2", "X-Kits 3",
                "Cassette Kit 1", "Cassette Kit 2",
            } },
        };
        return list;
    }
}

TEST_CASE ("Protected banks: no preset has left ORIGIN, PANGEA, SLINGBLADE, HEXTECH, OFFWORLD, ARCHETYPE, SANCTUM, BALANCE, SEVEN KINGDOMS, DROWNED DECO, SANDSEA, STARCOURT, NOWHERE, HARDWIRED or HYPERDRIVE", "[rigs][expansions][protected]")
{
    const auto rigs = makeExpansionRigs();
    for (const auto& bank : lockedBanks())
    {
        int index = -1;
        for (size_t i = 0; i < expansions::list.size(); ++i)
            if (juce::String (expansions::list[i].code) == bank.code)
                index = Rig::numBanks + (int) i;
        INFO (bank.code);
        REQUIRE (index >= 0);
        std::set<juce::String> present;
        for (const auto& rig : rigs)
            if (rig.bank == index)
                present.insert (rig.name);
        for (const auto* name : bank.names)
        {
            INFO (name);
            CHECK (present.count (name) == 1);   // a protected preset is gone: only with the owner's confirmed word
        }
        // None of them on the rejected list either.
        for (const auto& r : rejectedPresets())
            if (juce::String (r.bank) == bank.code)
                for (const auto* name : bank.names)
                    CHECK_FALSE (juce::String (r.name) == name);
    }
}
