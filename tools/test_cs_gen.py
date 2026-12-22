#!/usr/bin/env python3
"""Tests for cs_gen.py (standard library only):  python3 -I test_cs_gen.py

The test vectors (the folder cs_gen_vectors beside cs_gen.py in the release; ../examples/cs_gen in the source
tree) are the gate a JavaScript port of build() must pass byte for byte; these tests check that the Python oracle still gives them, that each refusal is given for its reason, that every refusal and
warning the code can give is given by some vector, that every script it writes passes cs_lint.py, and that the bytes
are stable (same spec, same bytes; LF or CR LF; one line end at the end).

They need cs_gen.py and the vectors folder (with its facts.json) only. Some tests need more and are skipped, saying so,
where it is not there: cs_lint.py beside cs_gen.py (the lint tests), the stock scripts, community libraries and tool
tables facts.json is made from (writing the vectors again, and what was typed from those scripts), and the manual
docs/CS_GEN.md (what it quotes).
"""
import os, sys, io, re, ast, json, copy, shutil, tempfile, unittest, subprocess
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cs_gen

ROOT = os.path.dirname(HERE)
VEC = cs_gen.vectors_dir()
FACTS = cs_gen.load_facts(os.path.join(VEC, 'facts.json'))      # the shipped facts: no tables needed
TABLES = cs_gen.tables_present()
LINT = cs_gen.default_lint()
MANUAL = os.path.join(ROOT, 'docs', 'CS_GEN.md')
A = 'test'
BASE_SERVER = {'kind': 'server_config', 'author': A, 'hostname': 'Test', 'missions': ['DM_Avalanche']}
BASE_MAP = {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Test_Map'}


def spec_with(base, **kw):
    s = copy.deepcopy(base)
    for k, v in kw.items():
        if v is None:
            s.pop(k, None)
        else:
            s[k] = v
    return s


def errors(spec):
    return cs_gen.check(spec, FACTS)['errors']


def warnings(spec):
    return cs_gen.check(spec, FACTS)['warnings']


def texts(spec):
    """The text of each file the spec makes: one, or those of build_files()."""
    if spec['kind'] == 'campaign_folder':
        return [text for path, text in cs_gen.build_files(spec, FACTS)]
    return [cs_gen.build(spec, FACTS)]


def vector_files(folder):
    """The files below folder, as vectors.csv names them (with /)."""
    return sorted(os.path.relpath(os.path.join(d, f), folder).replace(os.sep, '/')
                  for d, _, names in os.walk(folder) for f in names)


class Vectors(unittest.TestCase):
    def test_vectors_rebuild_byte_equal(self):
        out = io.StringIO()
        fails = cs_gen.run_check(VEC, out, lint='beside' if LINT else None)
        self.assertEqual(fails, 0, out.getvalue())

    def test_check_runs_without_the_tables(self):
        """Where the tables are not at hand (the archive, a release), facts.json is checked by its sha256 only."""
        out = io.StringIO()
        fails = cs_gen.run_check(VEC, out, lint=None, root=os.path.join(tempfile.gettempdir(), 'no-such-folder-cs-gen'))
        self.assertEqual(fails, 0, out.getvalue())
        self.assertIn('checked by its sha256 in vectors.csv', out.getvalue())
        self.assertIn('NOT linted', out.getvalue())
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(VEC, d, dirs_exist_ok=True)
            p = os.path.join(d, 'facts.json')
            with open(p, 'rb') as f:
                data = f.read()
            with open(p, 'wb') as f:
                f.write(data.replace(b'"Gnash"', b'"Gnosh"'))
            self.assertGreater(cs_gen.run_check(d, io.StringIO(), lint=None, root=d), 0)

    def test_missing_lint_fails_unless_asked(self):
        with mock.patch.object(cs_gen, 'default_lint', lambda: None):
            out = io.StringIO()
            self.assertGreater(cs_gen.run_check(VEC, out, lint='beside'), 0)
            self.assertIn('--no-lint', out.getvalue())

    def test_every_vector_listed_and_written(self):
        with open(os.path.join(VEC, 'vectors.csv'), encoding='ascii') as f:
            listed = set(l.split(',', 1)[0] for l in f.read().splitlines()[1:])
        on_disk = set(vector_files(VEC)) - {'vectors.csv'}
        self.assertEqual(listed, on_disk)
        for name, spec, note in cs_gen.VECTORS:
            self.assertIn(name + '.json', listed)

    @unittest.skipUnless(TABLES, 'the stock scripts and tool tables facts.json is made from are not here')
    def test_vectors_written_again_are_identical(self):
        with tempfile.TemporaryDirectory() as d:
            cs_gen.write_vectors(d)
            self.assertEqual(vector_files(d), vector_files(VEC))
            for f in vector_files(VEC):
                with open(os.path.join(VEC, f), 'rb') as a, open(os.path.join(d, f), 'rb') as b:
                    self.assertEqual(a.read(), b.read(), f)

    def test_check_catches_a_changed_byte(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(VEC, d, dirs_exist_ok=True)
            p = os.path.join(d, 's01_minimal.cs')
            with open(p, 'rb') as f:
                data = f.read()
            with open(p, 'wb') as f:
                f.write(data.replace(b'16;', b'15;'))
            self.assertGreater(cs_gen.run_check(d, io.StringIO(), lint=None), 0)

    def test_the_vectors_cover_every_key(self):
        """Every key is in a vector that builds, so each written form is byte-gated."""
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and not cs_gen.check(spec, FACTS)['errors']:
                for k, v in spec.items():
                    used.add(k)
                    if isinstance(v, dict):
                        used.update(k + '.' + kk for kk in v)
        want = set(cs_gen.COMMON_KEYS) | set(cs_gen.SERVER_KEYS) | set(cs_gen.MAP_KEYS)
        want |= {'pads.' + k for k in cs_gen.PAD_KEYS} | {'ctf.' + k for k in cs_gen.CTF_KEYS}
        for k in ('vehicles', 'weapons', 'components'):
            want |= {k + '.' + kk for kk in cs_gen.ITEM_KEYS}
        self.assertEqual(want - used, set())

    def test_the_vectors_give_every_refusal_and_warning(self):
        """Every c.err(...) and c.warn(...) of the core is reached by some vector, so the bytes of every message are
        gated for a port."""
        with open(cs_gen.__file__, encoding='utf-8') as f:
            tree = ast.parse(f.read())
        sites = []
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ('err', 'warn')
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == 'c'):
                sites.append((node.lineno, node.end_lineno, node.func.attr))
        self.assertGreater(len(sites), 50)
        hit = []
        real_err, real_warn = cs_gen.Checker.err, cs_gen.Checker.warn

        def rec(real):
            def f(self, key, text):
                hit.append(sys._getframe(1).f_lineno)
                return real(self, key, text)
            return f
        with mock.patch.object(cs_gen.Checker, 'err', rec(real_err)), mock.patch.object(cs_gen.Checker, 'warn', rec(real_warn)):
            for name, spec, note in cs_gen.VECTORS:
                cs_gen.check(spec, FACTS)
        missed = [s for s in sites if not any(s[0] <= h <= s[1] for h in hit)]
        self.assertEqual(missed, [], 'c.err / c.warn at these lines of cs_gen.py is given by no vector')

class Refusals(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base_specs_build(self):
        self.assertEqual(errors(BASE_SERVER), [])
        self.assertEqual(errors(BASE_MAP), [])

    def test_not_an_object(self):
        self.assertRefused([], 'spec', 'JSON object')

    def test_kind(self):
        self.assertRefused({'author': A}, 'kind', 'required')
        self.assertRefused({'kind': 'Server_Config', 'author': A}, 'kind', 'the case matters')
        self.assertRefused({'kind': 'mission', 'author': A}, 'kind', 'is not one of')

    def test_unknown_key_and_other_kinds_key(self):
        self.assertRefused(spec_with(BASE_SERVER, Hostname='X'), 'Hostname', 'not a key')
        self.assertRefused(spec_with(BASE_SERVER, music=['Gnash', 'SS1']), 'music', 'not a key')
        self.assertRefused(spec_with(BASE_MAP, hostname='X'), 'hostname', 'not a key')

    def test_author(self):
        self.assertRefused(spec_with(BASE_MAP, author=None), 'author', 'required')
        self.assertRefused(spec_with(BASE_MAP, author=''), 'author', 'empty')
        self.assertRefused(spec_with(BASE_MAP, author='a\tb'), 'author', 'plain text')
        self.assertRefused(spec_with(BASE_MAP, author='caf\u00e9'), 'author', 'plain text')

    def test_exe_and_line_end(self):
        self.assertRefused(spec_with(BASE_MAP, exe=1004), 'exe', 'one of')
        self.assertRefused(spec_with(BASE_MAP, exe='1003'), 'exe', 'is not one of')
        self.assertRefused(spec_with(BASE_MAP, line_end='CRLF'), 'line_end', 'the case matters')

    def test_hostname(self):
        self.assertRefused(spec_with(BASE_SERVER, hostname='x' * 22), 'hostname', 'less than 22')
        self.assertEqual(errors(spec_with(BASE_SERVER, hostname='x' * 21)), [])
        self.assertRefused(spec_with(BASE_SERVER, hostname=''), 'hostname', 'empty')
        self.assertRefused(spec_with(BASE_SERVER, hostname=None), 'hostname', 'required')
        self.assertRefused(spec_with(BASE_SERVER, hostname='a"b'), 'hostname', 'must not hold')
        self.assertRefused(spec_with(BASE_SERVER, password='a\\b'), 'password', 'must not hold')

    def test_numbers(self):
        self.assertRefused(spec_with(BASE_SERVER, max_players=0), 'max_players', '1 to 999999')
        self.assertRefused(spec_with(BASE_SERVER, max_players=1000000), 'max_players', '1 to 999999')
        # more than 16: built, with a warning (stock: "16 is highest recommended"; community configs set 17, 20, 64)
        self.assertEqual(errors(spec_with(BASE_SERVER, max_players=64)), [])
        self.assertTrue(any(w.startswith('max_players:') for w in warnings(spec_with(BASE_SERVER, max_players=17))))
        self.assertEqual(warnings(spec_with(BASE_SERVER, max_players=16)), [])
        # 0 = no time limit (stock Server_WAR.cs)
        self.assertEqual(errors(spec_with(BASE_SERVER, time_limit=0)), [])
        self.assertRefused(spec_with(BASE_SERVER, time_limit=1441), 'time_limit', '0 to 1440')
        self.assertRefused(spec_with(BASE_SERVER, time_limit=-1), 'time_limit', '0 to 1440')
        self.assertRefused(spec_with(BASE_SERVER, tech_level_limit=129), 'tech_level_limit', '0 to 128')
        self.assertRefused(spec_with(BASE_SERVER, frag_limit=1000000), 'frag_limit', '0 to 999999')
        self.assertRefused(spec_with(BASE_SERVER, frag_limit=2.5), 'frag_limit', 'whole number')
        self.assertRefused(spec_with(BASE_SERVER, frag_limit=True), 'frag_limit', 'whole number')
        self.assertRefused(spec_with(BASE_SERVER, frag_limit='5'), 'frag_limit', 'whole number')
        self.assertRefused(spec_with(BASE_SERVER, frag_limit=float('nan')), 'frag_limit', 'whole number')
        self.assertRefused(spec_with(BASE_SERVER, mass_limit=-1), 'mass_limit', '0 to')
        self.assertEqual(errors(spec_with(BASE_SERVER, frag_limit=5.0)), [])

    def test_bools(self):
        for k in ('team_play', 'drop_in_progress', 'allow_mixed_tech', 'factory_veh_only', 'private', 'custom_maps_ok'):
            self.assertRefused(spec_with(BASE_SERVER, **{k: 1}), k, 'true or false')
        self.assertRefused(spec_with(BASE_MAP, mission_log='yes'), 'mission_log', 'true or false')

    def test_missions(self):
        self.assertRefused(spec_with(BASE_SERVER, missions=None), 'missions', 'required')
        self.assertRefused(spec_with(BASE_SERVER, missions=[]), 'missions', 'at least one')
        self.assertRefused(spec_with(BASE_SERVER, missions='DM_Lunacy'), 'missions', 'list')
        self.assertRefused(spec_with(BASE_SERVER, missions=['DM_Nowhere']), 'missions item 1', 'not a stock map')
        self.assertRefused(spec_with(BASE_SERVER, missions=['CTF_Circular_Logic']), 'missions item 1', 'team map')
        self.assertRefused(spec_with(BASE_SERVER, missions=['a"b']), 'missions item 1', 'without')
        self.assertRefused(spec_with(BASE_SERVER, missions=['DM_Lunacy', 3]), 'missions item 2', 'map name')
        ok = cs_gen.check(spec_with(BASE_SERVER, missions=['DM_Nowhere'], custom_maps_ok=True), FACTS)
        self.assertEqual(ok['errors'], [])
        self.assertTrue(any('not a stock map' in w for w in ok['warnings']))
        self.assertEqual(errors(spec_with(BASE_SERVER, missions=['dm_lunacy'])), [])   # a file name: case is free
        for bad in ('DM_Lunacy.mis', 'DM_Lunacy.CS', 'multiplayer/DM_Lunacy'):
            self.assertRefused(spec_with(BASE_SERVER, missions=[bad]), 'missions item 1', 'no .mis or .cs')
            self.assertRefused(spec_with(BASE_SERVER, missions=[bad], custom_maps_ok=True), 'missions item 1', 'no folder')

    def test_start_stage(self):
        self.assertRefused(spec_with(BASE_SERVER, start_stage=1), 'start_stage', '0 to 0')
        self.assertEqual(errors(spec_with(BASE_SERVER, missions=['DM_Lunacy', 'DM_Impact'], start_stage=1)), [])

    def test_teams_on_a_server(self):
        self.assertRefused(spec_with(BASE_SERVER, team_play=True), 'teams', 'required')
        self.assertRefused(spec_with(BASE_SERVER, teams=['red', 'blue']), 'teams', 'only with')
        self.assertRefused(spec_with(BASE_SERVER, team_play=True, teams=['red']), 'teams', 'at least 2')
        self.assertRefused(spec_with(BASE_SERVER, team_play=True, teams=['red', 'Blue']), 'teams', 'the case matters')
        self.assertRefused(spec_with(BASE_SERVER, team_play=True, teams=['red', 'red']), 'teams', 'twice')
        self.assertRefused(spec_with(BASE_SERVER, team_play=True, teams=['red', 'green']), 'teams', 'not one of')

    def test_null_is_not_false(self):
        """A refused team_play is neither true nor false: teams are checked as given, no team-map refusal follows."""
        errs = errors(spec_with(BASE_SERVER, team_play='yes', teams=['red', 'blue'], missions=['CTF_Winter_Wasteland']))
        self.assertEqual(errs, ['team_play: must be true or false'])

    def test_stock_team_map_colours(self):
        tp = spec_with(BASE_SERVER, team_play=True, teams=['red', 'yellow'], missions=['CTF_Balance_of_Power'])
        self.assertEqual(errors(tp), [])
        w = warnings(tp)
        self.assertTrue(any(x.startswith('missions item 1: CTF_Balance_of_Power.cs allows only the teams blue, purple')
                            for x in w), w)
        self.assertEqual(warnings(spec_with(tp, teams=['blue', 'purple'])), [])
        self.assertEqual(warnings(spec_with(tp, teams=['red', 'blue', 'purple'])), [])
        self.assertTrue(warnings(spec_with(tp, teams=['red', 'blue', 'yellow'])))
        self.assertEqual(warnings(spec_with(tp, missions=['WAR_Martian_Standoff'])), [])
        self.assertTrue(warnings(spec_with(tp, missions=['Starsiege_football'])))
        # a deathmatch map on a team server is not compared (stock Server_TDM.cs runs DM_City_on_the_Edge with 4 teams)
        self.assertEqual(warnings(spec_with(tp, teams=['yellow', 'purple'], missions=['DM_City_on_the_Edge'])), [])
        self.assertEqual(FACTS['stock_maps']['CTF_Balance_of_Power']['allow_teams'],
                         {'red': False, 'blue': True, 'yellow': False, 'purple': True})
        self.assertEqual(FACTS['stock_maps']['DM_Impact']['allow_teams'], {})

    def test_team_damage(self):
        self.assertRefused(spec_with(BASE_SERVER, exe='1000', team_damage=True), 'team_damage', '1.003')
        self.assertEqual(errors(spec_with(BASE_SERVER, exe='1004', team_damage=True)), [])
        self.assertRefused(spec_with(BASE_SERVER, team_damage='off'), 'team_damage', 'true or false')

    def test_items(self):
        self.assertRefused(spec_with(BASE_SERVER, vehicles={'on': [999]}), 'vehicles.on', 'not an id')
        self.assertRefused(spec_with(BASE_SERVER, weapons={'off': [9999]}), 'weapons.off', 'not an id')
        self.assertRefused(spec_with(BASE_SERVER, components={'on': [99]}), 'components.on', 'not an id')
        self.assertRefused(spec_with(BASE_SERVER, vehicles={'on': [30], 'off': [30]}), 'vehicles.off', 'already named')
        # a message never repeats the number the spec gave (JavaScript prints 1e21 as "1e+21")
        for e in errors(spec_with(BASE_SERVER, vehicles={'on': [1e21, 12345678901234567890, 999]})):
            self.assertNotIn('1000000', e)
            self.assertNotIn('123456789', e)
            self.assertNotIn('999', e)
        self.assertRefused(spec_with(BASE_SERVER, vehicles={'all': 'default'}), 'vehicles.all', 'set_allowed_items')
        self.assertRefused(spec_with(BASE_SERVER, weapons={'all': 'default'}), 'weapons.all', 'true or false')
        self.assertRefused(spec_with(BASE_SERVER, vehicles={'All': True}), 'vehicles.All', 'not a key')
        self.assertRefused(spec_with(BASE_SERVER, vehicles=[30]), 'vehicles', 'object')
        self.assertRefused(spec_with(BASE_SERVER, vehicles={'on': 30}), 'vehicles.on', 'list')
        self.assertRefused(spec_with(BASE_SERVER, items_form='Top_Level'), 'items_form', 'the case matters')
        self.assertEqual(errors(spec_with(BASE_SERVER, items_form='set_allowed_items', vehicles={'all': 'default'})), [])
        # retail 1.000: allowVehicle(all, FALSE), and "default" (1.000 ships no defaultVehicles.cs; 1.004's opens with allowVehicle( all, false)), warn
        self.assertTrue(warnings(spec_with(BASE_SERVER, exe='1000', vehicles={'all': False})))
        self.assertTrue(warnings(spec_with(BASE_SERVER, exe='1000', items_form='set_allowed_items', vehicles={'all': 'default'})))
        self.assertEqual(warnings(spec_with(BASE_SERVER, exe='1004', items_form='set_allowed_items', vehicles={'all': 'default'})), [])

    def test_map_name(self):
        self.assertRefused(spec_with(BASE_MAP, mission_name=None), 'mission_name', 'required')
        self.assertRefused(spec_with(BASE_MAP, mission_name='DM_Lunacy'), 'mission_name', 'stock map')
        self.assertRefused(spec_with(BASE_MAP, mission_name='CTF_X'), 'mission_name', 'map DM_...')
        self.assertRefused(spec_with(BASE_MAP, game_type='ctf', mission_name='DM_X'), 'mission_name', 'CTF_')
        self.assertRefused(spec_with(BASE_MAP, game_type='tdm', mission_name='CTF_X'), 'mission_name', 'TDM_')
        self.assertRefused(spec_with(BASE_MAP, mission_name='DM_A-B'), 'mission_name', 'letters, digits')
        self.assertEqual(errors(spec_with(BASE_MAP, game_type='tdm', mission_name='TDM_X')), [])
        self.assertEqual(errors(spec_with(BASE_MAP, game_type='tdm', mission_name='DM_X')), [])

    def test_map_options(self):
        self.assertRefused(spec_with(BASE_MAP, game_type=None), 'game_type', 'required')
        self.assertRefused(spec_with(BASE_MAP, game_type='DM'), 'game_type', 'the case matters')
        self.assertRefused(spec_with(BASE_MAP, teams=[]), 'teams', 'at least 1')
        self.assertRefused(spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X', teams=['blue']), 'teams', 'at least 2')
        # disable_teams in every game type (stock DM_City_on_the_Edge.cs, WAR_Martian_Standoff.cs)
        self.assertEqual(errors(spec_with(BASE_MAP, disable_teams=['red'])), [])
        self.assertEqual(errors(spec_with(BASE_MAP, game_type='tdm', mission_name='TDM_X', disable_teams=[])), [])
        self.assertRefused(spec_with(BASE_MAP, disable_teams=['red', 'red']), 'disable_teams', 'twice')
        # one track or more (Dynamix's scripts name 1 to 4, the community's 1 to 7)
        self.assertEqual(errors(spec_with(BASE_MAP, music=['Gnash'])), [])
        self.assertEqual(errors(spec_with(BASE_MAP, music=['Gnash'] * 7)), [])
        self.assertRefused(spec_with(BASE_MAP, music=[]), 'music', 'at least one')
        self.assertRefused(spec_with(BASE_MAP, music='Gnash'), 'music', 'at least one')
        # any case, as the stock maps write them ("Cloudburst" for CloudBurst, ss4 for SS4); a name 1.004 does not register is refused
        self.assertEqual(errors(spec_with(BASE_MAP, music=['Gnash', 'gnash', 'Cloudburst', 'ss4'])), [])
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_MAP, music=['Impact'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_MAP, music=['Impact']))), warnings(spec_with(BASE_MAP, music=['Impact'])))
        self.assertRefused(spec_with(BASE_MAP, planet_sound='earth'), 'planet_sound', 'not one of')
        self.assertRefused(spec_with(BASE_MAP, weather_sound='Wind'), 'weather_sound', 'the case matters')
        self.assertRefused(spec_with(BASE_MAP, mission_log=True), 'mission_log', 'only with "music"')

    def test_pads_and_ctf(self):
        pads = {'heal_rate': 100, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 90}
        self.assertEqual(errors(spec_with(BASE_MAP, pads=pads)), [])
        self.assertRefused(spec_with(BASE_MAP, pads={k: v for k, v in pads.items() if k != 'ammo_rate'}),
                           'pads.ammo_rate', 'required')
        self.assertRefused(spec_with(BASE_MAP, pads=dict(pads, heal_rate=-1)), 'pads.heal_rate', 'whole number')
        self.assertRefused(spec_with(BASE_MAP, pads=dict(pads, other=1)), 'pads.other', 'not a key')
        self.assertRefused(spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X', pads=pads), 'pads', 'only for dm and tdm')
        self.assertRefused(spec_with(BASE_MAP, ctf={'flag_time': 10}), 'ctf', 'only for')
        c = spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X')
        self.assertRefused(spec_with(c, ctf={'max_flag_count': 0}), 'ctf.max_flag_count', '1 to')
        self.assertRefused(spec_with(c, ctf={'flag_time': 0}), 'ctf.flag_time', '1 to')
        self.assertRefused(spec_with(c, ctf={'kill_points': -1}), 'ctf.kill_points', '0 to')
        self.assertRefused(spec_with(c, ctf={'flagtime': 1}), 'ctf.flagtime', 'not a key')
        self.assertRefused(spec_with(c, ctf=[]), 'ctf', 'object')

    def test_menu_modes_refused_outside_their_game_type(self):
        tdm = spec_with(BASE_MAP, game_type='tdm', mission_name='TDM_X')
        ctf = spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X')
        self.assertRefused(spec_with(BASE_MAP, allow_deathmatch=True), 'allow_deathmatch', 'only for "game_type": "tdm"')
        self.assertRefused(spec_with(BASE_MAP, allow_deathmatch=False), 'allow_deathmatch', 'only for')
        self.assertRefused(spec_with(ctf, allow_deathmatch=True), 'allow_deathmatch', 'only for')
        self.assertRefused(spec_with(tdm, allow_team_play=False), 'allow_team_play', 'only for "game_type": "dm"')
        self.assertRefused(spec_with(ctf, allow_team_play=True), 'allow_team_play', 'only for')
        self.assertRefused(spec_with(tdm, allow_deathmatch='yes'), 'allow_deathmatch', 'true or false')
        self.assertRefused(spec_with(BASE_MAP, allow_team_play=0), 'allow_team_play', 'true or false')
        # a refused game type is neither dm nor tdm: the value is only checked as true or false
        self.assertEqual(errors(spec_with(BASE_MAP, game_type='DM', allow_deathmatch=True)),
                         errors(spec_with(BASE_MAP, game_type='DM')))
        self.assertIn('allow_team_play: must be true or false',
                      errors(spec_with(BASE_MAP, game_type='DM', allow_team_play='no')))

class Output(unittest.TestCase):
    def test_head(self):
        text = cs_gen.build(BASE_MAP, FACTS)
        lines = text.split('\n')
        self.assertEqual(lines[:4], ['// Author: test', '// Made with cs_gen.py %s (Starsiege scripting tools)' % cs_gen.VERSION,
                                     '// Untested until loaded in the game.', '// Free to use and share; not to be sold.'])

    def test_same_spec_same_bytes(self):
        for name, spec, note in cs_gen.VECTORS:
            if not cs_gen.check(spec, FACTS)['errors']:
                self.assertEqual(texts(spec), texts(copy.deepcopy(spec)))
                # key order of the spec does not matter
                rev = dict(reversed(list(spec.items())))
                self.assertEqual(texts(spec), texts(rev))

    def test_line_ends(self):
        lf = cs_gen.build(BASE_SERVER, FACTS)
        crlf = cs_gen.build(spec_with(BASE_SERVER, line_end='crlf'), FACTS)
        self.assertNotIn('\r', lf)
        self.assertEqual(crlf, lf.replace('\n', '\r\n'))
        for t, eol in ((lf, '\n'), (crlf, '\r\n')):
            self.assertTrue(t.endswith(eol))
            self.assertFalse(t.endswith(eol + eol))
        self.assertEqual(crlf.count('\n'), crlf.count('\r\n'))

    def test_plain_ascii(self):
        for name, spec, note in cs_gen.VECTORS:
            if not cs_gen.check(spec, FACTS)['errors']:
                t = ''.join(texts(spec))
                # the War Timeline has the tabs of Dynamix's encyclopedia.cs, a mission's texts in pieces those of
                # Post-Prometheus's aa6.cs; no other kind writes one
                ok = '\r\n\t' if spec['kind'] in ('campaign_timeline', 'campaign_mission', 'campaign_folder') else '\r\n'
                self.assertTrue(all(c in ok or 32 <= ord(c) <= 126 for c in t), name)

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean(self):
        """Every built vector passes cs_lint.py (the check also runs it; here a few specs that are not vectors)."""
        specs = [spec_with(BASE_SERVER, team_play=True, teams=['red', 'blue', 'yellow', 'purple'], private=True, exe='1000'),
                 spec_with(BASE_MAP, game_type='tdm', mission_name='DM_Tdm_Test', music=['SS1', 'SS3'], mission_log=True,
                           planet_sound='venus', weather_sound='storm'),
                 spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_Test', teams=['red', 'yellow'], planet_sound='desert')]
        with tempfile.TemporaryDirectory() as d:
            for i, s in enumerate(specs):
                p = os.path.join(d, 'x%d.cs' % i)
                with open(p, 'wb') as f:
                    f.write(cs_gen.build(s, FACTS).encode('ascii'))
                err, msgs = cs_gen.lint_file(p, s.get('exe', '1004'))
                self.assertIsNone(err)
                self.assertEqual(msgs, [], p)

    def test_forms(self):
        t = cs_gen.build(spec_with(BASE_SERVER, team_play=True, teams=['blue', 'purple'], vehicles={'all': False, 'on': [20]}), FACTS)
        self.assertIn('$server::AllowTeamRed = FALSE;\n$server::AllowTeamYellow = FALSE;\n$server::AllowTeamBlue = TRUE;\n'
                      '$server::AllowTeamPurple = TRUE;\n', t)
        self.assertIn('allowVehicle(all, FALSE);\nallowVehicle(20, TRUE); //Seeker\n', t)
        self.assertNotIn('TeamDamage', t)
        self.assertNotIn('HeartBeat', t)
        t = cs_gen.build(spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X', teams=['blue', 'purple']), FACTS)
        self.assertIn('$maxFlagCount = 4;\n$flagValue = 5;\n$carrierValue = 2;\n$killPoints = 1;\n$deathPoints = 1;\n'
                      '$flagTime = 240;\n\nexec("multiplayerStdLib.cs");\nexec("CTFstdLib.cs");\n', t)
        self.assertIn('$server::disableTeamRed = true;\n   $server::disableTeamBlue = false;\n', t)
        self.assertIn('function onMissionStart()\n{\n   initGlobalVars();\n}\n', t)

    def test_team_play_and_the_menu_modes(self):
        """TeamPlay is the mode played; AllowDeathmatch and AllowTeamPlay the modes the Create Game menu offers.
        Defaults: dm both true (DM_Template.cs, "Do not edit"); tdm and ctf AllowDeathmatch false (CTF_Template.cs,
        the stock team maps, community TDM maps with no deathmatch drop points)."""
        for gt, name, kw, tp, ad, atp in (('dm', 'DM_X', {}, 'false', 'true', 'true'),
                                          ('dm', 'DM_X', {'allow_team_play': True}, 'false', 'true', 'true'),
                                          ('dm', 'DM_X', {'allow_team_play': False}, 'false', 'true', 'false'),
                                          ('tdm', 'TDM_X', {}, 'true', 'false', 'true'),
                                          ('tdm', 'TDM_X', {'allow_deathmatch': False}, 'true', 'false', 'true'),
                                          ('tdm', 'TDM_X', {'allow_deathmatch': True}, 'true', 'true', 'true'),
                                          ('ctf', 'CTF_X', {}, 'true', 'false', 'true')):
            t = cs_gen.build(spec_with(BASE_MAP, game_type=gt, mission_name=name, teams=['red', 'blue'], **kw), FACTS)
            self.assertIn('   $server::TeamPlay = %s;\n   $server::AllowDeathmatch = %s;\n   $server::AllowTeamPlay = %s;\n'
                          % (tp, ad, atp), t, (gt, kw))
            self.assertEqual('MissionGroup\\DropPointGroup' in t, kw.get('allow_deathmatch') is True, (gt, kw))
            self.assertEqual('deathmatch only' in t, kw.get('allow_team_play') is False, (gt, kw))

    def test_disable_lines(self):
        t = cs_gen.build(BASE_MAP, FACTS)
        self.assertNotIn('disableTeam', t)                     # most stock deathmatch maps leave them out
        t = cs_gen.build(spec_with(BASE_MAP, teams=['red', 'blue'], disable_teams=['yellow', 'purple']), FACTS)
        self.assertIn('   $server::disableTeamRed = false;\n   $server::disableTeamBlue = false;\n'
                      '   $server::disableTeamYellow = true;\n   $server::disableTeamPurple = true;\n}', t)
        # fewer than four teams: the disable lines are written by default, in every game type (the stock maps that
        # allow fewer than four set both; the Create Game screen ticks every box again at a game-type pick)
        for gt, name in (('dm', 'DM_Test_Map'), ('tdm', 'TDM_Test_Map'), ('ctf', 'CTF_Test_Map')):
            t = cs_gen.build(spec_with(BASE_MAP, game_type=gt, mission_name=name, teams=['red', 'blue']), FACTS)
            self.assertIn('   $server::disableTeamRed = false;\n   $server::disableTeamBlue = false;\n'
                          '   $server::disableTeamYellow = true;\n   $server::disableTeamPurple = true;\n}', t, gt)
        t = cs_gen.build(spec_with(BASE_MAP, game_type='tdm', mission_name='TDM_Test_Map'), FACTS)
        self.assertNotIn('disableTeam', t)                     # all four allowed: none, as the stock deathmatch maps

    def test_disable_and_allow_both_warn(self):
        """CTF_Template.cs's unedited lines: the Create Game screen closes a team both allowed and disabled."""
        w = warnings(spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_Test_Map', disable_teams=['red']))
        self.assertEqual(['disable_teams: also in teams: red. The Create Game screen does not let a host pick a team '
                          'named in both; a dedicated server reads only $server::AllowTeam... and allows it'], w)
        w = warnings(spec_with(BASE_MAP, teams=['red', 'blue'], disable_teams=['yellow', 'purple']))
        self.assertEqual([], w)

    def test_facts_data_and_only_1000(self):
        """The ids are stock 1.004 scripts.vol's (weapons 5 and 151-159, a mod's, are not among them); the checker's 1.000-only table."""
        for w in [5] + list(range(151, 160)):
            self.assertNotIn(w, FACTS['data']['weapon'])
        self.assertEqual(['LSCreate', 'LS::Create'], FACTS['cs_lint']['only_1000']['lscreate'])
        self.assertEqual(['MissionEditor', None], FACTS['cs_lint']['only_1000']['missioneditor'])

    def test_item_names_stay_on_their_line(self):
        """Server_TDM.cs: "allowVehicle( 150, TRUE );" has no comment; the next line's "//weapons" is not its name."""
        self.assertNotIn('150', FACTS['names']['vehicle'])
        for kind in ('vehicle', 'weapon', 'component'):
            for k, v in FACTS['names'][kind].items():
                self.assertNotIn(v.lower(), ('weapons', 'components', 'vehicles'), (kind, k))
        t = cs_gen.build(spec_with(BASE_SERVER, vehicles={'all': False, 'on': [150]}), FACTS)
        self.assertIn('allowVehicle(150, TRUE);\n', t)

    def test_set_allowed_items_on_1000_warns(self):
        """Retail 1.000's loadMission() never calls setAllowedItems(); stock 1.004's does (stdlib.cs)."""
        spec = spec_with(BASE_SERVER, exe='1000', items_form='set_allowed_items')
        self.assertEqual([], errors(spec))
        self.assertTrue(any(w.startswith('items_form: retail 1.000') for w in warnings(spec)), warnings(spec))
        for s in (spec_with(spec, exe='1004'), spec_with(spec, items_form='top_level')):
            self.assertFalse(any(w.startswith('items_form:') for w in warnings(s)), warnings(s))

    def test_facts_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(cs_gen, 'ROOT', d), mock.patch.object(cs_gen, 'HERE', d):
                with self.assertRaises(cs_gen.FactsMissing) as cm:
                    cs_gen.load_facts()
                self.assertIn('--facts', str(cm.exception))

    def test_cli_build_and_refuse(self):
        with tempfile.TemporaryDirectory() as d:
            sp, out = os.path.join(d, 's.json'), os.path.join(d, 'DM_Test_Map.cs')
            with open(sp, 'w') as f:
                json.dump(BASE_MAP, f)
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, out], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out, 'rb') as f:
                self.assertEqual(f.read(), cs_gen.build(BASE_MAP, FACTS).encode('ascii'))
            with open(sp, 'w') as f:
                json.dump(spec_with(BASE_MAP, game_type='DM'), f)
            out2 = os.path.join(d, 'no.cs')
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, out2], capture_output=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn(b'REFUSED: game_type', r.stderr)
            self.assertFalse(os.path.exists(out2))
            # as a browser reads JSON: a byte order mark is dropped; NaN and Infinity are not JSON
            with open(sp, 'wb') as f:
                f.write(b'\xef\xbb\xbf' + json.dumps(BASE_MAP).encode('ascii'))
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, out], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            for bad in (b'NaN', b'Infinity', b'-Infinity'):
                with open(sp, 'wb') as f:
                    f.write(json.dumps(spec_with(BASE_MAP, pads={'heal_rate': 1, 'ammo_rate': 1, 'pad_wait_time': 1,
                                                                 'zen_wait_time': 7})).encode('ascii').replace(b'7', bad))
                r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, out2],
                                   capture_output=True)
                self.assertEqual(r.returncode, 1)
                self.assertIn(b'not a readable JSON file', r.stderr)
                self.assertFalse(os.path.exists(out2))


