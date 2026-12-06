// CHECK FOR UPDATES (1.36.0): engine/Updates.h (PR7-S 0.299.1's, copied unchanged) with PR7-K's source,
// PluginUpdater's install for a plug-in, and the SETTINGS page with an answer handed in. The studio's tests
// (tests/UpdateTests.cpp at e2c3800) are taken over where they fit. `[.updates-live]` really asks GitHub and
// downloads the newest zip (hidden: run it by hand).
#include <catch2/catch_test_macros.hpp>

#include "engine/Updates.h"
#include "PluginEditor.h"
#include "PluginProcessor.h"
#include "PluginUpdater.h"
#include "ui/MainView.h"

#include <map>
#include <thread>

#if ! JUCE_WINDOWS
 #include <sys/stat.h>
#endif

using namespace paragon::updates;

namespace
{
    // Shaped like GitHub's answer for PR7-K (fields we don't read left out): newest first, a draft and a
    // prerelease that mustn't count, one release with no Linux zip.
    const char* releasesJson = R"([
      { "tag_name": "v9.2.0", "name": "Paragon PR7-K v9.2.0", "draft": true, "prerelease": false,
        "body": "a draft", "html_url": "https://example.com/draft", "assets": [] },
      { "tag_name": "v9.1.0-beta", "name": "beta", "draft": false, "prerelease": true,
        "body": "a prerelease", "html_url": "https://example.com/beta", "assets": [] },
      { "tag_name": "v9.0.0", "name": "Paragon PR7-K v9.0.0", "draft": false, "prerelease": false,
        "html_url": "https://github.com/ARYEZ/Paragon-PR7-K/releases/tag/v9.0.0",
        "body": "## 9.0.0\n\n**Bold news.** The `code` and [a link](https://example.com).\n\n- one\n- two\n\n\n## Installing\n\nDownload the zip for your computer below.",
        "assets": [
          { "name": "ParagonPR7-K-v9.0.0-Linux-VST3.zip", "size": 9000000,
            "browser_download_url": "https://github.com/ARYEZ/Paragon-PR7-K/releases/download/v9.0.0/ParagonPR7-K-v9.0.0-Linux-VST3.zip" },
          { "name": "ParagonPR7-K-v9.0.0-Windows-VST3.zip", "size": 12000000,
            "browser_download_url": "https://github.com/ARYEZ/Paragon-PR7-K/releases/download/v9.0.0/ParagonPR7-K-v9.0.0-Windows-VST3.zip" } ] },
      { "tag_name": "v8.0.0", "name": "Paragon PR7-K v8.0.0", "draft": false, "prerelease": false,
        "body": "## 8.0.0\n- **Seven** things.\n\n## Installing\nnot this", "html_url": "x",
        "assets": [ { "name": "ParagonPR7-K-v8.0.0-Windows-VST3.zip", "size": 10, "browser_download_url": "w" } ] },
      { "tag_name": "v1.0.0", "name": "Paragon PR7-K v1.0.0", "draft": false, "prerelease": false, "body": "old", "html_url": "z", "assets": [] }
    ])";

    UpdateSource sourceAt (const juce::String& version)
    {
        auto s = PluginUpdater::updateSource();
        s.currentVersion = version;
        return s;
    }

    PluginUpdater::Store memoryStore (std::shared_ptr<std::map<juce::String, juce::String>> memory)
    {
        return { [memory] (const juce::String& k) { const auto it = memory->find (k); return it != memory->end() ? it->second : juce::String(); },
                 [memory] (const juce::String& k, const juce::String& v) { (*memory)[k] = v; } };
    }

    Answer answerFor (const juce::String& current)
    {
        juce::String error;
        return answerFrom (sourceAt (current), parseReleases (releasesJson, error), thisPlatform());
    }

    // A release zip's layout: the bundle at its top.
    void makeBundle (const juce::File& at, const juce::String& binaryText)
    {
        const auto binary = at.getChildFile ("Contents").getChildFile ("x86_64-linux").getChildFile ("Paragon PR7-K.so");
        binary.getParentDirectory().createDirectory();
        binary.replaceWithText (binaryText);
        at.getChildFile ("Contents").getChildFile ("Resources").createDirectory();
        at.getChildFile ("Contents").getChildFile ("Resources").getChildFile ("moduleinfo.json").replaceWithText ("{}");
    }
}

