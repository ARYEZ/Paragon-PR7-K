#include "PluginUpdater.h"

#include "ElevatedStart.h"
#include "ui/Finish.h"

using namespace paragon::updates;

PluginUpdater::Store PluginUpdater::settingsFileStore()
{
    return { [] (const juce::String& key) { return Finish::getSetting (key); },
             [] (const juce::String& key, const juce::String& value) { Finish::setSetting (key, value); } };
}

PluginUpdater::PluginUpdater (Store s, bool host)
    : store (std::move (s)), inHost (host)
{
}

PluginUpdater::~PluginUpdater()
{
    *alive = false;
    // (the jobs cancel and wait for their threads; their answers never arrive)
    downloadJob.reset();
    checkJob.reset();
}

UpdateSource PluginUpdater::updateSource()
{
    UpdateSource source;
    source.repository = "ARYEZ/Paragon-PR7-K";
    source.product = "Paragon PR7-K";
    source.currentVersion = JucePlugin_VersionString;
    source.windowsAsset = "-Windows-VST3.zip";   // ParagonPR7-K-v1.36.0-Windows-VST3.zip
    source.linuxAsset = "-Linux-VST3.zip";
    source.macAsset = {};                        // (no macOS build since 0.71.0)
    source.userAgent = "Paragon-PR7-K updater";
    source.downloadFolder = juce::File::getSpecialLocation (juce::File::userDocumentsDirectory)
                                .getChildFile ("Paragon").getChildFile ("Paragon PR7-K").getChildFile ("Updates");
    return source;
}

juce::File PluginUpdater::bundleOf (const juce::File& module)
{
    // .../Paragon PR7-K.vst3/Contents/x86_64-win/Paragon PR7-K.vst3 (Windows: the module is called .vst3 too)
    // .../Paragon PR7-K.vst3/Contents/x86_64-linux/Paragon PR7-K.so
    for (auto f = module.getParentDirectory(); f.getFullPathName().isNotEmpty(); f = f.getParentDirectory())
    {
        if (f.getFileName().endsWithIgnoreCase (".vst3"))
            return f;
        if (f.getParentDirectory() == f)
            break;
    }
    return {};
}

juce::File PluginUpdater::loadedBundle()
{
    return bundleOf (juce::File::getSpecialLocation (juce::File::currentExecutableFile));
}

juce::String PluginUpdater::hostName()
{
    const juce::PluginHostType host;
    juce::String name = host.getHostDescription();
    if (name.isEmpty() || name.equalsIgnoreCase ("Unknown"))
        name = juce::File::getSpecialLocation (juce::File::hostApplicationPath).getFileNameWithoutExtension();
    return name.isEmpty() ? juce::String ("YOUR DAW") : name.toUpperCase();
}

HelperPlan PluginUpdater::installPlan (const juce::File& unpackedBundle, const juce::File& bundle, int pid, const juce::File& log)
{
    HelperPlan plan;
    plan.copies.push_back ({ unpackedBundle, bundle });   // (a folder's contents into the loaded bundle)
    plan.waitForPid = pid;
    // A DAW can stay open for days: the helper waits a week (its console window says it's waiting; closing it
    // cancels the update and nothing is copied).
    plan.waitSeconds = 7 * 24 * 60 * 60;
    plan.log = log;
    return plan;   // (thenStart none: the DAW isn't restarted)
}

UpdateSource PluginUpdater::source() const
{
    auto s = updateSource();
    if (downloadFolderForTest != juce::File())
        s.downloadFolder = downloadFolderForTest;
    return s;
}

//==============================================================================
bool PluginUpdater::getAutoCheck() const
{
    return store.get ("updateCheckAuto") != "0";   // (on unless switched off)
}

void PluginUpdater::setAutoCheck (bool on)
{
    store.set ("updateCheckAuto", on ? "1" : "0");
    sendSynchronousChangeMessage();   // (always on the message thread: the jobs answer through callAsync)
}

bool PluginUpdater::checkIfDue()
{
    if (! inHost || ! getAutoCheck() || isBusy() || phase != Phase::idle)
        return false;
    const auto now = juce::Time::currentTimeMillis();
    const auto last = store.get ("updateCheckLast").getLargeIntValue();
    if (last > 0 && now >= last && now - last < 24LL * 60 * 60 * 1000)
        return false;
    check (true);
    return true;
}