# ---- each kind's test class between its marks ----
# ==== kind overrun_map: start ====
BASE_OV = {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_Test_Map'}


class OverrunMap(unittest.TestCase):
    """overrun_map: OVStdLib.cs 3.5's one map shape (OV_Venus.cs and 13 other maps)."""
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_registered(self):
        self.assertIn('overrun_map', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['overrun_map'], ['OVStdLib.cs'])
        self.assertEqual(cs_gen.KIND_KEYS['overrun_map'], sorted(cs_gen.KIND_KEYS['overrun_map']))
        lib = FACTS['libraries']['OVStdLib.cs']
        self.assertEqual(lib['sha256'], 'bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4')
        self.assertEqual((lib['version'], lib['authors'], lib['date']),
                         ('3.5', 'Orogogus, [OF] Pincushion, SDS Dolf Kooz', 'Mar 17, 2000'))
        names = [f[0].lower() for f in lib['functions']]
        for n in ('ovmissionload', 'ovmissionstart', 'setrules'):
            self.assertIn(n, names)
        # the map defines these two; the library must not (a map's definition would replace it)
        self.assertNotIn('onmissionload', names)
        self.assertNotIn('onmissionstart', names)

    def test_every_key_used_by_a_vector_that_builds(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'overrun_map' and not errors(spec):
                used |= set(spec)
        self.assertEqual(set(cs_gen.OV_KEYS) | set(cs_gen.COMMON_KEYS), used)

    def test_defaults(self):
        self.assertEqual(errors(BASE_OV), [])
        self.assertEqual(warnings(BASE_OV), [])
        t = cs_gen.build(BASE_OV, FACTS)
        self.assertIn('\n$missionName = "OV_Test_Map";\n\nexec("multiplayerStdLib.cs");\nexec("OVStdLib.cs");\n', t)
        self.assertIn('function onMissionStart()\n{\n   OVMissionStart();\n}\n', t)
        self.assertIn('function onMissionLoad()\n{\n   // AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.\n'
                      '   $OVattackerTech = 1;\n', t)
        self.assertIn('   $OVdz[0]=1; $OVdz[1]=1; $OVdz[2]=1; $OVdz[3]=1;\n'
                      '   $OVdz[4]=1; $OVdz[5]=1; $OVdz[6]=1; $OVdz[7]=1;\n\n   OVMissionLoad();\n}\n', t)
        self.assertNotIn('cdAudioCycle', t)
        self.assertNotIn('Sounds()', t)

    def test_order(self):
        """$missionName before the exec (setRules() reads it while the library loads); the tech and the drop zones
        before OVMissionLoad(), which reads them; the music first in onMissionLoad(), as the maps write it."""
        t = cs_gen.build(spec_with(BASE_OV, music=['Gnash'], weather_sound='wind', planet_sound='mars', attacker_tech=3,
                                   drop_zones=[2, 2, 2, 2, 1, 0, 1, 2]), FACTS)
        order = ['$missionName', 'exec("OVStdLib.cs")', 'windSounds();', 'marsSounds();', 'OVMissionStart();',
                 'cdAudioCycle("Gnash");', '$OVattackerTech = 3;', '$OVdz[7]=2;', 'OVMissionLoad();']
        at = [t.index(x) for x in order]
        self.assertEqual(at, sorted(at))

    def test_head(self):
        lines = cs_gen.build(BASE_OV, FACTS).split('\n')
        self.assertEqual(lines[4], '// Needs OVStdLib.cs 3.5 (Orogogus, [OF] Pincushion, SDS Dolf Kooz, Mar 17, 2000),')
        self.assertEqual(lines[6], '// bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4')
        i = lines.index('// OVStdLib.cs says:')
        self.assertEqual(lines[i + 1:i + 1 + len(cs_gen.OV_REQUIREMENTS)], cs_gen.OV_REQUIREMENTS)

    @unittest.skipUnless(TABLES, 'the corpus copy of OVStdLib.cs is not here')
    def test_quoted_lines_are_the_library_s(self):
        """The requirement lines are OVStdLib.cs 3.5's lines 10-30, word for word; the comment blocks are OV_Venus.cs's."""
        lib = cs_gen.read_text(cs_gen.corpus_file(ROOT, FACTS['libraries']['OVStdLib.cs']['sha256'])).split('\n')
        self.assertEqual(lib[9:30], cs_gen.OV_REQUIREMENTS)
        venus = cs_gen.read_text(cs_gen.corpus_file(ROOT, '48ea3480a8a42c0d83df597c9130583359c7a9ffc7aedc13a50e01f0295a279d'))
        venus = [l.strip() for l in venus.split('\n')]
        self.assertIn(cs_gen.OV_TECH_COMMENT, venus)
        k = venus.index(cs_gen.OV_DZ_COMMENT[0])
        self.assertEqual(venus[k:k + 5], cs_gen.OV_DZ_COMMENT)

    def test_refusals(self):
        self.assertRefused(spec_with(BASE_OV, mission_name=None), 'mission_name', 'required')
        self.assertRefused(spec_with(BASE_OV, mission_name=''), 'mission_name', 'empty')
        self.assertRefused(spec_with(BASE_OV, mission_name='  '), 'mission_name', 'spaces only')
        self.assertRefused(spec_with(BASE_OV, mission_name='a"b'), 'mission_name', 'must not hold')
        for v in (0, 4, 1.5, True, '2'):
            self.assertRefused(spec_with(BASE_OV, attacker_tech=v), 'attacker_tech', 'from 1 to 3')
        for v in ([1] * 7, [1] * 9, 'all', {}):
            self.assertRefused(spec_with(BASE_OV, drop_zones=v), 'drop_zones', 'eight whole numbers')
        for bad in (-1, 0.5, False, 100000, '1', None):
            dz = [1] * 8
            dz[3] = bad
            self.assertRefused(spec_with(BASE_OV, drop_zones=dz), 'drop_zones', 'item 4 must be')
        self.assertRefused(spec_with(BASE_OV, music=[]), 'music', 'at least one')
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_OV, music=['SS2'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_OV, music=['SS2']))), warnings(spec_with(BASE_OV, music=['SS2'])))
        self.assertRefused(spec_with(BASE_OV, planet_sound='Titan'), 'planet_sound', 'the case matters')
        self.assertRefused(spec_with(BASE_OV, weather_sound='rain'), 'weather_sound', 'is not one of')
        self.assertRefused(spec_with(BASE_OV, game_type='dm'), 'game_type', 'not a key')
        self.assertRefused(spec_with(BASE_OV, teams=['purple']), 'teams', 'not a key')

    def test_messages_do_not_echo_numbers(self):
        errs = errors(spec_with(BASE_OV, attacker_tech=77, drop_zones=[1, 1, 1, 1, 1, 1, 1, 123456789]))
        self.assertEqual(len(errs), 2)
        for e in errs:
            self.assertNotIn('77', e)
            self.assertNotIn('123456789', e)

    def test_warning_all_drop_zones_zero(self):
        s = spec_with(BASE_OV, drop_zones=[0] * 8)
        self.assertEqual(errors(s), [])
        self.assertEqual(len(warnings(s)), 1)
        self.assertIn('Reactivating all drop zones', warnings(s)[0])
        self.assertEqual(warnings(spec_with(BASE_OV, drop_zones=[0, 0, 0, 0, 0, 0, 0, 1])), [])

    def test_values_written(self):
        t = cs_gen.build(spec_with(BASE_OV, mission_name='Free title, 2', drop_zones=[0, 3, 0, 0, 0, 3, 0, 99999.0],
                                   music=['NewTech', 'YouGot']), FACTS)
        self.assertIn('$missionName = "Free title, 2";\n', t)
        self.assertIn('   $OVdz[4]=0; $OVdz[5]=3; $OVdz[6]=0; $OVdz[7]=99999;\n', t)
        self.assertIn('   cdAudioCycle("NewTech", "YouGot");\n\n', t)

    def test_key_order_and_line_ends(self):
        s = spec_with(BASE_OV, music=['SS1', 'SS3'], planet_sound='ice', attacker_tech=2)
        rev = dict(reversed(list(s.items())))
        self.assertEqual(cs_gen.build(s, FACTS), cs_gen.build(rev, FACTS))
        lf = cs_gen.build(s, FACTS)
        crlf = cs_gen.build(spec_with(s, line_end='crlf'), FACTS)
        self.assertEqual(crlf, lf.replace('\n', '\r\n'))

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean_with_the_library(self):
        lib = FACTS['libraries']['OVStdLib.cs']
        with tempfile.TemporaryDirectory() as d:
            csv_path = os.path.join(d, 'ov.csv')
            with open(csv_path, 'w', encoding='ascii', newline='') as f:
                f.write('name,params,file,calls\n')
                for n, k in lib['functions']:
                    f.write('%s,%d,OVStdLib.cs,\n' % (n, k))
            p = os.path.join(d, 'OV_Lint.cs')
            with open(p, 'wb') as f:
                f.write(cs_gen.build(spec_with(BASE_OV, music=['Gnash'], weather_sound='meteor', planet_sound='titan'),
                                     FACTS).encode('ascii'))
            for exe in ('1000', '1004'):
                err, msgs = cs_gen.lint_file(p, exe, False, None, [csv_path])
                self.assertIsNone(err)
                self.assertEqual(msgs, [], exe)
# ==== kind overrun_map: end ====

# ==== kind swarm_map: start ====
BASE_SWARM = {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_Test', 'hud_map_offset_x': 10,
              'hud_map_offset_y': -20}


