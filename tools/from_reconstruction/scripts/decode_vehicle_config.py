#!/usr/bin/env python3
"""Decode Starsiege vehicle configurations (.fvh/.veh files, and HERC/TANK/FLYR objects in .mis).

usage: python3 -I decode_vehicle_config.py <file> [<file> ...]
Each config is a persistent object (tag[4], u32 size, u32 version) whose payload is an
LZH stream (Herc::read 0x4A81EC wraps the input in an LZHRStream, then calls Vehicle::read).
Decoded layout, inferred from 2 .fvh files and 6 mission Hercs (field names are
interpretations, checked against defaultVehicles.cs and the component id ranges in dat*.cs):
  +0x00..0x13  object header (+0x0C = 0xFFFFFFFF in loadout files)
  +0x14 u8     6 (constant in all samples; purpose unknown)
  +0x15 u8     vehicle id (as in allowVehicle / defaultVehicles.cs)
  +0x16 u8     n_mounts
  +0x17 u16[n] mountable id per mount point (1xx engine, 2xx reactor, 3xx shield,
               4xx sensor, 80x computer, 81x ECM, 83x cloak, 88x booster, 92x-93x armor, ...)
  then 4 bytes (01 01 01 01 or 01 01 01 04 in samples), 4 zero bytes,
  u8 n_weapons, u8[n] weapon id per hard point (as in newWeapon ids)
Anything after that (mission Hercs carry more, e.g. AI/path state) is not decoded.
"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lzh_decode import lzh_decode

KIND = [(100, 199, 'engine'), (200, 299, 'reactor'), (300, 399, 'shield'), (400, 499, 'sensor'),
        (800, 809, 'computer'), (810, 819, 'ecm'), (820, 829, 'thermal'), (830, 839, 'cloak'),
        (840, 844, 'shield modulator'), (845, 849, 'capacitor'), (850, 859, 'amplifier'),
        (860, 864, 'mountable'), (865, 869, 'battery'), (870, 879, 'capacitor/mountable'),
        (880, 889, 'booster'), (890, 899, 'repair'), (900, 925, 'mountable'), (926, 939, 'armor')]
def kind(i): return next((k for lo, hi, k in KIND if lo <= i <= hi), '?')

def parse_cfg(plain):
    p = 0x14
    if len(plain) < p + 3: return None
    marker, vid, nm = plain[p], plain[p + 1], plain[p + 2]; p += 3
    mounts = list(struct.unpack_from(f'<{nm}H', plain, p)); p += 2 * nm
    flags = plain[p:p + 4].hex(); p += 8
    nw = plain[p]; weapons = list(plain[p + 1:p + 1 + nw])
    return dict(marker=marker, vehicle_id=vid, mounts=[(m, kind(m)) for m in mounts],
                flags=flags, weapons=weapons)

def objects(d):
    """yield (tag, payload) for config objects: whole file, or HERC/TANK/FLYR objects inside a .mis"""
    if d[:4] in (b'HERC', b'TANK', b'FLYR'):
        size = struct.unpack_from('<I', d, 4)[0]; yield d[:4].decode(), d[12:8 + size]; return
    i = 0
    while True:
        j = min((k for k in (d.find(t, i) for t in (b'HERC', b'TANK', b'FLYR')) if k >= 0), default=-1)
        if j < 0: return
        size = struct.unpack_from('<I', d, j + 4)[0]
        if 12 < size < 4096: yield d[j:j + 4].decode(), d[j + 12:j + 8 + size]
        i = j + 4

if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
    print(__doc__.strip().splitlines()[2]); sys.exit(0 if len(sys.argv) > 1 else 2)
for f in sys.argv[1:]:
    d = open(f, 'rb').read()
    for tag, payload in objects(d):
        cfg = parse_cfg(lzh_decode(payload))
        print(os.path.basename(f), tag, cfg)