void PluginUpdater::check (bool quiet)
{
    if (downloadJob != nullptr)
        return;
    store.set ("updateCheckLast", juce::String (juce::Time::currentTimeMillis()));
    if (! quiet)
    {
        message.clear();
        setPhase (Phase::checking);
    }
    checkJob.reset();
    const auto src = source();
    checkJob = std::make_unique<Job<Answer>> (
        [src] (const std::atomic<bool>& cancelled) { return checkReleases (src, &cancelled); },
        [this, quiet, guard = alive] (Answer a)
        {
            // (the job is done: dropped later, not inside its own call)
            juce::MessageManager::callAsync ([this, guard] { if (*guard) checkJob.reset(); });
            takeAnswer (a, quiet);
        });
}

void PluginUpdater::takeAnswer (const Answer& a, bool quiet)
{
    if (a.reached)
        answer = a;
    keyLit = a.reached && a.newer;
    changedAt = juce::Time::getMillisecondCounterHiRes();
    if (quiet)
    {
        sendSynchronousChangeMessage();   // (always on the message thread: the jobs answer through callAsync)   // (a quiet check only lights the key)
        return;
    }
    message = a.reached ? juce::String() : a.error;
    setPhase (a.reached ? Phase::answered : Phase::failed);
}

void PluginUpdater::later()
{
    message.clear();
    setPhase (Phase::idle);
}

void PluginUpdater::setPhase (Phase p)
{
    phase = p;
    changedAt = juce::Time::getMillisecondCounterHiRes();
    sendSynchronousChangeMessage();   // (always on the message thread: the jobs answer through callAsync)
}

//==============================================================================
void PluginUpdater::download (bool install)
{
    if (! answer.has_value() || ! answer->asset.has_value() || downloadJob != nullptr)
        return;
    const auto src = source();
    const auto asset = *answer->asset;
    version = answer->newest;
    message.clear();
    progress = std::make_shared<std::atomic<double>> (0.0);
    auto shared = progress;
    const auto v = version;
    downloadJob = std::make_unique<Job<Downloaded>> (
        [src, asset, v, install, shared] (const std::atomic<bool>& cancelled)
        {
            Downloaded result;
            result.zip = downloadAsset (asset, src.downloadFolder, src, result.error, &cancelled,
                                        [shared] (double p) { shared->store (p); });
            if (result.error.isEmpty() && install && ! cancelled)
            {
                const auto into = src.downloadFolder.getChildFile (v);
                if (extractZip (result.zip, into, result.error))
                    result.unpacked = into;
            }
            return result;
        },
        [this, install, v, guard = alive] (Downloaded result) { if (*guard) downloadFinished (result, install, v); });
    setPhase (Phase::downloading);
}

void PluginUpdater::cancelDownload()
{
    if (downloadJob == nullptr)
        return;
    downloadJob->cancel();   // (its answer never comes; the part downloaded is deleted on its thread)
    juce::MessageManager::callAsync ([this, guard = alive] { if (*guard) downloadJob.reset(); });
    message = "CANCELLED: NOTHING WAS KEPT.";
    setPhase (Phase::answered);
}

void PluginUpdater::downloadFinished (const Downloaded& result, bool shouldInstall, const juce::String& v)
{
    juce::MessageManager::callAsync ([this, guard = alive] { if (*guard) downloadJob.reset(); });
    if (result.error.isNotEmpty())
    {
        message = "THE DOWNLOAD DIDN'T FINISH: " + result.error.toUpperCase() + ". NOTHING WAS CHANGED.";
        setPhase (Phase::answered);
        return;
    }
    if (! shouldInstall)
    {
        message = "DOWNLOADED: " + result.zip.getFullPathName();
        if (inHost) result.zip.revealToUser();   // (never in the tests)
        setPhase (Phase::downloaded);
        return;
    }
    install (result.unpacked, v, loadedBundle());
}

