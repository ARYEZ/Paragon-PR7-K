#include "RigBrowser.h"
#include "ParagonFonts.h"

#include <tuple>

#include "ParagonArt.h"
#include "Finish.h"
#include "CustomArt.h"
#include "rigs/Expansions.h"

#include "Parameters.h"
#include "ParagonLookAndFeel.h"

namespace
{
    constexpr int sidebarWidth = 170;
    constexpr int detailsWidth = 300;

    void styleEditor (juce::TextEditor& editor)
    {
        editor.setColour (juce::TextEditor::backgroundColourId, juce::Colour (0xff1c1c20));
        editor.setColour (juce::TextEditor::outlineColourId, ParagonColours::panelEdge);
        editor.setColour (juce::TextEditor::focusedOutlineColourId, ParagonColours::accent);
        editor.setColour (juce::TextEditor::textColourId, ParagonColours::text);
        editor.setFont (juce::FontOptions (14.0f));
    }

    void styleLabel (juce::Label& label)
    {
        label.setFont (juce::FontOptions (11.0f, juce::Font::bold));
        label.setColour (juce::Label::textColourId, ParagonColours::textDim);
    }

    // One line describing a preset: how many oscillators it uses, and whether the filter's on.
    juce::String describeBlocks (const Rig& rig)
    {
        // A setting the preset doesn't hold is at its default (oscillator 1 alone is on by default).
        const auto isOn = [&rig] (const juce::String& id, bool byDefault = false)
        {
            const auto found = rig.parameters.find (id);
            return found != rig.parameters.end() ? found->second > 0.5f : byDefault;
        };
        int oscillators = 0;
        for (int i = 0; i < ParamIDs::numOscillators; ++i)
            oscillators += isOn (ParamIDs::osc (i, "On"), i == 0) ? 1 : 0;
        return juce::String (oscillators) + (oscillators == 1 ? " oscillator" : " oscillators")
             + (isOn (ParamIDs::fltOn) ? ", filter" : "");
    }

    // (1.71.0, the owner's ask: "gradient accents to the artwork section... to add some hype") the middle panel round
    // the picture (never the picture itself): a warm floor of light, faint scan lines, a glow behind the picture, a
    // stage-light bar under it, a neon edge and neon corner brackets.
    void paintStage (juce::Graphics& g, juce::Rectangle<float> panel, juce::Rectangle<float> picture)
    {
        const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
        const auto neon = [&] (float alpha, float x0, float x1)
        {
            juce::ColourGradient grad (pink.withAlpha (alpha), x0, 0.0f, orange.withAlpha (alpha), x1, 0.0f, false);
            grad.addColour (0.5, red.withAlpha (alpha));
            return grad;
        };
        juce::Graphics::ScopedSaveState state (g);
        juce::Path shape;
        shape.addRoundedRectangle (panel, 8.0f);
        g.reduceClipRegion (shape);

        // A warm floor of light rising from the bottom.
        g.setGradientFill (juce::ColourGradient (red.withAlpha (0.0f), 0.0f, panel.getY() + panel.getHeight() * 0.35f,
                                                 red.withAlpha (0.16f), 0.0f, panel.getBottom(), false));
        g.fillRect (panel);
        // Scan lines.
        g.setColour (juce::Colours::black.withAlpha (0.18f));
        for (auto y = panel.getY() + 1.0f; y < panel.getBottom(); y += 3.0f)
            g.fillRect (panel.getX(), y, panel.getWidth(), 1.0f);
        // The glow behind the picture.
        const auto centre = picture.getCentre();
        juce::ColourGradient halo (pink.withAlpha (0.30f), centre.x, centre.y, pink.withAlpha (0.0f),
                                   centre.x + picture.getWidth() * 0.85f, centre.y, true);
        halo.addColour (0.55, red.withAlpha (0.12f));
        g.setGradientFill (halo);
        g.fillEllipse (picture.expanded (picture.getWidth() * 0.45f, picture.getHeight() * 0.25f));
        // A stage light under the picture: a bar and its spill.
        const auto barY = picture.getBottom() + juce::jmin (14.0f, (panel.getBottom() - picture.getBottom()) * 0.5f);
        const auto barW = picture.getWidth() * 1.05f;
        g.setGradientFill (juce::ColourGradient (orange.withAlpha (0.22f), centre.x, barY, orange.withAlpha (0.0f),
                                                 centre.x + barW * 0.5f, barY, true));
        g.fillEllipse (juce::Rectangle<float> (barW, 26.0f).withCentre ({ centre.x, barY }));
        for (const auto& [h, alpha] : { std::pair { 6.0f, 0.12f }, { 3.0f, 0.35f }, { 1.5f, 1.0f } })
        {
            auto grad = neon (alpha, centre.x - barW * 0.5f, centre.x + barW * 0.5f);
            grad.addColour (0.0, pink.withAlpha (0.0f));
            grad.addColour (1.0, orange.withAlpha (0.0f));
            g.setGradientFill (grad);
            g.fillRoundedRectangle (juce::Rectangle<float> (barW, h).withCentre ({ centre.x, barY }), h * 0.5f);
        }
        // A neon edge round the panel, and corner brackets.
        g.restoreState();
        g.saveState();
        for (const auto& [w, alpha] : { std::pair { 5.0f, 0.08f }, { 2.5f, 0.2f }, { 1.0f, 0.75f } })
        {
            g.setGradientFill (neon (alpha, panel.getX(), panel.getRight()));
            g.drawRoundedRectangle (panel.reduced (0.5f), 8.0f, w);
        }
        juce::Path brackets;
        const auto inset = panel.reduced (7.0f);
        const auto len = juce::jmin (28.0f, inset.getWidth() * 0.12f);
        for (const auto& [corner, dx, dy] : { std::tuple { inset.getTopLeft(), 1.0f, 1.0f }, { inset.getTopRight(), -1.0f, 1.0f },
                                              { inset.getBottomLeft(), 1.0f, -1.0f }, { inset.getBottomRight(), -1.0f, -1.0f } })
        {
            brackets.startNewSubPath (corner.translated (0.0f, dy * len));
            brackets.lineTo (corner);
            brackets.lineTo (corner.translated (dx * len, 0.0f));
        }
        for (const auto& [w, alpha] : { std::pair { 7.0f, 0.10f }, { 3.5f, 0.3f }, { 1.8f, 1.0f } })
        {
            g.setGradientFill (neon (alpha, panel.getX(), panel.getRight()));
            g.strokePath (brackets, juce::PathStrokeType (w, juce::PathStrokeType::mitered, juce::PathStrokeType::square));
        }
    }
}

