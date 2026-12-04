#!/usr/bin/env python3
"""Dump, build and check Starsiege .mis mission files at container level (the object tree), retail 1.000.

usage:  python3 -I mis_tool.py dump  FILE.mis [OUT.json] [--classes persist_classes_retail.csv]
        python3 -I mis_tool.py build SPEC.json OUT.mis
        python3 -I mis_tool.py check FILE.mis [FILE.mis ...]     (dump, build, compare the bytes; one line per file)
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
Other classes: no "place" yet (with their class runs).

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
    def __init__(self, d, tags, ids): self.d, self.tags, self.ids = d, tags, ids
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
            if kids is None:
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

def dump(path, classes):
    d = open(path, 'rb').read()
    tags, ids = load_classes(classes)
    ps = Parser(d, tags, ids); objs = []; o = 0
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

def main(a):
    classes = DEFAULT_CLASSES
    if '--classes' in a:
        i = a.index('--classes'); classes = a[i + 1]; del a[i:i + 2]
    if len(a) < 2 or a[0] not in ('dump', 'build', 'check'):
        print(__doc__); return 2
    if a[0] == 'dump':
        s = json.dumps(dump(a[1], classes), indent=1)
        if len(a) > 2: open(a[2], 'w', encoding='utf-8').write(s + '\n')
        else: print(s)
    elif a[0] == 'build':
        spec = json.load(open(a[1], encoding='utf-8'))
        open(a[2], 'wb').write(build(spec))
    else:
        bad = 0
        for f in a[1:]:
            d = open(f, 'rb').read()
            sp = dump(f, classes)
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
