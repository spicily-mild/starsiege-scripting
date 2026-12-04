#!/usr/bin/env python3
"""Per-class count of .mis objects whose fields mis_tool.py decodes (place/vehicle/file/interior/trigger/groups) vs kept as hex.

usage (repo root): python3 -I scripts/probes/mis_field_coverage.py DIR   (every *.mis under DIR, recursive)
Written 2026-11-25 for the L-007 answer: data/install1000 -> 51 files, 4,982 decoded, 575 hex in 9 classes.
Gate: none needed (a count over mis_tool dump output; the totals equal the per-file object counts of dump).
Future uses: rerun after a class run adds fields to mis_tool.py, to update MIS_FORMAT.md and the lab.
"""
import sys, json, subprocess, collections, glob, os, tempfile
files = sorted(glob.glob(sys.argv[1] + '/**/*.mis', recursive=True))
dec = collections.Counter(); raw = collections.Counter()
KEYS = ('place', 'vehicle', 'file', 'interior', 'trigger')
def walk(n):
    c = n.get('class', '?')
    if 'children' in n:
        for ch in n['children']: walk(ch)
        dec[c] += 1
    elif any(k in n for k in KEYS): dec[c] += 1
    else: raw[c] += 1
td = tempfile.mkdtemp()
for f in files:
    out = os.path.join(td, 'o.json')
    subprocess.run([sys.executable, '-I', 'scripts/mis_tool.py', 'dump', f, out], capture_output=True)
    for n in json.load(open(out))['objects']: walk(n)
print(len(files), 'files'); print('decoded:', sum(dec.values()), dict(dec.most_common()))
print('hex only:', sum(raw.values())); [print(f'  {c:28s} {k}') for c, k in raw.most_common()]