RigBrowser::RigBrowser (ParagonX1AudioProcessor& p) : processor (p)
{
    const auto addRadio = [this] (juce::OwnedArray<juce::TextButton>& buttons, const juce::String& text, int group, std::function<void()> onClick)
    {
        auto* button = buttons.add (new juce::TextButton (text));
        button->setClickingTogglesState (true);
        button->setRadioGroupId (group);
        button->setColour (juce::TextButton::buttonOnColourId, ParagonColours::accentDim);
        button->setColour (juce::TextButton::textColourOnId, ParagonColours::accent);
        button->onClick = std::move (onClick);
        addAndMakeVisible (button);
    };

    addRadio (filterButtons, "All Presets", 1, [this] { filter = Filter::all; refreshList(); });
    addRadio (filterButtons, "Favourites", 1, [this] { filter = Filter::favourites; refreshList(); });
    addRadio (filterButtons, "My Presets", 1, [this] { filter = Filter::mine; refreshList(); });
    addRadio (filterButtons, "Factory Presets", 1, [this] { filter = Filter::factory; refreshList(); });
    addRadio (bankButtons, "All Banks", 2, [this] { bankFilter = -1; refreshList(); });
    for (int bank = 0; bank < Rig::numBanks; ++bank)
        addRadio (bankButtons, Rig::bankName (bank), 2, [this, bank] { bankFilter = bank; refreshList(); });   // A-E, one row
    // The built-in expansions, a bank each, under their own heading.
    for (int bank = Rig::numBanks; bank < Rig::numBanksWithExpansions(); ++bank)
        addRadio (bankButtons, Rig::bankName (bank), 2, [this, bank] { bankFilter = bank; refreshList(); });
    // ...in a scrolling list of their own (0.48.0).
    for (int index = Rig::numBanks + 1; index < bankButtons.size(); ++index)
        expansionHolder.addAndMakeVisible (bankButtons[index]);
    expansionView.setViewedComponent (&expansionHolder, false);
    expansionView.setScrollBarsShown (true, false);
    expansionView.setScrollBarThickness (8);
    expansionView.getVerticalScrollBar().setColour (juce::ScrollBar::thumbColourId, ParagonColours::accentDim);
    expansionView.setSingleStepSizes (10, 22);
    addAndMakeVisible (expansionView);
    filterButtons[0]->setToggleState (true, juce::dontSendNotification);
    bankButtons[0]->setToggleState (true, juce::dontSendNotification);

    styleEditor (search);
    search.setTextToShowWhenEmpty ("Search names and tags", ParagonColours::textDim);
    search.onTextChange = [this] { refreshList(); };
    addAndMakeVisible (search);

    list.setRowHeight (30);
    // (1.25.0) The list's background is painted by the browser, so a bank's artwork can sit behind the rows.
    list.setColour (juce::ListBox::backgroundColourId, juce::Colours::transparentBlack);
    list.setColour (juce::ListBox::outlineColourId, ParagonColours::panelEdge);
    list.getVerticalScrollBar().setLookAndFeel (&neonScrollBar);
    list.setOutlineThickness (0);   // (1.70.0) the panels behind it draw the edges
    addAndMakeVisible (list);

    detailsTitle.setFont (juce::FontOptions (13.0f, juce::Font::bold));
    addAndMakeVisible (detailsTitle);
    for (auto* label : { &bankLabel, &numberLabel, &tagsLabel })
    {
        styleLabel (*label);
        addAndMakeVisible (*label);
    }
    info.setFont (juce::FontOptions (12.0f));
    info.setColour (juce::Label::textColourId, ParagonColours::textDim);
    info.setJustificationType (juce::Justification::topLeft);
    addAndMakeVisible (info);

    styleEditor (nameEditor);
    styleEditor (tagsEditor);
    nameEditor.setFont (juce::FontOptions (18.0f, juce::Font::bold));
    addAndMakeVisible (nameEditor);
    addAndMakeVisible (tagsEditor);

    for (int bank = 0; bank < Rig::numBanksWithExpansions(); ++bank)
        bankBox.addItem (Rig::bankName (bank), bank + 1);
    for (int bank = Rig::numBanks; bank < Rig::numBanksWithExpansions(); ++bank)
        bankBox.setItemEnabled (bank + 1, false);   // shown for an expansion's presets; nothing can be filed there
    for (int number = 1; number <= Rig::maxNumber; ++number)
        numberBox.addItem (juce::String (number).paddedLeft ('0', 3), number);
    for (auto* box : { &bankBox, &numberBox })
    {
        box->setColour (juce::ComboBox::backgroundColourId, juce::Colour (0xff1c1c20));
        box->setColour (juce::ComboBox::outlineColourId, ParagonColours::panelEdge);
        addAndMakeVisible (*box);
    }

    // Favourite is saved straight away (it works for factory rigs too).
    favouriteButton.onClick = [this]
    {
        if (const auto* entry = selectedEntry())
            processor.getRigLibrary().setFavourite (*entry, favouriteButton.getToggleState());
        refreshList();
    };
    addAndMakeVisible (favouriteButton);

    loadButton.onClick = [this] { if (const auto* entry = selectedEntry()) processor.loadRig (*entry); };
    saveDetailsButton.onClick = [this] { saveDetails(); };
    saveAsButton.onClick = [this] { promptSaveAs(); };
    deleteButton.onClick = [this] { confirmDelete(); };
    folderButton.onClick = [this]
    {
        const auto folder = processor.getRigLibrary().getFolder();
        folder.createDirectory();
        folder.revealToUser();
    };
    mimicButton.onClick = [this] { showMimic (! mimicPanel.isVisible()); };
    for (auto* button : { &loadButton, &saveDetailsButton, &saveAsButton, &deleteButton, &folderButton, &mimicButton })
        addAndMakeVisible (*button);
    mimicPanel.onClose = [this] { showMimic (false); };
    addChildComponent (mimicPanel);

    processor.rigBroadcaster.addChangeListener (this);
    Finish::changes().addChangeListener (this);   // 1.55.0: ART STYLE changes the list's picture

    if (const auto* current = processor.findCurrentRigEntry())
        selectEntry (current);
    refreshList();
}

