#!/usr/bin/env python3
"""Parse a Starsiege .mis (Darkstar persistent object stream) into an object tree.

usage: python3 -I parse_mission.py <outdir> <file.mis> [<file.mis> ...]
Framing observed in dm_city_on_the_edge.mis:
  object  = tag[4] u32 size (bytes after this field) u32 version, then payload, padded to even length
  SIMG (SimGroup) payload = u32 child_count, the children back to back, then names
Other classes' payloads are opaque here; their bytes are what that class's read() consumes.
Children of non-SIMG objects are found heuristically (a valid tag+size header right after a
u32 count), which is how ESDP drop-point groups holding DPNT entries are recognised.
Classes registered with a numeric id store that id (u32) where the tag would be ('#<id>').
Tags and ids are mapped to classes with outdir/persist_classes.csv.
writes outdir/mission_objects.csv: file, depth, offset, tag, class, version, size, read_func
Superseded for reading and editing by mis_tool.py (exact framing from the retail readers, every class's fields since 2026-12-15,
`mis_tool.py census` for the class counts); kept for its CSV listing.
"""
import sys, os, struct, csv, collections
od, files = sys.argv[1], sys.argv[2:]
reg = {}; nreg = {}
for r in csv.DictReader(open(os.path.join(od, 'persist_classes.csv'))):
    if r['fourcc']: reg[r['fourcc']] = (r['class'], r['read_func'])
    else: nreg[int(r['id'])] = (r['class'], r['read_func'])
def is_tag(b): return len(b) == 4 and all(32 < c < 127 for c in b)
def is_hdr(b):   # a fourcc tag, or the numeric id of a class registered without one
    return is_tag(b) or (len(b) == 4 and struct.unpack('<I', b)[0] in nreg)

rows = []
def parse(d, o, end, depth, fn):
    """parse consecutive objects in d[o:end]; returns number parsed"""
    n = 0
    while o + 12 <= end:
        tag = d[o:o + 4]
        if not is_hdr(tag): break
        size, ver = struct.unpack_from('<II', d, o + 4)
        oend = o + 8 + size
        if size < 4 or oend > end: break
        if is_tag(tag): t = tag.decode(); cls, rf = reg.get(t, ('?', ''))
        else:
            nid = struct.unpack('<I', tag)[0]; t = f'#{nid}'; cls, rf = nreg[nid]
        rows.append([fn, depth, f'{o:#x}', t, cls, ver, size, rf])
        p = o + 12
        if p + 4 <= oend:
            cnt = struct.unpack_from('<I', d, p)[0]
            if 0 < cnt < 10000 and is_hdr(d[p + 4:p + 8]):
                parse(d, p + 4, oend, depth + 1, fn)
        o = oend + (oend & 1); n += 1   # objects are padded to an even length
    return n

for f in files:
    d = open(f, 'rb').read()
    parse(d, 0, len(d), 0, os.path.basename(f))
with open(os.path.join(od, 'mission_objects.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['file', 'depth', 'offset', 'tag', 'class', 'version', 'size', 'read_func']); w.writerows(rows)
c = collections.Counter((r[3], r[4], r[5]) for r in rows)
for (t, cl, v), k in sorted(c.items(), key=lambda x: -x[1]):
    print(f'{t}  {cl:32s} v{v}  x{k}')
