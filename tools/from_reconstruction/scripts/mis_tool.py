#!/usr/bin/env python3
"""Dump, build and check Starsiege .mis mission files at container level (the object tree), retail 1.000.

usage:  python3 -I mis_tool.py dump  FILE.mis [OUT.json] [--classes persist_classes_retail.csv] [--legacy]
        python3 -I mis_tool.py build SPEC.json OUT.mis
        python3 -I mis_tool.py check FILE.mis [FILE.mis ...] [--legacy]   (dump, build, compare the bytes; one line per file)
        python3 -I mis_tool.py census FILE.mis [FILE.mis ...]           (distinct files by sha256; per class: decoded / carried as bytes, why)
  --payload: Herc/Tank/Flyer as "payload" (the whole Vehicle record, build_vehicle_config.py) in place of "data" + "vehicle".
  --legacy: the part 1-2 form ("data" plus the partial views "place", "file", "interior", "trigger"); old specs build either way.
Standard library only. Written 2026-11-22 for the lab's request L-007 (part 1 of 3, the container; the fields of each class
come with that class's run of the reconstruction).

Framing (read from byte-exact retail code: Persistent::Base::store/load, SimSet::read 0x5800a0, SimGroup::read 0x58064c,
read_string; the Tribes form of persist.cpp has the same framing):
  object  = header u32 (a FOURCC tag, or the numeric id of a class registered without one), u32 size (bytes after this field),
            then u32 version and the class's own data; an odd size is followed by one pad byte (the block is even-length)
  group   = a class whose read is SimGroup::read (SimGroup, SimShapeGroup, SimCameraPathGroup, ESDropPointGroup ...):
            u32 child count, the children (objects as above), then one name per child (u8 length, the bytes; 0 = no name)
  set     = a class whose read is SimSet::read: the count and the children, no names
  other   = the class's data kept as hex ("data"); its fields are not decoded yet
  DICT / PERS blocks (a back-reference to an object already stored / a class stored by name) are kept as hex too.
JSON node: {"header": "SIMG" | "#268", "class": name or "?", "version": n, "children": [...], "data": hex, "tail": hex,
"pad": n or null}; a child of a group has "name" (null for none). "size" is written by dump for reading only; build recomputes it.
"pad" appears only when the pad byte is not 0, or as null when the file ends without it. The top level is {"format": "mis_tool 1", "objects": [...], "trailer": hex}.
To add an object, copy a node of the same class (e.g. a HERC from another mission) into a group's "children".
Part 2 (2026-11-22): StaticShape, Turret (Euler form) and SimMarker, SimDropPoint, ESNavMarker (matrix form) also get "place":
{"kind", "position": [x, y, z], "rotation": [x, y, z] radians | "matrix": 9 floats, rows}; build writes "place" back over those
bytes of "data", so editing the position there moves the object. Herc, Tank, Flyer get "vehicle": {vehicle_id, script_class, position, heading (radians), skin, pilot, veh_file}, read from the LZH-compressed
Vehicle record (Vehicle::read 0x481388, version 6); "pilot" is the pilot id (Vehicle::loadAIData 0x47b0bc: 1-15 the stock
DatPilot ids, others a Pilot the mission's .cs defines, -1 none); build re-encodes only an edited vehicle.
SimVolume and SimTerrain get "file" (the volume file, e.g. Mars.Sim.vol; the terrain's .ted file); build writes it back.
StaticInterior gets "interior": {team, class_name, sensorable (version 3), position, rotation (radians), file (the .dis), container,
states [initial, destroyed, light], lights_per_second, collisions_disabled, light_anims (count, read only)}; build writes it back
(a longer or shorter file or class name too). 333 of 333 retail nodes decode.
SimTrigger gets "trigger" (L-016, 2026-11-26): net_id, net_flags, net_address, script_class, enabled, sphere, rate,
collision_mask, matrix_flags, matrix, position, box_min, box_max (docs/MIS_FORMAT.md); gate: 170 of 170 distinct SimTrigger records of the 51 retail install missions decode and re-encode byte for byte (152 spheres; classes PurpleAmmo 17, PurpleHeal 16, BlueAmmo 16 ... Door1 2), and `check` still gives 51 of 51 files SAME.
Part 3 (2026-12-15): EVERY class that occurs in a held mission gets "fields": its whole record, field by field, read from the class's
read/write code (one function per class, rec_*, used for both directions; names from the reconstruction or Tribes; docs/MIS_FORMAT.md
lists each class). dump writes "fields" in place of "data" (and of the partial views) when the reader takes the whole record and the
writer gives it back byte for byte; otherwise the node keeps "data" and says why in "refused". build writes "fields" back; a node with
both "fields" and an older key is refused. Herc/Tank/Flyer: the payload belongs to the vehicle lane (build_vehicle_config.py): a HOOK
(payload_hook, below) uses its mis_payload_decode/mis_payload_encode when they exist; until then "data" + "vehicle" as before.
2026-12-18 (A-021): build_vehicle_config.py defines both. `--payload` (dump/check/census; dump(..., payload=True)) turns the hook ON:
every Herc/Tank/Flyer gets "payload" (the whole Vehicle record) and build writes it from "payload" alone. Off by default, so specs and
scripts that read or edit the "vehicle" view keep working (an edit of "vehicle" beside a "payload" would be lost); build takes
"payload" nodes either way. Gate recon/notes/a021/mis/gate.py (with --payload): retail 75 of 75 SAME, held 603 of 603 object
streams (930 distinct .mis now), census 0 carried as bytes (recon/notes/a021/mis/gate_summary.txt).
GATE (2026-12-15): all .mis under data/ (find data -iname '*.mis': 1,160 files, 791 distinct by sha256; retail install, archive,
picks, Nova, community maps, mods): `check` (every decoder on) gives 602 of 602 object-stream files byte-identical (600 SAME, 2
OTHER ENCODER = a community vehicle stream of another LZH encoder, valid); 189 refused: 188 Tribes/Torque text missions, 1 truncated
(ZZ_Blank.mis: its SIMG needs 11,973 bytes, the file has 11,967). `check --legacy` also 602 of 602. `census`: 74,555 objects,
62,271 in "fields", 9,022 groups, 3,262 carried as bytes, all Herc 1,985 / Tank 952 / Flyer 325 (the vehicle lane's payload; no
other class left). Retail install (data/install1000, 75 files): `check` 75 of 75 SAME. Edits read back (DM_City_on_the_Edge: a
StaticShape moved with a longer class and shape name, SimTerrain, SimSky, SimTrigger, a StaticInterior with one more light anim).

Gate (2026-11-22): `check` over the 75 .mis files of the retail 1.000 install (data/install1000) gives every file back byte for
byte (75 of 75 SAME); the parse finds the same objects as scripts/parse_mission.py.
2026-11-23 (S-016): the vehicle field script_class (it was skipped as "empty in every retail file": wrong, the vehicle
data is LZH-compressed): 778 unique .mis under data/, 3,044 vehicle records, 1,452 with a class (144 distinct); 186 vehicles of
HA1/HB1/CC1/DM_Moonstrike: unchanged round trip identical 186, an edited class reads back with the other fields equal 186.
`check` also requires every vehicle stream to be canonical (NONCANON otherwise) and refuses a file with no object (NOT A MISSION).
Over all 994 .mis held (2026-11-23): 805 SAME; 186 NOT A MISSION (185 Tribes text missions, 1 truncated: ZZ_Blank.mis); 3 with
one Tank stream each not in the retail writer's form (community maps h_/c_FiRe_Origins, Pentagon). Correction 2026-11-23: these are
not cut; they are full length and code the record's last symbol differently (another encoder; first differing bit 361 of 367). The lab
(R-032) found those Tanks created on 1.000. `check` now says OTHER ENCODER for such a stream (passes) and SHORT for one shorter than
the game's reader needs (vehicle_reader_need; fails): the old tool's cut, whose Hercs the lab found missing.
2026-11-23 (lab ScriptClass/EditorPilot: edited Hercs not created): vehicle_put fixed (it cut the stream's last zero byte when our
padding decoder still read the record; real code bits in 149 of 400). Now: a forced re-encode of every unchanged vehicle of the 51
distinct install missions gives retail's bytes, 400 of 400; pilot + class edits read back, 400 of 400; check still 75 of 75 SAME.
"""
import sys, os, json, struct, csv
sys.dont_write_bytecode = True      # run in place from the exchange: never leave __pycache__ in the reconstruction's drop (2026-11-23)

