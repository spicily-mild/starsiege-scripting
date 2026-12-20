"""Gate of mis_tool.py SimTrigger decode (L-016, 2026-11-26): every distinct SimTrigger record under DIR decodes and re-encodes
the same. usage: python3 -I scripts/probes/trigger_gate.py DIR   Score: data/install1000 170 of 170.
2026-12-19 (S-038): since 2026-12-15 mis_tool.dump gives a SimTrigger "fields" (its whole record, rec_trigger) in place of "data", so
this gate found 0 records in 51 files. It now reads each file twice: dump(..., legacy=True) for the record's bytes ("data"), which go
through get_trigger/put_trigger (the "trigger" view) as before, and the default dump, whose SimTrigger "fields" must write back
(fields_put) to the same bytes. Files are found by *.mis in any case (the old glob missed the 24 retail multiplayer *.MIS).
Measured 2026-12-19: data/install1000 (retail 1.000; the stock 1.004 install holds the same 75 files, sha256 equal): 75 files, 180
SimTrigger nodes (parse_mission.py over the same files: 180 rows of class SimTrigger), 178 distinct records, view decoded 178,
re-encoded same 178, fields 178 of 178 back byte for byte, 160 spheres; the lowercase 51 alone give the old 170 of 170.
mis_tool.py is imported from one folder up (scripts/ in the repository, both/scripts/ in the exchange) or beside this file."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), HERE]; sys.dont_write_bytecode = True
import mis_tool as m
fs = sorted(set(os.path.join(r, f) for r, _, n in os.walk(sys.argv[1]) for f in n if f.lower().endswith('.mis')))
tot = dec = same = 0; files = 0; uniq = {}; classes = {}; spheres = 0; nodes = 0; fsame = fnone = 0
def triggers(n, out):
    if n.get('class') == 'SimTrigger': out.append(n)
    for c in n.get('children', []): triggers(c, out)
for f in fs:
    try: j = m.dump(f, m.DEFAULT_CLASSES, legacy=True); jf = m.dump(f, m.DEFAULT_CLASSES)
    except Exception as e: print('NOT READ', f, e); continue
    if not j['objects']: continue          # a Tribes text mission or a foreign stream: no object read
    files += 1
    a = []; b = []
    for o in j['objects']: triggers(o, a)
    for o in jf['objects']: triggers(o, b)
    if len(a) != len(b): print('COUNT DIFFERS', f, len(a), len(b))
    nodes += len(a)
    for n, nf in zip(a, b):
        if 'data' not in n: print('NO DATA', f, n.get('name')); continue
        d = bytes.fromhex(n['data'])
        if d in uniq: continue
        uniq[d] = 1; tot += 1
        if 'fields' in nf:
            if m.fields_put('SimTrigger', nf['version'], nf['fields']) == d: fsame += 1
            else: print('FIELDS DIFF', f, n.get('name'))
        else: fnone += 1; print('NO FIELDS', f, n.get('name'), nf.get('refused'))
        t = m.get_trigger(d)
        if t:
            dec += 1; spheres += t['sphere']
            classes[t['script_class']] = classes.get(t['script_class'], 0) + 1
            if m.put_trigger(d, t) == d: same += 1
            else: print('DIFF', n.get('name'))
        else: print('NODEC', n.get('name'), len(d))
print('files', files, 'SimTrigger nodes', nodes, 'unique SimTrigger records', tot, 'decoded', dec, 're-encoded same', same,
      'sphere', spheres, '| fields back byte for byte', fsame, 'no fields', fnone)
print(sorted(classes.items(), key=lambda x: -x[1])[:15])
