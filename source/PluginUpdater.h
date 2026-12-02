#pragma once

#include "engine/Updates.h"

#include <juce_audio_processors/juce_audio_processors.h>

#include <atomic>
#include <functional>
#include <memory>
#include <optional>

// CHECK FOR UPDATES (1.36.0, the owner's ask: as the studio's, PR7-S 0.296.0-0.299.1).
// engine/Updates.h is the studio's, copied unchanged; this is what PR7-K adds round it:
// its `UpdateSource`, the daily quiet check, the download, and the install for a
// plug-in, which can't replace itself while the DAW has it loaded (Windows locks the
// file): UPDATE unpacks the zip and starts the helper script, which waits for the
// DAW's process (ours: a plug-in lives in its host) to end, then copies the new
// `Paragon PR7-K.vst3` bundle over the one loaded. It restarts nothing.
//
// The processor owns it, so a check or download carries on with the window closed
// and closing the window never waits on the network. The SETTINGS page shows it
// (ui/UpdatePanel) and listens for changes.
class PluginUpdater final : public juce::ChangeBroadcaster
{
public:
    enum class Phase
    {
        idle,          // nothing asked yet (or LATER)
        checking,      // asking GitHub (an asked check: a quiet one stays idle until it has an answer)
        answered,      // `getAnswer()`: up to date, or a newer version is ready
        failed,        // the check couldn't reach GitHub or read its answer (`getMessage()`)
        downloading,   // `getProgress()`
        downloaded,    // DOWNLOAD ONLY: the zip, shown in its folder
        waiting,       // UPDATE: unpacked, the helper waiting for the DAW to close
        notWritable,   // UPDATE: unpacked, but the VST3 folder can't be written and Windows' permission wasn't given: copy it by hand
        installFailed, // UPDATE: unpacked, but the helper couldn't start or the bundle wasn't found
        updated        // this load is newer than the last one: "UPDATED TO x" once
    };

    // The settings file's keys and values (Finish's file, as the finish and the rack; tests give their own).
    struct Store
    {
        std::function<juce::String (const juce::String& key)> get;
        std::function<void (const juce::String& key, const juce::String& value)> set;
    };
    static Store settingsFileStore();

    // `inHost`: a real DAW (not the tests, not pluginval): only then the quiet check asks GitHub.
    PluginUpdater (Store, bool inHost);
    ~PluginUpdater() override;

    static paragon::updates::UpdateSource updateSource();   // ARYEZ/Paragon-PR7-K, this version, Documents/Paragon/Paragon PR7-K/Updates
    // The `.vst3` bundle a module file sits in (walking up: the folder ending ".vst3"; on Windows the module itself is
    // also called ".vst3", so its own name doesn't count). None when it isn't in one.
    static juce::File bundleOf (const juce::File& module);
    static juce::File loadedBundle();   // ours (from juce::File::currentExecutableFile: this module, inside the DAW)
    static juce::String hostName();     // "FL STUDIO", "ABLETON LIVE"...; "YOUR DAW" when unknown
    // The helper's plan: the unpacked bundle's contents over the loaded one, once process `pid` (the DAW) has ended.
    static paragon::updates::HelperPlan installPlan (const juce::File& unpackedBundle, const juce::File& loadedBundle,
                                                     int pid, const juce::File& log);

    // CHECK FOR UPDATES: shows CHECKING, then the answer. Quiet (the window opening, once a day at most, when allowed):
    // nothing shown, an answer with a newer version only lights the key.
    void check (bool quiet);
    bool checkIfDue();   // the window opening: true when a quiet check started
    // The check's answer (a check's own end; tests hand one in).
    void takeAnswer (const paragon::updates::Answer&, bool quiet);
    bool getAutoCheck() const;
    void setAutoCheck (bool);

    // UPDATE (install true) / DOWNLOAD ONLY. Cancel deletes the part downloaded.
    void download (bool install);
    void cancelDownload();
    // UPDATE's last step, after unpacking (public for tests: an unpacked folder handed in, the bundle to replace).
    void install (const juce::File& unpacked, const juce::String& version, const juce::File& bundle);
    void later();   // LATER: back to the plain key (still lit while a newer version is out)

    // The window opening: when the version went up since the last time PR7-K was opened, shows UPDATED TO once.
    void noteThisVersion();

    Phase getPhase() const noexcept { return phase; }
    bool isKeyLit() const noexcept { return keyLit; }
    bool isBusy() const noexcept { return checkJob != nullptr || downloadJob != nullptr; }
    const std::optional<paragon::updates::Answer>& getAnswer() const noexcept { return answer; }
    double getProgress() const noexcept { return progress != nullptr ? progress->load() : 0.0; }
    juce::String getMessage() const { return message; }      // why it failed, or where things are
    juce::File getUnpacked() const { return unpacked; }
    juce::String getVersion() const { return version; }      // the version being downloaded / installed / just updated to
    // How long since the phase or the key last changed (the screen shows UPDATED TO and IS OUT only for a while).
    double secondsSinceChange() const { return (juce::Time::getMillisecondCounterHiRes() - changedAt) / 1000.0; }

    // The source with this updater's folder (tests download into a folder of their own).
    paragon::updates::UpdateSource source() const;
    juce::File downloadFolderForTest;

    // Tests: start the helper or not (it's written either way), and the process id it waits for.
    bool startHelperForReal = true;
    int pidForTest = 0;
    // (1.39.0) Tests: stands in for starting the helper with administrator rights when the VST3 folder can't be
    // written (Windows' UAC prompt): given the script, returns "" (started), "declined" (said no) or why not.
    std::function<juce::String (const juce::File& script)> startElevated;
    bool notWritableForTest = false;   // (as Program Files without admin rights, even when the tests run as root)

private:
    struct Downloaded
    {
        juce::File zip, unpacked;
        juce::String error;
    };
    void downloadFinished (const Downloaded&, bool install, const juce::String& version);
    void setPhase (Phase);

    Store store;
    bool inHost;
    Phase phase = Phase::idle;
    bool keyLit = false;
    double changedAt = juce::Time::getMillisecondCounterHiRes();
    std::optional<paragon::updates::Answer> answer;
    juce::String message, version;
    juce::File unpacked;
    std::shared_ptr<std::atomic<double>> progress;
    std::unique_ptr<paragon::updates::Job<paragon::updates::Answer>> checkJob;
    std::unique_ptr<paragon::updates::Job<Downloaded>> downloadJob;
    std::shared_ptr<bool> alive = std::make_shared<bool> (true);   // (callAsync's guard)

    JUCE_DECLARE_NON_COPYABLE (PluginUpdater)
};
