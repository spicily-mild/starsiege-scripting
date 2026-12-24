#!/usr/bin/env python3
"""Checker for Starsiege data definition scripts (dat*.cs): vehicles, weapons, projectiles,
components. Standard library only; uses cs_lint.py (next to this file) for parsing.

usage:
  dat_lint.py [--stock DIR | --facts FILE] [--no-defaults] [-q] file.cs|dir [...]
  dat_lint.py --dump-facts DIR > dat_stock.json

  --stock DIR    a folder of the stock data scripts to learn from (argument counts per command,
                 existing ids): the dat*.cs files of the game's scripts.vol, unpacked
  --facts FILE   the same knowledge as a JSON file made by --dump-facts, for use where the stock
                 scripts are not at hand
  Without either, a folder stock_data_retail (the dat*.cs files of the game's 1.004 scripts.vol) is used if
  one is found beside this file or one level up, in docs/ or in references/; else dat_stock.json
  beside this file (made by --dump-facts from those files). A mod's data files (new weapons,
  projectiles) are not stock: give them as files to check, not as --stock. --no-defaults turns the
  defaults off (then only the checks that need no stock knowledge run).

Every data command takes positional arguments, so the mistakes that matter are silent ones: a
dropped or extra value shifts every later column, an id that is used twice replaces the first
record, a default loadout names a part that does not exist. What it reports (W unless noted):
  E  the first syntax error (as cs_lint.py)
  -  a data command called with a number of arguments no stock file uses
  -  an id defined twice in the files given (weapons, projectiles, components, turrets, vehicles)
  -  weaponEnergy/weaponAmmo/armorInfoSpecial naming a projectile id that is defined nowhere;
     defaultWeapons / defaultMountables naming a weapon or component id that is defined nowhere
  -  in a vehicle file: a damage parent or newConfiguration name that is not a newComponent of
     the file; hard point or mount point ids used twice; more default weapons than hard points
     or more default mountables than mount points; hard point and mount point sizes outside
     S M L X; newConfiguration fractions of one internal part that do not add up to 1
  -  a tag (IDSTR_..., IDSFX_..., IDVEH_...) used that no stock string table (cs_tags.txt beside
     this file) and no file given defines
  N  (a note) a default component larger than its mount point: the game leaves out a component that
     does not fit, with no message [E, 1.004; not run]. 10 of the 477 default components of the stock
     files are so (nine ECMs, one Shield Amplifier), so it is not counted as a finding
When the stock data, their component sizes or the tag table are not at hand, the output says so first,
with the checks that were not made.
Not checked: whether a mount point's list of allowed types names the component's type (check that by
hand against the newMountPoint lines).
Exit status: 1 if any file has a syntax error, otherwise 0. Nothing here was checked by running
the game; the rules are the regularities of the stock files.
"""
import sys, os, json, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cs_lint

PROJECTILES = ('newbullet', 'newmissile', 'newenergy', 'newbeam', 'newmine', 'newbomb')        # id is argument 2
COMPONENTS = ('newengine', 'newreactor', 'newshield', 'newsensor', 'newcomputer', 'newecm', 'newthermal',
              'newcloak', 'newmodulator', 'newcapacitor', 'newamplifier', 'newbattery', 'newbooster',
              'newrepair', 'newmountable', 'newarmor')                                           # id is argument 1
VEHICLES = ('buildherc', 'buildtank', 'buildflyer', 'builddrone')
BASES = ('hercbase', 'tankbase', 'flyerbase', 'dronebase')
FAMILY = {'newweapon': ('weapon', 0), 'newturret': ('turret', 0)}
FAMILY.update({p: ('projectile', 1) for p in PROJECTILES})
FAMILY.update({c: ('component', 0) for c in COMPONENTS})
FAMILY.update({v: ('vehicle', 0) for v in VEHICLES})
# commands whose argument count legitimately varies: (minimum, rule text, test)
VARIADIC = {'newmountpoint': (4, 'id, size, damage parent, then at least one allowed type', lambda n: n >= 4),
            'defaultweapons': (1, 'one weapon id per hard point', lambda n: n >= 1),
            'defaultmountables': (1, 'one component id per mount point', lambda n: n >= 1),
            'newformation': (4, 'a name, then x, y, z for each slot', lambda n: n >= 4 and (n - 1) % 3 == 0)}