HERE = os.path.dirname(os.path.abspath(__file__))
_BOTH = os.path.join(HERE, '..', '..', 'both', 'scripts')  # exchange: the oracles sit in archive/scripts, their imports in both/scripts (archive note 2026-12-19 03:50 UTC)
if os.path.isdir(_BOTH): sys.path.append(_BOTH)
DEFAULT_CLASSES = os.path.join(HERE, '..', 'tables', 'persist_classes_retail.csv')
GROUP_READS = {0x58064c, 0x48818c}   # SimGroup::read; ESDropPointGroup::read (calls SimGroup::read and nothing else)
SET_READS = {0x5800a0}               # SimSet::read

# Part 2 of L-007 (2026-11-22): where a class keeps its place in its data (offsets into "data", i.e. after the class version word).
# Euler form, read by SimShape::read (byte-exact Tribes form): after the version words of SimTSShape, SimMovingShape and SimShape
# (2, 2, 2) come flags, damage values, then Point3F position at 0x2c and EulerF rotation (radians) at 0x38.
# Matrix form, read by SimMarker::read (byte-exact): after the base data a TMat3F at 0x14 = Int32 flags, float m[3][3] at 0x18
# (rows), Point3F position at 0x3c (SimDropPoint and ESNavMarker derive from SimMarker).
PLACE = {'StaticShape': 'euler', 'Turret': 'euler', 'SimMarker': 'matrix', 'SimDropPoint': 'matrix', 'ESNavMarker': 'matrix'}

def get_place(cls, d):
    kind = PLACE.get(cls)
    if kind == 'euler' and len(d) >= 0x44 and d[:12] == bytes.fromhex('020000000200000002000000'):
        return {'kind': 'euler', 'position': list(struct.unpack_from('<3f', d, 0x2c)),
                'rotation': list(struct.unpack_from('<3f', d, 0x38))}
    if kind == 'matrix' and len(d) >= 0x48:
        return {'kind': 'matrix', 'position': list(struct.unpack_from('<3f', d, 0x3c)),
                'matrix': list(struct.unpack_from('<9f', d, 0x18))}
    return None

# File names (2026-11-22, L-007): SimVolume::read (byte-exact Tribes form) = the base data (0x14 B), then readSTString (u8 length,
# the bytes) = the volume file; SimTerrain::read version 3 = the base data, context, visibility and detail (fixed sizes), then the
# .ted file name at 0x44 the same way. Checked on all 75 retail files (154 volumes, 75 terrains).
FILE_AT = {'SimVolume': 0x14, 'SimTerrain': 0x44}

def get_file(cls, d):
    at = FILE_AT.get(cls)
    if at is None or len(d) <= at or at + 1 + d[at] > len(d): return None
    s = d[at + 1:at + 1 + d[at]]
    if not s or not all(32 <= c < 127 for c in s): return None
    return s.decode('latin-1')

def put_file(cls, d, name):
    at = FILE_AT[cls]; s = name.encode('latin-1')
    if len(s) > 255: raise SystemExit('file name longer than 255 bytes: %r' % name)
    return d[:at] + bytes([len(s)]) + s + d[at + 1 + d[at]:]

# StaticInterior (2026-11-22, L-007, from its class run: StaticInterior::read 0x457e78 and SimInteriorShape::read, both byte-exact):
# u32 version (3; 2 in 7 retail nodes), u8 team (bits 1, 2, 4, 8; 0 none), class name (u8 length, the bytes), from version 3 a u8 the
# inspector calls "sensorable" (SI_IDITG_SENSORABLE); then SimInteriorShape: u32 version 4 and the SimMovingShape/SimShape data
# (versions 2, 2, position at +0x2c, rotation at +0x38 as for StaticShape); at +117 the interior file as a String (u32 length
# counting a closing NUL, the bytes, the NUL), then u8 container flag, u32 initial / destroyed / light state, u32 lights per second,
# u8 collisions disabled, u32 n and n x 16 bytes of light animation parameters. Checked on all 333 nodes of the 75 retail files.
def _si_base(d):
    if len(d) < 6 or 6 + d[5] > len(d): return None
    b = 6 + d[5] + (1 if struct.unpack_from('<I', d, 0)[0] >= 3 else 0)
    if d[b:b + 12] != bytes.fromhex('040000000200000002000000') or len(d) < b + 121: return None
    n = struct.unpack_from('<I', d, b + 117)[0]; f = b + 121
    if n < 1 or f + n + 22 > len(d) or d[f + n - 1] != 0: return None
    k = struct.unpack_from('<I', d, f + n + 18)[0]
    if f + n + 22 + 16 * k != len(d): return None
    return b, f, n

def get_interior(d):
    r = _si_base(d)
    if r is None: return None
    b, f, n = r; t = f + n
    v = {'team': d[4], 'class_name': d[6:6 + d[5]].decode('latin-1'),
         'position': list(struct.unpack_from('<3f', d, b + 0x2c)), 'rotation': list(struct.unpack_from('<3f', d, b + 0x38)),
         'file': d[f:f + n - 1].decode('latin-1'), 'container': d[t],
         'states': list(struct.unpack_from('<3i', d, t + 1)), 'lights_per_second': struct.unpack_from('<i', d, t + 13)[0],
         'collisions_disabled': d[t + 17], 'light_anims': struct.unpack_from('<I', d, t + 18)[0]}
    if struct.unpack_from('<I', d, 0)[0] >= 3: v['sensorable'] = d[6 + d[5]]
    return v

def put_interior(d, v):
    r = _si_base(d)
    if r is None: raise SystemExit('StaticInterior data not in the known layout; edit "data" instead')
    b, f, n = r; ver = struct.unpack_from('<I', d, 0)[0]
    cn = v['class_name'].encode('latin-1'); fn = v['file'].encode('latin-1') + b'\0'
    if len(cn) > 255: raise SystemExit('class name longer than 255 bytes')
    head = struct.pack('<I', ver) + bytes([v['team'] & 0xff, len(cn)]) + cn + (bytes([v.get('sensorable', 1) & 0xff]) if ver >= 3 else b'')
    mid = bytearray(d[b:b + 117])
    struct.pack_into('<3f', mid, 0x2c, *v['position']); struct.pack_into('<3f', mid, 0x38, *v['rotation'])
    tail = bytearray(d[f + n:])
    tail[0] = v['container'] & 0xff; struct.pack_into('<3i', tail, 1, *v['states']); struct.pack_into('<i', tail, 13, v['lights_per_second'])
    tail[17] = v['collisions_disabled'] & 0xff
    return head + bytes(mid) + struct.pack('<I', len(fn)) + fn + bytes(tail)

