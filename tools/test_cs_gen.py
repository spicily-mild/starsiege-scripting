#!/usr/bin/env python3
"""Tests for cs_gen.py (standard library only):  python3 -I test_cs_gen.py

The test vectors (the folder cs_gen_vectors beside cs_gen.py in the release; ../examples/cs_gen in the source
tree) are the gate a JavaScript port of build() must pass byte for byte; these tests check that the Python oracle still gives them, that each refusal is given for its reason, that every refusal and
warning the code can give is given by some vector, that every script it writes passes cs_lint.py, and that the bytes
are stable (same spec, same bytes; LF or CR LF; one line end at the end).

They need cs_gen.py and the vectors folder (with its facts.json) only. Two tests need more and
are skipped, saying so, where it is not there: cs_lint.py beside cs_gen.py (the lint tests), and the stock scripts
and tool tables facts.json is made from (writing the vectors again).
"""
import os, sys, io, ast, json, copy, shutil, tempfile, unittest, subprocess
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cs_gen

ROOT = os.path.dirname(HERE)
VEC = cs_gen.vectors_dir()
FACTS = cs_gen.load_facts(os.path.join(VEC, 'facts.json'))      # the shipped facts: no tables needed
TABLES = cs_gen.tables_present()
LINT = cs_gen.default_lint()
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
            for f in os.listdir(VEC):
                shutil.copy(os.path.join(VEC, f), d)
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
        on_disk = set(os.listdir(VEC)) - {'vectors.csv'}
        self.assertEqual(listed, on_disk)
        for name, spec, note in cs_gen.VECTORS:
            self.assertIn(name + '.json', listed)

    @unittest.skipUnless(TABLES, 'the stock scripts and tool tables facts.json is made from are not here')
    def test_vectors_written_again_are_identical(self):
        with tempfile.TemporaryDirectory() as d:
            cs_gen.write_vectors(d)
            for f in os.listdir(VEC):
                with open(os.path.join(VEC, f), 'rb') as a, open(os.path.join(d, f), 'rb') as b:
                    self.assertEqual(a.read(), b.read(), f)

    def test_check_catches_a_changed_byte(self):
        with tempfile.TemporaryDirectory() as d:
            for f in os.listdir(VEC):
                shutil.copy(os.path.join(VEC, f), d)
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
        self.assertRefused(spec_with(BASE_MAP, music=['Impact']), 'music', 'not a track name')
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
                self.assertEqual(cs_gen.build(spec, FACTS), cs_gen.build(copy.deepcopy(spec), FACTS))
                # key order of the spec does not matter
                rev = dict(reversed(list(spec.items())))
                self.assertEqual(cs_gen.build(spec, FACTS), cs_gen.build(rev, FACTS))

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
                t = cs_gen.build(spec, FACTS)
                self.assertTrue(all(c in '\r\n' or 32 <= ord(c) <= 126 for c in t), name)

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


if __name__ == '__main__':
    unittest.main()
