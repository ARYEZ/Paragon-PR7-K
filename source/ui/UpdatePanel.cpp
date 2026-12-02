#include "ui/UpdatePanel.h"

#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    juce::String sizeText (juce::int64 bytes)
    {
        return juce::String ((double) bytes / (1024.0 * 1024.0), 1) + " MB";
    }
}

UpdatePanel::UpdatePanel (PluginUpdater& u)
    : updater (u)
{
    notes.setMultiLine (true, true);
    notes.setReadOnly (true);
    notes.setScrollbarsShown (true);
    notes.setCaretVisible (false);
    notes.setFont (juce::FontOptions (13.5f));
    notes.setColour (juce::TextEditor::backgroundColourId, juce::Colour (0xff0d0a0e));
    notes.setColour (juce::TextEditor::textColourId, ParagonColours::text);
    notes.setColour (juce::TextEditor::outlineColourId, ParagonColours::panelEdge);
    notes.setColour (juce::TextEditor::focusedOutlineColourId, ParagonColours::panelEdge);
    notes.setIndents (10, 8);
    addChildComponent (notes);
    for (auto* b : { &updateNow, &downloadOnly, &later, &cancel, &checkAgain })
    {
        b->setColour (juce::TextButton::buttonColourId, juce::Colour (0xff151217));
        b->setColour (juce::TextButton::textColourOffId, ParagonColours::text);
        b->setWantsKeyboardFocus (false);
        addChildComponent (*b);
    }
    updateNow.setColour (juce::TextButton::buttonColourId, ParagonColours::accentDim.withAlpha (0.6f));
    updateNow.setColour (juce::TextButton::textColourOffId, ParagonColours::accent);
    updateNow.setTooltip ("Downloads the new version and gets it ready: it replaces this PR7-K when you close your DAW "
                          "(Windows won't let a plug-in be replaced while it's loaded). If PR7-K's folder is protected (Program Files), "
                          "Windows asks once for permission. Nothing restarts by itself.");
    downloadOnly.setTooltip ("Downloads the zip into Documents/Paragon/Paragon PR7-K/Updates and shows it: you unzip it yourself");
    later.setTooltip ("Nothing now; SETTINGS stays marked until you update");
    cancel.setTooltip ("Stops the download and deletes what came");
    updateNow.onClick = [this] { updater.download (true); };
    downloadOnly.onClick = [this] { updater.download (false); };
    later.onClick = [this] { updater.later(); };
    cancel.onClick = [this] { updater.cancelDownload(); };
    checkAgain.onClick = [this] { updater.check (false); };
    updater.addChangeListener (this);
    refresh();
}

UpdatePanel::~UpdatePanel()
{
    updater.removeChangeListener (this);
}

