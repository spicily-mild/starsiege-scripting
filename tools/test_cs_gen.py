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
import os, sys, io, re, ast, json, copy, hashlib, shutil, tempfile, unittest, subprocess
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
# private: a public 1.004 server is warned (Refusals.test_public_server_warns)
BASE_SERVER = {'kind': 'server_config', 'author': A, 'hostname': 'Test', 'missions': ['DM_Avalanche'], 'private': True}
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
        for name in [v[0] for v in cs_gen.VECTORS + cs_gen.PROJECT_VECTORS]:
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
        want |= {'ai_respawns.' + k for k in cs_gen.RESPAWN_KEYS}
        for k in ('vehicles', 'weapons', 'components'):
            want |= {k + '.' + kk for kk in cs_gen.ITEM_KEYS}
        self.assertEqual(want - used, set())

    def test_the_vectors_give_every_refusal_and_warning(self):
        """Every c.err(...), c.warn(...) and c.note(...) of the core is reached by some vector, so the bytes of every message are
        gated for a port."""
        with open(cs_gen.__file__, encoding='utf-8') as f:
            tree = ast.parse(f.read())
        sites = []
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ('err', 'warn', 'note')
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == 'c'):
                sites.append((node.lineno, node.end_lineno, node.func.attr))
        self.assertGreater(len(sites), 50)
        hit = []
        real_err, real_warn, real_note = cs_gen.Checker.err, cs_gen.Checker.warn, cs_gen.Checker.note

        def rec(real):
            def f(self, key, text):
                hit.append(sys._getframe(1).f_lineno)
                return real(self, key, text)
            return f
        with mock.patch.object(cs_gen.Checker, 'err', rec(real_err)), mock.patch.object(cs_gen.Checker, 'warn', rec(real_warn)), \
                mock.patch.object(cs_gen.Checker, 'note', rec(real_note)):
            for name, spec, note in cs_gen.VECTORS:
                cs_gen.check(spec, FACTS)
            for name, project, note, at_hand in cs_gen.PROJECT_VECTORS:
                cs_gen.check_project(project, FACTS, at_hand)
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
        # another prefix, or none, is said and not refused; the reader is told what a prefix is good for
        for gt, name, own, other in (('dm', 'CTF_X', 'DM_', 'capture the flag'), ('dm', 'TDM_X', 'DM_', 'team deathmatch'),
                                     ('ctf', 'dm_X', 'CTF_', 'deathmatch'), ('tdm', 'CTF_X', 'TDM_ or DM_', 'capture the flag'),
                                     ('dm', 'MyMap', 'DM_', None), ('tdm', 'KOTH_X', 'TDM_ or DM_', None)):
            s = spec_with(BASE_MAP, game_type=gt, mission_name=name)
            self.assertEqual(errors(s), [])
            w = warnings(s)
            self.assertEqual(len(w), 1, w)
            self.assertIn('"' + name + '" does not start with ' + own + '. ', w[0])
            self.assertIn('tells players and server owners what is played there', w[0])
            self.assertEqual('they will expect' in w[0], other is not None)
            if other:
                self.assertIn('they will expect ' + other + '.', w[0])
            self.assertIn('$missionName = "' + name + '";', cs_gen.build(s, FACTS))
        # what the prefix kept out before: nothing, a prefix alone, the scripts maps load, a device's name
        for name, words in (('', 'empty'), ('DM_', 'a name after'), ('tdm_', 'a name after'), ('CTF_', 'a name after'),
                            ('DMstdLib', 'a script that'), ('CNHSTDLIB', 'a script that'), ('respawnLib', 'a script that'),
                            ('Server_CTF', 'a script that'), ('com1', 'a device')):
            for gt in ('dm', 'tdm', 'ctf'):
                self.assertRefused(spec_with(BASE_MAP, game_type=gt, mission_name=name), 'mission_name', words)
        self.assertRefused(spec_with(BASE_MAP, mission_name='DM_A-B'), 'mission_name', 'letters, digits')
        self.assertEqual(errors(spec_with(BASE_MAP, game_type='tdm', mission_name='TDM_X')), [])
        self.assertEqual(errors(spec_with(BASE_MAP, game_type='tdm', mission_name='DM_X')), [])
        self.assertEqual(warnings(spec_with(BASE_MAP, game_type='tdm', mission_name='DM_X')), [])

    def test_public_server_warns(self):
        for s in (spec_with(BASE_SERVER, private=None), spec_with(BASE_SERVER, private=False)):
            w = warnings(s)
            self.assertEqual(len(w), 1, w)
            for words in ('private: ', '30 seconds', '2 and 4 minutes', '"private": true', 'master.cs'):
                self.assertIn(words, w[0])
        self.assertEqual(warnings(spec_with(BASE_SERVER, private=None, exe='1000')), [])
        self.assertEqual(warnings(BASE_SERVER), [])

    def test_blank_hostname_and_bare_stage(self):
        self.assertRefused(spec_with(BASE_SERVER, hostname='   '), 'hostname', 'spaces only')
        for name in ('DM_', 'tdm_', 'CTF_'):
            self.assertRefused(spec_with(BASE_SERVER, missions=[name], custom_maps_ok=True), 'missions item 1', 'only the beginning')

    def test_the_bad_character_is_named(self):
        for text, words in (('J\u00f6rg', 'Character 2, after "J", is a letter with two dots: write oe (U+00F6)'),
                            ('\u2019s', "Character 1 is a curly apostrophe: write ' (U+2019)"),
                            ('a\tb', 'Character 2, after "a", is a tab (U+0009)'),
                            ('a\x7f', 'is a control character: take it out (U+007F)'),
                            ('1234567890123456789\u00e9', 'Character 20, after "567890123456789", is an accented letter: write the plain one (U+00E9)'),
                            ('ok \U0001f600', 'Character 4, after "ok ", is one that the game\'s scripts cannot be given (U+1F600)')):
            self.assertRefused(spec_with(BASE_MAP, author=text), 'author', words)
        self.assertEqual(cs_gen.bad_char('one\ntwo\n\u2013', True), '. Character 9 is a long dash: write - (U+2013)')
        self.assertEqual(cs_gen.bad_char('one\ntwo', True), '')
        self.assertEqual(cs_gen.bad_char(5, True), '')

    def test_items_that_change_nothing(self):
        for k, words in (('vehicles', 'no player can take a vehicle'), ('weapons', 'no weapon is allowed'),
                         ('components', 'no component is allowed')):
            w = warnings(spec_with(BASE_SERVER, **{k: {'all': False}}))
            self.assertTrue(len(w) == 1 and w[0].startswith(k + ': ') and words in w[0], w)
            n = FACTS['data'][k[:-1]][0]
            w = warnings(spec_with(BASE_SERVER, **{k: {'on': [n]}}))
            self.assertTrue(len(w) == 1 and w[0].startswith(k + '.on: changes nothing'), w)
            self.assertEqual(warnings(spec_with(BASE_SERVER, **{k: {'all': False, 'on': [n]}})), [])
            self.assertEqual(warnings(spec_with(BASE_SERVER, **{k: {'off': [n]}})), [])
        self.assertEqual(warnings(spec_with(BASE_SERVER, items_form='set_allowed_items', vehicles={'all': 'default', 'on': [29]})), [])

    def test_custom_team_maps(self):
        def more(**kw):
            return [w for w in warnings(spec_with(BASE_SERVER, custom_maps_ok=True, **kw)) if 'not a stock map' not in w]
        for name in ('CTF_Friends', 'tdm_yard'):
            w = more(missions=[name])
            self.assertTrue(len(w) == 1 and 'team map by its name' in w[0], w)
        self.assertEqual(more(missions=['DM_Yard', 'MyMap', 'TDMyard']), [])
        for teams, n in ((['purple', 'blue'], 0), (['red', 'blue'], 1), (['red', 'blue', 'purple'], 1)):
            self.assertEqual(len(more(missions=['CTF_Friends'], team_play=True, teams=teams)), n)
            self.assertEqual(more(missions=['TDM_Yard'], team_play=True, teams=teams), [])

    def test_log_file(self):
        t = cs_gen.build(BASE_SERVER, FACTS)
        self.assertNotIn('missionLogFile', t)
        self.assertEqual(cs_gen.build(spec_with(BASE_SERVER, log_file=''), FACTS), t)
        t = cs_gen.build(spec_with(BASE_SERVER, log_file='my.log'), FACTS)
        self.assertIn('\n$missionLogFile = "my.log";\n', t)
        head = t[:t.index('\n\n')]
        for words in ('the file my.log in the game\'s main folder', 'NAMES AND NETWORK ADDRESSES (IP)', 'only grows'):
            self.assertIn(words, head)
        for bad in ('logs/a.txt', 'logs\\a.txt', 'log', 'log.cs', '.txt', 'my log.txt', 'x' * 28 + '.txt'):
            self.assertTrue(errors(spec_with(BASE_SERVER, log_file=bad)), bad)
        self.assertRefused(spec_with(BASE_SERVER, log_file='nul.txt'), 'log_file', 'device')
        self.assertRefused(spec_with(BASE_SERVER, log_file='CONSOLE.LOG'), 'log_file', 'the game\'s own')

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_what_the_manual_says_of_the_log(self):
        """Which stock script writes which line of the mission log, as the manual's table has it."""
        vol = cs_gen.stock_vol_files(ROOT)

        def funcs(path):
            text = cs_gen.read_text(path)
            return {m.group(1).lower(): m.group(2) for m in re.finditer(r'(?ms)^function\s+([\w:]+)[^\n]*\n(.*?)^\}', text)}
        std, mp, dm, ctf = [funcs(vol[n]) for n in ('missionstdlib.cs', 'multiplayerstdlib.cs', 'dmstdlib.cs', 'ctfstdlib.cs')]
        self.assertIn('logStandardMissionEnd();', std['onmissionend'])
        self.assertIn('player::onRemoveLog(', std['player::onremove'])
        self.assertNotIn('Log(', mp['player::onremove'])                 # it takes the place of missionStdLib.cs's: no line on leaving
        self.assertIn('player::onAddLog(', dm['player::onadd'])
        self.assertNotIn('Log(', ctf['player::onadd'])
        for lib in (dm, ctf):
            self.assertIn('vehicle::onDestroyedLog(', lib['vehicle::ondestroyed'])
        self.assertIn('getConnection(', std['vehicle::ondestroyedlog'])
        folder = os.path.join(ROOT, 'game_scripts', 'stock1004_loose', 'multiplayer')
        maps = {f[:-3]: funcs(os.path.join(folder, f)) for f in os.listdir(folder) if f[:-3] in FACTS['stock_maps']}
        self.assertEqual(len(maps), 24)
        self.assertEqual([m for m in maps if 'logStandardMissionStart' in maps[m]['onmissionload']], ['CTF_Balance_of_Power'])
        self.assertEqual([m for m in maps if 'onmissionend' in maps[m]], [])
        own = {m: 'vehicle::onDestroyedLog(' in maps[m]['vehicle::ondestroyed'] for m in maps if 'vehicle::ondestroyed' in maps[m]}
        self.assertEqual(own, {'WAR_Martian_Standoff': True, 'Starsiege_Football': False})

    def test_silent_planets(self):
        self.assertEqual(sorted(p for p in FACTS['planet_sounds'] if not FACTS['planet_sounds'][p]),
                         ['europa', 'mercury', 'moon', 'pluto', 'temperate', 'titan'])
        self.assertTrue(any('"titan" is silent' in w for w in warnings(spec_with(BASE_MAP, planet_sound='titan'))))
        self.assertEqual(warnings(spec_with(BASE_MAP, planet_sound='mars')), [])

    def test_what_a_silent_planet_is_told(self):
        """The checker's own words, and then the key of this kind; only the first sentence when the script has another sound."""
        self.assertEqual({p: v[0] for p, v in FACTS['silent_planets'].items()}, {
            'europa': 'ice', 'pluto': 'ice', 'mercury': 'earthquake', 'moon': 'meteor', 'titan': 'meteor', 'temperate': 'storm'})
        files = {'mercury': 'CA1.cs to CA4.cs', 'moon': 'cb3.cs', 'titan': 'hd2.cs', 'temperate': 'cd1.cs', 'europa': "not Dynamix's own", 'pluto': "not Dynamix's own"}
        ov = {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_Test_Map'}
        cnh = {'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH_Test', 'bases': [cs_gen.CH_BASE]}
        hunter = {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT_Test', 'music': ['SS1']}
        king = {'kind': cs_gen.MOS_KIND, 'author': A, 'mode': 'king_of_the_hill', 'stock_map': 'DM_Avalanche', 'mission_name': 'KOTH_Test'}
        nasherc = {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_T', 'track_name': 'T', 'checkpoint1': cs_gen.NA_CP1, 'checkpoint2': cs_gen.NA_CP2}
        told = lambda spec: [w for w in warnings(spec) if 'is silent' in w]
        for p, (sound, words) in FACTS['silent_planets'].items():
            self.assertIn(files[p], words)
            planets = sound in FACTS['planet_sounds']
            for base, end in ((BASE_MAP, '"weather_sound": "%s" beside it' % sound), (ov, '"weather_sound": "%s" beside it' % sound),
                              (cnh, '"weather_sounds": ["%s"] beside it' % sound), (hunter, 'below %sSounds();' % p), (king, 'below %sSounds();' % p)):
                w, = told(spec_with(base, planet_sound=p))
                self.assertIn('It does no harm. ' + words + '. ', w)
                self.assertTrue(w.endswith('Here that is "planet_sound": "%s"' % sound if planets else end), w)
            w, = told(spec_with(nasherc, sounds=[p]))
            self.assertTrue(w.endswith('"%s" in its place' % sound if planets else '"%s" beside it in "sounds"' % sound), w)
            for spec in (spec_with(BASE_MAP, planet_sound=p, weather_sound='wind'), spec_with(cnh, planet_sound=p, weather_sounds=['wind']),
                         spec_with(nasherc, sounds=[p, 'wind']), spec_with(nasherc, sounds=['wind', p]),
                         spec_with(king, stock_map='CTF_Winter_Wasteland', planet_sound=p)):
                w, = told(spec)
                self.assertTrue(w.endswith('It does no harm'), w)

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_what_is_suggested_is_heard(self):
        """With the suggested key the checker's note is gone, and so is the suggestion."""
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'DM_Test.cs')

            def notes(spec):
                with open(p, 'wb') as f:
                    f.write(cs_gen.build(spec, FACTS).encode('ascii'))
                r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_lint.py'), '--json', p], capture_output=True)
                return [n['text'] for n in json.loads(r.stdout.decode('utf-8'))[p]['notes'] if n['rule'] == 'planet-sounds']
            for planet, (sound, words) in FACTS['silent_planets'].items():
                n, = notes(spec_with(BASE_MAP, planet_sound=planet))
                self.assertIn(words, n)
                better = {'planet_sound': sound} if sound in FACTS['planet_sounds'] else {'planet_sound': planet, 'weather_sound': sound}
                self.assertEqual(notes(spec_with(BASE_MAP, **better)), [])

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
        self.assertIn('$serverHeartBeat = false;', t)
        self.assertNotIn('HeartBeat', cs_gen.build(spec_with(BASE_SERVER, private=None), FACTS))
        t = cs_gen.build(spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X', teams=['blue', 'purple']), FACTS)
        self.assertIn('$maxFlagCount = 8;\n$flagValue = 5;\n$carrierValue = 2;\n$killPoints = 1;\n$deathPoints = 1;\n'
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


STOCK_CTF = os.path.join(ROOT, 'game_scripts', 'stock1004_loose', 'multiplayer')
RED = {'group': 'MissionGroup/AI/red', 'way': 'normal'}
SHIP = {'group': 'MissionGroup/AI/blue', 'way': 'ship', 'place': 'MissionGroup/AI/landing'}


def respawn_spec(gt='tdm', groups=None, **kw):
    """A map_script with ai_respawns: the settings in kw."""
    r = dict(kw, groups=[RED] if groups is None else groups)
    return {'kind': 'map_script', 'author': A, 'game_type': gt, 'mission_name': gt.upper() + '_Test_Map', 'ai_respawns': r}


class FlagLimit(unittest.TestCase):
    def test_default_is_the_stock_maps_eight(self):
        ctf = spec_with(BASE_MAP, game_type='ctf', mission_name='CTF_X')
        self.assertIn('\n$maxFlagCount = 8;\n', cs_gen.build(ctf, FACTS))
        self.assertIn('\n$maxFlagCount = 8;\n', cs_gen.build(spec_with(ctf, ctf={'flag_time': 100}), FACTS))
        self.assertIn('\n$maxFlagCount = 4;\n', cs_gen.build(spec_with(ctf, ctf={'max_flag_count': 4}), FACTS))

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_the_six_stock_maps(self):
        got = [re.findall(r'(?m)^\$maxFlagCount\s*=\s*(\d+);', cs_gen.read_text(os.path.join(STOCK_CTF, f)))
               for f in sorted(os.listdir(STOCK_CTF)) if f.startswith('CTF_')]
        self.assertEqual(got, [[str(cs_gen.CTF_DEFAULTS['max_flag_count'])]] * 6)


class Respawns(unittest.TestCase):
    """map_script's ai_respawns and player_pods, and the library respawnLib.cs they need."""
    assertRefused = Refusals.assertRefused

    def test_off_by_default(self):
        t = cs_gen.build(BASE_MAP, FACTS)
        for word in ('rwn_', 'respawnLib', 'onMissionEnd', 'vehicle::'):
            self.assertNotIn(word, t)
        self.assertEqual(cs_gen.own_libraries(BASE_MAP), [])

    def test_player_pods_alone(self):
        spec = spec_with(BASE_MAP, player_pods='meteor')
        self.assertEqual((errors(spec), warnings(spec)), ([], []))
        self.assertEqual(cs_gen.own_libraries(spec), ['respawnLib.cs'])
        t = cs_gen.build(spec, FACTS)
        self.assertIn('exec("DMstdLib.cs");\nexec("respawnLib.cs");\n\nfunction setDefault', t)
        self.assertIn('   rwn_playerPod(%this);\n}\n', t)
        self.assertNotIn('vehicle::onDestroyed', t)
        self.assertNotIn('rwn_add', t)
        self.assertNotIn('onMissionStart', t)
        self.assertRefused(spec_with(BASE_MAP, player_pods='inside'), 'player_pods', 'crash the game')
        self.assertRefused(spec_with(BASE_MAP, player_pods='pod'), 'player_pods', 'not one of: meteor')

    def test_head(self):
        t = cs_gen.build(respawn_spec(groups=[RED, SHIP]), FACTS)
        head = t[:t.index('\n\n')]
        self.assertIn('// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).\n', head)
        self.assertIn('// ' + FACTS['own_libraries']['respawnLib.cs']['sha256'] + '\n', head)
        for path in ('MissionGroup/AI/red', 'MissionGroup/AI/blue', 'MissionGroup/AI/landing'):
            self.assertIn(path, head)
        self.assertIn('A ship carries 4 at most', head)
        self.assertIn('HoldPosition', head)
        for words in ('A ship carries', 'HoldPosition'):
            self.assertNotIn(words, cs_gen.build(respawn_spec(), FACTS))
        jumps, lost = '// One of those aboard jumps out of a ship', ' lost until the map is loaded again'
        for on, mode, want in ((True, 'for_good', (True, '// Who does not get out is' + lost)), (True, 'next_ship', (True, None)),
                               (False, 'for_good', (False, '// Those aboard are' + lost)), (False, 'next_ship', (False, None))):
            h = cs_gen.build(respawn_spec(groups=[SHIP], ship_jumper=on, ship_lost=mode), FACTS)
            self.assertEqual((jumps in h, '// Nobody gets out of a ship that is shot down.\n' in h), (want[0], not want[0]))
            self.assertEqual(lost in h, want[1] is not None)
            self.assertIn(want[1] or '', h)
        self.assertIn(jumps, head)                                     # the default
        self.assertNotIn(lost, cs_gen.build(respawn_spec(), FACTS))
        for load in (1, 1.0):                                          # nobody else is aboard
            h = cs_gen.build(respawn_spec(groups=[SHIP], ship_load=load), FACTS)
            self.assertIn('// A ship carries one vehicle.\n// The one aboard jumps out of a ship that is shot down', h)
            self.assertNotIn('One of those aboard', h)
        self.assertIn('A ship carries 7 at most', cs_gen.build(respawn_spec(groups=[SHIP], ship_load=7), FACTS))

    def test_order_and_our_line_last(self):
        for gt, stock in (('tdm', 'DMstdLib.cs'), ('ctf', 'CTFstdLib.cs')):
            t = cs_gen.build(spec_with(respawn_spec(gt), planet_sound='ice', player_pods='meteor'), FACTS)
            at = [t.index(w) for w in ('exec("%s");' % stock, 'exec("respawnLib.cs");', 'function onMissionStart()',
                                       'iceSounds();', 'rwn_add(', 'function onMissionEnd()', 'logStandardMissionEnd();',
                                       'rwn_stop();', 'function vehicle::onAdd', 'rwn_playerPod(%this);\n}',
                                       'function vehicle::onDestroyed(', 'rwn_onDestroyed(%destroyed);\n}')]
            self.assertEqual(at, sorted(at), gt)
            for name in ('vehicle::onAdd', 'vehicle::onDestroyed'):
                body = '\n'.join(FACTS['stock_callbacks'][stock][name][2:-1])
                self.assertIn('   // left over from ' + stock + '\n' + body + '\n\n   // added by this map', t)

    def test_ctf_count(self):
        """CTFstdLib.cs takes a computer vehicle off its team's count and never adds it: respawnLib.cs's cure, a proposal."""
        cure = '   if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);\n'
        t = cs_gen.build(respawn_spec('ctf'), FACTS)
        self.assertIn('function onMissionStart()\n{\n   initGlobalVars();\n', t)
        self.assertLess(t.index(cure), t.index('   adjTeamCount(%team, -1);\n'))
        self.assertIn('{\n   // A proposal, in no script we know.', t)
        self.assertNotIn('adjTeamCount', cs_gen.build(respawn_spec('tdm'), FACTS))

    def test_settings(self):
        """A setting is written only where it differs from the library's own."""
        lib = FACTS['own_libraries']['respawnLib.cs']['settings']
        same = {k: lib[v] for k, v in cs_gen.RESPAWN_VARS}
        self.assertEqual(same['ship_jumper'], 1)                       # the library counts; the key is on or off
        same['ship_jumper'] = True
        plain = cs_gen.build(respawn_spec(groups=[RED, SHIP]), FACTS)
        self.assertEqual(cs_gen.build(respawn_spec(groups=[RED, SHIP], **same), FACTS), plain)
        self.assertNotIn('Settings of respawnLib.cs', plain)
        t = cs_gen.build(respawn_spec(groups=[RED, SHIP], wait=61, pod_sound=True, ship_lost='next_ship'), FACTS)
        self.assertIn('// Settings of respawnLib.cs that this map changes\n$rwn_wait = 61;\n$rwn_podSound = true;\n'
                      '$rwn_shipLost = "next_ship";\n\n', t)
        self.assertNotIn('$rwn_shipJumper', t)
        t = cs_gen.build(respawn_spec(groups=[SHIP], ship_jumper=False), FACTS)
        self.assertIn('// Settings of respawnLib.cs that this map changes\n$rwn_shipJumper = 0;\n\n', t)

    def test_ranges(self):
        for key, bad, good in (('wait', (0, 1.5, '60'), (1, 999999)), ('pod_height', (99, 10001), (100, 10000)),
                               ('ship_load', (0, 9), (1, 8)), ('ship_longest', (-1,), (0, 180)), ('ship_hover', (0,), (1,)),
                               ('human_ship', (18, 19, '130', True), (92, 111, 130, 132)), ('cybrid_ship', (93,), (92.0,)),
                               ('pod_sound', (1,), (True, False)), ('ship_jumper', (1, 0, 'on'), (True, False)), ('ship_lost', ('never',), ('for_good', 'next_ship'))):
            for v in bad:
                self.assertRefused(respawn_spec(groups=[RED, SHIP], **{key: v}), 'ai_respawns.' + key, 'must be' if key != 'ship_lost' else 'not one of')
            for v in good:
                self.assertEqual(errors(respawn_spec(groups=[RED, SHIP], **{key: v})), [], (key, v))

    def test_messages_do_not_echo_numbers(self):
        for e in errors(respawn_spec(groups=[RED], wait=1234567, pod_height=1234567, ship_load=1234567, human_ship=1234567)):
            self.assertNotIn('1234567', e)

    def test_groups(self):
        at = 'ai_respawns.groups item 2'
        self.assertRefused(respawn_spec(groups=[RED, dict(RED, group='missiongroup\\ai\\Red')]), at + '.group', 'earlier item')
        self.assertRefused(respawn_spec(groups=[RED, dict(SHIP, place='MissionGroup\\AI\\red')]), at + '.place', 'group of vehicles')
        self.assertRefused(respawn_spec(groups=[dict(RED, place=RED['group'])]), 'ai_respawns.groups item 1.place', 'group of vehicles')
        for orders in ('MissionGroup/AI/red', 'missiongroup\\ai\\RED', 'MissionGroup/AI/blue'):
            self.assertRefused(respawn_spec(groups=[RED, dict(SHIP, orders=orders)]), at + '.orders', 'group of vehicles')
        self.assertRefused(respawn_spec(groups=[RED, {'group': 'MissionGroup/a"b', 'way': 'pod'}]), at + '.group', 'plain text')
        self.assertRefused(respawn_spec('dm', [SHIP]), 'ai_respawns.groups item 1.way', 'team play')
        self.assertEqual(errors(respawn_spec('ctf', [SHIP])), [])
        # "" is the library's word for "none", so it is taken for a key left out
        self.assertEqual(cs_gen.build(respawn_spec(groups=[dict(RED, place='', orders='')]), FACTS),
                         cs_gen.build(respawn_spec(), FACTS))
        t = cs_gen.build(respawn_spec(groups=[dict(RED, group='MissionGroup\\AI\\red')]), FACTS)
        self.assertIn('rwn_add("MissionGroup\\\\AI\\\\red", "normal", "", "");', t)

    def test_warnings(self):
        def keys(spec):
            return [w.split(':')[0] for w in warnings(spec)]
        self.assertEqual(keys(respawn_spec(wait=5)), [])
        # a path into a group of vehicles: a marker, or one of the vehicles? Only the .mis knows
        for key in ('place', 'orders'):
            for path in ('MissionGroup/AI/red/leader', 'missiongroup\\ai\\RED\\x\\y'):
                self.assertEqual(keys(respawn_spec(groups=[dict(RED, **{key: path})])), ['ai_respawns.groups item 1.' + key])
            self.assertEqual(keys(respawn_spec(groups=[dict(RED, **{key: 'MissionGroup/AI/redLanding'})])), [])
        # one vehicle to a ship: no group is too small
        self.assertEqual(keys(respawn_spec(groups=[SHIP], ship_load=1.0)), [])
        self.assertEqual(keys(respawn_spec(groups=[SHIP], ship_load=2)), ['ai_respawns.groups'])
        self.assertEqual(keys(respawn_spec(ship_load=5, pod_sound=True)), ['ai_respawns.pod_sound', 'ai_respawns.ship_load'])
        self.assertEqual(keys(respawn_spec(groups=[SHIP], wait=5, ship_load=5)), ['ai_respawns.groups', 'ai_respawns.wait'])
        self.assertEqual(keys(respawn_spec(ship_jumper=False)), ['ai_respawns.ship_jumper'])
        self.assertEqual(keys(respawn_spec(groups=[dict(SHIP, place='')])),
                         ['ai_respawns.groups item 1.place', 'ai_respawns.groups'])
        self.assertEqual(keys(spec_with(respawn_spec(groups=[SHIP], wait=5, pod_height=500), allow_deathmatch=True)),
                         ['ai_respawns.groups', 'allow_deathmatch'])

    def test_redrop(self):
        t = cs_gen.build(respawn_spec(groups=[dict(RED, place='redrop')]), FACTS)
        self.assertIn('   rwn_add("MissionGroup/AI/red", "normal", "redrop", "");', t)
        self.assertIn('\n// DROP POINTS: ', t)
        self.assertIn('MissionGroup/DropPointGroup1 is for Yellow, 2 for Blue, 3 for Red and 4 for Purple', t)
        self.assertNotIn('DROP POINTS', cs_gen.build(respawn_spec(), FACTS))
        dm = respawn_spec('dm', [dict(RED, place='redrop')])
        self.assertIn('In a deathmatch it is MissionGroup/DropPointGroup,', cs_gen.build(dm, FACTS))
        self.assertNotIn('is for Yellow', cs_gen.build(spec_with(dm, allow_team_play=False), FACTS))
        self.assertRefused(respawn_spec(groups=[dict(SHIP, place='redrop')]), 'ai_respawns.groups item 1.place', 'not for a ship')
        self.assertRefused(respawn_spec(groups=[dict(RED, place='Redrop')]), 'ai_respawns.groups item 1.place', 'must be written "redrop"')

    def test_squad(self):
        def made(squad):
            return cs_gen.build(respawn_spec(groups=[dict(RED, squad=squad)]), FACTS)
        self.assertIn('", "");\n   rwn_squad("MissionGroup/AI/red", "");\n', made(True))
        self.assertIn('\n   rwn_squad("MissionGroup/AI/red", "SingleFile");\n', made('SingleFile'))
        self.assertIn('They are a squad, 7 vehicles at most', made('Pickup'))
        self.assertEqual(made(False), cs_gen.build(respawn_spec(), FACTS))
        at = 'ai_respawns.groups item 1.squad'
        for bad in ('', 'my wedge', '1st', 5, None, ['Delta']):
            self.assertRefused(respawn_spec(groups=[dict(RED, squad=bad)]), at, 'must be true, or the name of a formation')
        self.assertRefused(respawn_spec(groups=[dict(RED, squad='DELTA')]), at, 'must be written "Delta"')
        for squad, words in ((True, None), ('Delta', None), ('SingleFile', None), ('Pickup', 'has 7 places'), ('mine', 'newFormation()')):
            got = [w for w in warnings(respawn_spec(groups=[dict(RED, squad=squad)])) if w.startswith(at)]
            self.assertEqual([words in w for w in got], [True] if words else [], squad)
        self.assertIn('enemy', '\n'.join(warnings(respawn_spec('dm', [dict(RED, squad=True)]))))
        both = spec_with(respawn_spec(groups=[dict(RED, squad=True)]), allow_deathmatch=True)
        self.assertIn('shoot at each other', '\n'.join(warnings(both)))

    def test_first_orders(self):
        order = {'who': 'MissionGroup/AI/red', 'to': 'MissionGroup/AI/path'}
        text = cs_gen.build(spec_with(respawn_spec(), orders=[order]), FACTS)
        self.assertIn('   order(getObjectId("MissionGroup/AI/red"), Guard, "MissionGroup/AI/path");\n}\n', text)
        self.assertNotIn('order at the start', text)                 # the head's line for groups that have none
        for who in ('missiongroup\\ai\\RED', 'MissionGroup/AI/red/leader'):
            self.assertRefused(spec_with(respawn_spec(groups=[dict(RED, squad=True)]), orders=[dict(order, who=who)]), 'orders item 1.who', 'a squad')
        self.assertEqual(errors(spec_with(respawn_spec(groups=[dict(RED, squad=True)]), orders=[dict(order, who='MissionGroup/AI/redder')])), [])
        # an order for a group goes to the groups inside it too: not for one round a squad; and the head does not say "no order at the start"
        self.assertRefused(spec_with(respawn_spec(groups=[dict(RED, squad=True)]), orders=[dict(order, who='MissionGroup\\ai')]), 'orders item 1.who', 'holds a squad')
        for who in ('MissionGroup/AI', 'MissionGroup/AI/red/leader'):
            self.assertNotIn('order at the start', cs_gen.build(spec_with(respawn_spec(), orders=[dict(order, who=who)]), FACTS), who)
        self.assertIn('no order at the start', cs_gen.build(spec_with(respawn_spec(), orders=[dict(order, who='MissionGroup/AI/redder')]), FACTS))

    @unittest.skipUnless(TABLES, 'the libraries and the stock scripts are not here')
    def test_the_new_forms_are_there(self):
        lib = FACTS['own_libraries']['respawnLib.cs']
        folder = os.path.join(ROOT, *lib['folder'].split('/'))
        text = cs_gen.read_text(os.path.join(folder, 'respawnLib.cs'))
        example = cs_gen.read_text(os.path.join(folder, 'TDM_Squads.cs'))
        self.assertIn('%place == "' + cs_gen.RESPAWN_REDROP + '"', text)
        self.assertIn('rwn_squad(group, formation);', text)
        self.assertIn('"normal", "redrop", ', example)
        self.assertIn('rwn_squad(%patrol, "");', example)
        self.assertIn('%formation = "Delta";', text)
        for name in cs_gen.SQUAD_FORMS:
            self.assertIn(name, FACTS['formations'])
        stock = os.path.join(ROOT, 'game_scripts', 'retail', 'multiplayer')
        for name, form in (('DM_Moonstrike.cs', '$server::HudMapViewOffsetX = -1400;'), ('DM_Twin_Siege.cs', '// move the map\n$server::HudMapViewOffsetX'),
                           ('WAR_Martian_Standoff.cs', 'order( $yellowHerc1, guard, $yellowHerc1Path );'),
                           ('DM_Lunacy.cs', 'function EasterEgg::trigger::onEnter(%this, %object)'), ('DM_Impact.cs', 'Say(0, 0, "')):
            self.assertIn(form, cs_gen.read_text(os.path.join(stock, name)), name)

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean_with_the_library(self):
        with tempfile.TemporaryDirectory() as d:
            lib = os.path.join(d, 'lib.csv')
            with open(lib, 'w', encoding='ascii') as f:
                f.write('name,params,file,calls\n' + ''.join('%s,%d,respawnLib.cs,\n' % (n, p) for n, p in
                                                             FACTS['own_libraries']['respawnLib.cs']['functions']))
            for gt in ('dm', 'tdm', 'ctf'):
                spec = spec_with(respawn_spec(gt, [RED] if gt == 'dm' else [RED, SHIP]), player_pods='meteor')
                p = os.path.join(d, spec['mission_name'] + '.cs')
                with open(p, 'wb') as f:
                    f.write(cs_gen.build(spec, FACTS).encode('ascii'))
                for exe in cs_gen.LINT_EXES:
                    self.assertEqual(cs_gen.lint_file(p, exe, True, None, [lib]), (None, []), (gt, exe))

    def test_facts_hold_no_library_text(self):
        for name, lib in FACTS['own_libraries'].items():
            self.assertTrue(set(lib) <= {'sha256', 'folder', 'functions', 'settings', 'ships', 'ship_load_max', 'squad_most', 'places', 'nearest'}, name)

    @unittest.skipUnless(TABLES, 'the libraries and the stock scripts are not here')
    def test_the_forms_are_the_library_s(self):
        """What the script types is what respawnLib.cs's own head and example map say to type."""
        lib = FACTS['own_libraries']['respawnLib.cs']
        folder = os.path.join(ROOT, *lib['folder'].split('/'))
        text = cs_gen.read_text(os.path.join(folder, 'respawnLib.cs'))
        head = text[:text.index('\n\n')]
        example = cs_gen.read_text(os.path.join(folder, 'TDM_Respawns.cs'))
        for form in ('exec("respawnLib.cs");', 'rwn_stop();', 'rwn_playerPod(%this);', 'rwn_onDestroyed(%destroyed);',
                     'logStandardMissionEnd();'):
            self.assertIn(form, head)
            self.assertIn(form, example)
        self.assertIn('if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);', head)
        self.assertIn('rwn_add(group, way, place, orders);', head)
        for key, var in cs_gen.RESPAWN_VARS:
            self.assertIn('\n' + var + ' = ' + cs_gen.respawn_value(key, lib['settings'][var]) + ';', text)
        for word in cs_gen.RESPAWN_WAYS + cs_gen.RESPAWN_LOST:
            self.assertIn('"' + word + '"', text)
        # the example map's callbacks are the same stock text
        for name in ('vehicle::onAdd', 'vehicle::onDestroyed'):
            self.assertIn('\n'.join(FACTS['stock_callbacks']['DMstdLib.cs'][name][2:-1]), example)

    def test_build_says_where_the_library_is(self):
        with tempfile.TemporaryDirectory() as d:
            sp, out = os.path.join(d, 's.json'), os.path.join(d, 'DM_Test_Map.cs')
            with open(sp, 'w') as f:
                json.dump(spec_with(BASE_MAP, player_pods='meteor'), f)
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, out], capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn(b'The script needs respawnLib.cs beside it', r.stdout)
            self.assertEqual(sorted(os.listdir(d)), ['DM_Test_Map.cs', 's.json'])     # the script only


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
        self.assertEqual(warnings(BASE_HUNTER), ['planet_sound: "pluto" is silent: plutoSounds() of the stock missionStdLib.cs '
                                                 'plays no sound. It does no harm. ' + FACTS['silent_planets']['pluto'][1] +
                                                 '. Here that is "planet_sound": "ice"'])
        self.assertEqual(cs_gen.check(spec_with(BASE_HUNTER, planet_sound='ice'), FACTS), {'errors': [], 'warnings': []})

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

    def test_destroy(self):
        raiders = {'short': 'x', 'destroy': {'class': 'Raiders', 'group': 'MissionGroup/Raiders'}}
        t = self.built(objectives=[raiders])
        self.assertEqual(script_function(t, 'Raiders::vehicle::onDestroyed'),
                         'function Raiders::vehicle::onDestroyed(%this, %who)\n{\n'
                         '   if(isGroupDestroyed("MissionGroup/Raiders") && missionObjective1.status == *IDSTR_OBJ_ACTIVE)\n   {\n'
                         '      missionObjective1.status = *IDSTR_OBJ_COMPLETED;\n      if(missionObjStatus() == ALL_COMPLETED)\n'
                         '         schedule("forceToDebrief();", 3.0);\n   }\n}')
        self.assertIn('Class: Raiders)', t)
        self.assertNotIn('Nothing in this file completes', t)
        # one beside the mission's goal ends nothing, and the rewards come from one place only
        t = self.built(objectives=[{'short': 'y'}, dict(raiders, primary=False)], rewards={'tech_level': 4})
        body = script_function(t, 'Raiders::vehicle::onDestroyed')
        self.assertIn('missionObjective2.status = ', body)
        for words in ('forceToDebrief', 'doInventory', 'ALL_COMPLETED'):
            self.assertNotIn(words, body)
        self.assertNotIn('the mission is won when', t)
        self.assertIn('Nothing in this file completes objective 1.', t)
        body = script_function(self.built(objectives=[raiders], rewards={'tech_level': 4}), 'Raiders::vehicle::onDestroyed')
        self.assertLess(body.index('doInventory();'), body.index('schedule('))
        for bad in ('1st', 'IDx', 'player', 'If', '', 'a b', 'x' * 32, 5, None):
            s = spec_with(BASE_MISSION, objectives=[{'short': 'x', 'destroy': {'class': bad, 'group': 'MissionGroup/a'}}])
            self.assertRefused(s, 'objectives item 1.destroy.class', '')
        for good in ('Idle', 'x' * 31, '_1'):
            self.assertEqual(errors(spec_with(BASE_MISSION, objectives=[{'short': 'x', 'destroy': {'class': good, 'group': 'MissionGroup/a'}}])), [])

    def test_the_start_and_the_file_of_one_s_own(self):
        t = self.built(border=BORDER, first_nav='MissionGroup\\Nav', patrols=[{'group': 'MissionGroup/a', 'path': 'MissionGroup/b'}], own_code=True)
        lines = script_function(t, 'onSPClientInit').split('\n')
        self.assertEqual(lines[-4:], ['   schedule("setNavMarker(\\"MissionGroup\\\\\\\\Nav\\", true, -1);", 2.0);',
                                      '   order("MissionGroup/a", Guard, "MissionGroup/b");', '   init();', '}'])
        self.assertTrue(t.endswith('\nexec("tm1_code.cs");\n'))
        self.assertNotIn('YOUR OWN CODE STARTS HERE', t)
        self.assertIn('DO NOT WRITE INTO THIS FILE', t)
        f = self.built(own_code=False)
        self.assertNotIn('exec(', f)
        self.assertNotIn('init();', f)
        self.assertNotIn('YOUR OWN CODE STARTS HERE', f)
        self.assertTrue(f.endswith('3.0);\n}\n'))
        self.assertEqual(self.built(mis_made=True), self.built())
        self.assertEqual(errors(spec_with(BASE_MISSION, first_nav='MissionGroup/' + 'x' * 187)), [])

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


# ==== kind four_horsemen: start ====
FH_FOUR = [{'x': -1200, 'y': 800}, {'x': 1300, 'y': 750}, {'x': 1100, 'y': -900}, {'x': -1000, 'y': -1100}]


def fh_spec(*maps, **kw):
    """maps: names, each with four bases, or [name, bases]."""
    items = [{'mission': m, 'bases': FH_FOUR} if isinstance(m, str) else {'mission': m[0], 'bases': m[1]} for m in maps]
    return dict({'kind': 'four_horsemen', 'author': A, 'maps': items}, **kw)


class FourHorsemen(unittest.TestCase):
    assertRefused = Refusals.assertRefused

    def test_registered(self):
        self.assertIn('four_horsemen', cs_gen.KINDS)
        self.assertEqual(cs_gen.KIND_LIBRARIES['four_horsemen'], ['RocksHorsemen.cs'])
        self.assertEqual(cs_gen.own_libraries(fh_spec('DM_X')), ['horsemenNavs.cs'])
        lib = FACTS['libraries']['RocksHorsemen.cs']
        self.assertEqual((lib['version'], lib['authors'], lib['date']), ('1.1', None, None))
        self.assertEqual((errors(fh_spec('DM_X')), warnings(fh_spec('DM_X'))), ([], []))

    def test_script(self):
        t = cs_gen.build(fh_spec('DM_My_Map', ['DM_Other', FH_FOUR[:2]]), FACTS)
        body = t[t.index('\n\n') + 2:]
        self.assertEqual(body, 'exec("RocksStuff\\\\horsemenNavs.cs");\n\n'
                               '// The bases of each map: map, base, metres to the east, metres to the north\n'
                               'hmn_place("DM_My_Map", "YellowBase", -1200, 800);\n'
                               'hmn_place("DM_My_Map", "RedBase", 1300, 750);\n'
                               'hmn_place("DM_My_Map", "BlueBase", 1100, -900);\n'
                               'hmn_place("DM_My_Map", "PurpleBase", -1000, -1100);\n\n'
                               'hmn_place("DM_Other", "YellowBase", -1200, 800);\n'
                               'hmn_place("DM_Other", "RedBase", 1300, 750);\n')

    def test_head(self):
        t = cs_gen.build(fh_spec('DM_My_Map', 'DM_The_Guardian', 'DM_Third'), FACTS)
        head = t[:t.index('\n\n')]
        for words in ('// Needs horsemenNavs.cs beside it (given with this tool; not yet run in the game).\n',
                      '// ' + FACTS['own_libraries']['horsemenNavs.cs']['sha256'] + '\n',
                      '// ' + FACTS['libraries']['RocksHorsemen.cs']['sha256'] + '\n', '// Needs RocksHorsemen.cs 1.1,\n',
                      'the game by Rock (rockshq.com)', 'Save it as horsemenMaps.cs in the folder RocksStuff',
                      '//      exec("RocksStuff\\\\horsemenMaps.cs");\n',
                      '//      $MissionCycling::Stage5 = "DM_My_Map";\n//      $MissionCycling::Stage6 = "DM_Third";\n'
                      '//      $MissionCycling::Stage7 = "";\n'):
            self.assertIn(words, head)
        self.assertNotIn('"DM_The_Guardian"', head)          # it is on Rock's list already
        self.assertNotIn('Stage', cs_gen.build(fh_spec('DM_The_Guardian'), FACTS))

    def test_refusals(self):
        for maps in (None, [], 'DM_X', {'mission': 'DM_X'}):
            s = fh_spec('DM_X')
            s['maps'] = maps
            self.assertRefused(s, 'maps', 'must be a list')
        at = 'maps item 1'
        for name, words in ((5, 'name of a map'), ('a"b', 'name of a map'), ('a\\b', 'name of a map'), ('', 'not be empty'), ('  ', 'not be empty'),
                            (' DM_X', 'space'), ('DM_X.MIS', 'no folder'), ('DM_X.cs', 'no folder'), ('multiplayer/DM_X', 'no folder')):
            self.assertRefused(fh_spec([name, FH_FOUR]), at + '.mission', words)
        self.assertRefused(fh_spec('DM_X', 'DM_Y', 'dm_x'), 'maps item 3.mission', 'earlier item')
        for bases in (FH_FOUR[:1], FH_FOUR + [{'x': 1, 'y': 1}], [], None, {'x': 1, 'y': 1}):
            self.assertRefused(fh_spec(['DM_X', bases]), at + '.bases', 'two to four')
        for bad in (12289, -12289, 0.5, '1', True, None):
            self.assertRefused(fh_spec(['DM_X', [{'x': bad, 'y': 0}, {'x': 5000, 'y': 0}]]), at + '.bases item 1.x', 'whole number')
        self.assertRefused(fh_spec(['DM_X', [{'x': 1}, {'x': 5000, 'y': 0}]]), at + '.bases item 1.y', 'is required')
        same = fh_spec(['DM_X', [{'x': 0, 'y': 5}, {'x': -0.0, 'y': 5.0}]])
        self.assertRefused(same, at + '.bases item 2', 'same place')
        self.assertEqual(warnings(same), [])
        self.assertEqual(errors(fh_spec(['DM_X', [{'x': -12288, 'y': 12288}, {'x': 12288, 'y': -12288}]])), [])

    def test_names_no_file_can_have(self):
        for ch in ':*?<>|':
            self.assertRefused(fh_spec('DM_A' + ch + 'B'), 'maps item 1.mission', 'No file')
            self.assertRefused(spec_with(BASE_SERVER, missions=['DM_A' + ch + 'B'], custom_maps_ok=True), 'missions item 1', 'No file')

    def test_near_a_place_the_library_keeps(self):
        lib = FACTS['own_libraries']['horsemenNavs.cs']
        x, y = lib['places']['DM_Impact']['BlueBase']
        for dx, want in ((0, 1), (lib['nearest'] - 1, 1), (lib['nearest'], 0)):
            got = [w for w in warnings(fh_spec(['DM_Impact', [{'x': x + dx, 'y': y}, {'x': -6000, 'y': -6000}]])) if 'stands near BlueBase' in w]
            self.assertEqual(len(got), want, dx)
        self.assertEqual([w for w in warnings(fh_spec(['DM_Impact', [{'x': x, 'y': y}] + FH_FOUR[1:]])) if 'stands near' in w], [])

    def test_fewer_than_four_says_what_is_known(self):
        self.assertIn('this item gives fewer', warnings(fh_spec(['DM_X', FH_FOUR[:3]]))[0])
        self.assertIn('the map gets fewer', ' '.join(warnings(fh_spec(['DM_City_on_the_Edge', FH_FOUR[:3]]))))

    @unittest.skipUnless(os.path.isfile(MANUAL), 'the manual is not here')
    def test_the_manual_s_list_is_the_head_s(self):
        """The lines to copy stand in the manual without the slashes and in the script's head with them."""
        with open(MANUAL, encoding='utf-8') as f:
            text = f.read()
        part = text[text.index('\n## 26. '):text.index('\n## 27. ')]
        spec = json.loads(re.search(r'```json\n(.*?)```', part, re.S).group(1))
        lines = re.search(r'```cs\n(\$MissionCycling.*?)```', part, re.S).group(1).splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn(''.join('//      ' + l + '\n' for l in lines), cs_gen.build(spec, FACTS))

    def test_messages_do_not_echo_numbers(self):
        for e in errors(fh_spec(['DM_X', [{'x': 1234567, 'y': -7654321}] * 2])):
            self.assertNotRegex(e, '1234567|7654321')

    def test_warnings(self):
        def keys(*maps):
            return [w.split(':')[0] for w in warnings(fh_spec(*maps))]
        at = 'maps item 1'
        self.assertEqual(keys(['DM_X', FH_FOUR[:3]]), [at + '.bases'])
        # near: under the shortest way in the library's own list
        near = FACTS['own_libraries']['horsemenNavs.cs']['nearest']
        for far, want in ((near, []), (near - 1, [at + '.bases'])):
            self.assertEqual(keys(['DM_X', [{'x': 0, 'y': 0}, {'x': 0, 'y': far}, {'x': 5000, 'y': 0}, {'x': 0, 'y': -5000}]]), want)
        # the library's own maps: no warning of too few, its places fill up
        self.assertEqual(keys('DM_Impact'), [at])
        self.assertNotIn('leave out', warnings(fh_spec('DM_Impact'))[0])
        self.assertEqual(keys(['dm_IMPACT', FH_FOUR[:2]]), [at, at + '.bases'])      # the second is near one the library keeps
        self.assertIn('leave out', warnings(fh_spec(['dm_IMPACT', FH_FOUR[:2]]))[0])
        # stock maps with bases
        for name in FACTS['horsemen_server']['maps']:
            self.assertEqual(keys(name), [at])
            self.assertIn('in the list of Rock\'s server file', warnings(fh_spec(name))[0])
        self.assertNotIn('Rock', warnings(fh_spec('DM_Avalanche'))[0])
        self.assertIn('only these are made: item 1 and item 4', warnings(fh_spec('DM_City_on_the_Edge'))[0])
        self.assertEqual(keys('DM_City_on_the_Edge'), [at + '.bases'])
        self.assertEqual(keys('WAR_Martian_Standoff'), [at + '.mission'])

    def test_line_ends_and_key_order(self):
        s = fh_spec('DM_X')
        t = cs_gen.build(s, FACTS)
        self.assertEqual(cs_gen.build(dict(s, line_end='crlf'), FACTS), t.replace('\n', '\r\n'))
        back = dict(reversed(list(s.items())), maps=[{'bases': [{'y': b['y'], 'x': b['x']} for b in FH_FOUR], 'mission': 'DM_X'}])
        self.assertEqual(cs_gen.build(back, FACTS), t)

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean_with_the_libraries(self):
        with tempfile.TemporaryDirectory() as d:
            lib = os.path.join(d, 'lib.csv')
            with open(lib, 'w', encoding='ascii') as f:
                f.write('name,params,file,calls\n' + ''.join('%s,%d,horsemenNavs.cs,\n' % (n, p) for n, p in
                                                             FACTS['own_libraries']['horsemenNavs.cs']['functions']))
            p = os.path.join(d, 'horsemenMaps.cs')
            with open(p, 'wb') as f:
                f.write(cs_gen.build(fh_spec('DM_My_Map', 'Old Quarry'), FACTS).encode('ascii'))
            for exe in cs_gen.LINT_EXES:
                self.assertEqual(cs_gen.lint_file(p, exe, True, None, [lib]), (None, []), exe)

    @unittest.skipUnless(TABLES, 'the libraries and Rock\'s files are not here')
    def test_the_forms_are_the_library_s_and_rock_s(self):
        lib = FACTS['own_libraries']['horsemenNavs.cs']
        text = cs_gen.read_text(os.path.join(ROOT, *lib['folder'].split('/'), 'horsemenNavs.cs'))
        self.assertIn('//      exec("RocksStuff\\\\horsemenNavs.cs");\n', text)
        self.assertIn('\nfunction hmn_place(%map, %base, %x, %y)\n', text)
        for name, places in lib['places'].items():
            for base, (x, y) in places.items():
                self.assertIn('\nhmn_place("%s", "%s", %d, %d);\n' % (name, base, x, y), text)
        self.assertEqual({len(p) for p in lib['places'].values()}, {4})
        rock = cs_gen.read_text(cs_gen.corpus_file(ROOT, cs_gen.LIBRARIES[[l[0] for l in cs_gen.LIBRARIES].index('RocksHorsemen.cs')][1]))
        for i in range(4):                               # the order of the four names is his too
            self.assertIn('%%obj[%d] = RocksGetBaseNav("%s");' % (i, cs_gen.fh_base_name(FACTS, i)), rock)
        self.assertIn('"http://www.rockshq.com"', rock)
        server = cs_gen.read_text(cs_gen.corpus_file(ROOT, cs_gen.HORSEMEN_SERVER[1]))
        self.assertIn('exec("RocksStuff\\\\RocksHorsemen.cs");', server)
        self.assertIn('four well spread-out bases', server)

    def test_build_from_the_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            sp, out = os.path.join(d, 's.json'), os.path.join(d, 'horsemenMaps.cs')
            with open(sp, 'w') as f:
                json.dump(fh_spec('DM_My_Map'), f)
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, out], capture_output=True)
            self.assertEqual((r.returncode, r.stderr), (0, b''))
            self.assertIn(b'The script needs horsemenNavs.cs beside it', r.stdout)
            r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'cs_gen.py'), 'build', sp, os.path.join(d, 'DM_My_Map.cs')],
                               capture_output=True)
            self.assertIn(b'save it as horsemenMaps.cs', r.stderr)