class SwarmMap(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_registered(self):
        self.assertIn('swarm_map', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['swarm_map'], ['swarmStdLib.cs', 'movingSwarmStdLib.cs'])
        for lib in ('swarmStdLib.cs', 'movingSwarmStdLib.cs'):
            info = FACTS['libraries'][lib]
            self.assertEqual((info['version'], info['authors'], info['date']), (None, None, None))  # the files name none
            names = [f[0].lower() for f in info['functions']]
            self.assertIn('setrules', names)
            self.assertIn('onmissionstart', names)
        self.assertIn('movingsphere', [f[0].lower() for f in FACTS['libraries']['movingSwarmStdLib.cs']['functions']])

    def test_base_builds_without_warnings(self):
        self.assertEqual(cs_gen.check(BASE_SWARM, FACTS), {'errors': [], 'warnings': []})

    def test_name(self):
        self.assertRefused(spec_with(BASE_SWARM, mission_name=None), 'mission_name', 'required')
        self.assertRefused(spec_with(BASE_SWARM, mission_name='SWARM Arena'), 'mission_name', 'letters, digits')
        self.assertRefused(spec_with(BASE_SWARM, mission_name='Tag_Arena'), 'mission_name', 'SWARM_')
        self.assertRefused(spec_with(BASE_SWARM, mission_name='SWARMArena'), 'mission_name', 'SWARM_')
        self.assertRefused(spec_with(BASE_SWARM, mission_name='DM_Lunacy'), 'mission_name', 'stock map')
        self.assertRefused(spec_with(BASE_SWARM, mission_name='SWARM_'), 'mission_name', 'a name after the prefix')
        self.assertRefused(spec_with(BASE_SWARM, mission_name='swarm_'), 'mission_name', 'a name after the prefix')
        self.assertEqual(errors(spec_with(BASE_SWARM, mission_name='SWARM_A')), [])
        self.assertEqual(errors(spec_with(BASE_SWARM, mission_name='swarm_arena')), [])

    def test_library(self):
        self.assertRefused(spec_with(BASE_SWARM, library='SwarmStdLib.cs'), 'library', 'the case matters')
        self.assertRefused(spec_with(BASE_SWARM, library='SWARMstdlib.cs'), 'library', 'the case matters')
        self.assertRefused(spec_with(BASE_SWARM, library='tagStdlib.cs'), 'library', 'is not one of')
        self.assertRefused(spec_with(BASE_SWARM, moving_sphere_speed=100), 'moving_sphere_speed', 'only with')
        self.assertEqual(errors(spec_with(BASE_SWARM, library='movingSwarmStdLib.cs', moving_sphere_speed=0)), [])

    def test_numbers(self):
        for k, lo in (('win_score', 1), ('drop_radius', 1), ('warning_distance', 1), ('warning_buffer', 0)):
            self.assertRefused(spec_with(BASE_SWARM, **{k: lo - 1}), k, 'from %d to 999999' % lo)
            self.assertRefused(spec_with(BASE_SWARM, **{k: 1000000}), k, 'whole number')
            self.assertRefused(spec_with(BASE_SWARM, **{k: 2.5}), k, 'whole number')
            self.assertRefused(spec_with(BASE_SWARM, **{k: True}), k, 'whole number')
            ok = spec_with(BASE_SWARM, **{k: lo})
            if k == 'warning_distance':
                ok = spec_with(ok, drop_radius=1)      # the boundary must reach past the drop radius
            self.assertEqual(errors(ok), [])
        mv = spec_with(BASE_SWARM, library='movingSwarmStdLib.cs')
        self.assertRefused(spec_with(mv, moving_sphere_speed=-1), 'moving_sphere_speed', 'from 0 to')
        self.assertRefused(spec_with(BASE_SWARM, hud_map_offset_x=161.497), 'hud_map_offset_x', 'round a fraction')
        self.assertRefused(spec_with(BASE_SWARM, hud_map_offset_y=-1000000), 'hud_map_offset_y', '-999999 to 999999')
        self.assertEqual(errors(spec_with(BASE_SWARM, hud_map_offset_x=-999999, hud_map_offset_y=161.0)), [])
        # a message never repeats a number the spec gave
        for e in errors(spec_with(BASE_SWARM, win_score=1e21, hud_map_offset_x=123456789)):
            self.assertNotIn('1e', e)
            self.assertNotIn('123456789', e)

    def test_offsets(self):
        self.assertRefused(spec_with(BASE_SWARM, hud_map_offset_y=None), 'hud_map_offset_y', 'required with')
        self.assertRefused(spec_with(BASE_SWARM, hud_map_offset_x=None), 'hud_map_offset_x', 'required with')
        none = spec_with(BASE_SWARM, hud_map_offset_x=None, hud_map_offset_y=None)
        self.assertEqual(errors(none), [])
        w = warnings(none)
        self.assertEqual(len(w), 1)
        self.assertTrue(w[0].startswith('hud_map_offset_x: not given') and 'move the overhead map' in w[0], w)
        t = cs_gen.build(none, FACTS)
        self.assertIn('$server::HudMapViewOffsetX = 0;\n$server::HudMapViewOffsetY = 0;\n', t)

    def test_defaults_and_order(self):
        t = cs_gen.build(BASE_SWARM, FACTS)
        lines = t.split('\n')
        self.assertEqual(lines[4], '// Needs swarmStdLib.cs,')
        self.assertEqual(lines[6], '// ' + FACTS['libraries']['swarmStdLib.cs']['sha256'])
        self.assertEqual(lines[7], '// (swarmStdLib.cs names no version, author or date in its own text.)')
        self.assertIn('// swarmStdLib.cs says:\n// Don\'t forget to move the overhead map.  This should be defined in\n'
                      '// the map script where centerX and CenterY are the values\n', t)
        # $missionName before the exec (setRules() runs at exec), the values after it (the library sets them)
        i_name = t.index('$missionName = "SWARM_Test";')
        i_exec = t.index('exec("swarmStdLib.cs");')
        i_win = t.index('$winScore = 150;')
        self.assertLess(i_name, i_exec)
        self.assertLess(i_exec, i_win)
        self.assertIn('$winScore = 150;\n$dropRadius = 300;\n$warningDistance = 750;\n$warningBuffer = 250;\n', t)
        self.assertIn('$server::HudMapViewOffsetX = 10;\n$server::HudMapViewOffsetY = -20;\n', t)
        self.assertTrue(t.endswith('$server::HudMapViewOffsetY = -20;\n'))
        # no function, no remotefunctions.cs, no other exec, no music or sounds (no swarm map has them)
        self.assertNotIn('function', t)
        self.assertNotIn('remotefunctions', t)
        self.assertEqual(t.count('exec('), 1)
        self.assertNotIn('cdAudioCycle', t)
        self.assertNotIn('$movingSphereSpeed', t)

    def test_moving_library(self):
        mv = spec_with(BASE_SWARM, library='movingSwarmStdLib.cs')
        t = cs_gen.build(mv, FACTS)
        self.assertIn('exec("movingSwarmStdLib.cs");', t)
        self.assertNotIn('exec("swarmStdLib.cs")', t)
        # SWARM Titan Run.cs's form: $winScore and $movingSphereSpeed only, unless the others are given
        self.assertIn('$winScore = 150;\n$movingSphereSpeed = 100;\n', t)
        self.assertNotIn('$dropRadius', t)
        t = cs_gen.build(spec_with(mv, drop_radius=500, warning_buffer=0), FACTS)
        self.assertIn('$winScore = 150;\n$dropRadius = 500;\n$warningBuffer = 0;\n$movingSphereSpeed = 100;\n', t)
        self.assertNotIn('$warningDistance', t)
        self.assertIn(FACTS['libraries']['movingSwarmStdLib.cs']['sha256'], t)

    def test_boundary_against_drop_radius(self):
        # refused: the boundary (warning_distance + warning_buffer) not past the drop radius
        self.assertRefused(spec_with(BASE_SWARM, drop_radius=500, warning_distance=100, warning_buffer=0),
                           'warning_distance', 'must reach past drop_radius')
        self.assertRefused(spec_with(BASE_SWARM, drop_radius=500, warning_distance=250, warning_buffer=250),
                           'warning_distance', 'must reach past drop_radius')
        # the library's own drop radius when none is given: 300, and 400 for the moving library
        self.assertEqual(errors(spec_with(BASE_SWARM, warning_distance=100, warning_buffer=250)), [])
        self.assertRefused(spec_with(BASE_SWARM, library='movingSwarmStdLib.cs', warning_distance=100,
                                     warning_buffer=250), 'warning_distance', 'must reach past drop_radius')
        # warned: the warning distance not past the drop radius
        w = warnings(spec_with(BASE_SWARM, drop_radius=400, warning_distance=400, warning_buffer=1))
        self.assertEqual([x for x in w if x.startswith('warning_distance:')],
                         ['warning_distance: is not past drop_radius: IT can drop where the library warns it every 10 '
                          'seconds and destroys it after five warnings (boundryCheck())'])
        self.assertEqual(warnings(spec_with(BASE_SWARM, drop_radius=400, warning_distance=401, warning_buffer=0)), [])
        # a refused number is not compared
        self.assertEqual([e for e in errors(spec_with(BASE_SWARM, drop_radius=0, warning_distance=1))
                          if 'reach past' in e], [])

    def test_small_drop_radius(self):
        w = warnings(spec_with(BASE_SWARM, drop_radius=299))
        self.assertEqual(len(w), 1)
        self.assertTrue(w[0].startswith('drop_radius: is smaller than the library\'s own $dropRadius') and
                        'CheckForObjects()' in w[0], w)
        self.assertEqual(warnings(spec_with(BASE_SWARM, drop_radius=300)), [])
        mv = spec_with(BASE_SWARM, library='movingSwarmStdLib.cs')
        self.assertEqual(len([x for x in warnings(spec_with(mv, drop_radius=399)) if x.startswith('drop_radius:')]), 1)
        self.assertEqual(warnings(spec_with(mv, drop_radius=400)), warnings(mv))

    def test_moving_centre_y(self):
        """movingSphere() writes moveY without its $: the centre's Y becomes 0, so every spec with that library is warned,
        and no text of the kind promises movement on Y."""
        mv = spec_with(BASE_SWARM, library='movingSwarmStdLib.cs')
        want = ('library: movingSwarmStdLib.cs sets the Y of the centre to 0 at the first drop and then moves it along X '
                'only (movingSphere() writes moveY without its $): place MissionGroup\\CenterPoint at Y = 0 in the .mis')
        self.assertEqual(warnings(mv), [want])
        self.assertEqual(warnings(spec_with(mv, moving_sphere_speed=0)), [want])
        self.assertEqual(warnings(spec_with(BASE_SWARM, library='swarmStdLib.cs')), [])
        self.assertRefused(spec_with(mv, moving_sphere_speed=-1), 'moving_sphere_speed', 'along X')
        path = cs_gen.corpus_file(ROOT, FACTS['libraries']['movingSwarmStdLib.cs']['sha256'])
        if os.path.isfile(path):
            calls = [l for l in cs_gen.read_text(path).split('\n') if 'setPosition(getobjectID(' in l and '$moveX, ' in l]
            self.assertEqual(len(calls), 7)
            self.assertTrue(all('$moveX, moveY,' in l for l in calls), calls)

    def test_moving_boundary_message(self):
        mv = spec_with(BASE_SWARM, library='movingSwarmStdLib.cs')
        for kw in ({'warning_distance': 2000}, {'warning_buffer': 0}):
            w = [x for x in warnings(spec_with(mv, **kw)) if x.startswith('warning_distance:')]
            self.assertEqual(len(w), 1, w)
            self.assertIn('"Mission boundary is 800m from the beam"', w[0])
        self.assertEqual(warnings(spec_with(BASE_SWARM, warning_distance=2000)), [])

    def test_library_values_match_the_corpus(self):
        """SWARM_DEFAULTS and SWARM_DROP_RADIUS are the libraries' own top-level values, read here from the corpus
        copies named in LIBRARIES (where they are at hand)."""
        import re
        names = {'win_score': 'winScore', 'warning_distance': 'warningDistance', 'warning_buffer': 'warningBuffer',
                 'moving_sphere_speed': 'movingSphereSpeed'}
        seen = 0
        for lib in cs_gen.LIBRARIES:
            if lib[0] not in cs_gen.SWARM_LIBS:
                continue
            path = cs_gen.corpus_file(ROOT, lib[1])
            if not os.path.isfile(path):
                continue
            seen += 1
            text = cs_gen.read_text(path)
            top = {}
            for m in re.finditer(r'^\$(\w+)\s*=\s*(-?\d+)\s*;', text, re.M):
                top[m.group(1)] = int(m.group(2))
            self.assertEqual(top['dropRadius'], cs_gen.SWARM_DROP_RADIUS[lib[0]], lib[0])
            for key, var in names.items():
                if var in top:
                    self.assertEqual(top[var], cs_gen.SWARM_DEFAULTS[key], (lib[0], var))
                else:
                    self.assertEqual((lib[0], key), ('swarmStdLib.cs', 'moving_sphere_speed'))
        if seen == 0:
            self.skipTest('the corpus copies of the swarm libraries are not at hand')

    def test_the_vectors_cover_every_swarm_key(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'swarm_map' and not cs_gen.check(spec, FACTS)['errors']:
                used.update(spec)
        self.assertEqual(set(cs_gen.SWARM_KEYS) | set(cs_gen.COMMON_KEYS), used)

    def test_key_order_and_line_ends(self):
        rev = dict(reversed(list(BASE_SWARM.items())))
        self.assertEqual(cs_gen.build(BASE_SWARM, FACTS), cs_gen.build(rev, FACTS))
        lf = cs_gen.build(BASE_SWARM, FACTS)
        self.assertEqual(cs_gen.build(spec_with(BASE_SWARM, line_end='crlf'), FACTS), lf.replace('\n', '\r\n'))

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean_with_the_library(self):
        """With the library's functions known (as the check gives them) and without: the script calls none."""
        with tempfile.TemporaryDirectory() as d:
            for i, s in enumerate((BASE_SWARM, spec_with(BASE_SWARM, library='movingSwarmStdLib.cs', exe='1000'))):
                p = os.path.join(d, 'SWARM_Test%d.cs' % i)
                with open(p, 'wb') as f:
                    f.write(cs_gen.build(s, FACTS).encode('ascii'))
                for exe in ('1000', '1004'):
                    err, msgs = cs_gen.lint_file(p, exe, True)
                    self.assertIsNone(err)
                    self.assertEqual(msgs, [], p)
# ==== kind swarm_map: end ====

# ==== kind overrun_convoy_map: start ====
BASE_OVC = {'kind': 'overrun_convoy_map', 'author': A, 'mission_name': 'Convoy Test', 'music': ['Gnash']}


class OverrunConvoyMap(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def lines(self, spec):
        return cs_gen.build(spec, FACTS).split('\n')

    def test_registered(self):
        self.assertIn('overrun_convoy_map', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['overrun_convoy_map'], ['ovcStdlib.cs'])
        lib = FACTS['libraries']['ovcStdlib.cs']
        self.assertEqual(lib['sha256'], '31b694bf5bdd22e476332bf32af6d16c40dcb6973c086cddd4a4ab4a68b00c1b')
        self.assertEqual(lib['version'], '1.0.1')
        self.assertEqual(lib['seen'], '1.MAPS.zip :: 1.MAPS/MULTIPLAYER CAMPAIGNS/OverRunConvoy.zip :: ovcStdlib.cs')
        names = [f[0] for f in lib['functions']]
        self.assertIn('OCVonMissionStart', names)
        self.assertIn('OVConMissionLoad', names)

    def test_base_builds_without_warnings(self):
        self.assertEqual(cs_gen.check(BASE_OVC, FACTS), {'errors': [], 'warnings': []})

    def test_required(self):
        self.assertRefused(spec_with(BASE_OVC, mission_name=None), 'mission_name', 'required')
        self.assertRefused(spec_with(BASE_OVC, music=None), 'music', 'required')
        self.assertRefused(spec_with(BASE_OVC, mission_name=''), 'mission_name', 'empty')
        self.assertRefused(spec_with(BASE_OVC, mission_name='   '), 'mission_name', 'only spaces')
        self.assertEqual(errors(spec_with(BASE_OVC, mission_name=' a ')), [])
        self.assertRefused(spec_with(BASE_OVC, mission_name='a"b'), 'mission_name', 'must not hold')

    def test_other_kinds_keys(self):
        self.assertRefused(spec_with(BASE_OVC, game_type='dm'), 'game_type', 'not a key')
        self.assertRefused(spec_with(BASE_OVC, teams=['yellow', 'blue']), 'teams', 'not a key')
        self.assertRefused(spec_with(BASE_OVC, weather_sound='wind'), 'weather_sound', 'not a key')

    def test_tech(self):
        for k in ('attacker_tech', 'convoy_tech'):
            for v in (1, 2, 3, 2.0):
                self.assertEqual(errors(spec_with(BASE_OVC, **{k: v})), [])
            for v in (0, 4, '1', True, 1.5):
                self.assertRefused(spec_with(BASE_OVC, **{k: v}), k, '1 to 3')

    def test_ai_counts(self):
        self.assertEqual(errors(spec_with(BASE_OVC, ai_to_human_ratio=0)), [])
        self.assertEqual(errors(spec_with(BASE_OVC, extra_ai=0)), [])
        self.assertEqual(errors(spec_with(BASE_OVC, ai_to_human_ratio=0, extra_ai=1)), [])
        self.assertRefused(spec_with(BASE_OVC, ai_to_human_ratio=0, extra_ai=0), 'extra_ai', 'never drops')
        self.assertRefused(spec_with(BASE_OVC, ai_to_human_ratio=-1), 'ai_to_human_ratio', '0 to 999999')
        self.assertRefused(spec_with(BASE_OVC, extra_ai=1000000), 'extra_ai', '0 to 999999')
        # a refused ratio is not 0: no second refusal
        errs = errors(spec_with(BASE_OVC, ai_to_human_ratio='0', extra_ai=0))
        self.assertEqual([e for e in errs if e.startswith('extra_ai:')], [])

    def test_rocks(self):
        for ok in ([], ['xSnowRock1.dts'], ['xMarsrock1.DTS', 'a_1.Dts', 'xSnowRock1.dts']):
            self.assertEqual(errors(spec_with(BASE_OVC, rocks=ok)), [])
        self.assertRefused(spec_with(BASE_OVC, rocks='xSnowRock1.dts'), 'rocks', 'must be a list')
        for bad in ('xSnowRock1', '.dts', 'x Rock.dts', 'a"b.dts', 'a\\b.dts', 'x.dts.txt', 'caf\u00e9.dts', 5, None):
            self.assertRefused(spec_with(BASE_OVC, rocks=[bad]), 'rocks', 'item 1 is not a shape file name')

    def test_music_and_sound(self):
        self.assertEqual(errors(spec_with(BASE_OVC, music=['gnash', 'SS4', 'cloudburst'])), [])
        self.assertRefused(spec_with(BASE_OVC, music=[]), 'music', 'at least one')
        self.assertRefused(spec_with(BASE_OVC, music='Gnash'), 'music', 'at least one')
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_OVC, music=['Gnash', 'Nope'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_OVC, music=['Gnash', 'Nope']))), warnings(spec_with(BASE_OVC, music=['Gnash', 'Nope'])))
        self.assertRefused(spec_with(BASE_OVC, planet_sound='Ice'), 'planet_sound', 'the case matters')
        self.assertRefused(spec_with(BASE_OVC, planet_sound='rain'), 'planet_sound', 'is not one of')

    def test_defaults(self):
        t = self.lines(BASE_OVC)
        self.assertIn('$numRocks = 0;', t)
        self.assertIn('   $OVattackerTech = 1;', t)
        self.assertIn('   $OVconvoyTech = 2;', t)
        self.assertFalse(any(l.startswith('$rock') for l in t))
        self.assertFalse(any('$AItoHumanRatio' in l or '$extraAI' in l for l in t))
        self.assertFalse(any('Sounds();' in l for l in t))
        self.assertFalse(any('setDefaultMissionOptions' in l for l in t))

    def test_order_of_the_lines(self):
        spec = spec_with(BASE_OVC, rocks=['xSnowRock1.dts', 'xSnowRock2.dts'], planet_sound='ice', extra_ai=4,
                         ai_to_human_ratio=1, attacker_tech=3, convoy_tech=1)
        t = self.lines(spec)
        self.assertEqual(t[4], '// Needs ovcStdlib.cs 1.0.1 (dolf),')
        self.assertIsNone(FACTS['libraries']['ovcStdlib.cs']['date'])          # the file names no date
        self.assertIn('// (ovcStdlib.cs names no date in its own text.)', t)
        self.assertIn('// ovcStdlib.cs says:', t)
        want = ['$missionName = "Convoy Test";', '$rock1 = "xSnowRock1.dts";', '$rock2 = "xSnowRock2.dts";',
                '$numRocks = 2;', 'exec("multiplayerStdLib.cs");', 'exec("DMstdLib.cs");', 'exec("ovcStdlib.cs");',
                '$AItoHumanRatio = 1;', '$extraAI = 4;', 'function onMissionStart()', '   iceSounds();',
                '   OCVonMissionStart();', 'function onMissionLoad()', '   cdAudioCycle("Gnash");',
                '   $OVattackerTech = 3;', '   $OVconvoyTech = 1;', '   OVConMissionLoad();']
        pos = [t.index(w) for w in want]
        self.assertEqual(pos, sorted(pos))
        # the library's own lines are quoted after its name, before any line of script
        self.assertLess(t.index('// create the drop group DropPointGroup2 near the pad and start nav'),
                        t.index('$missionName = "Convoy Test";'))

    def test_drop_group_note(self):
        """Under the quoted instruction that names the blue team's drop group, a line of this tool's names the players'."""
        t = self.lines(BASE_OVC)
        i = t.index('// create the drop group DropPointGroup2 near the pad and start nav')
        self.assertEqual(t[i - 1], '// ovcStdlib.cs says:')
        self.assertEqual(t[i + 1], '// (This tool: the players are yellow, whose group is DropPointGroup1. Use that name, '
                                   'not DropPointGroup2.)')
        self.assertEqual(t[i + 2], '// create a zen pad and trigger, name them:')
        self.assertEqual(sum('DropPointGroup1' in l for l in t), 1)

    def test_key_order_does_not_matter(self):
        spec = spec_with(BASE_OVC, rocks=['xSnowRock1.dts'], planet_sound='ice', extra_ai=4)
        rev = {}
        for k in reversed(sorted(spec)):
            rev[k] = spec[k]
        self.assertEqual(cs_gen.build(spec, FACTS), cs_gen.build(rev, FACTS))

    def test_every_key_in_a_vector_that_builds(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'overrun_convoy_map' and not errors(spec):
                used.update(spec)
        want = set(cs_gen.COMMON_KEYS) | set(cs_gen.KIND_KEYS['overrun_convoy_map'])
        self.assertEqual(want - used, set())
# ==== kind overrun_convoy_map: end ====

# ==== kind mercs_sandd_map: start ====
BASE_MI = {'kind': 'mercs_sandd_map', 'author': A, 'map_name': 'MI_Test_1a_SandD', 'lobby': 'MercsIncMarsA',
           'location': 'Mars, Gamma Sector'}


class MercsSandDMap(unittest.TestCase):
    """mercs_sandd_map: the shape of the Mercenaries, Inc. Seek and Destroy maps (MI_Pluto_1a_SandD.cs)."""

    def test_minimal_builds_with_the_library_defaults(self):
        self.assertEqual([], errors(BASE_MI))
        self.assertEqual([], warnings(BASE_MI))
        t = cs_gen.build(BASE_MI, FACTS)
        self.assertIn('\n$MIminDistance = 1000;\n$MImaxDistance = 1500;\n', t)   # written always: nothing clears them
        self.assertNotIn('onMissionStart', t)
        self.assertNotIn('onMissionLoad', t)                                     # the library's is the mission's
        self.assertTrue(t.endswith('\nexec("MI_SandD_StdLib.cs");\n'), t[-80:])

    def test_the_lines_in_the_maps_order(self):
        t = cs_gen.build(spec_with(BASE_MI, location_comment='DM_Mars_Battle, Nighttime', min_distance=2000,
                                   max_distance=2500, planet_sound='mars'), FACTS)
        order = ['$missionName = "Mars, Gamma Sector";  // DM_Mars_Battle, Nighttime\n',
                 '$MissionCycling::Stage0 = "MercsIncMarsA";\n', '$MIminDistance = 2000;\n', '$MImaxDistance = 2500;\n',
                 'function onMissionStart()\n{\n  marsSounds();\n}\n', 'exec("MI_SandD_StdLib.cs");\n']
        pos = [t.find(x) for x in order]
        self.assertTrue(all(p >= 0 for p in pos), pos)
        self.assertEqual(pos, sorted(pos))

    def test_the_head_names_the_library_and_the_lobby_files(self):
        t = cs_gen.build(BASE_MI, FACTS)
        lib = FACTS['libraries']['MI_SandD_StdLib.cs']
        self.assertEqual('1ccefbc382802bfce03818fe17884af54614e20e4b36df4f78a36b65aca33ddb', lib['sha256'])
        self.assertIn('// ' + lib['sha256'] + '\n', t)
        self.assertIn('MercsIncLobbyList.cs', t)
        self.assertIn('"Seek and Destroy"', t)
        self.assertIn('"MI_Test_1a_SandD"', t)
        lines = t.split('\n')
        self.assertEqual(lines[4], '// Needs MI_SandD_StdLib.cs,')
        self.assertEqual(lines[7], '// (MI_SandD_StdLib.cs names no version, author or date in its own text.)')
        self.assertIn('"AUTHORS:    Orogogus"', t)                             # MercsIncPlutoA.cs:3
        self.assertIn('"7/11/01 v0.2.2"', t)                                   # MercsInc_WhatsNew.txt
        self.assertNotIn('metres', t)
        self.assertTrue(all(len(x) < 120 for x in lines), max(lines, key=len))

    def test_distances(self):
        self.assertEqual(['min_distance: must not be more than max_distance: MI_SandD_StdLib.cs (Mercs::moveMarker) '
                          'then looks for a place for the enemies without end, and the server hangs'],
                         errors(spec_with(BASE_MI, min_distance=1501)))
        self.assertEqual(['min_distance: must not be more than max_distance: MI_SandD_StdLib.cs (Mercs::moveMarker) '
                          'then looks for a place for the enemies without end, and the server hangs'],
                         errors(spec_with(BASE_MI, max_distance=999)))
        w = warnings(spec_with(BASE_MI, min_distance=1500))
        self.assertEqual(1, len(w))
        self.assertTrue(w[0].startswith('min_distance: equals max_distance'), w)
        self.assertEqual([], errors(spec_with(BASE_MI, min_distance=1, max_distance=999999)))
        for k in ('min_distance', 'max_distance'):
            for bad in (0, -5, 1000000, 2.5, '1000', True):
                e = errors(spec_with(BASE_MI, **{k: bad}))
                self.assertTrue(any(x.startswith(k + ': must be a whole number from 1 to 999999') for x in e), (k, bad, e))
        # a refused distance is None: no comparison of the two, no second message
        self.assertEqual(1, len(errors(spec_with(BASE_MI, min_distance='x', max_distance=5))))

    def test_names(self):
        e = errors(spec_with(BASE_MI, map_name='DM_Avalanche'))
        self.assertTrue(e and e[0].startswith('map_name: "DM_Avalanche" is a stock map'), e)
        e = errors(spec_with(BASE_MI, lobby='ctf_winter_wasteland'))
        self.assertTrue(e and e[0].startswith('lobby: "ctf_winter_wasteland" is a stock map: a stock map is no Mercenaries'), e)
        e = errors(spec_with(BASE_MI, lobby='MI_TEST_1A_SANDD'))
        self.assertEqual(['lobby: must name the lobby, not the map itself (the map sends the server back to the lobby '
                          'when the mission ends)'], e)
        for k in ('map_name', 'lobby'):
            self.assertIn(k + ': must not be empty', errors(spec_with(BASE_MI, **{k: ''})))
            self.assertTrue(errors(spec_with(BASE_MI, **{k: 'a.mis'}))[0].startswith(k + ': must be letters'))
        for blank in ('', ' ', '   '):
            self.assertEqual(['location: must not be empty or only spaces'],
                             errors(spec_with(BASE_MI, location=blank)))
        self.assertEqual([], errors(spec_with(BASE_MI, location=' x ')))
        self.assertEqual([], errors(spec_with(BASE_MI, lobby='MercsInc')))     # the 0.0.9 lobby: any name of letters
        # the lobby and the map name are checked as file names only (no list of the mod's lobbies or maps is known)
        self.assertEqual([], errors(spec_with(BASE_MI, lobby='MI_Mars_3_SandD')))

    def test_distance_zero_names_the_loop(self):
        e = errors(spec_with(BASE_MI, min_distance=0))
        self.assertEqual(1, len(e))
        self.assertIn('the loop in Mercs::moveMarker never runs', e[0])

    def test_required_and_foreign_keys(self):
        s = {'kind': 'mercs_sandd_map', 'author': A}
        self.assertEqual(['map_name: is required', 'lobby: is required', 'location: is required'], errors(s))
        e = errors(spec_with(BASE_MI, music=['Gnash'], game_type='dm'))
        self.assertEqual(['game_type: is not a key of this kind (see the manual for the keys)',
                          'music: is not a key of this kind (see the manual for the keys)'], e)

    def test_planet_sound(self):
        t = cs_gen.build(spec_with(BASE_MI, planet_sound='pluto'), FACTS)
        self.assertIn('function onMissionStart()\n{\n  plutoSounds();\n}\n', t)
        self.assertEqual(['planet_sound: "Mars" must be written "mars" (the case matters)'],
                         errors(spec_with(BASE_MI, planet_sound='Mars')))

    def test_key_order_and_line_ends(self):
        full = spec_with(BASE_MI, location_comment='x', min_distance=2000, max_distance=3000, planet_sound='ice',
                         exe='1000')
        rev = {k: full[k] for k in reversed(list(full))}
        self.assertEqual(cs_gen.build(full, FACTS), cs_gen.build(rev, FACTS))
        crlf = cs_gen.build(spec_with(full, line_end='crlf'), FACTS)
        self.assertEqual(crlf, cs_gen.build(full, FACTS).replace('\n', '\r\n'))
        self.assertTrue(crlf.endswith(');\r\n') and not crlf.endswith('\r\n\r\n'))

    def test_the_kind_is_listed(self):
        self.assertIn('mercs_sandd_map', cs_gen.KINDS)
        self.assertEqual(['MI_SandD_StdLib.cs'], cs_gen.KIND_LIBRARIES['mercs_sandd_map'])
        self.assertEqual(sorted(cs_gen.MERCS_KEYS), cs_gen.MERCS_KEYS)
        names = [v[0] for v in cs_gen.VECTORS if v[0].startswith('mi')]
        self.assertIn('mi02_full', names)
        full = [v[1] for v in cs_gen.VECTORS if v[0] == 'mi02_full'][0]
        self.assertEqual(set(cs_gen.MERCS_KEYS) | set(cs_gen.COMMON_KEYS), set(full))
        self.assertEqual([], errors(full))
# ==== kind mercs_sandd_map: end ====

# ==== kind paintball_map: start ====
BASE_PB = {'kind': 'paintball_map', 'author': A, 'mission_name': 'PB_Test_Arena'}
BASE_PB_FULL = {'kind': 'paintball_map', 'author': A, 'mission_name': 'PB_Test_Arena', 'form': 'full',
                'music': ['Purge', 'Terror', 'Watching']}


# given by the minimal form only: the library's onMissionLoad(), and so its info text, is in effect
PB_INFO_WARNING = ('form: in the minimal form PBstdLib.cs writes the info screen: it names :e: PyRo as the mission\'s '
                   'creator and shows the word $missionname in place of the map\'s name. For your own texts there, use '
                   '"form": "full"')


class Paintball(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base_specs_build(self):
        self.assertEqual(errors(BASE_PB), [])
        self.assertEqual(warnings(BASE_PB), [PB_INFO_WARNING])
        self.assertEqual(errors(BASE_PB_FULL), [])
        self.assertEqual(warnings(BASE_PB_FULL), [])
        self.assertIn('paintball_map', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['paintball_map'], ['PBstdLib.cs'])

    def test_library_facts(self):
        lib = FACTS['libraries']['PBstdLib.cs']
        self.assertEqual(lib['sha256'], '1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504')
        self.assertEqual(lib['authors'], ':e: PyRo')
        self.assertIn(['vehicle::onAttacked', 2], lib['functions'])
        self.assertIn(['setAllowedItems', 0], lib['functions'])

    def test_name(self):
        self.assertRefused(spec_with(BASE_PB, mission_name=None), 'mission_name', 'required')
        self.assertRefused(spec_with(BASE_PB, mission_name='DM_Paint'), 'mission_name', 'PB_...')
        self.assertRefused(spec_with(BASE_PB, mission_name='PB_A-B'), 'mission_name', 'letters, digits')
        self.assertRefused(spec_with(BASE_PB, mission_name='PB_'), 'mission_name', 'after PB_')
        self.assertRefused(spec_with(BASE_PB, mission_name=5), 'mission_name', 'text')
        self.assertEqual(errors(spec_with(BASE_PB, mission_name='pb_lower')), [])    # PB_Land_Down_under: case is free

    def test_form(self):
        self.assertRefused(spec_with(BASE_PB, form='Full'), 'form', 'the case matters')
        self.assertRefused(spec_with(BASE_PB, form='readme'), 'form', 'is not one of')
        for k, v in (('music', ['Purge']), ('team_play', True), ('game_info', True), ('mission_title', 'A'),
                     ('mission_creator', 'A'), ('download_info', 'A')):
            self.assertRefused(spec_with(BASE_PB, **{k: v}), k, 'only with "form": "full"')
        self.assertEqual(errors(spec_with(BASE_PB, form='minimal')), [])

    def test_full_form(self):
        self.assertRefused(spec_with(BASE_PB_FULL, music=None), 'music', 'required')
        self.assertRefused(spec_with(BASE_PB_FULL, music=[]), 'music', 'at least one')
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_PB_FULL, music=['Impact'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_PB_FULL, music=['Impact']))), warnings(spec_with(BASE_PB_FULL, music=['Impact'])))
        self.assertEqual(errors(spec_with(BASE_PB_FULL, music=['NewTech', 'newtech'])), [])
        self.assertRefused(spec_with(BASE_PB_FULL, team_play=1), 'team_play', 'true or false')
        self.assertRefused(spec_with(BASE_PB_FULL, game_info=1), 'game_info', 'true or false')
        for k in ('mission_title', 'mission_creator', 'download_info'):
            self.assertRefused(spec_with(BASE_PB_FULL, game_info=False, **{k: 'x'}), k, '"game_info": true')
            self.assertRefused(spec_with(BASE_PB_FULL, **{k: ''}), k, 'not be empty')
            self.assertRefused(spec_with(BASE_PB_FULL, **{k: '   '}), k, 'spaces only')
            self.assertEqual(errors(spec_with(BASE_PB_FULL, **{k: ' x '})), [])
            self.assertRefused(spec_with(BASE_PB_FULL, **{k: 'a"b'}), k, 'must not hold')
        # the creator is the author unless given: an author with a quote needs one
        self.assertRefused(spec_with(BASE_PB_FULL, author='a"b'), 'mission_creator', 'required')
        self.assertEqual(errors(spec_with(BASE_PB_FULL, author='a"b', mission_creator='ab')), [])
        self.assertEqual(errors(spec_with(BASE_PB_FULL, author='a"b', game_info=False)), [])
        # a refused game_info is neither true nor false: its values are not judged
        self.assertEqual(errors(spec_with(BASE_PB_FULL, game_info='yes', mission_title='')),
                         ['game_info: must be true or false'])

    def test_warning_exe_1000(self):
        for s in (spec_with(BASE_PB, exe='1000'), spec_with(BASE_PB_FULL, exe='1000')):
            w = [x for x in warnings(s) if x != PB_INFO_WARNING]
            self.assertEqual(len(w), 1, w)
            self.assertTrue(w[0].startswith('exe: retail 1.000'), w)
            self.assertIn('Retail 1.000\'s loadMission() never calls setAllowedItems()', cs_gen.build(s, FACTS))
        self.assertEqual(warnings(spec_with(BASE_PB_FULL, exe='1004')), [])

    def test_warning_info_screen(self):
        for s in (BASE_PB, spec_with(BASE_PB, form='minimal'), spec_with(BASE_PB, exe='1000')):
            self.assertEqual(warnings(s).count(PB_INFO_WARNING), 1)
        # the full form writes its own onMissionLoad(): the author or mission_creator, or no Paintball text at all
        for s in (BASE_PB_FULL, spec_with(BASE_PB_FULL, mission_creator='C'), spec_with(BASE_PB_FULL, game_info=False)):
            self.assertNotIn(PB_INFO_WARNING, warnings(s))
            self.assertNotIn('PyRo as', cs_gen.build(s, FACTS))
        path = cs_gen.corpus_file(cs_gen.ROOT, FACTS['libraries']['PBstdLib.cs']['sha256'])
        if os.path.isfile(path):
            self.assertIn('<F2>MISSION:<F0>  $missionname\\n\\n<F2>MISSION CREATOR:<F0> :e: PyRo ', cs_gen.read_text(path))

    def test_head_bans_and_readme_quote(self):
        for s in (BASE_PB, BASE_PB_FULL):
            t = cs_gen.build(s, FACTS)
            self.assertIn('\n// On a dedicated server the bans start with the mission after the first PB map: ', t)
            self.assertIn('In a hosted game they should start with the\n// first map: ', t)
            old = cs_gen.build(spec_with(s, exe='1000'), FACTS)
            self.assertNotIn('the bans start', old)
            for x in (t, old):
                # the readme's line is quoted as it stands, and the remark on its missing quote follows the quotation
                self.assertIn('is add exec("PBstdLib.cs); and you are set.', x)
                self.assertIn('is adding that to your script.\n// (The readme\'s second exec lacks the quote after .cs. '
                              'Write exec("PBstdLib.cs"); as below.)\n', x)

    def test_warning_pb_map_name(self):
        for n in ('PB_Indoor_Arena', 'pb_maniak_city', 'PB_LAND_DOWN_UNDER'):
            s = spec_with(BASE_PB, mission_name=n)
            self.assertEqual(errors(s), [])
            w = [x for x in warnings(s) if x != PB_INFO_WARNING]
            self.assertEqual(len(w), 1, w)
            self.assertTrue(w[0].startswith('mission_name: is the name of one of the six PB maps'), w)
        self.assertEqual(warnings(spec_with(BASE_PB, mission_name='PB_Indoor_Arena2')), [PB_INFO_WARNING])

    @unittest.skipUnless(TABLES, "the corpus's record is not here")
    def test_pb_maps_are_the_containers(self):
        # PB_MAPS is the list of the PB_*.cs files of PB pyros map.zip in the corpus's record, not typed
        import csv
        names = set()
        with open(os.path.join(cs_gen.ROOT, 'corpus', 'sources.csv'), encoding='utf-8', newline='') as f:
            for row in csv.DictReader(f):
                parts = row['path'].split(' :: ')
                if len(parts) >= 2 and parts[-2].endswith('PB pyros map.zip') and parts[-1].startswith('PB_') \
                        and parts[-1].endswith('.cs'):
                    names.add(parts[-1][:-3])
        self.assertEqual(sorted(names), sorted(cs_gen.PB_MAPS))

    def test_minimal_output(self):
        t = cs_gen.build(BASE_PB, FACTS)
        self.assertTrue(t.endswith('\n$missionName = "PB_Test_Arena";\n\nexec("multiplayerStdLib.cs");\n'
                                   'exec("DMstdLib.cs");\nexec("PBstdLib.cs");\n'), t)
        self.assertIn('// Needs PBstdLib.cs (:e: PyRo),\n// not included', t)
        self.assertIn('// 1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504\n', t)
        self.assertIn('// PB Readme.txt says:\n', t)
        self.assertNotIn('function', t.replace('setAllowedItems()', '').replace('vehicle::onAttacked()', ''))
        # the library's one-hit callback is named, not copied
        self.assertNotIn('function vehicle::onAttacked', t)

    def test_full_output_and_defaults(self):
        t = cs_gen.build(BASE_PB_FULL, FACTS)
        self.assertIn('   $server::TeamPlay = false;\n   $server::AllowDeathmatch = true;\n   $server::AllowTeamPlay = true;\n', t)
        self.assertIn('   $server::disableTeamYellow = true;\n   $server::disableTeamPurple = true;\n}\n', t)
        self.assertIn('function onMissionStart()\n{\n   marsSounds();\n}\n', t)
        self.assertIn('   cdAudioCycle("Purge", "Terror", "Watching");\n   setGameInfo("<F2>GAME TYPE:<F0>  Paintball\\n\\n'
                      '<F2>MISSION:<F0>  Test Arena\\n\\n<F2>MISSION CREATOR:<F0> test \\n\\n<F2>RULES:<F0>', t)
        self.assertNotIn('DOWNLOAD INFO', t)
        self.assertNotIn('set TeamPlay TRUE', t)
        self.assertNotIn('function vehicle::onAttacked', t)
        t = cs_gen.build(spec_with(BASE_PB_FULL, team_play=True, download_info='At example.org'), FACTS)
        self.assertIn('   $server::TeamPlay = true;\n', t)
        self.assertIn('set TeamPlay TRUE and the teams', t)
        self.assertIn('kills \\n <F0>\\n\\n<F2>DOWNLOAD INFO:<F0>\\n\\nAt example.org");\n}\n', t)
        t = cs_gen.build(spec_with(BASE_PB_FULL, game_info=False), FACTS)
        self.assertTrue(t.endswith('function onMissionLoad()\n{\n   cdAudioCycle("Purge", "Terror", "Watching");\n}\n'), t)

    def test_key_order_and_line_ends(self):
        s = spec_with(BASE_PB_FULL, team_play=True, mission_title='T', mission_creator='C', download_info='D')
        rev = dict(reversed(list(s.items())))
        self.assertEqual(cs_gen.build(s, FACTS), cs_gen.build(rev, FACTS))
        lf = cs_gen.build(s, FACTS)
        self.assertEqual(cs_gen.build(spec_with(s, line_end='crlf'), FACTS), lf.replace('\n', '\r\n'))

    def test_vectors_cover_every_key(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'paintball_map' and not errors(spec):
                used.update(spec)
        self.assertEqual(set(cs_gen.PB_KEYS) | set(cs_gen.COMMON_KEYS), used)
# ==== kind paintball_map: end ====

# ==== kind cnh_map: start ====
BASE_CNH = {'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH_Test_Map',
            'bases': [{'trigger': 'MissionGroup\\B1\\trigger', 'name': 'Alpha Base'}]}


class CnHMap(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def base(self, **kw):
        b = {'trigger': 'MissionGroup\\B1\\trigger', 'name': 'Alpha Base'}
        b.update(kw)
        return spec_with(BASE_CNH, bases=[b])

    def test_registered(self):
        self.assertIn('cnh_map', cs_gen.KINDS)
        self.assertEqual(['CnHStdLib.cs'], cs_gen.KIND_LIBRARIES['cnh_map'])
        lib = FACTS['libraries']['CnHStdLib.cs']
        self.assertEqual(('v1.003', 'Orogogus', '6/3/00'), (lib['version'], lib['authors'], lib['date']))
        self.assertTrue(lib['sha256'].startswith('778d509c'))
        names = [f[0].lower() for f in lib['functions']]
        for fn in ('capture::trigger::onenter', 'givespoils', 'capturescore', 'setrules', 'initscoreboard'):
            self.assertIn(fn, names)

    def test_base_spec_builds_with_defaults(self):
        self.assertEqual(errors(BASE_CNH), [])
        self.assertEqual(warnings(BASE_CNH), [])
        t = cs_gen.build(BASE_CNH, FACTS)
        # the library's head, then the map: $missionName before the two exec() lines, in that order
        self.assertIn('// Needs CnHStdLib.cs v1.003 (Orogogus, 6/3/00),\n', t)
        # the library's instruction quoted whole (lines 30-36), then our pointer after a separator
        self.assertIn('// CnHStdLib.cs says:\n// In the .cs file for your map, you must include a line to run this file, '
                      'i.e.\n//\n// exec("CnHStdLib.cs");\n//\n// and also you must specify the paths of the various '
                      'pad triggers.  These must\n// have a script class of Capture, and the path specification should '
                      'follow\n// this format:\n//\n// That format is the onMissionStart() below', t)
        self.assertLess(t.index('\n$missionName = "CnH_Test_Map";'), t.index('\nexec("multiplayerStdLib.cs");'))
        self.assertLess(t.index('\nexec("multiplayerStdLib.cs");'), t.index('\nexec("CnHStdLib.cs");'))
        # yellow and purple, deathmatch allowed (the most common CnH form), the disable lines the opposite
        self.assertIn('   $server::TeamPlay = true;\n   $server::AllowDeathmatch = true;\n   $server::AllowTeamPlay = true;\n', t)
        self.assertIn('   $server::AllowTeamYellow = true;\n   $server::AllowTeamPurple = true;\n', t)
        self.assertIn('   $server::disableTeamRed = true;\n', t)
        # one block, the fixed fields, the defaults 60 and 10, .spoils the list's length
        for line in ('  %capture1 = getObjectId("MissionGroup\\\\B1\\\\trigger");', '  %capture1.timeToCapture = 5;',
                     '  %capture1.timeCounted = 0;', '  %capture1.lastVehicle = 0;', '  %capture1.owner = 0;',
                     '  %capture1.secondsToHold = 60;', '  %capture1.heldFor = 0;', '  %capture1.name = "Alpha Base";',
                     '  %capture1.points = 10;', '  %capture1.zen = 1;', '  %capture1.spoils = 0;'):
            self.assertIn(line + '\n', t)
        self.assertNotIn('onMissionLoad', t)
        self.assertNotIn('Sounds();', t)

    def test_setDefaultMissionOptions_is_map_scripts_team_form(self):
        """The function is the bytes map_script writes for a team deathmatch with the same teams."""
        for teams, adm in ((['yellow', 'purple'], True), (['red', 'blue', 'yellow', 'purple'], False), (['red', 'blue', 'purple'], True)):
            t = cs_gen.build(spec_with(BASE_CNH, teams=teams, allow_deathmatch=adm), FACTS)
            m = cs_gen.build({'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_X',
                              'teams': teams, 'allow_deathmatch': adm}, FACTS)
            f = lambda s: s[s.index('function setDefaultMissionOptions()'):s.index('}', s.index('function setDefaultMissionOptions()')) + 1]
            self.assertEqual(f(m), f(t))

    def test_blocks_spoils_and_sounds(self):
        spec = spec_with(BASE_CNH, planet_sound='temperate', weather_sounds=['storm', 'wind'], music=['SS3', 'Newtech'],
                         bases=[{'trigger': 'MissionGroup\\Bases\\Alpha\\trigger', 'name': 'Alpha Base', 'points': 20,
                                 'seconds_to_hold': 30, 'spoils': ['MissionGroup\\Bases\\Alpha\\T1', 'MissionGroup\\Bases\\Alpha\\nav']},
                                {'trigger': 'MissionGroup\\B2\\trigger', 'name': 'Bravo Base'}])
        t = cs_gen.build(spec, FACTS)
        self.assertIn('  %capture1.spoils = 2;\n  %capture1.spoil[0] = "MissionGroup\\\\Bases\\\\Alpha\\\\T1";\n'
                      '  %capture1.spoil[1] = "MissionGroup\\\\Bases\\\\Alpha\\\\nav";\n\n  %capture2 = getObjectId(', t)
        self.assertIn('  %capture1.secondsToHold = 30;\n', t)
        self.assertIn('  %capture1.points = 20;\n', t)
        self.assertIn('  %capture2.spoils = 0;\n\n  temperateSounds();\n  stormSounds();\n  windSounds();\n}\n', t)
        self.assertIn('function onMissionLoad()\n{\n   cdAudioCycle("SS3", "Newtech");\n}\n', t)
        self.assertLess(t.index('function onMissionStart()'), t.index('function onMissionLoad()'))

    def test_refusals(self):
        self.assertRefused(spec_with(BASE_CNH, mission_name=None), 'mission_name', 'required')
        self.assertRefused(spec_with(BASE_CNH, mission_name='DM_X'), 'mission_name', 'CnH_')
        self.assertRefused(spec_with(BASE_CNH, mission_name='CnH X'), 'mission_name', 'letters, digits')
        self.assertRefused(spec_with(BASE_CNH, teams=['yellow']), 'teams', 'at least 2 teams')
        self.assertRefused(spec_with(BASE_CNH, allow_deathmatch=1), 'allow_deathmatch', 'true or false')
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_CNH, music=['gnosh'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_CNH, music=['gnosh']))), warnings(spec_with(BASE_CNH, music=['gnosh'])))
        self.assertRefused(spec_with(BASE_CNH, planet_sound='rain'), 'planet_sound', 'is not one of')
        self.assertRefused(spec_with(BASE_CNH, weather_sounds='wind'), 'weather_sounds', 'list')
        self.assertRefused(spec_with(BASE_CNH, weather_sounds=['WIND']), 'weather_sounds', 'the case matters')
        self.assertRefused(spec_with(BASE_CNH, weather_sounds=['wind', 'wind']), 'weather_sounds', 'twice')
        self.assertRefused(spec_with(BASE_CNH, bases=None), 'bases', 'required')
        self.assertRefused(spec_with(BASE_CNH, bases=[]), 'bases', 'at least one')
        self.assertRefused(spec_with(BASE_CNH, bases=['x']), 'bases item 1', 'object')
        self.assertRefused(self.base(owner='YELLOW'), 'bases item 1.owner', 'not a key')
        self.assertRefused(self.base(name=''), 'bases item 1.name', 'empty')
        self.assertRefused(self.base(name='a"b'), 'bases item 1.name', 'plain text')
        self.assertRefused(self.base(points=-1), 'bases item 1.points', 'whole number from 0')
        self.assertRefused(self.base(seconds_to_hold=0), 'bases item 1.seconds_to_hold', 'whole number from 1')
        self.assertRefused(self.base(seconds_to_hold=1.5), 'bases item 1.seconds_to_hold', 'whole number from 1')
        self.assertRefused(self.base(trigger='MissionGroup/B1/trigger'), 'bases item 1.trigger', 'in place of /')
        self.assertRefused(self.base(trigger='MissionGroup\\B"1'), 'bases item 1.trigger', 'without "')
        self.assertRefused(self.base(name='   '), 'bases item 1.name', 'only spaces')
        self.assertRefused(self.base(trigger='B1\\trigger'), 'bases item 1.trigger', 'start with MissionGroup')
        self.assertRefused(self.base(trigger='MissionGroup\\\\B1'), 'bases item 1.trigger', 'empty name')
        self.assertRefused(self.base(trigger='MissionGroup\\B1\\'), 'bases item 1.trigger', 'empty name')
        self.assertRefused(self.base(spoils='MissionGroup\\B1\\T1'), 'bases item 1.spoils', 'list')
        # a spoil named twice is given twice (giveSpoils() breaks nothing): not refused, no warning
        twice = self.base(spoils=['MissionGroup\\B1\\T1', 'MISSIONGROUP\\B1\\T1'])
        self.assertEqual((errors(twice), warnings(twice)), ([], []))
        two = spec_with(BASE_CNH, bases=[{'trigger': 'MissionGroup\\B1\\trigger', 'name': 'A'},
                                         {'trigger': 'MissionGroup\\b1\\Trigger', 'name': 'B'}])
        self.assertRefused(two, 'bases item 2.trigger', 'an earlier base')
        # the map_script keys that are not this kind's
        self.assertRefused(spec_with(BASE_CNH, game_type='tdm'), 'game_type', 'not a key')
        self.assertRefused(spec_with(BASE_CNH, weather_sound='wind'), 'weather_sound', 'not a key')

    def test_four_teams_and_whole_numbers(self):
        spec = spec_with(self.base(points=15.0, seconds_to_hold=9e1), teams=['red', 'blue', 'yellow', 'purple'])
        t = cs_gen.build(spec, FACTS)
        self.assertIn('  %capture1.points = 15;\n  %capture1.zen = 1;\n', t)
        self.assertIn('  %capture1.secondsToHold = 90;\n', t)
        self.assertNotIn('disableTeam', t)

    def test_key_order_and_line_ends(self):
        spec = spec_with(BASE_CNH, music=['Purge'], planet_sound='mars', teams=['red', 'blue'])
        rev = {k: spec[k] for k in reversed(list(spec))}
        self.assertEqual(cs_gen.build(spec, FACTS), cs_gen.build(rev, FACTS))
        crlf = cs_gen.build(spec_with(spec, line_end='crlf'), FACTS)
        self.assertEqual(crlf, cs_gen.build(spec, FACTS).replace('\n', '\r\n'))

    def test_vectors(self):
        names = [v[0] for v in cs_gen.VECTORS if v[0].startswith('ch')]
        for want in ('ch01_minimal', 'ch02_full', 'ch03_crlf'):
            self.assertIn(want, names)
        full = [v[1] for v in cs_gen.VECTORS if v[0] == 'ch02_full'][0]
        self.assertEqual(set(cs_gen.COMMON_KEYS) | set(cs_gen.CNH_KEYS), set(full))
        keys = set()
        for b in full['bases']:
            keys |= set(b)
        self.assertEqual(set(cs_gen.CNH_BASE_KEYS), keys)