TEST_CASE ("1.36.0: PR7-K's update source: its repository, version, zips and folder", "[updates]")
{
    const auto s = PluginUpdater::updateSource();
    CHECK (s.repository == "ARYEZ/Paragon-PR7-K");
    CHECK (s.product == "Paragon PR7-K");
    CHECK (s.currentVersion == JucePlugin_VersionString);
    CHECK (s.releasesUrl() == "https://api.github.com/repos/ARYEZ/Paragon-PR7-K/releases?per_page=30");
    CHECK (s.assetEndingFor (Platform::windows) == "-Windows-VST3.zip");
    CHECK (s.assetEndingFor (Platform::linux) == "-Linux-VST3.zip");
    CHECK (s.assetEndingFor (Platform::mac).isEmpty());
    CHECK (s.downloadFolder.getFullPathName().endsWith (juce::File::getSeparatorString() + juce::String ("Paragon") + juce::File::getSeparatorString()
                                                        + "Paragon PR7-K" + juce::File::getSeparatorString() + "Updates"));
    CHECK (s.notesEndAt == "## Installing");   // (the install text every release's notes end with)
}

TEST_CASE ("1.36.0: versions compare number by number", "[updates]")
{
    CHECK (compareVersions ("1.35.0", "1.36.0") < 0);
    CHECK (compareVersions ("0.99.0", "1.0.0") < 0);
    CHECK (compareVersions ("1.9.10", "1.9.9") > 0);      // (not as text)
    CHECK (compareVersions ("v1.36.0", "1.36.0") == 0);
    CHECK (compareVersions ("1.2", "1.2.0") == 0);
    CHECK (versionOfTag ("v1.36.0") == "1.36.0");
    CHECK (versionNumbers ("garbage").empty());
}

TEST_CASE ("1.36.0: GitHub's releases read, drafts and prereleases left out, the answer for this computer", "[updates]")
{
    juce::String error;
    const auto releases = parseReleases (releasesJson, error);
    CHECK (error.isEmpty());
    REQUIRE (releases.size() == 3);
    CHECK (releases[0].version == "9.0.0");

    const auto ours = answerFrom (sourceAt ("1.36.0"), releases, Platform::windows);
    CHECK (ours.reached);
    CHECK (ours.newer);
    CHECK (ours.newest == "9.0.0");
    REQUIRE (ours.since.size() == 2);   // 9.0.0 and 8.0.0, not ours or older
    REQUIRE (ours.asset.has_value());
    CHECK (ours.asset->name == "ParagonPR7-K-v9.0.0-Windows-VST3.zip");
    CHECK (answerFrom (sourceAt ("1.36.0"), releases, Platform::linux).asset->name == "ParagonPR7-K-v9.0.0-Linux-VST3.zip");
    CHECK (! answerFrom (sourceAt ("1.36.0"), releases, Platform::mac).asset.has_value());

    const auto notes = ours.notesText ("## Installing");
    CHECK (notes.contains ("Bold news. The code and a link."));
    CHECK (notes.contains ("- one\n- two"));
    CHECK (notes.contains ("- Seven things."));
    CHECK (! notes.contains ("Download the zip"));
    CHECK (! notes.contains ("**"));

    CHECK (! answerFrom (sourceAt ("9.0.0"), releases, Platform::windows).newer);
    CHECK (! answerFrom (sourceAt ("9.5.0"), releases, Platform::windows).newer);   // (ahead of the releases: a build here)

    juce::String limited;
    CHECK (parseReleases (R"({ "message": "API rate limit exceeded" })", limited).empty());
    CHECK (limited.contains ("rate limit"));
}

