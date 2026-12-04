"""Scan the StaticShape records of .mis files for their SimTSShape animation slots (lab R-046 / FxStatic, 2026-11-25).

Usage:  python3 -I scripts/probes/shape_anim_scan.py FILE.mis|DIR ...   (from the repo root; reads with scripts/mis_tool.py)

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


def walk(objs, path, out):
    for o in objs:
        if o.get('class') == 'StaticShape':
            out.append((path + '/' + str(o.get('name')), o))
        walk(o.get('children') or [], path + '/' + str(o.get('name')), out)


def main(args):
    files = []
    for a in args:
        if os.path.isdir(a):
            files += [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.lower().endswith('.mis')]
        else:
            files.append(a)
    tot = active0 = unplaced = 0
    for f in files:
        r = subprocess.run([sys.executable, '-I', MIS_TOOL, 'dump', f], capture_output=True, text=True)
        try:
            if r.returncode:
                raise ValueError
            d = json.loads(r.stdout)
        except ValueError:
            err = (r.stderr.strip().splitlines() or [''])[-1]
            print('NOT READ', f, err[:160]); continue
        recs = []
        walk(d['objects'], '', recs)
        for idx, (p, o) in enumerate(recs):
            tot += 1
            s = shape_slots(bytes.fromhex(o['data']))
            if s is None:
                unplaced += 1; print('UNPLACED', os.path.basename(f), p); continue
            name, num, slots = s
            bad = [k for k in range(min(num, 8)) if slots[k][3] == 0.0]
            if bad:
                active0 += 1
                print('ZERO', os.path.basename(f), p, name, 'anims', num,
                      ['slot%d seq%d auto%d dur%g @%d' % (k, slots[k][1], slots[k][2], slots[k][3], slots[k][4]) for k in bad])
    print('files %d, StaticShapes %d, with an active slot of animDuration 0.0: %d, unplaced %d' % (len(files), tot, active0, unplaced))


if __name__ == '__main__':
    main(sys.argv[1:])