# ==== kind cnh_map: end ====

# ==== kind nasherc_map: start ====
ROOT_NA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NA_CP = {'x': '968.682', 'y': '142.599', 'z': '96.2706', 'rot': '0'}
BASE_NA = {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_Test', 'track_name': 'Test Speedway',
           'checkpoint1': NA_CP, 'checkpoint2': NA_CP}


class NashercMap(unittest.TestCase):
    def refused(self, spec, key, words):
        errs = errors(spec)
        self.assertTrue([e for e in errs if e.startswith(key + ':') and words in e],
                        'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base_builds_without_warnings(self):
        self.assertEqual(cs_gen.check(BASE_NA, FACTS), {'errors': [], 'warnings': []})

    def test_keys(self):
        self.assertEqual(cs_gen.KIND_KEYS['nasherc_map'], sorted(cs_gen.KIND_KEYS['nasherc_map']))
        self.assertEqual(cs_gen.KIND_LIBRARIES['nasherc_map'], ['NASHERCstdLib.cs'])
        self.assertIn('nasherc_map', cs_gen.KINDS)
        self.refused(spec_with(BASE_NA, lap_count=5), 'lap_count', 'not a key')
        self.refused(spec_with(BASE_NA, game_type='dm'), 'game_type', 'not a key')
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'nasherc_map' and not errors(spec):
                used.update(spec)
        self.assertEqual(set(cs_gen.NA_KEYS) - used, set())

    def test_defaults(self):
        t = cs_gen.build(BASE_NA, FACTS)
        self.assertIn('$Series = "Winston Cup";  //Series name\n$SeriesAbbreviation = "WC";', t)
        self.assertIn('$missionCreator = "test";\n' + cs_gen.NA_DOWNLOAD + '\n', t)
        self.assertIn('// TRACK CREATOR: test\n', t)
        self.assertIn('function NashercOnMissionStart()\n{\n   //Blank function\n}', t)
        self.assertIn('function NashercOnMissionLoad()\n{\n   //Blank function\n}', t)
        self.assertEqual(t.count('//Blank function'), 15)       # the two of sound and music, and the 13 others

    def test_order_of_the_form(self):
        """The three exec() lines in the maps' order, every value after them, the checkpoints in x, y, z, rot."""
        t = cs_gen.build(spec_with(BASE_NA, sounds=['temperate'], music=['CloudBurst']), FACTS)
        order = ['// Needs NASHERCstdLib.cs 2.0 (Com. Sentinal [M.I.B.]', '// FILENAME: RACE_WC_Test.cs',
                 'exec("multiplayerStdLib.cs");\nexec("DMstdLib.cs");\nexec("NASHERCstdLib.cs");',
                 '$missionName = "Test Speedway"; //Track Name', '$Series =', '$missionCreator =', '$downloadMessage =',
                 '$checkpoint1x = 968.682; //', '$checkpoint1y = 142.599;  //', '$checkpoint1z', '$checkpoint1rot = 0;  //',
                 '$checkpoint2x = 968.682;  //', '$checkpoint2rot', '//Making a custom NASHERC RaceTrack',
                 'function NashercOnMissionStart()\n{\n   temperateSounds();\n}',
                 'function NashercOnMissionLoad()\n{\n   cdAudioCycle("CloudBurst");\n}',
                 'function NashercPlayerOnAdd(%player)', 'function NashercVehicleOnDestroyed(%destroyed, %destroyer)',
                 '//Extra optional functions (for advanced scripters)', 'function NashercOnStartCountdown()',
                 'function NashercPitRoadOnLeave(%trigger, %vehicleId)\n{\n   //Blank function\n}\n']
        at = -1
        for o in order:
            n = t.find(o)
            self.assertGreater(n, at, o)
            at = n
        self.assertTrue(t.endswith('}\n'))

    def test_series_and_prefix(self):
        for series, abbr in cs_gen.NA_SERIES:
            s = spec_with(BASE_NA, series=series, file_name='RACE_' + abbr + '_Test')
            self.assertEqual(errors(s), [], series)
            self.assertIn('$SeriesAbbreviation = "' + abbr + '";', cs_gen.build(s, FACTS))
        self.assertEqual(errors(spec_with(BASE_NA, file_name='race_wc_test')), [])
        self.refused(spec_with(BASE_NA, series='Busch'), 'file_name', 'RACE_BSH_<track>')
        self.refused(spec_with(BASE_NA, file_name='RACE_WC_'), 'file_name', 'secondary prefix')
        self.refused(spec_with(BASE_NA, file_name='WC_Test'), 'file_name', 'secondary prefix')
        self.refused(spec_with(BASE_NA, file_name='RACE_WC_A-B'), 'file_name', 'letters, digits and _')
        self.refused(spec_with(BASE_NA, series='Tank'), 'series', 'is not one of')     # RACE_TK_Phoenix's error
        self.refused(spec_with(BASE_NA, series='busch'), 'series', 'the case matters')
        # a refused series: no prefix refusal beside it
        self.assertFalse([e for e in errors(spec_with(BASE_NA, series='Tank')) if e.startswith('file_name')])

    def test_coordinates_are_text_written_as_given(self):
        for good in ('0', '-0', '76', '-114.6', '193.84', '007', '96.2706'):
            s = spec_with(BASE_NA, checkpoint2={'x': good, 'y': '1', 'z': '1', 'rot': good})
            self.assertEqual(errors(s), [], good)
            self.assertIn('$checkpoint2x = ' + good + ';  //Checkpoint #2 x coordinate\n', cs_gen.build(s, FACTS))
            self.assertIn('$checkpoint2rot = ' + good + ';  //Checkpoint #2 rotation coordinate (degrees)\n',
                          cs_gen.build(s, FACTS))
        for bad in ('', '-', '1.', '.5', '+1', '1e3', '1,5', ' 1', '1 ', '--1', '1.2.3', 'NaN', '\u0661'):
            self.refused(spec_with(BASE_NA, checkpoint1={'x': bad, 'y': '1', 'z': '1', 'rot': '1'}),
                         'checkpoint1.x', 'must be a decimal number')
        self.refused(spec_with(BASE_NA, checkpoint1={'x': 968.682, 'y': '1', 'z': '1', 'rot': '1'}),
                     'checkpoint1.x', 'must be text')
        self.refused(spec_with(BASE_NA, checkpoint1={'x': '1', 'y': '1', 'z': '1'}), 'checkpoint1.rot', 'is required')
        self.refused(spec_with(BASE_NA, checkpoint1={'x': '1', 'y': '1', 'z': '1', 'rot': '1', 'r': '1'}),
                     'checkpoint1.r', 'not a key')
        self.refused(spec_with(BASE_NA, checkpoint2=None), 'checkpoint2', 'is required')
        self.refused(spec_with(BASE_NA, checkpoint2='1 2 3 4'), 'checkpoint2', 'must be an object')
        # a refusal never repeats the number given
        for e in errors(spec_with(BASE_NA, checkpoint1={'x': 12345.5, 'y': '98765x', 'z': '1', 'rot': '1'})):
            self.assertNotIn('12345', e)
            self.assertNotIn('98765', e)

    def test_texts(self):
        self.refused(spec_with(BASE_NA, track_name=None), 'track_name', 'is required')
        self.refused(spec_with(BASE_NA, track_name=''), 'track_name', 'other than a space')
        self.refused(spec_with(BASE_NA, track_name='   '), 'track_name', 'other than a space')
        self.refused(spec_with(BASE_NA, track_name='a"b'), 'track_name', 'must not hold')
        self.refused(spec_with(BASE_NA, mission_creator=''), 'mission_creator', 'must not be empty')
        self.refused(spec_with(BASE_NA, mission_creator='a\\b'), 'mission_creator', 'must not hold')
        self.refused(spec_with(BASE_NA, author='Gen. "Q"'), 'mission_creator', 'is required when author holds')
        self.assertEqual(errors(spec_with(BASE_NA, author='Gen. "Q"', mission_creator='Gen. Q')), [])
        self.refused(spec_with(BASE_NA, download_message='a"b'), 'download_message', 'must not hold')
        self.refused(spec_with(BASE_NA, download_message=''), 'download_message', 'other than a space')
        self.refused(spec_with(BASE_NA, download_message='  '), 'download_message', 'other than a space')
        # a text of the map's own is added after the maps' line, which still reads $missionCreator (FartWay's form)
        t = cs_gen.build(spec_with(BASE_NA, mission_creator='Maker', download_message='Have fun.'), FACTS)
        self.assertIn('$missionCreator = "Maker";\n' + cs_gen.NA_DOWNLOAD_HEAD + ' Have fun.";\n', t)
        self.assertIn('" @ $missionCreator @ "', t)
        self.assertIn('// TRACK CREATOR: Maker\n', t)

    def test_sounds_and_music(self):
        t = cs_gen.build(spec_with(BASE_NA, sounds=['earthquake', 'titan'], music=['NewTech', 'gnash']), FACTS)
        self.assertIn('   earthquakeSounds();\n   titanSounds();\n', t)
        self.assertIn('   cdAudioCycle("NewTech", "gnash");\n', t)       # written as given (cdAudioTracks.cs: Newtech)
        self.refused(spec_with(BASE_NA, sounds=[]), 'sounds', 'one or two')
        self.refused(spec_with(BASE_NA, sounds=['mars', 'wind', 'ice']), 'sounds', 'one or two')
        self.refused(spec_with(BASE_NA, sounds='mars'), 'sounds', 'one or two')
        self.refused(spec_with(BASE_NA, sounds=['Mars']), 'sounds', 'the case matters')
        self.refused(spec_with(BASE_NA, sounds=['mars', 'mars']), 'sounds', 'named twice')
        self.refused(spec_with(BASE_NA, sounds=['rain']), 'sounds', 'is not a sound')
        self.refused(spec_with(BASE_NA, sounds=[3]), 'sounds', 'is not a sound')
        self.refused(spec_with(BASE_NA, music=[]), 'music', 'at least one')
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_NA, music=['Nope'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_NA, music=['Nope']))), warnings(spec_with(BASE_NA, music=['Nope'])))
        self.refused(spec_with(BASE_NA, music=['Gnash', 'gnash']), 'music', 'named twice')
        # one planet sound and one weather sound, in either order (the maps' pairs)
        for pair in (['temperate', 'storm'], ['wind', 'desert'], ['earthquake', 'titan']):
            self.assertEqual(errors(spec_with(BASE_NA, sounds=pair)), [], pair)
        self.refused(spec_with(BASE_NA, sounds=['mars', 'ice']), 'sounds', 'two planet sounds')
        self.refused(spec_with(BASE_NA, sounds=['storm', 'wind']), 'sounds', 'two weather sounds')

    def test_line_ends_and_key_order(self):
        s = spec_with(BASE_NA, line_end='crlf', sounds=['moon'])
        t = cs_gen.build(s, FACTS)
        self.assertEqual(t.count('\r\n'), t.count('\n'))
        self.assertTrue(t.endswith('}\r\n') and not t.endswith('\r\n\r\n'))
        rev = {}
        for k in reversed(sorted(s)):
            rev[k] = s[k]
        self.assertEqual(cs_gen.build(rev, FACTS), t)

    @unittest.skipUnless(TABLES, 'the corpus copy of NASHERCstdLib.cs is not here')
    def test_constants_match_the_library(self):
        """The series and the hooks typed in PART 1 are those of the pinned library's own text."""
        sha = FACTS['libraries']['NASHERCstdLib.cs']['sha256']
        path = os.path.join(ROOT_NA, 'corpus', 'files', sha[:2], sha + '.cs')
        with open(path, 'rb') as f:
            lib = f.read().decode('latin-1')
        for series, abbr in cs_gen.NA_SERIES:
            self.assertIn('$Series == "' + series + '"', lib, series)
            self.assertIn('"' + series + '" & "' + abbr + '"', lib, abbr)
        for name, params in cs_gen.NA_HOOKS + cs_gen.NA_EXTRA_HOOKS:
            self.assertIn('function ' + name + '(' + params + ')', lib, name)

    def test_library_facts(self):
        lib = FACTS['libraries']['NASHERCstdLib.cs']
        self.assertEqual(lib['sha256'], 'a94b613f78ddd1fa3097a6652abb7ac4134b2053dec352ae1c00b2f904624cdd')
        self.assertEqual([lib['version'], lib['authors']], ['2.0', 'Com. Sentinal [M.I.B.]'])
        fns = [f[0].lower() for f in lib['functions']]
        for f in ('nashercplayeronadd', 'nashercpitroadonleave', 'startrace', 'setdefaultmissionitems'):
            self.assertIn(f, fns)