SIZES = {'s', 'm', 'l', 'x', 'xl'}          # stock writes S M L X only; XL is the community FlyerPack's (datFlyer_kn_bans.cs): accepted, as nothing shows the engine refuses it


SIZE_ORDER = 'smlx'


def lit(arg):
    """The text of a single-token argument (number, word or string), else None."""
    return arg[1] if arg else None


def as_int(arg):
    v = lit(arg)
    try: return int(v) if v is not None and arg[0] in ('int', 'flt') else None
    except ValueError: return None


def is_dat_command(name, known):
    return name in known or name in FAMILY or name in VARIADIC


def gather(paths):
    """Stock knowledge from data scripts: {'argc': {cmd: [counts]}, 'ids': {family: [ids]}, 'sizes': {component id: 'S'},
    'helpers': {function: [components it makes]}} (stock genericDrone() makes Body, LeftTread ...)."""
    argc, ids, helpers, sizes = {}, {}, {}, {}
    for p in cs_lint.cs_files(paths):
        if not os.path.basename(p).lower().startswith('dat'): continue
        fa = cs_lint.analyse(cs_lint.read(p))
        helpers_of(fa, helpers); sizes_of(fa, sizes)
        for c in fa['calls']:
            n = c['name'].lower()
            if c.get('method') or n in ('exec', 'echo') or c.get('fn'): continue     # helpers defined in datVehicle.cs call with %vars
            argc.setdefault(n, set()).add(c['argc'])
            if n in FAMILY:
                fam, pos = FAMILY[n]; a = c.get('args') or []
                v = as_int(a[pos]) if len(a) > pos else None
                if v is not None: ids.setdefault(fam, set()).add(v)
    return dict(argc={k: sorted(v) for k, v in sorted(argc.items())}, ids={k: sorted(v) for k, v in sorted(ids.items())},
                helpers={k: sorted(v) for k, v in sorted(helpers.items())}, sizes={str(k): v for k, v in sorted(sizes.items())})


def helpers_of(fa, helpers):
    """Add to helpers {function: set of component names}: the newComponent calls made inside each function of a file."""
    for c in fa['calls']:
        if c.get('fn') and c['name'].lower() == 'newcomponent' and c.get('args') and lit(c['args'][0]):
            helpers.setdefault(c['fn'].lower(), set()).add(lit(c['args'][0]).lower())


def sizes_of(fa, sizes):
    """Add to sizes {component id: 's', 'm', 'l' or 'x'}: the fifth value of the ...Info2 line that follows each component."""
    at = None
    for c in fa['calls']:
        n, a = c['name'].lower(), c.get('args') or []
        if n in COMPONENTS: at = as_int(a[0]) if a else None
        elif n.endswith('info2') and at is not None:
            v = (lit(a[4]) or '').lower() if len(a) > 4 else ''
            if v and v in SIZE_ORDER: sizes[at] = v
            at = None