TEST_CASE ("1.36.0: the .vst3 bundle found from the module's path", "[updates]")
{
   #if JUCE_WINDOWS
    // Windows: the module inside is called .vst3 too; the bundle is the folder above Contents.
    const juce::File win ("C:\\Program Files\\Common Files\\VST3\\Paragon PR7-K.vst3\\Contents\\x86_64-win\\Paragon PR7-K.vst3");
    CHECK (PluginUpdater::bundleOf (win) == juce::File ("C:\\Program Files\\Common Files\\VST3\\Paragon PR7-K.vst3"));
    CHECK (PluginUpdater::bundleOf (juce::File ("C:\\Tools\\host.exe")) == juce::File());
   #else
    const juce::File linux ("/home/me/.vst3/Paragon PR7-K.vst3/Contents/x86_64-linux/Paragon PR7-K.so");
    CHECK (PluginUpdater::bundleOf (linux) == juce::File ("/home/me/.vst3/Paragon PR7-K.vst3"));
    // (a Windows-shaped tree on this computer: the inner file's own .vst3 name doesn't count)
    const juce::File inner ("/opt/VST3/Paragon PR7-K.vst3/Contents/x86_64-win/Paragon PR7-K.vst3");
    CHECK (PluginUpdater::bundleOf (inner) == juce::File ("/opt/VST3/Paragon PR7-K.vst3"));
    CHECK (PluginUpdater::bundleOf (juce::File ("/usr/bin/reaper")) == juce::File());
    CHECK (PluginUpdater::bundleOf (juce::File ("/")) == juce::File());
   #endif
    // In the tests the module is the test program: in no bundle.
    CHECK (PluginUpdater::loadedBundle() == juce::File());
}

TEST_CASE ("1.36.0: the helper waits for the DAW, copies the bundle over the loaded one, restarts nothing", "[updates]")
{
    const juce::File unpacked ("/home/me/Documents/Paragon/Paragon PR7-K/Updates/9.0.0/Paragon PR7-K.vst3");
    const juce::File loaded ("/home/me/.vst3/Paragon PR7-K.vst3");
    const auto plan = PluginUpdater::installPlan (unpacked, loaded, 4321, juce::File ("/home/me/update log.txt"));
    REQUIRE (plan.copies.size() == 1);
    CHECK (plan.copies[0].from == unpacked);
    CHECK (plan.copies[0].to == loaded);
    CHECK (plan.waitForPid == 4321);
    CHECK (plan.waitSeconds >= 24 * 60 * 60);   // (a DAW stays open for hours)
    CHECK (plan.thenStart == juce::File());
   #if ! JUCE_WINDOWS
    const auto sh = helperScript (plan, Platform::linux);
    CHECK (sh.contains ("while kill -0 4321"));
    CHECK (sh.contains ("cp -a '/home/me/Documents/Paragon/Paragon PR7-K/Updates/9.0.0/Paragon PR7-K.vst3'/. '/home/me/.vst3/Paragon PR7-K.vst3'/"));
    CHECK (! sh.contains ("nohup '"));   // (nothing started afterwards)
   #endif
    // The studio's 0.299.1 fix: on Windows the script runs through cmd.exe, never the .cmd file's own association.
    CHECK (helperCommandLine ("C:\\Users\\me\\Documents\\Paragon\\Paragon PR7-K\\Updates\\update.cmd")
           == "/d /c \"\"C:\\Users\\me\\Documents\\Paragon\\Paragon PR7-K\\Updates\\update.cmd\"\"");
}

TEST_CASE ("1.36.0: a release zip unpacked and the bundle found in it", "[updates]")
{
    const juce::TemporaryFile temp;
    const auto folder = temp.getFile();
    REQUIRE (folder.createDirectory());
    const auto source = folder.getChildFile ("source");
    makeBundle (source.getChildFile ("Paragon PR7-K.vst3"), "new synth");
    juce::ZipFile::Builder builder;
    for (const auto& entry : juce::RangedDirectoryIterator (source, true, "*", juce::File::findFiles))
        builder.addFile (entry.getFile(), 6, entry.getFile().getRelativePathFrom (source).replaceCharacter ('\\', '/'));
    const auto zip = folder.getChildFile ("ParagonPR7-K-v9.0.0-Linux-VST3.zip");
    {
        juce::FileOutputStream out (zip);
        REQUIRE (builder.writeToStream (out, nullptr));
    }
    const auto into = folder.getChildFile ("9.0.0");
    juce::String error;
    REQUIRE (extractZip (zip, into, error));
    CHECK (findFileNamed (into, "Paragon PR7-K.so").loadFileAsString() == "new synth");
    CHECK (into.getChildFile ("Paragon PR7-K.vst3").isDirectory());

    juce::String brokenError;
    folder.getChildFile ("broken.zip").replaceWithText ("not a zip");
    CHECK (! extractZip (folder.getChildFile ("broken.zip"), folder.getChildFile ("b"), brokenError));
    CHECK (brokenError.isNotEmpty());
}

