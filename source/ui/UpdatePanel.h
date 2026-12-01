#pragma once

#include "PluginUpdater.h"

#include <juce_gui_basics/juce_gui_basics.h>

// CHECK FOR UPDATES (1.36.0): SETTINGS' updates panel, in ABOUT's place while it has something to say,
// in the settings panels' look (after the studio's UpdatePanel, PR7-S 0.296.0). It only shows: the
// processor's PluginUpdater does the work and says when it changed.
//   CHECKING FOR UPDATES...      (CLOSE)
//   UP TO DATE: 1.36.0           CHECK AGAIN / CLOSE
//   1.37.0 IS READY              every newer version's notes; UPDATE / DOWNLOAD ONLY / LATER
//   DOWNLOADING 1.37.0           a progress bar; CANCEL
//   1.37.0 IS READY TO INSTALL   "THE UPDATE INSTALLS WHEN YOU CLOSE <DAW>"
//   UPDATED TO 1.37.0            once, the first time a newer version opens
class UpdatePanel final : public juce::Component,
                          private juce::ChangeListener,
                          private juce::Timer
{
public:
    explicit UpdatePanel (PluginUpdater&);
    ~UpdatePanel() override;

    void refresh();   // (from the updater's changes; tests call it after handing in an answer)

    juce::String getTitle() const { return title; }
    juce::String getSubtitle() const { return subtitle; }
    juce::String getStatus() const { return status; }
    juce::String getNotes() const { return notes.getText(); }
    juce::TextButton& getUpdateKey() noexcept { return updateNow; }
    juce::TextButton& getDownloadKey() noexcept { return downloadOnly; }
    juce::TextButton& getLaterKey() noexcept { return later; }
    juce::TextButton& getCancelKey() noexcept { return cancel; }
    juce::TextButton& getCheckAgainKey() noexcept { return checkAgain; }

    void paint (juce::Graphics&) override;
    void resized() override;

private:
    void changeListenerCallback (juce::ChangeBroadcaster*) override { refresh(); }
    void timerCallback() override { repaint (barArea); }

    PluginUpdater& updater;
    juce::String title, subtitle, status;
    bool lit = false, showBar = false;
    juce::TextEditor notes;
    juce::TextButton updateNow { "UPDATE" }, downloadOnly { "DOWNLOAD ONLY" }, later { "LATER" }, cancel { "CANCEL" },
                     checkAgain { "CHECK AGAIN" };
    juce::Rectangle<int> titleArea, subtitleArea, statusArea, barArea;
};