def check_file(path, facts, stock, all_ids, msgs):
    calls = [c for c in facts['calls'] if not c.get('method')]
    known = stock.get('argc', {})
    for c in calls:                                            # argument counts
        n = c['name'].lower()
        if n in VARIADIC:
            if not VARIADIC[n][2](c['argc']):
                msgs.append((c['line'], 'W', "'%s' is called with %d argument(s); it takes %s" % (c['name'], c['argc'], VARIADIC[n][1])))
        elif n in known and c['argc'] not in known[n] and not c.get('fn'):
            want = ' or '.join(str(x) for x in known[n])
            msgs.append((c['line'], 'W', "'%s' is called with %d argument(s); every stock call has %s. A missing or extra value "
                                         "shifts every later column" % (c['name'], c['argc'], want)))
    for c in calls:                                            # references to ids
        n, a = c['name'].lower(), c.get('args') or []
        if n in PROJECTILES and len(a) > 1 and as_int(a[1]) is not None and not 1 <= as_int(a[1]) <= 63:
            msgs.append((c['line'], 'W', "%s: projectile id %d: use 1 to 63; the id is sent to the players in 6 bits [E, 1.004], and no "
                                         "data script in the collection goes beyond 63 [C]" % (c['name'], as_int(a[1]))))
        if n in ('buildherc', 'buildtank', 'buildflyer', 'builddrone') and a and as_int(a[0]) is not None and not 1 <= as_int(a[0]) <= 255:
            msgs.append((c['line'], 'W', "%s: vehicle id %d: use 1 to 255; a vehicle file keeps the id in one byte [E, 1.004; not run]"
                                         % (c['name'], as_int(a[0]))))
        refs = []
        if n in ('weaponenergy', 'weaponammo', 'armorinfospecial') and a: refs = [('projectile', a[0])]
        elif n == 'defaultweapons': refs = [('weapon', x) for x in a]
        elif n == 'defaultmountables': refs = [('component', x) for x in a]
        for fam, arg in refs if stock.get('ids') else ():   # with no stock id table (--no-defaults) nothing can be said
            v = as_int(arg)
            if v is None or v == 0: continue
            if v not in all_ids.get(fam, ()):
                msgs.append((c['line'], 'W', "%s names %s id %d, which is not defined in the stock data or in the files given" % (c['name'], fam, v)))
    bases = [c for c in calls if c['name'].lower() in BASES]
    if len(bases) != 1: return                                 # vehicle-structure checks need exactly one vehicle
    comps, hard, mount, room = {}, {}, {}, {}                  # room: mount point id -> its size
    for c in calls:
        n, a = c['name'].lower(), c.get('args') or []
        if n == 'newcomponent' and a and lit(a[0]): comps[lit(a[0]).lower()] = c['line']
        for h in stock.get('helpers', {}).get(n, ()): comps.setdefault(h, c['line'])     # a part a helper function makes
    def parent_ok(arg): return lit(arg) is None or lit(arg).lower() in comps or lit(arg).lower() == 'none'
    conf = {}
    n_def_w = n_def_m = None
    for c in calls:
        n, a = c['name'].lower(), c.get('args') or []
        if n in ('newhardpoint', 'newmountpoint') and len(a) >= 3:
            table, what, ppos = (hard, 'hard point', 3) if n == 'newhardpoint' else (mount, 'mount point', 2)
            i = as_int(a[0])
            if i is not None:
                if i in table: msgs.append((c['line'], 'W', "%s id %d is defined again here (first at line %d)" % (what, i, table[i])))
                else:
                    table[i] = c['line']
                    if table is mount: room[i] = (lit(a[1]) or '').lower()
            if lit(a[1]) and lit(a[1]).lower() not in SIZES:
                msgs.append((c['line'], 'W', "%s size '%s' is not one of S, M, L, X" % (what, lit(a[1]))))
            if len(a) > ppos and not parent_ok(a[ppos]):
                msgs.append((c['line'], 'W', "%s damage parent '%s' is not a newComponent of this file" % (what, lit(a[ppos]))))
        elif n == 'newcomponent' and len(a) >= 3 and not parent_ok(a[2]):
            msgs.append((c['line'], 'W', "component '%s' has parent '%s', which is not a newComponent of this file" % (lit(a[0]), lit(a[2]))))
        elif n == 'newconfiguration' and len(a) == 3:
            for arg, role in ((a[0], 'containee'), (a[1], 'container')):
                if lit(arg) and lit(arg).lower() not in comps:
                    msgs.append((c['line'], 'W', "newConfiguration %s '%s' is not a newComponent of this file" % (role, lit(arg))))
            try:
                if lit(a[0]) and lit(a[2]) is not None: conf.setdefault(lit(a[0]).lower(), [lit(a[0]), 0.0, c['line']])[1] += float(lit(a[2]))
            except ValueError: pass
        elif n == 'defaultweapons': n_def_w = (c['argc'], c['line'])
        elif n == 'defaultmountables': n_def_m = (c['argc'], c['line'])
    for c in calls:                                            # one component per mount point, in the order of the points' ids
        if c['name'].lower() != 'defaultmountables': continue
        for i, x in zip(sorted(room), c.get('args') or []):
            v = as_int(x); size = stock.get('sizes', {}).get(v)
            if size and room[i] in tuple(SIZE_ORDER) and SIZE_ORDER.index(size) > SIZE_ORDER.index(room[i]):
                msgs.append((c['line'], 'N', "defaultMountables gives component %d, size %s, to mount point %d, size %s: the game leaves out a component "
                                             "that does not fit, with no message [E, 1.004; not run]. The stock files do so 10 times in 477, nine of "
                                             "them with an ECM [S]; give the point a larger size or a smaller component" % (v, size.upper(), i, room[i].upper())))
    if len(mount) > 12:
        msgs.append((max(mount.values()), 'W', "%d mount points: the game has room for 12 in one vehicle [E, 1.004; not run]; the most in a "
                                               "stock file is 8 [S]" % len(mount)))
    for name, total, line in conf.values():
        if abs(total - 1.0) > 0.011:
            msgs.append((line, 'W', "newConfiguration fractions for '%s' add up to %.3f, not 1" % (name, total)))
    if n_def_w and hard and n_def_w[0] > len(hard):
        msgs.append((n_def_w[1], 'W', "defaultWeapons lists %d weapon(s) but the vehicle has %d hard point(s)" % (n_def_w[0], len(hard))))
    if n_def_m and mount and n_def_m[0] > len(mount):
        msgs.append((n_def_m[1], 'W', "defaultMountables lists %d component(s) but the vehicle has %d mount point(s)" % (n_def_m[0], len(mount))))


