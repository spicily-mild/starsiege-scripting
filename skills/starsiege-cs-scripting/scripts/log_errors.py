#!/usr/bin/env python3
"""Summarise the error lines in a Starsiege console.log, grouped by kind, so that no run is called good while the game
is printing errors.

Usage:  python3 -I log_errors.py CONSOLE_LOG [--since TEXT] [--all] [--skip REGEX]... [--errors]
  --since TEXT   start after the last line containing TEXT (default: the last start of the game, a line such as '----- 12/4/2026 -- 19:02:16 -----')
  --all          the whole file
  --skip REGEX   leave out the lines that match REGEX (your own echo() lines, e.g. --skip "^MYTEST"); may be repeated
  --errors       print only the error lines, not the other lines

Two lists. ERRORS: the lines in the forms the game uses for a fault ("X: Unknown command.", "SYNTAX ERROR",
"Could not locate object", "exec: invalid script file", "doesn't exist", "Unknown class", "bad managerId", "Error ...").
OTHER LINES: everything else that is not a normal start-up line, because a fault the list above does not know must not be
hidden; read them once, then leave your own echo() lines out with --skip. Numbers are replaced by N so that one fault is
one line. Exit code 1 when an error line is found, else 0. Standard library only.
"""
import os, re, sys

ERROR = re.compile(r"Unknown command|SYNTAX ERROR|syntax error|parse error|Could not locate|invalid script file|doesn't exist|"
                   r"Unknown class|bad managerId|\berror\b", re.I)
START = re.compile(r'-{3,} *\d{1,2}/\d{1,2}/\d{4}\b')     # the line the game writes at each start: month/day/year, a day or month below 10 with one figure or two
# Lines the game and the stock scripts print at every start: not faults
NORMAL = re.compile(r'^(Version|Build Note|Copyright|SUCCESS on PORT|connect size|Sending \d+ players|SPLASH|CREATING DUST|'
                    r'setting up generic|COMMAND LINE SERVER|Executing |exec\("repath\.cs"\);|messageCanvasDevice: simCanvasName|'
                    r'deleteObject: Object "Mission(Group|Cleanup)" doesn\'t exist)')   # the last: loadMission() at the first load


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 0
    path = argv[0]
    if not os.path.isfile(path):
        here = os.path.dirname(path) or '.'
        near = sorted(f for f in (os.listdir(here) if os.path.isdir(here) else []) if f.lower().endswith('.log'))
        print('log_errors: no such file: %s%s' % (path, '; in that folder: ' + ', '.join(near) if near else ''))
        return 2
    skips = []
    for i, a in enumerate(argv):
        if a in ('--since', '--skip'):
            if i + 1 >= len(argv) or argv[i + 1].startswith('--'):
                print('log_errors: %s needs a %s' % (a, 'text' if a == '--since' else 'regular expression')); return 2
            if a == '--skip':
                try: skips.append(re.compile(argv[i + 1]))
                except re.error as x: print('log_errors: --skip %r is no regular expression: %s' % (argv[i + 1], x)); return 2
    with open(path, 'rb') as f: lines = f.read().decode('latin-1').replace('\r\n', '\n').split('\n')
    start = 0
    if '--all' not in argv:
        if '--since' in argv:
            want = argv[argv.index('--since') + 1]
            idx = [i for i, l in enumerate(lines) if want in l]
        else:
            idx = [i for i, l in enumerate(lines) if START.match(l)]
        start = idx[-1] + 1 if idx else 0
    errors, other = {}, {}
    for l in lines[start:]:
        l = l.strip()
        if not l or NORMAL.match(l) or any(s.search(l) for s in skips):
            continue
        key = re.sub(r'\d+', 'N', l)[:160]
        into = errors if ERROR.search(l) else other
        into[key] = into.get(key, 0) + 1
    ne, no = sum(errors.values()), sum(other.values())
    print('%s: %d line(s) after line %d; %d error line(s) in %d kind(s); %d other line(s) in %d kind(s)' % (
        path, len(lines) - start, start, ne, len(errors), no, len(other)))
    if errors: print('ERRORS')
    for k, n in sorted(errors.items(), key=lambda kv: -kv[1]):
        print('%6d  %s' % (n, k))
    if other and '--errors' not in argv:
        print('OTHER LINES (not a known error form: read them; leave your own echo() lines out with --skip REGEX)')
        for k, n in sorted(other.items(), key=lambda kv: -kv[1]):
            print('%6d  %s' % (n, k))
    return 1 if ne else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
