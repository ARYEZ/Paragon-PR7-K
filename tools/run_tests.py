#!/usr/bin/env python3
"""Run the test suite split across several processes at once.

The suite is about 1,000 test cases and takes an hour one after another (on
GitHub's Windows machines, over an hour). The cases are independent, so this
runs them N at a time:

  python tools/run_tests.py BUILD/tests/ParagonX1Tests [--jobs N] [Catch2 test spec...]

How it splits them:
- It asks the test program for the list of cases and deals them into N shards,
  longest first onto the shard with the least work so far, by the times in
  tests/test_times.txt (cases it has no time for count as the median). Each
  shard keeps the list's order.
- The speed checks (a name with "CPU", or tagged [cpu] / [performance]) time
  themselves against limits, so they run afterwards, one after another, on a
  quiet machine: run alongside seven other shards they read up to 25% slow.
- Each run gets its own folders: PARAGON_TEST_HOME (the plugin's presets folder
  and settings file), HOME, TMP / TEMP / TMPDIR. So no two shards ever write the
  same file. On Linux each gets its own virtual display (xvfb-run -a) when
  there's no display.

It prints each shard's result as it finishes, the failures' output last, writes
each case's time to test_times.txt beside the test program (copy it over
tests/test_times.txt now and then to keep the balance good), and exits 1 if
anything failed.
"""

import argparse
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TIMES = os.path.join(HERE, '..', 'tests', 'test_times.txt')


def escape(name):
    # Catch2 test specs: \ escapes, "," separates, "[" opens a tag, "*" is a wildcard,
    # and a leading "~" or quote changes the meaning.
    out = []
    for ch in name:
        if ch in '\\,[]*"~':
            out.append('\\')
        out.append(ch)
    return ''.join(out)


def readTimes(path):
    times = {}
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                secs, _, name = line.rstrip('\n').partition('\t')
                if name:
                    times[name] = float(secs)
    except OSError:
        pass
    return times


def main():
    p = argparse.ArgumentParser()
    p.add_argument('binary')
    p.add_argument('--jobs', type=int, default=os.cpu_count() or 4)
    a, extra = p.parse_known_args()   # anything else goes to the test program (a test spec)
    extra = [x for x in extra if x != '--']

    binary = os.path.abspath(a.binary)
    if not os.path.exists(binary) and os.path.exists(binary + '.exe'):
        binary += '.exe'
    folder = os.path.dirname(binary)

    needsDisplay = sys.platform.startswith('linux') and not os.environ.get('DISPLAY')
    wrap = ['xvfb-run', '-a'] if needsDisplay and shutil.which('xvfb-run') else []

    def listed(spec):
        r = subprocess.run(wrap + [binary, '--list-tests', '--verbosity', 'quiet'] + spec,
                           capture_output=True, text=True, cwd=folder)
        return r, [l.strip() for l in r.stdout.splitlines() if l.strip()]

    r, names = listed(extra)
    if r.returncode != 0 or not names:
        print(r.stdout, r.stderr)
        print('no test cases found')
        return 1
    _, tagged = listed(['[cpu],[performance]'])
    timedSet = set(tagged) | {n for n in names if re.search(r'\bcpu\b', n, re.IGNORECASE)}
    timed = [n for n in names if n in timedSet]
    rest = [n for n in names if n not in timedSet]

    known = readTimes(TIMES)
    usual = statistics.median(known.values()) if known else 1.0
    jobs = max(1, min(a.jobs, len(rest)))
    loads = [0.0] * jobs
    groups = [[] for _ in range(jobs)]
    for n in sorted(rest, key=lambda n: -known.get(n, usual)):
        i = loads.index(min(loads))
        groups[i].append(n)
        loads[i] += known.get(n, usual)
    order = {n: k for k, n in enumerate(names)}
    for g in groups:
        g.sort(key=order.get)

    # Short paths: Windows allows 260 characters in a path, and a test unpacks a 160-character folder name (the
    # first 1.72.0 build failed so with each shard's folders under %TEMP%). On Windows the shards' folders sit at the
    # drive's root, shorter than %TEMP% itself.
    if sys.platform.startswith('win'):
        root = tempfile.mkdtemp(prefix='pt', dir=os.path.splitdrive(tempfile.gettempdir())[0] + os.sep)
    else:
        root = tempfile.mkdtemp(prefix='paragon-tests-')

    def start(label, mine):
        home = os.path.join(root, label)
        tmp = os.path.join(home, 't')
        os.makedirs(tmp)
        specs = os.path.join(root, label + '.txt')
        with open(specs, 'w', encoding='utf-8', newline='\n') as f:
            for n in mine:
                f.write(escape(n) + '\n')
        env = dict(os.environ)
        env.update({'PARAGON_TEST_HOME': home, 'HOME': home, 'TMP': tmp, 'TEMP': tmp, 'TMPDIR': tmp,
                    'XDG_CONFIG_HOME': os.path.join(home, '.config'),
                    'XDG_DATA_HOME': os.path.join(home, '.local', 'share')})
        log = open(os.path.join(root, label + '.log'), 'w+', encoding='utf-8', errors='replace')
        proc = subprocess.Popen(wrap + [binary, '--input-file', specs, '--durations', 'yes'],
                                stdout=log, stderr=subprocess.STDOUT, env=env, cwd=folder)
        return [label, len(mine), proc, log]

    started = time.time()
    failed = []
    measured = {}

    def finish(run):
        label, count, proc, log = run
        log.seek(0)
        text = log.read()
        for m in re.finditer(r'^\s*([0-9.]+) s: (.+?)\s*$', text, re.MULTILINE):
            if m.group(2) in order:
                measured[m.group(2)] = float(m.group(1))
        summary = [l for l in text.splitlines() if l.startswith(('test cases:', 'All tests passed'))]
        print('===== %s (%d cases) exit %d at %.1f min  %s'
              % (label, count, proc.returncode, (time.time() - started) / 60, ' '.join(summary)), flush=True)
        if proc.returncode != 0:
            failed.append((label, text))

    def wait(runs):
        left = list(runs)
        while left:
            for run in list(left):
                if run[2].poll() is not None:
                    left.remove(run)
                    finish(run)
            time.sleep(1)

    runs = []
    for i, g in enumerate(groups):
        if g:
            runs.append(start('s%d' % i, g))
            print('s%d: %d test cases, about %.1f min' % (i, len(g), loads[i] / 60), flush=True)
    wait(runs)
    if timed:
        print('speed checks: %d test cases, one after another' % len(timed), flush=True)
        wait([start('speed', timed)])

    with open(os.path.join(folder, 'test_times.txt'), 'w', encoding='utf-8', newline='\n') as f:
        for n in sorted(measured, key=lambda n: -measured[n]):
            f.write('%.3f\t%s\n' % (measured[n], n))

    for label, text in failed:
        lines = text.splitlines()
        keep = [k for k, l in enumerate(lines) if 'FAILED' in l]
        print('\n\n########## %s failed ##########' % label)
        shown = set()
        for k in keep:
            for j in range(max(0, k - 6), min(len(lines), k + 12)):
                if j not in shown:
                    shown.add(j)
                    print(lines[j])
            print('...')
        if not keep:
            print('\n'.join(lines[-60:]))
    print('\n%s in %.1f min (%d shards, %d test cases, %d speed checks)'
          % ('FAILED' if failed else 'All passed', (time.time() - started) / 60, len(runs), len(names), len(timed)))
    if not failed:
        shutil.rmtree(root, ignore_errors=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
