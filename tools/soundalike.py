#!/usr/bin/env python3
"""The sound-alike audit's driver (1.77.0, the owner's ask: find presets across the expansions that sound the same).

Plays every expansion preset on the "no two alike" check's probe as it really plays, its Zampler pack in place, then
compares every pair the way that check does and writes the closest pairs, with each preset's bank, slot and the name
PR7-K shows, for the owner to listen to.

The packs live in the owner's private repositories (ARYEZ/manuals, ARYEZ/zampler-packs), far too big to keep on disk
at once, so each pack is fetched into a throwaway thin clone, its presets rendered, and the clone deleted.

    python3 tools/soundalike.py build/tests/ParagonX1Tests OUT_FOLDER [--jobs 4] [--compare-only]

Left out: presets on libraries that aren't in those repositories (Polar Fox's samples, the owner's Viking Sand Dune
voices) and the public libraries' versions (the orchestra, the Salamander...): those play their synthesized fallback.
"""
import argparse, collections, concurrent.futures, os, re, shutil, struct, subprocess, sys

REPOS = { "zm": "https://github.com/ARYEZ/manuals.git", "zp": "https://github.com/ARYEZ/zampler-packs.git" }
SKIP = { "Viking Sand Dune", "Zampler Polar Fox" }
FRAMES_BANDS = 40


def run (cmd, **kw):
    return subprocess.run (cmd, check=True, capture_output=True, text=True, **kw)


def plan (tests, out):
    env = dict (os.environ, PARAGON_SOUNDALIKE=out, PARAGON_SOUNDALIKE_PLAN="1")
    run ([tests, "[.soundalike]"], env=env)
    rows = []
    for line in open (os.path.join (out, "plan.tsv"), encoding="utf-8"):
        f = line.rstrip ("\n").split ("\t")
        refs = [r for r in f[5].split ("|") if r]
        rows.append ({ "bank": f[1], "slot": f[2], "name": f[3], "type": f[4], "refs": refs })
    return rows


def folderOf (ref):
    m = re.match (r"\{sfz:([^}]+)\}/(.*)", ref)
    return (m.group (1), m.group (2)) if m else (None, None)


def directories (work):
    """Every folder in both repositories (trees only: a thin clone fetches no samples)."""
    found = collections.defaultdict (list)
    for key, url in REPOS.items():
        clone = os.path.join (work, "trees-" + key)
        if not os.path.isdir (clone):
            run (["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", url, clone])
        names = run (["git", "-C", clone, "ls-tree", "-r", "-d", "--name-only", "HEAD"]).stdout.split ("\n")
        for d in names:
            if d:
                found[d.rsplit ("/", 1)[-1].lower().replace ("_", " ")].append ((key, d))
    return found


def renderPack (tests, out, work, job, folder, places, slots, sfzPath):
    """Fetches one pack, renders its presets, deletes it."""
    here = os.path.join (work, "job%d" % job)
    shutil.rmtree (here, ignore_errors=True)
    os.makedirs (os.path.join (here, "libs"))
    try:
        key, path = places[0]
        clone = os.path.join (here, "repo")
        run (["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", REPOS[key], clone])
        run (["git", "-C", clone, "sparse-checkout", "set", "--no-cone", "/" + path + "/"])
        # The library's folder is the one holding the .sfz files (a pack can nest a same-named folder in itself).
        chosen = None
        for _, p in sorted (places, key=lambda kp: -len (kp[1])):
            if os.path.isfile (os.path.join (clone, p, sfzPath)):
                chosen = p
                break
        if chosen is None:
            return folder, "no .sfz found"
        os.symlink (os.path.join (clone, chosen), os.path.join (here, "libs", folder))
        only = os.path.join (here, "only.txt")
        open (only, "w").write ("\n".join (slots) + "\n")
        env = dict (os.environ, PARAGON_SOUNDALIKE=out, PARAGON_SOUNDALIKE_ONLY=only, PARAGON_LIBRARIES=os.path.join (here, "libs"),
                    PARAGON_TEST_HOME=os.path.join (here, "home"))
        run ([tests, "[.soundalike]"], env=env, timeout=7200)
        return folder, "%d rendered" % len (slots)
    except Exception as e:   # noqa: BLE001 (reported, the rest carries on)
        return folder, "failed: %s" % (getattr (e, "stderr", "") or e)
    finally:
        shutil.rmtree (here, ignore_errors=True)


def renderSynth (tests, out, work, job, slots):
    here = os.path.join (work, "synth%d" % job)
    os.makedirs (here, exist_ok=True)
    only = os.path.join (here, "only.txt")
    open (only, "w").write ("\n".join (slots) + "\n")
    env = dict (os.environ, PARAGON_SOUNDALIKE=out, PARAGON_SOUNDALIKE_ONLY=only, PARAGON_TEST_HOME=os.path.join (here, "home"))
    try:
        run ([tests, "[.soundalike]"], env=env, timeout=7200)
        return "synth %d" % job, "%d rendered" % len (slots)
    except Exception as e:   # noqa: BLE001
        return "synth %d" % job, "failed: %s" % (getattr (e, "stderr", "") or e)