# ==== kind nasherc_map: end ====

# ==== kind hunter_map: start ====
BASE_HUNTER = {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT_Test', 'planet_sound': 'pluto',
               'music': ['Purge', 'Newtech', 'SS4', 'SS3']}
PADS = {'heal_rate': 100, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 90}


class HunterMap(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base_builds_without_warnings(self):
        self.assertEqual(cs_gen.check(BASE_HUNTER, FACTS), {'errors': [], 'warnings': []})

    def test_required(self):
        for k in ('mission_name', 'planet_sound', 'music'):
            self.assertRefused(spec_with(BASE_HUNTER, **{k: None}), k, 'is required')

    def test_name(self):
        self.assertRefused(spec_with(BASE_HUNTER, mission_name='DM_Hunter'), 'mission_name', 'HUNT_')
        self.assertRefused(spec_with(BASE_HUNTER, mission_name='hunt_'), 'mission_name', 'a name after it')
        self.assertEqual(errors(spec_with(BASE_HUNTER, mission_name='HUNT_X')), [])
        self.assertRefused(spec_with(BASE_HUNTER, mission_name='HUNT My Map'), 'mission_name', 'letters, digits')
        self.assertRefused(spec_with(BASE_HUNTER, mission_name='HUNT_"x'), 'mission_name', 'must not hold')
        self.assertEqual(errors(spec_with(BASE_HUNTER, mission_name='hunt_lower')), [])

    def test_values(self):
        self.assertRefused(spec_with(BASE_HUNTER, greed_enabled='yes'), 'greed_enabled', 'true or false')
        self.assertRefused(spec_with(BASE_HUNTER, hoard_enabled=1), 'hoard_enabled', 'true or false')
        self.assertRefused(spec_with(BASE_HUNTER, teams=['red']), 'teams', 'at least 2 teams')
        self.assertRefused(spec_with(BASE_HUNTER, teams=['red', 'red']), 'teams', 'named twice')
        self.assertRefused(spec_with(BASE_HUNTER, planet_sound='Pluto'), 'planet_sound', 'the case matters')
        self.assertRefused(spec_with(BASE_HUNTER, music=[]), 'music', 'at least one track')
        # a name stock 1.004's cdAudioTracks.cs does not register is warned, not refused (OV_Anvil.cs: "SS2")
        self.assertEqual(errors(spec_with(BASE_HUNTER, music=['Nope'])), [])
        self.assertTrue(any(w.startswith('music:') and 'not a track name of the stock 1.004' in w
                            for w in warnings(spec_with(BASE_HUNTER, music=['Nope']))), warnings(spec_with(BASE_HUNTER, music=['Nope'])))
        self.assertEqual(errors(spec_with(BASE_HUNTER, music=['gnash', 'ss4'])), [])

    def test_pads(self):
        self.assertRefused(spec_with(BASE_HUNTER, pads=5), 'pads', 'must be an object')
        p = dict(PADS)
        del p['zen_wait_time']
        self.assertRefused(spec_with(BASE_HUNTER, pads=p), 'pads.zen_wait_time', 'is required')
        self.assertRefused(spec_with(BASE_HUNTER, pads=dict(PADS, ammo_rate=-1)), 'pads.ammo_rate', 'whole number')
        self.assertRefused(spec_with(BASE_HUNTER, pads=dict(PADS, extra=1)), 'pads.extra', 'not a key')

    def test_keys_of_other_kinds_refused(self):
        for k, v in (('game_type', 'dm'), ('weather_sound', 'wind'), ('disable_teams', []), ('hostname', 'X')):
            self.assertRefused(spec_with(BASE_HUNTER, **{k: v}), k, 'not a key')

    def test_defaults(self):
        t = cs_gen.build(BASE_HUNTER, FACTS)
        self.assertIn('\n$GreedEnabled = false;      //Whether game run under greed mode\n'
                      '$HoardEnabled = false;      //Whether game run under hoard mode\n\n'
                      'exec("multiplayerStdLib.cs");\nexec("HunterStdLib.cs");\n\nfunction setDefaultMissionOptions()\n', t)
        self.assertIn('   $server::TeamPlay = false;\n   $server::AllowDeathmatch = true;\n   $server::AllowTeamPlay = true;\n', t)
        self.assertIn('   $server::AllowTeamPurple = true;\n}\n', t)
        self.assertNotIn('disableTeam', t)
        self.assertNotIn('onMissionStart', t)
        self.assertNotIn('$padWaitTime', t)
        self.assertTrue(t.endswith('function onMissionLoad()\n{\n   plutoSounds();\n'
                                   '   cdAudioCycle("Purge", "Newtech", "SS4", "SS3");\n}\n'))

    def test_switches_true(self):
        t = cs_gen.build(spec_with(BASE_HUNTER, greed_enabled=True, hoard_enabled=True), FACTS)
        self.assertIn('$GreedEnabled = true;       //Whether game run under greed mode\n', t)
        self.assertIn('$HoardEnabled = true;       //Whether game run under hoard mode\n', t)

    def test_teams_and_disable_lines(self):
        t = cs_gen.build(spec_with(BASE_HUNTER, teams=['purple', 'blue']), FACTS)
        self.assertIn('   // what can the client choose for a team\n   $server::AllowTeamRed = false;\n'
                      '   $server::AllowTeamBlue = true;\n   $server::AllowTeamYellow = false;\n'
                      '   $server::AllowTeamPurple = true;\n\n   // what can the server admin choose for available teams\n'
                      '   $server::disableTeamRed = true;\n   $server::disableTeamBlue = false;\n'
                      '   $server::disableTeamYellow = true;\n   $server::disableTeamPurple = false;\n}\n', t)

    def test_head_names_the_pad_triggers(self):
        note = ('\n// The .mis needs triggers of script class ZenHeal, ZenAmmo or ZenAll: the pad functions below run\n'
                '// only for those.\n// HunterStdLib.cs says:\n')
        self.assertIn(note, cs_gen.build(spec_with(BASE_HUNTER, pads=PADS), FACTS))
        self.assertNotIn('ZenHeal', cs_gen.build(BASE_HUNTER, FACTS))

    def test_pads_after_the_execs(self):
        """multiplayerStdLib.cs sets $padWaitTime and $zenWaitTime when it runs: the values come after both execs."""
        t = cs_gen.build(spec_with(BASE_HUNTER, pads=PADS), FACTS)
        self.assertLess(t.index('exec("HunterStdLib.cs");'), t.index('$padWaitTime = 45;'))
        self.assertIn('$zenWaitTime = 90;          //Zen Pad recharge time, in seconds\n', t)
        # all three pads recharge after $padWaitTime, as in stock DM_Heavens_Peak.cs; nothing the map writes reads
        # $zenWaitTime (the library's rules text and stock multiplayerStdLib.cs's team Zen pads do)
        self.assertNotIn('$zenWaitTime, true);', t)
        self.assertEqual(t.count(', $padWaitTime, true);'), 3)
        self.assertEqual(t.count('::trigger::onEnter('), 3)
        self.assertEqual(t.count('::trigger::onContact('), 3)
        self.assertIn('   Zen::work(%this, %object, $healRate, $ammoRate, $padWaitTime, true);\n}\n', t)

    def test_key_order_and_line_ends(self):
        spec = spec_with(BASE_HUNTER, pads=PADS, teams=['red', 'blue'], greed_enabled=True)
        rev = dict(reversed(list(spec.items())))
        self.assertEqual(cs_gen.build(spec, FACTS), cs_gen.build(rev, FACTS))
        lf = cs_gen.build(spec, FACTS)
        self.assertEqual(cs_gen.build(spec_with(spec, line_end='crlf'), FACTS), lf.replace('\n', '\r\n'))

    def test_head_names_both_libraries(self):
        t = cs_gen.build(BASE_HUNTER, FACTS)
        hl = FACTS['libraries']['HunterStdLib.cs']
        tl = FACTS['libraries']['TrigonometryStdLib.cs']
        self.assertEqual(hl['sha256'], 'da56ce2d85a61dd716d8aade46b73ebf64092300521089b6d30536816ab2625a')
        self.assertEqual(hl['authors'], 'dun_Starscaper')
        self.assertIsNone(hl['version'])                                      # the file names no version
        self.assertIn('// Needs HunterStdLib.cs (dun_Starscaper, ' + hl['date'] + '),\n', t)
        self.assertIsNone(tl['date'])
        self.assertIn('\n// ' + hl['sha256'] + '\n', t)
        self.assertIn('\n// ' + tl['sha256'] + '\n', t)
        self.assertIn('TrigonometryStdLib.cs ' + tl['version'] + '\n// (' + tl['authors'] + ')', t)
        self.assertEqual(t.split('\n')[:4], cs_gen.build(BASE_MAP, FACTS).split('\n')[:4])

    @unittest.skipUnless(TABLES, 'the corpus copy of HunterStdLib.cs is not here')
    def test_quoted_lines_are_the_librarys_own(self):
        lib = FACTS['libraries']['HunterStdLib.cs']
        text = cs_gen.read_text(cs_gen.corpus_file(cs_gen.ROOT, lib['sha256']))
        lines = text.split('\n')
        for q in cs_gen.HUNTER_SAYS_SWITCHES + cs_gen.HUNTER_SAYS_MAP:
            self.assertIn(q, lines)
        # the values the head names are those of the library's own text
        self.assertIn('//Code by ' + lib['authors'], lines)
        self.assertIn('//Last modified ' + lib['date'], lines)

    def test_every_hunter_key_in_a_vector_that_builds(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'hunter_map' and not errors(spec):
                for k, v in spec.items():
                    used.add(k)
                    if isinstance(v, dict):
                        used.update(k + '.' + kk for kk in v)
        want = set(cs_gen.COMMON_KEYS) | set(cs_gen.HUNTER_KEYS) | {'pads.' + k for k in cs_gen.PAD_KEYS}
        self.assertEqual(want - used, set())

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean_with_the_library_known(self):
        specs = [spec_with(BASE_HUNTER, exe='1000', teams=['red', 'yellow'], planet_sound='ice', music=['SS1']),
                 spec_with(BASE_HUNTER, pads=PADS, greed_enabled=True, planet_sound='titan')]
        with tempfile.TemporaryDirectory() as d:
            lib = os.path.join(d, 'HunterStdLib.csv')
            with open(lib, 'w', encoding='ascii', newline='') as f:
                f.write('name,params,file,calls\n')
                for fn, n in FACTS['libraries']['HunterStdLib.cs']['functions']:
                    f.write('%s,%d,HunterStdLib.cs,\n' % (fn, n))
            for i, s in enumerate(specs):
                p = os.path.join(d, 'h%d.cs' % i)
                with open(p, 'wb') as f:
                    f.write(cs_gen.build(s, FACTS).encode('ascii'))
                for exe in cs_gen.LINT_EXES:
                    err, msgs = cs_gen.lint_file(p, exe, False, None, [lib])
                    self.assertIsNone(err)
                    self.assertEqual(msgs, [], p)
# ==== kind hunter_map: end ====

# ==== kind campaign_definition: start ====
BASE_CAMPAIGN = {'kind': 'campaign_definition', 'author': A, 'name': 'Test Campaign', 'cur_mission': 'tc1',
                 'cur_date': 28300101}


class CampaignDefinition(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        hit = [e for e in errs if e.startswith(key + ':') and words in e]
        self.assertTrue(hit, 'no refusal of %s with %r in %r' % (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base_builds_without_warnings(self):
        self.assertEqual(cs_gen.check(BASE_CAMPAIGN, FACTS), {'errors': [], 'warnings': []})

    def test_registered(self):
        self.assertIn('campaign_definition', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['campaign_definition'], [])

    def test_required(self):
        for k in ('name', 'cur_mission', 'cur_date'):
            self.assertRefused(spec_with(BASE_CAMPAIGN, **{k: None}), k, 'required')

    def test_unknown_and_other_kinds_keys(self):
        self.assertRefused(spec_with(BASE_CAMPAIGN, nextMission='tc2'), 'nextMission', 'not a key')
        self.assertRefused(spec_with(BASE_CAMPAIGN, mission_name='DM_X'), 'mission_name', 'not a key')

    def test_mission_name(self):
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_mission=''), 'cur_mission', 'must not be empty')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_mission='tc1.cs'), 'cur_mission', 'no .cs or .mis')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_mission='TC1.MIS'), 'cur_mission', 'no .cs or .mis')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_mission='tc 1'), 'cur_mission', 'letters, digits and _')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_mission='a\\b'), 'cur_mission', 'must not hold')

    def test_numbers(self):
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_date=100000000), 'cur_date', 'from 0 to 99999999')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_date=-1), 'cur_date', 'whole number')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_date=2828.1002), 'cur_date', 'whole number')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cur_date=True), 'cur_date', 'whole number')
        self.assertRefused(spec_with(BASE_CAMPAIGN, tech_level=0), 'tech_level', 'from 1 to 10')
        self.assertRefused(spec_with(BASE_CAMPAIGN, tech_level=11), 'tech_level', 'from 1 to 10')
        self.assertEqual(errors(spec_with(BASE_CAMPAIGN, cur_date=99999999.0, tech_level=10.0)), [])
        for e in errors(spec_with(BASE_CAMPAIGN, cur_date=123456789, tech_level=77)):
            self.assertNotIn('123456789', e)
            self.assertNotIn('77', e)

    def test_date_warning(self):
        # both stock scanX.cs heads: Human 8 digits, Cybrid 7; neither is warned, fewer than 7 is
        self.assertEqual(warnings(spec_with(BASE_CAMPAIGN, cur_date=3583860)), [])
        self.assertEqual(warnings(spec_with(BASE_CAMPAIGN, cur_date=1000000)), [])
        for d in (999999, 0):
            w = warnings(spec_with(BASE_CAMPAIGN, cur_date=d))
            self.assertEqual(len(w), 1)
            self.assertTrue(w[0].startswith('cur_date: fewer than 7 digits'))
            self.assertIn('8-digt', w[0])
            self.assertIn('7-digit', w[0])
        self.assertEqual(warnings(spec_with(BASE_CAMPAIGN, cur_date='x')), [])     # refused, not warned

    def test_training_blanks_warn(self):
        w = warnings(spec_with(BASE_CAMPAIGN, name='', scan_x='', encyclopedia=''))
        self.assertEqual([x.split(':')[0] for x in w], ['name', 'scan_x', 'encyclopedia'])
        self.assertTrue(all('training' in x for x in w))
        self.assertEqual([x.split(':')[0] for x in warnings(spec_with(BASE_CAMPAIGN, name='   '))], ['name'])
        t = cs_gen.build(spec_with(BASE_CAMPAIGN, name='', scan_x='', encyclopedia=''), FACTS)
        self.assertIn('   name = "";\n', t)
        self.assertIn('   scanX = "";\n   encyclopedia = "";\n', t)

    def test_team_and_race_warnings(self):
        for t in ('blue', 'red', 'purple'):
            w = warnings(spec_with(BASE_CAMPAIGN, player_team=t))
            self.assertEqual(len(w), 1)
            self.assertTrue(w[0].startswith('player_team: not yellow'))
        self.assertEqual(warnings(spec_with(BASE_CAMPAIGN, player_team='yellow')), [])
        for extra in ({}, {'pilot_file': 'DatPilot_cy.cs'}, {'inventory_file': 'cy_planet_init.cs'}):
            w = warnings(spec_with(BASE_CAMPAIGN, player_race='cybrid', **extra))
            self.assertEqual(len(w), 1)
            self.assertTrue(w[0].startswith('player_race: cybrid with the Human'))
        self.assertEqual(warnings(spec_with(BASE_CAMPAIGN, player_race='cybrid', pilot_file='DatPilot_cy.cs',
                                            inventory_file='cy_planet_init.cs')), [])
        self.assertEqual(warnings(spec_with(BASE_CAMPAIGN, player_race='human_imperial')), [])

    def test_choices(self):
        self.assertRefused(spec_with(BASE_CAMPAIGN, player_team='Yellow'), 'player_team', 'the case matters')
        self.assertRefused(spec_with(BASE_CAMPAIGN, player_team='green'), 'player_team', 'is not one of')
        self.assertRefused(spec_with(BASE_CAMPAIGN, player_race='human_ghost'), 'player_race', 'is not one of')
        self.assertRefused(spec_with(BASE_CAMPAIGN, use_planet_inv='true'), 'use_planet_inv', 'true or false')

    def test_files(self):
        self.assertRefused(spec_with(BASE_CAMPAIGN, scan_x='scanX.cs'), 'scan_x', 'must end with .ddb')
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file=''), 'pilot_file', 'must not be empty')
        self.assertRefused(spec_with(BASE_CAMPAIGN, inventory_file=''), 'inventory_file', 'must not be empty')
        self.assertRefused(spec_with(BASE_CAMPAIGN, scan_x=' scanX.ddb'), 'scan_x', 'start or end with a space')
        self.assertRefused(spec_with(BASE_CAMPAIGN, scan_x='scanX.ddb '), 'scan_x', 'start or end with a space')
        self.assertRefused(spec_with(BASE_CAMPAIGN, scan_x='campaign \\scanX.ddb'), 'scan_x', 'empty name or a space')
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file='..\\..\\Windows\\x.cs'), 'pilot_file', 'folder above')
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file='campaign\\..\\x.cs'), 'pilot_file', 'folder above')
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file='campaign\\.\\x.cs'), 'pilot_file', 'folder above')
        self.assertRefused(spec_with(BASE_CAMPAIGN, encyclopedia='.DDB'), 'encyclopedia', 'file name before .ddb')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cinematic_rec='.rec'), 'cinematic_rec', 'file name before .rec')
        self.assertRefused(spec_with(BASE_CAMPAIGN, inventory_file='a\\.cs'), 'inventory_file', 'file name before .cs')
        # a leading ".\" is a community form (a copy of the stock Human campaign.cs: ".\\campaign\\Human\\scanX.ddb")
        self.assertEqual(errors(spec_with(BASE_CAMPAIGN, scan_x='.\\campaign\\Human\\scanX.ddb')), [])
        self.assertIn('scanX = ".\\\\campaign\\\\Human\\\\scanX.ddb";',
                      cs_gen.build(spec_with(BASE_CAMPAIGN, scan_x='.\\campaign\\Human\\scanX.ddb'), FACTS))
        self.assertEqual(errors(spec_with(BASE_CAMPAIGN, campaign_end_smk='-.smk')), [])
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file='a/b.cs'), 'pilot_file', 'between folders')
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file='a"b.cs'), 'pilot_file', 'between folders')
        self.assertRefused(spec_with(BASE_CAMPAIGN, inventory_file='a\\\\b.cs'), 'inventory_file', 'one \\ between')
        self.assertRefused(spec_with(BASE_CAMPAIGN, inventory_file='\\b.cs'), 'inventory_file', 'start or end')
        self.assertRefused(spec_with(BASE_CAMPAIGN, pilot_file='pilots.txt'), 'pilot_file', 'must end with .cs')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cinematic_rec='a\\b.rec'), 'cinematic_rec', 'file name alone')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cinematic_rec='intro.smk'), 'cinematic_rec', 'must end with .rec')
        self.assertRefused(spec_with(BASE_CAMPAIGN, campaign_end_smk='end.rec'), 'campaign_end_smk', 'must end with .smk')
        self.assertRefused(spec_with(BASE_CAMPAIGN, cinematic_smk=5), 'cinematic_smk', 'must be text')
        self.assertRefused(spec_with(BASE_CAMPAIGN, scan_x='\u00e9.ddb'), 'scan_x', 'plain text')
        # empty cinematics are written, as Traces and Post-Prometheus do; the suffix is taken in any case
        self.assertEqual(errors(spec_with(BASE_CAMPAIGN, cinematic_rec='', cinematic_smk='', campaign_end_smk='',
                                          scan_x='Cybrid scanX.DDB')), [])

    def test_defaults_and_order(self):
        t = cs_gen.build(BASE_CAMPAIGN, FACTS)
        self.assertIn('Campaign campaignInfo\n{\n   name = "Test Campaign";\n   usePlanetInv = true;\n'
                      '   scanX = "scanX.ddb";\n   encyclopedia = "encyclopedia.ddb";\n   curMission = "tc1";\n'
                      '   curDate = 28300101;\n   playerTeam = *IDSTR_TEAM_YELLOW;\n'
                      '   playerRace = *IDSTR_RACE_HUMAN_REBEL;\n   techLevel = 3;\n   cinematicRec = "";\n'
                      '   campaignEndSmk = "";\n};\n', t)
        self.assertNotIn('cinematicSmk =', t)
        self.assertIn('\nexec("DatPilot_hu.cs");\n\nfunction campaignInitInventories()\n{\nexec("hu_planet_init.cs");\n}\n', t)
        self.assertTrue(t.endswith('}\n'))
        self.assertEqual(t.count('\nCampaign campaignInfo\n'), 1)      # one Campaign object, as the game wants

    def test_folders_doubled(self):
        t = cs_gen.build(spec_with(BASE_CAMPAIGN, pilot_file='campaign\\My Camp (1)\\pilots.cs', cinematic_smk='x.smk',
                                   player_race='cybrid', player_team='red', use_planet_inv=False), FACTS)
        self.assertIn('exec("campaign\\\\My Camp (1)\\\\pilots.cs");', t)
        self.assertIn('   cinematicRec = "";\n   cinematicSmk = "x.smk";\n   campaignEndSmk = "";\n', t)
        self.assertIn('playerRace = *IDSTR_RACE_CYBRID;', t)
        self.assertIn('playerTeam = *IDSTR_TEAM_RED;', t)
        self.assertIn('usePlanetInv = false;', t)

    def test_key_order_and_line_ends(self):
        rev = dict(reversed(list(BASE_CAMPAIGN.items())))
        self.assertEqual(cs_gen.build(BASE_CAMPAIGN, FACTS), cs_gen.build(rev, FACTS))
        lf = cs_gen.build(BASE_CAMPAIGN, FACTS)
        self.assertEqual(cs_gen.build(spec_with(BASE_CAMPAIGN, line_end='crlf'), FACTS), lf.replace('\n', '\r\n'))

    def test_vectors_cover_every_key(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_definition' and not errors(spec):
                used |= set(spec)
        self.assertEqual((set(cs_gen.CAMPAIGN_KEYS) | set(cs_gen.COMMON_KEYS)) - used, set())
# ==== kind campaign_definition: end ====

# ==== shared by the campaign kinds: start ====
def campaign_literals(text, field):
    """The pieces inside "..." of each field of this name in a built script, as written, one list for each block."""
    out = []
    for m in re.finditer(r'^[ \t]*' + field + r' = ((?:"(?:[^"\\]|\\.)*"\s*(?:@\s*)?)+);$', text, re.M):
        out.append(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)))
    return out


