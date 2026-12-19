#!/usr/bin/env python3
r"""Build Starsiege vehicle files (.veh / .fvh: HERC, TANK, FLYR objects) and the vehicle objects of a mission from a JSON spec, and
dump existing ones to that spec (request S-004: the scripting project spawns built vehicles by script; 2026-11-21; record versions
1-5, field names from byte-exact code and mission vehicles 2026-12-15).

usage (repo root or anywhere; stdlib only; game files are untrusted data: run with python3 -I):
  python3 -I build_vehicle_config.py dump FILE.veh [> spec.json]      the file as an editable JSON spec
  python3 -I build_vehicle_config.py build spec.json OUT.veh          a vehicle file from a spec
  python3 -I build_vehicle_config.py check FILE...                    dump + build each distinct file and compare the bytes (gate)
  python3 -I build_vehicle_config.py checkmis FILE.mis...             the same for every Herc/Tank/Flyer object of each distinct mission
  python3 -I build_vehicle_config.py checkrec EXE FILE.rec...         the same for every distinct loadout blob of the recordings'
                                                                      PlayerSelectVehicleEvents (EXE: the retail exe, for ssnet's tables)
  A FILE argument of the form @LIST reads NUL- or newline-separated paths from LIST (names with spaces: find -print0 > LIST).
Library (for mis_tool.py and others): decode_stream(data) -> spec of one vehicle object's data (the LZH stream after the object's
version word); encode_stream(spec) -> those bytes again. Needs lzh_encode.py and lzh_decode.py beside it.

File = tag[4] ("HERC"/"TANK"/"FLYR"), u32 size (= 4 + payload length), u32 object version (0), the payload, then whatever the file
holds after the object (`file_trailer_hex`: nothing in the stock files; a pad byte and a group child name in two mod files cut from a
mission). The payload is the record below compressed with Darkstar's LZH (lzh_encode.py; every held stream is exactly what that
encoder writes for the record through its end byte, plus `stream_extra_hex` where a pre-release writer left more bytes).
The record is read by Vehicle::read (retail 0x481388, byte-exact, recon/program/code/vehicle_y481388.cpp), which still accepts the
record versions 1 to 6; Vehicle::write (0x48194c, byte-exact, vehicle_p3b.cpp) writes 6. Field (spec key): evidence.
  object_id u32, net_flags u32, address_hex 12 B: SimNetObject::write (Tribes simNetObject.cpp; SimMovement adds nothing): the id
      (0 when dynamic), the net flags, and a blank SimAddress {pObject 0, objectId -1, managerId 0}, so "+0x0C = ffffffff" is the
      blank address's objectId, written as constructed and ignored by the reader
  record_version Int8 (signed): 6 retail; 4 (pick_oct28), 2 (the July 1998 pre-release); <= 0 reads nothing more
  -- version >= 1:
  vehicle_id u8          the vehicle datablock id (defaultVehicles.cs, allowVehicle)
  mounts  Int8 n + u16[n]  component id per mount point, 0 = empty; Vehicle::write takes n from the datablock's slot list
  ai_driven, ai_targeting, power_on  3 x u8 (bools of Vehicle +0x5d8 bits 0x10, 0x20, 0x40). power_on: the inspector's Bool
      IDITG_INIT_POWER (tag 0x61ab8, Vehicle::inspectRead 0x46d6c4, byte-exact: flags5d8.set(0x40, powered); setPowered), a verified
      name for the bit. ai_driven / ai_targeting are GUESSES 0.5 / 0.4: Vehicle::onAdd 0x469fa0 sets both (0x30) when the vehicle has
      no controlling client (controlType -1: an AI vehicle); the AI tick (vehicle_p2h.cpp) runs aiUpdateTarget only with 0x20 and
      aiUpdateVisible / the timers only with 0x10; packUpdate sends 0x10 (starsiege_recomp: AIM_DRIVEN, SELECTION_TRACKED, their guesses)
  team    i32            Vehicle +0x428: Vehicle::inspectRead stores inspectReadTeam() there; the HUD and PlayerManager read it as the
                         team (1 in every loadout file)
  script_class  u8 len + chars   Vehicle +0x338: the inspector's "Script Class:" (IDCOMEDIT_ITG_CLASSNAME 0xf6951)
  -- version < 4:  pre_v4_block_hex  8 x u32 read and discarded (in the 1998 records eight floats 1.0 0.8 200 50 2.0 0.2 0.2 0.1)
  weapons  u8 n + u8[n]  WeaponArray::writeSelection 0x497538: weapon id per hardpoint (0 = empty), newWeapon ids
  position 3 x f32, heading f32 (radians): read into a transform event (Vehicle::read); 0 in loadout files
  -- version >= 2:
  groups  per weapon mount 3 x u8 (member of fire group 1, 2, 3); version 6: an Int8 count first; versions 2-5: no count, the
          reader loops over the MOUNT count n (so a version 2-5 record holds n triples)
  skin    u8 flag, then (flag != 0) u32 len + chars: the skin bitmap (IDITG_SKIN_NAME 0x61ab5, Vehicle +0x59c); null = flag 0
  -- version 3: v3_dword u32 read and discarded
  -- version >= 4: pilot i32   Vehicle +0x9bc: the pilot id (IDSTR_V_PILOT 0x1fd11 -> setPilotId in inspectRead; Vehicle::loadAIData
          0x47b0bc: -1 none, 1-15 the stock DatPilot table, others a Pilot object of the mission script); 0 in loadout files
  -- version >= 5: veh_file u32 len + chars   Vehicle +0xb2c: Vehicle::setDisplayName 0x47953c sets it to "<name>.veh", or to the
          vehicle type's name + ".fvh"; getDisplayName 0x47951c returns it (the name the loadout was saved as)
  class_version u8       the byte Herc/Tank/Flyer::write add after the Vehicle record (1; Herc::read 0x4a4800 reads it, no case)
Field names are interpretations unless the evidence above names a string; position/heading are floats (an f32 that is not finite is
kept as `position_hex` / `heading_hex`). build also takes the keys of the 2026-11-21 spec (marker, flags, unk428, name338, pilotId,
name, header_hex, position_hex, heading_hex, end, version).
Limit: a multiplayer loadout is sent with an 8-bit length (PlayerSelectVehicleEvent), so it must stay at 255 B or less after the
8-byte object header (build warns). Refused (never misread): an object that is not HERC/TANK/FLYR, a mount count over 127 (the game
reads it as negative), a record that ends early, and a stream no prefix of whose record lzh_encode reproduces (another encoder).
GATE (2026-12-15, every held file under data/, distinct by sha256; the commands, from the repo root):
  find data -type f \( -iname '*.veh' -o -iname '*.fvh' \) -print0 > L; build_vehicle_config.py check @L
      444 paths, 209 distinct: 208 byte-identical after dump + build (record version 6: 175, 4: 29 = pick_oct28, 2: 4 = the
      atr2_19980731 pre-release; 48 FLYR, 2 with a file trailer), 0 differ, 1 refused (sspw_mods MODENABLER/starefield.veh: tag SIMG,
      a mission group, not a vehicle).
  find data -type f -iname '*.mis' -print0 > L; build_vehicle_config.py checkmis @L
      1,160 paths, 791 distinct files (188 not an object stream: text missions of Tribes), 3,265 vehicle objects (3 found by the
      header scan in the truncated ZZ_Blank.mis), 2,463 distinct streams: 2,462 byte-identical (all record version 6; distinct by
      class 1,449 Herc, 733 Tank, 278 Flyer, 2 scanned Tanks; 2 need lzh_fill: h_FiRe_Origins, Pentagon), 0 differ, 1 refused
      (ZZ_Blank.mis's first Tank: the stream is damaged, the record ends early).
  find data -type f -iname '*.rec' -print0 > L; build_vehicle_config.py checkrec data/builds/Starsiege_1000_retail.exe @L
      138 paths, 71 distinct recordings, 250 PlayerSelectVehicleEvents (99 of 67,230 packets hold an event ssnet cannot decode and
      are skipped), 122 distinct loadout blobs: 122 byte-identical (version 6: 109; version 2: 13, from three recordings of the
      pre-release "V 000.147r" in data/inbox_picks/from_archive); the four shipped recordings alone: 84 events, 64 of 64 distinct.
  A built file from a hand-written spec (new keys and the 2026-11-21 keys) reads back as written.
"""
import sys, os, json, struct, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lzh_decode import lzh_decode
from lzh_encode import lzh_encode