void RigBrowser::showMimic (bool show)
{
    mimicPanel.setVisible (show);
    search.setVisible (! show);
    list.setVisible (! show);
    mimicButton.setButtonText (show ? "BACK TO PRESETS" : "MIMIC A SOUND...");
    if (show)
        mimicPanel.toFront (false);
}

RigBrowser::~RigBrowser()
{
    processor.rigBroadcaster.removeChangeListener (this);
    Finish::changes().removeChangeListener (this);
    list.getVerticalScrollBar().setLookAndFeel (nullptr);
}

void RigBrowser::changeListenerCallback (juce::ChangeBroadcaster* source)
{
    if (source == &Finish::changes())   // the finish or the art style: the picture again, if it changed
    {
        updateArtwork();
        return;
    }
    // The library was rescanned (save, delete...) or another rig loaded.
    refreshList();
}

const RigLibrary::Entry* RigBrowser::selectedEntry() const
{
    auto& library = processor.getRigLibrary();
    if (selectedFile != juce::File())
        return library.find (selectedFile);
    if (selectedFactoryName.isNotEmpty())
        return library.findFactory (selectedFactoryName);
    return nullptr;
}

void RigBrowser::selectEntry (const RigLibrary::Entry* entry)
{
    selectedFile = entry != nullptr && ! entry->isFactory ? entry->file : juce::File();
    selectedFactoryName = entry != nullptr && entry->isFactory ? entry->factoryKey : juce::String();
}

const RigLibrary::Entry* RigBrowser::visibleEntry (int row) const
{
    const auto& entries = processor.getRigLibrary().getEntries();
    if (! juce::isPositiveAndBelow (row, (int) visible.size()) || visible[(size_t) row] >= entries.size())
        return nullptr;
    return &entries[visible[(size_t) row]];
}

void RigBrowser::refreshList()
{
    const auto query = search.getText().trim();
    visible.clear();

    const auto& entries = processor.getRigLibrary().getEntries();
    for (size_t index = 0; index < entries.size(); ++index)
    {
        const auto& entry = entries[index];
        if (filter == Filter::favourites && ! entry.rig.favourite) continue;
        if (filter == Filter::mine && entry.isFactory) continue;
        if (filter == Filter::factory && ! entry.isFactory) continue;
        if (bankFilter >= 0 && entry.rig.bank != bankFilter) continue;

        if (query.isNotEmpty() && ! entry.rig.name.containsIgnoreCase (query)
            && ! entry.rig.tags.joinIntoString (" ").containsIgnoreCase (query))
            continue;

        visible.push_back (index);
    }

    updateArtwork();
    list.updateContent();

    // Keep the selection on the same rig if it's still visible.
    const auto* selected = selectedEntry();
    int selectedRow = -1;
    for (int row = 0; row < (int) visible.size(); ++row)
        if (visibleEntry (row) == selected)
            selectedRow = row;
    if (selectedRow >= 0)
        list.selectRow (selectedRow, false, true);
    else
        list.deselectAllRows();

    list.repaint();
    showDetails();
}

int RigBrowser::getNumRows()
{
    return (int) visible.size();
}

namespace
{
    // (1.70.0, the owner's ask) the list in three panels of its own: the presets' numbers and names on the left,
    // the bank's picture in the middle, their type, bank and FACTORY / USER on the right. In a row's width.
    // (1.71.0, the owner's ask) Bebas Neue for the list and the sign: they read as titles.
    juce::Font bebas (float height, float kerning = 0.04f)
    {
        static const auto typeface = juce::Typeface::createSystemTypefaceFor (ParagonFonts::BebasNeueRegular_ttf,
                                                                              ParagonFonts::BebasNeueRegular_ttfSize);
        return juce::Font (juce::FontOptions (typeface).withHeight (height)).withExtraKerningFactor (kerning);
    }