def main(argv):
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(errors='backslashreplace')
        except Exception: pass
    ap = argparse.ArgumentParser(prog='dat_lint.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--stock', metavar='DIR'); ap.add_argument('--facts', metavar='FILE')
    ap.add_argument('--dump-facts', metavar='DIR'); ap.add_argument('--no-defaults', action='store_true')
    ap.add_argument('-q', '--quiet', action='store_true'); ap.add_argument('files', nargs='*')
    opt = ap.parse_args(argv)
    if opt.dump_facts:
        json.dump(gather([opt.dump_facts]), sys.stdout, indent=0, separators=(',', ':')); return 0
    if not opt.files: ap.print_usage(); return 2
    missing = [p for p in opt.files + [x for x in (opt.stock, opt.facts) if x] if not os.path.exists(p)]
    if missing: print('dat_lint.py: no such file or folder: ' + ', '.join(missing), file=sys.stderr); return 2
    stock = {}
    if opt.stock: stock = gather([opt.stock])
    elif opt.facts:
        with open(opt.facts) as fh: stock = json.load(fh)
    elif not opt.no_defaults:
        d = cs_lint.find_default(['stock_data_retail', os.path.join('..', 'game_scripts', 'stock1004')], want_dir=True)   # the scripts.vol dat*.cs files
        f = cs_lint.find_default(['dat_stock.json'])
        if d: stock = gather([d])
        elif f:
            with open(f) as fh: stock = json.load(fh)
    tags = None
    if not opt.no_defaults:
        t = cs_lint.find_default(['tags.csv', 'cs_tags.txt'])
        if t: tags = {r['tag'].lower() for r in cs_lint.load_names(t, 'tag')[0] if r['tag']}

    if not stock:
        print("dat_lint.py: NO STOCK DATA AT HAND: argument counts, missing weapon, projectile and component ids and component sizes are NOT checked. "
              "Put dat_stock.json beside dat_lint.py, or name the game's unpacked dat*.cs files with --stock DIR",
              file=sys.stderr if opt.quiet else sys.stdout)
    elif not stock.get('sizes'):
        print("dat_lint.py: the stock data at hand hold no component sizes: whether a stock component is larger than its mount point is NOT checked. "
              "Use the dat_stock.json that comes with this version, or --stock DIR", file=sys.stderr if opt.quiet else sys.stdout)
    if not tags and not opt.no_defaults:
        print("dat_lint.py: NO TAG TABLE AT HAND: tags (IDSTR_..., IDVEH_...) that nothing defines are NOT reported. Put cs_tags.txt beside dat_lint.py",
              file=sys.stderr if opt.quiet else sys.stdout)

    results = {p: cs_lint.analyse(cs_lint.read(p)) for p in cs_lint.cs_files(opt.files)}
    all_ids = {k: set(v) for k, v in stock.get('ids', {}).items()}
    helpers = {k: set(v) for k, v in stock.get('helpers', {}).items()}
    sizes = {int(k): v for k, v in stock.get('sizes', {}).items()}
    for fa in results.values(): helpers_of(fa, helpers); sizes_of(fa, sizes)
    known_stock = bool(stock); stock = dict(stock, helpers=helpers, sizes=sizes)
    defined = {}                                               # (family, id) -> first (file, line)
    out = {p: [] for p in results}
    for p, fa in results.items():
        if tags is not None: tags.update(t.lower() for t, _ in fa['tags'])
        for c in fa['calls']:
            n = c['name'].lower()
            if n not in FAMILY or c.get('method') or c.get('fn'): continue
            fam, pos = FAMILY[n]; a = c.get('args') or []
            v = as_int(a[pos]) if len(a) > pos else None
            if v is None: continue
            all_ids.setdefault(fam, set()).add(v)
            if (fam, v) in defined:
                fp, fl = defined[(fam, v)]
                where = 'line %d' % fl if fp == p else '%s line %d' % (os.path.basename(fp), fl)
                out[p].append((c['line'], 'W', "%s id %d is defined again here (first at %s); the later record replaces or collides "
                                               "with the earlier one" % (fam, v, where)))
            else:
                defined[(fam, v)] = (p, c['line'])
    bad = notes = 0
    for p, fa in results.items():
        msgs = out[p]
        if fa['error']: msgs.append((fa['error'][0], 'E', 'syntax error: %s  (the engine drops this statement and everything after it in the file)' % fa['error'][1]))
        for line, m in fa['warn']:
            if 'do not parse' in m or "'/*'" in m: msgs.append((line, 'W', m))
        check_file(p, fa, stock, all_ids, msgs)
        if tags is not None:
            seen = set()
            for tg, line in fa['taguses']:
                if tg.lower() not in tags and tg.lower() not in seen:
                    seen.add(tg.lower()); msgs.append((line, 'W', "tag %s is not defined in the stock string tables or in the files given" % tg))
        bad += any(sev != 'N' for _, sev, _ in msgs); notes += sum(sev == 'N' for _, sev, _ in set(msgs))
        for line, sev, m in sorted(set(msgs)): print('%s:%d: %s %s' % (p, line, sev, m))
    if not opt.quiet:
        note = '; %d note(s)' % notes if notes else ''
        if not known_stock: note += '  (no stock knowledge found: argument-count and id-reference checks were skipped)'
        print('%d file(s) checked, %d with findings%s' % (len(results), bad, note))
    return 1 if any(fa['error'] for fa in results.values()) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