def campaign_unescaped(s):
    """What the game reads: \\n a line break, before another character the backslash is dropped."""
    return re.sub(r'\\(.)', lambda m: '\n' if m.group(1) == 'n' else m.group(1), s)


def stock_layout(text):
    """A stock campaign file with one space on each side of a field's = and none before its ;."""
    text = re.sub(r'^([ \t]*\w+)[ \t]*=[ \t]*', r'\1 = ', text, flags=re.M)
    return re.sub(r'"[ \t]*;[ \t]*$', '";', text, flags=re.M)


STOCK_CAMPAIGN = os.path.join(ROOT, 'game_scripts', 'stock1004_loose', 'campaign')


class CampaignShared(unittest.TestCase):
    """The helpers of the campaign kinds: folder name, mission name, dates, texts in pieces."""
    NEWS = {'kind': 'campaign_news', 'author': A, 'folder': 'Test Campaign',
            'news': [{'date': 28300105, 'source': 'news_net', 'ticker': 'T.', 'text': 'X.'}]}

    def test_folder(self):
        for ok in ('Mine', 'My Campaign (1)', 'post-prometheus_2', 'x', 'Humans', 'con1', 'Cybrid'):
            self.assertEqual(cs_gen.check(spec_with(self.NEWS, folder=ok), FACTS), {'errors': [], 'warnings': []}, ok)
        for bad, words in [('', '1 to 31'), ('x' * 32, '1 to 31'), ('a\\b', 'name alone'), ('a/b', 'name alone'),
                           ('a.b', 'name alone'), ('a;b', 'name alone'), ('a"b', 'name alone'), (' a', 'space'),
                           ('a ', 'space'), ('human', 'comes with the game'), ('CYBRID (ADVANCED)', 'comes with the game'),
                           ('NUL', 'device'), ('lpt9', 'device'), (7, 'must be text'), ('\u00e9', 'plain text'),
                           ('a\nb', 'plain text')]:
            e = errors(spec_with(self.NEWS, folder=bad))
            self.assertEqual(len(e), 1, bad)
            self.assertTrue(e[0].startswith('folder: '))
            self.assertIn(words, e[0])
        self.assertEqual(warnings(spec_with(self.NEWS, folder='x' * 17)), [])
        for n in (18, 31):
            self.assertIn('longer than the longest campaign folder', warnings(spec_with(self.NEWS, folder='x' * n))[0])

    def test_mission_name(self):
        for ok in ('mc1', 'My_First_Mission', 'x' * 31, 'aa1', 'training1'):
            self.assertIsNone(cs_gen.campaign_mission_refusal(ok, FACTS), ok)
        for bad, words in [('', '1 to 31'), ('x' * 32, '1 to 31'), ('mc1.cs', 'no .cs or .mis'), ('mc1.MIS', 'no .cs or .mis'),
                           ('mc 1', 'letters, digits'), ('a\\b', 'letters, digits'), ('Campaign', 'another file'),
                           ('scanx', 'another file'), ('ENCYCLOPEDIA', 'another file'), ('ReadMe', 'another file'),
                           ('ha1', 'comes with the game'), ('CE4', 'comes with the game'), ('cin_HA', 'comes with the game'),
                           ('dm_avalanche', 'comes with the game'), ('stdlib', 'comes with the game'),
                           ('Server_CTF', 'comes with the game'), ('quickchat', 'comes with the game'), ('aux', 'device')]:
            r = cs_gen.campaign_mission_refusal(bad, FACTS)
            self.assertIsNotNone(r, bad)
            self.assertIn(words, r)
        self.assertIn('mission of Post-Prometheus and Haunts', cs_gen.campaign_mission_warning('AA3', FACTS))
        self.assertIn('mission of Traces', cs_gen.campaign_mission_warning('ta0', FACTS))
        self.assertIsNone(cs_gen.campaign_mission_warning('mc1', FACTS))

    def test_mission_facts(self):
        self.assertEqual(sum(1 for n in FACTS['stock_scripts'] if re.match(r'^[hc][a-e]\d$', n)), 35)
        self.assertEqual(sum(1 for n in FACTS['stock_scripts'] if n.startswith('cin_')), 12)
        for n in FACTS['stock_maps']:
            self.assertIn(n.lower(), FACTS['stock_scripts'])
        self.assertEqual(len(FACTS['community_missions']), 27)
        self.assertEqual(FACTS['community_missions']['aa3'], ['Post-Prometheus', 'Haunts'])

    def test_pieces(self):
        def written(s, rich=False):
            out = []
            cs_gen.campaign_field(out, '   f = ', s, '      @ ', rich)
            text = '\n'.join(out)
            pieces = campaign_literals(text, 'f')[0]
            self.assertEqual(campaign_unescaped(''.join(pieces)), s.replace('<', '<<') if rich else s)
            for p in pieces:
                self.assertLessEqual(len(campaign_unescaped(p).replace('<<', '<') if rich else campaign_unescaped(p)), 90)
            return pieces
        self.assertEqual(written('a'), ['a'])
        self.assertEqual(len(written('x' * 90)), 1)
        self.assertEqual([len(p) for p in written('x' * 91)], [90, 1])
        self.assertEqual(written('x' * 89 + ' y'), ['x' * 89 + ' ', 'y'])
        self.assertEqual(written('x' * 90 + ' y'), ['x' * 90, ' y'])
        self.assertEqual(written('ab ' + 'x' * 89), ['ab ', 'x' * 89])
        self.assertEqual(written('ab\n' + 'x' * 89), ['ab\\n', 'x' * 89])         # broken after a line break too
        self.assertEqual(written('"' * 91), ['\\"' * 90, '\\"'])                   # an escape is never split
        self.assertEqual(written('\\' * 91), ['\\\\' * 90, '\\\\'])
        self.assertEqual(written('<' * 91, True), ['<<' * 90, '<<'])
        self.assertEqual(written('<' * 91), ['<' * 90, '<'])
        for s in ('a\\n', '\\"\n\\', '\n' * 200, ' ' * 200, 'end\\', ('one "two" \\three\\\n' * 30)):
            written(s)
            written(s, True)
# ==== shared by the campaign kinds: end ====

# ==== kind campaign_news: start ====
BASE_NEWS = {'kind': 'campaign_news', 'author': A, 'folder': 'Test Campaign',
             'news': [{'date': 28300105, 'source': 'news_net', 'ticker': 'Ticker.', 'text': 'Text.'}]}


def news_with(**kw):
    s = copy.deepcopy(BASE_NEWS)
    for k in kw:
        if kw[k] is None:
            del s['news'][0][k]
        else:
            s['news'][0][k] = kw[k]
    return s