    struct ListColumns { int left, right, gap; };
    ListColumns listColumns (int width)
    {
        // The left panel: 10 + the slot's 40 + 180 for the name (the longest, "Whatever Happened Happened",
        // measures about 172 px in the list's font) + 10. The rest goes to the picture.
        juce::ignoreUnused (width);
        return { 240, 256, 12 };
    }
}

void RigBrowser::paintListBoxItem (int row, juce::Graphics& g, int width, int height, bool selected)
{
    const auto* found = visibleEntry (row);
    if (found == nullptr)
        return;

    const auto& entry = *found;
    const auto current = processor.getCurrentRig();
    const auto isCurrent = entry.isFactory ? current.factoryName == entry.factoryKey
                                           : current.file == entry.file;

    const auto columns = listColumns (width);
    auto leftPanel = juce::Rectangle<int> (columns.left, height);
    auto rightPanel = juce::Rectangle<int> (width - columns.right, 0, columns.right, height);
    if (selected)
    {
        g.setColour (ParagonColours::accentDim.withAlpha (0.6f));
        g.fillRect (leftPanel.reduced (1, 0));
        g.fillRect (rightPanel.reduced (1, 0));
    }

    auto area = rightPanel.reduced (10, 0);
    auto names = leftPanel.reduced (10, 0);
    g.setFont (bebas (17.0f));
    g.setColour (ParagonColours::textDim);
    g.drawText (entry.rig.getSlotName(), names.removeFromLeft (40), juce::Justification::centredLeft, false);

    g.setColour (entry.rig.favourite ? ParagonColours::accent : ParagonColours::panelEdge);
    g.drawText (entry.rig.favourite ? juce::String (juce::CharPointer_UTF8 ("\xe2\x98\x85")) : juce::String (juce::CharPointer_UTF8 ("\xe2\x98\x86")),
                area.removeFromRight (20), juce::Justification::centred, false);

    // (1.70.0, the owner's ask) the type, the bank and FACTORY / USER: no more tags.
    g.setFont (bebas (15.0f, 0.06f));
    g.setColour (ParagonColours::textDim);
    g.drawText (entry.isFactory ? "FACTORY" : "USER", area.removeFromRight (60), juce::Justification::centred, false);

    g.setFont (bebas (16.0f, 0.05f));
    const auto bankText = entry.isFactory || Rig::isExpansionBank (entry.rig.bank) ? Rig::bankName (entry.rig.bank)
                                                                                     : "BANK " + Rig::bankName (entry.rig.bank);
    g.drawText (bankText, area.removeFromRight (100), juce::Justification::centredLeft, true);
    const auto type = entry.rig.tags.isEmpty() ? juce::String() : entry.rig.tags[0];
    g.setColour (ParagonColours::text.withAlpha (0.8f));
    g.drawText (type.toUpperCase(), area, juce::Justification::centredLeft, true);

    g.setFont (bebas (19.0f, 0.04f));
    g.setColour (isCurrent ? ParagonColours::accent : ParagonColours::text);
    g.drawText (entry.rig.name, names, juce::Justification::centredLeft, true);
}

void RigBrowser::selectedRowsChanged (int lastRowSelected)
{
    if (const auto* entry = visibleEntry (lastRowSelected))
        selectEntry (entry);
    showDetails();
}

void RigBrowser::listBoxItemDoubleClicked (int row, const juce::MouseEvent&)
{
    if (const auto* entry = visibleEntry (row))
        processor.loadRig (*entry);
}

void RigBrowser::showDetails()
{
    const auto* entry = selectedEntry();
    const auto hasEntry = entry != nullptr;
    const auto editable = hasEntry && ! entry->isFactory;

    nameEditor.setText (hasEntry ? entry->rig.name : juce::String(), false);
    tagsEditor.setText (hasEntry ? entry->rig.tags.joinIntoString (", ") : juce::String(), false);
    bankBox.setSelectedId (hasEntry ? entry->rig.bank + 1 : 0, juce::dontSendNotification);
    numberBox.setSelectedId (hasEntry ? entry->rig.number : 0, juce::dontSendNotification);
    favouriteButton.setToggleState (hasEntry && entry->rig.favourite, juce::dontSendNotification);

    for (auto* component : std::initializer_list<juce::Component*> { &nameEditor, &tagsEditor, &bankBox, &numberBox,
                                                                      &saveDetailsButton, &deleteButton })
        component->setEnabled (editable);
    // (1.40.0) A factory preset's name can be changed too (nothing else about it): SAVE DETAILS renames it.
    const auto renamable = hasEntry && entry->isFactory;
    nameEditor.setEnabled (editable || renamable);
    saveDetailsButton.setEnabled (editable || renamable);
    nameEditor.setReadOnly (! (editable || renamable));
    tagsEditor.setReadOnly (! editable);
    favouriteButton.setEnabled (hasEntry);
    loadButton.setEnabled (hasEntry);

    juce::String text;
    if (hasEntry)
    {
        const auto& rig = entry->rig;
        text << describeBlocks (rig);
        const auto story = entry->isFactory ? bankStory (rig.bank) : juce::String();
        if (story.isNotEmpty())   // (1.68.1) the expansion's story, then what this preset's macros do
        {
            text << "\n\n" << story;
            if (const auto macros = macrosOf (rig.notes); macros.isNotEmpty())
                text << "\n\n" << macros;
        }
        else if (rig.notes.isNotEmpty())
            text << "\n\n" << rig.notes;
    }
    else
    {
        text = "Select a preset on the left.";
    }
    info.setText (text, juce::dontSendNotification);
}

