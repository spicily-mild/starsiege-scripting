#!/usr/bin/env python3
"""Decode Starsiege vehicle configurations (.fvh/.veh files, and the Herc/Tank/Flyer objects of a .mis) into one line each.

usage: python3 -I decode_vehicle_config.py <file> [<file> ...]   (game files are untrusted data: always -I)
The record and its field names (with their evidence and confidence) are those of build_vehicle_config.py, which this script calls:
Vehicle::read (retail 0x481388, byte-exact in the reconstruction) for the record versions 1-6. Each mount id gets its component kind
from the id ranges of the dat*.cs scripts. A file or object the reader refuses is printed with the reason, never guessed at.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_vehicle_config as bvc

KIND = [(100, 199, 'engine'), (200, 299, 'reactor'), (300, 399, 'shield'), (400, 499, 'sensor'),
        (800, 809, 'computer'), (810, 819, 'ecm'), (820, 829, 'thermal'), (830, 839, 'cloak'),
        (840, 844, 'shield modulator'), (845, 849, 'capacitor'), (850, 859, 'amplifier'),
        (860, 864, 'mountable'), (865, 869, 'battery'), (870, 879, 'capacitor/mountable'),
        (880, 889, 'booster'), (890, 899, 'repair'), (900, 925, 'mountable'), (926, 939, 'armor')]
def kind(i): return 'empty' if i == 0 else next((k for lo, hi, k in KIND if lo <= i <= hi), '?')

def line(s):
    keep = ('record_version', 'vehicle_id', 'team', 'script_class', 'weapons', 'position', 'heading', 'skin', 'pilot', 'veh_file')
    out = {k: s[k] for k in keep if k in s}
    if 'mounts' in s: out['mounts'] = [(m, kind(m)) for m in s['mounts']]
    out['flags'] = ''.join(k[0] if s.get(k) else '-' for k in bvc.FLAG_KEYS if k in s)   # a = ai_driven, a = ai_targeting, p = power_on
    return out

if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
    print(__doc__.strip()); sys.exit(0 if len(sys.argv) > 1 else 2)
for f in sys.argv[1:]:
    name = os.path.basename(f)
    if f.lower().endswith('.mis'):
        vs = bvc.mission_vehicle_streams(f)
        if vs is None: print(name, 'no object stream (a text mission?)'); continue
        for cls, ver, data in vs:
            try: print(name, cls, line(bvc.decode_stream(data)))
            except bvc.Refused as e: print(name, cls, 'REFUSED:', e)
    else:
        try: s, _ = bvc.read_file(f); print(name, s['tag'], line(s))
        except bvc.Refused as e: print(name, 'REFUSED:', e)