def loadProbe (out, slot):
    status = os.path.join (out, slot + ".status")
    if not os.path.isfile (status):
        return None
    state, frames = open (status).read().split()
    if state != "ok":
        return None
    frames = int (frames)
    raw = open (os.path.join (out, slot + ".probe"), "rb").read()
    import numpy as np
    shape = np.frombuffer (raw, dtype=np.float32, count=frames * FRAMES_BANDS).reshape (frames, FRAMES_BANDS)
    level = np.frombuffer (raw, dtype=np.float32, count=frames, offset=frames * FRAMES_BANDS * 4)
    active = np.frombuffer (raw, dtype=np.int8, count=frames, offset=frames * (FRAMES_BANDS + 1) * 4) != 0
    return shape, level, active


def compare (out, rows, themed, limit):
    """Every pair, as the "no two alike" check's `apart`: the mean dB apart of each moment's spectrum shape where both
    are within 40 dB of their loudest, plus half the mean dB apart of the level where either is. Under 3 sounds like
    the same preset; unrelated presets measure about 19."""
    import numpy as np
    kept, shapes, levels, actives = [], [], [], []
    for r in rows:
        probe = loadProbe (out, r["slot"])
        if probe is None:
            continue
        kept.append (r)
        shapes.append (probe[0]); levels.append (probe[1]); actives.append (probe[2])
    S = np.stack (shapes).astype (np.float32)        # n x frames x 40
    L = np.stack (levels).astype (np.float32)        # n x frames
    A = np.stack (actives)                           # n x frames
    n = len (kept)
    pairs = []
    for i in range (n - 1):
        j = slice (i + 1, n)
        both = A[i][None, :] & A[j]
        either = A[i][None, :] | A[j]
        tone = (np.abs (S[j] - S[i][None]).mean (axis=2) * both).sum (axis=1)
        count = both.sum (axis=1)
        level = (np.abs (L[j] - L[i][None]) * either).sum (axis=1) / np.maximum (1, either.sum (axis=1))
        d = np.where (count >= 10, tone / np.maximum (1, count) + 0.5 * level, 99.0)
        for k in np.nonzero (d < limit)[0]:
            pairs.append ((float (d[k]), i, i + 1 + int (k)))
    pairs.sort()
    name = lambda r: themed.get (r["slot"], r["name"])
    lines = ["Sound-alike audit: pairs of expansion presets that measure alike on the same probe (A3 alone, then A3 C4 E4",
             "held; basses an octave down; macros at rest), closest first. The number is how far apart they measure:",
             "under 3 usually sounds like the same preset, 3-5 very close, 5-6 close; unrelated presets measure about 19.",
             "A close pair isn't proof of a repeat: listen and decide.", "",
             "%d presets compared (%d pairs under %.0f)." % (n, len (pairs), limit), ""]
    for d, i, j in pairs:
        a, b = kept[i], kept[j]
        lines.append ("%5.2f  %-6s %-32s (%s, %s)   <->   %-6s %-32s (%s, %s)" % (d, a["slot"], name (a), a["bank"], a["type"],
                                                                                 b["slot"], name (b), b["bank"], b["type"]))
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument ("tests")
    ap.add_argument ("out")
    ap.add_argument ("--jobs", type=int, default=4)
    ap.add_argument ("--compare-only", action="store_true")
    ap.add_argument ("--limit", type=float, default=6.0)
    a = ap.parse_args()
    tests, out = os.path.abspath (a.tests), os.path.abspath (a.out)
    os.makedirs (out, exist_ok=True)
    work = os.path.join (out, "work")
    os.makedirs (work, exist_ok=True)
    rows = plan (tests, out)
    if not a.compare_only:
        dirs = directories (work)
        packs = collections.defaultdict (list)
        synth, skipped = [], []
        for r in rows:
            folders = { folderOf (ref)[0] for ref in r["refs"] } - { None }
            if not folders:
                synth.append (r["slot"])
            elif folders & SKIP or any (not f.lower().startswith ("zampler") and f != "AENIGMA" for f in folders):
                skipped.append (r["slot"])   # Polar Fox, Sand Dune, the public libraries (the Salamander)
            elif len (folders) == 1:
                packs[next (iter (folders))].append (r)
            elif folders:
                skipped.append (r["slot"])
        print ("%d synth presets, %d packs, %d skipped" % (len (synth), len (packs), len (skipped)), flush=True)
        with concurrent.futures.ThreadPoolExecutor (a.jobs) as pool:
            futures = []
            step = (len (synth) + a.jobs - 1) // a.jobs
            for k in range (a.jobs):
                part = synth[k * step : (k + 1) * step]
                if part:
                    futures.append (pool.submit (renderSynth, tests, out, work, k, part))
            for job, (folder, presets) in enumerate (sorted (packs.items())):
                places = dirs.get (folder.lower().replace ("_", " "), [])
                if not places:
                    print ("%s: not in the repositories" % folder, flush=True)
                    continue
                sfzPath = folderOf (presets[0]["refs"][0])[1]
                futures.append (pool.submit (renderPack, tests, out, work, job, folder, places, [p["slot"] for p in presets], sfzPath))
            for f in concurrent.futures.as_completed (futures):
                what, result = f.result()
                print ("%s: %s" % (what, result), flush=True)
    themed = {}
    names = os.path.join (os.path.dirname (os.path.abspath (__file__)), "..", "resources", "preset_names.txt")
    for line in open (names, encoding="utf-8"):
        f = line.rstrip ("\n").split ("\t")
        if len (f) == 3:
            themed[f[0]] = f[2]
    report = compare (out, rows, themed, a.limit)
    open (os.path.join (out, "Sound-Alike Audit.txt"), "w", encoding="utf-8").write ("\n".join (report) + "\n")
    print ("\n".join (report[:40]))


if __name__ == "__main__":
    main()