def get_trigger(d):
    """SimTrigger record (L-016, 2026-11-26), read from byte-exact retail code: SimTrigger::write 0x673194 / read 0x673264
    (recon/common/code/simTrigger.cpp, in the relink) after SimNetObject::write 0x58bdc0 (recon/sim/code/simNetObject.cpp, in
    the relink): u32 id (0 for a dynamic id), u32 netFlags (0x200 = Locked), 12 bytes SimAddress (written as a blank one),
    u8 length + script class text (0 = none), u8 enabled, u8 sphere, f32 rate (s between onContact calls), u32 collision mask,
    TMat3F (i32 flags, 9 floats rows, Point3F position), Box3F (min xyz, max xyz; object space, around the position)."""
    if len(d) < 21: return None
    n = d[20]; b = 21 + n
    if b + 2 + 8 + 52 + 24 != len(d): return None
    return {'net_id': struct.unpack_from('<I', d, 0)[0], 'net_flags': struct.unpack_from('<I', d, 4)[0],
            'net_address': d[8:20].hex(), 'script_class': d[21:b].decode('latin-1'),
            'enabled': d[b], 'sphere': d[b + 1], 'rate': struct.unpack_from('<f', d, b + 2)[0],
            'collision_mask': struct.unpack_from('<I', d, b + 6)[0],
            'matrix_flags': struct.unpack_from('<i', d, b + 10)[0], 'matrix': list(struct.unpack_from('<9f', d, b + 14)),
            'position': list(struct.unpack_from('<3f', d, b + 50)),
            'box_min': list(struct.unpack_from('<3f', d, b + 62)), 'box_max': list(struct.unpack_from('<3f', d, b + 74))}

def put_trigger(d, v):
    if get_trigger(d) is None: raise SystemExit('SimTrigger data not in the known layout; edit "data" instead')
    cn = v['script_class'].encode('latin-1')
    if len(cn) > 255: raise SystemExit('script class longer than 255 bytes (StreamIO::writeString cuts it there)')
    return (struct.pack('<II', v['net_id'], v['net_flags']) + bytes.fromhex(v['net_address']) + bytes([len(cn)]) + cn
            + bytes([v['enabled'] & 0xff, v['sphere'] & 0xff]) + struct.pack('<fI', v['rate'], v['collision_mask'])
            + struct.pack('<i9f3f', v['matrix_flags'], *v['matrix'], *v['position'])
            + struct.pack('<3f3f', *v['box_min'], *v['box_max']))

# ---------------------------------------------------------------------------------------------------------------------------------
# Part 3 (2026-12-15): every class's own data field by field ("fields"), from the class's read/write code. One function per class
# describes its record; the same function reads (Rd) and writes (Wr) it, so dump and build cannot drift apart. Nested dicts follow
# the C++ class chain (e.g. {"SimNetObject": {...}, "SimMarker": {...}}). Names are the reconstruction's member names or the Tribes
# names where the Tribes form is unchanged; a name marked GUESS in the recon header is a guess here too (see docs/MIS_FORMAT.md).
# A float that is NaN or infinite is kept as its bits ("0x7fc00000"); bool fields stay numbers (a stray value is kept as it is);
# pad bytes of a struct appear only when not zero ("pad..": hex).
class Refuse(Exception):
    """the record does not fit the class's reader: the node keeps "data" (with the reason in the census)"""

class Rd:
    def __init__(self, d, ver, out=None): self.d, self.p, self.ver, self.v = d, 0, ver, ({} if out is None else out)
    def take(self, n):
        if n < 0 or self.p + n > len(self.d): raise Refuse('runs past the record (%d+%d of %d)' % (self.p, n, len(self.d)))
        b = self.d[self.p:self.p + n]; self.p += n; return b
    def _num(self, k, fmt, n):
        x = struct.unpack('<' + fmt, self.take(n))[0]; self.v[k] = x; return x
    def u8(self, k): return self._num(k, 'B', 1)
    def i8(self, k): return self._num(k, 'b', 1)
    def u16(self, k): return self._num(k, 'H', 2)
    def u32(self, k): return self._num(k, 'I', 4)
    def i32(self, k): return self._num(k, 'i', 4)
    def f32(self, k):
        b = self.take(4); x = struct.unpack('<f', b)[0]
        self.v[k] = x if x == x and abs(x) != float('inf') else '0x%08x' % struct.unpack('<I', b)[0]; return self.v[k]
    def fv(self, k, n):
        out = []
        for i in range(n):
            b = self.take(4); x = struct.unpack('<f', b)[0]
            out.append(x if x == x and abs(x) != float('inf') else '0x%08x' % struct.unpack('<I', b)[0])
        self.v[k] = out; return out
    def raw(self, k, n): self.v[k] = self.take(n).hex(); return self.v[k]
    def iv(self, k, n, fmt):                    # n integers of one struct format, as a plain list
        if n < 0 or n * struct.calcsize(fmt) > len(self.d) - self.p: raise Refuse('count %d out of range' % n)
        self.v[k] = list(struct.unpack('<%d%s' % (n, fmt), self.take(n * struct.calcsize(fmt)))); return self.v[k]
    def pad(self, k, n):
        b = self.take(n)
        if any(b): self.v[k] = b.hex()
    def str8(self, k):                          # StreamIO::writeString/readSTString/readCharString: u8 length, the bytes
        n = self.take(1)[0]; self.v[k] = self.take(n).decode('latin-1'); return self.v[k]
    def str32(self, k):                         # i32 length, the bytes (no NUL)
        n = struct.unpack('<i', self.take(4))[0]
        if n < 0: raise Refuse('negative string length at %d' % (self.p - 4))
        self.v[k] = self.take(n).decode('latin-1'); return self.v[k]
    def cstr32(self, k):                        # i32 length counting a closing NUL, the bytes, the NUL; 0 = no string (null)
        n = struct.unpack('<i', self.take(4))[0]
        if n == 0: self.v[k] = None; return None
        if n < 0: raise Refuse('negative string length at %d' % (self.p - 4))
        b = self.take(n)
        if b[-1] != 0 or 0 in b[:-1]: raise Refuse('string of %d bytes at %d without its single closing NUL' % (n, self.p - n))
        self.v[k] = b[:-1].decode('latin-1'); return self.v[k]
    def sub(self, k):
        return _Sub(self, Rd(self.d, self.ver, self.v.setdefault(k, {})))
    def lst(self, k, n, fn):
        if n < 0 or n > len(self.d): raise Refuse('count %d out of range' % n)
        out = []
        for _ in range(n):
            s = Rd(self.d, self.ver); s.p = self.p; fn(s); self.p = s.p; out.append(s.v)
        self.v[k] = out
    def get(self, k): return self.v[k]
    def has(self, k): return k in self.v
    reading = True

class _Sub:
    """with c.sub('Class') as s: ... (a nested dict on the same stream)"""
    def __init__(self, outer, inner): self.o, self.i = outer, inner
    def __enter__(self): self.i.p = self.o.p; return self.i
    def __exit__(self, *a):
        if a[0] is None: self.o.p = self.i.p

def _f32bits(x, k):
    if isinstance(x, str): return struct.pack('<I', int(x, 16))
    try: return struct.pack('<f', x)
    except (struct.error, TypeError, OverflowError): raise SystemExit('field %s: not a float: %r' % (k, x))