TEST_CASE ("1.36.0: UPDATE: the helper set up, the message names the DAW; nowhere to put it says so", "[updates]")
{
    const juce::TemporaryFile temp;
    const auto folder = temp.getFile();
    const auto unpacked = folder.getChildFile ("Updates").getChildFile ("9.0.0");
    makeBundle (unpacked.getChildFile ("Paragon PR7-K.vst3"), "new");
    const auto loaded = folder.getChildFile ("VST3").getChildFile ("Paragon PR7-K.vst3");
    makeBundle (loaded, "old");

    auto memory = std::make_shared<std::map<juce::String, juce::String>>();
    PluginUpdater updater (memoryStore (memory), false);
    updater.downloadFolderForTest = folder.getChildFile ("Updates");
    updater.startHelperForReal = false;   // (written, not run)
    updater.pidForTest = 4321;
    updater.install (unpacked, "9.0.0", loaded);
    INFO (updater.getMessage());
    CHECK (updater.getPhase() == PluginUpdater::Phase::waiting);
    CHECK (updater.getMessage() == "THE UPDATE INSTALLS WHEN YOU CLOSE " + PluginUpdater::hostName() + ".");
    CHECK ((*memory)["updatePending"] == "9.0.0");
    const auto script = folder.getChildFile ("Updates").getChildFile (helperFileName()).loadFileAsString();
    CHECK (script.contains ("4321"));
    CHECK (script.contains (unpacked.getChildFile ("Paragon PR7-K.vst3").getFullPathName().replace ("%", "%%")));
    CHECK (loaded.getChildFile ("Contents").getChildFile ("x86_64-linux").getChildFile ("Paragon PR7-K.so").loadFileAsString() == "old");   // (nothing copied yet)

    // The loaded bundle not found (the tests' own case: no bundle round the test program).
    PluginUpdater lost (memoryStore (memory), false);
    lost.downloadFolderForTest = updater.downloadFolderForTest;
    lost.startHelperForReal = false;
    lost.install (unpacked, "9.0.0", juce::File());
    CHECK (lost.getPhase() == PluginUpdater::Phase::installFailed);
    CHECK (lost.getMessage().contains ("COPY"));

    // A zip without the bundle.
    PluginUpdater empty (memoryStore (memory), false);
    empty.startHelperForReal = false;
    empty.install (folder.getChildFile ("nothing"), "9.0.0", loaded);
    CHECK (empty.getPhase() == PluginUpdater::Phase::installFailed);

   #if ! JUCE_WINDOWS
    // A VST3 folder that can't be written (Program Files without admin rights): says so (root writes anyway: skipped).
    ::chmod (loaded.getFullPathName().toRawUTF8(), 0555);
    if (! canWriteTo (loaded))
    {
        PluginUpdater locked (memoryStore (memory), false);
        locked.downloadFolderForTest = updater.downloadFolderForTest;
        locked.startHelperForReal = false;
        locked.install (unpacked, "9.0.0", loaded);
        CHECK (locked.getPhase() == PluginUpdater::Phase::notWritable);
        CHECK (locked.getMessage().contains ("ADMIN"));
    }
    ::chmod (loaded.getFullPathName().toRawUTF8(), 0755);
   #endif
}