# ==== kind four_horsemen: end ====


# ==== kind mode_on_stock_map: start ====
def mo_spec(mode, stock='DM_Avalanche', **kw):
    names = {'capture_and_hold': 'CnH_X', 'king_of_the_hill': 'KOTH_X', 'overrun': 'OV_X'}
    s = {'kind': 'mode_on_stock_map', 'author': A, 'mode': mode, 'stock_map': stock, 'mission_name': names[mode]}
    if mode == 'capture_and_hold':
        s['bases'] = [{'pad': next(p['name'] for p in FACTS['stock_maps'][stock]['pads'] if p['reached']), 'name': 'A Base'}]
    s.update(kw)
    return s


def functions_of(text):
    """{name, lower case: [its lines between the braces, without indent]} of a script this tool wrote."""
    out = {}
    for m in re.finditer(r'(?ms)^function ([\w:]+)\([^)]*\)\n\{\n(.*?)^\}', text):
        out.setdefault(m.group(1).lower(), []).append([l.strip() for l in m.group(2).splitlines() if l.strip()])
    return out


class ModeOnStockMap(unittest.TestCase):
    assertRefused = Refusals.assertRefused
    CNH, KING, OVER = 'capture_and_hold', 'king_of_the_hill', 'overrun'

    def test_registered(self):
        self.assertIn('mode_on_stock_map', cs_gen.KINDS)
        self.assertEqual(sorted(cs_gen.MOS_LIBRARY.values()), sorted(cs_gen.KIND_LIBRARIES['mode_on_stock_map']))
        self.assertEqual(cs_gen.MOS_KEYS, sorted(set(cs_gen.MOS_SHARED_KEYS).union(*cs_gen.MOS_MODE_KEYS.values())))
        for mode in cs_gen.MOS_MODES:
            self.assertEqual((errors(mo_spec(mode)), warnings(mo_spec(mode))), ([], []), mode)

    def test_every_key_in_a_vector_that_builds(self):
        used = set()
        for name, spec, note in cs_gen.VECTORS:
            if name.startswith('mo') and not errors(spec):
                used.update(spec)
                for b in spec.get('bases', []):
                    used.update('bases.' + k for k in b)
        want = set(cs_gen.MOS_KEYS) | {'bases.' + k for k in cs_gen.MOS_BASE_KEYS}
        self.assertEqual(want - used, set())

    def test_every_stock_map_in_every_mode(self):
        """Each of the 24 maps either builds in a mode or is refused for the map's own sake."""
        built = {}
        for stock, m in FACTS['stock_maps'].items():
            for mode in cs_gen.MOS_MODES:
                pads = [p for p in m['pads'] if p['reached']]
                kw = {'bases': [{'pad': p['name'], 'name': 'B'} for p in pads]} if mode == self.CNH else {}
                s = {'kind': 'mode_on_stock_map', 'author': A, 'mode': mode, 'stock_map': stock,
                     'mission_name': cs_gen.MOS_PREFIX[mode] + 'X', **kw}
                errs = errors(s)
                if errs:
                    self.assertTrue(errs[0].startswith('stock_map: ' + stock + ' has no '), errs)
                else:
                    cs_gen.build(s, FACTS)
                    built[mode] = built.get(mode, 0) + 1
        self.assertEqual(built, {self.CNH: 23, self.KING: 23, self.OVER: 6})

    def test_the_shared_functions(self):
        """The parts the modes' own kinds write too are the same lines."""
        t = cs_gen.build(mo_spec(self.CNH, teams=['red', 'blue'], music=['Purge'], planet_sound='mars'), FACTS)
        own = cs_gen.build({'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH_X', 'teams': ['red', 'blue'], 'music': ['Purge'],
                            'planet_sound': 'mars', 'allow_deathmatch': False,
                            'bases': [{'trigger': 'MissionGroup\\triggers\\YellowZen', 'name': 'A Base'}]}, FACTS)
        at = '\nfunction setDefaultMissionOptions()'
        self.assertEqual(t[t.index(at):], own[own.index(at):].replace('.zen = 1;', '.zen = 0;'))
        t = cs_gen.build(mo_spec(self.OVER, attacker_tech=2, music=['Purge'], planet_sound='mars'), FACTS)
        own = cs_gen.build({'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_X', 'attacker_tech': 2, 'music': ['Purge'],
                            'planet_sound': 'mars'}, FACTS)
        at = '\nfunction onMissionStart()'
        self.assertEqual(t[t.index(at):], own[own.index(at):])

    def test_a_pad_answers_by_its_name_and_its_class(self):
        for stock, pad, names in (('DM_Avalanche', 'PurpleZen', ['PurpleZen', 'PurpleAmmo']), ('DM_Avalanche', 'YellowZen', ['YellowZen']),
                                  ('DM_Bloody_Brunch', 'YellowHeal', ['YellowHeal', 'ZenHeal']),
                                  ('DM_Terran_Conquest', 'RedTrigger1', ['YellowHeal']), ('CTF_Circular_Logic', 'trigger1', ['ZenAll'])):
            for mode, spec, owner, leave in ((self.CNH, {'bases': [{'pad': pad, 'name': 'B'}]}, 'Capture', True),
                                             (self.KING, {'throne': pad}, 'KingMe', False)):
                funcs = functions_of(cs_gen.build(mo_spec(mode, stock, **spec), FACTS))
                want = {(n + '::trigger::onEnter').lower() for n in names} | ({(n + '::trigger::onLeave').lower() for n in names} if leave else set())
                self.assertEqual({f for f in funcs if '::trigger::' in f} - {'kingme::trigger::onenter'}, want, (stock, pad))
                for n in names:
                    stock_lines = FACTS['stock_pads'][n]
                    more = [owner + '::trigger::onEnter(%this, %object);']
                    if mode == self.KING:              # a computer vehicle must not close the throne
                        more = ['if(playerManager::vehicleIdToPlayerNum(%object) != 0) // players only', '{'] + more + ['}']
                    self.assertEqual(funcs[(n + '::trigger::onEnter').lower()], [stock_lines['trigger::onEnter'] + more])
                    if leave:
                        self.assertEqual(funcs[(n + '::trigger::onLeave').lower()],
                                         [stock_lines.get('trigger::onLeave', []) + [owner + '::trigger::onLeave(%this, %object);']])

    def test_no_function_twice_and_all_below_the_execs(self):
        for name, spec, note in cs_gen.VECTORS:
            if name.startswith('mo') and not errors(spec):
                t = cs_gen.build(spec, FACTS).replace('\r\n', '\n')
                self.assertEqual([f for f, bodies in functions_of(t).items() if len(bodies) > 1], [], name)
                self.assertLess(t.rindex('\nexec("'), t.index('\nfunction '), name)

    def test_the_king(self):
        t = cs_gen.build(mo_spec(self.KING), FACTS)
        self.assertIn('$objPerimeter = "MissionGroup\\\\xKingFlag";\n\n$dist1 = 200; // Max distance\n$dist2 = 150; // Prewarn Distance\n', t)
        self.assertIn('\n// The throne is the pad YellowZen. ', t)          # nearest the middle
        self.assertIn('   setPosition(%flag, 298, -118, 554.5);\n', t)
        self.assertIn("without the mode's multiplayer.strings.cs may not see", t)
        self.assertNotIn('Players need no new file', t)
        self.assertIn('   $server::TeamPlay = false;\n   $server::AllowDeathmatch = true;\n   $server::AllowTeamPlay = true;\n', t)
        self.assertIn('//      $server::TeamPlay = FALSE;\n// Players', t)
        t = cs_gen.build(mo_spec(self.KING, team_play=True), FACTS)
        self.assertIn('   $server::TeamPlay = true;\n   $server::AllowDeathmatch = true;\n   $server::AllowTeamPlay = true;\n', t)
        self.assertIn('//      $server::TeamPlay = TRUE;\n//      $server::AllowTeamRed = TRUE;\n', t)
        self.assertNotIn('function onMissionStart', t)         # the library's

    def test_the_middle_pads(self):
        for stock, name in (('CTF_Circular_Logic', 'trigger1'), ('DM_Sacrifice_to_Bast', 'RedHeal'), ('DM_Avalanche', 'YellowZen')):
            self.assertIn('\n// The throne is the pad ' + name + '. ', cs_gen.build(mo_spec(self.KING, stock), FACTS))

    def test_the_flag_stands_on_the_pad(self):
        """For every pad: the height in the script is that of the facts' pad, whatever the trigger's is."""
        for stock, m in FACTS['stock_maps'].items():
            for p in m['pads']:
                self.assertRegex(p['z'], r'^-?\d+(\.\d{1,2})?$')
                if p['reached']:
                    t = cs_gen.build(mo_spec(self.KING, stock, throne=p['path']), FACTS)
                    self.assertIn('   setPosition(%%flag, %d, %d, %s);\n' % (p['x'], p['y'], p['z']), t)

    def test_warnings_of_a_map(self):
        w = '\n'.join(warnings(mo_spec(self.KING, 'CTF_Circular_Logic')))
        self.assertIn('functions for: ZenAll, RedZen, BlueZen', w)
        self.assertNotIn('turrets of a team', w)                    # its turrets have none
        self.assertIn('functions for: every vehicle. ', '\n'.join(warnings(mo_spec(self.KING, 'CTF_Stab_n_Grab'))))
        self.assertNotIn('functions for: ', '\n'.join(warnings(mo_spec(self.KING, 'DM_The_Guardian'))))   # it changes nothing there
        for stock in ('CTF_Winter_Wasteland', 'WAR_Martian_Standoff'):
            self.assertIn('turrets of a team', '\n'.join(warnings(mo_spec(self.KING, stock))))
        for stock in FACTS['stock_maps']:
            pads = [p['path'] for p in FACTS['stock_maps'][stock]['pads'] if p['reached']]
            if pads:
                w = '\n'.join(warnings(mo_spec(self.CNH, stock, bases=[{'pad': pads[0], 'name': 'B'}])))
                self.assertEqual('has computer vehicles, and CnHStdLib.cs' in w, stock == 'WAR_Martian_Standoff', stock)

    def test_overrun_targets(self):
        t = functions_of(cs_gen.build(mo_spec(self.OVER, 'DM_Fear_in_Isolation'), FACTS))
        for n in ('PurpleHeal', 'PurpleAmmo'):
            self.assertEqual(t[n.lower() + '::structure::onadd'], [['target::structure::onAdd(%this);']])
            body = t[n.lower() + '::structure::ondestroyed'][0]
            self.assertEqual(body[:-1], FACTS['stock_pads'][n]['structure::onDestroyed'])
            self.assertEqual(body[-1], 'target::structure::onDestroyed(%this, %vehicleId);')

    def test_teams(self):
        for mode, stock, teams in ((self.CNH, 'DM_Avalanche', 'Yellow Purple'), (self.CNH, 'CTF_Stab_n_Grab', 'Blue Purple'),
                                   (self.CNH, 'WAR_Martian_Standoff', 'Red Yellow'), (self.KING, 'DM_Avalanche', 'Red Blue'),
                                   (self.KING, 'CTF_Stab_n_Grab', 'Blue Purple')):
            t = cs_gen.build(mo_spec(mode, stock), FACTS)
            self.assertEqual(re.findall(r'(?m)^   \$server::AllowTeam(Red|Blue|Yellow|Purple) = true;', t), teams.split())

    def test_refusals(self):
        for key, value, words in (('stock_map', None, 'is required'), ('stock_map', 'DM_My_Map', 'is not a multiplayer map'),
                                  ('stock_map', 'DM_Avalanche.mis', 'without .mis'), ('mission_name', 'KOTH X', 'letters, digits'),
                                  ('mission_name', 'DM_Avalanche', 'KOTH_...'), ('throne', 'nav', 'YellowZen'), ('king_range', 0, 'from 50'),
                                  ('warn_range', 200, 'smaller'), ('bases', [], 'not a key of the mode')):
            self.assertRefused(spec_with(mo_spec(self.KING), **{key: value}), key, words)
        self.assertRefused(mo_spec(self.KING, king_range=100), 'warn_range', 'gave no warn_range, so the usual 150 counts')
        self.assertRefused(mo_spec(self.KING, warn_range=250), 'warn_range', 'gave no king_range, so the usual 200 counts')
        self.assertFalse('usual' in errors(mo_spec(self.KING, king_range=100, warn_range=100))[0])
        for mode in cs_gen.MOS_MODES:
            self.assertRefused(spec_with(mo_spec(mode), mission_name=cs_gen.MOS_PREFIX[mode]), 'mission_name', 'a name after')
        self.assertRefused(mo_spec(self.OVER, start_pad='BlueHeal'), 'start_pad', 'too far')
        for v in (5, True, ['YellowZen'], 'caf\u00e9'):
            self.assertRefused(mo_spec(self.KING, throne=v), 'throne', 'name of a pad')
        self.assertRefused(mo_spec(self.CNH, bases=[{'pad': 'YellowZen', 'name': 'A'}, {'pad': 'MissionGroup/triggers/YELLOWZEN', 'name': 'B'}]),
                           'bases item 2.pad', 'earlier base')

    def test_messages_do_not_echo_numbers(self):
        s = mo_spec(self.CNH, bases=[{'pad': 1234567, 'name': 7654321, 'points': 1e21, 'seconds_to_hold': 7654321, 'spoils': [1234567]}])
        for e in errors(s) + errors(mo_spec(self.KING, king_range=-1234567, warn_range=1e21)):
            self.assertNotRegex(e, r'1234567|7654321|1e\+?21')

    def test_line_ends_key_order_and_the_spec_is_not_changed(self):
        for mode in cs_gen.MOS_MODES:
            s = mo_spec(mode)
            before = copy.deepcopy(s)
            t = cs_gen.build(s, FACTS)
            self.assertEqual(s, before)
            self.assertEqual(cs_gen.build(dict(reversed(list(s.items())), line_end='crlf'), FACTS), t.replace('\n', '\r\n'))

    def test_facts_are_not_changed(self):
        before = copy.deepcopy(FACTS)
        for mode in cs_gen.MOS_MODES:
            cs_gen.build(mo_spec(mode), FACTS)
        self.assertEqual(FACTS, before)

    @unittest.skipUnless(TABLES, 'the libraries and stock scripts are not here')
    def test_the_forms_are_the_sources(self):
        with open(os.path.join(ROOT, 'corpus', 'sources.csv'), encoding='utf-8') as f:
            sha = next(l for l in f if '/KOTH_Tundra.cs' in l).split(',')[0]
        tundra = cs_gen.read_text(cs_gen.corpus_file(ROOT, sha))
        at = tundra.index('function KingMe::trigger::onEnter(')
        lines = [l.expandtabs(3).rstrip() for l in tundra[at:tundra.index('\n}', at) + 2].split('\n')]
        self.assertEqual(cs_gen.MOS_KING_ME, lines)
        for form in ('$objPerimeter = "MissionGroup\\\\Triggers\\\\xKingFlag";', '$dist1 = 200; // Max distance', '$dist2 = 150; // Prewarn Distance'):
            self.assertIn('\n' + form + '\n', tundra)
        libs = {l[0]: cs_gen.read_text(cs_gen.corpus_file(ROOT, l[1])) for l in cs_gen.LIBRARIES}
        self.assertIn("so that trigger pads don't have to act as zen pads", libs['CnHStdLib.cs'])
        for lib, name in (('CnHStdLib.cs', 'Capture::trigger::onEnter'), ('CnHStdLib.cs', 'Capture::trigger::onLeave'),
                          ('OVStdLib.cs', 'starter::trigger::onEnter'), ('OVStdLib.cs', 'starter::trigger::onLeave'),
                          ('OVStdLib.cs', 'target::structure::onDestroyed')):
            self.assertRegex(libs[lib], r'\nfunction %s\(%%this, %%\w+\)' % name)
        self.assertIn('\nfunction target::structure::onAdd(%vid)', libs['OVStdLib.cs'])
        self.assertIn('AUTHORS: RedPhoenix', libs['KOTHstdLib.cs'])
        stock = cs_gen.read_text(os.path.join(ROOT, cs_gen.STOCK_1004, 'multiplayerStdLib.cs'))
        self.assertIn('\n   setPosition( %obj1, %obj2X, %obj2Y, %obj2Z );\n', stock)
        nova = cs_gen.read_text(cs_gen.corpus_file(ROOT, 'e9a045d1db5181b4945bcfc02b482bbd7464dfbed05e9ba0d15de650686b35e1'))
        self.assertIn('if(playerManager::vehicleIdToPlayerNum(%id) != 0) //Only check player vehicles', nova)
        for cls, funcs in FACTS['stock_pads'].items():
            for event, body in funcs.items():
                self.assertRegex(stock, r'\nfunction %s::%s\(%%this, %%\w+\)\s*\{' % (cls, event))
                for line in body:
                    self.assertIn(line, stock)

    @unittest.skipUnless(TABLES, 'the stock maps are not here')
    def test_the_table_is_the_mis(self):
        import mis_tree
        folder = os.path.join(ROOT, 'game_missions', 'retail', 'multiplayer')
        n = 0
        bare = []
        for stock, m in FACTS['stock_maps'].items():
            rows = mis_tree.details(cs_gen.find_ci(folder, stock + '.mis'))
            for p in m['pads']:            # the pad's own height, by a second way: the one zen, heal or ammo interior there
                z = [i['pos'][2] for path, tag, i in rows if mis_tree.class_name(tag) == 'StaticInterior' and
                     any(w in i.get('interior', '').lower() for w in ('heal', 'ammo', 'zen')) and
                     abs(i['pos'][0] - p['x']) < 5 and abs(i['pos'][1] - p['y']) < 5]
                if z:
                    self.assertEqual(len(z), 1, (stock, p))
                    self.assertAlmostEqual(float(p['z']), z[0], delta=0.006, msg=(stock, p))
                else:
                    bare.append(stock + ' ' + p['name'])
            by_path = {}
            for path, tag, info in rows:
                by_path.setdefault(path.lower(), (path, mis_tree.class_name(tag), info))
            for p in m['pads']:
                path, kind, info = by_path[p['path'].lower()]
                here = kind == 'SimTrigger' and info['class'] == p['class'] and [round(v) for v in info['pos'][:2]] == [p['x'], p['y']]
                self.assertEqual(p['reached'], here and '(unnamed)' not in path, (stock, p))
                n += 1
            for path in m['spoils']:
                self.assertIn(by_path[path.lower()][1], ('Turret', 'ESNavMarker'))
        self.assertEqual(n, 140)
        self.assertEqual(bare, ['DM_Lunacy ' + w for w in ('BlueZen', 'BlueHeal', 'BlueAmmo', 'RedZen')])

    @unittest.skipUnless(LINT and TABLES, 'cs_lint.py or the libraries are not here')
    def test_lint_clean_beside_the_library_and_the_mis(self):
        """As a user has it: the script, its library and the copy of the stock .mis in one folder."""
        folder = os.path.join(ROOT, 'game_missions', 'retail', 'multiplayer')
        for mode in cs_gen.MOS_MODES:
            with tempfile.TemporaryDirectory() as d:
                s = mo_spec(mode)
                lib = next(l for l in cs_gen.LIBRARIES if l[0] == cs_gen.MOS_LIBRARY[mode])
                shutil.copyfile(cs_gen.corpus_file(ROOT, lib[1]), os.path.join(d, lib[0]))
                mis = os.path.join(d, s['mission_name'] + '.mis')
                shutil.copyfile(cs_gen.find_ci(folder, 'DM_Avalanche.mis'), mis)
                p = mis[:-4] + '.cs'
                with open(p, 'wb') as f:
                    f.write(cs_gen.build(s, FACTS).encode('ascii'))
                r = subprocess.run([sys.executable, '-I', LINT, '--json', '--mis', mis, p], capture_output=True)
                rep = next(iter(json.loads(r.stdout.decode('utf-8')).values()))
                rules = [m['rule'] for m in rep['messages']]
                self.assertEqual(rules, [], mode)     # the King's flag is not in the .mis: the checker sees that the script makes it