class Wr:
    def __init__(self, v, ver, out=None): self.v, self.ver, self.o = v, ver, (bytearray() if out is None else out)
    def _g(self, k):
        if k not in self.v: raise SystemExit('field %r missing (have %s)' % (k, ', '.join(self.v)))
        return self.v[k]
    def _num(self, k, fmt):
        x = self._g(k)
        try: self.o += struct.pack('<' + fmt, x)
        except struct.error: raise SystemExit('field %s: %r does not fit %s' % (k, x, fmt))
        return x
    def u8(self, k): return self._num(k, 'B')
    def i8(self, k): return self._num(k, 'b')
    def u16(self, k): return self._num(k, 'H')
    def u32(self, k): return self._num(k, 'I')
    def i32(self, k): return self._num(k, 'i')
    def f32(self, k): x = self._g(k); self.o += _f32bits(x, k); return x
    def fv(self, k, n):
        x = self._g(k)
        if len(x) != n: raise SystemExit('field %s: %d values, the record has %d' % (k, len(x), n))
        for e in x: self.o += _f32bits(e, k)
        return x
    def raw(self, k, n):
        b = bytes.fromhex(self._g(k))
        if len(b) != n: raise SystemExit('field %s: %d bytes, the record has %d' % (k, len(b), n))
        self.o += b; return self.v[k]
    def iv(self, k, n, fmt):
        x = self._g(k)
        if len(x) != n: raise SystemExit('field %s: %d values, the record needs %d (fix the count field too)' % (k, len(x), n))
        try: self.o += struct.pack('<%d%s' % (n, fmt), *x)
        except struct.error: raise SystemExit('field %s: a value does not fit %s' % (k, fmt))
        return x
    def pad(self, k, n):
        b = bytes.fromhex(self.v.get(k, '00' * n))
        if len(b) != n: raise SystemExit('field %s: %d bytes, the record has %d' % (k, len(b), n))
        self.o += b
    def str8(self, k):
        s = self._g(k).encode('latin-1')
        if len(s) > 255: raise SystemExit('field %s longer than 255 bytes (a u8 length)' % k)
        self.o += bytes([len(s)]) + s; return self.v[k]
    def str32(self, k): s = self._g(k).encode('latin-1'); self.o += struct.pack('<i', len(s)) + s; return self.v[k]
    def cstr32(self, k):
        x = self._g(k)
        if x is None: self.o += struct.pack('<i', 0); return None
        s = x.encode('latin-1') + b'\0'; self.o += struct.pack('<i', len(s)) + s; return x
    def sub(self, k):
        x = self._g(k)
        if not isinstance(x, dict): raise SystemExit('field %s: not an object' % k)
        return _WSub(Wr(x, self.ver, self.o))
    def lst(self, k, n, fn):
        x = self._g(k)
        if len(x) != n: raise SystemExit('field %s: %d entries but its count says %d' % (k, len(x), n))
        for e in x: fn(Wr(e, self.ver, self.o))
    def get(self, k): return self._g(k)
    def has(self, k): return k in self.v
    reading = False

class _WSub:
    def __init__(self, w): self.w = w
    def __enter__(self): return self.w
    def __exit__(self, *a): pass

# -- the shared base classes ------------------------------------------------------------------------------------------------------
def rec_netobject(c):
    """SimNetObject::read/write (recon/sim/code/simNetObject.cpp, byte-exact): id (0 = dynamic), netFlags (0x200 Locked), the
    SimAddress as written (a blank one, 12 bytes; the reader ignores it)"""
    with c.sub('SimNetObject') as s:
        s.u32('id'); s.u32('netFlags'); s.raw('address', 12)

def rec_marker(c):
    """SimMarker::read 0x674168 (recon/common/code/simMarker.cpp, byte-exact): SimNetObject, then the TMat3F transform"""
    rec_netobject(c)
    with c.sub('SimMarker') as s:
        s.i32('matrixFlags'); s.fv('matrix', 9); s.fv('position', 3)

def rec_shape(c):
    """SimShape::read (recon/common/code/simShape.cpp, byte-exact Tribes form)"""
    with c.sub('SimShape') as s:
        s.i32('version'); s.u32('shapeFlags'); s.i32('damageDistribution'); s.i32('destructionEvent')
        s.f32('sustainableDamage'); s.f32('currentDamage'); s.i32('explosionTag')
        s.f32('damageForwardAttenuation'); s.f32('destructionDamage'); s.fv('position', 3); s.fv('rotation', 3)

def rec_movingshape(c):
    """SimMovingShape::read (recon/common/code/simMovingShape.cpp, byte-exact): its version, SimShape, then the record and the
    state; version 1 has one more float; states Forward (2) and Backward (3) carry the motion vectors"""
    with c.sub('SimMovingShape') as s:
        v = s.i32('version')
        rec_shape(s)
        s.i32('objectMask'); s.u32('flags'); s.f32('timeScale')
        if v == 1: s.f32('oldFloat')
        s.f32('forwardDelay'); s.f32('backwardDelay'); s.i32('startSoundId'); s.i32('stopSoundId'); s.i32('runningSoundId')
        s.i32('collisionMask'); s.i32('collisionDamage')
        st = s.u8('state'); s.f32('time'); s.i32('wayPoint')
        if st in (2, 3):
            s.fv('lPosition', 3); s.fv('lVector', 3); s.fv('aPosition', 3); s.fv('aVector', 3)

def _anim(s):
    s.u8('isSet'); s.pad('pad1', 3); s.i32('seqIndex'); s.u8('autoStart'); s.pad('pad2', 3); s.f32('animDuration')

def rec_tsshape(c):
    """SimTSShape::read (recon/common/code/simTSShape.cpp, byte-exact): its version, SimMovingShape, shape and hulk names (i32
    length counting the NUL; 0 = none), the animation count (u8) and 8 AnimationParams of 16 bytes"""
    with c.sub('SimTSShape') as s:
        s.i32('version')
        rec_movingshape(s)
        s.cstr32('shapeName'); s.cstr32('hulkName'); s.u8('currNumAnimations'); s.lst('animParams', 8, _anim)

def rec_staticshape(c):
    """StaticShape::read 0x4563cc / write 0x456aa8 (recon/program/code/staticShape_w1.cpp, the whole file in the relink); member
    names are the reconstruction's (staticShape_p.h; most are GUESSES there). saveFlags: 0x80 must be set ("Old static shape
    version" otherwise), 0x40 always written, 1 debris record follows, 4 hasHulk, 8 flag67c, 0x20 not targetable (type 0x10000
    clear). slotFlags: 1..0x20 = which of the six effect/explosion records follow."""
    rec_tsshape(c)
    with c.sub('StaticShape') as s:
        v = s.i32('version')
        if v > 4: s.u8('queryOk2'); s.u8('queryOk1')
        s.u8('queryId'); s.str8('className')
        s.u8('facesAlive'); s.u8('facesDestroyed'); s.u8('translucent'); s.u8('noCollide'); s.i32('i744')
        for n in ('1', '2'):
            if s.u8('hasTagName' + n): _tagname(s, n)
            else: s.i32('tagVal' + n)
        bits = s.u8('saveFlags'); sl = s.u8('slotFlags')
        if bits & 1:
            s.f32('debrisId'); s.fv('impulseOffset', 3); s.f32('f720'); s.f32('f728'); s.f32('f72c'); s.f32('f730'); s.f32('f724')
        if v >= 6: s.f32('selfDestructDelay')
        if sl & 1: s.fv('effectOffset0', 3); s.f32('effectTime0')
        for i, b in ((1, 2), (2, 4)):
            if sl & b: s.i32('effectId%d' % i); s.fv('effectOffset%d' % i, 3); s.f32('effectTime%d' % i)
        for i, b in ((0, 8), (1, 0x10), (2, 0x20)):
            if sl & b:
                s.i32('explId%d' % i); s.fv('explPos%d' % i, 3); s.i32('explTime%d' % i)
                if i: s.i32('explDelay%d' % (i - 1))
        s.f32('damageLimit'); s.f32('selfDamage')
        if v >= 7: s.u8('flag670'); s.f32('f66c')

