#!/usr/bin/env python3
"""mission_to_spec.py: one mission of an `ss-project 1` file -> the `mis_tool 1` spec that `mis_tool.py build` takes (S-054, 2026-12-22).

usage:  python3 -I mission_to_spec.py build  PROJECT.json MISSION OUT.mis|OUT.json --game DIR [--ted MyLand.ted.vol]
            finds the stock mission and its ground under DIR (a game folder or the unpacked discs; case does not matter)
        python3 -I mission_to_spec.py spec   PROJECT.json MISSION INPUTS.json OUT.mis|OUT.json      (no game file: a test vector)
        python3 -I mission_to_spec.py inputs PROJECT.json MISSION OUT.json --game DIR [--ted ...]   (what `build` would pass; holds
            the whole height grid and the stock world objects: game data, keep it local)
The format and the rules: scripting's SS_PROJECT_DRAFT.md section 3, "The hand-over to the .mis builder" (second draft, 2026-12-22).
mission_to_spec() is pure: no file, no clock, no global state. Its arguments:
  type        'campaign' or 'map'
  mission     one item of the project's `missions`, after check_project(). What cannot be built raises ValueError; it is no full check
  world       [{"group": name, "object": node}]: every object of the seven WORLD classes of the stock mission in the file's order, node
              as mis_tool.dump() gives it ("fields" form)
  ground      function (x, y) -> height, a double (Grid below)
  vehicles    {id: {"class", "kind", "mounts": [..], "weapons": [..]}} (load_vehicles: recon/notes/s045_415/vehicles.csv)
  nav_tags    {'alpha': 252600, ...} (NAV_TAGS)
  ted_prefix  text put before the stock volume's name: '', 'campaign\\\\Human\\\\' ... ; not used for an `own` terrain
  middle      [x, y], what a map's drop points without a heading face; may be None in a campaign
The objects come from the constructors of recon/notes/a021/mis/mis_gen.py. Readings chosen where the draft leaves two are marked READING.
TEST: recon/notes/exchange_426/mission_vectors/gate.py (vectors rebuilt, mis_tool.py check, places, angles and names read back by a
reader of its own, wrong readings that must change the bytes; with --game all 59 stock grounds; with --js the archive's builder)."""
import sys, os, csv, json, math, copy
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
RECON = os.path.join(HERE, '..', 'recon', 'notes')
for _p in (HERE, os.path.join(HERE, '..', '..', 'both', 'scripts'), os.path.join(RECON, 'a021', 'mis')):
    if os.path.isdir(_p) and _p not in sys.path: sys.path.append(_p)
import mis_gen as G

WORLD = ('SimVolume', 'SimTerrain', 'SimSky', 'SimPlanet', 'ESPalette', 'SimStarField', 'Snowfall')
TEAMS = ('none', 'yellow', 'blue', 'red', 'purple')                # the index of ss-layout 1 and of DropPointGroupN
BIT = {'none': 0, 'yellow': 1, 'blue': 2, 'red': 4, 'purple': 8}
NAV_TAGS = {n: 252600 + i for i, n in enumerate(                   # Mission.Strings.cs 1954-1990, IDNAV_<NAME>
    'alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo one two three four five six seven eight nine ten caanon north '
    'omega heal reload yellow blue red purple transport king heretics zenall convoy redgoal bluegoal'.split())}
OWN_WORLD = {'Desert': 'DM_Sacrifice_to_Bast', 'Europa': 'DM_Impact', 'Ice': 'CTF_Winter_Wasteland', 'Mars': 'CTF_City_on_the_Edge',
             'Mercury': 'DM_Mercury_Rising', 'Moon': 'DM_Lunacy', 'Pluto': 'DM_Fear_in_Isolation', 'Temperate': 'CTF_Balance_of_Power',
             'Titan': 'CTF_Circular_Logic', 'Venus': 'DM_Bloody_Brunch'}
FLAG = {'blue': ('Blue', 'team2.dts', 241, 252627), 'purple': ('Purple', 'team4.dts', 243, 252629)}       # the page's own values
PAD = {'heal': ('Heal', 'xheal_lite.dts', 2020000), 'ammo': ('Ammo', 'xammo_lite.dts', 2020001), 'zen': ('Zen', 'xzen_lite.dts', 2020002)}
KINDS = {'campaign': ('drop', 'turret', 'vehicle', 'path', 'nav'), 'map': ('drop', 'turret', 'flag', 'heal', 'ammo', 'zen')}

def num(v):
    """a number of the project as a double. READING: a minus zero becomes plus zero (JSON's -0 is 0 to Python and -0 to JavaScript)."""
    return float(v) + 0.0

def angle(degrees):
    return num(degrees) * math.pi / 180

def height(ground, x, y, above=0.0):
    return G.f32(ground(x, y) + above)

