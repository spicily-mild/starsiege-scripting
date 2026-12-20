"""Scan the StaticShape records of .mis files for their SimTSShape animation slots (lab R-046 / FxStatic, 2026-11-25).

Usage:  python3 -I scripts/probes/shape_anim_scan.py FILE.mis|DIR ...   (a DIR is searched recursively; reads with mis_tool.py, found
        one folder up (scripts/probes/ in the repository, both/scripts/probes/ in the exchange) or beside it)

Each StaticShape's data (after the class version word) holds SimTSShape::read's part (Tribes simTSShape.cpp, the same in retail
by the byte layout: StaticShape's own version word follows the 8 slots in every record): u32 length + shape name (NUL included),
u32 length + hulk name, UInt8 m_currNumAnimations, then AnimationParams[8] of 16 bytes (bool isSet, pad 3, int seqIndex,
bool autoStart, pad 3, float animDuration).
Retail StaticShape::animationParamsChanged (0x451244) creates a thread for each of the first m_currNumAnimations slots and
divides the sequence's fDuration by animDuration (fdiv at 0x4512ef): a slot in use with animDuration 0.0 and a sequence of
non-zero length raises the FPU zero-divide trap (0xC000008E) while the .mis loads.
The shape name is found as the first u32 length followed by that many bytes ending in NUL whose text ends in .dts (any case);
the tool prints a record it cannot place that way, so nothing is dropped silently.
Gate (2026-11-25, met): the lab's crash node in `from_lab/l007/dm_claude_fxstatic.mis` (IHI_HELL 162: slot 0, data offset 155,
the lab's byte) and the archive's Downtown.mis (exactly one record, Drive_IN1 = the lab's object 28, offset 151, the lab's byte)
and IHI_HELL.mis (the archive project's `archive/_contributed/sspw/multiplayer/`: exactly one of 169, fx_shock_lgT at 155 = the
lab's 162; 39 with 0.0 in slot 0, the other 38 with no animation in use = the lab's 38 that loaded) show an active slot at 0.0;
the 75 retail 1.000 install missions (2,085 StaticShapes, all load) show none; 0 records unplaced.
2026-12-19 (S-038): mis_tool.py dump writes "fields" in place of "data" since 2026-12-15, so this probe stopped on KeyError: 'data'.
It now reads the raw record from `dump --legacy` (the old form, "data" = the original bytes; the offsets printed stay those of the
gate) and checks each StaticShape against the default dump's "fields" (SimTSShape currNumAnimations and animParams, mis_tool's
StaticShape reader): a record where the two readings differ is printed as FIELDS DIFFER. Measured again 2026-12-19: retail 1.000
install (data/install1000) 75 files, 2,085 StaticShapes, 0 active slot at 0.0, 0 unplaced, 0 differ; the stock 1.004 install
(/mnt/c/Dynamix/Starsiege_1004_fresh) holds the same 75 files byte for byte (sha256), same result; the gate files again: the lab's
dm_claude_fxstatic.mis, Downtown.mis and IHI_HELL.mis each show exactly the one record named above, at the same offset.
"""
import json, os, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MIS_TOOL = next((c for c in (os.path.join(HERE, 'mis_tool.py'), os.path.join(HERE, '..', 'mis_tool.py')) if os.path.exists(c)),
                os.path.join(HERE, '..', 'mis_tool.py'))   # beside it (an export) or one folder up (scripts/probes/)


def shape_slots(b):
    for i in range(0, min(len(b), 400) - 4):
        n = struct.unpack_from('<I', b, i)[0]
        if 5 <= n <= 64 and i + 4 + n <= len(b) and b[i + 4 + n - 1] == 0:
            name = b[i + 4:i + 4 + n - 1]
            if name.lower().endswith(b'.dts') and all(32 <= c < 127 for c in name):
                p = i + 4 + n
                hl = struct.unpack_from('<I', b, p)[0]
                p += 4 + hl
                num = b[p]
                p += 1
                slots = []
                for k in range(8):
                    isset, seq, auto, dur = struct.unpack_from('<B3xiB3xf', b, p + 16 * k)
                    slots.append((isset, seq, auto, dur, p + 16 * k + 12))
                return name.decode(), num, slots
    return None


def fields_slots(f):
    """(shape name, currNumAnimations, [(isSet, seqIndex, autoStart, animDuration)] * 8) from a default dump's "fields", or None"""
    t = (f or {}).get('SimTSShape') or {}
    if 'animParams' not in t: return None
    return t.get('shapeName'), t.get('currNumAnimations'), [(a.get('isSet'), a.get('seqIndex'), a.get('autoStart'), a.get('animDuration'))
                                                            for a in t['animParams']]


def run_dump(f, *opt):
    r = subprocess.run([sys.executable, '-I', MIS_TOOL, 'dump', f] + list(opt), capture_output=True, text=True)
    if r.returncode:
        raise ValueError((r.stderr.strip().splitlines() or [''])[-1])
    return json.loads(r.stdout)


def walk(objs, path, out):
    for o in objs:
        if o.get('class') == 'StaticShape':
            out.append((path + '/' + str(o.get('name')), o))
        walk(o.get('children') or [], path + '/' + str(o.get('name')), out)


def main(args):
    files = []
    for a in args:
        if os.path.isdir(a):
            files += sorted(os.path.join(r, f) for r, _, fs in os.walk(a) for f in fs if f.lower().endswith('.mis'))   # recursive (2026-12-19)
        else:
            files.append(a)
    tot = active0 = unplaced = differ = 0
    for f in files:
        try:
            d = run_dump(f, '--legacy')          # "data" = the record's bytes after the class version word
            nd = run_dump(f)                     # "fields" where mis_tool's reader takes the record
        except ValueError as e:
            print('NOT READ', f, str(e)[:160]); continue
        recs = []
        walk(d['objects'], '', recs)
        frecs = []
        walk(nd['objects'], '', frecs)
        for idx, (p, o) in enumerate(recs):
            tot += 1
            s = shape_slots(bytes.fromhex(o['data']))
            if s is None:
                unplaced += 1; print('UNPLACED', os.path.basename(f), p); continue
            name, num, slots = s
            fs = fields_slots(frecs[idx][1].get('fields')) if idx < len(frecs) else None
            if fs is not None and (fs[0] != name or fs[1] != num or fs[2] != [x[:4] for x in slots]):
                differ += 1; print('FIELDS DIFFER', os.path.basename(f), p, name)
            bad = [k for k in range(min(num, 8)) if slots[k][3] == 0.0]
            if bad:
                active0 += 1
                print('ZERO', os.path.basename(f), p, name, 'anims', num,
                      ['slot%d seq%d auto%d dur%g @%d' % (k, slots[k][1], slots[k][2], slots[k][3], slots[k][4]) for k in bad])
    print('files %d, StaticShapes %d, with an active slot of animDuration 0.0: %d, unplaced %d, fields differ %d' % (
          len(files), tot, active0, unplaced, differ))


if __name__ == '__main__':
    main(sys.argv[1:])
