#pragma once

#include "ui/Finish.h"

#include <juce_gui_basics/juce_gui_basics.h>

#include "PluginProcessor.h"
#include "ui/MimicPanel.h"

// The PRESETS page: browse, load, file and organise rigs.
//
//   left:   filters (all / favourites / mine / factory), banks A-E and the expansions (a bank each)
//   middle: search box and the list of rigs (double-click to load)
//   right:  the selected rig's details: name, favourite, bank, number,
//           tags, what it uses, and the buttons to act on it
class RigBrowser final : public juce::Component,
                         private juce::ListBoxModel,
                         private juce::ChangeListener
{
public:
    explicit RigBrowser (ParagonX1AudioProcessor&);
    ~RigBrowser() override;

    // Asks for a name, then saves the current sound as a new rig.
    // Also used by the header's SAVE button for factory or unsaved rigs.
    void promptSaveAs();

    // Shows only some rigs: `filter` 0 all, 1 favourites, 2 mine, 3 factory;
    // `bank` -1 for every bank, 0-4 for A-E, then the expansions. (The dock's RIG BROWSER uses this.)
    void showFilter (int filter, int bank);

    // (1.68.1, the owner's ask) Opens on the preset playing: its bank shown and the preset selected and in view, as
    // the PRESETS tab and the front panel's screen open this page. The FAVOURITES / MY PRESETS / FACTORY choice and the
    // search stay unless they'd hide it. Nothing changes for a sound that isn't a saved preset (INIT, a MIMIC).
    void showCurrent();

    // MIMIC (0.44.0): its panel, over the preset list.
    void showMimic (bool show = true);
    MimicPanel& getMimicPanel() noexcept { return mimicPanel; }
    // The expansions' scrolling list (0.48.0), for tests: its view, and the button for expansion `index` (0 the first).
    const juce::Viewport& getExpansionView() const noexcept { return expansionView; }
    const juce::Component* getExpansionButton (int index) const { return bankButtons[Rig::numBanks + 1 + index]; }
    // (1.25.0) The bank's artwork behind the list, for tests: whether one is shown, and where.
    bool hasArtwork() const noexcept { return artwork.isValid(); }
    juce::Rectangle<int> getArtworkBounds() const noexcept { return artworkBounds(); }
    // The picture for a bank (an expansion with one made: tools/expansion_art), else an invalid image.
    static juce::Image artworkFor (int bank);
    // (1.32.0) The bank's wide picture for the synth's faceplate (tools/expansion_art/wide.py); none for banks A-E.
    static juce::Image wideArtworkFor (int bank);
    // 1.55.0: whether the bank has PAINTED pictures (both the list's and the faceplate's).
    static bool hasPaintedArtwork (int bank);
    // (1.68.1, the owner's ask) What an expansion is based on (resources/bank_stories.txt), shown on this page in
    // place of each preset's own notes; empty for banks A-E. And the MACROS part of a preset's notes, kept under it
    // (its "Needs ..." sentences left out: loading the preset asks for a missing library anyway).
    static juce::String bankStory (int bank);
    static juce::String macrosOf (const juce::String& notes);
    // (1.68.1) For tests: the bank shown (-1 all), the selected row's preset and whether that row is in view.
    int getBankShown() const noexcept { return bankFilter; }
    const RigLibrary::Entry* getSelectedRowEntry() const { return visibleEntry (list.getSelectedRow()); }
    bool isSelectedRowInView() const
    {
        const auto row = list.getSelectedRow();
        return row >= 0 && list.getRowContainingPosition (2, list.getRowPosition (row, true).getCentreY()) == row;
    }

    void paint (juce::Graphics&) override;
    void resized() override;

private:
    enum class Filter { all, favourites, mine, factory };

    // ListBoxModel
    int getNumRows() override;
    void paintListBoxItem (int row, juce::Graphics&, int width, int height, bool selected) override;
    void selectedRowsChanged (int lastRowSelected) override;
    void listBoxItemDoubleClicked (int row, const juce::MouseEvent&) override;

    void changeListenerCallback (juce::ChangeBroadcaster*) override;

    void refreshList();
    void showDetails();
    const RigLibrary::Entry* selectedEntry() const;
    void selectEntry (const RigLibrary::Entry* entry);
    void saveDetails();
    void confirmDelete();

    ParagonX1AudioProcessor& processor;

    Filter filter = Filter::all;
    int bankFilter = -1;   // -1 = all banks
    // Positions in the library's (sorted) entries, not pointers: saving or
    // deleting a rig rebuilds that list, and a stale pointer would crash.
    std::vector<size_t> visible;
    const RigLibrary::Entry* visibleEntry (int row) const;

    // Which rig is selected, by identity (entries are rebuilt on every rescan).
    juce::File selectedFile;
    juce::String selectedFactoryName;

    juce::OwnedArray<juce::TextButton> filterButtons, bankButtons;
    // 0.48.0: the expansions scroll (the owner's choice: a scrolling list), so any number of banks fits. Their
    // buttons live in `expansionHolder`, shown through `expansionView`; `expansionsHeading` is where EXPANSIONS is drawn.
    juce::Viewport expansionView;
    juce::Component expansionHolder;
    juce::Rectangle<int> expansionsHeading;
    void showExpansionButton (int index);   // scrolls the list so bankButtons[index] is in view
    juce::TextEditor search;
    // (1.72.0, the owner's ask) the list's scroll bar in the family's neon, pink through red to orange (JUCE's was blue).
    struct NeonScrollBar final : juce::LookAndFeel_V4
    {
        void drawScrollbar (juce::Graphics&, juce::ScrollBar&, int x, int y, int width, int height, bool isScrollbarVertical,
                            int thumbStartPosition, int thumbSize, bool isMouseOver, bool isMouseDown) override;
    };
    NeonScrollBar neonScrollBar;   // before the list: it outlives it
    juce::ListBox list { "Rigs", this };

    juce::Label detailsTitle { {}, "SELECTED PRESET" }, info;
    juce::TextEditor nameEditor, tagsEditor;
    juce::ToggleButton favouriteButton { "FAVOURITE" };
    juce::ComboBox bankBox, numberBox;
    juce::Label bankLabel { {}, "BANK" }, numberLabel { {}, "NUMBER" }, tagsLabel { {}, "TAGS (comma separated)" };
    juce::TextButton loadButton { "LOAD" }, saveDetailsButton { "SAVE DETAILS" },
                     saveAsButton { "SAVE CURRENT SOUND AS NEW..." }, deleteButton { "DELETE" },
                     folderButton { "OPEN PRESETS FOLDER" }, mimicButton { "MIMIC A SOUND..." };
    MimicPanel mimicPanel { processor };

    juce::Rectangle<int> sidebarArea, detailsArea;
    juce::Image artwork;          // the shown bank's picture, painted behind the list's rows
    int artworkBank = -2;
    Finish::ArtStyle artworkStyle = Finish::ArtStyle::grid;   // 1.55.0: the style the picture was taken in
    int artworkVersion = -1;                                  // 1.57.0: customart::version() it was taken at
    void updateArtwork();
    juce::Rectangle<int> artworkBounds() const noexcept;
    std::unique_ptr<juce::AlertWindow> dialog;
};
