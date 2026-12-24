#!/usr/bin/env python3
"""List the named object tree of a Starsiege .mis file (standard library only).

usage:  mis_tree.py [--find TEXT] [--class NAME] [--groups] [--tags] [--plain] [--classes CSV] file.mis [...]
prints: one line per object:  path <TAB> class [<TAB> what its record holds]

The third column, where the object's record has them: pos X Y Z (its position); rot X Y Z (rotation, radians, as
the record stores it [E, retail 1.000]; getPosition(obj, rot) also reads radians and setPosition takes degrees
[R, 1.003r and 1.000]); script class NAME (the mission editor's "Script Class": <class>::trigger::onEnter and the
like are called for it); shape FILE.dts (a StaticShape or Turret) or interior FILE.dis (a StaticInterior); team bits
N (NAME), the team a building or turret has in the mission: 1 Yellow, 2 Blue, 4 Red, 8 Purple, nothing for neutral (not a
team number; a vehicle's team is not read here); and for a SimTrigger its volume: box X Y Z to X Y Z (object space, around pos), and "Is Sphere on" where the
editor's switch is set. The trigger ends at its box either way, so a box of -20..20 reaches 20 metres from the middle,
plus the vehicle's own size; in a cube the switch changes nothing, in a flat or thin box it cuts the far parts off
[E, 1.004; a stock pad of that size caught a Herc at 20 m and not at 50, R, 1.004 and 1.000].
So a pad's trigger can be matched to its pad interior or shape by position. Read here: StaticShape, Turret,
StaticInterior, SimTrigger, and the markers (SimMarker, SimDropPoint, ESNavMarker: position only). Herc, Tank and
Flyer records are compressed and not read here: their lines have no third column.

  --find TEXT    only paths containing TEXT (case-insensitive)
  --class NAME   only objects of that class (Herc, Tank, Flyer, Turret, SimTrigger, StaticShape...)
  --groups       only the groups (the paths a script can hand to order(), Pick(), isGroupDestroyed())
  --tags         print the raw four-letter tag or #id instead of the class name
  --twice        only the objects whose path another object has too: a script's path reaches the first of them alone
  --plain        only the two columns path and class (the output before the third column was added)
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
MissionGroup. The records of the classes above are read by the .mis layout read from the retail 1.000 code [E]
(MIS_FORMAT.md, the notes that come with the mis_tool.py mission tools): StaticShape and Turret keep
position and rotation at bytes 0x2c and 0x38 of their data (after the version word), then the moving-shape data, the
shape name, and StaticShape's team and script class; a marker keeps its matrix at 0x18 and its position at 0x3c; a
StaticInterior begins with its team and script class, then the same shape data and its .dis file; a SimTrigger holds
its id, net flags and address, its script class, enabled, sphere, rate, collision mask, matrix, position and box.
A record that does not fit its layout is left out of the third column, never guessed.
Importable: tree(path) -> list of (path, tag); details(path) -> list of (path, tag, info dict);
class_name(tag) -> class; describe(info) -> the third column's text.
"""
import sys, struct, csv, os