TEST_CASE ("1.39.0: UPDATE into a protected VST3 folder asks Windows for permission, then installs by itself", "[updates]")
{
    const juce::TemporaryFile temp;
    const auto folder = temp.getFile();
    const auto unpacked = folder.getChildFile ("Updates").getChildFile ("9.0.1");
    makeBundle (unpacked.getChildFile ("Paragon PR7-K.vst3"), "new");
    const auto loaded = folder.getChildFile ("VST3").getChildFile ("Paragon PR7-K.vst3");
    makeBundle (loaded, "old");
    auto memory = std::make_shared<std::map<juce::String, juce::String>>();

    // Given permission (Windows' prompt, stood in for): the same helper, waiting for the DAW.
    juce::File asked;
    PluginUpdater given (memoryStore (memory), false);
    given.downloadFolderForTest = folder.getChildFile ("Updates");
    given.startHelperForReal = false;
    given.notWritableForTest = true;
    given.pidForTest = 4321;
    given.startElevated = [&] (const juce::File& script) { asked = script; return juce::String(); };
    given.install (unpacked, "9.0.1", loaded);
    INFO (given.getMessage());
    CHECK (given.getPhase() == PluginUpdater::Phase::waiting);
    CHECK (given.getMessage() == "THE UPDATE INSTALLS WHEN YOU CLOSE " + PluginUpdater::hostName() + ".");
    CHECK ((*memory)["updatePending"] == "9.0.1");
    REQUIRE (asked == folder.getChildFile ("Updates").getChildFile (helperFileName()));
    const auto script = asked.loadFileAsString();
    CHECK (script.contains ("4321"));
    CHECK (script.contains (loaded.getFullPathName().replace ("%", "%%")));
    CHECK (script.contains (unpacked.getChildFile ("Paragon PR7-K.vst3").getFullPathName().replace ("%", "%%")));

    // Said no to: copied by hand, as before, and told to press UPDATE again and say yes.
    PluginUpdater refused (memoryStore (memory), false);
    refused.downloadFolderForTest = folder.getChildFile ("Updates");
    refused.startHelperForReal = false;
    refused.notWritableForTest = true;
    refused.startElevated = [] (const juce::File&) { return juce::String ("declined"); };
    refused.install (unpacked, "9.0.1", loaded);
    CHECK (refused.getPhase() == PluginUpdater::Phase::notWritable);
    CHECK (refused.getMessage().contains ("PRESS UPDATE AGAIN"));
    CHECK (refused.getMessage().contains ("ADMIN"));

    // No permission to ask for (not Windows, nothing stood in): copied by hand, the message as in 1.36.0.
    PluginUpdater plain (memoryStore (memory), false);
    plain.downloadFolderForTest = folder.getChildFile ("Updates");
    plain.startHelperForReal = false;
    plain.notWritableForTest = true;
    plain.install (unpacked, "9.0.1", loaded);
    CHECK (plain.getPhase() == PluginUpdater::Phase::notWritable);
    CHECK (! plain.getMessage().contains ("PRESS UPDATE AGAIN"));
    CHECK (loaded.getChildFile ("Contents").getChildFile ("x86_64-linux").getChildFile ("Paragon PR7-K.so").loadFileAsString() == "old");
}

#if ! JUCE_WINDOWS
TEST_CASE ("1.36.0: UPDATE for real: the helper waits for the DAW's process, then the new bundle replaces the loaded one", "[updates]")
{
    const juce::TemporaryFile temp;
    const auto folder = temp.getFile();
    const auto unpacked = folder.getChildFile ("Updates").getChildFile ("9.0.0");
    makeBundle (unpacked.getChildFile ("Paragon PR7-K.vst3"), "new");
    const auto loaded = folder.getChildFile ("VST3").getChildFile ("Paragon PR7-K.vst3");
    makeBundle (loaded, "old");
    const auto binary = loaded.getChildFile ("Contents").getChildFile ("x86_64-linux").getChildFile ("Paragon PR7-K.so");

    // A stand-in DAW: says its own id, then runs for a second.
    juce::ChildProcess daw;
    REQUIRE (daw.start (juce::StringArray { "/bin/sh", "-c", "echo $$; exec sleep 1" }));
    juce::String said;
    char buffer[1];   // (one byte at a time: JUCE reads the pipe with fread)
    for (int i = 0; i < 100 && ! said.containsChar ('\n'); ++i)
    {
        const auto got = daw.readProcessOutput (buffer, (int) sizeof (buffer));
        if (got > 0)
            said += juce::String::fromUTF8 (buffer, got);
        else
            juce::Thread::sleep (10);
    }
    const auto dawId = said.trim().getIntValue();
    REQUIRE (dawId > 0);
    std::thread reaper ([&daw] { daw.waitForProcessToFinish (10000); });   // (a finished child nobody waited for still answers kill -0)

    auto memory = std::make_shared<std::map<juce::String, juce::String>>();
    PluginUpdater updater (memoryStore (memory), false);
    updater.downloadFolderForTest = folder.getChildFile ("Updates");
    updater.pidForTest = dawId;
    updater.install (unpacked, "9.0.0", loaded);
    REQUIRE (updater.getPhase() == PluginUpdater::Phase::waiting);
    juce::Thread::sleep (300);
    CHECK (binary.loadFileAsString() == "old");   // (the DAW still running: nothing copied)
    reaper.join();
    const auto log = folder.getChildFile ("Updates").getChildFile ("update log.txt");
    for (int i = 0; i < 100 && ! log.loadFileAsString().contains ("Copied."); ++i)
        juce::Thread::sleep (50);
    INFO (log.loadFileAsString());
    CHECK (log.loadFileAsString().contains ("The program has quit."));
    CHECK (log.loadFileAsString().contains ("Copied."));
    CHECK (binary.loadFileAsString() == "new");
}
#endif

