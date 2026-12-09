#pragma once

#include "Rig.h"

#include <vector>

// The plugin's first sounds, bank A's until 1.60.0 (the owner's ask: "BANK A, ORIGIN and OFFWORLD all be combined
// into the new version of ORIGIN"), still made here with their old slots (bank 0, A01-A59). makeExpansionRigs files
// them: the seven Salamander pianos (A41-A47) in EPIC 88, the rest in ORIGIN. Nothing is a factory preset in A-E now.
std::vector<Rig> makeClassicRigs();

// The built-in expansions' presets (ExpansionRigs.cpp), each in its expansion's own bank (Expansions.h).
std::vector<Rig> makeExpansionRigs();
