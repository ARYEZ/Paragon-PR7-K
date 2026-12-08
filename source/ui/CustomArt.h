#pragma once

#include <juce_graphics/juce_graphics.h>

// 1.57.0 (the owner's ask): CUSTOM art. ART STYLE's second choice (it was PAINTED) shows pictures of your own: for any
// bank (A-E or an expansion), a faceplate picture (the wide one behind the front panel's glass, best 2130 x 428, about
// 5 to 1) and a tall one (behind the preset list, best 1100 x 1260). LOAD copies the chosen file into the Artwork folder
// beside the presets ("<BANK> faceplate.png", "<BANK> tall.jpg"...), so it stays when the original moves; files put
// there by hand under those names work too. A bank without one of its own shows its built-in painted picture where it
// has one, else its grid picture.
namespace customart
{
    // Where the pictures are looked for: the folder chosen in SETTINGS (1.58.0, the owner's ask: set once, every
    // properly named picture in it found by itself), else the presets folder's "Artwork". A chosen folder that isn't
    // there (an unplugged drive) falls back to the Artwork folder until it's back. Tests point it at a temporary folder.
    juce::File folder();
    void setFolderForTest (const juce::File&);

    // The folder chosen in SETTINGS (none: the Artwork folder), saved on this computer.
    juce::File chosenFolder();
    void setChosenFolder (const juce::File&);
    // A folder is chosen but can't be found.
    bool chosenFolderMissing();

    // Looks at the folder again (from the window's timer): pictures added, replaced or taken away there by hand, or
    // the chosen folder coming back, are shown without loading them. True when something changed.
    bool rescan();

    // The file a bank's picture is kept in, if there is one ("wide": the faceplate's, else the tall one). Names match
    // whatever their case, and "_" or "-" count as spaces ("slingblade_faceplate.JPG" is SLINGBLADE's).
    juce::File fileFor (int bank, bool wide);
    // What a bank's picture file is called, less its extension ("SLINGBLADE faceplate").
    juce::String stemFor (int bank, bool wide);

    // The picture (cached; read again when its file changes), at most 2840 x 1680. None: an invalid image.
    juce::Image load (int bank, bool wide);

    // Copies a picture in as the bank's (JPEG or PNG; replacing the one there). False with a reason when the file
    // can't be read as a picture.
    bool install (int bank, bool wide, const juce::File& source, juce::String& error);
    void remove (int bank, bool wide);

    // Goes up whenever a picture is loaded or removed, so the faceplate and the list know to look again.
    int version();
}
