#!/usr/bin/env python3
"""Run the test suite split across several processes at once.

The suite is about 1,000 test cases and takes an hour one after another (on
GitHub's Windows machines, over an hour). Every case is independent, so this
runs them N at a time:

  python tools/run_tests.py BUILD/tests/ParagonX1Tests [--jobs N] [-- extra Catch2 args]

How it splits them: it asks the test program for the list of cases, deals them
round-robin into N shards (so the heavy files, which sit together in the list,
are spread over every shard, and each shard keeps the list's order), and runs
each shard with its own folders: PARAGON_TEST_HOME (the plugin's presets folder
and settings file), HOME, TMP / TEMP / TMPDIR. So no two shards ever write the
same file. On Linux each shard gets its own virtual display (xvfb-run -a) when
there's no display.

It prints each shard's output as it finishes, the failures last, and exits 1 if
any shard failed.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time


def escape(name):
    # Catch2 test specs: \ escapes, "," separates, "[" opens a tag, "*" is a wildcard,
    # and a leading "~" or quote changes the meaning.
    out = []
    for ch in name:
        if ch in '\\,[]*"~':
            out.append('\\')
        out.append(ch)
    return ''.join(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('binary')
    p.add_argument('--jobs', type=int, default=os.cpu_count() or 4)
    p.add_argument('rest', nargs=argparse.REMAINDER)
    a = p.parse_args()
    extra = a.rest[1:] if a.rest[:1] == ['--'] else a.rest

    binary = os.path.abspath(a.binary)
    if not os.path.exists(binary) and os.path.exists(binary + '.exe'):
        binary += '.exe'

    needsDisplay = sys.platform.startswith('linux') and not os.environ.get('DISPLAY')
    wrap = ['xvfb-run', '-a'] if needsDisplay and shutil.which('xvfb-run') else []

    listed = subprocess.run(wrap + [binary, '--list-test-names-only'] + extra,
                            capture_output=True, text=True)
    names = [l.strip() for l in listed.stdout.splitlines() if l.strip()]
    if not names:
        print(listed.stdout, listed.stderr)
        print('no test cases found')
        return 1

    jobs = max(1, min(a.jobs, len(names)))
    root = tempfile.mkdtemp(prefix='paragon-tests-')
    shards = []
    for i in range(jobs):
        mine = names[i::jobs]
        home = os.path.join(root, 'shard%d' % i)
        tmp = os.path.join(home, 'tmp')
        os.makedirs(tmp)
        specs = os.path.join(root, 'shard%d.txt' % i)
        with open(specs, 'w', encoding='utf-8', newline='\n') as f:
            for n in mine:
                f.write(escape(n) + '\n')
        env = dict(os.environ)
        env.update({'PARAGON_TEST_HOME': home, 'HOME': home, 'TMP': tmp, 'TEMP': tmp, 'TMPDIR': tmp,
                    'XDG_CONFIG_HOME': os.path.join(home, '.config'),
                    'XDG_DATA_HOME': os.path.join(home, '.local', 'share')})
        log = open(os.path.join(root, 'shard%d.log' % i), 'w+', encoding='utf-8', errors='replace')
        proc = subprocess.Popen(wrap + [binary, '--input-file', specs] + extra,
                                stdout=log, stderr=subprocess.STDOUT, env=env)
        shards.append((i, len(mine), proc, log))
        print('shard %d: %d test cases' % (i, len(mine)), flush=True)

    started = time.time()
    failed = []
    left = list(shards)
    while left:
        for s in list(left):
            i, count, proc, log = s
            if proc.poll() is None:
                continue
            left.remove(s)
            log.seek(0)
            text = log.read()
            tail = '\n'.join(text.splitlines()[-3:])
            print('\n===== shard %d (%d cases) exit %d after %.1f min =====\n%s'
                  % (i, count, proc.returncode, (time.time() - started) / 60, tail), flush=True)
            if proc.returncode != 0:
                failed.append((i, text))
        time.sleep(2)

    for i, text in failed:
        print('\n\n########## shard %d failed: its output ##########\n%s' % (i, text))
    print('\n%s in %.1f min (%d shards, %d test cases)'
          % ('FAILED' if failed else 'All shards passed', (time.time() - started) / 60, jobs, len(names)))
    if not failed:
        shutil.rmtree(root, ignore_errors=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