void RigBrowser::saveDetails()
{
    const auto* entry = selectedEntry();
    if (entry == nullptr)
        return;
    if (entry->isFactory)
    {
        processor.renameFactoryRig (entry->factoryKey, nameEditor.getText());
        refreshList();
        return;
    }

    Rig details;
    details.name = nameEditor.getText();
    details.bank = juce::jmax (0, bankBox.getSelectedId() - 1);
    details.number = juce::jmax (1, numberBox.getSelectedId());
    details.tags = juce::StringArray::fromTokens (tagsEditor.getText(), ",", {});
    details.tags.trim();
    details.tags.removeEmptyStrings();
    details.tags.removeDuplicates (true);

    processor.updateRigDetails (*entry, details);
    refreshList();
}

void RigBrowser::showExpansionButton (int index)
{
    if (index <= Rig::numBanks || index >= bankButtons.size())
        return;
    const auto row = bankButtons[index]->getBounds();
    const auto view = expansionView.getViewArea();
    if (row.getY() < view.getY())
        expansionView.setViewPosition (0, row.getY());
    else if (row.getBottom() > view.getBottom())
        expansionView.setViewPosition (0, row.getBottom() - view.getHeight());
}

juce::String RigBrowser::bankStory (int bank)
{
    static const auto stories = []
    {
        std::map<juce::String, juce::String> map;
        int size = 0;
        if (const auto* data = ParagonArt::getNamedResource ("bank_stories_txt", size))
        {
            juce::StringArray lines;
            lines.addLines (juce::String::fromUTF8 (data, size));
            for (const auto& line : lines)
                if (! line.startsWithChar ('#') && line.containsChar ('\t'))
                    map[line.upToFirstOccurrenceOf ("\t", false, false).trim()]
                        = line.fromFirstOccurrenceOf ("\t", false, false).trim();
        }
        return map;
    }();
    if (! Rig::isExpansionBank (bank))
        return {};
    const auto found = stories.find (Rig::bankName (bank));
    return found != stories.end() ? found->second : juce::String();
}

juce::String RigBrowser::macrosOf (const juce::String& notes)
{
    auto start = notes.indexOf ("MACROS:");
    if (start < 0)
        start = notes.indexOf ("MACRO 1 ");
    if (start < 0)
        return {};
    auto text = notes.substring (start);
    for (int needs = text.indexOf ("Needs "); needs >= 0; needs = text.indexOf ("Needs "))
    {
        const auto bracket = text.indexOf (needs, ").");
        const auto stop = text.indexOf (needs, ".");
        const auto end = bracket >= 0 ? bracket + 2 : stop >= 0 ? stop + 1 : text.length();
        text = (text.substring (0, needs) + text.substring (end)).trim();
    }
    return text.trim();
}

void RigBrowser::showCurrent()
{
    auto& library = processor.getRigLibrary();
    const auto current = processor.getCurrentRig();
    const auto* entry = current.isUserRig() ? library.find (current.file)
                      : current.factoryName.isNotEmpty() ? library.findFactory (current.factoryName) : nullptr;
    if (entry == nullptr)
        return;

    auto keep = (int) filter;
    if ((filter == Filter::favourites && ! entry->rig.favourite) || (filter == Filter::mine && entry->isFactory)
        || (filter == Filter::factory && ! entry->isFactory))
        keep = (int) Filter::all;
    const auto query = search.getText().trim();
    if (query.isNotEmpty() && ! entry->rig.name.containsIgnoreCase (query)
        && ! entry->rig.tags.joinIntoString (" ").containsIgnoreCase (query))
        search.setText ({}, juce::dontSendNotification);

    selectEntry (entry);
    showFilter (keep, entry->rig.bank);   // refreshes the list, selects the entry and scrolls it into view
}

void RigBrowser::showFilter (int newFilter, int bank)
{
    const auto filterIndex = juce::jlimit (0, filterButtons.size() - 1, newFilter);
    const auto bankIndex = juce::jlimit (0, bankButtons.size() - 1, bank + 1);
    filterButtons[filterIndex]->setToggleState (true, juce::dontSendNotification);
    bankButtons[bankIndex]->setToggleState (true, juce::dontSendNotification);
    showExpansionButton (bankIndex);
    filter = (Filter) filterIndex;
    bankFilter = bank;
    refreshList();
}

void RigBrowser::promptSaveAs()
{
    // The dialog lives inside the plugin window: separate desktop windows
    // can end up behind the DAW in some hosts.
    dialog = std::make_unique<juce::AlertWindow> ("Save preset", "Save the current sound as a new preset called:",
                                                  juce::MessageBoxIconType::NoIcon);
    dialog->addTextEditor ("name", processor.getCurrentRig().name);
    dialog->addButton ("Save", 1, juce::KeyPress (juce::KeyPress::returnKey));
    dialog->addButton ("Cancel", 0, juce::KeyPress (juce::KeyPress::escapeKey));

    auto* parent = getParentComponent() != nullptr ? getParentComponent() : this;
    parent->addAndMakeVisible (*dialog);
    dialog->centreAroundComponent (parent, dialog->getWidth(), dialog->getHeight());
    dialog->enterModalState (true, juce::ModalCallbackFunction::create ([safeThis = juce::Component::SafePointer<RigBrowser> (this)] (int result)
    {
        if (safeThis == nullptr || safeThis->dialog == nullptr)
            return;

        const auto name = safeThis->dialog->getTextEditorContents ("name").trim();
        safeThis->dialog->setVisible (false);

        if (result == 1 && name.isNotEmpty() && safeThis->processor.saveCurrentRigAs (name))
            safeThis->selectEntry (safeThis->processor.findCurrentRigEntry());
        safeThis->refreshList();
    }));
}