def rec_turret(c):
    """Turret::read 0x443cc8 / write 0x44526c (recon/program/code/turret_rcpM.cpp, in the relink; from starsiege_recomp): StaticShape,
    then by the OBJECT's version (the header's version word): > 5 the definition id, else a definition key; four floats, the
    mounts (i32 count, a weapon type id each), the fire network name (i32 length counting the NUL); version >= 4 six floats more"""
    rec_staticshape(c)
    with c.sub('Turret') as s:
        if c.ver > 5: s.i32('definitionId')
        else: s.i32('definitionKey')
        s.f32('angularRate'); s.f32('aimAccuracy'); s.f32('acquireRange'); s.f32('mountTeardownInterval')
        n = s.i32('mountCount')
        s.iv('weaponTypeIds', n, 'i')
        _fixed_cstr(s, 'fireNetName')
        if c.ver >= 4:
            s.f32('weaponArrayScale'); s.f32('firingSolutionInterval'); s.f32('aiEvaluateInterval'); s.f32('ghostRefreshInterval')
            s.f32('spareInterval'); s.f32('acquireRangeMargin')

def _tagname(s, n):
    """StaticShape: after a set has-flag an i32 length and, when it is > 0, the name (no NUL)"""
    k = 'tagName' + n
    if s.reading:
        ln = struct.unpack_from('<i', s.d, s.p)[0] if s.p + 4 <= len(s.d) else 0
        if ln > 0: s.str32(k)
        else: s.i32(k + 'Length')
    elif s.has(k): s.str32(k)
    else: s.i32(k + 'Length')

def _fixed_cstr(s, k):
    """i32 length then that many bytes (new char[length], read whole): text if it is one NUL-closed string, else hex (key k+'Hex')"""
    if s.reading:
        n = struct.unpack('<i', s.take(4))[0]
        if n < 0: raise Refuse('negative length')
        b = s.take(n)
        if n and b[-1] == 0 and 0 not in b[:-1]: s.v[k] = b[:-1].decode('latin-1')
        else: s.v[k + 'Hex'] = b.hex()
    else:
        if s.has(k): b = s.get(k).encode('latin-1') + b'\0'
        else: b = bytes.fromhex(s.get(k + 'Hex'))
        s.o += struct.pack('<i', len(b)) + b

def _light(e):
    e.f32('time'); e.u8('active'); e.pad('pad', 3); e.u32('dummy1'); e.u32('dummy2')

def rec_staticinterior(c):
    """StaticInterior::read 0x457e78 (recon/program/code/staticInterior.cpp, in the relink): its version, team (u8), class name, from
    version 3 one byte (the inspector's "sensorable"; recon member `solid`, set when the byte is 1); then SimInteriorShape::read
    (recon/common/code/simInteriorShape.cpp, in the relink): its version, SimMovingShape, the interior file (a String: i32 length
    counting the NUL), container flag, initial/destroyed/light state, light updates per second, collisions disabled, and the
    LightAnimParam array (i32 count, 16 bytes each: float time, bool active, two UInt32)"""
    with c.sub('StaticInterior') as s:
        v = s.i32('version'); s.u8('team'); s.str8('className')
        if v >= 3: s.u8('sensorable')
    with c.sub('SimInteriorShape') as s:
        s.i32('version')
        rec_movingshape(s)
        s.cstr32('fileName'); s.u8('isContainer'); s.i32('initialState'); s.i32('destroyedState'); s.i32('lightState')
        s.i32('maxLightUpdatePerSec'); s.u8('disableCollisions')
        n = s.i32('lightAnimCount'); s.lst('lightAnimParams', n, _light)

def rec_trigger(c):
    """SimTrigger::read 0x673264 / write 0x673194 (recon/common/code/simTrigger.cpp, in the relink)"""
    rec_netobject(c)
    with c.sub('SimTrigger') as s:
        s.str8('className'); s.u8('enabled'); s.u8('sphere'); s.f32('rate'); s.u32('collisionMask')
        s.i32('matrixFlags'); s.fv('matrix', 9); s.fv('position', 3); s.fv('boxMin', 3); s.fv('boxMax', 3)

def rec_filename(cls):
    def f(c):
        """SimNetObject, then the file name (StreamIO::readSTString: u8 length, the bytes). SimVolume::read 0x589e9c
        (recon/sim/code/simVolume.cpp, in the relink); ESPalette::read 0x57eb60 (retail: SimNetObject::read 0x58bd28, then
        readSTString 0x56247c into +0x6c; the Tribes SimPalette::read form)"""
        rec_netobject(c)
        with c.sub(cls) as s: s.str8('fileName')
    return f

def rec_terrain(c):
    """SimTerrain::read 0x5719f0 (recon/sim/code/simTerrain.cpp, in the relink; SimContainer::read is SimNetObject::read 0x58bd28 in
    retail): context (position, rotation), visibility (version >= 2: four floats, else two), detail, the .ted file (u8 length),
    version >= 3 the container properties (gravity, drag, height)"""
    rec_netobject(c)
    with c.sub('SimTerrain') as s:
        s.fv('position', 3); s.fv('rotation', 3)
        if c.ver >= 2: s.f32('visibleDist'); s.f32('hazeDist'); s.f32('hazeVerticalMin'); s.f32('hazeVerticalMax')
        else: s.f32('visibleDist'); s.f32('hazeDist')
        s.f32('perspectiveDist'); s.f32('screenSize'); s.str8('tedFile')
        if c.ver >= 3: s.fv('contGravity', 3); s.f32('contDrag'); s.f32('contHeight')

def rec_sky(c):
    """SimSky::read 0x572f60 (recon/simobjects/code/simSky.cpp, in the relink): sky colour, material list tag, feature position, at
    CurrentFileVersion (2) size and distance, then 16 texture indices (signed bytes)"""
    rec_netobject(c)
    with c.sub('SimSky') as s:
        s.fv('skyColor', 3); s.i32('matListTag'); s.f32('featurePosition')
        if c.ver == 2: s.f32('size'); s.f32('distance')
        s.iv('textures', 16, 'b')

def rec_planet(c):
    """SimPlanet::read 0x6937f0 (recon/simobjects/code/simPlanet.cpp, in the relink): streamRead's seven fields, at CurrentVersion
    (1) size and distance"""
    rec_netobject(c)
    with c.sub('SimPlanet') as s:
        s.i32('textureTag'); s.f32('azimuth'); s.f32('incidence'); s.u8('castShadows'); s.u8('useLensFlare')
        s.fv('intensity', 3); s.fv('ambient', 3)
        if c.ver == 1: s.f32('size'); s.f32('distance')

def rec_starfield(c):
    """SimStarField::read 0x68f934 (recon/simobjects/code/simStarField.cpp, in the relink): version 0 an old star count, version >= 2
    inFrontOfSky, then three colours"""
    rec_netobject(c)
    with c.sub('SimStarField') as s:
        if c.ver == 0: s.i32('oldMaxStars')
        if c.ver >= 2: s.u8('inFrontOfSky')
        s.fv('color0', 3); s.fv('color1', 3); s.fv('color2', 3)

def rec_navmarker(c):
    """ESNavMarker::read 0x489250 (recon/program/code/esNavMarker_rcpM.cpp, in the relink; esNavMarker.cpp the same): SimMarker,
    then a lead byte: 'c' (0x63) = the current form (i32 version, u8 navType), any other = the old form (it is the navType, version
    1); u8 teamMask; version < 3 an i32 length and, when > 1, that many bytes of name, else the name tag; version >= 2 enabled"""
    rec_marker(c)
    with c.sub('ESNavMarker') as s:
        lead = s.u8('lead')
        v = 1
        if lead == 0x63: v = s.i32('version'); s.u8('navType')
        s.u8('teamMask')
        if v < 3:
            if s.reading:
                n = s.i32('nameLength')
                if n > 1: s.raw('name', n); del s.v['nameLength']
            elif s.has('name'):
                b = bytes.fromhex(s.get('name')); s.o += struct.pack('<i', len(b)) + b
            else: s.i32('nameLength')
        else: s.i32('nameTag')
        if v >= 2: s.u8('enabled')