TEST_CASE ("1.36.0: UPDATED TO once, the first time a newer version opens", "[updates]")
{
    auto memory = std::make_shared<std::map<juce::String, juce::String>>();
    (*memory)["updateLastVersion"] = "1.0.0";
    (*memory)["updatePending"] = "1.0.1";
    {
        PluginUpdater updater (memoryStore (memory), false);
        updater.noteThisVersion();
        CHECK (updater.getPhase() == PluginUpdater::Phase::updated);
        CHECK (updater.getVersion() == JucePlugin_VersionString);
        CHECK ((*memory)["updateLastVersion"] == JucePlugin_VersionString);
        CHECK ((*memory)["updatePending"].isEmpty());
    }
    PluginUpdater again (memoryStore (memory), false);
    again.noteThisVersion();
    CHECK (again.getPhase() == PluginUpdater::Phase::idle);   // (once)

    auto first = std::make_shared<std::map<juce::String, juce::String>>();   // (never opened before: nothing to say)
    PluginUpdater fresh (memoryStore (first), false);
    fresh.noteThisVersion();
    CHECK (fresh.getPhase() == PluginUpdater::Phase::idle);
    CHECK ((*first)["updateLastVersion"] == JucePlugin_VersionString);
}

TEST_CASE ("1.36.0: the quiet check: only in a real DAW, once a day, and it can be switched off", "[updates]")
{
    auto memory = std::make_shared<std::map<juce::String, juce::String>>();
    PluginUpdater tests (memoryStore (memory), false);
    CHECK (! tests.checkIfDue());   // (not in a host: never asks by itself)
    CHECK (tests.getAutoCheck());   // (on unless switched off)
    tests.setAutoCheck (false);
    CHECK ((*memory)["updateCheckAuto"] == "0");

    // In a host, asked within the day or switched off: nothing.
    (*memory)["updateCheckAuto"] = "1";
    (*memory)["updateCheckLast"] = juce::String (juce::Time::currentTimeMillis() - 60 * 60 * 1000);
    PluginUpdater host (memoryStore (memory), true);
    CHECK (! host.checkIfDue());
    (*memory)["updateCheckAuto"] = "0";
    (*memory)["updateCheckLast"] = "0";
    CHECK (! host.checkIfDue());

    // The plug-in in the tests (no host) never asks; nor does the window opening.
    ParagonX1AudioProcessor processor;
    CHECK (! processor.getUpdater().checkIfDue());
    CHECK (! processor.getUpdater().isBusy());
}