def world_groups(world, own, prefix):
    names, by = [], {}
    for w in world:
        node = copy.deepcopy(w['object']); node.pop('size', None)
        if node['class'] not in WORLD: raise ValueError('world: class %s' % node['class'])
        if w['group'] not in by: names.append(w['group']); by[w['group']] = []
        by[w['group']].append(node)
    first = ('volumes', 'world', 'environment')                    # any other group (no stock ground has one) after these three
    names.sort(key=lambda n: first.index(n.lower()) if n.lower() in first else 3)
    vols = [n for g in names for n in by[g] if n['class'] == 'SimVolume' and n['name'] == 'tedVolume']
    ters = [n for g in names for n in by[g] if n['class'] == 'SimTerrain']
    if len(vols) != 1 or len(ters) != 1: raise ValueError('world: %d tedVolume, %d SimTerrain; one of each is needed' % (len(vols), len(ters)))
    f = vols[0]['fields']['SimVolume']
    if own is None: f['fileName'] = prefix + f['fileName']
    else: f['fileName'] = own + '.ted.vol'; ters[0]['fields']['SimTerrain']['tedFile'] = own + '.ted.dtf'
    return [G.group(g, by[g]) for g in names]

def mission_to_spec(type, mission, world, ground, vehicles, nav_tags, ted_prefix, middle):
    if type not in KINDS: raise ValueError('type %r' % (type,))
    if mission.get('own_mis'): raise ValueError('own_mis: the author brings this .mis')
    objs = mission.get('objects', []); groups = mission.get('groups', [])
    if groups and type == 'map': raise ValueError('groups on a map')
    for o in objs:
        if o['kind'] not in KINDS[type]: raise ValueError('%s: kind %r in a %s' % (o['id'], o['kind'], type))
    def at(x, y, above=0.0):
        x, y = num(x), num(y)
        return [x, y, height(ground, x, y, above)]
    name = lambda o: o.get('name', o['id'])
    out = world_groups(world, mission['terrain'].get('own'), ted_prefix)
    turrets = [G.turret(name(o), 'hMarsLaserShort.dts', at(o['x'], o['y']), 6, [301714, 301714], team=BIT[o['team']],
                        indestructible=bool(o.get('indestructible')), sustainable=250000.0 if o.get('indestructible') else 5000.0)
               for o in objs if o['kind'] == 'turret']
    if type == 'campaign': campaign(out, mission, objs, groups, turrets, at, name, vehicles, nav_tags)
    else: multiplayer(out, objs, turrets, at, name, middle)
    return G.mission(out)

def campaign(out, mission, objs, groups, turrets, at, name, vehicles, nav_tags):
    destroy = {j['destroy'] for j in mission.get('script', {}).get('objectives', []) if j.get('destroy')}
    cls = {'@' + g['id']: g.get('class', g['name'] if '@' + g['id'] in destroy else '') for g in groups}
    for o in objs:
        if o.get('group') and o['group'] not in cls: raise ValueError('%s: no group %s' % (o['id'], o['group']))
    def vehicle(o):
        v = vehicles.get(int(o['vehicle']))
        if v is None: raise ValueError('%s: vehicle %r is not in the table' % (o['id'], o['vehicle']))
        if v['kind'] == 'Flyer' and 'above' not in o: raise ValueError('%s: a flyer needs `above`' % o['id'])
        return G.vehicle(v['class'], name(o), int(o['vehicle']), v['mounts'], v['weapons'], at(o['x'], o['y'], num(o.get('above', 0))),
                         angle(o.get('heading', 0)), team=BIT[o['team']], pilot=o.get('pilot', 0), script_class=cls.get(o.get('group'), ''))
    for g in groups:                                               # READING: a group with no vehicle in it is written, empty
        out.append(G.group(g['name'], [vehicle(o) for o in objs if o.get('group') == '@' + g['id']]))
    if turrets: out.append(G.group('Turrets', turrets))
    for o in objs:
        k = o['kind']
        if k == 'vehicle' and not o.get('group'): out.append(vehicle(o))
        elif k == 'drop': out.append(G.droppoint(at(o['x'], o['y']), angle(o.get('heading', 0)), name(o)))
        elif k == 'nav':
            if o['label'] not in nav_tags: raise ValueError('%s: label %r' % (o['id'], o['label']))
            out.append(G.navmarker(name(o), at(o['x'], o['y']), 241, nav_tags[o['label']], enabled=0 if o.get('hidden') else 1))
        elif k == 'path':
            out.append(G.group(name(o), [G.marker('marker%d' % (i + 1), at(p[0], p[1], num(o.get('above', 0)))) for i, p in enumerate(o['points'])]))