def rec_waypoint(c):
    """SimCameraWaypoint::read 0x48dd7c (recon/program/code/simCameraWaypoint.cpp, in the relink): SimMarker, then Data (36 bytes):
    position, rotation (QuatF), fov and speed (both GUESS names in simCameraWaypoint_p.h)"""
    rec_marker(c)
    with c.sub('SimCameraWaypoint') as s:
        s.fv('pos', 3); s.fv('rot', 4); s.f32('fov'); s.f32('speed')

def rec_pathrep(c):
    """SimCameraPathRep::read 0x48e6ec (same file): SimNetObject, then an i32 version (1)"""
    rec_netobject(c)
    with c.sub('SimCameraPathRep') as s: s.i32('version')

def rec_snowfall(c):
    """Snowfall::read 0x54c2d8 (recon/program/code/snowfall_p3.cpp, in the relink): intensity, wind (Point3F), suspendRendering,
    rain (bool)"""
    rec_netobject(c)
    with c.sub('Snowfall') as s:
        s.f32('intensity'); s.fv('wind', 3); s.u8('suspendRendering'); s.u8('rain')

def rec_shapegrouprep(c):
    """ShapeGroupRep::read 0x44fb90 (recon/program/code/ssDamageState_rcpM.cpp, in the relink) = SimShapeGroupRep::read 0x676250
    (recon/common/code/simShapeGroupRep.cpp): SimNetObject, then m_globallyConserveDamage (bool)"""
    rec_netobject(c)
    with c.sub('SimShapeGroupRep') as s: s.u8('globallyConserveDamage')

def rec_soundcockpit(c):
    """SimSoundCockpit::read 0x54ef18 (recon/program/code/simSoundCockpit.cpp, in the relink): no parent data; soundParam, soundIndex"""
    with c.sub('SimSoundCockpit') as s: s.i32('soundParam'); s.i32('soundIndex')

def rec_magnet(c):
    """SimMagnet::read 0x674634 (recon/common/code/simMagnet.cpp, in the relink): SimMarker, then the force (float)"""
    rec_marker(c)
    with c.sub('SimMagnet') as s: s.f32('force')

RECS = {'StaticShape': rec_staticshape, 'Turret': rec_turret, 'StaticInterior': rec_staticinterior, 'SimTrigger': rec_trigger,
        'SimMarker': rec_marker, 'SimDropPoint': rec_marker, 'ESNavMarker': rec_navmarker, 'SimMagnet': rec_magnet,
        'SimCameraWaypoint': rec_waypoint, 'SimCameraPathRep': rec_pathrep, 'SimVolume': rec_filename('SimVolume'),
        'ESPalette': rec_filename('ESPalette'), 'SimTerrain': rec_terrain, 'SimSky': rec_sky, 'SimPlanet': rec_planet,
        'SimStarField': rec_starfield, 'Snowfall': rec_snowfall, 'ShapeGroupRep': rec_shapegrouprep,
        'SimSoundCockpit': rec_soundcockpit}

def fields_get(cls, ver, d):
    """(fields, None) when the class's reader takes the whole record and the writer gives it back byte for byte; else (None, why)"""
    fn = RECS.get(cls)
    if fn is None: return None, 'no reader for this class'
    r = Rd(d, ver)
    try: fn(r)
    except Refuse as e: return None, str(e)
    except (struct.error, IndexError, UnicodeError) as e: return None, 'read error: %s' % e
    if r.p != len(d): return None, 'reader takes %d of %d bytes' % (r.p, len(d))
    v = json.loads(json.dumps(r.v))
    try: back = fields_put(cls, ver, v)
    except SystemExit as e: return None, 'writer refused: %s' % e
    if back != d: return None, 'writer does not give the record back'
    return v, None

def fields_put(cls, ver, v):
    w = Wr(v, ver); RECS[cls](w); return bytes(w.o)

VEHICLES = ('Herc', 'Tank', 'Flyer')

def _lzh():
    sys.path.insert(0, HERE)
    from lzh_decode import lzh_decode
    from lzh_encode import lzh_encode
    return lzh_decode, lzh_encode

def vehicle_split(plain):
    """the Vehicle record (Vehicle::read 0x481388, byte-exact, version 6) cut into (head, fields, tail); None if not that form"""
    p = plain
    if len(p) < 0x18 or p[0x14] != 6: return None
    try:
        cnt = p[0x16]; q = 0x17 + 2 * cnt + 3 + 4          # mount ids (u16), three flag bytes, an int
        nl = p[q]; cls = p[q + 1:q + 1 + nl].decode('latin-1'); q += 1 + nl   # the script class (+0x338, editor field "Script Class:")
        nw = p[q]; q += 1 + nw                             # weapon selection: u8 count, a byte each
        head_end = q
        pos = list(struct.unpack_from('<3f', p, q)); hdg = struct.unpack_from('<f', p, q + 12)[0]; q += 16
        ng = p[q]; q += 1 + 3 * ng                         # fire groups: u8 count, three member bytes each
        mid_end = q
        has = p[q]; q += 1; skin = None
        if has:
            n = struct.unpack_from('<i', p, q)[0]; skin = p[q + 4:q + 4 + n].decode('latin-1'); q += 4 + n
        pilot = struct.unpack_from('<i', p, q)[0]; q += 4
        n = struct.unpack_from('<i', p, q)[0]; s2 = p[q + 4:q + 4 + n].decode('latin-1'); q += 4 + n
        if q > len(p): return None
    except (IndexError, struct.error):
        return None
    f = {'vehicle_id': p[0x15], 'script_class': cls, 'position': pos, 'heading': hdg, 'skin': skin, 'pilot': pilot, 'veh_file': s2}
    return p[:head_end], p[head_end + 16:mid_end], f, p[q:]

