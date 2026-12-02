#!/usr/bin/env python3
"""Summarise the error lines in a Starsiege console.log, grouped by kind, so that no run is called good while the game
is printing errors (2026-11-20: 1,400 'Could not locate object' lines went unread for an hour).

Usage:  python3 -I scripts/log_errors.py CONSOLE_LOG [--since TEXT] [--all]
  --since TEXT  start after the last line containing TEXT (default: the last session header '----- MM/DD/YYYY')
  --all         the whole file
Lines a test writes on purpose (timestamped [h:m:s ...] lines, SWEEP..., CLAUDE ..., VAR $..., R018, GOT, TEXT, NOTE,
ARENA, ONADD, ONDESTROYED, PILOT, DESIGN, LIVE, JOIN, LEAVE, KILL:,
MSG:, Executing ...) are not errors and are skipped. Numbers are replaced by N so that one fault is one line.
Standard library only.
"""
import os, re, sys

SKIP = re.compile(r'^(\[\d+:\d+:\d+ t=\d+[^\]]*\] |\[\d+:\d+:\d+\] |SWEEP|CLAUDE[ -]|VAR \$|R018|GOT|TEXT|NOTE|ARENA|ONADD|ONDESTROYED|PILOT|DESIGN|LIVE|JOIN|LEAVE|KILL:|MSG:|Executing |%|B\d|---|'
                  r'\[mem\.dll\]|mem\.dll|Version|Build Note|Copyright|This extension|the initial versions|SUCCESS on PORT|'
                  r'connect size|Sending \d+ players|SPLASH|CREATING DUST|setting up generic|isEqualIP|  where mask|'
                  r'COMMAND LINE SERVER|first dedicated|not the real player number|%player$|\s*where mask is|exec\("repath\.cs"\);|'
                  r'messageCanvasDevice: simCanvasName|deleteObject: Object "Mission(Group|Cleanup)" doesn\'t exist)')   # normal start-up lines


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 0
    path = argv[0]
    if not os.path.isfile(path):
        # 2026-11-29: a run folder was given console.log and the answer was a traceback; a run folder holds the server's
        # part as console_part.log (the client's as client_console_part.log)
        here = os.path.dirname(path) or '.'
        near = sorted(f for f in (os.listdir(here) if os.path.isdir(here) else []) if f.lower().endswith('.log'))
        print('log_errors: no such file: %s%s' % (path, '; in that folder: ' + ', '.join(near) if near else ''))
        return 2
    lines = open(path, 'rb').read().decode('latin-1').replace('\r\n', '\n').split('\n')
    start = 0
    if '--all' not in argv:
        if '--since' in argv:
            want = argv[argv.index('--since') + 1]
            idx = [i for i, l in enumerate(lines) if want in l]
        else:
            idx = [i for i, l in enumerate(lines) if re.match(r'-+ \d\d/\d\d/\d{4}', l)]
        start = idx[-1] + 1 if idx else 0
    groups, total = {}, 0
    for l in lines[start:]:
        l = l.strip()
        if not l or SKIP.match(l):
            continue
        key = re.sub(r'\d+', 'N', l)[:160]
        groups[key] = groups.get(key, 0) + 1
        total += 1
    print('%s: %d line(s) after line %d; %d possible error line(s) in %d kind(s)' % (path, len(lines) - start, start, total, len(groups)))
    for k, n in sorted(groups.items(), key=lambda kv: -kv[1]):
        print('%6d  %s' % (n, k))
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