def multiplayer(out, objs, turrets, at, name, middle):
    for team in ('blue', 'purple'):
        fs = [o for o in objs if o['kind'] == 'flag' and o['team'] == team]
        if len(fs) > 1: raise ValueError('two %s flags' % team)
        for o in fs:                                               # the page's heights: the flag 1 m into the ground, the rest on it
            C, dts, nav, tag = FLAG[team]
            out.append(G.group(C + 'Base', [
                G.static_shape(team + 'Flag', dts, at(o['x'], o['y'], -1.0), query_id=BIT[team], anims=1, no_collide=1),
                G.trigger(C + 'FlagTrigger', at(o['x'], o['y']), C + 'FlagTrigger', 20.0),
                G.navmarker('NavPoint', at(o['x'], o['y']), nav, tag)], 'SimShapeGroup'))
    if any(o['kind'] == 'flag' and o['team'] not in FLAG for o in objs): raise ValueError('a flag is blue or purple')
    shapes, trigs = [], []
    for o in objs:
        if o['kind'] not in PAD: continue
        if o['team'] == 'none': raise ValueError('%s: a pad needs a team' % o['id'])
        what, dts, tag = PAD[o['kind']]; c = o['team'].capitalize() + what; n = len(shapes) + 1      # one count over all pads
        shapes.append(G.static_shape('%sGenerator%d' % (c, n), dts, at(o['x'], o['y']), class_name=c, query_id=BIT[o['team']], tag_val1=tag))
        trigs.append(G.trigger('%s%d' % (c, n), at(num(o['x']) + 20, num(o['y']) + 20), c))           # its own ground, not the shape's
    if shapes: out += [G.group('PowerGenerators', shapes, 'SimShapeGroup'), G.group('triggers', trigs)]
    if turrets: out.append(G.group('Turrets', turrets))
    def facing(o):
        if 'heading' in o: return angle(o['heading'])
        return math.atan2(num(o['y']) - middle[1], num(o['x']) - middle[0]) + math.pi / 2
    for i, team in enumerate(TEAMS):
        out.append(G.group('DropPointGroup%s' % (i or ''), [G.droppoint(at(o['x'], o['y']), facing(o), name(o))
                   for o in objs if o['kind'] == 'drop' and o.get('team', 'none') == team], 'ESDropPointGroup'))

# ---- what the caller makes for it

class Grid:
    """ground(x, y) of a height grid: rows from south to north, each from west to east; `origin` = world x, y of the first number.
    READING of "held inside the grid": each corner's index is held, so a point outside gets the edge's height (the page's rule)."""
    def __init__(self, origin, square, rows):
        self.ox, self.oy = origin; self.sq = square; self.rows = rows
    def __call__(self, x, y):
        gx, gy = (x - self.ox) / self.sq, (y - self.oy) / self.sq
        ix, iy = math.floor(gx), math.floor(gy); fx, fy = gx - ix, gy - iy
        def h(i, j):
            r = self.rows[max(0, min(len(self.rows) - 1, j))]
            return r[max(0, min(len(r) - 1, i))]
        return h(ix, iy) * (1 - fx) * (1 - fy) + h(ix + 1, iy) * fx * (1 - fy) + h(ix, iy + 1) * (1 - fx) * fy + h(ix + 1, iy + 1) * fx * fy
    def json(self): return {'origin': [self.ox, self.oy], 'square': self.sq, 'rows': self.rows}

def load_vehicles(path=None):
    with open(path or os.path.join(RECON, 's045_415', 'vehicles.csv'), encoding='ascii') as f:
        return {int(r['vehicle_id']): {'class': r['class'], 'kind': r['kind'], 'mounts': [int(v) for v in r['mounts'].split()],
                                       'weapons': [int(v) for v in r['weapons'].split()]} for r in csv.DictReader(f)}

def world_of(dump):
    """the `world` input from mis_tool.dump() of a stock mission"""
    out = []
    def walk(n, group, depth):
        for k in n.get('children', []):
            if k['class'] in WORLD:
                if depth != 1: raise ValueError('%s stands at depth %d: not in a group under the root' % (k['class'], depth))
                out.append({'group': group, 'object': {a: b for a, b in k.items() if a != 'size'}})
            walk(k, k.get('name'), depth + 1)
    walk(dump['objects'][0], None, 0)
    return out

def middle_of(dump):
    """the `middle` input: the middle of the box round the stock mission's drop points, markers, nav markers and triggers that stand
    outside `Volumes` and `world` with |x|, |y| < 13000 (jstools_bake.py's rule)"""
    pts = []
    def walk(n):
        for k in n.get('children', []):
            f = k.get('fields', {}); p = (f.get('SimMarker') or f.get('SimTrigger') or {}).get('position')
            if p: pts.append(p[:2])
            walk(k)
    walk({'children': [k for k in dump['objects'][0]['children'] if (k.get('name') or '').lower() not in ('volumes', 'world')]})
    pts = [p for p in pts if abs(p[0]) < 13000 and abs(p[1]) < 13000]
    return [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1)]