class CampaignNews(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        self.assertTrue([e for e in errs if e.startswith(key + ':') and words in e], (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base(self):
        self.assertEqual(cs_gen.check(BASE_NEWS, FACTS), {'errors': [], 'warnings': []})
        self.assertIn('campaign_news', cs_gen.KINDS)
        t = cs_gen.build(BASE_NEWS, FACTS)
        self.assertTrue(t.endswith('\n\nScanXEntry aa1\n{\n   shortTxt = "Ticker.";\n   longTxt = "NEWS NET:\\nText.";\n'
                                   '   date = 28300105;\n   type = IDSTR_SCANX_NEWSNET;\n};\n\n'
                                   ' scanxWrite("campaign\\\\Test Campaign\\\\ScanX.ddb");\n'))
        self.assertIn('exec("campaign\\\\Test Campaign\\\\scanX.cs");', t)
        self.assertIn('Save it as scanX.cs', t)
        self.assertIn('not tried in the game', t)

    def test_layout_is_the_stock_one(self):
        t = cs_gen.build(news_with(text='word ' * 30), FACTS)
        self.assertIn('"\n           @ "', t)
        self.assertNotIn('\t', t)

    def test_required(self):
        for k in ('date', 'source', 'ticker', 'text'):
            self.assertRefused(news_with(**{k: None}), 'news item 1.' + k, 'required')
        self.assertRefused(spec_with(BASE_NEWS, news=None), 'news', 'required')
        self.assertRefused(spec_with(BASE_NEWS, folder=None), 'folder', 'required')
        for bad in ([], {}, 'x', 5):
            self.assertRefused(spec_with(BASE_NEWS, news=bad), 'news', 'list of at least one')

    def test_signed(self):
        def first(spec):
            return campaign_literals(cs_gen.build(spec, FACTS), 'longTxt')[0][0]
        for s in cs_gen.NEWS_SOURCES:
            self.assertEqual(first(news_with(source=s)), cs_gen.NEWS_SIGNED[s] + '\\nText.')
        self.assertEqual(first(news_with(signed='')), 'Text.')
        self.assertEqual(first(news_with(signed='MY "PAPER":')), 'MY \\"PAPER\\":\\nText.')
        self.assertRefused(news_with(signed='  '), 'news item 1.signed', 'only spaces')
        self.assertRefused(news_with(signed='a\nb'), 'news item 1.signed', 'one line')
        self.assertRefused(news_with(signed=True), 'news item 1.signed', 'must be text')

    def test_lengths(self):
        self.assertEqual(warnings(news_with(ticker='x' * 75)), [])
        self.assertEqual(len(warnings(news_with(ticker='x' * 76))), 1)
        self.assertEqual(errors(news_with(ticker='x' * 215)), [])
        self.assertRefused(news_with(ticker='x' * 216), 'news item 1.ticker', 'at most 215')
        n = len('NEWS NET:') + 1
        self.assertEqual(warnings(news_with(text='x' * (524 - n))), [])
        self.assertEqual(len(warnings(news_with(text='x' * (525 - n)))), 1)
        self.assertEqual(errors(news_with(text='x' * (1481 - n))), [])
        self.assertRefused(news_with(text='x' * (1482 - n)), 'news item 1.text', 'at most 1481')
        self.assertEqual(errors(news_with(text='x' * 1481, signed='')), [])
        self.assertRefused(news_with(text='x' * 1482, signed=''), 'news item 1.text', 'at most 1481')

    def test_dates(self):
        for ok in (0, 1000000, 99999999, 28300105.0):
            self.assertEqual(errors(news_with(date=ok)), [])
        for bad in (-1, 100000000, 2830.0105, '28300105', True):
            self.assertRefused(news_with(date=bad), 'news item 1.date', 'whole number')
        for bad in (123456789, 987654.25):
            for e in errors(news_with(date=bad)):
                self.assertNotIn(str(bad), e)
        self.assertEqual(warnings(news_with(date=1000000)), [])
        self.assertIn('fewer than 7 digits, first in item 1', warnings(news_with(date=999999))[0])
        two = copy.deepcopy(BASE_NEWS)
        two['news'] = two['news'] * 3
        self.assertEqual([w[:22] for w in warnings(two)], ['news: items 1 and 2 ha', 'news: items 1 and 3 ha'])
        # dates of 7 and of 8 digits in one list: a digit may be missing
        for dates, n in (((28300105, 2830106), 1), ((3583858, 3583859), 0), ((9999999, 10000000), 1), ((9999999, 99999), 1),
                         ((28300105, 8870), 1)):
            two['news'] = [dict(BASE_NEWS['news'][0], date=d) for d in dates]
            self.assertEqual(len(warnings(two)), n, dates)
        two['news'] = [dict(BASE_NEWS['news'][0], date=d) for d in (28300105, 2830106)]
        self.assertIn('the first of 7 in item 2', warnings(two)[0])

    def test_text_that_repeats_the_first_line(self):
        for text, n in (('NEWS NET:\nX.', 1), ('NEWS NET: X.', 1), ('NEWS NETWORK', 0), (' NEWS NET:', 0)):
            self.assertEqual(len(warnings(news_with(text=text))), n, text)
            self.assertEqual(warnings(news_with(text=text, signed='')), [])
        self.assertIn('has it twice', warnings(news_with(text='MINE:\nX.', signed='MINE:'))[0])

    def test_order_and_names(self):
        s = copy.deepcopy(BASE_NEWS)
        s['news'] = [dict(s['news'][0], date=d) for d in (28300109, 28300101, 28300105)]
        t = cs_gen.build(s, FACTS)
        self.assertEqual(re.findall(r'^ScanXEntry (\w+)$', t, re.M), ['aa1', 'aa2', 'aa3'])
        self.assertEqual(re.findall(r'^   date = (\d+);$', t, re.M), ['28300109', '28300101', '28300105'])
        self.assertEqual(t.count('scanxWrite('), 1)

    def test_text_comes_back(self):
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_news' and not errors(spec):
                t = cs_gen.build(spec, FACTS).replace('\r\n', '\n')
                longs, shorts = campaign_literals(t, 'longTxt'), campaign_literals(t, 'shortTxt')
                self.assertEqual(len(longs), len(spec['news']))
                for i, it in enumerate(spec['news']):
                    self.assertEqual(campaign_unescaped(''.join(shorts[i])), it['ticker'])
                    sg = cs_gen.news_signed(it)
                    self.assertEqual(campaign_unescaped(''.join(longs[i])), (sg + '\n' if sg else '') + it['text'])

    def test_key_order_and_line_ends(self):
        rev = dict(reversed(list(BASE_NEWS.items())))
        rev['news'] = [dict(reversed(list(BASE_NEWS['news'][0].items())))]
        lf = cs_gen.build(BASE_NEWS, FACTS)
        self.assertEqual(lf, cs_gen.build(rev, FACTS))
        self.assertEqual(cs_gen.build(spec_with(BASE_NEWS, line_end='crlf'), FACTS), lf.replace('\n', '\r\n'))

    def test_vectors_cover_every_key(self):
        used, items, sources = set(), set(), []
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_news' and not errors(spec):
                used |= set(spec)
                for it in spec['news']:
                    items |= set(it)
                if name == 'cn04_every_source':
                    sources = [it['source'] for it in spec['news']]
        self.assertEqual((set(cs_gen.NEWS_KEYS) | set(cs_gen.COMMON_KEYS)) - used, set())
        self.assertEqual(set(cs_gen.NEWS_ITEM_KEYS), items)
        self.assertEqual(sources, cs_gen.NEWS_SOURCES)

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_values_match_the_stock_files(self):
        """The first lines, the usual lengths and the count, counted in the two stock scanX.cs files."""
        type_of = dict((v, k) for k, v in cs_gen.NEWS_TYPE.items())
        firsts, longest, most = {}, 0, 0
        for folder in ('Human', 'Cybrid_(Advanced)'):
            t = cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, folder, 'scanX.cs'))
            t = stock_layout(t)
            longs = campaign_literals(t, 'longTxt')
            types = re.findall(r'^[ \t]*type = (\w+);', t, re.M)
            self.assertEqual(len(longs), len(types))
            most = max(most, len(longs))
            for pieces, ty in zip(longs, types):
                text = campaign_unescaped(''.join(pieces))
                longest = max(longest, len(text))
                f = firsts.setdefault(type_of[ty], {})
                line = text.split('\n')[0]
                f[line] = f.get(line, 0) + 1
        self.assertEqual({k: max(f, key=f.get) for k, f in firsts.items()}, cs_gen.NEWS_SIGNED)
        self.assertEqual((longest, most), (cs_gen.NEWS_TEXT_USUAL, cs_gen.NEWS_COUNT_USUAL))
        gui = cs_gen.read_text(cs_gen.stock_vol_files(ROOT)['gui.strings.cs'])
        for ty in cs_gen.NEWS_TYPE.values():
            self.assertRegex(gui, r'(?m)^\s*' + ty + r'\s*=')
# ==== kind campaign_news: end ====

# ==== kind campaign_timeline: start ====
BASE_TIMELINE = {'kind': 'campaign_timeline', 'author': A, 'folder': 'Test Campaign',
                 'events': [{'date': 28290412, 'title': 'Title.', 'text': 'Text.'}]}


def event_with(**kw):
    s = copy.deepcopy(BASE_TIMELINE)
    for k in kw:
        if kw[k] is None:
            del s['events'][0][k]
        else:
            s['events'][0][k] = kw[k]
    return s


class CampaignTimeline(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        self.assertTrue([e for e in errs if e.startswith(key + ':') and words in e], (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def test_base(self):
        self.assertEqual(cs_gen.check(BASE_TIMELINE, FACTS), {'errors': [], 'warnings': []})
        self.assertIn('campaign_timeline', cs_gen.KINDS)
        t = cs_gen.build(BASE_TIMELINE, FACTS)
        self.assertTrue(t.endswith('\n\nEncyclopediaEntry cc1\n{\n\ttimelineTxt = "Title.";\n   eventRichTxt = "Text.";\n'
                                   '\tdate = 28290412;\n};\n\n'
                                   'encyclopediaWrite("campaign\\\\Test Campaign\\\\Encyclopedia.ddb");\n'))
        self.assertIn('exec("campaign\\\\Test Campaign\\\\encyclopedia.cs");', t)
        self.assertIn('Save it as encyclopedia.cs', t)
        self.assertIn('not tried in the game', t)

    def test_layout_is_the_stock_one(self):
        self.assertIn('"\n\t\t\t@ "', cs_gen.build(event_with(text='word ' * 30), FACTS))
        self.assertIn('"\n\t\t\t@ "', cs_gen.build(event_with(title='word ' * 20), FACTS))

    def test_required_and_types(self):
        for k in ('date', 'title', 'text'):
            self.assertRefused(event_with(**{k: None}), 'events item 1.' + k, 'required')
            self.assertRefused(event_with(**{k: ['x']}), 'events item 1.' + k, 'must be')
        self.assertRefused(spec_with(BASE_TIMELINE, events=None), 'events', 'required')
        self.assertRefused(spec_with(BASE_TIMELINE, events=[]), 'events', 'list of at least one')
        self.assertRefused(event_with(source='police'), 'events item 1.source', 'not a key')

    def test_less_than(self):
        """< is doubled in the rich text only, as in stock Cybrid (Advanced)\\encyclopedia.cs."""
        t = cs_gen.build(event_with(title='<NAP> falls', text='The <NAP> fell.'), FACTS)
        self.assertIn('timelineTxt = "<NAP> falls";', t)
        self.assertIn('eventRichTxt = "The <<NAP> fell.";', t)

    def test_lengths(self):
        self.assertEqual(warnings(event_with(title='x' * 108)), [])
        self.assertEqual(len(warnings(event_with(title='x' * 109))), 1)
        self.assertEqual(errors(event_with(title='x' * 142)), [])
        self.assertRefused(event_with(title='x' * 143), 'events item 1.title', 'at most 142')
        self.assertRefused(event_with(title='a\nb'), 'events item 1.title', 'no line break')
        self.assertEqual(warnings(event_with(text='x' * 857)), [])
        self.assertEqual(len(warnings(event_with(text='x' * 858))), 1)
        self.assertEqual(len(warnings(event_with(text='x' * 856 + '<'))), 1)
        self.assertEqual(errors(event_with(text='x' * 1069)), [])
        self.assertRefused(event_with(text='x' * 1070), 'events item 1.text', 'at most 1069')
        self.assertRefused(event_with(text='x' * 1068 + '<'), 'events item 1.text', 'at most 1069')

    def test_text_comes_back(self):
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_timeline' and not errors(spec):
                t = cs_gen.build(spec, FACTS).replace('\r\n', '\n')
                texts, titles = campaign_literals(t, 'eventRichTxt'), campaign_literals(t, 'timelineTxt')
                self.assertEqual(len(texts), len(spec['events']))
                self.assertEqual(re.findall(r'^EncyclopediaEntry (\w+)$', t, re.M),
                                 ['cc%d' % (i + 1) for i in range(len(texts))])
                for i, it in enumerate(spec['events']):
                    self.assertEqual(campaign_unescaped(''.join(titles[i])), it['title'])
                    self.assertEqual(campaign_unescaped(''.join(texts[i])), it['text'].replace('<', '<<'))

    def test_key_order_and_line_ends(self):
        rev = dict(reversed(list(BASE_TIMELINE.items())))
        lf = cs_gen.build(BASE_TIMELINE, FACTS)
        self.assertEqual(lf, cs_gen.build(rev, FACTS))
        self.assertEqual(cs_gen.build(spec_with(BASE_TIMELINE, line_end='crlf'), FACTS), lf.replace('\n', '\r\n'))

    def test_vectors_cover_every_key(self):
        used, items = set(), set()
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_timeline' and not errors(spec):
                used |= set(spec)
                for it in spec['events']:
                    items |= set(it)
        self.assertEqual((set(cs_gen.TIMELINE_KEYS) | set(cs_gen.COMMON_KEYS)) - used, set())
        self.assertEqual(set(cs_gen.TIMELINE_ITEM_KEYS), items)

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_values_match_the_stock_files(self):
        """The usual lengths and the count, and that stock doubles < in the event texts and not in the titles."""
        title = text = most = 0
        for folder in ('Human', 'Cybrid_(Advanced)'):
            t = cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, folder, 'encyclopedia.cs'))
            t = stock_layout(t)
            titles = [''.join(p) for p in campaign_literals(t, '(?i:timelineTxt)')]
            texts = [''.join(p) for p in campaign_literals(t, '(?i:eventRichTxt)')]
            self.assertEqual(len(titles), len(texts))
            most = max(most, len(titles))
            title = max([title] + [len(campaign_unescaped(x)) for x in titles])
            text = max([text] + [len(campaign_unescaped(x)) for x in texts])
            if folder != 'Human':
                self.assertEqual(sum(x.count('<<') for x in titles), 0)
                self.assertEqual(sum(x.count('<<') for x in texts), 37)
                self.assertEqual(sum(len(re.findall(r'(?<![<\\])<(?!<)', x)) for x in texts), 0)
        self.assertEqual((title, text, most), (cs_gen.TIMELINE_TITLE_USUAL, cs_gen.TIMELINE_TEXT_USUAL,
                                              cs_gen.TIMELINE_COUNT_USUAL))
# ==== kind campaign_timeline: end ====

# ==== kind campaign_mission: start ====
BASE_MISSION = {'kind': 'campaign_mission', 'author': A, 'name': 'tm1', 'title': 'Title', 'operation': 'Operation',
                'planet': 'mars', 'location': 'Place', 'end_date': 28300110, 'short_brief': 'Short.', 'long_brief': 'Long.',
                'won_text': 'Won.', 'lost_text': 'Lost.', 'music': ['SS3'], 'objectives': [{'short': 'One'}]}
BORDER = {'center': 'MissionGroup/NavPoints/NavAlpha', 'warn_at': 3800, 'lost_at': 4200}


def script_function(text, name):
    """A function's lines, or None. A script of this kind has no line that starts with } inside a function."""
    m = re.search(r'^function ' + re.escape(name) + r'\(.*?^\}$', text, re.M | re.S)
    return m.group(0) if m else None


def squeezed(text):
    """Code with its comments, its trailing blanks and the spaces that do not matter taken out."""
    text = re.sub(r'//[^\n]*', '', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r' ?([(){},;=!]) ?', r'\1', text)
    return [l.strip() for l in text.split('\n') if l.strip()]


class CampaignMission(unittest.TestCase):
    def assertRefused(self, spec, key, words):
        errs = errors(spec)
        self.assertTrue([e for e in errs if e.startswith(key + ':') and words in e], (key, words, errs))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build(spec, FACTS)

    def built(self, **kw):
        return cs_gen.build(spec_with(BASE_MISSION, **kw), FACTS)

    def test_base(self):
        self.assertEqual(cs_gen.check(BASE_MISSION, FACTS), {'errors': [], 'warnings': []})
        self.assertIn('campaign_mission', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['campaign_mission'], [])
        t = self.built()
        self.assertIn('Save it as tm1.cs in the campaign\'s own folder, beside tm1.mis.', t)
        self.assertIn('// THIS IS NO FINISHED MISSION.', t)
        self.assertIn('// YOUR OWN CODE STARTS HERE', t)

    def test_brief_block(self):
        """Every field each time, in the order of Post-Prometheus's aa6.cs."""
        self.assertIn('MissionBriefInfo missionBriefInfo\n{\n   campaign             = "Operation";\n'
                      '   title                = "Title";\n   planet               = *IDSTR_PLANET_MARS;\n'
                      '   location             = "Place";\n   dateOnMissionEnd     = 28300110;\n'
                      '   shortDesc            = "Short.";\n   longDescRichText     = "Long.";\n'
                      '   media                = "";\n   successDescRichText  = "Won.";\n'
                      '   failDescRichText     = "Lost.";\n   nextMission          = "";\n'
                      '   soundVol             = "";\n   successWavFile       = "";\n};\n', self.built())
        t = self.built(straight_on=True, next_mission='tm2', end_cinematic_rec='a.rec', end_cinematic_smk='')
        self.assertIn('   nextMission          = "tm2";\n   scrambleNextMission  = true;\n   soundVol             = "";\n'
                      '   successWavFile       = "";\n   endCinematicRec      = "a.rec";\n   endCinematicSmk      = "";\n};\n', t)
        self.assertNotIn('scrambleNextMission', self.built(straight_on=False))

    def test_required(self):
        for k in ('name', 'title', 'operation', 'planet', 'location', 'end_date', 'short_brief', 'long_brief', 'won_text',
                  'lost_text', 'music', 'objectives'):
            self.assertRefused(spec_with(BASE_MISSION, **{k: None}), k, 'required')
        for k in ('title', 'operation', 'location'):
            for bad in ('', '   '):
                self.assertRefused(spec_with(BASE_MISSION, **{k: bad}), k, 'must not be empty')
        for k in ('short_brief', 'long_brief', 'won_text', 'lost_text'):
            self.assertEqual(errors(spec_with(BASE_MISSION, **{k: ''})), [])
            self.assertEqual(warnings(spec_with(BASE_MISSION, **{k: ''})), [k + ': empty: every known mission has a text here'])

    def test_less_than(self):
        """< is doubled in the three rich texts, and stays in every other field, as in aa6.cs."""
        t = self.built(title='<a>', operation='<b>', location='<c>', short_brief='<d>', long_brief='<e>', won_text='<f>',
                       lost_text='<g>', objectives=[{'short': '<h>', 'long': '<i>'}])
        for s in ('"<a>"', '"<b>"', '"<c>"', '"<d>"', '"<<e>"', '"<<f>"', '"<<g>"', '"<h>"', '"<i>"'):
            self.assertIn('= ' + s + ';', t)

    def test_lengths(self):
        for k in ('long_brief', 'won_text', 'lost_text'):
            self.assertEqual(warnings(spec_with(BASE_MISSION, **{k: 'x' * 1334})), [])
            self.assertEqual(len(warnings(spec_with(BASE_MISSION, **{k: 'x' * 1335}))), 1)
            self.assertEqual(len(warnings(spec_with(BASE_MISSION, **{k: '<' * 668}))), 1)
        for k in ('title', 'operation', 'location', 'short_brief'):
            self.assertEqual(warnings(spec_with(BASE_MISSION, **{k: 'x' * 90})), [])
            self.assertEqual(len(warnings(spec_with(BASE_MISSION, **{k: 'x' * 91}))), 1)
        spec = spec_with(BASE_MISSION, drop_points=[{'name': 'MissionGroup/a', 'desc': 'b ' * 50}],
                         objectives=[{'short': 'x' * 91}])
        self.assertEqual([m.split(': ')[0] for m in warnings(spec)], ['objectives item 1.short', 'drop_points item 1.desc'])
        self.assertEqual(''.join(campaign_literals(cs_gen.build(spec, FACTS), 'desc')[0]), 'b ' * 50)

    def test_win_is_called_once(self):
        self.assertIn('Call it once.\nfunction win()', self.built())
        self.assertIn('Call it once: each call gives the rewards again.\nfunction win()', self.built(rewards={'tech_level': 4}))

    def test_names(self):
        for bad, words in [('', '1 to 31'), ('a.cs', 'no .cs'), ('a.MIS', 'no .cs'), ('camp\\a', 'letters, digits'),
                           ('scanX', 'another file'), ('Ha0', 'comes with the game'), ('nul', 'device')]:
            self.assertRefused(spec_with(BASE_MISSION, name=bad), 'name', words)
            if bad:
                self.assertRefused(spec_with(BASE_MISSION, next_mission=bad), 'next_mission', words)
        self.assertRefused(spec_with(BASE_MISSION, next_mission='TM1'), 'next_mission', 'this mission itself')
        self.assertIn('nextMission          = "";', self.built(next_mission=''))
        self.assertIn('mission of Traces', warnings(spec_with(BASE_MISSION, name='ta3'))[0])

    def test_numbers_are_not_echoed(self):
        for bad in (123456789, 28300110.25):
            for e in errors(spec_with(BASE_MISSION, end_date=bad)):
                self.assertNotIn(str(bad), e)
        self.assertIn('fewer than 7 digits', warnings(spec_with(BASE_MISSION, end_date=999999))[0])
        self.assertEqual(warnings(spec_with(BASE_MISSION, end_date=1000000)), [])

    def test_files(self):
        for k, good, bad in [('media', 'a-1.BMP', 'a.wav'), ('media', 'a.smk', 'x/a.smk'), ('sound_vol', 'a.vol', '.vol'),
                             ('success_wav', 'a.wav', 'a b.wav'), ('end_cinematic_rec', 'a.rec', 'a.smk'),
                             ('end_cinematic_smk', 'a.smk', 'a')]:
            self.assertEqual(errors(spec_with(BASE_MISSION, **{k: good})), [])
            self.assertIn('= "' + good + '";', self.built(**{k: good}))
            self.assertRefused(spec_with(BASE_MISSION, **{k: bad}), k, 'must be a file name')
        self.assertIn('without sound_vol', warnings(spec_with(BASE_MISSION, success_wav='a.wav'))[0])
        self.assertEqual(len(warnings(spec_with(BASE_MISSION, success_wav='a.wav', sound_vol='a.vol'))), 1)

    def test_objectives(self):
        self.assertRefused(spec_with(BASE_MISSION, objectives=[]), 'objectives', '1 to 9')
        self.assertRefused(spec_with(BASE_MISSION, objectives=[{'short': 'x'}] * 10), 'objectives', '1 to 9')
        self.assertRefused(spec_with(BASE_MISSION, objectives=[{'short': 'x', 'primary': False}]), 'objectives', 'primary')
        # a refused primary is neither true nor false: only its own message
        self.assertEqual(errors(spec_with(BASE_MISSION, objectives=[{'short': 'x', 'primary': 0}])),
                         ['objectives item 1.primary: must be true or false'])
        self.assertEqual(warnings(spec_with(BASE_MISSION, objectives=[{'short': 'x', 'start': 'ignore'}, {'short': 'y'}])), [])
        self.assertIn('no primary objective starts active',
                      warnings(spec_with(BASE_MISSION, objectives=[{'short': 'x', 'start': 'ignore'}]))[0])
        t = self.built(objectives=[{'short': 'x'}] * 9)
        self.assertEqual(re.findall(r'^MissionBriefObjective (\w+)$', t, re.M), ['missionObjective%d' % i for i in range(1, 10)])
        self.assertEqual(script_function(t, 'win').count('.status = *IDSTR_OBJ_COMPLETED;'), 9)

    def test_paths(self):
        for ok, written in [('MissionGroup/A/b c', 'MissionGroup/A/b c'), ('MISSIONGROUP\\a', 'MISSIONGROUP\\\\a')]:
            t = self.built(border=dict(BORDER, center=ok), drop_points=[{'name': ok, 'desc': 'D'}])
            self.assertEqual(t.count('"' + written + '"'), 3)
        for bad in ('MissionGroup', 'MissionGroup/', 'NavAlpha', '/MissionGroup/a', 'MissionGroup//a', 'MissionGroup\\\\a',
                    'MissionGroup/ a', 'MissionGroup/a ', 'MissionGroup/a"', 'MissionGroup/\u00e9', '', 5, None):
            s = copy.deepcopy(BASE_MISSION)
            s['border'] = dict(BORDER, center=bad)
            self.assertRefused(s, 'border.center', '')

    def test_border(self):
        self.assertNotIn('checkBoundary', self.built())
        self.assertNotIn('leftArea', self.built())
        t = self.built(border=BORDER)
        self.assertIn('GEN_TCM02.wav', t)
        self.assertEqual(t, self.built(border=dict(BORDER, voice='human')))
        c = self.built(border=dict(BORDER, voice='cybrid'))
        self.assertIn('*IDSTR_CYB_NEX01, "CYB_NEX01.wav"', script_function(c, 'leavingArea'))
        self.assertIn('*IDSTR_CYB_NEX02, "CYB_NEX02.wav"', script_function(c, 'leftArea'))
        self.assertRefused(spec_with(BASE_MISSION, border=dict(BORDER, lost_at=3800)), 'border.lost_at', 'more than warn_at')
        for k, bad in (('warn_at', 999), ('warn_at', 8501), ('lost_at', 1999), ('lost_at', 9001), ('warn_at', 3800.5)):
            self.assertRefused(spec_with(BASE_MISSION, border=dict(BORDER, **{k: bad})), 'border.' + k, 'whole number')

    def test_the_flush_comes_before_the_border(self):
        """The game calls onMissionStart() before onSPClientInit() [R]: the flush first, the checks after it."""
        t = self.built(border=BORDER)
        self.assertEqual(script_function(t, 'onMissionStart').split('\n')[2].split(';')[0], '   flushConsoleScheduler()')
        self.assertIn('checkBoundary(', script_function(t, 'onSPClientInit'))
        self.assertNotIn('schedule(', script_function(t, 'onSPClientInit'))

    def test_planets(self):
        for p in cs_gen.MISSION_PLANETS:
            t = self.built(planet=p)
            self.assertIn('= *IDSTR_PLANET_' + p.upper() + ';', t)
            body = script_function(t, 'onSPClientInit').split('\n')[2:-1]
            self.assertEqual(body, [] if p == 'europa' else ['   ' + p + 'Sounds();'])
        self.assertEqual(sorted(FACTS['planet_sounds']), cs_gen.MISSION_PLANETS)
        self.assertRefused(spec_with(BASE_MISSION, planet='earth'), 'planet', 'is not one of')
        self.assertIn('europa', warnings(spec_with(BASE_MISSION, planet='europa'))[0])

    def test_rewards(self):
        def rewards(**kw):
            return spec_with(BASE_MISSION, rewards=kw)
        self.assertNotIn('doInventory', self.built())
        for empty in ({}, {'weapons': []}, {'pilots': [], 'vehicles': []}):
            self.assertRefused(spec_with(BASE_MISSION, rewards=empty), 'rewards', 'must give something')
        t = cs_gen.build(rewards(tech_level=9, weapons=[{'planet': 'stash', 'id': 150, 'count': 1}],
                                 pilots=[{'planet': 'temperate', 'id': 7}]), FACTS)
        self.assertEqual(script_function(t, 'doInventory'),
                         'function doInventory()\n{\n   campaignInfo.techlevel=9;\n   inventoryWeaponAdjust(-1, 150, 1); '
                         '//SMART Gun\n   inventoryPilotSet(temperate, 7, true);\n}')
        win = script_function(t, 'win')
        self.assertLess(win.index('doInventory();'), win.index('schedule('))
        item = {'planet': 'mars', 'id': 101, 'count': 1}
        self.assertEqual(errors(rewards(weapons=[item, item])), [])             # they add up
        self.assertRefused(rewards(vehicles=[item]), 'rewards.vehicles item 1.id', 'stock data files')
        self.assertRefused(rewards(weapons=[dict(item, count=0)]), 'rewards.weapons item 1.count', '1 to 99')
        self.assertRefused(rewards(pilots=[{'planet': 'stash', 'id': 1}]), 'rewards.pilots item 1.planet', 'is not one of')
        self.assertIn('own pilot file', warnings(rewards(pilots=[{'planet': 'mars', 'id': 16}]))[0])

    def test_text_comes_back(self):
        fields = [('campaign', 'operation', False), ('title', 'title', False), ('location', 'location', False),
                  ('shortDesc', 'short_brief', False), ('longDescRichText', 'long_brief', True),
                  ('successDescRichText', 'won_text', True), ('failDescRichText', 'lost_text', True)]
        n = 0
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_mission' and not errors(spec):
                n += 1
                t = cs_gen.build(spec, FACTS).replace('\r\n', '\n')
                for field, key, rich in fields:
                    want = spec[key].replace('<', '<<') if rich else spec[key]
                    got = campaign_literals(t, field + ' *')
                    self.assertEqual([campaign_unescaped(''.join(p)) for p in got], [want], (name, field))
                got = [campaign_unescaped(''.join(p)) for p in campaign_literals(t, 'longTxt *')]
                self.assertEqual(got, [o.get('long', '') for o in spec['objectives']], name)
        self.assertGreater(n, 5)

    def test_key_order_and_line_ends(self):
        for name, spec, note in cs_gen.VECTORS:
            if name == 'cm02_full':
                rev = json.loads(json.dumps(spec), object_pairs_hook=lambda p: dict(reversed(p)))
                self.assertEqual(cs_gen.build(spec, FACTS), cs_gen.build(rev, FACTS))
        self.assertEqual(self.built(line_end='crlf'), self.built().replace('\n', '\r\n'))
        self.assertEqual(self.built(), self.built(exe='1000'))

    def test_vectors_cover_every_key_and_value(self):
        used, planets, places = set(), set(), set()
        groups = {'objectives': set(), 'drop_points': set(), 'border': set(), 'rewards': set(), 'items': set()}
        for name, spec, note in cs_gen.VECTORS:
            if isinstance(spec, dict) and spec.get('kind') == 'campaign_mission' and not errors(spec):
                used |= set(spec)
                planets.add(spec['planet'])
                for k in ('objectives', 'drop_points'):
                    for o in spec.get(k, []):
                        groups[k] |= set(o)
                groups['border'] |= set(spec.get('border', {}))
                groups['rewards'] |= set(spec.get('rewards', {}))
                for k, v in spec.get('rewards', {}).items():
                    if isinstance(v, list):
                        for o in v:
                            groups['items'] |= set(o)
                            places.add(o['planet'])
        self.assertEqual((set(cs_gen.MISSION_KEYS) | set(cs_gen.COMMON_KEYS)) - used, set())
        self.assertEqual(sorted(planets), cs_gen.MISSION_PLANETS)
        self.assertEqual(places, set(cs_gen.MISSION_PLANETS) | {'stash'})
        self.assertEqual([sorted(groups[k]) for k in ('objectives', 'drop_points', 'border', 'rewards', 'items')],
                         [cs_gen.MISSION_OBJECTIVE_KEYS, cs_gen.MISSION_DROP_KEYS, cs_gen.MISSION_BORDER_KEYS,
                          cs_gen.MISSION_REWARD_KEYS, cs_gen.MISSION_ITEM_KEYS])

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_functions_are_the_stock_ones(self):
        """The function bodies against Dynamix's own, without comments and spaces."""
        def stock(f, name):
            text = cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, 'Human', f))
            m = re.search(r'^function ' + re.escape(name) + r'\(.*?^\}', text, re.M | re.S)
            return squeezed(m.group(0))
        t = self.built(border=BORDER)
        for f, name in (('HA2.cs', 'player::onAdd'), ('HE2.cs', 'vehicle::onAdd'), ('HA2.cs', 'leavingArea'),
                        ('HA2.cs', 'leftArea')):
            self.assertEqual(squeezed(script_function(t, name)), stock(f, name), name)
        win = [l for l in stock('HA2.cs', 'win') if not l.startswith('updatePlanetInventory')]
        t4 = self.built(objectives=[{'short': 'x'}] * 4)
        self.assertEqual(squeezed(script_function(t4, 'win')), win)
        ha2 = squeezed(cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, 'Human', 'HA2.cs')))
        for l in squeezed(script_function(t, 'onSPClientInit'))[3:-1]:
            self.assertIn(l, ha2)
        cb1 = '\n'.join(squeezed(cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, 'Cybrid_(Advanced)', 'CB1.cs'))))
        for v in (cs_gen.MISSION_VOICE_WARN, cs_gen.MISSION_VOICE_LOST):
            self.assertIn(squeezed(v['cybrid'])[0], cb1)

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_values_match_the_stock_files(self):
        """The planet sounds are called by a stock mission of that planet; the tags exist; the stock rewards' ids pass."""
        gui = cs_gen.read_text(cs_gen.stock_vol_files(ROOT)['gui.strings.cs'])
        mission = cs_gen.read_text(cs_gen.stock_vol_files(ROOT)['mission.strings.cs'])
        for tag in list(cs_gen.MISSION_PLANET_TAG.values()) + list(cs_gen.MISSION_START_TAG.values()):
            self.assertRegex(gui, r'(?m)^' + tag[1:] + r'\s*=')
        for v in (cs_gen.MISSION_VOICE_WARN, cs_gen.MISSION_VOICE_LOST):
            for line in v.values():
                self.assertRegex(mission, r'(?m)^' + line.split(',')[0][1:] + r'\s*=')
        called = set()
        for folder in ('Human', 'Cybrid_(Advanced)'):
            for f in os.listdir(os.path.join(STOCK_CAMPAIGN, folder)):
                text = cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, folder, f))
                m = re.search(r'^\s*planet\s*=\s*\*IDSTR_PLANET_(\w+)', text, re.M)
                if m and re.search(r'^\s*' + m.group(1).lower() + r'Sounds\(\);', text, re.M):
                    called.add(m.group(1).lower())
        self.assertEqual(called, {p for p in cs_gen.MISSION_PLANETS if cs_gen.MISSION_SOUNDS[p] != ''})
        lib = cs_gen.read_text(cs_gen.stock_vol_files(ROOT)['missionstdlib.cs'])
        rows = re.findall(r'^\s*inventory(Weapon|Component|Vehicle)Adjust\s*\(\s*[\w-]+\s*,\s*(\d+)\s*,\s*(\d+)\s*\)', lib, re.M | re.I)
        self.assertGreater(len(rows), 300)
        for what, n, count in rows:
            self.assertIn(int(n), FACTS['data'][what.lower()])
            self.assertLessEqual(int(count), cs_gen.MISSION_COUNT_MAX)
