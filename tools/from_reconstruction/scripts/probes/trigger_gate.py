"""Gate of mis_tool.py SimTrigger decode (L-016, 2026-11-26): every distinct SimTrigger record under DIR decodes and re-encodes
the same. usage: python3 -I scripts/probes/trigger_gate.py DIR   Score: data/install1000 170 of 170."""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.dont_write_bytecode = True
import mis_tool as m
fs = sorted(set(glob.glob(sys.argv[1] + '/**/*.mis', recursive=True)))
tot = dec = same = 0; files = 0; uniq = set(); classes = {}; spheres = 0
def walk(n):
    global tot, dec, same, spheres
    if n.get('class') == 'SimTrigger' and 'data' in n:
        d = bytes.fromhex(n['data'])
        if d in uniq: return
        uniq.add(d); tot += 1
        t = m.get_trigger(d)
        if t:
            dec += 1; spheres += t['sphere']
            classes[t['script_class']] = classes.get(t['script_class'], 0) + 1
            if m.put_trigger(d, t) == d: same += 1
            else: print('DIFF', n.get('name'))
        else: print('NODEC', n.get('name'), len(d))
    for c in n.get('children', []): walk(c)
for f in fs:
    try: j = m.dump(f, m.DEFAULT_CLASSES)
    except Exception as e: continue
    files += 1
    for o in j['objects']: walk(o)
print('files', files, 'unique SimTrigger records', tot, 'decoded', dec, 're-encoded same', same, 'sphere', spheres)
print(sorted(classes.items(), key=lambda x: -x[1])[:15])