def grid_of(ted_vol):
    """(Grid, the name of the .ted.dtf INSIDE the volume: SimTerrain's tedFile must be that one, whatever the volume is called)"""
    import ted_tool
    t = ted_tool.dump(ted_vol, grid=True); inner = [m['name'] for m in t['members'] if (m.get('name') or '').lower().endswith('.ted.dtf')]
    by = {int(b['member'].rsplit('#', 1)[1][:-4]): b['heights'] for b in t['blocks']}; g = t['grid_file']; rows = []
    for j, ids in enumerate(g['blockMap']):                        # neighbours share an edge; the stored float32 as they are, not ted_tool.heights' CSV (4 decimals)
        some = [by[i] for i in ids]
        for y in range(len(some[0]) - (j < len(g['blockMap']) - 1)):
            rows.append([v for k, b in enumerate(some) for v in (b[y] if k == len(some) - 1 else b[y][:-1])])
    return Grid((-12288.0, -12288.0), float(g['square_m']), rows), inner[0] if inner else ''

def prefix_of(type, folder):
    f = os.path.basename(folder).lower()
    if f == 'multiplayer': return 'multiplayer\\' if type == 'campaign' else ''
    if f == 'human': return 'campaign\\Human\\'
    if f.startswith('cybrid'): return 'campaign\\Cybrid (Advanced)\\'
    raise ValueError('not a folder of the 59 stock grounds: %s' % folder)

def find(game, file):
    hits = [os.path.join(r, f) for r, _, fs in os.walk(game) for f in fs if f.lower() == file.lower()]
    if len(hits) != 1: raise ValueError('%d files %s under %s' % (len(hits), file, game))
    return hits[0]

def inputs_for(type, mission, game, ted=None):
    import mis_tool
    t = mission['terrain']; stock = OWN_WORLD[t['world']] if 'own' in t else t['map']
    mis = find(game, stock + '.mis'); dump = mis_tool.dump(mis, mis_tool.DEFAULT_CLASSES); world = world_of(dump)
    if 'own' in t:
        if not ted: raise ValueError('an own terrain needs --ted %s.ted.vol' % t['own'])
    else: ted = find(game, next(w['object']['fields']['SimVolume']['fileName'] for w in world if w['object']['name'] == 'tedVolume'))
    grid, inner = grid_of(ted)
    if 'own' in t and inner.lower() != (t['own'] + '.ted.dtf').lower():       # the draft writes MyLand.ted.dtf; stock ca2.mis and ca3.mis name the inner one
        print('warning: %s holds %s, but the format writes %s.ted.dtf: stock names the inner one (ca2.mis, ca3.mis), so the ground may not be found' % (os.path.basename(ted), inner, t['own']), file=sys.stderr)
    return {'type': type, 'world': world, 'ground': grid.json(), 'vehicles': {str(k): v for k, v in load_vehicles().items()},
            'nav_tags': NAV_TAGS, 'ted_prefix': '' if 'own' in t else prefix_of(type, os.path.dirname(mis)), 'middle': middle_of(dump)}

def from_inputs(mission, i):
    g = i['ground']
    return mission_to_spec(i['type'], mission, i['world'], Grid(g['origin'], g['square'], g['rows']),
                           {int(k): v for k, v in i['vehicles'].items()}, i['nav_tags'], i['ted_prefix'], i['middle'])

def main(a):
    opt = {}
    for k in ('--game', '--ted'):
        if k in a: i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    if len(a) != {'build': 4, 'spec': 5, 'inputs': 4}.get(a[0] if a else ''): print(__doc__); return 2
    p = json.load(open(a[1], encoding='ascii'))
    if p.get('format') != 'ss-project 1': raise SystemExit('format is not "ss-project 1"')
    ms = [m for m in p['missions'] if m['name'] == a[2]]
    if len(ms) != 1: raise SystemExit('%d missions named %s' % (len(ms), a[2]))
    try:
        if a[0] == 'spec':
            i = json.load(open(a[3])); out = a[4]
            if i['type'] != p['type']: raise ValueError('the inputs are for a %s' % i['type'])
        else:
            if '--game' not in opt: raise ValueError('--game DIR is needed')
            i = inputs_for(p['type'], ms[0], opt['--game'], opt.get('--ted')); out = a[3]
        s = i if a[0] == 'inputs' else from_inputs(ms[0], i)
    except (ValueError, KeyError) as e: raise SystemExit('refused: %s: %s' % (e.__class__.__name__, e))
    if out.lower().endswith('.mis') and a[0] != 'inputs':
        import mis_tool
        open(out, 'wb').write(mis_tool.build(s))
    else: json.dump(s, open(out, 'w'), indent=1)
    print('written', out); return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
