#!/usr/bin/env python3
"""Build Starsiege vehicle files (.veh / .fvh: HERC or TANK objects) from a JSON spec, and dump existing ones to that spec (request
S-004: the scripting project spawns built vehicles by script; 2026-11-21).

usage (repo root or anywhere; stdlib only):
  python3 -I build_vehicle_config.py dump FILE.veh [> spec.json]     the file as an editable JSON spec
  python3 -I build_vehicle_config.py build spec.json OUT.veh         a vehicle file from a spec
  python3 -I build_vehicle_config.py check FILE...                   dump + build each file and compare the bytes (the gate)
Needs lzh_encode.py and lzh_decode.py beside it.

File = tag[4] ("HERC"/"TANK"), u32 size (= 4 + payload length), u32 version (0), then the payload: the record below compressed with
Darkstar's LZH (lzh_encode.py). The record is what Vehicle::write (retail 0x48194c; byte-exact reconstruction in the reconstruction
project, 2026-11-21) writes, then one byte 1 that Herc::write / Tank::write add:
  header        20 bytes  SimMovement::write (stock files: 12 zero bytes, ff ff ff ff, 4 zero bytes); kept as hex
  marker        u8        6: the record version of the retail game (older pre-release files carry 2 or 4 and another layout;
                          `dump`/`check` refuse them)
  vehicle_id    u8        as in defaultVehicles.cs / allowVehicle
  mounts        u8 count + u16 each   component id per mount point (0 = empty). The game writes as many as the vehicle's datablock
                          has mount points (8 in every sample): keep the count of the template
  flags         3 x u8    three bools of the vehicle state (bits 0x10, 0x20, 0x40 of Vehicle +0x5d8; 1 1 1 in the samples)
  unk428        u32       (1 in the samples)
  name338       u8 length + chars   (empty in the samples)
  weapons       u8 count + u8 each  weapon id per hardpoint (0 = empty), as newWeapon ids
  position      3 x f32   (0 in loadout files)
  heading       f32
  groups        u8 count + 3 x u8 each   per weapon: member of fire group 1, 2, 3 (0/1)
  skin          bool + (u32 length + chars)   custom skin path (e.g. skins\\eman_cow.bmp); null = none
  unk9bc        u32
  name          u32 length + chars   the custom vehicle name (may be empty)
  end           u8        1 (written by Herc::write / Tank::write)
Field names after `vehicle_id`/`mounts`/`weapons` are interpretations (names are guesses, except where the scripts confirm them).
Limit: a multiplayer loadout is sent with an 8-bit length, so a vehicle used online must compress to 255 bytes or fewer (build warns).
GATE (2026-11-21): `check` over the 117 distinct vehicle files held by the reconstruction project (217 with duplicates): all 84 of
record version 6 byte-identical after dump + build, 0 different; 33 of older versions (2: 4, 4: 29) refused. A built file (the stock
Goad with other weapons, fire groups and a name) reads back with this tool and with decode_vehicle_config.py.
Flyers (2026-11-23; owner: flyers are shipped): no FLYR loadout file exists in the 557 distinct volumes held here or the archive's
1,098 (no .veh/.fvh member at all), but every Flyer object of a retail mission is the same record: wrapped as a file (tag FLYR, size,
the object's version, its data) all 44 distinct mission Flyer records dump + build byte-identical, as do the 227 Herc and 129 Tank
records of the missions. Flyer definitions themselves are data scripts (datFlyer_*.cs in scripts.vol), not vehicle files.
"""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lzh_decode import lzh_decode
from lzh_encode import lzh_encode

class OldVersion(Exception):
    """a record of an older format version (marker 2 or 4 in the 1998 pre-releases): another layout, not handled"""

class Reader:
    def __init__(self, b): self.b, self.p = b, 0
    def take(self, n):
        if self.p + n > len(self.b): raise ValueError('record ends early at +%#x (want %d bytes)' % (self.p, n))
        v = self.b[self.p:self.p + n]; self.p += n; return v
    def u8(self): return self.take(1)[0]
    def u16(self): return struct.unpack('<H', self.take(2))[0]
    def u32(self): return struct.unpack('<I', self.take(4))[0]
    def f32(self): return struct.unpack('<f', self.take(4))[0]
    def text(self, n): return self.take(n).decode('latin-1')