void UpdatePanel::refresh()
{
    using Phase = PluginUpdater::Phase;
    const auto phase = updater.getPhase();
    const auto& answer = updater.getAnswer();
    const juce::String current (JucePlugin_VersionString);
    const bool ready = phase == Phase::answered && answer.has_value() && answer->newer;
    lit = ready || phase == Phase::waiting || phase == Phase::updated;
    showBar = phase == Phase::downloading;
    status = updater.getMessage();
    switch (phase)
    {
        case Phase::idle: title = {}; subtitle = {}; break;
        case Phase::checking:
            title = "CHECKING FOR UPDATES...";
            subtitle = "ASKING GITHUB FOR PR7-K'S RELEASES";
            break;
        case Phase::answered:
            if (ready)
            {
                title = answer->newest + " IS READY";
                subtitle = "YOU HAVE " + current + ". " + juce::String ((int) answer->since.size())
                         + (answer->since.size() == 1 ? " NEW VERSION" : " NEW VERSIONS") + ", NEWEST FIRST"
                         + (answer->asset.has_value() ? " (THE ZIP: " + sizeText (answer->asset->size) + ")" : juce::String());
                if (! answer->asset.has_value() && status.isEmpty())
                    status = answer->noAsset.toUpperCase();
            }
            else
            {
                title = "UP TO DATE: " + current;
                subtitle = "THE NEWEST RELEASE IS " + (answer.has_value() ? answer->newest : current) + ". NOTHING TO DO.";
            }
            break;
        case Phase::failed:
            title = "COULDN'T CHECK FOR UPDATES";
            subtitle = updater.getMessage().toUpperCase();
            status = {};
            break;
        case Phase::downloading:
            title = "DOWNLOADING " + updater.getVersion();
            subtitle = "INTO " + updater.source().downloadFolder.getFullPathName().toUpperCase();
            break;
        case Phase::downloaded:
            title = updater.getVersion() + " DOWNLOADED";
            subtitle = "UNZIP IT AND COPY PARAGON PR7-K.VST3 OVER THE OLD ONE WITH YOUR DAW CLOSED.";
            break;
        case Phase::waiting:
            title = updater.getVersion() + " IS READY TO INSTALL";
            subtitle = updater.getMessage();
            status = "A SMALL WINDOW NAMED UPDATE WAITS FOR IT AND COPIES THE NEW VERSION IN; CLOSING THAT WINDOW CANCELS THE UPDATE. "
                     "NOTHING RESTARTS BY ITSELF: OPEN YOUR DAW AGAIN AFTERWARDS.";
            break;
        case Phase::notWritable:
            title = updater.getVersion() + " NEEDS COPYING BY HAND";
            subtitle = updater.getMessage();
            status = {};
            break;
        case Phase::installFailed:
            title = "THE UPDATE COULDN'T BE SET UP";
            subtitle = updater.getMessage();
            status = {};
            break;
        case Phase::updated:
            title = "UPDATED TO " + updater.getVersion();
            subtitle = "THIS IS THE NEW VERSION. YOUR PRESETS, PROJECTS AND SETTINGS ARE AS THEY WERE.";
            break;
    }
    const bool showNotes = ready || (phase == Phase::downloading && answer.has_value() && answer->newer);
    if (showNotes && answer.has_value())
    {
        const auto text = answer->notesText (updater.source().notesEndAt);
        if (notes.getText() != text)
        {
            notes.setText (text, false);
            notes.moveCaretToTop (false);
        }
    }
    notes.setVisible (showNotes);
    updateNow.setVisible (ready);
    downloadOnly.setVisible (ready);
    updateNow.setEnabled (ready && answer->asset.has_value());
    downloadOnly.setEnabled (ready && answer->asset.has_value());
    cancel.setVisible (phase == Phase::downloading);
    checkAgain.setVisible ((phase == Phase::answered && ! ready) || phase == Phase::failed);
    later.setVisible (phase != Phase::downloading && phase != Phase::idle);
    later.setButtonText (ready ? "LATER" : "CLOSE");
    later.setTooltip (ready ? "Nothing now; SETTINGS stays marked until you update" : "Back to ABOUT");
    if (showBar)
        startTimerHz (10);
    else
        stopTimer();
    resized();
    repaint();
}

void UpdatePanel::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setColour (lit ? ParagonColours::accent : ParagonColours::text);
    g.setFont (juce::FontOptions (16.0f, juce::Font::bold));
    g.drawText (title, titleArea, juce::Justification::centredLeft, true);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (13.0f));
    g.drawFittedText (subtitle, subtitleArea, juce::Justification::topLeft, 3, 1.0f);
    if (showBar)
    {
        const auto p = (float) juce::jlimit (0.0, 1.0, updater.getProgress());
        const auto bar = barArea.toFloat();
        g.setColour (juce::Colour (0xff151217));
        g.fillRoundedRectangle (bar, 3.0f);
        g.setColour (ParagonColours::accent);
        g.fillRoundedRectangle (bar.withWidth (bar.getWidth() * p), 3.0f);
        g.setColour (ParagonColours::text);
        g.setFont (juce::FontOptions (12.0f, juce::Font::bold));
        g.drawText (juce::String (juce::roundToInt (100.0f * p)) + "%", barArea.withTrimmedRight (8), juce::Justification::centredRight, false);
    }
    if (status.isNotEmpty())
    {
        g.setColour (ParagonColours::text);
        g.setFont (juce::FontOptions (12.5f));
        g.drawFittedText (status, statusArea, juce::Justification::centredLeft, 3, 1.0f);
    }
}

void UpdatePanel::resized()
{
    auto area = getLocalBounds().reduced (24, 18);
    titleArea = area.removeFromTop (24);
    subtitleArea = area.removeFromTop (notes.isVisible() ? 22 : 54);
    area.removeFromTop (6);
    statusArea = area.removeFromBottom (status.isNotEmpty() ? 46 : 0);
    auto keys = area.removeFromBottom (30);
    area.removeFromBottom (8);
    const auto place = [&keys] (juce::TextButton& b, int w) { if (b.isVisible()) { b.setBounds (keys.removeFromLeft (w)); keys.removeFromLeft (8); } };
    place (updateNow, 120);
    place (downloadOnly, 140);
    place (cancel, 100);
    place (checkAgain, 130);
    place (later, 90);
    barArea = {};
    if (showBar)
    {
        barArea = area.removeFromBottom (18);
        area.removeFromBottom (8);
    }
    if (notes.isVisible())
        notes.setBounds (area);
}