# ==== kind mode_on_stock_map: end ====


KEYS = cs_gen.make_keys(FACTS)


def key_starts():
    """The specs the examples begin with: each kind, with each value of the keys that change its form."""
    out = [{'kind': k} for k in cs_gen.KINDS]
    out += [{'kind': 'server_config', 'exe': '1000'}, {'kind': 'server_config', 'team_play': False}]
    out += [{'kind': 'map_script', 'game_type': g} for g in ('tdm', 'ctf')]
    out += [{'kind': cs_gen.MOS_KIND, 'mode': m} for m in cs_gen.MOS_MODES]
    out += [{'kind': cs_gen.MOS_KIND, 'mode': r['for']['mode'][0], 'stock_map': r['value']} for r in KEYS['lists']['mode_maps']]
    out += [{'kind': cs_gen.MOS_KIND, 'mode': 'overrun', 'stock_map': m} for m in cs_gen.mos_overrun_maps(FACTS)]
    out += [{'kind': 'swarm_map', 'library': n} for n in cs_gen.SWARM_LIBS]
    out += [{'kind': 'paintball_map', 'form': 'minimal'}, {'kind': 'paintball_map', 'form': 'full', 'game_info': False}]
    out += [{'kind': 'nasherc_map', 'series': s[0]} for s in cs_gen.NA_SERIES]
    cp = cs_gen.sample_spec(KEYS, {'kind': 'campaign_folder'}, True)['campaign']
    out += [{'kind': 'campaign_folder', 'campaign': dict(cp, player_race='human_imperial')},
            {'kind': 'campaign_folder', 'campaign': dict(cp, player_race='cybrid', start_date=3583860, pilot_file='DatPilot_cy.cs',
                                                         inventory_file='cy_planet_init.cs')}]
    # a cinematic: each camera, each action, a colour of one's own, places of one's own; in both places
    ci = {'kind': cs_gen.CIN_KIND}
    fields = {f['name']: f for f in cs_gen.keys_of(KEYS, cs_gen.CIN_KIND)}
    shots = fields['shots']
    do = [f for f in shots['keys'] if f['name'] == 'do'][0]
    row = lambda field, rows=[], **start: cs_gen.key_row(KEYS, ci, rows, field, start, True)
    out += [dict(ci, where='in_mission')]
    out += [dict(ci, where='own_mission', shots=[row(shots, camera=c)]) for c in cs_gen.CIN_CAMERAS]
    out += [dict(ci, where='own_mission', shots=[row(shots, colour='own')], groups=[row(fields['groups'], formation='places')])]
    out += [dict(ci, where='own_mission', shots=[row(shots, do=[row(do, [[shots['keys'], {'camera': 'path'}]], action=a)])]) for a in cs_gen.CIN_ACTIONS]
    return out


