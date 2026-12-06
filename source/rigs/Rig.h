#pragma once

#include <juce_core/juce_core.h>

#include "dsp/synth/Freeform.h"
#include "dsp/synth/Spectrum.h"
#include "dsp/synth/Wavetable.h"
#include "rigs/ModMatrix.h"

#include <map>
#include <memory>
#include <optional>

// A preset ("rig" in the code, as across the PR7 family): one complete
// sound. Every synth setting, and how it's filed (name, bank, number, tags).
//
// The OUTPUT knob and TUNE aren't part of a preset: they suit the player's
// monitoring and band, not a particular sound, so switching presets leaves
// them alone. Each preset has its own LEVEL for balancing presets instead.
struct Rig
{
    static constexpr int numBanks = 5;          // A to E: the user's (and the first factory presets')
    static int numBanksWithExpansions();        // A to E, then one bank per built-in expansion (Expansions.h)
    static bool isExpansionBank (int bankIndex) { return bankIndex >= numBanks; }
    // (1.42.0, the owner's ask) Where a bank is shown: A to E first, then the expansions A-Z by name. The bank's own
    // number (what presets, projects and favourites keep) never changes; only the order banks are listed in.
    static int displayOrder (int bankIndex);
    static constexpr int maxNumber = 99;

    juce::String name { "New Rig" };
    int bank = 0;                               // 0 = A
    int number = 1;                             // 1 to maxNumber (a factory expansion may go past it: LAST LIGHT)
    bool favourite = false;
    juce::StringArray tags;

    // Parameter values in their real units (dB, ms...), by parameter ID.
    // Storing real values rather than 0-1 positions means a rig still
    // loads correctly if a later version changes a knob's range. Loading a
    // rig resets any parameter it doesn't mention to its default, so rigs
    // saved before a parameter existed get that parameter's neutral setting.
    std::map<juce::String, float> parameters;

    // Wavetables loaded from files, by oscillator (0 to 7), saved inside the
    // preset so it plays the same on another computer. (A factory table needs
    // nothing here: its oscillator's TABLE parameter names it.)
    std::map<int, synth::WavetableSource> wavetables;

    // 0.76.0: wavetables a preset names in a pack on the user's computer instead of carrying them, by oscillator:
    // "{wt:<the pack's folder>}/<the file inside it>", found in the presets folder's "Libraries". For packs whose
    // licence forbids passing the files on (the repository and releases are public). A table carried in
    // `wavetables` wins; without one and with the pack missing, the oscillator plays the factory table its TABLE
    // names (the preset's fallback).
    std::map<int, juce::String> wavetableRefs;

    // The FFT editor's curves, by oscillator (only the ones drawn on).
    std::map<int, synth::SpectrumEdit> spectra;

    // FREEFORM drawings, by oscillator (only the ones drawn on).
    std::map<int, synth::FreeformDrawing> drawings;

    // SFZ instruments (0.71.0), by oscillator: where each file is (a path, or "{sfz:<its folder's name>}/<file>",
    // found through the folders the user has loaded from). The samples stay on the user's computer, never in the preset.
    std::map<int, juce::String> sfz;

    // 0.72.0: a factory preset's version on a downloaded library (the Salamander Grand), played instead of this one
    // when the library is installed; this one is then its fallback, kept exactly as it was. Never saved: only factory
    // presets have one, and a project or a user preset saves whichever version was playing.
    std::shared_ptr<const Rig> sampled;

    // The MOD MATRIX's routes and the macros' names (stage 4a).
    ModMatrix modulation;

    // Free text shown with the rig: what it's for.
    juce::String notes;

    juce::String getSlotName() const;           // e.g. "A01"
    static juce::String bankName (int bank);    // "A".."E"

    std::unique_ptr<juce::XmlElement> toXml() const;
    // Returns nothing if the XML isn't a rig.
    static std::optional<Rig> fromXml (const juce::XmlElement&);

    static constexpr const char* fileExtension = ".pr7rig";
};
