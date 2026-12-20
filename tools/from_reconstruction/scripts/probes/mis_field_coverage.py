#!/usr/bin/env python3
"""Per-class count of .mis objects whose fields mis_tool.py decodes (place/vehicle/file/interior/trigger/groups) vs kept as hex.

usage: python3 -I scripts/probes/mis_field_coverage.py DIR [--payload] [--legacy]   (every *.mis under DIR, recursive, any case)
  --payload / --legacy are passed to mis_tool.dump (Herc/Tank/Flyer as the whole "payload"; the old part 1-2 form).
Written 2026-11-25 for the L-007 answer: data/install1000 -> 51 files, 4,982 decoded, 575 hex in 9 classes.
Gate: none needed (a count over mis_tool dump output; the totals equal the per-file object counts of dump).
Future uses: rerun after a class run adds fields to mis_tool.py, to update MIS_FORMAT.md and the lab.
2026-12-19 (S-038): mis_tool.py writes "fields" (the whole record) since 2026-12-15 and this probe did not know the key: it counted
1,376 decoded and 4,181 hex-only over the 51 lowercase *.mis. Now three columns: whole (children, "fields" or "payload"), view (the
record kept as "data" beside a partial view: place, vehicle, file, interior, trigger) and hex only ("data" alone; the reason mis_tool
gives in "refused" is counted). mis_tool.py is imported from one folder up (scripts/ here, both/scripts/ in the exchange) or beside
this file; files are found by *.mis in any case (the old glob missed the 24 retail multiplayer *.MIS).
Measured 2026-12-19, data/install1000 (retail 1.000; the stock 1.004 install holds the same 75 files, sha256 equal):
  default: 75 files, 7,852 objects: whole 7,097, view 755 (Herc 440, Tank 233, Flyer 82: "data" + "vehicle"), hex only 0
  --payload: whole 7,852, view 0, hex only 0;   --legacy: whole 1,490 (the groups), view 5,723, hex only 639 (8 classes)
  the 51 lowercase files alone (the old count's set): default whole 5,157, view 400, hex only 0 (the old probe on the same dump:
  1,376 decoded, 4,181 hex only); --legacy 5,154 decoded (976 + 4,178), 403 hex only (= the 2026-11-25 4,982 / 575 plus the 172
  SimTrigger nodes the trigger view decodes since 2026-11-26).
The object total equals parse_mission.py's row count over the same 75 files (7,852).
"""
import sys, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), HERE]; sys.dont_write_bytecode = True
import mis_tool as m
a = [x for x in sys.argv[1:] if not x.startswith('--')]
legacy, payload = '--legacy' in sys.argv, '--payload' in sys.argv
files = sorted(os.path.join(r, f) for r, _, n in os.walk(a[0]) for f in n if f.lower().endswith('.mis'))
whole = collections.Counter(); view = collections.Counter(); raw = collections.Counter(); why = collections.Counter()
KEYS = ('place', 'vehicle', 'file', 'interior', 'trigger')
def walk(n):
    c = n.get('class', '?')
    if 'children' in n:
        for ch in n['children']: walk(ch)
        whole[c] += 1
    elif 'fields' in n or 'payload' in n: whole[c] += 1
    elif any(k in n for k in KEYS): view[c] += 1
    else:
        raw[c] += 1
        if n.get('refused'): why[(c, n['refused'])] += 1
nf = 0
for f in files:
    j = m.dump(f, m.DEFAULT_CLASSES, legacy, payload)
    if j['objects']: nf += 1
    for n in j['objects']: walk(n)
print(nf, 'files with objects of', len(files), '*.mis;', 'objects', sum(whole.values()) + sum(view.values()) + sum(raw.values()))
print('whole record decoded:', sum(whole.values()), dict(whole.most_common()))
print('data + a partial view:', sum(view.values()), dict(view.most_common()))
print('hex only:', sum(raw.values())); [print(f'  {c:28s} {k}') for c, k in raw.most_common()]
for (c, w), k in why.most_common(): print(f'  refused {c}: {w} ({k})')