void RigBrowser::confirmDelete()
{
    const auto* entry = selectedEntry();
    if (entry == nullptr || entry->isFactory)
        return;

    dialog = std::make_unique<juce::AlertWindow> ("Delete preset", "Move \"" + entry->rig.name + "\" to the bin?",
                                                  juce::MessageBoxIconType::WarningIcon);
    dialog->addButton ("Delete", 1);
    dialog->addButton ("Cancel", 0, juce::KeyPress (juce::KeyPress::escapeKey));

    auto* parent = getParentComponent() != nullptr ? getParentComponent() : this;
    parent->addAndMakeVisible (*dialog);
    dialog->centreAroundComponent (parent, dialog->getWidth(), dialog->getHeight());
    dialog->enterModalState (true, juce::ModalCallbackFunction::create ([safeThis = juce::Component::SafePointer<RigBrowser> (this)] (int result)
    {
        if (safeThis == nullptr || safeThis->dialog == nullptr)
            return;
        safeThis->dialog->setVisible (false);

        if (result == 1)
            if (const auto* toDelete = safeThis->selectedEntry())
                safeThis->processor.deleteRig (*toDelete);
        safeThis->refreshList();
    }));
}

namespace
{
    // A bank's picture by its file's prefix ("art" or "wide"). Under CUSTOM (1.57.0; PAINTED in 1.55.0): your own
    // picture for the bank (any bank, A-E too), else its built-in painted one where it has one; else the GRID picture
    // every expansion has.
    juce::Image expansionPicture (const char* prefix, int bank)
    {
        if (bank < 0 || bank >= Rig::numBanksWithExpansions())
            return {};
        const auto custom = Finish::artStyle() == Finish::ArtStyle::custom;
        if (custom)
            if (auto own = customart::load (bank, juce::String (prefix) == "wide"); own.isValid())
                return own;
        if (bank < Rig::numBanks)
            return {};
        const auto stem = juce::String (prefix) + "_" + juce::String (expansions::list[(size_t) (bank - Rig::numBanks)].code);
        int size = 0;
        if (custom)
            if (const auto* data = ParagonArt::getNamedResource ((stem + "_painted_jpg").toRawUTF8(), size))
                return juce::ImageCache::getFromMemory (data, size);
        if (const auto* data = ParagonArt::getNamedResource ((stem + "_jpg").toRawUTF8(), size))
            return juce::ImageCache::getFromMemory (data, size);
        return {};
    }
}

juce::Image RigBrowser::artworkFor (int bank) { return expansionPicture ("art", bank); }

juce::Image RigBrowser::wideArtworkFor (int bank) { return expansionPicture ("wide", bank); }

bool RigBrowser::hasPaintedArtwork (int bank)
{
    if (bank < Rig::numBanks || bank >= Rig::numBanksWithExpansions())
        return false;
    const auto code = juce::String (expansions::list[(size_t) (bank - Rig::numBanks)].code);
    int size = 0;
    return ParagonArt::getNamedResource (("art_" + code + "_painted_jpg").toRawUTF8(), size) != nullptr
        && ParagonArt::getNamedResource (("wide_" + code + "_painted_jpg").toRawUTF8(), size) != nullptr;
}

void RigBrowser::updateArtwork()
{
    if (bankFilter == artworkBank && Finish::artStyle() == artworkStyle && customart::version() == artworkVersion)
        return;
    artworkBank = bankFilter;
    artworkStyle = Finish::artStyle();
    artworkVersion = customart::version();
    artwork = artworkFor (bankFilter);
    repaint (list.getBounds());
}

juce::Rectangle<int> RigBrowser::artworkBounds() const noexcept
{
    // As tall as the list, its shape kept, centred a little left of the middle: in the empty space between the
    // presets' names and their tags (the picture fades to the list's colour at its edges).
    if (! artwork.isValid())
        return {};
    const auto area = list.getBounds().reduced (1);
    const auto height = area.getHeight();
    const auto width = juce::roundToInt (height * (float) artwork.getWidth() / (float) artwork.getHeight());
    const auto centre = area.getCentreX();   // (1.70.0) centred, the owner's ask
    auto bounds = juce::Rectangle<int> (width, height).withCentre ({ centre, area.getCentreY() });
    return bounds.getIntersection (area);
}

