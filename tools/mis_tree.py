#!/usr/bin/env python3
"""List the named object tree of a Starsiege .mis file (standard library only).

usage:  mis_tree.py [--find TEXT] [--class NAME] [--groups] [--tags] [--classes CSV] file.mis [...]
prints: one line per object:  path <TAB> class

  --find TEXT    only paths containing TEXT (case-insensitive)
  --class NAME   only objects of that class (Herc, Tank, Flyer, Turret, SimTrigger, StaticShape...)
  --groups       only the groups (the paths a script can hand to order(), Pick(), isGroupDestroyed())
  --tags         print the raw four-letter tag or #id instead of the class name
  --classes CSV  extra tag -> class names (a CSV with the columns fourcc or id, and class); the 24
                 classes found in the retail missions are built in

Scripts address these objects by the path printed here, written with '/' or '\\\\' inside quotes:
getObjectId("MissionGroup/Blue Base/gate"). Unnamed objects print as (unnamed) and cannot be
addressed by path. Names repeat when the mission maker did not rename copies (drop points);
a path then finds the first one.

Layout used: object = tag[4] | u32 class id, u32 size, u32 version,
payload, padded to an even length. A SimGroup ('SIMG') payload is u32 child count, the children,
then one name per child (u8 length + text; empty for unnamed objects). Shape groups ('Ssgp'),
drop-point groups ('ESDP') and camera-path groups ('SCPG') use the same layout. The top object is the
MissionGroup. Other classes' payloads are not decoded here.
Importable: tree(path) -> list of (path, tag); class_name(tag) -> class.
"""
import sys, struct, csv, os

NUMERIC = {256: 'StaticShape', 268: 'StaticInterior'}
CLASSES = {'SIMG': 'SimGroup', 'DPNT': 'SimDropPoint', 'mark': 'SimMarker', 'HERC': 'Herc',
           'SCPW': 'SimCameraWaypoint', 'TANK': 'Tank', 'trgr': 'SimTrigger', 'ESNM': 'ESNavMarker',
           'SVol': 'SimVolume', 'ESDP': 'ESDropPointGroup', 'TRRT': 'Turret', 'Ssgp': 'SimShapeGroup',
           'FLYR': 'Flyer', 'SCPG': 'SimCameraPathGroup', 'SCPR': 'SimCameraPathRep', 'ESpt': 'ESPalette',
           'STER': 'SimTerrain', 'SKPL': 'SimPlanet', 'SKYT': 'SimSky', 'SKSF': 'SimStarField',
           'SNOW': 'Snowfall', 'SGRE': 'ShapeGroupRep', '#256': 'StaticShape', '#268': 'StaticInterior'}
GROUPS = ('SIMG', 'Ssgp', 'ESDP', 'SCPG')


def class_name(tag, extra=None):
    return (extra or {}).get(tag) or CLASSES.get(tag, tag)


def _is_tag(b): return len(b) == 4 and all(32 < c < 127 for c in b)


def _parse(d, o, end):
    """Objects in d[o:end] -> list of (tag, payload_start, obj_end)."""
    out = []
    while o + 12 <= end:
        t = d[o:o + 4]; size, ver = struct.unpack_from('<II', d, o + 4)
        oend = o + 8 + size
        if size < 4 or oend > end: break
        tag = t.decode('latin-1') if _is_tag(t) else '#%d' % struct.unpack('<I', t)[0]
        out.append((tag, o + 12, oend))
        o = oend + (oend & 1)
    return out, o


def _group(d, p, oend, prefix, rows):
    """Try to read d[p:oend] as a group payload (u32 count, children, names). Appends the
    children to rows and returns True only if the layout fits exactly."""
    if p + 4 > oend: return False
    cnt = struct.unpack_from('<I', d, p)[0]
    if cnt == 0 or cnt > 20000: return False
    kids, q = [], p + 4
    for _ in range(cnt):
        if q + 12 > oend: return False
        t = d[q:q + 4]
        if not (_is_tag(t) or struct.unpack('<I', t)[0] in NUMERIC): return False
        one, q2 = _parse(d, q, min(oend, q + 8 + struct.unpack_from('<I', d, q + 4)[0]))
        if not one: return False
        kids.append(one[0]); q = q2
    names = []
    for _ in range(cnt):
        if q >= oend: return False
        n = d[q]
        if q + 1 + n > oend: return False
        names.append(d[q + 1:q + 1 + n].decode('latin-1')); q += 1 + n
    if q != oend: return False
    for (tag, ps, oe), name in zip(kids, names):
        path = prefix + '/' + (name or '(unnamed)')
        rows.append((path, tag))
        _group(d, ps, oe, path, rows)
    return True


def tree(path):
    with open(path, 'rb') as f: d = f.read()
    rows = [('MissionGroup', 'SIMG')]
    top, _ = _parse(d, 0, len(d))
    if not top or top[0][0] != 'SIMG': raise ValueError('not a mission file: ' + path)
    _group(d, top[0][1], top[0][2], 'MissionGroup', rows)
    return rows


def main(argv):
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(errors='backslashreplace')
        except Exception: pass
    argv = list(argv); extra, find, cls, groups, raw = {}, None, None, False, False
    def take(flag):
        i = argv.index(flag)
        if i + 1 >= len(argv): raise SystemExit('mis_tree.py: %s needs a value' % flag)
        v = argv[i + 1]; del argv[i:i + 2]; return v
    if '--classes' in argv:
        with open(take('--classes'), encoding='latin-1') as fh: crow = list(csv.DictReader(fh))
        for r in crow:
            if r.get('fourcc'): extra[r['fourcc']] = r['class']
            elif r.get('id'): extra['#' + r['id']] = r['class']
    if '--find' in argv: find = take('--find').lower()
    if '--class' in argv: cls = take('--class').lower()
    if '--groups' in argv: argv.remove('--groups'); groups = True
    if '--tags' in argv: argv.remove('--tags'); raw = True
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 2
    rc = 0
    for f in argv:
        try:
            rows = tree(f)
        except (OSError, ValueError, struct.error) as e:
            print('mis_tree.py: %s: %s' % (f, e), file=sys.stderr); rc = 1; continue
        if len(argv) > 1: print('# %s' % f)
        for p, t in rows:
            name = class_name(t, extra)
            if find and find not in p.lower(): continue
            if cls and name.lower() != cls: continue
            if groups and t not in GROUPS: continue
            print('%s\t%s' % (p, t if raw else name))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
