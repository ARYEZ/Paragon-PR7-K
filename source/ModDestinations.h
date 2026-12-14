#pragma once

#include <juce_core/juce_core.h>

#include "dsp/synth/Modulation.h"

#include <string_view>
#include <vector>

// What the MOD MATRIX can move (stage 4a): every knob the engine follows
// live while a note plays, by its parameter ID, with the setting it moves
// and how the menu names it. SKEW, PINCH and the shapers' EQ joined in 0.14.0
// (a modulated note works out its own curve and EQ). Not: the FFT editor's
// SWEEP, FLIP and VSTRENGTH (baked into tables built in the background), the
// LFOs', envelopes' and step sequencer's timing (they run once for all
// notes, or are worked out before the routes), and anything chosen from a
// menu or switched.
namespace ModDestinations
{
    struct Destination
    {
        juce::String parameterId;
        juce::String group;     // "Osc 1", "Filter", "Shaper 2", "Amp"
        juce::String name;      // "Volume", "Cutoff"...
        synth::mod::Target target;
        int effect = -1;        // 0.25.0: an effect's amount (its index in `effectIds`), not a note's setting
    };

    // 0.25.0: the effects' amounts the matrix can move (DELAY, REVERB, MOD, MOD 2, LO-FI). They follow the whole
    // synth, not a note, so only the whole synth's sources move them (the macros and buttons, the mod wheel and pitch
    // bend, channel aftertouch, breath, expression, the sustain pedal, and LFOs and envelopes not set to VOICE; see
    // Engine::wholeSynthValue). A route to one from a note's own source (velocity, keytrack...) does nothing.
    inline constexpr const char* effectIds[] = { "delayMix", "delayFeedback", "delayTone", "delayToReverb",
                                                 "reverbMix", "reverbSize", "reverbTone", "reverbPreDelay",
                                                 "modMix", "modDepth", "modRate", "mod2Mix", "mod2Depth", "mod2Rate",
                                                 "lofiMix", "lofiAmount",
                                                 // 0.51.0: each insert bus's WAH pedal (the EXPR wheel's job)
                                                 "ins1WahPosition", "ins2WahPosition", "ins3WahPosition", "ins4WahPosition",
                                                 // 0.53.0: ECHOES: how loud the past comes back, its echoes of echoes, how worn
                                                 "echoMix", "echoFeedback", "echoAge",
                                                 // 0.56.0: CRACKLE: how many clicks, how bunched, how loud
                                                 "crackleRate", "crackleCluster", "crackleLevel",
                                                 // 0.57.0: DOWNPOUR: how hard it rains, how many drops, how far, how loud
                                                 "downpourRain", "downpourDrops", "downpourDistance", "downpourLevel",
                                                 // 0.58.0: SIROCCO: how loud the answers (layer by layer), how detuned, how spread
                                                 "siroccoLevel", "siroccoDetune", "siroccoSpread",
                                                 // 0.59.0: INFERNAL: how hard, how much, the noise's growl, the bloom
                                                 "infernalDrive", "infernalMix", "infernalNoise", "infernalFeedback",
                                                 // 0.60.0: AFTERGLOW: each note's character and wander, the ensemble, the tape
                                                 "afterglowAge", "afterglowDrift", "afterglowEnsemble", "afterglowTape",
                                                 // 0.61.0: LIGHTTRAIL: how long, how far each repeat steps, its shine, how much
                                                 "trailLength", "trailRise", "trailTone", "trailMix",
                                                 // 0.62.0: BLACKHOLE: how long the haze hangs, how it sinks, its shade, how much
                                                 "blackholeHold", "blackholePull", "blackholeTone", "blackholeMix",
                                                 // 0.63.0: DILATION: how slow, how dark, how much
                                                 "dilationSlow", "dilationTone", "dilationMix",
                                                 // 0.64.0: REMNANT: how loud the layers, how dark, how much quieter each deeper one
                                                 "remnantMix", "remnantTone", "remnantTaper",
                                                 // 0.65.0: PROXIMITY: the touches, the room, how close
                                                 "proximityNoise", "proximityRoom", "proximityClose",
                                                 // 0.66.0: HAZE: how much, the pitch's bend, the wind
                                                 "hazeDepth", "hazeDoppler", "hazeWhoosh",
                                                 // 0.67.0: SPECTRE: how loud the ghost, how long it lingers, its outline moved
                                                 "spectreMix", "spectreLinger", "spectreShift",
                                                 // 0.68.0: LEVIATHAN: how loud the voice, how rough, how fast its vowel wanders
                                                 "leviathanMix", "leviathanGrowl", "leviathanDrift",
                                                 // 0.69.0: NUCLEARSPRING: how much tank, how drippy, how hard a hit kicks it
                                                 "springMix", "springDrip", "springBoing",
                                                 // 0.74.0: BLOOM: how much, the strings' share, the hall's size
                                                 "bloomAmount", "bloomResonance", "bloomSize",
                                                 // 0.76.0: LEGION: how many players, how wide, how far out of tune
                                                 "legionSize", "legionSpread", "legionDetune",
                                                 // 0.77.0: OVERCHARGE: how charged, the crystals' share, how wild the overload
                                                 "overchargeCharge", "overchargeGlow", "overchargeChaos",
                                                 // 0.79.0: AFTERMATH: how sealed in, how long the walls ring, the machinery
                                                 "aftermathSeal", "aftermathRing", "aftermathHum",
                                                 // 0.80.0: SUBMERGE: how deep, the bubbles, the pressure's bend
                                                 "submergeDepth", "submergeBubbles", "submergeCurrent",
                                                 // 0.81.0: LOCKSTEP: how drilled, how flat, the boots
                                                 "lockstepAmount", "lockstepSqueeze", "lockstepStamp",
                                                 // 0.82.0: COLOSSUS: how big, the octave under, the hall
                                                 "colossusSize", "colossusDepth", "colossusHall",
                                                 // 0.84.0: CANYON: how much goes in, the near walls, the far wall's replies
                                                 "canyonAmount", "canyonSize", "canyonRepeats",
                                                 // 0.85.0: JACK-IN: how much is taken, how wild, how crushed
                                                 "jackinAmount", "jackinChaos", "jackinCrush",
                                                 // 0.87.0: SWEEP: how much, how resonant, where it sweeps round
                                                 "sweepAmount", "sweepResonance", "sweepCenter",
                                                 // 0.88.0: REDLINE: how far the throttle opens, the throb, the scream
                                                 "redlineThrottle", "redlineThrob", "redlineScream",
                                                 // 0.89.0: FREEZE TAG: how frozen, how it trembles, how often caught
                                                 "freezeAmount", "freezeTremble", "freezeCaught",
                                                 // 0.90.0: CROSSROADS: how hard each side pulls, how bright, how dark
                                                 "crossAmount", "crossLight", "crossDark",
                                                 // 0.91.0: GEARWORKS: how caught, how metal, how ground
                                                 "gearAmount", "gearMetal", "gearGrind",
                                                 // 0.92.0: RAGTIME: how much of the roll, its swing, its accents
                                                 "ragtimeAmount", "ragtimeSwing", "ragtimeAccent",
                                                 // 0.93.0: SORT: how much is re-filed, its edges, its strikes
                                                 "sortAmount", "sortEdge", "sortStrike",
                                                 // 0.97.0: WOBBLE: how much, its vowel, its resonance
                                                 "wobbleAmount", "wobbleTalk", "wobbleResonance",
                                                 // 1.0.0: RUNNER: how fast, its accents, its lift
                                                 "runnerAmount", "runnerAccent", "runnerLift",
                                                 // 1.3.0: PRESS: how many notes, how fast
                                                 "pressAmount", "pressSpeed",
                                                 // 1.4.0: POLYMETER: how many meters, the accents, the lift
                                                 "polyAmount", "polyAccent", "polyLift",
                                                 // 1.6.0: ORNAMENT: how many notes
                                                 "ornAmount",
                                                 // 1.7.0: TRANCE GATE: how deep it cuts, how much of each step is open
                                                 "tgMix", "tgGate",
                                                 // 1.9.0: TALKBACK: how much it answers, the bends, how loud
                                                 "talkAmount", "talkBend", "talkLevel",
                                                 // 1.10.0: CARTRIDGE: how far into the chip, the crunch, the glitches
                                                 "cartAmount", "cartCrunch", "cartGlitch",
                                                 // SCRATCH (HARDWIRED): how much is scratched, the dirt, the mix
                                                 "scratchAmount", "scratchDirt", "scratchMix",
                                                 // FLIP (HARDWIRED): how much is flipped, the crunch, the pump
                                                 "flipAmount", "flipCrunch", "flipPump",
                                                 // 1.15.0: each insert bus's WAH MIX (SLINGBLADE's MACRO 3 fades the wah in)
                                                 "ins1WahMix", "ins2WahMix", "ins3WahMix", "ins4WahMix",
                                                 // 1.42.0: RELENTLESS: how many strikes, the accents, the lift
                                                 "relentlessAmount", "relentlessAccent", "relentlessLift",
                                                 // 1.51.0: CLOSING IN: how near, the growl, the strike
                                                 "closeAmount", "closeGrowl", "closeStrike",
                                                 // 1.56.0: BLOODRUSH: how many strikes, the swing, the lift
                                                 "rushAmount", "rushSwing", "rushLift",
                                                 // 1.63.0: DUST: how many notes go, how fast they crumble, the ash
                                                 "dustAmount", "dustCrumble", "dustAsh",
                                                 // 1.64.0: SEVEN SEALS: the seals opened, the choir, the storm
                                                 "sealsAmount", "sealsChoir", "sealsStorm",
                                                 // 1.67.0: SIDEKICK: the steps in, the filter, the squelch
                                                 "kickAmount", "kickCutoff", "kickResonance",
                                                 // 1.71.0: WAR DRUMS: the drums in and nearer, the echo, the level
                                                 "warAmount", "warSpace", "warLevel",
                                                 "icefireAmount", "icefireAir", "icefireCrackle",
                                                 "zerogAmount", "zerogRise", "zerogDrop",
                                                 "resleeveAmount", "resleevePitch", "resleeveGrit" };
    inline constexpr int numEffects = (int) std::size (effectIds);
    // A source only a note has (it can't move an effect). LFOs and envelopes set to VOICE are a note's too, but that's
    // a setting, checked as they play.
    inline bool isNoteOnly (synth::mod::Source s) noexcept
    {
        using S = synth::mod::Source;
        return s == S::velocity || s == S::keytrack || s == S::random || s == S::pitchEnvelope || s == S::stepSeq;
    }
    consteval int effect (std::string_view id)
    {
        for (int i = 0; i < numEffects; ++i)
            if (std::string_view (effectIds[i]) == id)
                return i;
        throw "not an effect destination";
    }

    const std::vector<Destination>& all();
    const Destination* find (const juce::String& parameterId);
}