void PluginUpdater::install (const juce::File& unpackedFolder, const juce::String& v, const juce::File& bundle)
{
    version = v;
    unpacked = unpackedFolder;
    const auto product = source().product + ".vst3";
    auto newBundle = unpackedFolder.getChildFile (product);
    if (! newBundle.isDirectory())   // (a zip laid out differently: the bundle wherever it is)
        newBundle = bundleOf (findFileNamed (unpackedFolder, product));
    if (! newBundle.isDirectory())
    {
        message = "THE ZIP HAD NO " + product.toUpperCase() + ". IT'S UNPACKED IN " + unpackedFolder.getFullPathName();
        if (inHost) unpackedFolder.revealToUser();
        setPhase (Phase::installFailed);
        return;
    }
    if (! bundle.isDirectory())
    {
        message = "COULDN'T FIND THE PR7-K THIS DAW LOADED. COPY " + newBundle.getFullPathName() + " INTO YOUR VST3 FOLDER.";
        if (inHost) newBundle.getParentDirectory().revealToUser();
        setPhase (Phase::installFailed);
        return;
    }
    const auto folder = source().downloadFolder;
    const auto plan = installPlan (newBundle, bundle, pidForTest != 0 ? pidForTest : currentProcessId(),
                                   folder.getChildFile ("update log.txt"));
    if (notWritableForTest || ! canWriteTo (bundle))
    {
        // C:\Program Files\Common Files\VST3 without admin rights. (1.39.0, the owner's ask: updates install by
        // themselves) The same helper, started with administrator rights: Windows asks once (UAC), here, and the
        // helper then waits for the DAW as ever. Said no to, or not Windows: copied by hand, as before.
        juce::String why;
        if (startElevated != nullptr || (startHelperForReal && thisPlatform() == Platform::windows))
        {
            const auto script = folder.getChildFile (helperFileName());
            if (! folder.createDirectory() || ! script.replaceWithText (helperScript (plan), false, false,
                                                                        thisPlatform() == Platform::windows ? "\r\n" : "\n"))
                why = "couldn't write " + script.getFullPathName();
            else
            {
                const juce::File shell (juce::SystemStats::getEnvironmentVariable ("ComSpec", "C:\\Windows\\System32\\cmd.exe"));
                why = startElevated != nullptr ? startElevated (script)
                                               : juce::String (elevated::start (shell.getFullPathName().toStdString(),
                                                                                helperCommandLine (script.getFullPathName()).toStdString()));
                if (why.isEmpty())
                {
                    store.set ("updatePending", v);
                    message = "THE UPDATE INSTALLS WHEN YOU CLOSE " + hostName() + ".";
                    setPhase (Phase::waiting);
                    return;
                }
            }
        }
        message = "PR7-K'S FOLDER (" + bundle.getParentDirectory().getFullPathName() + ") CAN'T BE WRITTEN WITHOUT ADMIN RIGHTS"
                  + juce::String (why == "declined" ? ", AND WINDOWS WASN'T GIVEN PERMISSION. PRESS UPDATE AGAIN AND CHOOSE YES, OR "
                                                    : ". ")
                  + "CLOSE " + hostName() + ", THEN COPY " + product.toUpperCase() + " FROM THE FOLDER JUST OPENED OVER THE OLD ONE.";
        if (inHost) newBundle.getParentDirectory().revealToUser();
        setPhase (Phase::notWritable);
        return;
    }
    juce::String error;
    bool started = false;
    if (startHelperForReal)
        started = startHelper (plan, folder, error);
    else
        started = folder.createDirectory() && folder.getChildFile (helperFileName()).replaceWithText (helperScript (plan), false, false,
                                                                                                    thisPlatform() == Platform::windows ? "\r\n" : "\n");
    if (! started)
    {
        message = "COULDN'T START THE UPDATE (" + error.toUpperCase() + "). COPY " + product.toUpperCase()
                  + " FROM THE FOLDER JUST OPENED OVER THE OLD ONE, WITH " + hostName() + " CLOSED.";
        if (inHost) newBundle.getParentDirectory().revealToUser();
        setPhase (Phase::installFailed);
        return;
    }
    store.set ("updatePending", v);
    message = "THE UPDATE INSTALLS WHEN YOU CLOSE " + hostName() + ".";
    setPhase (Phase::waiting);
}

void PluginUpdater::noteThisVersion()
{
    const juce::String current (JucePlugin_VersionString);
    const auto last = store.get ("updateLastVersion");
    if (last.isNotEmpty() && compareVersions (current, last) > 0 && phase == Phase::idle)
    {
        version = current;
        message.clear();
        setPhase (Phase::updated);
    }
    if (last != current)
        store.set ("updateLastVersion", current);
    if (store.get ("updatePending").isNotEmpty() && compareVersions (current, store.get ("updatePending")) >= 0)
        store.set ("updatePending", {});
}