def key_steps(place):
    """The names in the place of a message: 'missions[1].objectives item 2.short' gives missions, 1, objectives, 2, short."""
    return [w for w in re.split(r'[.\s\[\]]+', place) if w and w != 'item']


def ci_spec(shots=None, where='own_mission', **kw):
    s = {'kind': cs_gen.CIN_KIND, 'author': A, 'name': 'cin_test', 'where': where,
         'shots': shots or [{'camera': 'flyby', 'object': 'MissionGroup/a', 'seconds': 10}]}
    s.update(kw)
    return s


def ci_path(name='path1', seconds=10, **kw):
    return dict({'camera': 'path', 'path': name, 'seconds': seconds}, **kw)


class Cinematic(unittest.TestCase):
    assertRefused = Refusals.assertRefused
    ONE = {'camera': 'flyby', 'object': 'MissionGroup/a', 'seconds': 10}

    def script(self, spec):
        self.assertEqual(errors(spec), [])
        return cs_gen.build(spec, FACTS)

    def body(self, text, name):
        """The lines of a function."""
        m = re.search(r'(?ms)^function %s\([^)]*\)\n\{\n(.*?)^\}$' % re.escape(name), text)
        self.assertIsNotNone(m, name)
        return m.group(1)

    def test_registered(self):
        self.assertEqual(cs_gen.KINDS[-1], cs_gen.CIN_KIND)
        self.assertEqual(errors(ci_spec()), [])
        self.assertEqual(warnings(ci_spec()), [])

    def test_every_key_in_a_vector_that_builds(self):
        used = {'': set(), 'shots': set(), 'say': set(), 'do': set(), 'points': set(), 'groups': set(), 'places': set(), 'end': set()}
        for name, spec, note in cs_gen.VECTORS:
            if name.startswith('ci') and not errors(spec):
                used[''].update(spec)
                used['end'].update(spec.get('end', {}))
                for g in spec.get('groups', []):
                    used['groups'].update(g)
                    for p in g.get('places', []):
                        used['places'].update(p)
                for s in spec['shots']:
                    used['shots'].update(s)
                    for k in ('say', 'do', 'points'):
                        for o in s.get(k, []):
                            used[k].update(o)
        want = {'': cs_gen.CIN_KEYS + cs_gen.COMMON_KEYS, 'shots': cs_gen.CIN_SHOT_KEYS, 'say': cs_gen.CIN_SAY_KEYS, 'do': cs_gen.CIN_DO_KEYS,
                'points': cs_gen.CIN_POINT_KEYS, 'groups': cs_gen.CIN_GROUP_KEYS, 'places': cs_gen.CIN_PLACE_KEYS, 'end': cs_gen.CIN_END_KEYS}
        for k in want:
            self.assertEqual(used[k], set(want[k]), k)

    def test_numbers(self):
        for v, scale, want in ((1.1, 100, 110), (0.29, 100, 29), (0.57, 100, 57), (33, 100, 3300), (-0.5, 1000, -500), (0.000001, 1000000, 1),
                               (1.005, 100, None), (True, 100, None), ('1', 100, None), (1e21, 100, None), (99999.999, 1000, 99999999)):
            self.assertEqual(cs_gen.cin_units(v, scale), want, v)
        for n in range(0, 60001):                                      # every hundredth of a second of a shot, read from JSON
            self.assertEqual(cs_gen.cin_units(json.loads('%d.%02d' % (n // 100, n % 100)), 100), n)
        for n, scale, least, want in ((150, 100, 1, '1.5'), (3300, 100, 1, '33.0'), (3300, 100, 0, '33'), (5, 100, 1, '0.05'), (-285000, 1000, 0, '-285'),
                                      (-1, 1000, 0, '-0.001'), (57500, 1000, 0, '57.5'), (1, 1000000, 0, '0.000001')):
            self.assertEqual(cs_gen.cin_text(n, scale, least), want)

    def test_the_way_the_shots_follow(self):
        """Each shot orders the next one, at its seconds; the fade out ends before, and the fade in has the same colour."""
        text = self.script(ci_spec([ci_path('path1', 12.5, colour='white', out=1.5, black=0.25), dict(self.ONE, **{'in': 0.5}), ci_path('path3', 7)]))
        a, b, d = (self.body(text, n) for n in ('onCinematicStart', 'cin_test_shot2', 'path3::camera::waypoint1'))
        self.assertIn('fadeEvent( 0, out, 1.5, 1, 1, 1 );", 10.75 );', a)
        self.assertIn('schedule( "cin_test_shot2();", 12.5 );', a)
        self.assertTrue(b.startswith('   setFlybyCamera( "MissionGroup/a", -6, 40, 2 );\n   schedule( "fadeEvent( 0, in, 0.5, 1, 1, 1 );", 0.25 );\n'), b)
        self.assertIn('fadeEvent( 0, out, 1.0, 0, 0, 0 );", 8.5 );', b)
        self.assertIn('schedule( "focusCamera( splineCamera, path3 );", 10.0 );', b)
        self.assertTrue(d.startswith('   fadeEvent( 0, in, 1.0, 0, 0, 0 );\n'))
        self.assertIn('fadeEvent( 0, out, 1.0, 0, 0, 0 );", 6.0 );', d)

    def test_every_fade_out_has_its_fade_in(self):
        """In every vector: as many as there must be, and never two fades the same way in a row (by the clock, waypoints left out)."""
        n = 0
        for name, spec, note in cs_gen.VECTORS:
            if not name.startswith('ci') or errors(spec):
                continue
            text = cs_gen.build(spec, FACTS)
            outs, ins = (len(re.findall(r'fadeEvent\( 0, %s,' % w, text)) for w in ('out', 'in'))
            then = spec.get('end', {}).get('then', 'black' if spec['where'] == 'own_mission' else 'back')
            self.assertEqual(outs, ins + (0 if then == 'back' else 1), name)
            n += 1
        self.assertGreater(n, 6)

    def test_nothing_hangs_on_waypoint1_of_the_first_path(self):
        """No stock cinematic has that function for the path which onCinematicStart() starts: it is not known to run."""
        text = self.script(ci_spec([ci_path(say=[{'file': 'a.wav'}, {'at': 1, 'file': 'b.wav'}])]))
        self.assertNotIn('waypoint1', text)
        self.assertIn('   say( 0, 2, "a.wav" );\n   schedule( "say( 0, 2, \\"b.wav\\" );", 1.0 );', self.body(text, 'onCinematicStart'))

    def test_the_way_back(self):
        """In stock CA4.cs's order, ordered from the start and not by a camera point."""
        for where, start in (('own_mission', 'onCinematicStart'), ('in_mission', 'cin_test_play')):
            text = self.script(ci_spec([ci_path(), ci_path('path2')], where, end={'then': 'back', 'fade': 0.5}))
            when = {'own_mission': '19.5', 'in_mission': '20.75'}[where]
            self.assertIn('schedule( "cin_test_end();", %s );' % when, self.body(text, start))
            end = self.body(text, 'cin_test_end')
            want = ['fadeEvent( 0, out', 'cameraLockFocus(false)', 'setPlayerCamera()', 'setWidescreen(False)', 'fadeEvent( 0, in']
            if where == 'own_mission':
                want.pop(1)
            at = [end.index(w) for w in want]
            self.assertEqual(at, sorted(at))
            self.assertIn('setPlayerCamera();", 0.75 );', end)
        self.assertNotIn('_end', self.script(ci_spec()))

    def test_the_debriefing_is_no_win(self):
        """The primary objectives decide whether a mission is won, not the text of forceToDebrief(): the script gives none, and says so."""
        text = self.script(ci_spec([ci_path()], 'in_mission', end={'then': 'debrief'}))
        self.assertIn('schedule( "forceToDebrief();", 1.5 );', self.body(text, 'cin_test_end'))
        self.assertIn("status to *IDSTR_OBJ_COMPLETED before you call cin_test_play();", text)
        self.assertNotIn('the mission is won', text)

    def test_a_shot_too_short_for_its_pause(self):
        """1 second in, 1 out and half a second of darkness: 2.5 seconds are enough, 2.49 are not, and the refusal names the pause."""
        three = lambda n: ci_spec([ci_path(), ci_path('path2', n), ci_path('path3')])
        self.assertEqual(errors(three(2.5)), [])
        self.assertRefused(three(2.49), 'shots[2].seconds', 'dark pause')

    def test_once_only(self):
        for where, start in (('own_mission', 'onCinematicStart'), ('in_mission', 'cin_test_play')):
            text = self.script(ci_spec(where=where))
            self.assertEqual(text.count('$cin_test_started = false;'), 1)
            self.assertTrue(self.body(text, start).startswith('   if( $cin_test_started == true )\n      return;\n   $cin_test_started = true;\n'))

    def test_in_mission_leaves_the_mission_alone(self):
        text = self.script(ci_spec(where='in_mission'))
        names = re.findall(r'^function (\S+)\(', text, re.M)
        self.assertEqual(names, ['cin_test_play', 'cin_test_end'])
        self.assertNotIn('Save it as', text)

    def test_reckoning(self):
        """Straight lines, and the leg lengths a second reader computed from the points of stock cin_CA.mis (path1)."""
        line = lambda speeds, legs: [[0, y * 1000, 0, int(v * 1000000)] for v, y in zip(speeds, [sum(legs[:i]) for i in range(len(legs) + 1)])]
        self.assertEqual(cs_gen.cin_reach(line([5, 5], [100]), 2), 2065)
        self.assertEqual(cs_gen.cin_reach(line([5, 5], [100]), 1), 0)
        four = line([10, 20, 20, 20], [20, 20, 20])
        self.assertAlmostEqual(cs_gen.cin_leg(four, 1), 20, 6)
        self.assertIsNone(cs_gen.cin_reach(line([5, 0.000001, 5], [20, 20]), 3))
        self.assertEqual(cs_gen.cin_reach(line([5, 0.000001, 5], [20, 20]), 2) > 400, True)

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_the_forms_are_stock(self):
        """The commands the kind writes stand in stock scripts in this form: white space, names and numbers apart."""
        root = os.path.join(ROOT, 'game_scripts', 'stock1004_loose', 'campaign')
        stock = {}
        for d, _, names in os.walk(root):
            for n in names:
                with open(os.path.join(d, n), encoding='latin-1') as f:
                    stock[n.lower()] = re.sub(r'\s+', '', re.sub(r'(?m)//.*$', '', f.read())).lower()
        for name, form in (
                ('cin_ha.cs', 'function onCinematicStart() { setWidescreen(true); say( 0, 1, "scene1.wav" );'),
                ('cin_ha.cs', 'newFormation( Delta, 0,0,0,  0,-30,0,  0,-60,0,  0,-90,0 );'),
                ('cin_ha.cs', 'function setDefaultMissionOptions() { $server::TeamPlay = True;'),
                ('cin_ha.cs', 'function onMissionPreLoad() { preLoadFile("cin_ha.ted#2.dtb");'),
                ('cin_ha.cs', 'schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 0.35 ); schedule( "focusCamera( splineCamera, path2 );", 1.75 );'),
                ('cin_ha.cs', 'order( "MissionGroup\\\\rebelGroup5", Speed, Low);'),
                ('cin_ha.cs', 'order( "MissionGroup\\\\rebelGroup2", Guard, "MissionGroup\\\\rebelPath2" );'),
                ('cin_ca.cs', 'order( "MissionGroup\\\\cyGroup1", Formation, xDelta );'),
                ('cin_hb.cs', 'setStarsVisibility(true);'), ('cin_hb.cs', 'playAnimSequence( 8283, 0.0, 1.0 );'),
                ('cin_hb.cs', 'damageObject ( "MissionGroup\\\\rebelGroup2\\\\oly", 5000);'),
                ('cin_he2.cs', 'order( $HAR, Attack, "MissionGroup\\\\cyGroup1" );'),
                ('ha2.cs', 'setFlybyCamera( \\"MissionGroup/pickupTeam/reb4\\", -20, 80, 30 );'),
                ('ha2.cs', 'schedule("forceToDebrief();", 3.0);'),
                ('ha3.cs', 'setOrbitCamera( $dropship, 205, 140, 50 );'),
                ('ha4.cs', 'setTowerCamera( "MissionGroup\\\\vehicles\\\\rebels\\\\artillery\\\\art2", -2549, -47, 226.5 );'),
                ('hd2.cs', 'setDominantCamera("MissionGroup/CybridTransport", $playerId, 0, -100, 25);'),
                ('hd2.cs', 'dropPod(\\"MissionGroup/DropPoints/M2Spot\\",\\"MissionGroup/CybridE/Shep4\\");'),
                ('ca4.cs', 'schedule( "cameraLockFocus(false);", 0.5); schedule( "setPlayerCamera();", 0.75 ); schedule( "setWidescreen(False);", 0.85 );'),
                ('ca4.cs', 'schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 0.5 ); schedule( "setWidescreen(true);", 1.0 ); '
                           'schedule( "focusCamera( splineCamera, path1 );", 1.25 ); schedule( "cameraLockFocus(true);", 1.30); '
                           'schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 1.5 );')):
            self.assertIn(re.sub(r'\s+', '', form).lower(), stock[name], form)

    def test_own_lines(self):
        """They stand last, in a function of their own, so that a fault in them loses nothing else."""
        text = self.script(ci_spec([dict(self.ONE, code='go();\n'), ci_path('path2', code='stay();')], end={'then': 'back'}))
        self.assertEqual(re.findall(r'^function (\S+)\(', text, re.M)[-2:], ['cin_test_own1', 'cin_test_own2'])
        self.assertIn('schedule( "cin_test_own1();", 0.5 );', text)
        for bad in ('f(', ')', '"', "'a", '{ ( }', 'x = "\\";'):
            self.assertRefused(ci_spec([dict(self.ONE, code=bad)]), 'shots[1].code', 'would be lost')
        for good in ('// it\'s (\ngo();', 'say( "}" );', "say( '\\' );", '# ('):
            self.assertEqual(errors(ci_spec([dict(self.ONE, code=good)])), [], good)

    def test_scheduled_texts_stay_short(self):
        """Under 768 characters, with the longest paths and names."""
        long = 'MissionGroup/' + 'a' * (cs_gen.CIN_PATH_MAX - 13)
        spec = ci_spec([dict(self.ONE, object=long, camera='dominant', other=long, do=[{'action': 'guard', 'at': 1, 'who': long, 'path': long}],
                             say=[{'at': 1, 'file': 'a' * (cs_gen.CIN_FILE_MAX - 4) + '.wav'}])], name='a' * 31)
        self.assertLess(max(len(m) for m in re.findall(r'schedule\( "((?:\\.|[^"\\])*)"', self.script(spec))), 600)

    def test_line_ends_key_order_and_the_spec_is_not_changed(self):
        for name, spec, note in cs_gen.VECTORS:
            if name.startswith('ci') and not errors(spec):
                before = copy.deepcopy(spec)
                text = cs_gen.build(spec, FACTS)
                self.assertEqual(spec, before)
                turned = json.loads(json.dumps(spec), object_pairs_hook=lambda p: dict(reversed(p)))
                self.assertEqual(cs_gen.build(turned, FACTS), text)
                self.assertNotIn('\n\n\n', text.replace('\r', ''))

    @unittest.skipUnless(LINT, 'cs_lint.py is not beside cs_gen.py')
    def test_lint_clean(self):
        with tempfile.TemporaryDirectory() as d:
            for name, spec, note in cs_gen.VECTORS:
                if name.startswith('ci') and not errors(spec):
                    p = os.path.join(d, name + '.cs')
                    with open(p, 'wb') as f:
                        f.write(cs_gen.build(spec, FACTS).encode('ascii'))
                    for exe in cs_gen.LINT_EXES:
                        self.assertEqual(cs_gen.lint_file(p, exe, True), (None, []), (name, exe))


class Keys(unittest.TestCase):
    """keys.json, the list of the keys for a page with forms, says what check() does."""
    ATTRIBUTES = {'name', 'label', 'type', 'help', 'required', 'level', 'sample', 'default', 'default_text', 'rule', 'unit', 'min', 'max',
                  'max_is_last_of', 'not_between', 'as_text', 'warn_above', 'warn_below', 'chars', 'min_length', 'max_length', 'warn_length', 'count_with',
                  'count_twice', 'not_blank', 'may_be_empty', 'list', 'any_case', 'other_values', 'item', 'item_labels', 'keys', 'min_items',
                  'max_items', 'no_doubles', 'unique', 'optional_in_last_row', 'endings', 'no_ending', 'folders', 'starts_with',
                  'starts_with_only_warned', 'class', 'script_class', 'separators', 'together', 'shown_when', 'row_shown_when', 'changes', 'decimals', 'words'}
    TYPES = {'text', 'long_text', 'colour_text', 'number', 'yes_no', 'choice', 'list', 'rows', 'row', 'path', 'date', 'file_name'}
    TEXTS = {'text', 'long_text', 'colour_text', 'path', 'file_name'}
    # what else a spec needs so that a key can stand at its limit: (kind, key, 'min' or 'max') and the other keys
    BESIDE = {('swarm_map', 'drop_radius', 'max'): {'warning_distance': cs_gen.BIG},
              ('swarm_map', 'warning_distance', 'min'): {'drop_radius': 1},
              (cs_gen.MOS_KIND, 'king_range', 'min'): None,           # no warn_range is smaller than the smallest
              (cs_gen.MOS_KIND, 'warn_range', 'max'): None,           # and no king_range larger than the largest
              ('mercs_sandd_map', 'min_distance', 'max'): {'max_distance': cs_gen.BIG},
              ('mercs_sandd_map', 'max_distance', 'min'): {'min_distance': 1},
              ('campaign_mission', 'border.warn_at', 'max'): {'border.lost_at': 9000},
              ('campaign_mission', 'border.lost_at', 'min'): {'border.warn_at': 1000},
              ('cinematic', 'shots.0.seconds', 'min'): {'shots.0.say': [], 'shots.0.do': [], 'groups': [], 'end.fade': 0.25, 'shots.0.in': 0.5},
              ('cinematic', 'shots.0.say.0.at', 'max'): {'shots.0.seconds': 600},
              ('cinematic', 'shots.0.do.0.at', 'max'): {'shots.0.seconds': 600},
              ('cinematic', 'groups.0.at', 'max'): {'shots.0.seconds': 600},
              ('cinematic', 'shots.0.say.0.waypoint', 'max'): None,    # the example's path has four points
              ('cinematic', 'shots.0.do.0.waypoint', 'max'): None,
              ('cinematic', 'groups.0.shot', 'max'): None}             # and there is one shot

    def places(self):
        """(start, whole example, path, key as it is there) for every key, in each start where the key is shown. A path has a
        0 for the first row of a list of rows."""
        for start in key_starts():
            spec = cs_gen.sample_spec(KEYS, start, True)
            fields = cs_gen.keys_of(KEYS, start['kind'])

            def walk(keys, path, rows):
                for f in keys:
                    now = cs_gen.key_now(fields, spec, f)
                    if now is None or not cs_gen.key_in_row(rows, now):
                        continue
                    here = path + [f['name']]
                    yield start, spec, here, now
                    if 'keys' in f:
                        here = here + ([0] if f['type'] == 'rows' else [])
                        yield from walk(f['keys'], here, rows + [[f['keys'], self.at(spec, here)]])
            yield from walk(fields, [], [])

    def at(self, spec, path):
        for p in path:
            spec = spec[p]
        return spec

    def rows(self, spec, path):
        """The rows around the key at path, as key_in_row() takes them."""
        keys, out = cs_gen.keys_of(KEYS, spec['kind']), []
        for i, p in enumerate(path[:-1]):
            if not isinstance(p, int):
                f = [f for f in keys if f['name'] == p][0]
                keys = f.get('keys', [])
                out.append([keys, self.at(spec, path[:i + 2] if f['type'] == 'rows' else path[:i + 1])])
        return out

    def once(self):
        """places(), each key once for each form it has."""
        seen = set()
        for start, spec, path, f in self.places():
            mark = (start['kind'], str(path), json.dumps(f, sort_keys=True) if 'keys' not in f else '')
            if mark not in seen:
                seen.add(mark)
                yield start, spec, path, f

    def put(self, spec, path, value, **beside):
        s = copy.deepcopy(spec)
        o = s
        for p in path[:-1]:
            o = o[p]
        o[path[-1]] = value
        return s

    def beside(self, spec, kind, path, end):
        """The spec with the other keys BESIDE names; None when no spec can hold the limit."""
        name = '.'.join(str(p) for p in path)
        if kind == 'campaign_folder' and path[:2] == ['missions', 0]:
            more, front = self.BESIDE.get(('campaign_mission', '.'.join(str(p) for p in path[2:]), end), {}), ['missions', 0]
        else:
            more, front = self.BESIDE.get((kind, name, end), {}), []
        if more is None:
            return None
        for k, v in more.items():
            spec = self.put(spec, front + [int(p) if p.isdigit() else p for p in k.split('.')], v)
        return spec

    def ok(self, spec, path, value):
        got = errors(self.put(spec, path, value))
        self.assertEqual(got, [], (spec['kind'], path, value))

    def refused(self, spec, path, value, why=''):
        """The value is refused, and a message names the key (in campaign_folder, the digits of a date are told of the list)."""
        got = errors(self.put(spec, path, value) if path else spec)
        names = [str(p + 1) if isinstance(p, int) else p for p in path]
        for m in got:
            steps = key_steps(m.split(': ')[0])
            if steps[:len(names)] == names or (names[-1] == 'date' and spec['kind'] == 'campaign_folder' and steps == names[:1]):
                return
            if isinstance(path[-1], int) and steps == names[:-1] and re.search(r'\bitem %s\b' % names[-1], m):
                return
        self.fail('%s %s = %r %s: not refused by name: %s' % (spec['kind'], path, value, why, got))

    def test_shipped(self):
        with open(os.path.join(VEC, 'keys.json'), 'rb') as f:
            shipped = f.read()
        self.assertEqual(shipped, cs_gen.keys_bytes(KEYS))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'k.json')
            with mock.patch('sys.stdout', io.StringIO()):
                self.assertEqual(cs_gen.main(['keys', p, '--facts', os.path.join(VEC, 'facts.json')]), 0)
            with open(p, 'rb') as f:
                self.assertEqual(f.read(), shipped)
            shutil.copytree(VEC, os.path.join(d, 'v'))
            with open(os.path.join(d, 'v', 'keys.json'), 'wb') as f:
                f.write(shipped.replace(b'"Password"', b'"Pass word"'))
            out = io.StringIO()
            self.assertGreater(cs_gen.run_check(os.path.join(d, 'v'), out, lint=None, root=d), 0)
            self.assertIn('FAIL keys.json: it is not the list this cs_gen.py makes', out.getvalue())

    def test_shape(self):
        """Every part of a key is one the manual describes, every list and key it points to is there, every text is plain."""
        shipped = cs_gen.keys_bytes(KEYS).decode('ascii')
        self.assertEqual([k['kind'] for k in KEYS['kinds'] if k['kind'] not in cs_gen.KINDS], [])
        self.assertEqual(len(KEYS['kinds']), len(cs_gen.KINDS))
        self.assertNotIn('null', shipped.replace('"max": null', ''))
        used = set()

        def one(f, top, before, item, row=()):
            used.update(k for k in f if k != 'when')
            self.assertEqual(set(f) - self.ATTRIBUTES - ({'when'} if 'when' in f else set()), set(), f)
            if 'when' not in f:
                self.assertIn(f['type'], self.TYPES)
            if 'type' in f and f['type'] in self.TEXTS:
                self.assertIn(f['chars'], KEYS['chars'], f)
            if 'list' in f:
                self.assertIn(f['list'], KEYS['lists'])
            if f.get('type') == 'path':
                self.assertIsInstance(f['class'], list)
            for c in f.get('row_shown_when', []):
                self.assertIn(c['key'], row, 'a condition on a row names a key that comes before, there or in a row around it')
            for c in f.get('shown_when', []) + f.get('when', []):
                self.assertIn(c['key'].split('.')[0], before + ['campaign'], 'a condition names a key that comes before')
                self.assertEqual(len(set(c) & {'is', 'given'}), 1)
            if not item and 'when' not in f:
                for k in ('name', 'label', 'help', 'required', 'level'):
                    self.assertIn(k, f)
                self.assertIn(f['level'], ('basic', 'more'))
                self.assertTrue(f['help'].endswith('.') and '. ' not in f['help'] and len(f['help']) < 130, f['help'])
                self.assertTrue('sample' in f or 'keys' in f, f)
                if not f['required']:
                    self.assertTrue('default' in f or 'default_text' in f or 'keys' in f or 'list' in f, f)
            for c in f.get('changes', []):
                one(c, top, before, True)
            if 'item' in f:
                one(f['item'], top, before, True)
            names = [k['name'] for k in f.get('keys', [])]
            self.assertEqual(len(names), len(set(names)))
            for i, k in enumerate(f.get('keys', [])):
                one(k, top, before, False, list(row) + names[:i])
        for kind in [{'kind': None, 'keys': KEYS['common']}] + KEYS['kinds']:
            names = [f['name'] for f in KEYS['common']]
            for f in kind['keys']:
                one(f, kind, names, False)
                names.append(f['name'])
            if kind['kind']:
                self.assertTrue(kind['title'] and kind['makes'].endswith('.'))
                self.assertIn(kind['group'], ('server', 'map', 'mode', 'campaign'))
        self.assertEqual(self.ATTRIBUTES - used, set(), 'described, but used by no key')
        for name, rows in KEYS['lists'].items():
            for r in rows:
                self.assertLessEqual({'value', 'label'}, set(r), name)
                self.assertLessEqual(set(r), {'value', 'label', 'for', 'x', 'y'}, name)

    def test_every_key_is_in_the_list(self):
        """The keys check_keys() lets pass are the keys of the list, at every place of a spec."""
        listed, asked = {}, {}
        for start, spec, path, f in self.places():
            front = start['kind'] + ' ' + '.'.join(str(p) for p in path[:-1])
            listed.setdefault(front, set()).add(f['name'])
        real = cs_gen.check_keys
        for start in key_starts():
            spec = cs_gen.sample_spec(KEYS, start, True)

            def rec(c, o, allowed, where, kind=start['kind']):
                steps = ['0' if w.isdigit() else w for w in key_steps(where)]
                asked.setdefault(kind + ' ' + '.'.join(steps), []).append(set(allowed))
                return real(c, o, allowed, where)
            with mock.patch.object(cs_gen, 'check_keys', rec):
                self.assertEqual(errors(spec), [])
        for front, sets in asked.items():
            kind, place = front.split(' ', 1)
            if kind == 'campaign_folder' and 'missions' not in place and front not in listed:
                front = 'campaign_folder missions.0' + ('.' + place if place else '')         # the check of a part
            want = listed[front] | ({'next_mission'} if front == 'campaign_folder missions.0' else set())   # refused there with a reason
            for s in sets:
                if front == cs_gen.MOS_KIND + ' bases.0' and s == set(cs_gen.CNH_BASE_KEYS):
                    continue                                           # the check of cnh_map, on bases this kind made
                self.assertEqual(s, want, front)
        fronts = {f if not f.startswith('campaign_folder missions.0.') else f.replace('missions.0.', '') for f in listed}
        self.assertEqual(fronts - set(asked), set())

    def test_examples_build(self):
        """A spec of samples only builds, with the required keys alone and with all, in every kind and form."""
        made = set()
        for start in key_starts():
            for all_keys in (False, True):
                spec = cs_gen.sample_spec(KEYS, start, all_keys)
                self.assertEqual(errors(spec), [], start)
                self.assertTrue(all(texts(spec)))
                made.add(spec['kind'])
                shown = {f['name'] for f in cs_gen.keys_of(KEYS, spec['kind']) if cs_gen.key_now(cs_gen.keys_of(KEYS, spec['kind']), spec, f)}
                self.assertLessEqual(set(spec), shown)
                if all_keys:
                    self.assertEqual(set(spec), shown)
        self.assertEqual(made, set(cs_gen.KINDS))

    def test_examples_before_anything_is_chosen(self):
        """key_sample() and key_row() for every key of every kind, at every depth, in a spec that has its kind and nothing else: a value of the
        key's type, never an error. A list that hangs on a map has no rows then (a new base of mode_on_stock_map, before there is a map)."""
        types = {'number': (int, float), 'date': (int, float), 'yes_no': bool, 'list': list, 'rows': list, 'row': dict}
        n = 0
        for kind in cs_gen.KINDS:
            spec = {'kind': kind}

            def walk(keys, rows):
                nonlocal n
                for f in keys:
                    for all_keys in (False, True):
                        v = cs_gen.key_sample(KEYS, spec, rows, f, all_keys)
                        n += 1
                        if f['type'] != 'choice' and not f.get('as_text'):
                            self.assertIsInstance(v, types.get(f['type'], str), (kind, f['name']))
                        self.assertIsNotNone(v, (kind, f['name']))
                        if 'keys' in f:
                            row = cs_gen.key_row(KEYS, spec, rows, f, {}, all_keys)
                            self.assertIsInstance(row, dict)
                            walk(f['keys'], rows + [[f['keys'], row]])
                            walk(f['keys'], rows + [[f['keys'], {}]])
            walk(cs_gen.keys_of(KEYS, kind), [])
            self.assertEqual(spec, {'kind': kind})
        self.assertGreater(n, 600)
        bases = [f for f in cs_gen.keys_of(KEYS, cs_gen.MOS_KIND) if f['name'] == 'bases'][0]
        pad = [f for f in bases['keys'] if f['name'] == 'pad'][0]
        self.assertEqual(cs_gen.key_rows(KEYS, {'kind': cs_gen.MOS_KIND}, pad['list']), [])
        row = lambda **more: cs_gen.key_row(KEYS, dict(more, kind=cs_gen.MOS_KIND), [], bases, {}, False)['pad']
        self.assertEqual(row(), pad['sample'])
        self.assertIn(row(mode='capture_and_hold', stock_map='CTF_Winter_Wasteland'),
                      [p['name'] for p in FACTS['stock_maps']['CTF_Winter_Wasteland']['pads']])       # and one of the map, once it is chosen

    def test_defaults_build(self):
        """A key written out with its default gives the same script as the key left out; so do all of them at once."""
        # the library's own value: written only when it is given, as one line more
        writes = {('overrun_convoy_map', 'ai_to_human_ratio'), ('overrun_convoy_map', 'extra_ai'), ('swarm_map', 'drop_radius'),
                  ('swarm_map', 'warning_distance'), ('swarm_map', 'warning_buffer')}
        wrote = set()
        same = lambda s: [cs_gen.check(s, FACTS)['errors']] + texts(s)
        for start in key_starts():
            fields = cs_gen.keys_of(KEYS, start['kind'])
            whole = cs_gen.sample_spec(KEYS, start, True)
            for f in fields:
                now = cs_gen.key_now(fields, whole, f)
                if now is None or 'default' not in now or f['name'] in start:
                    continue
                bare = {k: v for k, v in whole.items() if k not in (f['name'], now.get('together'))}
                if f['name'] == 'exe':
                    bare.pop('team_damage', None)
                bare = {k: v for k, v in bare.items() if cs_gen.key_now(fields, bare, [g for g in fields if g['name'] == k][0])}
                if errors(bare):                                       # king_range without warn_range, for one: the example's own
                    bare = cs_gen.sample_spec(KEYS, start, False)
                full = dict(bare)
                full[f['name']] = now['default']
                if 'together' in now:
                    full[now['together']] = 0
                if (start['kind'], f['name']) in writes:
                    short, long = [cs_gen.build(s, FACTS).split('\n') for s in (bare, full)]
                    more = [l for l in long if l not in short]
                    self.assertEqual([l for l in short if l not in long], [])
                    if more:                                           # the still library's drop_radius is always written
                        wrote.add((start['kind'], f['name']))
                        self.assertEqual(len([l for l in more if l.startswith('$') and l.split(';')[0].endswith(' = %d' % now['default'])]), 1, more)
                        self.assertEqual([l for l in more if l[:1] not in '$/'], [])
                    continue
                self.assertEqual(same(bare), same(full), (start, f['name']))
        self.assertEqual(wrote, writes)
        for start, spec, path, f in self.once():                       # the keys of rows
            if len(path) > 1 and 'default' in f:
                s = self.put(spec, path, f['default'])
                t = self.put(spec, path, None)
                o = t
                for p in path[:-1]:
                    o = o[p]
                del o[path[-1]]
                if path[-3:-1] == ['missions', 0] and path[-1] == 'end_date':
                    continue
                self.assertEqual(same(s), same(t), (start, path))

    def test_limits_of_the_code(self):
        """The limits and defaults check() asks of check_whole(), check_bool() and check_enum() are those of the list."""
        listed = {}
        for start, spec, path, f in self.places():
            listed[json.dumps(start) + ' ' + '.'.join(str(p) for p in path)] = f
        n = 0
        for start in key_starts():
            spec = cs_gen.sample_spec(KEYS, start, True)
            calls = []
            whole, yes_no, enum, number = cs_gen.check_whole, cs_gen.check_bool, cs_gen.check_enum, cs_gen.check_number
            with mock.patch.object(cs_gen, 'check_whole', lambda c, s, k, d, lo, hi, why, prefix='':
                                   (calls.append((prefix + k, d, lo, hi)), whole(c, s, k, d, lo, hi, why, prefix))[1]), \
                    mock.patch.object(cs_gen, 'check_bool', lambda c, s, k, d: (calls.append((k, d, None, None)), yes_no(c, s, k, d))[1]), \
                    mock.patch.object(cs_gen, 'check_enum', lambda c, s, k, ch, d, prefix='':
                                      (calls.append((prefix + k, d, None, None)), enum(c, s, k, ch, d, prefix))[1]), \
                    mock.patch.object(cs_gen, 'check_number', lambda c, s, k, d, lo, hi, scale, why, prefix:
                                      (calls.append((prefix + k, d if d is None else d / scale, lo / scale, hi / scale)),
                                       number(c, s, k, d, lo, hi, scale, why, prefix))[1]):
                cs_gen.check(spec, FACTS)
            for place, default, lo, hi in calls:
                steps = '.'.join('0' if w.isdigit() else w for w in key_steps(place))
                f = None
                for front in ('', 'missions.0.', 'campaign.'):
                    f = f or listed.get(json.dumps(start) + ' ' + front + steps)
                if f is None:
                    self.assertIn(steps, ('cur_date', 'next_mission', 'flush_old_news', 'team_damage', 'game_type', 'weather_sound', 'allow_deathmatch'), start)     # a part of campaign_folder; exe 1000
                    continue
                n += 1
                if default not in (None, '') and 'default' in f:       # a key of cinematic says in words what no default holds: groups' shot 0
                    self.assertEqual(f['default'], default, (start, place))
                elif default is not None:
                    self.assertTrue('default_text' in f or default == '', (start, place))
                if hi is not None and f['type'] == 'number' and 'max_is_last_of' not in f:
                    self.assertEqual((f['min'], f['max']), (lo, hi), (start, place))
        self.assertGreater(n, 300)

    def test_numbers(self):
        """A number at each limit is taken, one past it is refused, and so is a number with a point."""
        n = 0
        for start, spec, path, f in self.once():
            if f['type'] not in ('number', 'date') or f.get('as_text'):
                continue
            low, high = f['min'], f['max']
            if 'max_is_last_of' in f:
                self.assertIsNone(high)
                high = len(spec[f['max_is_last_of']]) - 1
            folder_date = f['type'] == 'date' and start['kind'] == 'campaign_folder'
            for end, at, past in (('min', low, low - 1), ('max', high, high + 1)):
                s = self.beside(spec, start['kind'], path, end)
                if s is not None and not folder_date:                  # those follow each other: test_dates_of_a_folder
                    self.ok(s, path, at)
                self.refused(spec, path, past)
                n += 1
            for past in f.get('not_between', []):
                self.refused(spec, path, past)
            if 'decimals' in f:
                step = 10 ** -f['decimals']
                self.refused(spec, path, low + step / 2)
                self.ok(spec, path, round(f['sample'] + step, 6))
            else:
                self.refused(spec, path, low + 0.5)
            self.refused(spec, path, 'x')
            for name, step in (('warn_above', 1), ('warn_below', -1)):
                if f.get(name):
                    label = lambda v: [w for w in warnings(self.put(spec, path, v)) if path[-1] in w.split(': ')[0] or 'digits' in w]
                    self.assertEqual(label(f[name]), [], path)
                    self.assertNotEqual(label(f[name] + step), [], path)
        self.assertGreater(n, 150)

    def test_dates_of_a_folder(self):
        for race, low, high in (('human_rebel', 10000000, 99999999), ('human_imperial', 10000000, 99999999), ('cybrid', 1000000, 9999999)):
            for d in (low, high):
                spec = cs_gen.sample_spec(KEYS, {'kind': 'campaign_folder', 'campaign': {'player_race': race, 'start_date': d}}, True)
                spec['missions'][0]['end_date'] = d
                spec['news'][0]['date'] = spec['events'][0]['date'] = d
                self.assertEqual(errors(spec), [], (race, d))

    def grown(self, spec, f, size):
        """The key's sample made longer or shorter to that many characters, as the check counts them."""
        s = f['sample']
        end = next((e for e in f.get('endings', []) if s.endswith(e)), '')
        if 'count_with' in f:
            size -= len(spec['news'][0][f['count_with']]) + 1
        front = f.get('starts_with', '') + ('/' if f['type'] == 'path' else '')
        return front + 'a' * (size - len(front) - len(end)) + end

    def test_lengths(self):
        n = 0
        for start, spec, path, f in self.once():
            if f['type'] in self.TEXTS:
                if 'max_length' in f:
                    self.ok(spec, path, self.grown(spec, f, f['max_length']))
                    self.refused(spec, path, self.grown(spec, f, f['max_length'] + 1))
                    n += 1
                if 'warn_length' in f:
                    says = lambda size: [w for w in warnings(self.put(spec, path, self.grown(spec, f, size))) if 'longer than' in w]
                    self.assertEqual(says(f['warn_length']), [], path)
                    self.assertNotEqual(says(f['warn_length'] + 1), [], path)
                if 'count_twice' in f and 'max_length' in f:
                    self.ok(spec, path, 'a' * (f['max_length'] - 2) + f['count_twice'])
                    self.refused(spec, path, 'a' * (f['max_length'] - 1) + f['count_twice'])
                empty = f.get('min_length', 0) == 0 and not f.get('not_blank') and not f.get('starts_with') and f.get('chars') != 'decimal'
                if f.get('may_be_empty') or (empty and not f['required']) or (empty and f['type'] == 'long_text'):
                    self.ok(spec, path, '')
                elif not empty:
                    self.refused(spec, path, '')
                if f.get('not_blank') and not f.get('may_be_empty'):
                    self.refused(spec, path, '   ')
        self.assertGreater(n, 10)

    def test_letters(self):
        """Every letter of a key's set is taken in the middle of its text, and no other is."""
        n = 0
        for start, spec, path, f in self.once():
            f = dict(f)
            value = f.get('sample')
            if f['type'] == 'list' and 'chars' in f['item'] and f['item']['type'] != 'choice':
                f, path, value = f['item'], path + [0], value[0]
            elif f['type'] == 'list' and 'chars' in f['item']:         # a list to choose from that takes other values too
                f, path, value = dict(cs_gen.key_now(cs_gen.keys_of(KEYS, start['kind']), spec, f['item'])), path + [0], 'No_such_value'
                self.assertTrue(f['other_values'])
                f['type'] = 'text'
            if f['type'] not in self.TEXTS and f.get('chars') != 'decimal':
                continue
            allowed = KEYS['chars'][f['chars']]['allowed']
            pairs = '"\'(){}' if f.get('name') == 'code' else ''       # a mark that needs its partner: Cinematic.test_own_lines
            cut = {'file_name': len(value) - 5, 'path': len(value) - 2}.get(f['type'], len(value) // 2)
            good = [c for c in allowed if f['chars'] != 'decimal' or c.isdigit()]
            for c in good:
                if c not in pairs:
                    self.ok(spec, path, value[:cut] + c + value[cut:])
            # é, U+2019, a tab, a line break, U+1F600
            for c in [chr(i) for i in range(32, 127)] + [chr(233), chr(8217), '\t', '\n', chr(128512)]:
                if c not in allowed:
                    self.refused(spec, path, value[:cut] + c + value[cut:], 'letter')
                    n += 1
        self.assertGreater(n, 1000)

    def test_choices(self):
        """Every value of a list that fits the spec is taken; another is refused, or taken with a warning where the list says so."""
        n = 0
        seen = set()
        for start, spec, path, f in self.places():
            many = f['type'] == 'list'
            c = f['item'] if many else f
            if c['type'] != 'choice' or f['name'] in ('kind', 'game_type', 'mode', 'exe', 'series', 'library', 'form', 'stock_map', 'player_race',
                                                         'where', 'camera', 'action', 'formation', 'colour'):
                continue                                               # those are tried by the starts
            c = cs_gen.key_now(cs_gen.keys_of(KEYS, start['kind']), spec, c)
            rows = [r['value'] for r in cs_gen.key_rows(KEYS, spec, c['list'])]
            mark = (start['kind'], str(path), str(rows))
            if mark in seen:
                continue
            seen.add(mark)
            self.assertTrue(rows, (start, path))
            fill = lambda v: v
            if f['name'] == 'on':
                fill = lambda v: [v]
                spec = self.put(spec, path[:-1] + ['off'], [])
            elif many and f['name'] != 'drop_zones':
                least = max(f.get('min_items', 1), 1)
                fill = lambda v: ([v] + [r for r in rows if r != v][:least - 1])
            if f['name'] == 'missions' and spec.get('teams'):
                spec = self.put(spec, ['team_play'], True)
            if f['name'] == 'missions' and spec.get('team_play') is False:
                rows = [r for r in rows if not FACTS['stock_maps'][r]['team_play']]
            for v in rows:
                self.ok(spec, path, fill(v))
                n += 1
                if c.get('any_case'):
                    self.ok(spec, path, fill(v.upper()))
                elif isinstance(v, str) and v.upper() != v and not many:
                    self.refused(spec, path, v.upper())
            self.refused(spec, path, [None] if many else None)
            # nothing the check takes is missing from the list: every number near its own, and the other pads of the map
            others = [v for v in range(1001) if v not in rows] if isinstance(rows[-1], int) and not isinstance(rows[-1], bool) else []
            if c['list'] == 'start_pads':
                others = [x['value'] for x in cs_gen.key_rows(KEYS, spec, 'pads') if x['value'] not in rows]
            for v in others:
                self.refused(spec, path, fill(v))
            other = 'No_such_value'
            if c.get('other_values'):
                got = cs_gen.check(self.put(spec, path, fill(other)), FACTS)
                self.assertEqual(got['errors'], [])
                self.assertTrue(any(other in w for w in got['warnings']))
            else:
                self.refused(spec, path, fill(other))
                self.refused(spec, path, fill(777))
                # the refusal names the same values
                for m in errors(self.put(spec, path, other if not many else [other])):
                    named = re.search(r'(?:one of: |Those are: |It has: )([^()]*)$', m)
                    if named and path[-1] in m.split(': ')[0]:
                        known = {r['value'] for r in KEYS['lists']['pads' if c['list'] == 'start_pads' else c['list']]
                                 if c['list'] != 'start_pads' or spec['stock_map'] in r['for']['stock_map']}      # one that does not fit has a message of its own
                        self.assertIn(set(named.group(1).split(', ')), (set(rows), known), (start, path))
        self.assertGreater(n, 400)

    def test_the_lists_of_the_starts(self):
        """The choices the starts are made of: each value builds, another is refused by name, and the refusal names them all."""
        for kind, name in (('server_config', 'exe'), ('map_script', 'game_type'), (cs_gen.MOS_KIND, 'mode'), ('nasherc_map', 'series'),
                           ('swarm_map', 'library'), ('paintball_map', 'form'), ('campaign_definition', 'player_race'), ('cinematic', 'where')):
            f = [f for f in cs_gen.keys_of(KEYS, kind) if f['name'] == name][0]
            rows = [r['value'] for r in KEYS['lists'][f['list']]]
            for v in rows:
                self.assertEqual(errors(cs_gen.sample_spec(KEYS, {'kind': kind, name: v}, True)), [], v)
            spec = cs_gen.sample_spec(KEYS, {'kind': kind}, False)
            spec[name] = 'nothing'
            self.assertIn(name + ': "nothing" is not one of: ', '\n'.join(errors(spec)))
            named = [m for m in errors(spec) if m.startswith(name)][0].split('one of: ')[1].split(', ')
            self.assertEqual(sorted(named), sorted(rows))
        self.assertEqual([r['value'] for r in KEYS['lists']['kinds']], [k['kind'] for k in KEYS['kinds']])
        for mode in cs_gen.MOS_MODES:                                  # each stock map, for each mode: listed or refused
            free = [r['value'] for r in KEYS['lists']['mode_maps'] if mode in r['for']['mode']]
            for name in FACTS['stock_maps']:
                spec = cs_gen.sample_spec(KEYS, {'kind': cs_gen.MOS_KIND, 'mode': mode, 'stock_map': name}, False) if name in free else \
                    {'kind': cs_gen.MOS_KIND, 'author': A, 'mode': mode, 'stock_map': name, 'mission_name': 'OV_X'}
                named = [m for m in errors(spec) if m.startswith('stock_map: ')]
                self.assertEqual(named == [], name in free, (mode, name))

    def test_how_many(self):
        """The least and the most items of a list, a value named twice, and rows that must differ."""
        n = 0
        for start, spec, path, f in self.once():
            if f['type'] not in ('list', 'rows'):
                self.assertNotIn('min_items', f)
                continue
            here = spec
            for p in path:
                here = here[p]
            self.refused(spec, path, 'x')
            if f.get('min_items', 0) > 0:
                self.refused(spec, path, here[:f['min_items'] - 1])
                n += 1
            elif f['name'] not in ('vehicles', 'weapons', 'components', 'pilots', 'on', 'off'):
                self.ok(spec, path, [])
            if 'max_items' in f:
                n += 1
                more = (here * 20)[:f['max_items']]
                if f['name'] == 'objectives':                          # a group is destroyed for one of them only
                    more = more[:1] + [{k: v for k, v in o.items() if k != 'destroy'} for o in more[1:]]
                    got = errors(self.put(spec, path, here + here[:1]))
                    for k in ('group', 'class'):
                        self.assertTrue(any(m.split(': ')[0].endswith('item 2.destroy.' + k) for m in got), got)
                if f['name'] not in ('bases', 'sounds', 'shots'):
                    self.ok(spec, path, more)
                self.refused(spec, path, (here * 20)[:f['max_items'] + 1])
            if f['type'] == 'list' and here:
                twice = here + here[:1]
                if f.get('no_doubles'):
                    self.refused(spec, path, twice)
                elif 'max_items' not in f:
                    self.ok(spec, path, twice)
            for k in f.get('keys', []):
                if k.get('unique'):
                    n += 1
                    got = errors(self.put(spec, path, here + here[:1]))
                    self.assertTrue(any(k['name'] in m.split(': ')[0] and '2' in m.split(': ')[0] for m in got), (path, got))
        self.assertGreater(n, 25)

    def test_required(self):
        n = 0
        for start, spec, path, f in self.once():
            s = copy.deepcopy(spec)
            o = s
            for p in path[:-1]:
                o = o[p]
            del o[path[-1]]
            if f['name'] == 'kind':
                self.assertEqual(errors(s)[0].split(': ')[0], 'kind')
            elif f['required'] and not f.get('optional_in_last_row'):
                n += 1
                got = errors(s)
                names = [str(p + 1) if isinstance(p, int) else p for p in path]
                self.assertTrue(any(key_steps(m.split(': ')[0]) == names for m in got), (start, path, got))
            elif 'together' in f:
                self.assertEqual([m.split(': ')[0] for m in errors(s)], [f['name']])
            else:
                # what hangs on the key goes with it
                fields = cs_gen.keys_of(KEYS, start['kind'])
                if len(path) == 1:
                    s = {k: v for k, v in s.items() if cs_gen.key_now(fields, s, [g for g in fields if g['name'] == k][0])}
                if f['name'] in ('library', 'series') and f['name'] in start:
                    continue                                           # the default is another form
                if f['name'] == 'player_race':
                    continue
                if f['name'] == 'exe' and 'team_damage' in s:
                    del s['team_damage']
                if len(path) > 1 and isinstance(path[-2], int):        # and in a row, what hangs on it there
                    rows = self.rows(s, path)
                    keys, row = rows[-1]
                    for k in [k['name'] for k in keys] * 2:
                        if k in row and not cs_gen.key_in_row(rows, [g for g in keys if g['name'] == k][0]):
                            del row[k]
                self.assertEqual(errors(s), [], (start, path))
        self.assertGreater(n, 60)
        # the last mission of a folder may go without its date; the one before it may not
        spec = cs_gen.sample_spec(KEYS, {'kind': 'campaign_folder'}, False)
        first, last = copy.deepcopy(spec['missions'][0]), copy.deepcopy(spec['missions'][0])
        last['name'] = 'mc9'
        del last['end_date']
        spec['missions'] = [first, last]
        self.assertEqual(errors(spec), [])
        del first['end_date']
        self.assertEqual([m.split(': ')[0] for m in errors(spec)], ['missions[1].end_date'])

    def test_shown_when(self):
        """A key that is not shown is refused when it is given all the same."""
        n = 0
        for start in key_starts():
            fields = cs_gen.keys_of(KEYS, start['kind'])
            for f in fields:
                if 'shown_when' not in f:
                    continue
                spec = cs_gen.sample_spec(KEYS, start, False)
                if cs_gen.key_now(fields, spec, f) is None:
                    value = f['sample'] if 'sample' in f else {}
                    if cs_gen.check(self.put(spec, [f['name']], value), FACTS)['errors'] == []:
                        self.assertIn(f['name'], (), (start, f['name']))
                    self.refused(spec, [f['name']], value)
                    n += 1
        self.assertGreater(n, 40)

    def test_row_shown_when(self):
        """A key of a row that the rest of the row does not call for is refused when it is given."""
        n = 0
        for start in key_starts():
            if start['kind'] != cs_gen.CIN_KIND:
                continue
            spec = cs_gen.sample_spec(KEYS, start, True)

            def walk(keys, path, rows):
                for f in keys:
                    if f['type'] in ('rows', 'row') and cs_gen.key_in_row(rows, f) and f['name'] in self.at(spec, path):
                        here = path + [f['name']] + ([0] if f['type'] == 'rows' else [])
                        yield from walk(f['keys'], here, rows + [[f['keys'], self.at(spec, here)]])
                    if not cs_gen.key_in_row(rows, f):
                        yield path + [f['name']], f
            for path, f in walk(cs_gen.keys_of(KEYS, cs_gen.CIN_KIND), [], []):
                self.assertNotIn(path[-1], self.at(spec, path[:-1]))
                self.refused(spec, path, f.get('sample', [{'x': 1, 'y': 1}]))
                n += 1
        self.assertGreater(n, 50)
        # a row of its own, for a button that adds one
        shots = [f for f in cs_gen.keys_of(KEYS, cs_gen.CIN_KIND) if f['name'] == 'shots'][0]
        self.assertEqual(cs_gen.key_row(KEYS, {'kind': cs_gen.CIN_KIND}, [], shots, {'camera': 'orbit'}, False),
                         {'camera': 'orbit', 'object': 'MissionGroup/scene/herc1', 'seconds': 20})

    def test_file_names_and_paths(self):
        n = 0
        for start, spec, path, f in self.once():
            many = f['type'] == 'list'
            c = f['item'] if many else f
            if c['type'] not in ('file_name', 'path'):
                continue
            fill = (lambda v: [v]) if many else (lambda v: v)
            value = f['sample'][0] if many else f['sample']
            n += 1
            if 'endings' in c:
                for e in c['endings']:
                    self.ok(spec, path, fill('my_file' + e))
                    self.ok(spec, path, fill('my_file' + e.upper()))
                for bad in ['my_file'] + ['my_file' + e for e in ('.bmp', '.smk', '.rec', '.wav', '.vol', '.ddb', '.cs', '.dts', '.txt', '.log', '.mis')
                                          if e not in c['endings']]:
                    self.refused(spec, path, fill(bad))
                (self.ok if c['folders'] else self.refused)(spec, path, fill('campaign\\Mine\\my_file' + c['endings'][0]))
            elif c['type'] == 'file_name' and f['name'] != 'folder':
                self.assertTrue(c['no_ending'], path)
                self.refused(spec, path, value + '.cs')
                self.refused(spec, path, value + '.mis')
            if c['type'] == 'path':
                for sign in ('/', '\\'):
                    (self.ok if sign in c['separators'] else self.refused)(spec, path, fill('MissionGroup%sSome Group%sthing' % (sign, sign)))
            if 'starts_with' in c:
                other = fill('Other' + value)
                if c.get('starts_with_only_warned'):
                    self.ok(spec, path, other)
                    self.assertTrue([w for w in warnings(self.put(spec, path, other)) if w.startswith(path[-1] + ': ')])
                else:
                    self.refused(spec, path, other)
                self.assertEqual([w for w in warnings(spec) if w.startswith(path[-1] + ': ')], [])
                self.assertTrue(value.startswith(c['starts_with']))
                self.refused(spec, path, fill(c['starts_with']))
        self.assertGreater(n, 40)

    def test_wrong_types(self):
        """A value of another JSON type is refused by name."""
        wrong = {'yes_no': 'yes', 'choice': {}, 'row': 'x', 'rows': {}, 'list': {}, 'number': True, 'date': '28281002'}
        for start, spec, path, f in self.once():
            self.refused(spec, path, wrong.get(f['type'], 7) if not f.get('as_text') else 7)

    def cells(self, line):
        return [c.strip().replace('\0', '|') for c in line.strip().strip('|').replace('\\|', '\0').split('|')]

    @unittest.skipUnless(os.path.isfile(MANUAL), 'the manual docs/CS_GEN.md is not beside the tools folder')
    def test_manual_tables(self):
        """The key tables of the manual name the same keys, and give the same limits, choices and defaults."""
        with open(MANUAL, encoding='utf-8') as f:
            lines = f.read().split('\n')
        # the tables of each kind's section, in order: the rows of the spec each one describes
        tables = {'common': [''], 'server_config': [''], 'map_script': ['', 'orders', 'triggers', 'ai_respawns.groups', 'ai_respawns'], 'overrun_map': [''],
                  'swarm_map': [''], 'overrun_convoy_map': [''], 'mercs_sandd_map': [''], 'paintball_map': [''], 'cnh_map': ['', 'bases'],
                  'nasherc_map': [''], 'hunter_map': [''], 'campaign_definition': [''], 'campaign_news': ['', 'news'],
                  'campaign_timeline': ['', 'events'], 'campaign_mission': ['', '', 'objectives', 'objectives.destroy', 'patrols', 'border', 'rewards'],
                  'campaign_folder': ['', 'campaign'], 'four_horsemen': ['maps'], cs_gen.MOS_KIND: ['', '', 'bases', '', ''],
                  cs_gen.CIN_KIND: ['', 'shots', 'shots', 'shots.say', 'shots.do', 'shots.points', 'groups', 'end']}
        found, kind, i = {}, None, 0
        while i < len(lines):
            m = re.match(r'## (\d+)\. .*?(?:`(\w+)`)?', lines[i])
            if lines[i].startswith('## '):
                m = re.match(r'## (\d+)\. (?:The spec: )?(?:`(\w+)`|common keys)?', lines[i])
                kind = ('common' if 'common keys' in lines[i] else m.group(2)) if m else None
            if kind and re.match(r'\| (key|setting)\b', lines[i]) and lines[i + 1].startswith('|---'):
                rows, head = [], self.cells(lines[i])
                i += 2
                while lines[i].startswith('|'):
                    rows.append(self.cells(lines[i]))
                    i += 1
                found.setdefault(kind, []).append((head, rows))
            i += 1
        self.assertEqual({k: len(v) for k, v in found.items()}, {k: len(v) for k, v in tables.items()})
        n = 0
        for kind in tables:
            fields = KEYS['common'] if kind == 'common' else [k for k in KEYS['kinds'] if k['kind'] == kind][0]['keys']
            named = {}
            for place, (head, rows) in zip(tables[kind], found[kind]):
                keys = fields
                for p in place.split('.') if place else []:
                    keys = [f for f in keys if f['name'] == p][0]['keys']
                for row in rows:
                    for name in re.findall(r'`(\w+)`', row[0]):
                        f = [f for f in keys if f['name'] == name]
                        self.assertEqual(len(f), 1, (kind, place, name))
                        named.setdefault(place, set()).add(name)
                        self.compare(kind, f[0], dict(zip(head, row)), re.findall(r'`(\w+)`', row[0]).index(name))
                        n += 1
            for place in named:
                keys = fields
                for p in place.split('.') if place else []:
                    keys = [f for f in keys if f['name'] == p][0]['keys']
                told = named[place] | ({'groups'} if place == 'ai_respawns' else set())           # in the text above its table
                self.assertEqual({f['name'] for f in keys} - told, set(), (kind, place))
            if kind == 'four_horsemen':
                self.assertIn('`maps`', '\n'.join(lines))
        self.assertGreater(n, 150)

    def compare(self, kind, f, row, at):
        """One key against its row: at is its place among the keys that share the row."""
        where = (kind, f['name'], row)
        value = row.get('value', row.get('what', ''))
        usual = row.get('default', row.get('when you leave it out'))
        if usual is not None:
            self.assertEqual(usual.startswith('required'), f['required'], where)
        numbers = lambda text: [int(x.replace(',', '')) for x in re.findall(r'(?<![\w.])-?\d[\d,]*', text.replace('-', ' -').replace('- ', '-'))]
        if 'decimals' in f:
            got = re.search(r'(-?\d[\d.]*) to (\d[\d.]*\d|\d)', value)
            self.assertEqual((float(got.group(1)), float(got.group(2))), (f['min'], f['max']), where)
        elif 'max' in f and f['max'] is not None:
            got = re.search(r'(-?\d+)(?:-| to )(\d+)', value)
            if got:
                self.assertEqual((int(got.group(1)), int(got.group(2))), (f['min'], f['max']), where)
            else:
                self.assertIn(f['max'], (cs_gen.BIG, cs_gen.CAMPAIGN_DATE_MAX), where)
        if 'max_length' in f:
            got = re.search(r'(\d+) characters', value)
            if got:
                self.assertEqual(int(got.group(1)), f['max_length'], where)
        if f['type'] == 'choice' and len(KEYS['lists'][f['list']]) <= 5 and not f.get('other_values') and not re.match('as |a planet', value) and 'ship' not in f['name']:
            for r in KEYS['lists'][f['list']]:
                self.assertIn(str(r['value']), value, where)
        if 'default' in f and 'changes' not in f and usual is not None:
            d = f['default']
            text = {True: 'true', False: 'false'}.get(d) if isinstance(d, bool) else d
            if isinstance(text, (int, str)) and text != '':
                self.assertIn(str(text), usual.replace('`', '').replace('"', ''), where)

    @unittest.skipUnless(os.path.isfile(MANUAL), 'the manual docs/CS_GEN.md is not beside the tools folder')
    def test_manual_describes_every_part(self):
        with open(MANUAL, encoding='utf-8') as f:
            text = f.read()
        part = text[text.index('\n## 29. '):text.index('\n## 30. ')]
        for name in sorted(self.ATTRIBUTES | self.TYPES | set(KEYS['chars'])):
            self.assertIn('`' + name + '`', part)
        for m in re.finditer(r'(?ms)^```json\n(.*?)^```$', part):          # the example of a key is one of the list
            shown = json.loads(m.group(1))
            self.assertIn(json.dumps(shown, sort_keys=True), json.dumps(KEYS, sort_keys=True))


DRAFT = os.path.join(ROOT, 'docs', 'SS_PROJECT_DRAFT.md')


class Projects(unittest.TestCase):
    """check_project(), project_files(), project_plan() and the command "project"."""
    LIGHT = cs_gen.PJ_FIRST_LIGHT
    BASE = 'campaign/First Light/'

    def found(self, project, level='errors', at_hand=None):
        return cs_gen.check_project(project, FACTS, at_hand)[level]

    def light(self, change):
        p = copy.deepcopy(self.LIGHT)
        change(p, p['missions'][0], p['missions'][0]['script'])
        return p

    def one(self, change, place, words, level='errors'):
        """The change makes one message of this level more, with this place."""
        before = self.found(self.LIGHT, level)
        now = [m for m in self.found(self.light(change), level) if m not in before]
        self.assertEqual([m.split(': ')[0] for m in now], [place], now)
        self.assertIn(words, now[0])

    def test_vectors(self):
        for name, p, note, at_hand in cs_gen.PROJECT_VECTORS:
            before = copy.deepcopy(p)
            res = cs_gen.check_project(p, FACTS, at_hand)
            self.assertEqual(p, before, name)
            self.assertEqual(res, cs_gen.check_project(p, FACTS, at_hand))
            bad = res['opening'] + res['errors']
            self.assertEqual(bool(bad), name.startswith('pjr'), (name, bad))
            self.assertFalse(res['opening'] and res['errors'])
            for level in res:
                for m in res[level]:
                    self.assertRegex(m, r'^[a-z(][\w.()\[\] ]*: \S', name)
                    self.assertTrue(m.isascii() and not re.search(r'\bitem \d+\.', m), m)
                self.assertEqual(len(set(res[level])), len(res[level]), (name, res[level]))
            alone = cs_gen.check_project(p, FACTS)
            alone = alone['opening'] + alone['errors']
            if alone:
                with self.assertRaises(cs_gen.GenError) as e:
                    cs_gen.project_files(p, FACTS)
                self.assertEqual(e.exception.errors, alone)
            elif bad:                              # only the author's own .mis, which project_files() is not told of, is at fault
                self.assertIsNotNone(at_hand, name)
            else:
                for path, text in cs_gen.project_files(p, FACTS):
                    self.assertTrue(text.endswith('\n'), path)

    @unittest.skipUnless(os.path.isfile(DRAFT), 'the description of the format is not here')
    def test_the_examples_of_the_format(self):
        with open(DRAFT, encoding='utf-8') as f:
            blocks = re.findall(r'(?ms)^```json\n(\{"format".*?)^```$', f.read())
        self.assertEqual([json.loads(b) for b in blocks], [cs_gen.PROJECT_VECTORS[1][1], self.LIGHT])

    def test_hand_over(self):
        """The project becomes the spec of campaign_folder, with paths for "@id" and what follows from the project filled in."""
        spec = cs_gen.project_spec(self.LIGHT, FACTS)
        self.assertEqual(errors(spec), [])
        a, b = spec['missions']
        self.assertEqual({k: a[k] for k in ('name', 'planet', 'mis_made', 'own_code', 'first_nav', 'border', 'patrols', 'objectives')}, {
            'name': 'fl1', 'planet': 'mars', 'mis_made': True, 'own_code': False, 'first_nav': 'MissionGroup/NavAlpha',
            'border': {'center': 'MissionGroup/NavAlpha', 'warn_at': 3000, 'lost_at': 3500},
            'patrols': [{'group': 'MissionGroup/Raiders', 'path': 'MissionGroup/RaiderPath'}],
            'objectives': [{'short': 'Destroy the patrol', 'destroy': {'class': 'Raiders', 'group': 'MissionGroup/Raiders'}}]})
        self.assertEqual((b['own_code'], 'patrols' in b), (True, False))
        files = cs_gen.project_files(self.LIGHT, FACTS)
        self.assertEqual(files, cs_gen.build_files(spec, FACTS))
        self.assertEqual([f for f, t in files], [self.BASE + n for n in ('campaign.cs', 'fl1.cs', 'fl2.cs', 'scanX.cs', 'encyclopedia.cs', 'readme.txt')])
        self.assertIn('nextMission          = "fl2";', dict(files)[self.BASE + 'fl1.cs'])
        ctf = [v[1] for v in cs_gen.PROJECT_VECTORS if v[0] == 'pj03_ctf_own_ground'][0]
        self.assertEqual(cs_gen.project_spec(ctf, FACTS)['teams'], ['blue', 'purple'])

    @unittest.skipUnless(os.path.isfile(DRAFT), 'the description of the format is not here')
    def test_the_hand_over_shown_in_the_format(self):
        """The mission fl1 as the description of the format shows it is the one project_spec() gives; "..." stands for the rest."""
        with open(DRAFT, encoding='utf-8') as f:
            block = re.search(r'(?ms)^```\n(\{"name": "fl1".*?)^```$', f.read()).group(1)
        shown = json.loads(block.replace(' ...,', ''))
        made = cs_gen.project_spec(self.LIGHT, FACTS)['missions'][0]
        self.assertEqual({k: made[k] for k in shown}, shown)
        self.assertEqual({k for k in made if k not in shown}, set(self.LIGHT['missions'][0]['script']) - set(shown))

    def test_orders_and_triggers(self):
        """The keys of map_script that the page wrote itself until 1.6: with the author's .mis the script is built whole."""
        p = copy.deepcopy([v[1] for v in cs_gen.PROJECT_VECTORS if v[0] == 'pj12_edited_map'][0])
        (path, text), = cs_gen.project_files(p, FACTS)
        self.assertEqual(path, 'multiplayer/TDM_Edited.cs')
        for line in ('$server::HudMapViewOffsetX = 120;', '   order(getObjectId("MissionGroup/AI/red"), Guard, "MissionGroup/AI/path");',
                     'function myGate::trigger::onEnter(%this, %object)', '   say(0, 0, "Somebody is here.");',
                     '   rwn_add("MissionGroup/AI/blue", "pod", "redrop", "");'):
            self.assertIn('\n' + line + '\n', text)
        p['missions'][0]['script']['ai_respawns']['groups'][0]['place'] = 'reDrop'          # one refusal, not "no object of this path" too
        self.assertEqual(len(self.found(p)), 1)
        swarm = copy.deepcopy([v[1] for v in cs_gen.PROJECT_VECTORS if v[0] == 'pjr29_orders_in_another_kind'][0])
        for k in ('orders', 'triggers'):
            del swarm['missions'][0]['script'][k]
        self.assertEqual(self.found(swarm), [])

    def test_what_the_parts_cannot_see(self):
        self.one(lambda p, m, s: s['objectives'][0].update(destroy='@bandits'), 'missions[0].script.objectives[0].destroy', 'nothing in this mission has this id')
        self.one(lambda p, m, s: s.update(first_nav='MissionGroup/Nav/Alpha'), 'missions[0].script.first_nav', 'will not have this path')
        self.one(lambda p, m, s: m['objects'].pop(0), 'missions[0].objects', 'has no drop point')
        self.one(lambda p, m, s: s.update(next_mission='fl3'), 'missions[0].script.next_mission', 'no mission of the project is called "fl3"')
        self.one(lambda p, m, s: m['groups'][0].update(name='triggers'), 'missions[0].groups[0].name', 'the .mis has already')
        self.one(lambda p, m, s: p['news'].append(dict(p['news'][0], date=28300211)), 'news[2]', 'dated after the start of the last', 'warnings')
        self.one(lambda p, m, s: p.update(news=[dict(p['news'][0], date=28300105)]), 'news', 'at least one item dated at or before')
        self.one(lambda p, m, s: p['news'][0].update(date='x'), 'news[0].date', 'whole number')
        self.one(lambda p, m, s: m.update(name='HA1'), 'missions[0].name', 'comes with the game')
        # a typed path that the .mis will have is as good as "@"
        self.assertEqual(self.found(self.light(lambda p, m, s: s.update(first_nav='missiongroup\\NAVALPHA'))), [])
        # renamed on the map, and every script finds it
        p = self.light(lambda p, m, s: m['groups'][0].update(name='Bandits'))
        t = dict(cs_gen.project_files(p, FACTS))[self.BASE + 'fl1.cs']
        self.assertIn('function Bandits::vehicle::onDestroyed(', t)
        self.assertNotIn('Raiders', t)

    def test_the_grounds(self):
        self.assertEqual(len(FACTS['grounds']), 59)
        self.assertEqual({g['folder'] for g in FACTS['grounds'].values()}, {'multiplayer', 'Human', 'Cybrid (Advanced)'})
        self.assertLessEqual({g['planet'] for g in FACTS['grounds'].values()}, set(cs_gen.MISSION_PLANETS))
        self.assertLessEqual(set(FACTS['flyers']), set(FACTS['data']['vehicle']))
        self.assertLessEqual(set(FACTS['stock_maps']), set(FACTS['grounds']))
        self.assertEqual([w.lower() for w in cs_gen.PROJECT_WORLDS], cs_gen.MISSION_PLANETS)
        for name in FACTS['grounds']:
            p = self.light(lambda p, m, s: m.update(terrain={'map': name.upper()}))
            self.assertEqual(self.found(p), [])
            self.assertEqual(cs_gen.project_spec(p, FACTS)['missions'][0]['planet'], FACTS['grounds'][name]['planet'])

    @unittest.skipUnless(TABLES, 'the stock scripts are not here')
    def test_the_nav_texts(self):
        text = cs_gen.read_text(cs_gen.stock_vol_files(ROOT)['mission.strings.cs'])
        self.assertEqual([t.lower() for t in re.findall(r'(?m)^\s*IDNAV_(\w+)\s*=', text)], cs_gen.PROJECT_LABELS)

    def test_mixed_up_projects_never_break(self):
        """Every project is refused with a reason or built, whatever stands in it."""
        odd = [None, True, 5, -1, 1.5, 28300110, 1e400, '', 'x', '@', '@raiders', '@road', 'MissionGroup/NavAlpha', 'a"b', 'caf\u00e9', [], ['x'], {}, {'x': 1}, [[1, 2]]]
        built = n = 0
        ctf = [v[1] for v in cs_gen.PROJECT_VECTORS if v[0] in ('pj03_ctf_own_ground', 'pj08_own_mis_map', 'pj07_other_kinds')]
        for base in [self.LIGHT] + ctf:
            places = []

            def walk(v, path):
                for k in (v if isinstance(v, dict) else range(len(v)) if isinstance(v, list) else []):
                    places.append(path + [k])
                    walk(v[k], path + [k])
            walk(base, [])
            for place in places:
                for v in odd + ['gone']:
                    p = copy.deepcopy(base)
                    o = p
                    for k in place[:-1]:
                        o = o[k]
                    if v == 'gone':
                        del o[place[-1]]
                    else:
                        o[place[-1]] = v
                    n += 1
                    res = cs_gen.check_project(p, FACTS, {'mis': {}, 'code': {}} if n % 2 else None)
                    if not res['opening'] and not res['errors']:
                        self.assertTrue(cs_gen.project_files(p, FACTS), place)
                        self.assertTrue(cs_gen.project_still_to_make(p))
                        built += 1
        self.assertGreater(built, 200)

    def test_places_are_those_of_the_project(self):
        """Nothing is told about an item counted from 1, nor about a list the project does not have."""
        def twice(p, m, s):
            m['groups'].append(copy.deepcopy(m['groups'][0]))
        self.assertEqual([m.split(': ')[0] for m in self.found(self.light(twice))], ['missions[0].groups[1].id', 'missions[0].groups[1].name'])
        for own in ('missions[', 'missions[1', 'missions[x]', 'missions[]'):
            p = self.light(lambda p, m, s: s.update(music=['SS3', own]))
            self.assertIn('missions[0].script.music[1]: "' + own + '" is not a track name', ' '.join(self.found(p, 'warnings')))
        for name, p, note, at_hand in cs_gen.PROJECT_VECTORS:
            res = cs_gen.check_project(p, FACTS, at_hand)
            for m in res['errors'] + res['warnings']:
                self.assertNotRegex(m, r'\bitem \d', name)

    def test_functions_of_a_script(self):
        self.assertEqual(cs_gen.project_functions('function a()\r\n{\n// function b()\n\tFunction  c::d ( %x )\nfunctional();\nfunction\n'), ['a', 'c::d'])

    def test_plan(self):
        p = self.LIGHT
        h = lambda c: c * 64
        plan = lambda old, there: cs_gen.project_plan(p, [['fl1.cs', h('a')], ['fl2.cs', h('b')]], old, there)
        r = plan([], [])
        self.assertEqual((r['write'], r['same'], r['changed'], r['left']), (['fl1.cs', 'fl2.cs'], [], [], []))
        self.assertEqual(cs_gen.project_list_read(r['list']), [['fl1.cs', h('a')], ['fl2.cs', h('b')]])
        self.assertEqual(cs_gen.project_list_read(r['list'].replace('\n', '\r\n')), [['fl1.cs', h('a')], ['fl2.cs', h('b')]])
        self.assertEqual(cs_gen.project_list_read('x\n' + h('A') + '  a.cs\n' + h('a') + ' a.cs\n' + h('a') + '  \n'), [])
        old = [['FL1.cs', h('c')], ['gone.cs', h('d')], ['fl1.mis', h('e')], ['away.cs', h('f')]]
        r = plan(old, [['fl1.cs', h('c')], ['fl2.cs', h('b')], ['gone.cs', h('9')], ['fl1.mis', h('e')]])
        self.assertEqual((r['write'], r['same'], r['changed'], r['left']), (['fl1.cs'], ['fl2.cs'], [], ['gone.cs']))
        self.assertEqual(cs_gen.project_list_read(r['list']), [['fl1.cs', h('a')], ['fl2.cs', h('b')]] + old[1:])
        self.assertEqual(plan([], [['fl1.cs', h('c')]])['changed'], ['fl1.cs'])                   # there, and in no list
        self.assertEqual(plan(old, [['fl1.cs', h('9')]])['changed'], ['fl1.cs'])                  # changed since
        self.assertEqual(plan(old, [['fl1.cs', h('a')]])['same'], ['fl1.cs'])

    def test_cli(self):
        def run(*args):
            return subprocess.run([sys.executable, '-I', cs_gen.__file__, 'project'] + list(args) + ['--facts', os.path.join(VEC, 'facts.json')],
                                  capture_output=True, text=True)

        def read(name):
            with open(os.path.join(here, name), 'rb') as f:
                return f.read()

        def files():
            return {n: read(n) for n in os.listdir(here)}
        with tempfile.TemporaryDirectory() as d:
            pf, out = os.path.join(d, 'p.ssproject.json'), os.path.join(d, 'out')
            here = os.path.join(out, 'campaign', 'First Light')

            def write(p):
                with open(pf, 'w', encoding='ascii') as f:
                    json.dump(p, f)
            write(self.LIGHT)
            r = run(pf)
            self.assertEqual((r.returncode, os.path.exists(out)), (0, False), r.stderr)
            self.assertIn('Nothing refused', r.stdout)
            r = run(pf, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('6 files written', r.stdout)
            self.assertIn('First Light/fl1.mis: made from the same project file by mission_to_spec.py with mis_tool.py, not by this tool', r.stdout)
            self.assertIn('fl2_code.cs is not there yet', r.stderr)
            want = {f.split('/')[-1]: t.encode('ascii') for f, t in cs_gen.project_files(self.LIGHT, FACTS)}
            got = files()
            listed = got.pop(cs_gen.PROJECT_LIST).decode('ascii')
            self.assertEqual(got, want)
            self.assertEqual(dict(cs_gen.project_list_read(listed)), {n: hashlib.sha256(b).hexdigest() for n, b in want.items()})
            # the author's file is looked at, and never written; a changed project replaces what is the tool's
            with open(os.path.join(here, 'fl2_code.cs'), 'w') as f:
                f.write('function init()\n{\n}\n')
            write(self.light(lambda p, m, s: m['groups'][0].update(name='Bandits')))
            r = run(pf, out)
            self.assertEqual((r.returncode, r.stderr), (0, ''), r.stdout)
            self.assertIn('1 files written, 5 already there', r.stdout)
            self.assertIn(b'Bandits::vehicle', read('fl1.cs'))
            self.assertEqual(read('fl2_code.cs'), b'function init()\n{\n}\n')
            # a file somebody worked in: nothing at all is written
            with open(os.path.join(here, 'fl1.cs'), 'ab') as f:
                f.write(b'// mine\r\n')
            os.remove(os.path.join(here, 'scanX.cs'))
            before = files()
            write(self.LIGHT)
            r = run(pf, out)
            self.assertEqual((r.returncode, files()), (1, before))
            self.assertIn('STOPPED', r.stderr)
            self.assertIn('fl1.cs', r.stderr)
            # moved out of the way it is written again; a mission with a new name leaves its old files, and says so
            os.rename(os.path.join(here, 'fl1.cs'), os.path.join(here, 'my_fl1.cs'))
            p = copy.deepcopy(self.LIGHT)
            p['missions'][1]['name'] = 'depot'
            write(p)
            r = run(pf, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('fl2.cs is from an earlier build', r.stdout)
            self.assertIn('Your own fl2_code.cs is there too', r.stdout)
            self.assertIn('delete it yourself', r.stdout)
            self.assertTrue(os.path.exists(os.path.join(here, 'fl2.cs')))
            with open(os.path.join(here, 'fl2.cs'), 'ab') as f:
                f.write(b'// mine\r\n')
            r = run(pf, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('look for code of your own in it', r.stdout)
            self.assertIn('  fl2.cs\n', read(cs_gen.PROJECT_LIST).decode('ascii'))
            self.assertFalse([n for n in os.listdir(here) if n.startswith('.')])
            # refusals, and what is no folder
            write(dict(self.LIGHT, format='ss-project 2'))
            before = files()
            r = run(pf, out)
            self.assertEqual((r.returncode, files()), (1, before))
            self.assertIn('REFUSED: format: ', r.stderr)
            self.assertEqual(run(pf, os.path.join(d, 'x.cs')).returncode, 2)
            for folder in (None, '', '../x'):      # nothing is looked for or written where the folder has no usable name
                p = copy.deepcopy(self.LIGHT)
                del p['folder']
                write(p if folder is None else dict(p, folder=folder))
                r = run(pf, out)
                self.assertEqual((r.returncode, r.stderr.count('REFUSED: folder: '), 'Traceback' in r.stderr), (1, 1, False), r.stderr)
            with open(pf, 'w') as f:
                f.write('[' * 200000)
            r = run(pf, out)
            self.assertEqual((r.returncode, 'Traceback' in r.stderr), (1, False), r.stderr)
            self.assertEqual(run(os.path.join(d, 'none.json')).returncode, 1)
            with open(os.path.join(d, 'file'), 'w') as f:
                f.write('x')
            write(self.LIGHT)
            r = run(pf, os.path.join(d, 'file'))
            self.assertEqual(r.returncode, 1)
            self.assertIn('STOPPED', r.stderr)
            # maps share a folder and its list
            for name in ('DM_One', 'DM_Two'):
                write(cs_gen.pj_map(name, {'game_type': 'dm'}, [cs_gen.pj_drop(1, 'none', 0, 0)]))
                r = run(pf, out)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn('earlier build', r.stdout)
            with open(os.path.join(out, 'multiplayer', cs_gen.PROJECT_LIST)) as f:
                self.assertEqual([n for n, h in cs_gen.project_list_read(f.read())], ['DM_Two.cs', 'DM_One.cs'])

    @unittest.skipUnless(TABLES and os.path.isfile(os.path.join(HERE, 'mis_tree.py')), 'the maps of the game, or mis_tree.py, are not here')
    def test_a_mis_at_hand(self):
        with tempfile.TemporaryDirectory() as d:
            here = os.path.join(d, 'campaign', 'My Campaign')
            os.makedirs(here)
            shutil.copyfile(os.path.join(ROOT, 'game_missions', 'retail', 'campaign', 'Human', 'HA0.mis'), os.path.join(here, 'OM1.MIS'))
            m = {'name': 'om1', 'own_mis': True, 'planet': 'mars', 'script': cs_gen.pj_script(first_nav='MissionGroup/NavMarkers/navAlpha')}
            p = cs_gen.pj_campaign(m)
            self.assertEqual(self.found(p, at_hand=cs_gen.project_at_hand(p, d)), [])
            m['script']['first_nav'] = 'MissionGroup/NavPoints/navAlpha'
            self.assertIn('your .mis has no object of this path', self.found(p, at_hand=cs_gen.project_at_hand(p, d))[0])
            self.assertEqual(cs_gen.project_at_hand(p, d)['drops'], {'om1': 1})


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
        words = {18: 'eighteen'}
        self.has('writes ' + words[len(cs_gen.KINDS)] + ' kinds of Starsiege')
        for kind in cs_gen.KINDS:
            self.has('`' + kind + '`')
        refused = sum(1 for name, spec, note in cs_gen.VECTORS if errors(spec))
        n = len(cs_gen.VECTORS)
        self.has('There are %d vectors, %d that build and %d\nrefused' % (n, n - refused, refused))
        self.has('all %d specs must' % n)
        projects = cs_gen.PROJECT_VECTORS
        bad = sum(1 for v in projects if re.match('pjr[0-9]', v[0]))
        self.has('%d project files, %d that build and %d refused' % (len(projects), len(projects) - bad, bad))
        # each kind's two numbers in section 9
        part = ' '.join(self.text[self.text.index('\n## 9. '):self.text.index('\n## 10. ')].split())
        for letters in ('ov', 'sw', 'oc', 'mi', 'pb', 'ch', 'na', 'hu', 'cp', 'cn', 'ct', 'cm', 'cf', 'fh', 'mo', 'ci'):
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
