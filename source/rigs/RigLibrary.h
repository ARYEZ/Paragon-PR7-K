#pragma once

#include "Rig.h"

#include <map>
#include <vector>

// All the rigs the user can choose from: the built-in factory rigs plus the
// user's own, which are files in a folder (one .pr7rig file per rig) so they
// can be backed up, shared, and used from any DAW project.
//
// Message thread only.
class RigLibrary
{
public:
    struct Entry
    {
        Rig rig;
        juce::File file;        // empty for factory rigs
        bool isFactory = false;
        // (1.40.0) A factory preset's built-in name, which never changes: what projects, favourites and the processor
        // know it by. `rig.name` is what's shown: the owner's own name for it when renamed, else the same.
        juce::String factoryKey;
    };

    // `folder` defaults to the user's Paragon PR7-K presets folder; tests pass a temporary one.
    explicit RigLibrary (juce::File folder = defaultFolder());

    static juce::File defaultFolder();

    const juce::File& getFolder() const noexcept { return folder; }

    // Re-reads the folder. Files that aren't valid rigs are skipped.
    void rescan();

    // Sorted by bank, then number, then name: the order the < > buttons step through.
    const std::vector<Entry>& getEntries() const noexcept { return entries; }
    const Entry* find (const juce::File& file) const;
    const Entry* findFactory (const juce::String& name) const;   // by its built-in name (or, failing that, its shown one)

    // Writes a new user rig. If `rig.name` is taken, adds " 2", " 3"...
    // Returns the new rig's file, or an empty File if it couldn't be written.
    juce::File saveAsNew (Rig rig);

    // Overwrites an existing user rig's file.
    bool overwrite (const juce::File& file, const Rig& rig);

    bool remove (const juce::File& file);

    // Works for factory rigs too (remembered in a small file in the folder).
    void setFavourite (const Entry& entry, bool favourite);

    // (1.40.0, the owner's ask: Zampler's patch names replaced by the owner's own) A factory preset's shown name,
    // remembered in a small file in the folder by its built-in name. Empty, or its built-in name, puts the built-in
    // name back. Returns false for an unknown key.
    bool renameFactory (const juce::String& factoryKey, const juce::String& newName);

    // The lowest number not used by any rig in `bank`.
    int nextFreeNumber (int bank) const;

    // The entry `steps` away from `current` in sorted order, wrapping round.
    // With no current rig, +1 gives the first rig and -1 the last.
    const Entry* step (const Entry* current, int steps) const;
    // 1.35.0: the first preset of the next (+1) or previous (-1) bank holding presets, in the browser's order
    // (A-E, then the expansions), wrapping round at the ends.
    const Entry* stepBank (const Entry* current, int direction) const;

private:
    juce::File uniqueFileFor (const juce::String& name) const;
    juce::String uniqueName (const juce::String& name) const;
    void loadFactoryFavourites();
    void saveFactoryFavourites() const;
    void loadFactoryNames();
public:
    // (1.68.0, the owner's ask) Every factory preset's themed name, built in: built-in name -> name shown
    // (resources/preset_names.txt, "slot<TAB>built-in name<TAB>new name" a line). The owner's own renames
    // (factory-names.txt) still win; the built-in name stays the preset's identity (projects, favourites).
    static const std::map<juce::String, juce::String>& themedNames();
    // The table as the owner reads it: bank, slot, original name, name now. Written into the presets folder
    // as "Preset Renames.txt" whenever it differs from what's there.
    juce::String themedNamesText() const;
private:
    void writeThemedNamesFile() const;
    void saveFactoryNames() const;

    juce::File folder;
    std::vector<Entry> entries;
    juce::StringArray factoryFavourites;
    std::map<juce::String, juce::String> factoryNames;   // built-in name -> the owner's
};