TEST_CASE ("1.36.0: SETTINGS: the answer shown, the key lit by a quiet check, SETTINGS marked", "[updates][ui]")
{
    ParagonX1AudioProcessor processor;
    std::unique_ptr<juce::AudioProcessorEditor> editor (processor.createEditor());
    editor->setSize (1600, 900);
    auto* view = dynamic_cast<MainView*> (editor->getChildComponent (0));
    REQUIRE (view != nullptr);
    view->showPage (MainView::Page::settings);
    auto& page = view->getSettingsPage();
    auto& updater = processor.getUpdater();
    CHECK (page.getCheckUpdatesKey().isVisible());
    CHECK (page.getCheckUpdatesKey().getButtonText() == "CHECK FOR UPDATES");
    CHECK (page.getAutoUpdatesToggle().getToggleState());
    CHECK (! page.getUpdatePanel().isVisible());

    // A quiet check finding a newer version: only the key and SETTINGS change.
    updater.takeAnswer (answerFor (JucePlugin_VersionString), true);
    CHECK (page.getCheckUpdatesKey().getButtonText() == "UPDATE READY");
    CHECK (! page.getUpdatePanel().isVisible());
    view->refreshRigForTest();
    auto* settingsTab = dynamic_cast<IconButton*> (view->findChildWithID ("settingsTab"));
    REQUIRE (settingsTab != nullptr);
    CHECK (settingsTab->hasBadge());

    // The key shows the answer: 9.0.0 IS READY, the notes since ours, UPDATE / DOWNLOAD ONLY / LATER.
    page.getCheckUpdatesKey().onClick();
    auto& panel = page.getUpdatePanel();
    CHECK (panel.isVisible());
    CHECK (panel.getTitle() == "9.0.0 IS READY");
    CHECK (panel.getSubtitle().contains ("2 NEW VERSIONS"));
    CHECK (panel.getNotes().contains ("Bold news."));
    CHECK (panel.getUpdateKey().isVisible());
    CHECK (panel.getDownloadKey().isVisible());
    CHECK (panel.getLaterKey().getButtonText() == "LATER");
    CHECK (panel.getUpdateKey().isEnabled() == (thisPlatform() != Platform::mac));

    // LATER: back to ABOUT, the key still lit.
    panel.getLaterKey().onClick();
    CHECK (! panel.isVisible());
    CHECK (page.getCheckUpdatesKey().getButtonText() == "UPDATE READY");

    // Up to date.
    updater.takeAnswer (answerFor ("9.0.0"), false);
    CHECK (panel.isVisible());
    CHECK (panel.getTitle().startsWith ("UP TO DATE"));
    CHECK (panel.getCheckAgainKey().isVisible());
    CHECK (! panel.getUpdateKey().isVisible());
    CHECK (page.getCheckUpdatesKey().getButtonText() == "CHECK FOR UPDATES");

    // Not reached.
    Answer failed;
    failed.error = "Couldn't reach GitHub (no internet, or it's blocked)";
    updater.takeAnswer (failed, false);
    CHECK (panel.getTitle() == "COULDN'T CHECK FOR UPDATES");
    CHECK (panel.getSubtitle().contains ("COULDN'T REACH GITHUB"));

    // The switch saves.
    page.getAutoUpdatesToggle().setToggleState (false, juce::sendNotificationSync);
    CHECK (! updater.getAutoCheck());
}

TEST_CASE ("1.36.0: GitHub really asked and the newest zip downloaded and unpacked (needs the internet)", "[.updates-live]")
{
    auto source = PluginUpdater::updateSource();
    source.currentVersion = "0.1.0";
    const auto answer = checkReleases (source);
    INFO (answer.error);
    REQUIRE (answer.reached);
    CHECK (answer.newer);
    REQUIRE (answer.asset.has_value());
    CHECK (answer.asset->size > 1000000);
    std::printf ("Newest: %s, %d newer releases, this computer's zip: %s (%lld bytes)\n",
                 answer.newest.toRawUTF8(), (int) answer.since.size(), answer.asset->name.toRawUTF8(), (long long) answer.asset->size);

    const juce::TemporaryFile temp;
    juce::String error;
    const auto zip = downloadAsset (*answer.asset, temp.getFile(), source, error);
    INFO (error);
    REQUIRE (zip.existsAsFile());
    CHECK (zip.getSize() == answer.asset->size);
    const auto into = temp.getFile().getChildFile (answer.newest);
    REQUIRE (extractZip (zip, into, error));
    CHECK (into.getChildFile ("Paragon PR7-K.vst3").isDirectory());
    CHECK (PluginUpdater::bundleOf (findFileNamed (into, thisPlatform() == Platform::windows ? "Paragon PR7-K.vst3" : "Paragon PR7-K.so"))
           == into.getChildFile ("Paragon PR7-K.vst3"));

    // A short download is deleted and says so.
    auto shortAsset = *answer.asset;
    shortAsset.size += 10;
    juce::String shortError;
    CHECK (downloadAsset (shortAsset, temp.getFile().getChildFile ("short"), source, shortError) == juce::File());
    CHECK (shortError.contains ("short"));
    CHECK (temp.getFile().getChildFile ("short").getNumberOfChildFiles (juce::File::findFiles) == 0);
}