MAX_ID = 0xffff          # a class with no four-letter tag stands as its number (256 StaticShape, 268 StaticInterior, 133 SimMagnet)
CLASSES = {'SIMG': 'SimGroup', 'DPNT': 'SimDropPoint', 'mark': 'SimMarker', 'HERC': 'Herc',
           'SCPW': 'SimCameraWaypoint', 'TANK': 'Tank', 'trgr': 'SimTrigger', 'ESNM': 'ESNavMarker',
           'SVol': 'SimVolume', 'ESDP': 'ESDropPointGroup', 'TRRT': 'Turret', 'Ssgp': 'SimShapeGroup',
           'FLYR': 'Flyer', 'SCPG': 'SimCameraPathGroup', 'SCPR': 'SimCameraPathRep', 'ESpt': 'ESPalette',
           'STER': 'SimTerrain', 'SKPL': 'SimPlanet', 'SKYT': 'SimSky', 'SKSF': 'SimStarField',
           'SNOW': 'Snowfall', 'SGRE': 'ShapeGroupRep', '#256': 'StaticShape', '#268': 'StaticInterior', '#133': 'SimMagnet'}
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
    children to rows (path, tag, payload start, object end) and returns True only if the layout fits exactly."""
    if p + 4 > oend: return False
    cnt = struct.unpack_from('<I', d, p)[0]
    if cnt == 0 or cnt > 20000: return False
    kids, q = [], p + 4
    for _ in range(cnt):
        if q + 12 > oend: return False
        t = d[q:q + 4]
        if not (_is_tag(t) or 0 < struct.unpack('<I', t)[0] <= MAX_ID): return False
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
        rows.append((path, tag, ps, oe))
        _group(d, ps, oe, path, rows)
    return True


def _rows(path):
    with open(path, 'rb') as f: d = f.read()
    top, _ = _parse(d, 0, len(d))
    if not top or top[0][0] != 'SIMG': raise ValueError('not a mission file: ' + path)
    rows = [('MissionGroup', 'SIMG', top[0][1], top[0][2])]
    if not _group(d, top[0][1], top[0][2], 'MissionGroup', rows): raise ValueError('its MissionGroup does not have the layout known here: no object listed')
    return d, rows


def tree(path):
    """[(path, tag)] of every object, MissionGroup first."""
    return [(p, t) for p, t, _, _ in _rows(path)[1]]


# ---- what a record holds (the layouts of MIS_FORMAT.md, read from the retail 1.000 code [E]) ------------------------
SHAPE_VERSIONS = bytes.fromhex('020000000200000002000000')       # SimTSShape, SimMovingShape, SimShape: 2, 2, 2


def _f3(d, at): return list(struct.unpack_from('<3f', d, at))


def _text(b):
    return b.decode('latin-1') if all(32 <= c < 127 for c in b) else None


def _moving_end(d, at):
    """The end of a SimMovingShape's data that starts at d[at] (its version word), or None."""
    if at + 72 > len(d): return None
    v = struct.unpack_from('<i', d, at)[0]
    q = at + 4 + 60                                     # SimShape: version, 8 values, position, rotation
    q += 40 + (4 if v == 1 else 0)                      # mask, flags, time scale, two delays, three sounds, collision mask, damage
    if q + 9 > len(d): return None
    state = d[q]; q += 9                                # state, time, way point
    if state in (2, 3): q += 48                         # the motion vectors
    return q if q <= len(d) else None


def _cstr32(d, at):
    """An i32 length that counts a closing NUL, the bytes: (text or '', end) or None."""
    if at + 4 > len(d): return None
    n = struct.unpack_from('<i', d, at)[0]
    if n == 0: return '', at + 4
    if n < 0 or at + 4 + n > len(d) or d[at + 3 + n] != 0: return None
    t = _text(d[at + 4:at + 3 + n])
    return (t, at + 4 + n) if t is not None else None


TEAMS = {0: '', 1: 'Yellow', 2: 'Blue', 4: 'Red', 8: 'Purple'}


def _shape(d):
    """StaticShape and Turret: position, rotation, shape file, team, script class. The team is the byte before the script
    class's length: 0, 1, 2, 4 or 8 in all 2,209 records of the 75 retail missions, and in every one of the 601 with a team
    whose name or script class holds a colour ("redBase", BlueHeal) it is that colour's bit [S]."""
    if len(d) < 0x44 or d[:12] != SHAPE_VERSIONS: return None
    info = {'pos': _f3(d, 0x2c), 'rot': _f3(d, 0x38)}
    q = _moving_end(d, 4)
    shape = _cstr32(d, q) if q else None
    if not shape: return info
    if shape[0]: info['shape'] = shape[0]
    hulk = _cstr32(d, shape[1])
    if not hulk: return info
    q = hulk[1] + 1 + 8 * 16                            # animation count, 8 slots of 16 bytes
    if q + 6 > len(d): return info
    v = struct.unpack_from('<i', d, q)[0]; q += 4 + (2 if v > 4 else 0) + 1      # StaticShape: version, two flags, team
    if q < len(d) and q + 1 + d[q] <= len(d):
        if d[q - 1] in TEAMS: info['team'] = d[q - 1]
        t = _text(d[q + 1:q + 1 + d[q]])
        if t: info['class'] = t
    return info