# ==== kind campaign_mission: end ====

# ==== kind campaign_folder: start ====
def folder_mission(name, **kw):
    s = spec_with(BASE_MISSION, name=name, kind=None, author=None)
    s.update(kw)
    return s


def folder_with(**kw):
    s = {'kind': 'campaign_folder', 'author': A, 'folder': 'My Campaign', 'campaign': {'start_date': 28300101},
         'missions': [folder_mission('mc1', end_date=28300110), folder_mission('mc2', end_date=28300205),
                      folder_mission('mc3', end_date=28300310)],
         'news': [dict(date=28291230, source='news_net', ticker='a', text='b')],
         'events': [dict(date=28290412, title='a', text='b')]}
    s.update(kw)
    return s


class CampaignFolder(unittest.TestCase):
    def test_flush_old_news(self):
        spec = {'kind': 'campaign_definition', 'author': A, 'name': 'X', 'cur_mission': 'mc1', 'cur_date': 28300101}
        plain = cs_gen.build(spec, FACTS)
        self.assertNotIn('Flush', plain)
        self.assertEqual(cs_gen.build(dict(spec, flush_old_news=False), FACTS), plain)
        t = cs_gen.build(dict(spec, flush_old_news=True), FACTS)
        self.assertLess(t.index('\nscanXFlush();\nencyclopediaFlush();\n'), t.index('\nCampaign campaignInfo\n'))
        self.assertTrue(errors(dict(spec, flush_old_news=1)))
        self.assertIn('\nscanXFlush();\n', cs_gen.build_files(folder_with(), FACTS)[0][1])

    def assertRefused(self, spec, key, words):
        e = errors(spec)
        self.assertTrue(any(m.startswith(key + ': ') and words in m for m in e), (key, words, e))
        with self.assertRaises(cs_gen.GenError):
            cs_gen.build_files(spec, FACTS)

    def test_base(self):
        spec = folder_with()
        self.assertEqual(cs_gen.check(spec, FACTS), {'errors': [], 'warnings': []})
        before = copy.deepcopy(spec)
        files = cs_gen.build_files(spec, FACTS)
        self.assertEqual(spec, before)
        base = 'campaign/My Campaign/'
        self.assertEqual([p for p, t in files], [base + n for n in (
            'campaign.cs', 'mc1.cs', 'mc2.cs', 'mc3.cs', 'scanX.cs', 'encyclopedia.cs', 'readme.txt')])
        for path, text in files:
            self.assertTrue(text.endswith('\n') and not text.endswith('\n\n'), path)
            self.assertTrue(all(32 <= ord(ch) < 127 or ch in '\n\t' for ch in text), path)
        self.assertEqual([p for p, t in cs_gen.build_files(spec_with(spec, news=None, events=None), FACTS)],
                         [base + n for n in ('campaign.cs', 'mc1.cs', 'mc2.cs', 'mc3.cs', 'readme.txt')])

    def test_each_file_is_its_own_kinds(self):
        """The kind adds nothing to a script: a spec of the file's own kind gives the same bytes."""
        spec = folder_with(line_end='crlf', exe='1000')
        common = {'author': A, 'line_end': 'crlf', 'exe': '1000'}
        files = dict(cs_gen.build_files(spec, FACTS))
        base = 'campaign/My Campaign/'

        def same(file, kind, **kw):
            self.assertEqual(files[base + file], cs_gen.build(dict(common, kind=kind, **kw), FACTS), file)
        same('campaign.cs', 'campaign_definition', name='My Campaign', cur_date=28300101, cur_mission='mc1',
             scan_x='campaign\\My Campaign\\scanX.ddb', encyclopedia='campaign\\My Campaign\\encyclopedia.ddb',
             flush_old_news=True)
        for i, following in enumerate(('mc2', 'mc3', '')):
            same('mc%d.cs' % (i + 1), 'campaign_mission', next_mission=following, **spec['missions'][i])
        same('scanX.cs', 'campaign_news', folder='My Campaign', news=spec['news'])
        same('encyclopedia.cs', 'campaign_timeline', folder='My Campaign', events=spec['events'])

    def test_one_file_or_several(self):
        with self.assertRaises(cs_gen.GenError) as e:
            cs_gen.build(folder_with(), FACTS)
        self.assertEqual(e.exception.errors, ['kind: campaign_folder makes several files: use build_files()'])
        with self.assertRaises(cs_gen.GenError) as e:
            cs_gen.build_files(BASE_MISSION, FACTS)
        self.assertEqual(e.exception.errors, ['kind: campaign_mission makes one file: use build()'])

    def test_derived(self):
        def text(spec, name):
            return dict(cs_gen.build_files(spec, FACTS))['campaign/My Campaign/' + name]
        last = [folder_mission('mc1', end_date=28300110), spec_with(folder_mission('mc2'), end_date=None)]
        self.assertIn('dateOnMissionEnd     = 99999999;', text(folder_with(missions=last), 'mc2.cs'))
        cy = folder_with(campaign={'start_date': 3583860, 'player_race': 'cybrid'}, news=None, events=None, missions=[
            folder_mission('mc1', end_date=3584500, planet='moon'), spec_with(folder_mission('mc2', planet='ice'), end_date=None)])
        cy = {k: v for k, v in cy.items() if v is not None}
        self.assertIn('dateOnMissionEnd     = 9999999;', text(cy, 'mc2.cs'))
        t = text(cy, 'campaign.cs')
        self.assertIn('exec("DatPilot_cy.cs");', t)
        self.assertIn('exec("cy_planet_init.cs");', t)
        self.assertEqual(len(warnings(cy)), 2, warnings(cy))         # no news, no events
        cy['campaign']['inventory_file'] = 'mine.cs'
        t = text(cy, 'campaign.cs')
        self.assertIn('exec("DatPilot_cy.cs");', t)
        self.assertIn('exec("mine.cs");', t)

    def test_places(self):
        spec = folder_with(folder=5, campaign={'start_date': '1', 'tech_level': 0, 'name': '', 'cur_date': 1})
        spec['missions'][1]['title'] = ''
        spec['missions'][1]['objectives'] = [{'short': 5}]
        spec['news'][0]['source'] = 'x'
        self.assertEqual([m.split(': ')[0] for m in errors(spec)], [
            'folder', 'campaign.cur_date', 'campaign.start_date', 'campaign.tech_level', 'missions[2].title',
            'missions[2].objectives item 1.short', 'news item 1.source'])

    def test_a_bad_name_is_told_once(self):
        """The name of a mission is also the one before's next mission and the campaign's first: one message."""
        for i in range(3):
            for bad in ('', 'a b', 'mc.cs', 'HA1', 5, None, 'x' * 32, 'caf\u00e9', 'a"b'):
                spec = folder_with()
                spec['missions'][i]['name'] = bad
                self.assertEqual([m.split(': ')[0] for m in errors(spec)], ['missions[%d].name' % (i + 1)], bad)
            spec = folder_with()
            del spec['missions'][i]['name']
            self.assertEqual([m.split(': ')[0] for m in errors(spec)], ['missions[%d].name' % (i + 1)])
        spec = folder_with()
        spec['missions'][1]['name'] = 'MC1'
        self.assertEqual([m.split(': ')[0] for m in errors(spec)], ['missions[2].name'])
        spec['missions'][1]['name'] = 'aa1'
        self.assertEqual([m.split(': ')[0] for m in warnings(spec)], ['missions[2].name'])

    def test_refusals(self):
        self.assertRefused(folder_with(missions=[]), 'missions', 'at least one')
        spec = folder_with()
        spec['missions'][0]['next_mission'] = 'mc2'
        self.assertRefused(spec, 'missions[1].next_mission', 'must not be given')
        self.assertRefused(folder_with(news=[]), 'news', 'at least one')
        self.assertRefused(folder_with(campaign={}), 'campaign.start_date', 'is required')

    def test_dates(self):
        def dated(start, ends, race='human_rebel', planet='mars'):
            missions = []
            for i, d in enumerate(ends):
                m = spec_with(folder_mission('mc%d' % (i + 1), planet=planet), end_date=None)
                if d is not None:
                    m['end_date'] = d
                missions.append(m)
            r = folder_with(campaign={'start_date': start, 'player_race': race}, missions=missions)
            del r['news'], r['events']
            res = cs_gen.check(r, FACTS)
            return [m.split(': ')[0] for m in res['errors']], [m.split(': ')[0] for m in res['warnings']][:-2]
        self.assertEqual(dated(28300101, [28300102, None]), ([], []))
        self.assertEqual(dated(28300101, [28300101, 28300101]), ([], ['missions[1].end_date', 'missions[2].end_date']))
        self.assertEqual(dated(28300101, [28300100, 28300099]), (['missions[1].end_date', 'missions[2].end_date'], []))
        self.assertEqual(dated(28300101, [None, None]), (['missions[1].end_date'], []))
        self.assertEqual(dated(10000000, [99999999]), ([], []))
        self.assertEqual(dated(9999999, [28300101]), (['campaign.start_date'], []))
        self.assertEqual(dated(1000000, [9999999], 'cybrid', 'moon'), ([], []))
        self.assertEqual(dated(28300101, [None], 'cybrid', 'moon'), (['campaign.start_date'], []))
        self.assertEqual(dated(3583860, [10000000], 'cybrid', 'moon'), (['missions[1].end_date'], []))
        self.assertEqual(dated(5, [6], 'nobody')[0], ['campaign.player_race'])

    def test_news_and_event_dates(self):
        def got(key, *dates):
            item = {'news': dict(source='caanon', ticker='a', text='b'), 'events': dict(title='a', text='b')}[key]
            res = cs_gen.check(folder_with(**{key: [dict(item, date=d) for d in dates]}), FACTS)
            return [[m.split(': ')[0] for m in res[k]] for k in ('errors', 'warnings')]
        old = 28291231
        for key in ('news', 'events'):
            for d in (28300102, 28300109, 28300204, 28300205):       # the last: the end of the last mission but one
                self.assertEqual(got(key, old, d), [[], []], d)
                self.assertEqual(got(key, d), [[key], []], d)       # nothing at or before the start
            for d in (28300206, 28300310, 99999999):
                self.assertEqual(got(key, old, d), [[], [key]], d)
            self.assertEqual(got(key, old, 100000000)[0], [key + ' item 2.date'])
            self.assertEqual(got(key, 'x', 28300102)[0], [key + ' item 1.date'])
        for d in (28300101, 28300110):
            self.assertEqual(got('news', old, d), [[], ['news item 2.date']], d)
            self.assertEqual(got('events', old, d), [[], []], d)
        self.assertEqual(got('news', 28300101)[0], [])

    def test_the_digits_of_news_and_event_dates(self):
        def got(race, key, *dates):
            item = {'news': dict(source='caanon', ticker='a', text='b'), 'events': dict(title='a', text='b')}[key]
            human = race != 'cybrid'
            m = folder_mission('mc1', planet='mars' if human else 'moon', end_date=28300110 if human else 3584500)
            spec = folder_with(campaign={'start_date': 28300101 if human else 3583860, 'player_race': race}, missions=[m])
            del spec['news'], spec['events']
            spec[key] = [dict(item, date=d) for d in dates]
            return errors(spec)
        for key in ('news', 'events'):
            for race in ('human_rebel', 'human_imperial'):
                for d in (1000000, 2829123, 2830010, 9999999):
                    e = got(race, key, 28291231, d, d + 1 if d < 9999999 else d)
                    self.assertEqual(len(e), 1, e)              # once, and nothing about "older"
                    self.assertTrue(e[0].startswith(key + ': must have dates of 8 digits, first wrong in item 2'), e)
                    self.assertEqual(len(got(race, key, d)), 1)
                self.assertEqual(got(race, key, 10000000, 999999, 0), [])
            for d in (10000000, 28290412, 99999999):
                e = got('cybrid', key, d)
                self.assertEqual(len(e), 1, e)
                self.assertTrue(e[0].startswith(key + ': must have dates of 7 digits, first wrong in item 1'), e)
            self.assertEqual(got('cybrid', key, 8870, 3583858), [])
            self.assertEqual([m.split(': ')[0] for m in got('nobody', key, 2829123, 28291231)], ['campaign.player_race'])
        # with no missions the digits are looked at all the same
        self.assertEqual([m.split(': ')[0] for m in errors(folder_with(missions=[], news=[
            dict(date=2829123, source='caanon', ticker='a', text='b')]))], ['missions', 'news'])

    def test_own_files(self):
        for key in ('pilot_file', 'inventory_file'):
            for v in ('campaign.cs', 'campaign\\My Campaign\\Campaign.cs', 'scanx.cs', 'x\\Encyclopedia.CS', 'mc1.cs',
                      'campaign\\My Campaign\\MC3.cs'):
                e = errors(folder_with(campaign={'start_date': 28300101, key: v}))
                self.assertEqual(len(e), 1, (v, e))
                self.assertTrue(e[0].startswith('campaign.' + key + ': has the name of a file this tool writes'), e)
            for v in ('mc4.cs', 'mc1.cs\\x.cs', 'my_mc1.cs', 'DatPilot_hu.cs'):
                self.assertEqual(errors(folder_with(campaign={'start_date': 28300101, key: v})), [], v)

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_the_stock_campaigns_keep_the_date_rule(self):
        for folder, start, news, events in (('Human', 28281002, 12, 100), ('Cybrid_(Advanced)', 3583860, 13, 44)):
            for f, n in (('scanX.cs', news), ('encyclopedia.cs', events)):
                text = cs_gen.read_text(os.path.join(STOCK_CAMPAIGN, folder, f))
                dates = [int(x) for x in re.findall(r'(?m)^\s*date\s*=\s*(\d+)', text)]
                self.assertEqual(sum(1 for d in dates if d <= start), n, (folder, f))
                self.assertEqual(sum(1 for d in dates if d > 9999999), len(dates) if start > 9999999 else 0, (folder, f))

    def test_planets(self):
        self.assertEqual(FACTS['inventory_planets'], {'cy_planet_init.cs': ['desert', 'ice', 'mercury', 'moon', 'temperate'],
                                                      'hu_planet_init.cs': ['mars', 'pluto', 'titan', 'venus']})
        for planet in cs_gen.MISSION_PLANETS:
            for extra, race in (({}, 'human_rebel'), ({'inventory_file': 'CY_planet_init.cs'}, 'human_rebel')):
                spec = folder_with(campaign=dict({'start_date': 28300101}, **extra))
                spec['missions'][0]['planet'] = planet
                spec['missions'] = spec['missions'][:1]
                fills = FACTS['inventory_planets']['cy_planet_init.cs' if extra else 'hu_planet_init.cs']
                self.assertEqual(len(warnings(spec)), 0 if planet in fills else 1, planet)
                spec['campaign']['use_planet_inv'] = False
                self.assertEqual(warnings(spec), [], planet)
                spec['campaign'] = {'start_date': 28300101, 'inventory_file': 'mine.cs'}
                self.assertEqual(warnings(spec), [], planet)

    def test_readme(self):
        spec = folder_with()
        spec['missions'][1]['border'] = {'center': 'MissionGroup/Nav', 'warn_at': 3000, 'lost_at': 4000}
        spec['missions'][1]['drop_points'] = [{'name': 'MissionGroup/a', 'desc': 'a'}, {'name': 'MissionGroup/Nav', 'desc': 'b'}]
        spec['missions'][2]['objectives'][0]['picture'] = 'mc3.bmp'
        t = cs_gen.build_files(spec, FACTS)[-1][1]
        for words in ('mc2.mis', 'MissionGroup/a\n', 'mc3.bmp', 'exec("campaign\\\\My Campaign\\\\scanX.cs");', 'win();',
                      'exec("campaign\\\\My Campaign\\\\encyclopedia.cs");', '"My Campaign" in the list', '4. The files'):
            self.assertIn(words, t)
        self.assertEqual(t.count('MissionGroup/Nav\n'), 1)
        del spec['news'], spec['events']
        t = cs_gen.build_files(spec, FACTS)[-1][1]
        self.assertNotIn('.ddb', t)
        self.assertIn('3. The files', t)
        self.assertIn('campaign\\Cybrid (Advanced), and your campaign', t)       # a picture is named
        del spec['missions'][2]['objectives'][0]['picture']
        self.assertNotIn('Cybrid', cs_gen.build_files(dict(spec, campaign=dict(spec['campaign'], pilot_file='mine.cs')), FACTS)[-1][1])
        self.assertIn('back to the main menu', t)
        self.assertLessEqual(max(len(line) for line in t.split('\n')), 86)

    def test_key_order_and_line_ends(self):
        def turned(v):
            if isinstance(v, dict):
                return {k: turned(v[k]) for k in reversed(sorted(v))}
            return [turned(x) for x in v] if isinstance(v, list) else v
        for name, spec, note in cs_gen.VECTORS:
            if name.startswith('cf') and not errors(spec):
                self.assertEqual(cs_gen.build_files(turned(spec), FACTS), cs_gen.build_files(spec, FACTS))
                crlf = cs_gen.build_files(dict(spec, line_end='crlf'), FACTS)
                for (path, text), (path2, text2) in zip(cs_gen.build_files(dict(spec, line_end='lf'), FACTS), crlf):
                    self.assertEqual((path, text.replace('\n', '\r\n')), (path2, text2))

    def test_vectors_cover_every_key(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if name.startswith('cf') and not errors(spec):
                used |= set(spec) | {'campaign.' + k for k in spec['campaign']} | {k for m in spec['missions'] for k in m}
        want = set(cs_gen.FOLDER_KEYS) | {'campaign.' + k for k in cs_gen.FOLDER_CAMPAIGN_KEYS}
        want |= set(cs_gen.MISSION_KEYS) - {'next_mission'}
        self.assertEqual(want - used, set())

    def test_mixed_up_specs_never_break(self):
        """Every spec is refused with a reason or built: no crash, and no refusal that comes only at build_files()."""
        odd = [None, True, 5, -1, 1.5, 28300110, '', 'x', 'mc1', 'a"b', [], ['x'], {}, {'x': 1}, 'cybrid', 'europa', 'mc1.cs']
        base = folder_with()
        places = [(k,) for k in base] + [('campaign', k) for k in cs_gen.FOLDER_CAMPAIGN_KEYS]
        places += [('missions', i) for i in range(3)] + [('missions', i, k) for i in range(3) for k in cs_gen.MISSION_KEYS]
        places += [('news', 0), ('news', 0, 'date'), ('events', 0), ('events', 0, 'title')]
        built = 0
        for place in places:
            for v in odd:
                spec = copy.deepcopy(base)
                o = spec
                for k in place[:-1]:
                    o = o[k]
                o[place[-1]] = v
                if errors(spec):
                    continue
                self.assertGreaterEqual(len(cs_gen.build_files(spec, FACTS)), 4 if 'missions' in spec else 0)
                built += 1
        self.assertGreater(built, 100)

    def test_cli(self):
        def run(*args):
            return subprocess.run([sys.executable, '-I', cs_gen.__file__] + list(args), capture_output=True, text=True)
        with tempfile.TemporaryDirectory() as d:
            sp, out = os.path.join(d, 'spec.json'), os.path.join(d, 'out')
            spec = folder_with()

            def write(s):
                with open(sp, 'w', encoding='ascii') as f:
                    json.dump(s, f)
            write(spec)
            facts = ['--facts', os.path.join(VEC, 'facts.json')]
            r = run('build', sp, os.path.join(d, 'campaign.cs'), *facts)
            self.assertEqual((r.returncode, os.path.exists(os.path.join(d, 'campaign.cs'))), (2, False))
            r = run('build', sp, out, *facts)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('7 files written', r.stdout)
            folder = os.path.join(out, 'campaign', 'My Campaign')
            for path, text in cs_gen.build_files(spec, FACTS):
                with open(os.path.join(out, *path.split('/')), 'rb') as f:
                    self.assertEqual(f.read(), text.encode('ascii'))
            os.remove(os.path.join(folder, 'mc3.cs'))
            r = run('build', sp, out, *facts)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('1 files written, 6 already there', r.stdout)
            # one's own code in a mission: nothing is written, not even the missing file
            with open(os.path.join(folder, 'mc1.cs'), 'a') as f:
                f.write('// my code\n')
            os.remove(os.path.join(folder, 'scanX.cs'))
            r = run('build', sp, out, *facts)
            self.assertEqual(r.returncode, 1)
            self.assertIn('STOPPED', r.stderr)
            self.assertIn('mc1.cs', r.stderr)
            self.assertFalse(os.path.exists(os.path.join(folder, 'scanX.cs')))
            with open(os.path.join(folder, 'mc1.cs')) as f:
                self.assertTrue(f.read().endswith('// my code\n'))
            with open(os.path.join(d, 'file'), 'w') as f:
                f.write('x')
            r = run('build', sp, os.path.join(d, 'file'), *facts)
            self.assertEqual(r.returncode, 1)
            self.assertIn('STOPPED', r.stderr)
            write(folder_with(missions=[]))
            r = run('build', sp, os.path.join(d, 'out2'), *facts)
            self.assertEqual((r.returncode, os.path.exists(os.path.join(d, 'out2'))), (1, False))
            self.assertIn('REFUSED: missions: ', r.stderr)

    def test_check_finds_a_changed_and_a_strange_file(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(VEC, d, dirs_exist_ok=True)
            p = os.path.join(d, 'cf01_minimal', 'campaign', 'My Campaign')
            with open(os.path.join(p, 'other.cs'), 'w') as f:
                f.write('x')
            out = io.StringIO()
            self.assertEqual(cs_gen.run_check(d, out, lint=None, root=d), 1, out.getvalue())
            self.assertIn('other.cs', out.getvalue())
            os.remove(os.path.join(p, 'other.cs'))
            with open(os.path.join(p, 'readme.txt'), 'a') as f:
                f.write('x')
            self.assertGreater(cs_gen.run_check(d, io.StringIO(), lint=None, root=d), 0)
# ==== kind campaign_folder: end ====


@unittest.skipUnless(os.path.isfile(MANUAL), 'the manual docs/CS_GEN.md is not beside the tools folder')
class Manual(unittest.TestCase):
    """What the manual quotes is what the tool writes."""
    def setUp(self):
        with open(MANUAL, encoding='utf-8') as f:
            self.text = f.read()

    def has(self, words):
        self.assertTrue(words in self.text, words)

    def test_version(self):
        self.has('\nVersion ' + cs_gen.VERSION + '. Free to use and share; not to be sold.\n')
        self.has('\n- **' + cs_gen.VERSION + '** ')

    def test_counts(self):
        words = {15: 'fifteen'}
        self.has('writes ' + words[len(cs_gen.KINDS)] + ' kinds of Starsiege')
        for kind in cs_gen.KINDS:
            self.has('`' + kind + '`')
        refused = sum(1 for name, spec, note in cs_gen.VECTORS if errors(spec))
        n = len(cs_gen.VECTORS)
        self.has('There are %d vectors, %d that build and %d\nrefused' % (n, n - refused, refused))
        self.has('all %d specs must' % n)
        # each kind's two numbers in section 9
        part = ' '.join(self.text[self.text.index('\n## 9. '):self.text.index('\n## 10. ')].split())
        for letters in ('ov', 'sw', 'oc', 'mi', 'pb', 'ch', 'na', 'hu', 'cp', 'cn', 'ct', 'cm', 'cf'):
            built = sum(1 for name, spec, note in cs_gen.VECTORS if re.match(letters + '[0-9]', name))
            ref = sum(1 for name, spec, note in cs_gen.VECTORS if re.match(letters + 'r[0-9]', name))
            self.assertTrue(re.search(r'`%s` [^`]*? %d and %d\b' % (letters, built, ref), part), (letters, built, ref))

    def test_quoted_output(self):
        """Every code block that follows an example spec, up to the next heading, is in what the spec gives."""
        made = None
        found = 0
        for m in re.finditer(r'(?ms)^(#+ [^\n]*)$|^```(\w*)\n(.*?)^```$', self.text):
            heading, lang, body = m.groups()
            if heading:
                place = heading
                if made and not heading.startswith('### '):
                    made = None
                if heading.startswith('### ') and 'xample' not in heading:
                    made = None
                continue
            if body.startswith('{"kind"'):
                spec = json.loads(body)
                self.assertEqual(errors(spec), [])
                made = texts(spec)
            elif made and lang == '' and re.search(r'(?m)[;{]$', body):
                for part in re.split(r'(?m)^ *\.\.\.\n', body):         # a line of three dots: lines left out
                    with self.subTest(heading=place):
                        self.assertTrue(any(part in t for t in made), part)
                found += 1
        self.assertGreater(found, 10)


if __name__ == '__main__':
    unittest.main()