void RigBrowser::paint (juce::Graphics& g)
{
    if (list.isVisible())
    {
        // (1.70.0, the owner's ask) three panels, each its own piece like the sidebar and the details.
        const auto bounds = list.getBounds();
        const auto rowWidth = list.getVisibleRowWidth();
        const auto columns = listColumns (rowWidth);
        const auto leftPanel = bounds.withWidth (columns.left);
        const auto rightPanel = bounds.withLeft (bounds.getX() + rowWidth - columns.right);
        const auto middlePanel = bounds.withLeft (leftPanel.getRight() + columns.gap).withRight (rightPanel.getX() - columns.gap);
        for (auto panel : { leftPanel, middlePanel, rightPanel })
        {
            g.setColour (ParagonColours::panel);
            g.fillRoundedRectangle (panel.toFloat(), 8.0f);
            g.setColour (ParagonColours::panelEdge);
            g.drawRoundedRectangle (panel.toFloat().reduced (0.5f), 8.0f, 1.0f);
        }

        if (artwork.isValid())
        {
            // (1.70.0, the owner's ask) the bank's picture as big as the middle panel allows under a NOW PLAYING sign,
            // the two centred together, the picture in a neon frame like the faceplate's.
            constexpr int signHeight = 68, signGap = 12;
            const auto room = middlePanel.reduced (14).withTrimmedTop (signHeight + signGap);
            const auto aspect = (float) artwork.getWidth() / (float) artwork.getHeight();
            auto width = room.getWidth();
            auto height = juce::roundToInt (width / aspect);
            if (height > room.getHeight())
            {
                height = room.getHeight();
                width = juce::roundToInt (height * aspect);
            }
            const auto dest = juce::Rectangle<int> (width, height)
                                  .withCentre (room.getCentre().translated (0, -(signHeight + signGap) / 2));
            // (1.72.0, the owner's ask) the sign centred between the panel's top and the picture (it sat high).
            const auto sign = juce::Rectangle<int> (dest.getX(), middlePanel.getY(), dest.getWidth(), dest.getY() - middlePanel.getY()).toFloat();
            paintStage (g, middlePanel.toFloat(), dest.toFloat());
            {
                juce::Graphics::ScopedSaveState state (g);
                juce::Path clip;
                clip.addRoundedRectangle (dest.toFloat(), 6.0f);
                g.reduceClipRegion (clip);
                g.setOpacity (1.0f);
                g.setImageResamplingQuality (juce::Graphics::highResamplingQuality);
                g.drawImage (artwork, dest.toFloat(), juce::RectanglePlacement::stretchToFit);
            }
            // The sign: Bebas Neue in the family's neon (a glow under a bright fill, a hot core).
            {
                const auto font = bebas (66.0f, 0.08f);
                juce::GlyphArrangement glyphs;
                glyphs.addLineOfText (font, "NOW PLAYING", 0.0f, 0.0f);
                juce::Path text;
                glyphs.createPath (text);
                const auto box = text.getBounds();
                text.applyTransform (juce::AffineTransform::translation (sign.getCentreX() - box.getCentreX(),
                                                                         sign.getCentreY() - box.getCentreY()));
                const auto edge = text.getBounds();
                const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
                auto neon = [&] (float alpha)
                {
                    juce::ColourGradient grad (pink.withAlpha (alpha), edge.getX(), 0.0f, orange.withAlpha (alpha), edge.getRight(), 0.0f, false);
                    grad.addColour (0.5, red.withAlpha (alpha));
                    return grad;
                };
                for (const auto& [width, alpha] : { std::pair { 14.0f, 0.05f }, { 8.0f, 0.10f }, { 4.0f, 0.22f } })
                {
                    g.setGradientFill (neon (alpha));
                    g.strokePath (text, juce::PathStrokeType (width, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
                }
                g.setGradientFill (neon (1.0f));
                g.fillPath (text);
                g.setColour (juce::Colours::white.withAlpha (0.35f));   // the tube's hot core
                g.fillPath (text, juce::AffineTransform::translation (0.0f, -0.6f).scaled (1.0f, 1.0f));
            }
            const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
            const auto edge = dest.toFloat();
            juce::Path frame;
            frame.addRoundedRectangle (edge, 6.0f);
            juce::Graphics::ScopedSaveState state (g);
            g.reduceClipRegion (middlePanel.reduced (2));
            for (const auto& [scale, alpha] : { std::pair { 7.0f, 0.05f }, { 4.0f, 0.10f }, { 2.0f, 0.28f }, { 1.0f, 1.0f } })
            {
                juce::ColourGradient grad (pink.withAlpha (alpha), edge.getX(), 0.0f, orange.withAlpha (alpha), edge.getRight(), 0.0f, false);
                grad.addColour (0.5, red.withAlpha (alpha));
                g.setGradientFill (grad);
                g.strokePath (frame, juce::PathStrokeType (1.5f * scale));
            }
        }
    }

    for (auto area : { sidebarArea, detailsArea })
    {
        g.setColour (ParagonColours::panel);
        g.fillRoundedRectangle (area.toFloat(), 8.0f);
        g.setColour (ParagonColours::panelEdge);
        g.drawRoundedRectangle (area.toFloat().reduced (0.5f), 8.0f, 1.0f);
    }

    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.drawText ("PRESET BROWSER", sidebarArea.reduced (12, 8).withHeight (16), juce::Justification::centredLeft, false);
    if (bankButtons.size() > 0)
        g.drawText ("BANKS", bankButtons[0]->getBounds().translated (0, -22).withHeight (16), juce::Justification::centredLeft, false);
    if (bankButtons.size() > Rig::numBanks + 1)
        g.drawText ("EXPANSIONS", expansionsHeading, juce::Justification::centredLeft, false);
}

void RigBrowser::resized()
{
    auto area = getLocalBounds();

    sidebarArea = area.removeFromLeft (sidebarWidth);
    auto sidebar = sidebarArea.reduced (10, 8).withTrimmedTop (24);
    for (auto* button : filterButtons)
    {
        button->setBounds (sidebar.removeFromTop (28));
        sidebar.removeFromTop (4);
    }
    sidebar.removeFromTop (28);
    if (bankButtons.size() > Rig::numBanks)
    {
        // ALL BANKS, then the user's banks A-E side by side on one row (they were a column of five: with nine
        // expansions under them the list ran off the bottom), then the expansions in their scrolling list.
        bankButtons[0]->setBounds (sidebar.removeFromTop (28));
        sidebar.removeFromTop (4);
        auto row = sidebar.removeFromTop (28);
        const auto gap = 4;
        const auto width = (row.getWidth() - gap * (Rig::numBanks - 1)) / Rig::numBanks;
        for (int bank = 0; bank < Rig::numBanks; ++bank)
        {
            bankButtons[bank + 1]->setBounds (bank == Rig::numBanks - 1 ? row : row.removeFromLeft (width));
            row.removeFromLeft (gap);
        }
        sidebar.removeFromTop (4);
        const auto expansions = bankButtons.size() - Rig::numBanks - 1;
        if (expansions > 0)
        {
            // EXPANSIONS, then the expansions in a list that scrolls (0.48.0: with 21 of them the rows had shrunk to
            // 16 px and there was room for one more). Rows of 22 px; the scroll bar only when they don't all fit.
            expansionsHeading = sidebar.removeFromTop (24).withTrimmedTop (2).withHeight (16);
            expansionView.setBounds (sidebar);
            constexpr int height = 22, gap = 3;
            const auto total = expansions * (height + gap) - gap;
            const auto width = sidebar.getWidth() - (total > sidebar.getHeight() ? expansionView.getScrollBarThickness() + 2 : 0);
            expansionHolder.setSize (width, total);
            for (int index = Rig::numBanks + 1; index < bankButtons.size(); ++index)   // (1.42.0) A-Z by name
                bankButtons[index]->setBounds (0, (Rig::displayOrder (index - 1) - Rig::numBanks) * (height + gap), width, height);
        }
        for (int index = Rig::numBanks + 1; index < bankButtons.size(); ++index)
            if (bankButtons[index]->getToggleState())
                showExpansionButton (index);   // the chosen one in view
    }

    area.removeFromLeft (12);
    detailsArea = area.removeFromRight (detailsWidth);
    area.removeFromRight (12);

    mimicPanel.setBounds (area);
    search.setBounds (area.removeFromTop (30));
    area.removeFromTop (8);
    list.setBounds (area);

    auto details = detailsArea.reduced (14, 10);
    detailsTitle.setBounds (details.removeFromTop (20));
    nameEditor.setBounds (details.removeFromTop (34));
    details.removeFromTop (6);
    favouriteButton.setBounds (details.removeFromTop (24));
    details.removeFromTop (6);

    auto labels = details.removeFromTop (16);
    bankLabel.setBounds (labels.removeFromLeft (labels.getWidth() / 2));
    numberLabel.setBounds (labels);
    auto boxes = details.removeFromTop (28);
    bankBox.setBounds (boxes.removeFromLeft (boxes.getWidth() / 2).withTrimmedRight (6));
    numberBox.setBounds (boxes);
    details.removeFromTop (8);

    tagsLabel.setBounds (details.removeFromTop (16));
    tagsEditor.setBounds (details.removeFromTop (28));
    details.removeFromTop (10);

    folderButton.setBounds (details.removeFromBottom (26));
    details.removeFromBottom (6);
    mimicButton.setBounds (details.removeFromBottom (30));
    details.removeFromBottom (6);
    saveAsButton.setBounds (details.removeFromBottom (30));
    details.removeFromBottom (6);
    auto row = details.removeFromBottom (30);
    loadButton.setBounds (row.removeFromLeft (row.getWidth() / 3).withTrimmedRight (4));
    saveDetailsButton.setBounds (row.removeFromLeft (row.getWidth() / 2).withTrimmedRight (4));
    deleteButton.setBounds (row);
    details.removeFromBottom (8);
    info.setBounds (details);
}

void RigBrowser::NeonScrollBar::drawScrollbar (juce::Graphics& g, juce::ScrollBar&, int x, int y, int width, int height,
                                               bool isScrollbarVertical, int thumbStartPosition, int thumbSize,
                                               bool isMouseOver, bool isMouseDown)
{
    // The track a faint line, the thumb the family's neon (pink at its top / left, red, orange), with a soft glow.
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
    const auto area = juce::Rectangle<int> (x, y, width, height).toFloat();
    auto thumb = isScrollbarVertical ? juce::Rectangle<float> ((float) x, (float) thumbStartPosition, (float) width, (float) thumbSize)
                                     : juce::Rectangle<float> ((float) thumbStartPosition, (float) y, (float) thumbSize, (float) height);
    const auto across = isScrollbarVertical ? (float) width : (float) height;
    g.setColour (juce::Colours::white.withAlpha (0.05f));
    g.fillRoundedRectangle (area.reduced (across * 0.3f, 0.0f), across * 0.2f);
    if (thumbSize <= 0)
        return;
    thumb = isScrollbarVertical ? thumb.reduced (across * 0.22f, 1.0f) : thumb.reduced (1.0f, across * 0.22f);
    const auto grad = [&] (float alpha)
    {
        juce::ColourGradient gr = isScrollbarVertical
            ? juce::ColourGradient (pink.withAlpha (alpha), 0.0f, thumb.getY(), orange.withAlpha (alpha), 0.0f, thumb.getBottom(), false)
            : juce::ColourGradient (pink.withAlpha (alpha), thumb.getX(), 0.0f, orange.withAlpha (alpha), thumb.getRight(), 0.0f, false);
        gr.addColour (0.5, red.withAlpha (alpha));
        return gr;
    };
    const auto radius = juce::jmin (thumb.getWidth(), thumb.getHeight()) * 0.5f;
    g.setGradientFill (grad (0.25f));
    g.fillRoundedRectangle (thumb.expanded (1.5f), radius + 1.5f);
    g.setGradientFill (grad (isMouseDown ? 1.0f : isMouseOver ? 0.95f : 0.85f));
    g.fillRoundedRectangle (thumb, radius);
}