def _interior(d):
    """StaticInterior: team, script class, position, rotation, .dis file."""
    if len(d) < 6 or 6 + d[5] > len(d): return None
    b = 6 + d[5] + (1 if struct.unpack_from('<I', d, 0)[0] >= 3 else 0)
    if d[b:b + 12] != bytes.fromhex('040000000200000002000000') or len(d) < b + 121: return None
    info = {'team': d[4], 'pos': _f3(d, b + 0x2c), 'rot': _f3(d, b + 0x38)}
    t = _text(d[6:6 + d[5]])
    if t: info['class'] = t
    f = _cstr32(d, b + 117)
    if f and f[0]: info['interior'] = f[0]
    return info


def _trigger(d):
    """SimTrigger: script class, position, box, sphere."""
    if len(d) < 21: return None
    n = d[20]; b = 21 + n
    if b + 2 + 8 + 52 + 24 != len(d): return None
    info = {'pos': _f3(d, b + 50), 'box': (_f3(d, b + 62), _f3(d, b + 74))}
    t = _text(d[21:b])
    if t: info['class'] = t
    if d[b + 1]: info['sphere'] = True
    return info


def _marker(d):
    return {'pos': _f3(d, 0x3c)} if len(d) >= 0x48 else None


READERS = {'StaticShape': _shape, 'Turret': _shape, 'StaticInterior': _interior, 'SimTrigger': _trigger,
           'SimMarker': _marker, 'SimDropPoint': _marker, 'ESNavMarker': _marker}


def details(path, extra=None):
    """[(path, tag, info)] of every object: info holds what its record gives (pos, rot, class, shape, interior, team,
    box, sphere), or is empty."""
    d, rows = _rows(path)
    out = []
    for p, t, ps, oe in rows:
        read_it = READERS.get(class_name(t, extra))
        info = None
        if read_it:
            try: info = read_it(d[ps:oe])
            except struct.error: info = None
        out.append((p, t, info or {}))
    return out


def _n(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def describe(info):
    """The third column: the parts of info, in a fixed order, separated by '; '."""
    parts = []
    if 'pos' in info: parts.append('pos ' + ' '.join(_n(v) for v in info['pos']))
    if 'rot' in info: parts.append('rot ' + ' '.join(_n(v) for v in info['rot']))
    if 'class' in info: parts.append('script class ' + info['class'])
    if 'shape' in info: parts.append('shape ' + info['shape'])
    if 'interior' in info: parts.append('interior ' + info['interior'])
    if info.get('team'): parts.append('team bits %d%s' % (info['team'], ' (%s)' % TEAMS[info['team']] if info['team'] in TEAMS else ''))
    if 'box' in info: parts.append('box %s to %s' % (' '.join(_n(v) for v in info['box'][0]), ' '.join(_n(v) for v in info['box'][1])))
    if info.get('sphere'): parts.append('Is Sphere on')
    return '; '.join(parts)


def main(argv):
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(errors='backslashreplace')
        except Exception: pass
    argv = list(argv); extra, find, cls, groups, raw, plain = {}, None, None, False, False, False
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
    if '--plain' in argv: argv.remove('--plain'); plain = True
    twice = '--twice' in argv
    if twice: argv.remove('--twice')
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 2
    rc = 0
    for f in argv:
        try:
            rows = details(f, extra)
        except (OSError, ValueError, struct.error) as e:
            print('mis_tree.py: %s: %s' % (f, e), file=sys.stderr); rc = 1; continue
        if len(argv) > 1: print('# %s' % f)
        count = {}
        for p, _, _ in rows: count[p.lower()] = count.get(p.lower(), 0) + 1
        for p, t, info in rows:
            name = class_name(t, extra)
            if find and find not in p.lower(): continue
            if cls and name.lower() != cls: continue
            if groups and t not in GROUPS: continue
            if twice and (count[p.lower()] < 2 or p.endswith('(unnamed)')): continue
            more = '' if plain else describe(info)
            print('%s\t%s' % (p, t if raw else name) + ('\t' + more if more else ''))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