TAGS = ('HERC', 'TANK', 'FLYR')

class Refused(Exception):
    """a file or stream this tool does not handle; the message says why"""

class Reader:
    def __init__(self, b): self.b, self.p = b, 0
    def take(self, n):
        if n < 0 or self.p + n > len(self.b): raise Refused('record ends early at +%#x (want %d bytes)' % (self.p, n))
        v = self.b[self.p:self.p + n]; self.p += n; return v
    def u8(self): return self.take(1)[0]
    def i8(self): return struct.unpack('<b', self.take(1))[0]
    def u16(self): return struct.unpack('<H', self.take(2))[0]
    def u32(self): return struct.unpack('<I', self.take(4))[0]
    def i32(self): return struct.unpack('<i', self.take(4))[0]
    def text(self, n): return self.take(n).decode('latin-1')

FLAG_KEYS = ('ai_driven', 'ai_targeting', 'power_on')

def _floats(s, key, raw):
    v = struct.unpack('<%df' % (len(raw) // 4), raw)
    if all(math.isfinite(x) for x in v): s[key] = list(v) if len(v) > 1 else v[0]
    else: s[key + '_hex'] = raw.hex()

def parse_record(rec):
    """the record (plain bytes through the class byte) -> (spec, offset after the class byte)"""
    r = Reader(rec); s = {}
    s['object_id'] = r.u32(); s['net_flags'] = r.u32(); s['address_hex'] = r.take(12).hex()
    v = s['record_version'] = r.i8()
    n = 0
    if v >= 1:
        s['vehicle_id'] = r.u8()
        n = r.i8()
        if n < 0: raise Refused('mount count %d (byte %#x): Vehicle::read takes it as negative and reads no mount' % (n, n & 0xff))
        s['mounts'] = [r.u16() for _ in range(n)]
        for k in FLAG_KEYS: s[k] = r.u8()
        s['team'] = r.i32()
        s['script_class'] = r.text(r.u8())
        if v < 4: s['pre_v4_block_hex'] = r.take(32).hex()
        s['weapons'] = list(r.take(r.u8()))
        _floats(s, 'position', r.take(12)); _floats(s, 'heading', r.take(4))
    if v >= 2:
        if v < 6: g = n
        else:
            g = r.i8()
            if g < 0: raise Refused('fire group count %d: Vehicle::read takes it as negative' % g)
        s['groups'] = [list(r.take(3)) for _ in range(g)]
        f = r.u8()
        if f:
            ln = r.i32()
            if ln < 0: raise Refused('skin length %d' % ln)
            s['skin'] = r.text(ln)
            if f != 1: s['skin_flag'] = f
        else: s['skin'] = None
    if v == 3: s['v3_dword'] = r.u32()
    if v >= 4: s['pilot'] = r.i32()
    if v >= 5:
        ln = r.i32()
        if ln < 0: raise Refused('vehicle file name length %d' % ln)
        s['veh_file'] = r.text(ln)
    s['class_version'] = r.u8()
    return s, r.p

def _get(s, key, old=None, default=None):
    if key in s: return s[key]
    if old and old in s: return s[old]
    return default

def build_record(s):
    o = bytearray()
    if 'header_hex' in s and 'object_id' not in s: o += bytes.fromhex(s['header_hex'])
    else:
        o += struct.pack('<II', s.get('object_id', 0), s.get('net_flags', 0))
        o += bytes.fromhex(s.get('address_hex', '00000000ffffffff00000000'))
    assert len(o) == 20, 'object header must be 20 bytes'
    v = _get(s, 'record_version', 'marker', 6)
    o += struct.pack('<b', v)
    n = 0
    if v >= 1:
        n = len(s['mounts']); assert n < 128, 'at most 127 mounts'
        o += bytes([s['vehicle_id'], n]) + b''.join(struct.pack('<H', m) for m in s['mounts'])
        fl = s.get('flags')
        o += bytes(fl) if fl is not None else bytes(s.get(k, 1) for k in FLAG_KEYS)
        o += struct.pack('<i', _get(s, 'team', 'unk428', 1))
        c = _get(s, 'script_class', 'name338', '').encode('latin-1'); assert len(c) < 256
        o += bytes([len(c)]) + c
        if v < 4: o += bytes.fromhex(s.get('pre_v4_block_hex', '00' * 32))
        o += bytes([len(s['weapons'])]) + bytes(s['weapons'])
        o += bytes.fromhex(s['position_hex']) if 'position_hex' in s else struct.pack('<3f', *s.get('position', (0, 0, 0)))
        o += bytes.fromhex(s['heading_hex']) if 'heading_hex' in s else struct.pack('<f', s.get('heading', 0))
    if v >= 2:
        g = s.get('groups')
        if g is None: g = [[1, 1, 1] for _ in (s['weapons'] if v >= 6 else s['mounts'])]
        if v >= 6: o += struct.pack('<b', len(g))
        else: assert len(g) == n, 'record versions 2-5 hold one group triple per MOUNT (%d)' % n
        for x in g: o += bytes(x)
        if s.get('skin') is None: o += b'\0'
        else: k = s['skin'].encode('latin-1'); o += bytes([s.get('skin_flag', 1)]) + struct.pack('<i', len(k)) + k
    if v == 3: o += struct.pack('<I', s.get('v3_dword', 0))
    if v >= 4: o += struct.pack('<i', _get(s, 'pilot', 'pilotId', 0))
    if v >= 5: k = _get(s, 'veh_file', 'name', '').encode('latin-1'); o += struct.pack('<i', len(k)) + k
    o += bytes([_get(s, 'class_version', 'end', 1)])
    return bytes(o)

def decode_stream(data):
    """one vehicle object's data (the LZH stream) -> spec; raises Refused"""
    plain = lzh_decode(bytes(data))
    s, q = parse_record(plain)
    # The game's writer (LZHWStream, Tribes lzhwstrm.cpp; recon/core/code/lzhwstrm.cpp in the relink) allocates its text buffer with
    # new and fills only the first N-F bytes with spaces: the bytes past the end of the data are whatever the heap held, and the match
    # search compares against them. A zero heap gives 2,460 of the 2,462 distinct mission streams and every held file; the other two
    # need a non-zero byte there (any of 1..255 gives the same stream; the real heap bytes are unknown): `lzh_fill`.
    for fill in range(256):
        for k in range(0, len(plain) - q + 1):     # the record through its class byte, then what a writer put after it
            if lzh_encode(plain[:q + k], fill=fill) == data:
                if k: s['stream_extra_hex'] = plain[q:q + k].hex()
                if fill: s['lzh_fill'] = fill
                return s
    raise Refused('the LZH stream is not what lzh_encode writes for any prefix of its record and any fill byte (another encoder)')

def encode_stream(s):
    return lzh_encode(build_record(s) + bytes.fromhex(s.get('stream_extra_hex', '')), fill=s.get('lzh_fill', 0))

# mis_tool.py's payload hook (2026-12-18, A-021 mission builder): with these two defined, `mis_tool.py dump --payload` gives every
# Herc/Tank/Flyer object of a mission its whole Vehicle record as "payload" (the spec of decode_stream; "data" stays beside it as the original
# bytes, for reference only) and `build` writes the object's data from "payload" alone, so a generated mission needs no vehicle hex.
# A stream decode_stream refuses (another encoder's, or damaged) gets None: mis_tool keeps it as "data" with the reason.
# Gate: recon/notes/a021/mis/gate.py --payload (mis_tool check: retail 75 of 75, held 603 of 603 object streams byte-identical).
def mis_payload_decode(cls, data):
    try: return decode_stream(data)
    except Refused: return None

def mis_payload_encode(cls, payload, data):
    return encode_stream(payload)

def read_file(path):
    d = open(path, 'rb').read()
    tag = d[:4].decode('latin-1')
    if tag not in TAGS: raise Refused('not a vehicle object (tag %r)' % tag)
    size, ver = struct.unpack_from('<II', d, 4)
    if size < 4 or 8 + size > len(d): raise Refused('object size %d does not fit the file (%d B)' % (size, len(d)))
    s = {'tag': tag, 'object_version': ver}; s.update(decode_stream(d[12:8 + size]))
    if len(d) > 8 + size: s['file_trailer_hex'] = d[8 + size:].hex()
    return s, d

def build_file(s):
    pay = encode_stream(s)
    return (s.get('tag', 'HERC').encode('latin-1') + struct.pack('<II', 4 + len(pay), _get(s, 'object_version', 'version', 0)) + pay
            + bytes.fromhex(s.get('file_trailer_hex', '')))

def _paths(args):
    for a in args:
        if a.startswith('@'):
            t = open(a[1:], 'rb').read().decode('utf-8', 'surrogateescape')
            yield from (x for x in t.replace('\0', '\n').split('\n') if x)
        else: yield a

def _distinct(paths):
    seen = {}
    for f in paths:
        d = open(f, 'rb').read(); h = hashlib.sha256(d).hexdigest()
        if h not in seen: seen[h] = (f, d)
    return seen

def _tally(name, total, items, roundtrip):
    """items: [(label, bytes)]; roundtrip(bytes) -> rebuilt bytes or raises Refused"""
    import collections
    ok = bad = 0; ref = collections.Counter(); ver = collections.Counter()
    for label, b in items:
        try:
            out, v = roundtrip(b)
            if out == b: ok += 1; ver[v] += 1
            else: bad += 1; print('DIFFERS %s (%d vs %d B)' % (label, len(out), len(b)))
        except Refused as e: ref[str(e)] += 1; print('REFUSED %s: %s' % (label, e))
    print('%s: %s; %d distinct: %d byte-identical after dump + build (by record version %s), %d differ, %d refused %s'
          % (name, total, len(items), ok, dict(sorted(ver.items())), bad, sum(ref.values()), dict(ref) or ''))

def _rt_file(b):
    import tempfile
    with tempfile.NamedTemporaryFile(delete=False) as t: t.write(b); p = t.name
    try: s, _ = read_file(p)
    finally: os.unlink(p)
    return build_file(json.loads(json.dumps(s))), s['record_version']

def _rt_stream(b):
    s = decode_stream(b); return encode_stream(json.loads(json.dumps(s))), s['record_version']

def mission_vehicle_streams(path):
    """(class, object version, data) of every Herc/Tank/Flyer object of a mission file, found by mis_tool.py's object walk (imported,
    not changed); data is the object's data after its version word (the LZH stream). Returns None when mis_tool reads no object."""
    import mis_tool
    sp = mis_tool.dump(path, mis_tool.DEFAULT_CLASSES); out = []; st = list(sp['objects'])
    while st:
        x = st.pop(0); st += x.get('children') or []
        if x.get('class') in mis_tool.VEHICLES and 'data' in x: out.append((x['class'], x.get('version'), bytes.fromhex(x['data'])))
    if sp['objects']: return out
    d = open(path, 'rb').read()
    if d[:2] == b'//' or not d: return None      # a text mission (Tribes) or empty: no object stream
    # mis_tool reads no object (a truncated file: the outer group's size runs past the end): scan for vehicle object headers whose
    # size fits in the file; each one found is then decoded like any other (a false hit is refused by the record reader)
    i = 0
    while True:
        js = [j for j in (d.find(t, i) for t in (b'HERC', b'TANK', b'FLYR')) if j >= 0]
        if not js: return out
        j = min(js); i = j + 4
        if j + 12 > len(d): continue
        size, ver = struct.unpack_from('<II', d, j + 4)
        if 4 <= size and j + 8 + size <= len(d) and ver == 0:
            out.append(({b'HERC': 'Herc', b'TANK': 'Tank', b'FLYR': 'Flyer'}[d[j:j + 4]] + ' (scan)', ver, d[j + 12:j + 8 + size]))

def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('dump', 'build', 'check', 'checkmis', 'checkrec'): sys.exit(__doc__)
    if a[0] == 'dump':
        try: s, _ = read_file(a[1])
        except Refused as e: sys.exit('%s: refused: %s' % (a[1], e))
        print(json.dumps(s, indent=1, ensure_ascii=False))
    elif a[0] == 'build':
        s = json.load(open(a[1], encoding='utf-8')); b = build_file(s)
        open(a[2], 'wb').write(b)
        print('%s: %s vehicle %s, record version %d, %d mounts, %d weapons, %d B (payload %d B)%s' % (a[2], s.get('tag', 'HERC'),
              s.get('vehicle_id'), _get(s, 'record_version', 'marker', 6), len(s.get('mounts', [])), len(s.get('weapons', [])),
              len(b), len(b) - 12, '' if len(b) - 8 <= 255 else '; WARNING: over 255 B, too long for a multiplayer loadout'))
    elif a[0] == 'check':
        paths = list(_paths(a[1:])); seen = _distinct(paths)
        _tally('check (vehicle files)', '%d paths' % len(paths), [(f, b) for f, b in seen.values()], _rt_file)
    elif a[0] == 'checkmis':
        paths = list(_paths(a[1:])); seen = _distinct(paths); items = {}; nobj = 0; nomis = []
        for f, d in seen.values():
            vs = mission_vehicle_streams(f)
            if vs is None: nomis.append(f); continue
            for tag, ver, data in vs:
                nobj += 1; items.setdefault(hashlib.sha256(data).hexdigest(), ('%s %s' % (f, tag), data))
        _tally('checkmis (mission vehicle objects)', '%d paths, %d distinct files (%d not an object stream), %d vehicle objects'
               % (len(paths), len(seen), len(nomis), nobj),
               list(items.values()), _rt_stream)
    else:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from ssnet import Huff, packet_events, Unknown
        from parse_recording2 import walk
        h = Huff(a[1]); paths = list(_paths(a[2:])); seen = _distinct(paths); items = {}; nev = 0; undec = 0; npk = 0
        for f, d in seen.values():
            pk = []
            try: walk(d, packets=pk)
            except Exception as e: print('RECORDING NOT WALKED %s: %s' % (f, e)); continue
            npk += len(pk)
            for frame, data in pk:
                try: _, evs, _ = packet_events(data, h)
                except (Unknown, EOFError): undec += 1; continue
                for name, seq, fields in evs:
                    if name == 'PlayerSelectVehicleEvent' and fields.get('blob'):
                        nev += 1; b = bytes.fromhex(fields['blob']); items.setdefault(hashlib.sha256(b).hexdigest(), ('%s frame %s' % (f, frame), b))
        _tally('checkrec (PlayerSelectVehicleEvent loadouts)', '%d paths, %d distinct recordings, %d packets (%d with an event ssnet cannot decode, skipped), %d events' % (len(paths), len(seen), npk, undec, nev),
               list(items.values()), _rt_file)

if __name__ == '__main__': main()