def vehicle_reader_need(d, plain, tail):
    """bytes the game's reader needs for this stream: the last input bit used to decode the record through its end byte 01, plus
    8 bits of read-ahead. From the code (2026-11-23, all in the relink): LZHuffman::getBit (lzhuff.cpp) refills while 8 bits or fewer
    are buffered; a read past the object's block sets STRM_EOS (BlockRStream::read, blkstrm.cpp); Tank::read 0x4369f0 (tank_p3c) and
    Herc::read 0x4a4800 then return ReadError (`sio.getStatus() == 0 ? Ok : ReadError`) and Persistent::Base::load deletes the object,
    with no message. Gate (2026-11-23): all 755 distinct vehicle streams of
    the 1.000 install are exactly this long; the old tool's streams one byte shorter were not created (lab, EditorPilot/ScriptClass);
    the three community streams of another encoder (h_/c_FiRe_Origins, Pentagon) are exactly this long and are created (lab R-032)."""
    sys.path.insert(0, HERE)
    from lzh_decode import lzh_decode
    st = {}; lzh_decode(d, max_out=len(plain) - len(tail) + 1, stats=st)
    return -(-(st['bits'] + 8) // 8)

def vehicle_canonical(objs):
    """(vehicles, non-canonical, of those short): a vehicle stream is canonical when it equals lzh_encode(record cut after its end
    byte 01), the retail writer's form (755 of 755 distinct install vehicles). A non-canonical stream that still decodes the whole
    record and is as long as vehicle_reader_need is valid, written by another encoder (the community maps: it codes the last symbol
    differently); one that does not, or is shorter (the old tool's cut final byte), is "short": the game's reader, which refills its
    bit buffer ahead of need, runs past the object and the vehicle is not created."""
    dec, enc = _lzh(); n = bad = short = 0; st = list(objs)
    while st:
        x = st.pop(); st += x.get('children') or []
        if x.get('class') in VEHICLES and x.get('data'):
            d = bytes.fromhex(x['data']); p = dec(d); r = vehicle_split(p)
            if r is None: continue
            n += 1
            if enc(p[:len(p) - len(r[3]) + 1]) != d:
                bad += 1; short += r[3][:1] != b'\x01' or len(d) < vehicle_reader_need(d, p, r[3])
    return n, bad, short

def vehicle_join(head, mid, f, tail):
    out = bytearray(head); out[0x15] = f['vehicle_id']
    if 'script_class' in f:                                  # u8 length + bytes after the mount ids, three flag bytes and an int
        q = 0x17 + 2 * out[0x16] + 3 + 4; nl = out[q]; c = f['script_class'].encode('latin-1'); assert len(c) < 256
        out[q:q + 1 + nl] = bytes([len(c)]) + c
    out += struct.pack('<3ff', *f['position'], f['heading']) + mid
    if f['skin'] is None: out += b'\0'
    else: s = f['skin'].encode('latin-1'); out += b'\1' + struct.pack('<i', len(s)) + s
    s = f['veh_file'].encode('latin-1')
    return bytes(out) + struct.pack('<i', f['pilot']) + struct.pack('<i', len(s)) + s + tail

def vehicle_view(data):
    dec, _ = _lzh()
    try: plain = dec(data)
    except Exception: return None
    r = vehicle_split(plain)
    return r and r[2]

def vehicle_put(data, f):
    dec, enc = _lzh()
    plain = dec(data); head, mid, old, tail = vehicle_split(plain)
    # The record ends with its byte 01 (tail[:1]); a second tail byte (0x74 in 251 of 400 retail vehicles) is the decoder turning the
    # stream's zero padding into one more symbol, not data. Encoding the record cut after 01, with the encoder's own ending (padding
    # and one zero byte), gives the retail stream back in 400 of 400 vehicles (2026-11-23). The old rule here (drop the final zero when
    # our decoder still reads the record) cut real code bits in 149 of 400: our decoder pads a short input with zeros, the game's reader
    # does not, and the lab's edited Hercs were never created (EditorPilot 2026-11-22, ScriptClass 2026-11-23).
    new = vehicle_join(head, mid, f, tail[:1])
    if new == plain[:len(plain) - len(tail) + 1]: return data
    return enc(new)

# ---- HOOK for the vehicle lane (Herc/Tank/Flyer payload; owner of the format: scripts/build_vehicle_config.py) -------------------
# When build_vehicle_config.py defines BOTH of these, dump adds "payload" to every Herc/Tank/Flyer node and build re-makes the
# node's data from it (the "vehicle" view is then not written by dump; "data" stays as the original bytes for reference):
#   mis_payload_decode(cls, data) -> dict or None     data = the object's bytes after its version word (the LZH stream)
#   mis_payload_encode(cls, payload, data) -> bytes   the new object data (give `data` back when nothing changed)
# Until it exists, Herc/Tank/Flyer keep "data" + "vehicle" (vehicle_view/vehicle_put above). The gate counts what the hook gives.
_PAYLOAD = []
def payload_hook():
    if not _PAYLOAD:
        fns = None
        try:
            sys.path.insert(0, HERE)
            import build_vehicle_config as bvc
            if callable(getattr(bvc, 'mis_payload_decode', None)) and callable(getattr(bvc, 'mis_payload_encode', None)):
                fns = (bvc.mis_payload_decode, bvc.mis_payload_encode)
        except Exception:
            fns = None
        _PAYLOAD.append(fns)
    return _PAYLOAD[0]

def put_place(d, pl):
    d = bytearray(d)
    if pl['kind'] == 'euler':
        struct.pack_into('<3f', d, 0x2c, *pl['position']); struct.pack_into('<3f', d, 0x38, *pl['rotation'])
    else:
        struct.pack_into('<3f', d, 0x3c, *pl['position']); struct.pack_into('<9f', d, 0x18, *pl['matrix'])
    return bytes(d)

def load_classes(path):
    tags, ids = {}, {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        rf = int(r['read_func_retail'], 16) if r.get('read_func_retail') else 0
        if r['fourcc']: tags[r['fourcc']] = (r['class'], rf)
        elif r['id']: ids[int(r['id'])] = (r['class'], rf)
    return tags, ids

class Parser:
    def __init__(self, d, tags, ids, legacy=False, payload=False):
        self.d, self.tags, self.ids, self.legacy, self.payload = d, tags, ids, legacy, payload
    def header(self, o):
        b = self.d[o:o + 4]
        if len(b) < 4: return None
        if all(32 < c < 127 for c in b):
            t = b.decode('ascii'); return t, self.tags.get(t, ('?', 0))
        n = struct.unpack('<I', b)[0]
        if n in self.ids: return '#%d' % n, self.ids[n]
        return None
    def obj(self, o, end):
        """one object at o; returns (node, next offset) or None"""
        h = self.header(o)
        if h is None or o + 8 > end: return None
        hdr, (cls, rf) = h
        size = struct.unpack_from('<I', self.d, o + 4)[0]
        oend = o + 8 + size
        if oend > end: return None
        node = {'header': hdr, 'class': cls, 'size': size}
        body = self.d[o + 8:oend]
        if hdr in ('DICT', 'PERS') or size < 4:
            node['data'] = body.hex()
        else:
            node['version'] = struct.unpack_from('<I', body, 0)[0]
            kids = None
            if rf in GROUP_READS or rf in SET_READS:
                kids = self.children(o + 12, oend, rf in GROUP_READS)
            if kids is None and not self.legacy and cls in RECS:
                fl, why = fields_get(cls, node['version'], body[4:])
                if fl is not None: node['fields'] = fl
                else: node['data'] = body[4:].hex(); node['refused'] = why
            elif kids is None and not self.legacy and self.payload and cls in VEHICLES and payload_hook():
                node['data'] = body[4:].hex()
                pv = payload_hook()[0](cls, body[4:])
                if pv is not None: node['payload'] = pv
                else: node['refused'] = 'the vehicle lane\'s mis_payload_decode refused it'
            elif kids is None:
                node['data'] = body[4:].hex()
                pl = get_place(cls, body[4:])
                if pl: node['place'] = pl
                fn = get_file(cls, body[4:])
                if fn is not None: node['file'] = fn
                if cls == 'StaticInterior':
                    si = get_interior(body[4:])
                    if si: node['interior'] = si
                if cls == 'SimTrigger':
                    tg = get_trigger(body[4:])
                    if tg: node['trigger'] = tg
                if cls in VEHICLES:
                    v = vehicle_view(body[4:])
                    if v: node['vehicle'] = v
            else:
                node['children'], p = kids
                if p < oend: node['tail'] = self.d[p:oend].hex()
        nxt = oend
        if size & 1:
            if oend >= len(self.d): node['pad'] = None   # the file ends without the pad byte (37 of the 75 retail files)
            else:
                if self.d[oend]: node['pad'] = self.d[oend]
                nxt += 1
        return node, nxt
    def children(self, p, end, named):
        if p + 4 > end: return None
        cnt = struct.unpack_from('<I', self.d, p)[0]; p += 4
        kids = []
        for _ in range(cnt):
            r = self.obj(p, end)
            if r is None: return None
            kids.append(r[0]); p = r[1]
        if named:
            for k in kids:
                if p >= end: return None
                n = self.d[p]
                if p + 1 + n > end: return None
                k['name'] = self.d[p + 1:p + 1 + n].decode('latin-1') if n else None
                p += 1 + n
        return kids, p

def dump(path, classes, legacy=False, payload=False):
    d = open(path, 'rb').read()
    tags, ids = load_classes(classes)
    ps = Parser(d, tags, ids, legacy, payload); objs = []; o = 0
    while o < len(d):
        r = ps.obj(o, len(d))
        if r is None: break
        objs.append(r[0]); o = r[1]
    return {'format': 'mis_tool 1', 'source': os.path.basename(path), 'objects': objs, 'trailer': d[o:].hex()}

def build_obj(n, parent_named=False):
    h = n['header']
    head = struct.pack('<I', int(h[1:])) if h.startswith('#') else h.encode('ascii')
    if 'version' in n:
        body = struct.pack('<I', n['version'])
        if 'children' in n:
            ks = n['children']
            body += struct.pack('<I', len(ks)) + b''.join(build_obj(k) for k in ks)
            if any('name' in k for k in ks):
                for k in ks:
                    s = (k.get('name') or '').encode('latin-1')
                    if len(s) > 255: raise SystemExit('name longer than 255 bytes: %r' % k['name'])
                    body += bytes([len(s)]) + s
            body += bytes.fromhex(n.get('tail', ''))
        elif 'fields' in n:
            old = [k for k in ('place', 'file', 'interior', 'trigger', 'vehicle', 'data') if k in n]
            if old: raise SystemExit('node %s has "fields" and the older key(s) %s: edit one form only' % (n.get('name') or n['class'], old))
            if n['class'] not in RECS: raise SystemExit('class %r has no field writer' % n['class'])
            body += fields_put(n['class'], n['version'], n['fields'])
        elif 'payload' in n:
            hk = payload_hook()
            if not hk: raise SystemExit('a "payload" node needs mis_payload_encode in build_vehicle_config.py')
            body += hk[1](n['class'], n['payload'], bytes.fromhex(n.get('data', '')))
        else:
            d = bytes.fromhex(n.get('data', ''))
            if 'place' in n: d = put_place(d, n['place'])
            if 'vehicle' in n: d = vehicle_put(d, n['vehicle'])
            if 'file' in n: d = put_file(n['class'], d, n['file'])
            if 'interior' in n: d = put_interior(d, n['interior'])
            if 'trigger' in n: d = put_trigger(d, n['trigger'])
            body += d
    else:
        body = bytes.fromhex(n.get('data', ''))
    out = head + struct.pack('<I', len(body)) + body
    if len(body) & 1 and n.get('pad', 0) is not None: out += bytes([n.get('pad', 0)])
    return out

def build(spec):
    return b''.join(build_obj(n) for n in spec['objects']) + bytes.fromhex(spec.get('trailer', ''))

def census(files, classes, payload=False):
    """per class: objects, files, decoded into "fields" (or "payload"), groups, carried as bytes with the reasons. Files are
    de-duplicated by sha256 first (the gate counts distinct files)."""
    import hashlib, collections
    seen = {}
    for f in files:
        h = hashlib.sha256(open(f, 'rb').read()).hexdigest(); seen.setdefault(h, f)
    cnt = collections.Counter(); fcnt = collections.Counter(); dec = collections.Counter(); grp = collections.Counter()
    raw = collections.Counter(); why = collections.defaultdict(collections.Counter); notmis = 0; tails = 0
    for f in seen.values():
        sp = dump(f, classes, payload=payload)
        if not sp['objects']: notmis += 1; continue
        st = list(sp['objects']); fs = set()
        while st:
            x = st.pop(); st += x.get('children') or []; c = x['class']; cnt[c] += 1; fs.add(c)
            tails += 'tail' in x
            if 'children' in x: grp[c] += 1
            elif 'fields' in x or 'payload' in x: dec[c] += 1
            else:
                raw[c] += 1
                why[c][x.get('refused') or ('no field reader: payload of the vehicle lane (vehicle view only)' if c in VEHICLES
                                             else 'no field reader')] += 1
        for c in fs: fcnt[c] += 1
    print('%d files given, %d distinct (sha256); %d not object streams (skipped); group tails %d' % (
          len(files), len(seen), notmis, tails))
    print('%-22s %7s %6s %8s %7s %7s  %s' % ('class', 'objects', 'files', 'fields', 'group', 'bytes', 'why bytes'))
    for c, n in cnt.most_common():
        print('%-22s %7d %6d %8d %7d %7d  %s' % (c, n, fcnt[c], dec[c], grp[c], raw[c],
              '; '.join('%s x%d' % kv for kv in why[c].most_common(3))))
    print('CENSUS: %d objects, %d in fields/payload, %d groups, %d carried as bytes (%s)' % (sum(cnt.values()), sum(dec.values()),
          sum(grp.values()), sum(raw.values()), ', '.join('%s %d' % kv for kv in raw.most_common()) or 'none'))
    return 0

def main(a):
    classes = DEFAULT_CLASSES
    if '--classes' in a:
        i = a.index('--classes'); classes = a[i + 1]; del a[i:i + 2]
    legacy = '--legacy' in a
    if legacy: a.remove('--legacy')
    payload = '--payload' in a
    if payload: a.remove('--payload')
    if len(a) < 2 or a[0] not in ('dump', 'build', 'check', 'census'):
        print(__doc__); return 2
    if a[0] == 'census':
        return census(a[1:], classes, payload)
    if a[0] == 'dump':
        s = json.dumps(dump(a[1], classes, legacy, payload), indent=1)
        if len(a) > 2: open(a[2], 'w', encoding='utf-8').write(s + '\n')
        else: print(s)
    elif a[0] == 'build':
        spec = json.load(open(a[1], encoding='utf-8'))
        open(a[2], 'wb').write(build(spec))
    else:
        bad = 0
        for f in a[1:]:
            d = open(f, 'rb').read()
            sp = dump(f, classes, legacy, payload)
            sp = json.loads(json.dumps(sp))   # through JSON, as a user's spec would be
            same = build(sp) == d
            n = [0]
            def count(ns):
                for x in ns:
                    n[0] += 1; count(x.get('children', []))
            count(sp['objects'])
            vt, vbad, vshort = vehicle_canonical(sp['objects'])   # every vehicle stream must be what the encoder writes for its record
            if n[0] == 0:                                  # not an object stream (a text file read whole as "trailer")
                why = 'a Tribes text mission, not Starsiege' if d[:2] == b'//' else 'no object read: a truncated or foreign object stream'
                if d[:2] != b'//' and len(d) >= 8 and 8 + struct.unpack_from('<I', d, 4)[0] > len(d):
                    why = 'truncated: the top object (%s) needs %d bytes, the file has %d' % (
                          d[:4].decode('latin-1'), 8 + struct.unpack_from('<I', d, 4)[0], len(d))
                bad += 1; print('NOT A MISSION  %s  (%s)' % (f, why)); continue
            bad += (not same) or vshort > 0
            verdict = 'DIFF' if not same else ('SAME' if not vbad else 'SHORT' if vshort else 'OTHER ENCODER')
            print('%s  %s  objects %d  trailer %d B  vehicles %d, non-canonical streams %d (short %d)' % (
                  verdict, f, n[0], len(sp['trailer']) // 2, vt, vbad, vshort))
        print('RESULT: %d of %d files pass (SAME, or OTHER ENCODER: valid streams not in the retail writer\'s form)' % (len(a) - 1 - bad, len(a) - 1))
        return 1 if bad else 0
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