def parse_record(rec):
    r = Reader(rec); s = {}
    s['header_hex'] = r.take(20).hex()
    s['marker'] = r.u8()
    if s['marker'] != 6: raise OldVersion(s['marker'])
    s['vehicle_id'] = r.u8()
    s['mounts'] = [r.u16() for _ in range(r.u8())]
    s['flags'] = [r.u8() for _ in range(3)]
    s['unk428'] = r.u32()
    s['name338'] = r.text(r.u8())
    s['weapons'] = list(r.take(r.u8()))
    s['position_hex'] = r.take(12).hex()          # three floats, kept as bytes so -0.0 / NaN patterns survive
    s['heading_hex'] = r.take(4).hex()
    s['groups'] = [list(r.take(3)) for _ in range(r.u8())]
    s['skin'] = r.text(r.u32()) if r.u8() else None
    s['unk9bc'] = r.u32()
    s['name'] = r.text(r.u32())
    s['end'] = r.u8()
    if r.p != len(rec): s['extra_hex'] = rec[r.p:].hex()   # e.g. a decoder artefact; not written back
    return s

def build_record(s):
    o = bytearray(bytes.fromhex(s.get('header_hex', '00' * 12 + 'ff' * 4 + '00' * 4)))
    assert len(o) == 20, 'header_hex must be 20 bytes'
    o += bytes([s.get('marker', 6), s['vehicle_id'], len(s['mounts'])])
    for m in s['mounts']: o += struct.pack('<H', m)
    o += bytes(s.get('flags', [1, 1, 1]))
    o += struct.pack('<I', s.get('unk428', 1))
    n = s.get('name338', '').encode('latin-1'); o += bytes([len(n)]) + n
    o += bytes([len(s['weapons'])]) + bytes(s['weapons'])
    o += bytes.fromhex(s.get('position_hex', '00' * 12)) + bytes.fromhex(s.get('heading_hex', '00' * 4))
    g = s.get('groups', [[1, 1, 1] for _ in s['weapons']]); o += bytes([len(g)])
    for x in g: o += bytes(x)
    if s.get('skin') is None: o += b'\x00'
    else: k = s['skin'].encode('latin-1'); o += b'\x01' + struct.pack('<I', len(k)) + k
    o += struct.pack('<I', s.get('unk9bc', 0))
    k = s.get('name', '').encode('latin-1'); o += struct.pack('<I', len(k)) + k
    o += bytes([s.get('end', 1)])
    return bytes(o)

def read_file(path):
    d = open(path, 'rb').read()
    tag = d[:4].decode('latin-1')
    if tag not in ('HERC', 'TANK', 'FLYR'): raise ValueError('%s: not a vehicle object (tag %r)' % (path, tag))
    size, ver = struct.unpack_from('<II', d, 4)
    plain = lzh_decode(d[12:8 + size])
    s = {'tag': tag, 'version': ver}; s.update(parse_record(plain))
    return s, d

def build_file(s):
    pay = lzh_encode(build_record(s))
    return s.get('tag', 'HERC').encode('latin-1') + struct.pack('<II', 4 + len(pay), s.get('version', 0)) + pay

def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('dump', 'build', 'check'): sys.exit(__doc__)
    if a[0] == 'dump':
        s, _ = read_file(a[1]); print(json.dumps(s, indent=1, ensure_ascii=False))
    elif a[0] == 'build':
        s = json.load(open(a[1], encoding='utf-8')); b = build_file(s)
        open(a[2], 'wb').write(b)
        n = len(b) - 12
        print('%s: %s vehicle %d, %d mounts, %d weapons, %d B (payload %d B)%s' % (a[2], s.get('tag', 'HERC'), s['vehicle_id'],
              len(s['mounts']), len(s['weapons']), len(b), n,
              '' if len(b) - 8 <= 255 else '; WARNING: over 255 B, too long for a multiplayer loadout'))
    else:
        import hashlib, collections
        ok = bad = 0; old = collections.Counter(); seen = set(); dup = 0
        for f in a[1:]:
            d0 = open(f, 'rb').read(); h = hashlib.sha256(d0).hexdigest()
            if h in seen: dup += 1; continue
            seen.add(h)
            try:
                s, d = read_file(f); b = build_file(json.loads(json.dumps(s)))
                if b == d: ok += 1
                else: bad += 1; print('DIFFERS %s (%d vs %d B)' % (f, len(b), len(d)))
            except OldVersion as e: old[e.args[0]] += 1
            except Exception as e: bad += 1; print('ERROR %s: %s' % (f, e))
        print('check: %d distinct files (%d duplicates skipped): %d byte-identical after dump + build, %d not; older record versions '
              'not handled: %s' % (len(seen), dup, ok, bad, dict(old) or 'none'))

if __name__ == '__main__': main()
