#pragma once

#include <juce_gui_basics/juce_gui_basics.h>

// The unit's finish: the original pearl white with chrome rings round its
// black keys and knobs, or pearl white or pearl black with those rings in
// neon, pink to red to orange (0.74.1, as PR7-G 0.59.0: the keys and knobs
// stay black on every finish). Only the unit itself changes (its chassis, the
// lettering printed on it, the rings round its keys and knobs, the wheels'
// ribs); the screens and the dark panels round it stay as they are.
//
// It's a preference of the person, not part of a project or a rig: kept in a
// small settings file in the user's application data folder, so every
// PR7-K opened afterwards, in any project, uses the same finish. Every open
// window repaints when it changes.
namespace Finish
{
    // Saved by number: only ever add to the end.
    enum class Type { pearlWhite, pearlBlack, pearlWhiteNeon };
    inline const juce::StringArray names { "Pearl White", "Pearl Black", "Pearl White + Neon" };

    Type get();
    // `remember` saves it to the settings file (off for tests and snapshots).
    void set (Type, bool remember = true);
    inline bool isBlack() { return get() == Type::pearlBlack; }          // the chassis colour
    inline bool neonRings() { return get() != Type::pearlWhite; }        // the rings round keys and knobs, and the wheels' ribs

    // Told whenever the finish changes, to repaint (and when FACEPLATE ART changes).
    juce::ChangeBroadcaster& changes();

    // 1.53.0 (the owner's ask): FACEPLATE ART. On (the default), a factory expansion preset shows its bank's picture
    // behind the faceplate's glass; off, the faceplate always shows THE GRID. Saved in the same settings file, for every
    // PR7-K window; `remember` off for tests and snapshots.
    bool faceArtwork();
    void setFaceArtwork (bool shown, bool remember = true);

    // 1.55.0 (the owner's ask): ART STYLE, which version of an expansion's pictures the faceplate and the preset list
    // show: GRID (the neon pictures every bank has) or, since 1.57.0, CUSTOM (it was PAINTED): your own pictures
    // (CustomArt.h), else a bank's built-in painted one (art_<code>_painted.jpg), else its grid picture. Saved in the
    // same settings file (a saved "painted" opens as CUSTOM); `remember` off for tests and snapshots.
    enum class ArtStyle { grid, custom };
    ArtStyle artStyle();
    void setArtStyle (ArtStyle, bool remember = true);

    // 0.49.0: whether the SYNTH page shows the rack (the OSCILLATORS and FILTER panels) or the front panel,
    // remembered in the same settings file, for every PR7-K window.
    bool rackShown();
    void setRackShown (bool);

    // 1.36.0: any other value kept in the same settings file (CHECK FOR UPDATES' daily check and versions).
    // An empty value removes the key.
    juce::String getSetting (const juce::String& key);
    void setSetting (const juce::String& key, const juce::String& value);

    // Colours that follow the finish.
    juce::Colour ink();          // lettering printed on the unit: near black on white, pearl white on black
    juce::Colour inkDim();
    juce::Colour stampEdge();    // the fine edge under stamped lettering: a light catch on white, a shadow on black
    juce::Colour printedRed();   // the red lettering and lines (a touch brighter on black, so it reads as clearly)

    // The satin grain laid over pearl surfaces: a fine speckle with no
    // direction to it (so no brushed lines) and the odd bright mica fleck.
    // On black the flecks show more, as they do in a real black pearl paint.
    juce::Image makeSatinGrain (int width, int height, int seed);

    // The neon finishes' rings and ribs: hot pink at the
    // left through red to orange at the right (the reference swatch's
    // colours, 25% darker), across `left` to `right`. Lighting is drawn over it.
    juce::ColourGradient neonGradient (float left, float right);

    // Picks the colour for the current finish.
    inline juce::Colour pick (juce::uint32 onWhite, juce::uint32 onBlack) { return juce::Colour (isBlack() ? onBlack : onWhite); }
}