//==============================================================================
// GitHub's web pages when its API says no (Updates.cpp, the family's copy): the API answers 60 requests an hour
// per internet address, shared by every family app on the computer and PR7-U, which asks for all of them at once.
TEST_CASE ("Updates: the web pages stand in when GitHub's API says no", "[updates]")
{
    using namespace paragon::updates;
    const juce::String repo = "ARYEZ/Paragon-Example";

    // The latest release's page names its tag; a repository without one shows its releases list instead.
    REQUIRE (tagFromReleasePage ("<head><meta property=\"og:url\" content=\"/ARYEZ/Paragon-Example/releases/tag/v1.4.0\" />")
             == "v1.4.0");
    REQUIRE (tagFromReleasePage ("<meta property=\"og:url\" content=\"/ARYEZ/Paragon-Example/releases\" />").isEmpty());
    REQUIRE (tagFromReleasePage ("<html>nothing</html>").isEmpty());

    // The files list: every download link once (sizes aren't on the page).
    const auto files = assetsFromFilesList (
        "<a href=\"/ARYEZ/Paragon-Example/releases/download/v1.4.0/Example-v1.4.0-Windows-VST3.zip\" rel=\"nofollow\">"
        "<a href=\"/ARYEZ/Paragon-Example/releases/download/v1.4.0/Example-v1.4.0-Windows-VST3.zip\">"
        "<a href=\"/ARYEZ/Paragon-Example/archive/refs/tags/v1.4.0.zip\">"
        "<a href=\"/ARYEZ/Paragon-Example/releases/download/v1.4.0/Example-v1.4.0-Linux-VST3.zip\">");
    REQUIRE (files.size() == 2);
    CHECK (files[0].name == "Example-v1.4.0-Windows-VST3.zip");
    CHECK (files[0].url == "https://github.com/ARYEZ/Paragon-Example/releases/download/v1.4.0/Example-v1.4.0-Windows-VST3.zip");
    CHECK (files[0].size == 0);

    // The tag's CHANGELOG.md: each version's notes; nothing newer than the tag; the files on the tag's release.
    const juce::String changelog = "# Changelog\n\n## 1.5.0\n\n- Not out yet\n\n## 1.4.0\n\n- **New** sound\n- A fix\n\n"
                                   "## 1.3.2\n\n- Older\n\n## 1.2.0\n\n- Oldest\n";
    const auto releases = releasesFromChangelog (changelog, "v1.4.0", files, repo);
    REQUIRE (releases.size() == 3);
    CHECK (releases[0].version == "1.4.0");
    CHECK (releases[0].notes == "- **New** sound\n- A fix");
    CHECK (releases[0].page == "https://github.com/ARYEZ/Paragon-Example/releases/tag/v1.4.0");
    CHECK (releases[0].assets.size() == 2);
    CHECK (releases[1].version == "1.3.2");
    CHECK (releases[1].assets.empty());

    // The answer from them is the API's: every newer version's notes, the zip for this computer.
    UpdateSource source;
    source.repository = repo;
    source.product = "Paragon Example";
    source.currentVersion = "1.3.0";
    source.windowsAsset = "-Windows-VST3.zip";
    source.linuxAsset = "-Linux-VST3.zip";
    const auto answer = answerFrom (source, releases, Platform::windows);
    CHECK (answer.reached);
    CHECK (answer.newer);
    CHECK (answer.newest == "1.4.0");
    CHECK (answer.since.size() == 2);
    REQUIRE (answer.asset.has_value());
    CHECK (answer.asset->name == "Example-v1.4.0-Windows-VST3.zip");
    CHECK (answer.notesText().contains ("1.3.2"));

    // A CHANGELOG without the tag's section (or none at all): the release is still offered, without notes.
    const auto bare = releasesFromChangelog ({}, "v2.0.0", files, repo);
    REQUIRE (bare.size() == 1);
    CHECK (bare[0].version == "2.0.0");
    CHECK (bare[0].assets.size() == 2);

    CHECK (source.latestPageUrl() == "https://github.com/ARYEZ/Paragon-Example/releases/latest");
    CHECK (source.filesListUrl ("v1.4.0") == "https://github.com/ARYEZ/Paragon-Example/releases/expanded_assets/v1.4.0");
    CHECK (source.changelogUrl ("v1.4.0") == "https://raw.githubusercontent.com/ARYEZ/Paragon-Example/v1.4.0/CHANGELOG.md");
}
