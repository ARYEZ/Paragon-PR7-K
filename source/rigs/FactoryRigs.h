#pragma once

#include "Rig.h"

#include <vector>

// The plugin's first sounds, bank A's until 1.60.0 (the owner's ask: "BANK A, ORIGIN and OFFWORLD all be combined
// into the new version of ORIGIN"), still made here with their old slots (bank 0, A01-A59). makeExpansionRigs files
// them: the seven Salamander pianos (A41-A47) in EPIC 88, the rest in ORIGIN. Nothing is a factory preset in A-E now.
std::vector<Rig> makeClassicRigs();

// The built-in expansions' presets (ExpansionRigs.cpp), each in its expansion's own bank (Expansions.h).
std::vector<Rig> makeExpansionRigs();

// (1.71.0, the owner's ask: "the presets starred are the presets i want to keep... add the non-starred presets to the
// rejected list so we dont use them again") Presets the owner turned down: taken out of their bank (the rest
// renumbered in order), and never to be built into any bank again (a test checks). Each names the bank's code, the
// preset's built-in name, and where it came from (the pack and its patch file, or ours).
struct RejectedPreset
{
    const char* bank;    // the expansion's two-letter code
    const char* name;    // the built-in name
    const char* pack;    // the Zampler pack, or "ours"
    const char* file;    // the pack's patch file
};
const std::vector<RejectedPreset>& rejectedPresets();
