#!/usr/bin/env python3
"""Regression tests for cs_lint.py (standard library only):  python test_cs_lint.py

Each case is a small script and the findings it must (or must not) produce. The cases pin down
rules that were read from the 1.004 executable or seen in every stock script, so a change to the
checker that breaks one of them needs a reason. Run it after every change to cs_lint.py: it must end
with OK. It runs in the checker's own folder (the tables and the manual beside it); one test runs the
checker over the stock scripts when game_scripts/ is present and compares the totals with the recorded ones.
"""
import io, json, os, re, struct, sys, tempfile, unittest, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cs_lint

ROOT = os.path.dirname(HERE)
CMDS = cs_lint.find_default(['cs_command_reference.csv'])     # beside the checker, or in ../docs
IMPROVED = cs_lint.find_default(['improved_names.csv'])       # the names Starsiege Improved adds
MANUAL = next((p for p in (os.path.join(ROOT, 'docs', 'CS_LINT.md'), os.path.join(HERE, 'README.md')) if os.path.isfile(p)), None)
N_RETAIL_WITH_FINDINGS = 33   # files of game_scripts/retail with a finding, hand-checked (test_retail_totals: 1 E, 69 W)


def lint(text, *opts, name='t.cs'):
    """Run the checker on text as a file; returns the list of printed finding lines."""
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, name)
        with open(p, 'wb') as f: f.write(text.encode('latin-1'))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cs_lint.main(list(opts) + ['--quiet', p])
        return [l.split(': ', 1)[1] for l in out.getvalue().splitlines()]


def has(lines, text): return any(text in l for l in lines)


def write_file(path, text):
    """Write text to a file and close it (an open file left to the garbage collector can stop a temporary folder's
    removal on Windows)."""
    with open(path, 'w') as f: f.write(text)


class Grammar(unittest.TestCase):
    def ok(self, text): self.assertEqual([l for l in lint(text, '--no-defaults') if l.startswith('E')], [], text)
    def bad(self, text, why=''):
        errs = [l for l in lint(text, '--no-defaults') if l.startswith('E')]
        self.assertTrue(errs and why in errs[0], '%r gave %r' % (text, errs))

    def test_accepts(self):
        self.ok('function f(%a, %b) { if (%a == 1) return %b; else if (%a) { %b++; } }')
        self.ok('for (%i = 0; %i < 3; %i++) echo(%i);')                       # file-scope % loop: legal
        self.ok('$a[1,2] = "x" @ 1.5 @ 0x1F; $b = $a $+ "y";')
        self.ok('Pilot Sentry { id = 28; name = "Sentry"; };')
        self.ok('IDMY_TAG = 00999001, "text";')
        self.ok("echo('single quotes'); # hash comment\n// slash comment")
        self.ok('%o.field = 1; %o.count[%i] = 2; $n = %o.field + *IDSTR_TEAM_RED;')
        self.ok('function a::b::c() { while (%v = getNextObject(g, %v)) echo(%v); }')
        self.ok('if (1) { function inner() { return; } }')
        self.ok("echo('a\\',\\'b');")              # the game printed a\',\'b [R, ParserForms 4, 1.003r and 1.000]

    def test_rejects(self):
        self.bad('function f() { $x = .5; }', '0.5')
        self.bad('function f() { ++%i; }', 'prefix')
        self.bad('function f() { for (;;) echo(1); }', 'three')
        self.bad('function f() { };\necho(1);', 'unexpected')                   # lone ; after a function
        self.bad('function IDfoo() { }', 'tag')
        self.bad('Pilot P { id = 1; }\necho(1);', "';'")                        # data block needs };
        self.bad('function f() { echo("a" }', "')'")
        self.bad('function f() { %x; }', 'call or an assignment')
        self.bad('function f() { $a = "open; }', 'unterminated')
        self.bad('If (%a) { echo(1); }', 'lower-case')
        self.bad('exec(\u201cfile.cs\u201d);'.encode('utf-8').decode('latin-1'), 'curly quote')   # Rock's admin guide [C]
        self.bad('echo(\x93hi\x94);', 'curly quote')
        # a file saved as UTF-8 or Unicode, as the runs showed [R, 1.004, 1.003r and retail 1.000]: a UTF-8 mark is a
        # syntax error at line 1 and nothing runs; a UTF-16 file runs nothing and prints no error at all
        self.bad('\xef\xbb\xbfecho(1);', 'UTF-8 mark')
        self.bad('\xef\xbb\xbfecho(1);', 'prints a syntax error at line 1 and runs nothing of the file')
        self.bad('\xff\xfee\x00c\x00', 'UTF-16')
        self.bad('\xff\xfee\x00c\x00', 'runs nothing of the file and prints no error at all')
        for form in ('\xef\xbb\xbfecho(1);', '\xff\xfee\x00c\x00'):          # nothing of the file runs: not the usual note
            self.assertFalse(any('everything after it' in l for l in lint(form, '--no-defaults')), form)
        for form in ('echo("a", "b", );', '{ echo("in"); }', 'if (1 == 1);', 'echo("x");;'):   # [R, ParserForms 1, 2, 5]
            self.bad(form + '\necho(1);')

    def test_if_depth(self):
        # a game run [R, 1.004 and 1.000]: 23 conditions load, the 24th is a SYNTAX ERROR
        cond = 'if((%r.first == "water") && (%r.second == "wI")) { return 1; }'
        chain = lambda n: 'function f(%r) { ' + ' else '.join([cond] * n) + ' }'
        nest = lambda n: 'function f(%r) { ' + 'if (%r) { ' * n + 'return 1;' + ' }' * n + ' }'
        self.ok(chain(23)); self.ok(nest(23)); self.ok('function f(%r) { ' + cond * 160 + ' }')
        self.bad(chain(24), 'if number 24'); self.bad(nest(24), 'if number 24')

    def test_vol_padding_is_a_warning(self):
        for junk in ('d', 'm\xa8', ';AA'):
            lines = lint('echo(1);\r\nfunction f() { return 1; }\r\n' + junk, '--no-defaults')
            self.assertTrue(has(lines, 'do not parse') and not any(l.startswith('E') for l in lines), lines)
        self.assertTrue(any(l.startswith('E') for l in lint('echo(1);\nfunction f() { return 1 }\n', '--no-defaults')))


class Game(unittest.TestCase):
    CMDS = None

    def run_lint(self, text, *opts):
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, 'cmds.txt')
            with open(c, 'w') as f: f.write('\n'.join(['say', 'schedule', 'order', 'getTeam', 'setTeam', 'killChannel', 'getObjectId',
                                          'getHUDName', 'isObject', 'playSound']))
            return lint(text, '--no-defaults', '--commands', c, *opts)

    def test_unknown_call_and_suggestion(self):
        lines = self.run_lint('function f() { killChanel(3); mine(); }\nfunction mine() { }')
        self.assertTrue(has(lines, "call to 'killChanel'") and has(lines, "did you mean 'killChannel'"), lines)
        self.assertFalse(has(lines, "'mine'"), lines)
        self.assertEqual(self.run_lint('function f() { glDrawString(1); String::left("a", 1); }', '--allow', 'gl*', '--allow', 'string::left'), [])

    def test_remote_eval_argument_limit(self):
        # the sender drops a call with more than 30 arguments after the name [E]
        csvp = CMDS
        if not os.path.exists(csvp): self.skipTest('no command table')
        run = lambda t: lint(t, '--no-defaults', '--commands', csvp)
        many = ', '.join(str(i) for i in range(31))
        self.assertTrue(has(run('function f() { remoteEval(2048, Hello, %s); }' % many), 'remoteEval'))
        self.assertEqual(run('function f() { remoteEval(2048, Hello, 1, 2); }'), [])

    def test_dot_op_and_class_forms(self):            # [R, DotOp and ParserForms 7, 1.003r and 1.000]
        lines = self.run_lint('function dot_op_probe(%this, %a) { return %a; }\nfunction f(%o) { %o.probe(1); %o.none(2); }\nsay hello;')
        self.assertTrue(has(lines, 'no dot_op_none') and not has(lines, 'dot_op_probe') and has(lines, "class 'say'"), lines)
        self.assertEqual(len(lines), 2, lines)

    def test_skip_file_exits_0(self):                 # a file wrong on purpose is no failed exit
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 's.cs')
            with open(p, 'w') as f: f.write('// cs_lint: skip-file\necho("a", );\n')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cs_lint.main(['--quiet', '--no-defaults', p]), 0)

    def test_builtins_known(self):
        self.assertEqual(self.run_lint('function f() { echo(floor(sqrt(4))); eval("echo(1);"); exec("x.cs"); }'), [])

    def test_callbacks(self):
        lines = self.run_lint('function vehicle::onKilled(%a) { }\nfunction x::vehicle:onAttacked(%a, %b) { }\nfunction vehicle::onDestroyed(%a, %b) { }')
        self.assertTrue(has(lines, "no vehicle event called 'onKilled'") and has(lines, "stray ':'"), lines)
        self.assertEqual(len(lines), 2, lines)

    def test_getteam_of_a_comparison(self):          # stock CC3.cs:243
        lines = self.run_lint('function vehicle::onMessage(%this, %m) { if (getTeam(%this == *IDSTR_TEAM_RED)) echo(1); '
                              'if (getTeam(%this) == *IDSTR_TEAM_RED) echo(2); }')
        self.assertTrue(has(lines, "argument is a comparison ('==')"), lines)
        self.assertEqual(len(lines), 1, lines)

    def test_orders(self):
        lines = self.run_lint('function f(%v) { order(%v, HoldPosision, true); order(%v, Speed, slow); order(%v, HoldFire, 1);'
                              ' order(%v, Formation); order(%v, Guard, "MissionGroup/a"); order(%v, HoldFire, on); }')
        for t in ("'HoldPosision' is not one", "'slow' is not low/medium/high", 'even 1, means off'):
            self.assertTrue(has(lines, t), (t, lines))
        self.assertEqual(len(lines), 3, lines)      # a bare Formation is stock (missionStdLib.cs onJoinOnMe()) and not judged
        self.assertTrue(all(re.search(r'\[(S|C|R|E)\b', l) for l in lines), lines)   # each says what it rests on

    def test_guard_new_marker(self):                 # a game run [R, 1.003r]
        w = "Guard order on the nav marker made at line"
        lines = self.run_lint('function f(%ai) {\n %m = newObject("G", ESNavMarker);\n setPosition(%m, 0, -311, 100);\n'
                              ' order(%ai, Guard, %m);\n}\nfunction g(%ai) {\n newObject(H, ESNavMarker);\n order(%ai, Guard, H);\n}')
        self.assertEqual(sum(w in l for l in lines), 2, lines)
        self.assertTrue(has(lines, 'line 2 in this same function'), lines)
        quiet = self.run_lint('function f(%ai) {\n %m = newObject("G", ESNavMarker);\n'
                              ' schedule("order(" @ %ai @ ", Guard, " @ %m @ ");", 1);\n}\n'
                              'function g(%ai, %m) {\n order(%ai, Guard, %m);\n}\n'
                              'function h(%ai) {\n %v = newObject("V", Herc, 33);\n order(%ai, Guard, %v);\n}')
        self.assertFalse(has(quiet, w), quiet)

    def test_handler_timing(self):                   # game runs [R, 1.004, 1.000, 1.003r]
        lines = self.run_lint('function MyNew::vehicle::onDestroyed(%v, %d) { }\n'
                              'function f(%v) {\n renameObject(%v, MyNew);\n}\n'
                              'function g() {\n function Late::vehicle::onDestroyed(%v, %d) { }\n}\n'
                              'function h() {\n eval("function Ev::vehicle::onAdd(%v) { }");\n}')
        self.assertTrue(has(lines, 'renameObject(..., MyNew) does not give'), lines)
        self.assertTrue(has(lines, "'Late::vehicle::onDestroyed' is defined inside a function"), lines)
        self.assertTrue(has(lines, "'Ev::vehicle::onAdd' is defined by the text passed to eval()"), lines)
        quiet = self.run_lint('function A::vehicle::onDestroyed(%v, %d) { }\nfunction f(%v) {\n renameObject(%v, B);\n}\n'
                              'function vehicle::onAdd(%v) { }\n'
                              'function A::vehicle::onAdd(%v) { }\nfunction m() {\n %v = newObject("a", Herc, 33);\n renameObject(%v, "A");\n}')
        self.assertFalse(has(quiet, 'does not give') or has(quiet, 'fixes a vehicle'), quiet)

    def test_script_trigger_handler(self):           # a game run [R, 1.004 and 1.000]
        w = 'the engine calls only the plain trigger:: handlers'
        lines = self.run_lint('function Pad::trigger::onEnter(%t, %o) { }\n'
                              'function m() {\n %t = newObject("Pad", SimTrigger);\n}')
        self.assertTrue(has(lines, 'newObject(Pad, SimTrigger): ' + w), lines)
        quiet = self.run_lint('function trigger::onEnter(%t, %o) { }\nfunction Pad::trigger::onEnter(%t, %o) { }\n'
                              'function m() {\n %t = newObject("Other", SimTrigger);\n %v = newObject("Pad", Herc, 33);\n}')
        self.assertFalse(has(quiet, w), quiet)

    def test_vehicle_id_the_script_defines(self):
        # a Herc id not in stock data ends the server, unless the script defines it first (newHerc and its file) [R, retail 1.000]
        lines = self.run_lint('function f() {\n %v = newObject("a", Herc, 46);\n}')
        self.assertTrue(has(lines, 'this id is not a Herc in the stock datVehicle.cs'), lines)
        quiet = self.run_lint('function f() {\n newHerc(46, "H");\n exec("myHerc.cs");\n %v = newObject("a", Herc, 46);\n}')
        self.assertFalse(has(quiet, 'this id is not a'), quiet)

    def test_remoteeval_text_over_255(self):
        lines = self.run_lint('function f() {\n remoteEval(2048, sendScript, "%s");\n}' % ('x' * 300))
        self.assertTrue(has(lines, 'an argument over 255 characters is cut'), lines)
        quiet = self.run_lint('function f() {\n remoteEval(2048, sendScript, "%s");\n}' % ('x' * 255))
        self.assertFalse(has(quiet, 'over 255'), quiet)

    def test_library_callback_replaced_and_scoreboard_column(self):
        dm = 'exec("DMstdLib.cs");\nfunction vehicle::onDestroyed(%d, %k)\n{\n   say(0, 1, "boom");\n}\n'
        self.assertTrue(has(self.run_lint(dm), 'replaces the one in DMstdLib.cs'), self.run_lint(dm))
        kept = 'exec("DMstdLib.cs");\nfunction vehicle::onDestroyedLog(%d, %k) { }\nfunction vehicle::onDestroyed(%d, %k)\n{\n   vehicle::onDestroyedLog(%d, %k);\n   say(0, 1, "boom");\n}\n'
        self.assertFalse(has(self.run_lint(kept), 'replaces the one in DMstdLib.cs'), self.run_lint(kept))
        col = 'function initScoreBoard()\n{\n   $ScoreBoard::PlayerColumnFunction5 = "getNoSuch";\n}\n'
        self.assertTrue(has(self.run_lint(col), "scoreboard column function 'getNoSuch'"), self.run_lint(col))
        ok = 'function getMine(%p) { return 1; }\nfunction initScoreBoard()\n{\n   $ScoreBoard::PlayerColumnFunction5 = "getMine";\n}\n'
        self.assertFalse(has(self.run_lint(ok), 'scoreboard column function'), self.run_lint(ok))

    def test_team_tags(self):
        lines = self.run_lint('function f(%v) { if (getTeam(%v) == IDSTR_TEAM_RED) setTeam(%v, IDSTR_TEAM_BLUE);'
                              ' say(*IDSTR_TEAM_RED, 1, "x"); }')
        self.assertEqual(sum('IDSTR_TEAM' in l for l in lines), 3, lines)
        self.assertEqual(self.run_lint('function f(%v) { if (getTeam(%v) == *IDSTR_TEAM_RED) setTeam(%v, *IDSTR_TEAM_BLUE);'
                                       ' say(IDSTR_TEAM_RED, 1, "x"); }'), [])

    def test_code_text(self):
        lines = self.run_lint('function f(%v) { schedule("say(0, 1, %v);", 5); eval("%v = 1;"); schedule("say(0 1);", 2);'
                              ' schedule("say(0, 1, " @ %v @ ");", 5); schedule("killChanel(1);", 1); }')
        self.assertTrue(has(lines, 'named inside the scheduled text'), lines)   # it is empty when the text runs [R, 1.003r]
        self.assertTrue(has(lines, 'does not parse') and has(lines, "call to 'killChanel'"), lines)

    def test_a_real_error_is_not_the_old_console_form(self):
        # a stray word on its own line used to be taken for the ted.vol command form, and the syntax error was not printed
        lines = self.run_lint('function f(%a)\n{\n if (%a)\n {\n else\n {\n say(0, 1, "x");\n }\n}')
        self.assertTrue(has(lines, 'E syntax error') and not has(lines, 'older console command form'), lines)
        self.assertTrue(has(self.run_lint('set X y\nalias a "b"\n'), 'older console command form'))

    def test_control_characters_at_the_end(self):
        self.assertFalse(has(self.run_lint('function f() { say(0, 1, "x"); }\r\n\x1a'), 'E syntax error'))

    def test_never_set_local(self):
        lines = self.run_lint('function talk(%text, %wave) { say(0, 6, %text, %wav); }')
        self.assertTrue(has(lines, '%wav is read'), lines)
        self.assertEqual(self.run_lint('function g(%a) { %b = %a; %c[%a] = 1; %d++; return %b @ %c[1] @ %d; }'), [])
        self.assertEqual(self.run_lint('function g(%s) { eval(%s @ " %err = true;"); return %err; }'), [])

    def test_shadow_and_duplicate(self):
        lines = self.run_lint('function say(%a) { }\nfunction a() { }\nfunction A() { }')
        self.assertTrue(has(lines, "'say' has the same name as an engine command") and has(lines, "'A' is defined again"), lines)

    def test_bind_words(self):
        # the exe's keyword tables [E]; all 845 stock bindAction/bindCommand calls pass
        self.assertTrue(has(self.run_lint('bindAction(keyboard, make, "numpad*", b, TO, IDACTION_TURBO);'), 'stands where a modifier goes'))
        self.assertTrue(has(self.run_lint('bindAction(keybord, make, a, TO, IDACTION_FIRE);'), "the device 'keybord'"))
        self.assertTrue(has(self.run_lint('bindAction(keyboard, make, a, TO, IDACTION_FIRE, Scale);'), 'Scale needs a number'))
        for ok in ('bindAction(keyboard0, make, "up", TO, IDACTION_SPEED, "+1.0");',
                   'bindAction(mouse0, xaxis0, TO, IDACTION_LOOK_X, Flip, Scale, 0.5);',
                   'bindAction(joystick, yaxis, TO, IDACTION_PITCH, deadzone, 0.1, center, square);',
                   'bindAction(joystick, make, dpov, TO, IDACTION_SHIELD_FOCUS_ADJ, -0.2);',
                   'bindCommand(keyboard0, make, alt, "1", TO, "say(0, 1);");',
                   'bindAction(keyboard, make, %mod, %key, TO, IDACTION_FIRE);'):
            self.assertFalse(has(self.run_lint(ok), 'drops this binding'), ok)

    def test_call_spans(self):
        # the corpus index takes a call's argument text from these offsets (1,309 rows disagreed when it searched the line)
        t = 'function f() { say(0, 5, say(1, 2, "x")); schedule("say(\\"All\\", 2, \\"a, b\\");", 3); }'
        calls = cs_lint.analyse(t)['calls']
        got = [(c['name'], t[c['span'][0]:c['span'][1]] if c.get('span') else c.get('argtext')) for c in calls]
        self.assertIn(('say', '1, 2, "x"'), got)
        self.assertIn(('say', '0, 5, say(1, 2, "x")'), got)
        self.assertIn(('say', '"All", 2, "a, b"'), got)

    def test_duplicate_only_at_top(self):
        # stock show.cs defines Game::EndFrame inside three functions: each takes effect only when its function runs
        lines = self.run_lint('function show() { function Game::EndFrame() { } }\nfunction showFPS() { function Game::EndFrame() { echo(1); } }')
        self.assertFalse(has(lines, 'defined again'), lines)
        lines = self.run_lint('if ($x) { function b() { } } else { function b() { echo(1); } }\nfunction c() { }\nfunction c() { }')
        self.assertFalse(has(lines, "'b' is defined again"), lines)
        self.assertTrue(has(lines, "'c' is defined again"), lines)

    def test_if_assignment(self):
        self.assertTrue(has(self.run_lint('function f(%a) { if (%a = 1) return; }'), "assignment '='"))

    def test_file_scope_locals_only_in_strict(self):
        text = '%n = 0; $a[%n++] = 1;'
        self.assertEqual(self.run_lint(text), [])
        self.assertTrue(has(self.run_lint(text, '--strict'), 'file-scope % variable(s) %n'))

    def test_tags(self):
        with tempfile.TemporaryDirectory() as d:
            t = os.path.join(d, 'tags.txt')
            with open(t, 'w') as f: f.write('IDSTR_KNOWN\n')
            lines = lint('IDSTR_MINE = 1, "x";\nfunction f() { echo(*IDSTR_KNOWN, *IDSTR_MINE, *IDSTR_NOPE); }', '--no-defaults', '--tags', t)
        self.assertEqual(len(lines), 1, lines); self.assertTrue(has(lines, 'IDSTR_NOPE'))

    def test_exec_sibling_is_a_library(self):
        with tempfile.TemporaryDirectory() as d:
            for n, t in (('cmds.txt', 'echo\n'), ('MyLib.cs', 'function helper(%a) { return %a; }\n'),
                         ('map.cs', 'exec("mylib.cs");\nfunction f() { helper(1); other(); }\n')):
                with open(os.path.join(d, n), 'w') as f: f.write(t)
            p = os.path.join(d, 'map.cs')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                cs_lint.main(['--no-defaults', '--commands', os.path.join(d, 'cmds.txt'), '--quiet', p])
        self.assertTrue("'other'" in out.getvalue() and "'helper'" not in out.getvalue(), out.getvalue())


class ExecTree(unittest.TestCase):
    """A game-type library's function counts only when the map's exec() tree loads that library (stock loadMission
    loads stdlib.cs and missionStdLib.cs for every map; multiplayerStdLib.cs, DMstdLib.cs, CTFstdLib.cs only by exec) [S].
    A scoreboard column's function is a call too: the board calls it [S]. The rule follows the map's exec() tree."""
    MSG = "exec() tree does not load"

    def test_library_reached(self):
        self.assertFalse(has(lint('exec("multiplayerStdLib.cs"); exec("DMstdLib.cs");\nfunction a() { echo(getTeamScore(4)); }'), self.MSG))

    def test_library_not_reached(self):
        self.assertTrue(has(lint('exec("multiplayerStdLib.cs");\nfunction a() { echo(getTeamScore(4)); }'), self.MSG))

    def test_column_function_not_reached(self):
        """The NASHERC race maps: only multiplayerStdLib.cs, and getTeamScore named for the team table [C]."""
        self.assertTrue(has(lint('exec("multiplayerStdLib.cs");\nfunction initScoreBoard() {\n'
                                 '$ScoreBoard::TeamColumnFunction1 = "getTeamScore"; serverInitScoreBoard(); }'), self.MSG))

    def test_own_definition_wins(self):
        self.assertFalse(has(lint('exec("multiplayerStdLib.cs");\nfunction getTeamScore(%t) { return 0; }\n'
                                  'function a() { echo(getTeamScore(4)); }'), self.MSG))

    def test_not_a_map(self):
        """A file that execs none of the three multiplayer libraries is not judged (stock editor.cs, a community library
        that execs a helper): it runs when a map's libraries are loaded already."""
        self.assertFalse(has(lint('exec("editorConfig.cs");\nfunction a() { echo(getTeamScore(4)); }'), self.MSG))

    def test_exec_of_a_file_not_at_hand(self):
        """The map execs a library that is not in its folder: that library may load DMstdLib.cs, so nothing is said."""
        self.assertFalse(has(lint('exec("multiplayerStdLib.cs"); exec("someRaceStdLib.cs");\nfunction a() { echo(getTeamScore(4)); }'), self.MSG))

    def test_commented_exec_does_not_count(self):
        self.assertTrue(has(lint('exec("multiplayerStdLib.cs");\n// exec("DMstdLib.cs");\nfunction a() { echo(getTeamScore(4)); }'), self.MSG))

    def test_library_file_alone(self):
        """A file that execs nothing is a library: whoever execs it decides what is loaded."""
        self.assertFalse(has(lint('function a() { echo(getTeamScore(4)); }'), self.MSG))


class RulesAndOptions(unittest.TestCase):
    """Every finding carries its rule's name; a rule can be switched off; the dropped-% rule."""
    SRC = 'function f(%count, %a)\n{\n   if(count != -1) echo(%a);\n   %n = "pre" @ a;\n   if (%n == true) echo(%b);\n}\n'

    def test_bare_local(self):
        lines = lint(self.SRC)
        self.assertTrue(has(lines, "'count' beside '!=' is a bare word") and has(lines, '[bare-local]'), lines)
        self.assertFalse(has(lines, "'a' beside") or has(lines, "'true' beside"), lines)      # joined with @: a name being built; no %true

    def test_every_finding_names_a_rule(self):
        lines = [l for l in lint(self.SRC) if l.startswith(('W ', 'E '))]
        self.assertTrue(lines and all(re.search(r' \[[a-z0-9-]+\]$', l) for l in lines), lines)
        self.assertFalse(has(lines, '[other]') or has(lines, '@'), lines)

    def test_disable_and_only(self):
        self.assertFalse(has(lint(self.SRC, '--disable', 'bare-local,unset-local'), 'beside'))
        only = lint(self.SRC, '--only', 'unset-local')
        self.assertTrue(has(only, '[unset-local]') and not has(only, '[bare-local]'), only)
        self.assertTrue(has(lint('function f() { echo(1) }', '--only', 'unset-local'), 'E syntax error'))   # a syntax error always shows

    def test_unknown_rule_is_refused(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err): code = cs_lint.main(['--disable', 'unset-locl', 'x.cs'])
        self.assertEqual(code, 2); self.assertIn("did you mean 'unset-local'", err.getvalue())

    def test_every_rule_is_one_function(self):                # version 1.1: one @rule line and one function for each rule
        src = cs_lint.read(cs_lint.__file__)
        named = re.findall(r"^@rule\('([a-z0-9-]+)', '([EWN])'", src, re.M)
        self.assertEqual([n for n, _ in named], list(cs_lint.RULES))          # in the order --rules prints them
        self.assertEqual([sev for _, sev in named], [cs_lint.RULES[n][0] for n, _ in named])
        self.assertEqual(list(cs_lint.CHECKS), list(cs_lint.RULES)); self.assertEqual(len(set(cs_lint.CHECKS.values())), len(cs_lint.RULES))
        self.assertFalse(re.findall(r'["\']@[a-z0-9-]+: ', src))               # no rule name typed into a finding's text
        self.assertTrue(set(cs_lint.PARSE_RULES) <= set(cs_lint.RULES) and cs_lint.STRICT_RULES <= set(cs_lint.RULES))
        self.assertEqual(cs_lint.STRICT_RULES, {'mission-log', 'callback-harmless', 'group-position', 'extra-args', 'file-locals'})

    def test_analyse_reports_the_rules_that_need_only_the_text(self):
        warn = cs_lint.analyse(self.SRC + 'function g() { setPilotId(%v, 3); order(%v, Gaurd, 1); }\n')['warn']
        self.assertEqual(sorted({m.rule for _, m in warn}), ['bare-local', 'order-keyword', 'pilot-id', 'unset-local'])
        self.assertTrue(all(m.rule in cs_lint.PARSE_RULES for _, m in warn)); self.assertEqual([l for l, _ in warn], sorted(l for l, _ in warn))

    def test_a_rule_can_be_added(self):                       # the manual's "Adding or changing a rule", with its helpers
        @cs_lint.rule('long-hud-timer', 'W', "setHudTimer with more than an hour")
        def long_hud_timer(s):
            for c in cs_lint.calls_to(s.calls, 'setHudTimer'):
                secs = cs_lint.arg_number(c, 0)
                if isinstance(secs, int) and secs > 3600:
                    yield c['line'], "setHudTimer(%d ...): more than an hour (%s)" % (secs, cs_lint.arg_word(c, 1))
            for line, m in cs_lint.find(s.masked, r'\bquit\s*\('):
                yield line, "quit() in a script"
        try:
            lines = lint('function f() {\n   setHudTimer(7200, "x", 1);\n   setHudTimer(60, "y", 1);\n   echo("quit()");\n   quit();\n}\n', '--no-defaults')
            self.assertEqual(lines, ['W setHudTimer(7200 ...): more than an hour (x) [long-hud-timer]', 'W quit() in a script [long-hud-timer]'])
            self.assertFalse(lint('function f() { setHudTimer(7200, "x", 1); }\n', '--no-defaults', '--disable', 'long-hud-timer'))
            with self.assertRaises(ValueError): cs_lint.rule('long-hud-timer', 'W', "twice")(long_hud_timer)
        finally:
            del cs_lint.RULES['long-hud-timer'], cs_lint.CHECKS['long-hud-timer']

    def test_a_rule_that_fails_is_named(self):                # a slip in an added rule stops that rule, not the checker
        @cs_lint.rule('broken-rule', 'W', "a rule with a slip in it")
        def broken_rule(s):
            yield s.calls[99]['line'], "never"
        try:
            err = io.StringIO()
            with contextlib.redirect_stderr(err): lines = lint('function f() { sayy(1); }\n')
            self.assertIn("the rule 'broken-rule' stopped at line", err.getvalue()); self.assertIn('IndexError', err.getvalue())
            self.assertTrue(has(lines, '[unknown-call]'), lines)
        finally:
            del cs_lint.RULES['broken-rule'], cs_lint.CHECKS['broken-rule']

    def test_scoreboard_commands_may_be_redefined(self):      # stock WAR_Martian_Standoff.cs defines getKills and getTeamKills
        cmds = CMDS
        lines = lint('function getKills(%p) { return %p.kills; }\nfunction getDistance(%a, %b) { return 0; }\n', '--no-defaults', '--commands', cmds)
        self.assertTrue(has(lines, "'getDistance' has the same name as an engine command") and not has(lines, "'getKills'"), lines)

    def test_manual_lists_every_rule(self):                   # docs/CS_LINT.md, given out as the checker's README
        with open(MANUAL, encoding='utf-8') as f: doc = f.read()
        for n, (sev, what) in cs_lint.RULES.items(): self.assertIn('| `%s` | %s | %s |' % (n, sev, what), doc)
        self.assertIn('Version %s.' % cs_lint.VERSION, doc)

    def test_demo_script(self):                               # the script the manual tells a new user to try
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = cs_lint.main([os.path.join(HERE, 'cs_lint_demo.cs')])
        self.assertEqual(code, 1)
        self.assertEqual(sorted(re.findall(r' \[([a-z0-9-]+)\]$', out.getvalue(), re.M)),
                         sorted(['vehicle-unplaced', 'vehicles-kept', 'team-tag', 'order-bool', 'script-text', 'unknown-event',
                                 'assign-in-if', 'unset-local', 'bare-local', 'schedule-local', 'unknown-call', 'syntax']))
        self.assertIn('1 file(s) checked, 1 with findings: 1 syntax error(s), 11 warning(s)', out.getvalue())

    def test_vehicle_made_to_be_stored_is_not_unplaced(self):  # a false alarm on a script that only stores a vehicle
        probe = 'function my_probe()\n{\n   %v = newObject("Probe", Herc, 20);\n   storeObject(%v, "probe.veh");\n   deleteObject(%v);\n}\n'
        self.assertFalse(has(lint(probe, '--no-defaults'), '[vehicle-unplaced]'))
        self.assertTrue(has(lint(probe.replace('   deleteObject(%v);\n', ''), '--no-defaults'), '[vehicle-unplaced]'))

    def test_team_name_in_script_text(self):                  # "Blue Team" has a space: f(Blue Team); is a syntax error
        def t(set_, piece): return lint('function a(%%v)\n{\n   %s\n   schedule("b(" @ %s @ ");", 5);\n}\nfunction b(%%x) {}\n' % (set_, piece), '--no-defaults')
        for set_, piece in (('%team = getTeam(%v);', '%team'), ('%team = *IDSTR_TEAM_RED;', '%team'), ('', 'getTeam(%v)'), ('', '*IDSTR_TEAM_BLUE')):
            self.assertTrue(has(t(set_, piece), '[team-in-text]'), (set_, piece))
        for set_, piece in (('%team = getTeam(%v);', '"\\"" @ %team @ "\\""'), ('%team = getTeam(%v); %team = "red";', '%team'), ('%team = getTeam(%v) == 1;', '%team'),
                            ('// %team = getTeam(%v);', '%team'), ('%team = getTeam(%v);', '%v')):
            self.assertFalse(has(t(set_, piece), '[team-in-text]'), (set_, piece))

    def test_command_with_nothing_behind_it(self):
        self.assertTrue(has(lint('nightVision(true);\n'), '[no-effect]'))
        self.assertFalse(has(lint('function playVoice(%x) { echo(%x); }\nplayVoice(1);\n'), '[no-effect]'))      # the script's own

    def test_player_number_against_2048(self):                # the January 1999 build's scripts; stock 1.004 has 0 there
        def t(body): return has(lint('function f(%v, %p)\n{\n' + body + '\n}\n', '--no-defaults'), '[player-2048]')
        get = 'playerManager::vehicleIdToPlayerNum(%v)'
        for body in ('%q = ' + get + ';\nif(%q == 2048)\n   return;',                      # multiplayerStdLib.cs antiTeamKill()
                     'if (' + get + ' == 2048)\n   { return; }',                           # CTFstdLib.cs checkFlagStolen()
                     'if(2048 != PlayerManager::VehicleIdToPlayerNum( %v )) return;',
                     '%q = ' + get + '; if(%v != "" && %q != 2048) { say(%q, 0, "x"); }',
                     '%p = ' + get + '; if(%p == "2048") return;',                         # the parameter's own value is gone
                     '%q = 1; %q = ' + get + '; if(%v) { if(%q == 2048) return; }'):
            self.assertTrue(t(body), body)
        for body in ('%q = ' + get + ';\nif((%q > 2048)&&(%q.Disabled < 1)) return;',       # SS_Mega_Arena.cs: true for a player only
                     '%q = ' + get + ';\nif(%q == 0)\n   return;  // 2048 is the server',   # stock 1.004
                     'if(%p == 2048) return;\n%q = ' + get + ';',                            # another value
                     '%q = 2048; if(%v) %q = ' + get + '; if(%q == 2048) return;',           # may still be the 2048 given
                     '%q = ' + get + '; if(%q == 0) %q = 2048; if(%q == 2048) return;',
                     'if(%v) %q = ' + get + '; else %q = 2048; if(%q == 2048) return;',
                     '%q = ' + get + '; if(%q.owner == 2048) return;',
                     '%q = ' + get + ' + 2048; if(%q == 2048) return;',
                     '%q = getOwner(' + get + '); if(%q == 2048) return;',
                     '%q = ' + get + '; remoteEval(2048, Admin, %q);'):                      # PlayerAdmin.cs names both
            self.assertFalse(t(body), body)

    def test_pilot_set_on_a_timer(self):
        def t(text): return has(lint(text, '--no-defaults'), '[pilot-timer]')
        # Ghost's QSS_libSequence_Haunts.cs, shortened: the same vehicle at every pass
        haunt = ('function Q::fire(){\n $Sim::veh.lastFire = $Sim::veh.lastFire - 1;\n if($Sim::veh.lastFire <= 0){\n  setPilotID( $Sim::sandal3, 35 );\n'
                 '  schedule( "Q::fire();", 5);\n  return; }\n setPilotID( $Sim::sandal3, 30 );\n schedule( "Q::fire();", 1); }\n')
        self.assertEqual(sum('[pilot-timer]' in l for l in lint(haunt, '--no-defaults')), 2)
        for text in ('function f(%v) { setPilotId(%v, 28); order(%v, attack, $e); schedule("f(" @ %v @ ");", 5); }',
                     'function f(%v, %n) { if(%n > 0) { setPilotId(%v, 28); schedule(strcat("f(", %v, ",", %n - 1, ");"), 5); } }',
                     'function f(%v) { setPilotId(%v, 28); if(isObject(%v)) schedule("f(\\"" @ %v @ "\\");", 5); }',
                     'function f() { for(%v = getNextObject($g, 0); %v != 0; %v = getNextObject($g, %v)) { setPilotId(%v, 28); } schedule("f();", 5); }',
                     'function f() { setPilotId(8290, 28); schedule("f();", 5); }'):
            self.assertTrue(t(text), text)
        for text in (
                # a wave: each pass makes the vehicle it gives the pilot (DED_Covert_Strike.cs, C&D Microgravity.cs, WAR_City_on_the_Edge.cs)
                'function drop(%n, %r) { if(%n > 0) { %n--; %h = newObject("extraHerc", $vehType, $vehId); if(%r == "big") { setPilotId(%h, 28); }\n'
                ' else { setPilotId(%h, 29); } schedule("drop(" @ %n @ ", " @ %r @ ");", 5); } }',
                'function act(){\n %veh = loadobject( "glitch", "cybrid"@$c@".gse" ); setpilotid(%veh, 29); $c++;\n if($c != 10){ schedule("act();", 0.1); } }',
                'function guards() { %p = pickPlayer (); if (%p > 1000) { %h = cloneVehicle(%p); SetPilotId( %h, 29); $redHerc1 = %h; }\n'
                ' else { schedule ("guards();", 40); } }',
                # made by a function: MI_SandD_StdLib.cs; a $global that a function of the script sets anew
                'function g(%left) { %h = UnitList::Generator($p); setPilotId(%h, 28); schedule("g(" @ %left - 1 @ ");", 9); }',
                'function boss() { $b = newObject("b", Herc, 20); }\nfunction g() { boss(); setPilotId($b, 28); schedule("g();", 60); }',
                'function g() { spawnBoss(); setPilotId($b, 28); schedule("g();", 60); }',
                'function g() { $b = $next; setPilotId($b, 28); schedule("g();", 60); }',
                # a respawn that is not on a timer of its own, and one that schedules another function
                'function vehicle::onDestroyed(%v, %w) { %h = cloneVehicle(%v); setPilotId(%h, 28); schedule("reDrop(" @ %h @ ");", 5); }',
                'function f(%v) { setPilotId(%v, 28); schedule("g(" @ %v @ ");", 5); }',
                # another vehicle at every pass
                'function f(%i) { setPilotId(%i, 28); if(%i < 8300) schedule("f(" @ %i + 1 @ ");", 1); }',
                'function f() { setPilotId($h[$n], 28); $n++; schedule("f();", 1); }',
                # once: under a condition, or in a branch that closes itself
                'function f(%v) { if(getDistance(%v, $nav) < 200 && !%v.angry) { %v.angry = true; setPilotId(%v, 30); } schedule("f(" @ %v @ ");", 5); }',
                'function f() { if($stage == 1) { $stage = 2; setPilotId($b, 31); schedule("f();", 30); } }',
                # Mirror_Dance.cs: a group, and only a vehicle takes a pilot
                'function loopidy()\n{\n    setPilotId("MissionGroup/RedHercs",52);\n    schedule( "loopidy();" , 15 );\n}'):
            self.assertFalse(t(text), text)

    def test_timer_with_no_wait(self):
        def t(text): return has(lint(text, '--no-defaults'), '[timer-zero]')
        for text in ('function f(%a) { echo(%a); schedule("f(1);", 0); }', 'function f() { if($on) schedule("f();", -1); }',
                     'function f(%v) { schedule("f(" @ %v @ ");", 0.0); }'):
            self.assertTrue(t(text), text)
        for text in ('function f() { schedule("f();", 0.1); }', 'function f() { schedule("g();", 0); }',        # stock missionStdLib.cs
                     'function f() { schedule("f();", $wait); }',
                     'function f(%n) { if(%n > 0) schedule("f(" @ %n - 1 @ ");", 0); }'):                       # a countdown
            self.assertFalse(t(text), text)

    def test_text_past_its_space(self):
        def t(text): return has(lint(text, '--no-defaults'), '[text-too-long]')
        for text, bad in (('schedule("%s", 1);' % ('echo(1);' * 96), True), ('schedule("%s", 1);' % ('echo(1);' * 95), False),
                          ('echo("%s", $a, "%s");' % ('a' * 300, 'b' * 201), True), ('echo("%s");' % ('a' * 500), False),
                          ('dbecho(3, "%s");' % ('a' * 501), True), ('say(0, 1, "%s");' % ('a' * 501), False)):
            self.assertEqual(t('function f() { ' + text + ' }'), bad, text[:30])

    def test_flag_that_is_unset(self):
        def t(text): return has(lint(text, '--no-defaults'), '[unset-flag]')
        self.assertTrue(t('function f() { if($Client::InMapView == false) disconnect(); }'))
        self.assertTrue(t('function f() { if($client::inmapview==False) disconnect(); }'))
        self.assertFalse(t('function f() { if(!$Client::InMapView) disconnect(); }'))
        self.assertFalse(t('function f() { if($Client::InMapView == true) return; }'))

    def test_master_addresses(self):
        def n(text): return sum('[master-address]' in l for l in lint(text, '--no-defaults'))
        self.assertEqual(n('$Inet::Master1 = "IP:a.org:29000";\n$Inet::Master2 = "b.org:29000";\n'), 1)       # a community copy of 2021
        self.assertEqual(n('$Inet::Master1 = "IP:a.org:29000";\n$Inet::Master2 = "";\n$Inet::Master3 = "IP:b.org:29000";\n'), 1)
        self.assertEqual(n('$Inet::Master1 = "IP:a.org:29000";\n$Inet::Master2 = "IP:b.org:29000";\n$Inet::Master3 = "";\n'), 0)

    def test_kick_from_onremove(self):
        def t(text): return has(lint(text, '--no-defaults'), '[kick-in-onremove]')
        self.assertTrue(t('function player::onRemove(%p) { kick(%p); }'))
        self.assertTrue(t('function player::onRemove(%p) { if(%p.bad) ban($other, 5); }'))
        self.assertFalse(t('function player::onRemove(%p) { schedule("kick(" @ $other @ ");", 1); }'))
        self.assertFalse(t('function player::onAdd(%p) { kick(%p); }'))

    def test_trace_takes_nothing(self):                      # its output "TRACE: xSweep" had been read as a usage line
        self.assertFalse(has(lint('function f() { trace(); }'), 'arg-count'))

    def test_timer_that_loses_an_argument(self):
        def t(text): return has(lint(text, '--no-defaults'), '[timer-args]')
        # stock cb3.cs and cd3.cs
        dist = ('function distCheck(%id1, %id2, %maxDist, %callBack, %time, %dir, %params)\n{\n    %dist = getDistance(%id1,%id2);\n    if(%dir == close) %op = "<";\n'
                '    if(compare(%dist,%maxDist,%op)) schedule(%callBack @ "("@%params@");",1.0);\n    else\n'
                '         schedule("distCheck(" @ %id1 @ "," @ %id2 @ "," @ %maxDist @ "," @ %callBack @ "," @ %time @ "," @ %dir @PARAMS ");", %time);\n}\n')
        self.assertTrue(has(lint(dist.replace('PARAMS', ''), '--no-defaults'), '6 of its 7 arguments: %params is left out'))
        self.assertFalse(t(dist.replace('PARAMS', ' ", \\"" @ %params @ "\\"" @')))
        for text in ('function f(%v) { if(getDistance(%v, $nav) < 100) echo("in"); schedule("f();", 5); }',
                     'function f(%v, %max) { if(getDistance(%v, $nav) < %max) echo("in"); schedule(strcat("f(", %v, ");"), 5); }',
                     'function f(%v, %n) { %n++; echo(%n); schedule("f(" @ %v @ ");", 5); }'):
            self.assertTrue(t(text), text)
        for text in (
                # an argument that may be missing, or marks the first call: DM_Burst_Arena.cs, HC3_CAGE.cs, Harvest_StdLib.cs
                'function AIwar(%period)\n{\n   if(%period)\n      $AIWar::Period = %period;\n   if($AIWar::Period)\n      schedule("AIWar();", $AIWar::Period);\n}',
                'function check(%arg)\n{\n   if(%arg == wait && $s != 1) { echo(%arg); }\n   schedule("check();", 25.0);\n}',
                'function g(%v, %what, %y) { if(!%y) order(%v, guard, %what); else order(%v, guard, %what, %y);\n'
                ' if(!%y) schedule("g(" @ %v @ ", " @ %what @ ");", 10); else schedule("g(" @ %v @ ", " @ %what @ ", " @ %y @ ");", 10); }',
                'function g(%v, %t) { if(%t == "") %t = 5; schedule("g(" @ %v @ ");", %t); }',
                'function g(%v, %by) { if(isObject(%by)) echo(%by); schedule("g(" @ %v @ ");", 5); }',
                # set before it is read (Desolation.cs), or never read (stock checkDistance()'s %time)
                'function b(%this) { %this = playerManager::playerNumToVehicleId($p); if(getdistance(%this, $c) > 150) return; schedule("b();", 15); }',
                'function c(%a, %b, %time) { echo(getDistance(%a, %b)); schedule("c( " @ %a @ ", " @ %b @ ");", 5 ); }',
                # used by code that runs once
                'function f(%m) { if(!$ready) { $ready = true; echo(%m); } schedule("f();", 5); }',
                # text that cannot be counted for sure: a value that may hold a list, a name from a value
                'function f(%a, %b) { echo(%a, %b); schedule("f(" @ %a @ %rest @ ");", 5); }',
                'function f(%a, %b) { echo(%a, %b); schedule(%fn @ "(" @ %a @ ");", 5); }',
                # another function
                'function f(%a, %b) { echo(%a, %b); schedule("g(" @ %a @ ");", 5); }'):
            self.assertFalse(t(text), text)

    def test_wildcard(self):
        with tempfile.TemporaryDirectory() as d:
            for n in ('a.cs', 'b.cs'):
                with open(os.path.join(d, n), 'w') as f: f.write('echo(1);\n')
            out = io.StringIO()
            with contextlib.redirect_stdout(out): cs_lint.main(['--no-defaults', os.path.join(d, '*.cs')])
        self.assertIn('2 file(s) checked, 0 with findings', out.getvalue())


@unittest.skipUnless(os.path.isdir(os.path.join(ROOT, 'game_scripts', 'retail')), 'stock scripts not present')
class Stock(unittest.TestCase):
    def test_retail_totals(self):
        """Every finding in the retail scripts was checked by hand; the totals should not drift."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cs_lint.main(['--no-defaults', '--commands', CMDS,
                          '--lib', os.path.join(ROOT, 'game_scripts', 'stock1004'),
                          '--mis-dir', os.path.join(ROOT, 'game_missions'), os.path.join(ROOT, 'game_scripts', 'retail')])
        lines = out.getvalue().splitlines()
        self.assertEqual(sum(': E ' in l for l in lines), 1, 'retail has exactly one real syntax error (cin_CE.cs:106)')
        self.assertEqual(sum(": W " in l for l in lines), 69)   # each read by hand
        self.assertTrue(lines[-1].startswith('130 file(s) checked, %d with findings' % N_RETAIL_WITH_FINDINGS), lines[-1])


class LibAddsToStock(unittest.TestCase):
    def test_lib_keeps_the_stock_libraries(self):
        """--lib with a community library adds to the stock libraries: DMstdLib's antiTeamKill() stays known
        (a --lib once put the community file in the stock libraries' place)."""
        with tempfile.TemporaryDirectory() as d:
            lib = os.path.join(d, 'SalvageLib.cs')
            with open(lib, 'w') as f: f.write('function Salv_dropCrate(%vehicle)\n{\n   echo(%vehicle);\n}\n')
            out = lint('exec("multiplayerStdLib.cs");\nexec("DMstdLib.cs");\nexec("SalvageLib.cs");\n\n'
                       'function onMissionStart()\n{\n   Salv_dropCrate(0);\n   antiTeamKill(0);\n}\n', '--lib', lib)
        self.assertFalse(has(out, "'Salv_dropCrate'"), out)
        self.assertFalse(has(out, "'antiTeamKill'"), out)


class ChainBody(unittest.TestCase):
    """A callback a map defines again that keeps none of the chain's earlier body (cs_lint chain_body_checks)."""
    LIB = {'missionStdLib.cs': 'function onMissionLoad()\n{\n   logStandardMissionStart();\n}\nfunction onMissionEnd()\n{\n'
                               '   logStandardMissionEnd();\n}\nfunction logStandardMissionStart() { }\nfunction logStandardMissionEnd() { }\n',
           'multiplayerStdLib.cs': 'function setRules() { }\n'}
    HEAD = 'exec("multiplayerStdLib.cs");\n'
    MSG = 'replaces the definition in missionStdLib.cs'

    def run_map(self, body, csv_only=False, opts=('--strict',)):
        with tempfile.TemporaryDirectory() as d:
            lib = os.path.join(d, 'lib'); os.mkdir(lib)
            for n, t in self.LIB.items():
                with open(os.path.join(lib, n), 'w', newline='\n') as f: f.write(t)
            if csv_only:                               # the public bundle: the stock libraries by name, with their calls
                tab = os.path.join(d, 'stock_functions.csv')
                out = io.StringIO()
                with contextlib.redirect_stdout(out): cs_lint.main(['--list-functions', lib])
                with open(tab, 'w', newline='\n') as f: f.write(out.getvalue())
                lib = tab
            return lint(self.HEAD + body, '--no-defaults', '--lib', lib, *opts, name='dm_t.cs')

    def test_dropped(self):
        lines = self.run_map('function onMissionEnd()\n{\n   $x = 1;\n}\n')
        self.assertTrue(has(lines, 'onMissionEnd() ' + self.MSG) and has(lines, 'logStandardMissionEnd()'), lines)

    def test_mission_log_only_with_strict(self):              # 23 of the 24 stock maps with their own onMissionLoad() leave the log call out
        body = 'function onMissionEnd()\n{\n   $x = 1;\n}\n'
        self.assertFalse(has(self.run_map(body, opts=()), self.MSG))
        self.assertTrue(has(self.run_map(body), '[mission-log]'))

    def test_other_calls_dropped_without_strict(self):
        keep = dict(self.LIB)
        self.LIB = dict(keep, **{'multiplayerStdLib.cs': 'function setRules() { }\nfunction player::onAdd(%p)\n{\n   setRules();\n}\n'})
        try: lines = self.run_map('function player::onAdd(%p)\n{\n   $x = 1;\n}\n', opts=())
        finally: self.LIB = keep
        self.assertTrue(has(lines, 'player::onAdd() replaces the definition in multiplayerStdLib.cs') and has(lines, '[callback-replaced]'), lines)

    def test_lib_file_is_on_the_chain(self):                  # --lib FILE: the map's callback is compared with that library's
        with tempfile.TemporaryDirectory() as d:
            lib = os.path.join(d, 'lib'); os.mkdir(lib); other = os.path.join(d, 'other'); os.mkdir(other)
            for n, t in self.LIB.items():
                with open(os.path.join(lib, n), 'w', newline='\n') as f: f.write(t)
            with open(os.path.join(other, 'myLib.cs'), 'w', newline='\n') as f:
                f.write('function my_setup() { }\nfunction onMissionEnd()\n{\n   my_setup();\n}\n')
            lines = lint(self.HEAD + 'exec("myLib.cs");\nfunction onMissionEnd()\n{\n   $x = 1;\n}\n', '--no-defaults',
                         '--lib', lib, '--lib', os.path.join(other, 'myLib.cs'), name='dm_t.cs')
        self.assertTrue(has(lines, 'onMissionEnd() replaces the definition in myLib.cs') and has(lines, 'my_setup()'), lines)

    def test_kept_directly_or_through_own_function(self):
        self.assertFalse(has(self.run_map('function onMissionEnd()\n{\n   logStandardMissionEnd();\n   $x = 1;\n}\n'), self.MSG))
        self.assertFalse(has(self.run_map('function my_end() { logStandardMissionEnd(); }\n'
                                          'function onMissionEnd()\n{\n   my_end();\n}\n'), self.MSG))

    def test_moved_to_another_function(self):                 # stock CTF_Stab_n_Grab.cs: initGlobalVars() in onMissionLoad()
        self.assertFalse(has(self.run_map('function onMissionLoad()\n{\n   logStandardMissionEnd();\n   logStandardMissionStart();\n}\n'
                                          'function onMissionEnd()\n{\n   $x = 1;\n}\n'), 'onMissionEnd() ' + self.MSG))

    def test_names_only_table(self):
        lines = self.run_map('function onMissionLoad()\n{\n   $x = 1;\n}\n', csv_only=True)
        self.assertTrue(has(lines, 'onMissionLoad() ' + self.MSG) and has(lines, 'logStandardMissionStart()'), lines)

    def test_not_a_map(self):                                 # a file that execs no multiplayer library is not judged
        self.HEAD, keep = '', self.HEAD
        try: self.assertFalse(has(self.run_map('function onMissionEnd()\n{\n   $x = 1;\n}\n'), self.MSG))
        finally: self.HEAD = keep


class OnDestroyedChain(unittest.TestCase):
    """[ondestroyed-steps] follows the map's chain as cs_read.py reads it: a vehicle::onDestroyed moved into a library the
    map execs after DMstdLib.cs replaces DMstdLib's there, and once passed with no warning. The finding is given at the
    library's line, whether the map, the library or both are checked."""
    STOCK = {'DMstdLib.cs': 'function vehicle::onDestroyed(%destroyed, %destroyer)\n{\n   vehicle::onDestroyedLog(%destroyed, %destroyer);\n}\n',
             'multiplayerStdLib.cs': 'function vehicle::onDestroyedLog(%d, %k) { }\n'}
    BARE = '// my library\nfunction vehicle::onDestroyed(%destroyed, %destroyer)\n{\n   say(0, 1, "boom");\n}\n'
    KEPT = '// my library\nfunction vehicle::onDestroyed(%destroyed, %destroyer)\n{\n   vehicle::onDestroyedLog(%destroyed, %destroyer);\n}\n'
    MAP = 'exec("multiplayerStdLib.cs");\nexec("DMstdLib.cs");\nexec("myDmLib.cs");\n'

    def lint_tree(self, files, check, extra=()):
        """files: {relative path: text}; check: the relative paths to check. -> the printed finding lines, paths made relative."""
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, 'stock'))
            for n, t in self.STOCK.items(): write_file(os.path.join(d, 'stock', n), t)
            for n, t in files.items():
                os.makedirs(os.path.dirname(os.path.join(d, n)), exist_ok=True); write_file(os.path.join(d, n), t)
            out = io.StringIO()
            args = ['--no-defaults', '--quiet', '--only', 'ondestroyed-steps', '--lib', os.path.join(d, 'stock')]
            args += [a.replace('{d}', d) for a in extra] + [os.path.join(d, c) for c in check]
            with contextlib.redirect_stdout(out): cs_lint.main(args)
            return [l.replace(d + os.sep, '').replace(os.sep, '/') for l in out.getvalue().splitlines()]

    def test_the_map_checked_gives_the_librarys_line(self):
        lines = self.lint_tree({'m/DM_T.cs': self.MAP, 'm/myDmLib.cs': self.BARE}, ['m/DM_T.cs'])
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith('m/myDmLib.cs:2: W this vehicle::onDestroyed, in effect on the chain of DM_T.cs'), lines)

    def test_the_library_checked_alone(self):
        lines = self.lint_tree({'m/DM_T.cs': self.MAP, 'm/myDmLib.cs': self.BARE}, ['m/myDmLib.cs'])
        self.assertEqual(len(lines), 1, lines); self.assertTrue(lines[0].startswith('m/myDmLib.cs:2: W'), lines)

    def test_both_checked_give_it_once(self):
        lines = self.lint_tree({'m/DM_T.cs': self.MAP, 'm/myDmLib.cs': self.BARE}, ['m/DM_T.cs', 'm/myDmLib.cs'])
        self.assertEqual(len(lines), 1, lines)

    def test_a_lib_file_on_the_chain(self):
        lines = self.lint_tree({'m/DM_T.cs': self.MAP, 'l/myDmLib.cs': self.BARE}, ['m/DM_T.cs'], ['--lib', '{d}/l/myDmLib.cs'])
        self.assertEqual(len(lines), 1, lines); self.assertTrue(lines[0].startswith('l/myDmLib.cs:2: W'), lines)

    def test_no_finding_when_kept_replaced_or_passed(self):
        self.assertEqual(self.lint_tree({'m/DM_T.cs': self.MAP, 'm/myDmLib.cs': self.KEPT}, ['m/DM_T.cs', 'm/myDmLib.cs']), [])
        before = 'exec("multiplayerStdLib.cs");\nexec("myDmLib.cs");\nexec("DMstdLib.cs");\n'   # DMstdLib's is the one in effect
        self.assertEqual(self.lint_tree({'m/DM_T.cs': before, 'm/myDmLib.cs': self.BARE}, ['m/DM_T.cs', 'm/myDmLib.cs']), [])
        ok = self.BARE.replace('function vehicle::onDestroyed(%destroyed, %destroyer)', 'function vehicle::onDestroyed(%destroyed, %destroyer)   // cs_lint: ok')
        self.assertEqual(self.lint_tree({'m/DM_T.cs': self.MAP, 'm/myDmLib.cs': ok}, ['m/DM_T.cs']), [])

    def test_the_map_itself_as_before(self):
        lines = self.lint_tree({'m/DM_T.cs': 'exec("DMstdLib.cs");\nfunction vehicle::onDestroyed(%d, %k)\n{\n   say(0, 1, "boom");\n}\n'}, ['m/DM_T.cs'])
        self.assertEqual(len(lines), 1, lines); self.assertTrue(lines[0].startswith('m/DM_T.cs:2: W this vehicle::onDestroyed replaces'), lines)


    def test_the_map_itself_with_dmstdlib_exec_d_indirectly(self):   # the map execs myDm.cs, which execs DMstdLib.cs
        own = 'exec("myDm.cs");\nfunction vehicle::onDestroyed(%d, %k)\n{\n   say(0, 1, "boom");\n}\n'
        lines = self.lint_tree({'m/DM_T.cs': own, 'm/myDm.cs': 'exec("multiplayerStdLib.cs");\nexec("DMstdLib.cs");\n'}, ['m/DM_T.cs'])
        self.assertEqual(len(lines), 1, lines); self.assertTrue(lines[0].startswith('m/DM_T.cs:2: W this vehicle::onDestroyed replaces'), lines)

    def test_a_replaced_definition_of_the_map_is_not_judged(self):   # only the definition in effect is
        dead = self.MAP.replace('exec("myDmLib.cs");\n', 'function vehicle::onDestroyed(%d, %k)\n{\n   say(0, 1, "boom");\n}\nexec("myDmLib.cs");\n')
        self.assertEqual(self.lint_tree({'m/DM_T.cs': dead, 'm/myDmLib.cs': self.KEPT}, ['m/DM_T.cs']), [])
        lines = self.lint_tree({'m/DM_T.cs': dead, 'm/myDmLib.cs': self.BARE}, ['m/DM_T.cs'])
        self.assertEqual(len(lines), 1, lines); self.assertTrue(lines[0].startswith('m/myDmLib.cs:2: W'), lines)


    def test_steps_in_a_helper_or_a_comment(self):            # the steps through the map's own function count; a commented one does not
        helper = ('exec("DMstdLib.cs");\nfunction vehicle::onDestroyed(%v, %w)\n{ my_dest(%v, %w); }\n'
                  'function my_dest(%d, %k)\n{\n   vehicle::onDestroyedLog(%d, %k);\n}\n')
        self.assertEqual(self.lint_tree({'m/DM_T.cs': helper}, ['m/DM_T.cs']), [])
        commented = 'exec("DMstdLib.cs");\nfunction vehicle::onDestroyed(%d, %k)\n{\n//   vehicle::onDestroyedLog(%d, %k);\n   $x = 1;\n}\n'
        lines = self.lint_tree({'m/DM_T.cs': commented}, ['m/DM_T.cs'])
        self.assertEqual(len(lines), 1, lines)

    def test_a_library_not_checked_is_counted_apart(self):      # the summary and the JSON do not count it as a script checked
        files = {'m/DM_T.cs': self.MAP, 'l/myDmLib.cs': self.BARE}
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, 'stock'))
            for n, t in list(self.STOCK.items()): write_file(os.path.join(d, 'stock', n), t)
            for n, t in files.items():
                os.makedirs(os.path.dirname(os.path.join(d, n)), exist_ok=True); write_file(os.path.join(d, n), t)
            args = ['--no-defaults', '--only', 'ondestroyed-steps', '--lib', os.path.join(d, 'stock'),
                    '--lib', os.path.join(d, 'l', 'myDmLib.cs'), os.path.join(d, 'm', 'DM_T.cs')]
            out = io.StringIO()
            with contextlib.redirect_stdout(out): cs_lint.main(args)
            self.assertIn("1 file(s) checked, 0 with findings: 0 syntax error(s), 1 warning(s); and 1 library file(s) on a "
                          "checked map's chain", out.getvalue())
            out = io.StringIO()
            with contextlib.redirect_stdout(out): cs_lint.main(['--json'] + args)
            rep = json.loads(out.getvalue())
            lib = rep[os.path.join(d, 'l', 'myDmLib.cs')]
            self.assertTrue(lib.get('library')); self.assertEqual(len(lib['messages']), 1)
            self.assertFalse(rep[os.path.join(d, 'm', 'DM_T.cs')].get('library'))


class MisTree(unittest.TestCase):
    """mis_tree.py: each object's position, rotation, script class, shape or interior file and a trigger's volume, so a
    pad's trigger can be matched to its pad from the .mis (once it printed paths and classes only)."""
    @staticmethod
    def obj(tag, data, version=0):
        size = 4 + len(data)
        return tag + struct.pack('<II', size, version) + data + (b'\0' if size & 1 else b'')

    def one_trigger(self, sphere):
        cls = b'RedHeal'
        data = (struct.pack('<II', 0, 0x300) + bytes(12) + bytes([len(cls)]) + cls + bytes([1, sphere])
                + struct.pack('<fI', 0.25, 0x280) + struct.pack('<i9f3f', 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 10.5, -20, 100)
                + struct.pack('<3f3f', -20, -20, -20, 20, 20, 30))
        group = struct.pack('<I', 1) + self.obj(b'trgr', data) + bytes([3]) + b'pad'
        d = tempfile.mkdtemp(); p = os.path.join(d, 't.mis')
        with open(p, 'wb') as f: f.write(self.obj(b'SIMG', group))
        return p

    def run_tree(self, *argv):
        import mis_tree
        out = io.StringIO()
        with contextlib.redirect_stdout(out): mis_tree.main(list(argv))
        return out.getvalue().splitlines()

    def test_a_trigger_record(self):
        import mis_tree
        p = self.one_trigger(1)
        self.assertEqual(self.run_tree(p)[1], 'MissionGroup/pad\tSimTrigger\tpos 10.5 -20 100; script class RedHeal; box -20 -20 -20 to 20 20 30; Is Sphere on')
        self.assertEqual(self.run_tree('--plain', p)[1], 'MissionGroup/pad\tSimTrigger')             # the old two columns
        self.assertEqual(mis_tree.tree(p), [('MissionGroup', 'SIMG'), ('MissionGroup/pad', 'trgr')])  # what cs_lint reads
        self.assertTrue(self.run_tree(self.one_trigger(0))[1].endswith('box -20 -20 -20 to 20 20 30'))      # no switch, no word of it

    def test_rare_class_twins_and_unread(self):                # OV_DullWR.mis: a magnet (class 133) hid the whole map, with no word
        import mis_tree
        kids = self.obj(struct.pack('<I', 133), bytes(8)) + self.obj(b'mark', bytes(8)) + self.obj(b'mark', bytes(8))
        d = tempfile.mkdtemp(); p = os.path.join(d, 't.mis')
        with open(p, 'wb') as f: f.write(self.obj(b'SIMG', struct.pack('<I', 3) + kids + b'\x03mag\x02wp\x02WP'))
        self.assertEqual(self.run_tree('--plain', p), ['MissionGroup\tSimGroup', 'MissionGroup/mag\tSimMagnet', 'MissionGroup/wp\tSimMarker', 'MissionGroup/WP\tSimMarker'])
        self.assertEqual(self.run_tree('--plain', '--twice', p), ['MissionGroup/wp\tSimMarker', 'MissionGroup/WP\tSimMarker'])
        with open(p, 'wb') as f: f.write(self.obj(b'SIMG', b'\x02\0\0\0junk'))
        err = io.StringIO()
        with contextlib.redirect_stderr(err): self.assertEqual(self.run_tree(p), [])
        self.assertIn('no object listed', err.getvalue())

    @unittest.skipUnless(os.path.isdir(os.path.join(ROOT, 'game_missions', 'retail')), 'stock missions not present')
    def test_a_stock_pad_and_its_trigger(self):
        p = os.path.join(ROOT, 'game_missions', 'retail', 'multiplayer', 'DM_City_on_the_Edge.mis')
        lines = self.run_tree(p)
        self.assertIn('MissionGroup/Triggers/RedHeal\tSimTrigger\tpos -142.14 740.02 100; script class RedHeal; box -15 -15 -15 to 15 15 15; Is Sphere on', lines)
        self.assertIn('MissionGroup/City/hBigHealing1\tStaticInterior\tpos -143.07 739.84 100; rot 0 0 0; interior hBigHealing.dis; team bits 4 (Red)', lines)
        self.assertIn('MissionGroup/redBase/hPolicefin1\tStaticShape\tpos -337.02 543.57 100; rot 0 0 0; script class RedStructures; '
                      'shape hPolicefin.dts; team bits 4 (Red)', lines)

    @unittest.skipUnless(os.path.isdir(os.path.join(ROOT, 'game_missions', 'retail')), 'stock missions not present')
    def test_a_structures_team(self):
        """The team byte of the .dts buildings and turrets of a stock mission agrees with the colour in their script class."""
        import mis_tree
        top = os.path.join(ROOT, 'game_missions', 'retail', 'multiplayer'); n = 0
        for f in sorted(os.listdir(top)):
            if not f.lower().endswith('.mis'): continue
            for path, tag, info in mis_tree.details(os.path.join(top, f)):
                if mis_tree.class_name(tag) not in ('StaticShape', 'Turret'): continue
                self.assertIn(info['team'], mis_tree.TEAMS, path)
                m = re.match('(Yellow|Blue|Red|Purple)(Heal|Ammo)', info.get('class', ''))
                if m and info['team']: n += 1; self.assertEqual(mis_tree.TEAMS[info['team']], m.group(1), (f, path))
        self.assertGreater(n, 50)


class DotOnNonObject(unittest.TestCase):
    """A rule of the game, seen in a run too [R, 1.003r]: a dot-operator variable needs an entry holding an object's id."""
    def run_on(self, text, name='t.cs'):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, name)
            with open(f, 'w') as fh: fh.write(text)
            return cs_lint.dot_checks(f)

    def test_numbered_name_is_an_entry(self):
        # arrays are names: $square11 is $square[11] (SS_Chess.cs sets its entries so)
        self.assertFalse(self.run_on('$square11 = getObjectId("MissionGroup\\\\p11"); function a(%i) { $square[%i].piece = 1; }'))

    def test_library_entries_set_by_the_map(self):
        # Harvest_StdLib: the maps that exec it set $orePatch[n]; a map script itself is still checked
        self.assertFalse(self.run_on('function ore(%i) { $orePatch[%i].ore = 5; }', name='Harvest_StdLib.cs'))
        self.assertTrue(self.run_on('function onMissionStart() { } function ore(%i) { $orePatch[%i].ore = 5; }', name='Harvest_StdLib.cs'))

    def test_empty_entry(self):
        self.assertTrue(self.run_on('function a(%p) { $t[%p].kills = 5; }'))

    def test_pilot_id_entry(self):
        self.assertTrue(self.run_on('$pil[40] = 40; $pil[40].kills++;'))

    def test_entry_holding_an_id_is_ok(self):
        self.assertFalse(self.run_on('function a(%p) { $t[%p] = %p; $t[%p].kills = 0; }'))

    def test_zero_is_the_empty_marker(self):
        self.assertFalse(self.run_on('$t[1] = 0; function a(%v) { $t[1] = %v; $t[1].state = "idle"; }'))


class ScheduledLocal(unittest.TestCase):
    """Runs 5 and 6: a %local named inside scheduled text is empty when it runs; eval runs at once and sees it."""
    def test_schedule_warns(self):
        self.assertTrue(has(lint('function a(%p) { schedule("echo(%p);", 2); }'), 'named inside the scheduled text'))
        self.assertTrue(has(lint('function a(%p) { schedule("echo(\\"%p\\");", 2); }'), 'named inside the scheduled text'))

    def test_concatenated_and_eval_are_fine(self):
        self.assertFalse(has(lint('function a(%p) { schedule("echo(" @ %p @ ");", 2); }'), 'named inside the scheduled text'))
        self.assertFalse(has(lint('function a(%p) { eval("echo(%p);"); }'), 'named inside the scheduled text'))
        self.assertFalse(has(lint('function a() { schedule("echo($g);", 2); }'), 'named inside the scheduled text'))


class Lifecycle(unittest.TestCase):
    """What game runs showed on servers and the life of a mission [R, 1.003r and 1.004] (SERVERS_AND_LIFECYCLE.md)."""
    HUNTER = ('function onMissionEnd() { for(%i = getNextObject("MissionCleanup", 0); %i != 0; '
              '%i = getNextObject("MissionCleanup", 0)) deleteObject(%i); }')

    def run_on(self, text, name='dm_test.cs', client_only=('drop', 'flybyCamera')):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, name)
            with open(f, 'w') as fh: fh.write(text)
            return [m for _, m in cs_lint.lifecycle_checks(f, client_only)]

    def has(self, msgs, part): return any(part in m for m in msgs)

    def test_vehicles_without_cleanup(self):
        mk = 'exec("DMstdLib.cs"); function a() { %v = newObject("AI", Herc, 1); reDrop(%v); }'
        self.assertTrue(self.has(self.run_on(mk), 'survives each mission change'))
        self.assertFalse(self.has(self.run_on(mk + self.HUNTER), 'survives each mission change'))
        # a campaign mission is one mission: not flagged
        self.assertFalse(self.has(self.run_on('function a() { %v = newObject("x", Tank, 6); reDrop(%v); }', name='ha1.cs'), 'survives'))
        self.assertTrue(self.has(self.run_on('exec("DMstdLib.cs"); function a(%d) { %v = cloneVehicle(%d); }'), 'survives'))
        # the stock way (WAR_Martian_Standoff.cs): the clone goes into MissionGroup, which is deleted with its members
        self.assertFalse(self.has(self.run_on('exec("DMstdLib.cs"); function a(%d) { %v = cloneVehicle(%d); addToSet("MissionGroup", %v); }'), 'survives'))
        # a group of the script's own inside MissionGroup ([OF] Pincushion, MapVote.cs / DM_MonteCarlo.cs)
        self.assertFalse(self.has(self.run_on('exec("DMstdLib.cs"); function a() { %g = newObject("AI", SimGroup); '
                                              'addToSet(getObjectId("MissionGroup"), %g); %v = newObject("x", Herc, 1); '
                                              'addToSet(%g, %v); reDrop(%v); }'), 'survives'))

    def test_hash_comments_and_quoted_class(self):
        self.assertFalse(self.has(self.run_on('exec("DMstdLib.cs");\n# %v = newObject("AI", Herc, 1);\n'), 'survives'))
        self.assertTrue(self.has(self.run_on('exec("DMstdLib.cs"); function a() { %v = newObject("AI", "Herc", 1); reDrop(%v); }'), 'survives'))
        self.assertFalse(self.has(self.run_on('function a() { say(0, 1, "newObject(x, Herc, 1)"); }'), 'survives'))

    def test_placed_by_a_file_loaded_with_it(self):
        # a case file makes the vehicle; a check file loaded by the same map places it
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            write_file(os.path.join(d, 'cases.cs'), 'function m() { return newObject("A", Herc, 1); }')
            write_file(os.path.join(d, 'checks.cs'), 'function p(%o) { setPosition(%o, 1, 2, 3); }')
            f = os.path.join(d, 'cases.cs')
            self.assertTrue(self.has([m for _, m in cs_lint.lifecycle_checks(f)], 'under the ground'))
            write_file(os.path.join(d, 'dm_test.cs'), 'exec("cases.cs"); exec("checks.cs");')
            self.assertFalse(self.has([m for _, m in cs_lint.lifecycle_checks(f)], 'under the ground'))

    def test_cleanup_in_an_execd_library(self):
        # the test maps' layering: the map execs a library in its own folder that cleans up in onMissionEnd
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            write_file(os.path.join(d, 'myTestStdLib.cs'), self.HUNTER)
            f = os.path.join(d, 'dm_test.cs')
            write_file(f, 'exec("DMstdLib.cs"); exec("MYTESTSTDLIB.cs"); function a() { %v = newObject("AI", Herc, 1); reDrop(%v); }')
            self.assertFalse(self.has([m for _, m in cs_lint.lifecycle_checks(f)], 'survives'))
            write_file(os.path.join(d, 'myTestStdLib.cs'), 'function b() { }')
            self.assertTrue(self.has([m for _, m in cs_lint.lifecycle_checks(f)], 'survives'))

    def test_never_placed(self):
        self.assertTrue(self.has(self.run_on('function a() { %v = newObject("AI", Herc, 1); }', name='x.cs'), 'under the ground'))
        for place in ('reDrop(%v);', 'setPosition(%v, 1, 2, 3);', 'warp(%v, %m);', 'dropPod(1, 2, 3, %v);'):
            self.assertFalse(self.has(self.run_on('function a(%m) { %v = newObject("AI", Herc, 1); ' + place + ' }', name='x.cs'), 'under the ground'))
        # not a vehicle
        self.assertFalse(self.has(self.run_on('function a() { %v = newObject("B", StaticShape, "x.dts"); }', name='x.cs'), 'under the ground'))

    def test_position_read_back(self):
        new = 'function a() { %v = newObject("AI", Herc, 1); '
        self.assertTrue(self.has(self.run_on(new + 'setPosition(%v, 1, 2, 3); echo(getPosition(%v, x)); }', name='x.cs'), 'read 0,0,0'))
        self.assertTrue(self.has(self.run_on(new + 'warp(%v, %m); echo(getPosition(%v, x)); }', name='x.cs'), 'read 0,0,0'))
        # after reDrop the place was read at once; from scheduled text it is a tick later: fine
        self.assertFalse(self.has(self.run_on(new + 'reDrop(%v); echo(getPosition(%v, x)); }', name='x.cs'), 'read 0,0,0'))
        self.assertFalse(self.has(self.run_on(new + 'setPosition(%v, 1, 2, 3); schedule("echo(getPosition(" @ %v @ ", x));", 1); }', name='x.cs'), 'read 0,0,0'))
        # an object that already existed (community MissionEd_Field.cs moves and reads those): not flagged
        self.assertFalse(self.has(self.run_on('function a(%v) { setPosition(%v, 1, 2, 3); echo(getPosition(%v, x)); }', name='x.cs'), 'read 0,0,0'))
        # stock HE1.cs: another object's position used inside the setPosition call itself
        self.assertFalse(self.has(self.run_on('function a() { setPosition($e, getPosition($e.drop, x), getPosition($e.drop, y), 0); }', name='x.cs'), 'read 0,0,0'))

    def test_scoreboard_on_a_timer(self):
        self.assertTrue(self.has(self.run_on('function r() { initScoreBoard(); schedule("r();", 10); }', name='x.cs'), 'on a timer'))
        self.assertFalse(self.has(self.run_on('function r() { initScoreBoard(); }', name='x.cs'), 'on a timer'))

    def test_create_server(self):
        self.assertTrue(self.has(self.run_on('createServer(DM_X, false);', name='x.cs'), 'made no server'))
        self.assertTrue(self.has(self.run_on('$teamHittingPenalty = True;', name='x.cs'), 'never read'))
        self.assertFalse(self.has(self.run_on('$enableTeamHittingPenalty = true;', name='x.cs'), 'never read'))

    def test_client_only_in_a_server_script(self):
        self.assertTrue(self.has(self.run_on('exec("DMstdLib.cs"); function a() { drop(0); }'), 'only works on a client'))
        self.assertFalse(self.has(self.run_on('function a() { drop(0); }', name='keys.cs'), 'only works on a client'))   # not a map script
        self.assertFalse(self.has(self.run_on('exec("DMstdLib.cs"); function a(%v) { dropPod(1, 2, 3, %v); }'), 'only works on a client'))

    def test_skip_file_marker(self):
        self.assertEqual(lint('// cs_lint: skip-file (wrong on purpose)\nfunction a() { If (1) %x = 1; }\n'), [])
        self.assertTrue(lint('function a() { If (1) %x = 1; }\n'))

    def test_ok_line_marker(self):
        bad = 'function a() { %v = newObject("x", Herc, 1); getTeam("MissionGroup/x"); }\n'
        self.assertTrue(has(lint(bad), 'reads Neutral'))
        # the marker passes the W findings of its own line, not of other lines
        self.assertFalse(has(lint(bad.rstrip('\n') + ' // cs_lint: ok, on purpose\n'), 'reads Neutral'))
        self.assertTrue(has(lint('// cs_lint: ok\n' + bad), 'reads Neutral'))
        # a syntax error is never passed
        self.assertTrue(has(lint('function a() { If (1) %x = 1; } // cs_lint: ok\n'), 'syntax error'))

    def test_exe_1000(self):                         # a run of every command on retail 1.000: the retail_1000 column
        t = 'function f() { ME::PasteFile("temp\\\\x.cs"); ignorePlayer(2); echo(1); }\n'
        ref = CMDS
        self.assertFalse(has(lint(t, '--commands', ref), 'retail 1.000'))
        out = lint(t, '--commands', ref, '--exe', '1000')
        self.assertTrue(has(out, "'ME::PasteFile' is not a command of retail 1.000") and has(out, '-me argument'), out)
        self.assertTrue(has(out, "'ignorePlayer' is not a command") and not has(out, "'echo'"), out)
        # a script's own function of that name is no engine call
        self.assertFalse(has(lint('function ignorePlayer(%p) { }\nfunction f() { ignorePlayer(2); }\n', '--commands', ref,
                                  '--exe', '1000'), 'retail 1.000'))
        self.assertTrue(has(out, "'ignorePlayer' is not a command of retail 1.000") and has(out, 'a command of 1.004'), out)
        self.assertTrue(has(out, "'ME::PasteFile'") and has(out, 'a command of 1.003 and 1.004'), out)

    def test_only_1000(self):                        # the 1.000 commands 1.003 renamed or dropped (exe strings, every build)
        t = 'function f() { LSCreate(); LSRules("a.rules.dat"); MissionEditor("simCanvas", SERVER); }\n'
        ref = CMDS
        out = lint(t, '--commands', ref, '--exe', '1000')
        self.assertFalse(has(out, 'LSCreate') or has(out, 'LSRules') or has(out, 'MissionEditor'), out)
        out = lint(t, '--commands', ref)
        self.assertTrue(has(out, "'LSCreate', a command of retail 1.000 only: the 1.003 patch renamed it 'LS::Create'"), out)
        self.assertTrue(has(out, "'MissionEditor', a command of retail 1.000 only: the 1.003 patch dropped it"), out)
        out = lint('function f() { LS::Create(); }\n', '--commands', ref, '--exe', '1000')
        self.assertTrue(has(out, "retail 1.000's name for it: 'LSCreate'"), out)


class GameRuns(unittest.TestCase):
    def test_what_game_runs_showed(self):
        """What game runs showed (1.003r and retail 1.000)."""
        r = lambda body: lint('function a(%v) { ' + body + ' }', name='x.cs')
        self.assertTrue(has(r('%h = newObject("h", Herc, 25); setPosition(%h, 1, 2, 3);'), 'is not a Herc'))      # 25 is a tank
        self.assertTrue(has(r('%h = newObject("h", Tank, 1); setPosition(%h, 1, 2, 3);'), 'is not a Tank'))
        self.assertTrue(has(r('%h = newObject("h", Herc, -1); setPosition(%h, 1, 2, 3);'), 'is not a Herc'))
        self.assertTrue(has(r('%h = newObject("h", "Herc", "abc"); setPosition(%h, 1, 2, 3);'), 'is not a Herc'))
        self.assertFalse(has(r('%h = newObject("h", Herc, 33); setPosition(%h, 1, 2, 3);'), 'is not a'))
        self.assertFalse(has(r('%h = newObject("h", Tank, 65); setPosition(%h, 1, 2, 3);'), 'is not a'))        # a drone, made as Tank
        self.assertFalse(has(r('%h = newObject("h", Herc, %v); setPosition(%h, 1, 2, 3);'), 'is not a'))        # not a literal
        self.assertTrue(has(r('%h = newObject("h", Drone, 65);'), 'class Drone returned 0'))
        self.assertTrue(has(r('%h = newObject("h", Herc, 1, 5, 6); setPosition(%h, 1, 2, 3);'), 'takes nothing after'))
        self.assertTrue(has(r('newObject("s", StaticShape, "hhealt.dis");'), 'takes a .dts'))
        self.assertTrue(has(r('newObject("s", StaticInterior, "pod.dts");'), 'takes a .dts'))
        self.assertFalse(has(r('newObject("s", StaticShape, "pod.dts");'), 'takes a .dts'))
        self.assertTrue(has(r('setPilotId(%v, 1);'), 'pilot ids 1-15'))
        self.assertTrue(has(r('setPilotId(%v, 15);'), 'pilot ids 1-15'))
        self.assertFalse(has(r('setPilotId(%v, 16); setPilotId(%v, 0); setPilotId(%v, 30);'), 'pilot ids 1-15'))
        self.assertTrue(has(r('if (setPilotId(%v, 30)) echo("x");'), 'has no return value'))
        self.assertTrue(has(r('%r = order(%v, Attack, 1);'), 'has no return value'))
        self.assertFalse(has(r('if (%v) order(%v, Attack, 1); // if (order(%v)) x'), 'has no return value'))
        self.assertFalse(has(r('schedule("order(" @ %v @ ", Attack, 1);", 2);'), 'has no return value'))
        self.assertTrue(has(r('echo(getTeam("MissionGroup/red/h2"));'), 'reads Neutral'))
        self.assertTrue(has(r('echo(getTeam("MissionGroup\\\\red\\\\h2"));'), 'reads Neutral'))
        self.assertFalse(has(r('echo(getTeam(getObjectId("MissionGroup/red/h2")), getTeam(%v));'), 'reads Neutral'))
        pilot = 'Pilot P { id = %d; name = "P"; };'
        self.assertTrue(has(lint('exec("DMstdLib.cs"); ' + pilot % 5), 'Pilot block with id 5'))
        self.assertFalse(has(lint('exec("DMstdLib.cs"); ' + pilot % 28), 'Pilot block with id'))
        self.assertFalse(has(lint(pilot % 5, name='datpilot_x.cs'), 'Pilot block with id'))                # campaign data
        ten = ('Pilot Reaper { id = 28; name = "R"; skill = 1; accuracy = 1; aggressiveness = 1; activateDist = 900; '
               'deactivateBuff = 100; targetFreq = 1; trackFreq = 0.1; fireFreq = 0.5; LOSFreq = 0.3;%s };')
        self.assertTrue(has(lint(ten % ''), 'Pilot block Reaper leaves out orderFreq: a field left out holds whatever was in memory'))
        self.assertFalse(has(lint(ten % ' orderFreq = 1;'), 'leaves out'))
        self.assertFalse(has(lint((ten % ' ORDERFREQ = 1;').replace('LOSFreq', 'losfreq')), 'leaves out'))   # not case-sensitive
        self.assertTrue(has(lint(pilot % 28), 'leaves out skill, accuracy, aggressiveness, activateDist'))
        w = 'fileWrite("my_x.cs", overwrite, "$a = 1;"); '
        self.assertTrue(has(r(w + 'exec("my_x.cs");'), 'which this script writes'))
        self.assertFalse(has(r(w + 'appendSearchPath(); exec("my_x.cs");'), 'which this script writes'))
        self.assertFalse(has(r(w + 'exec("other.cs");'), 'which this script writes'))



class PlainMessages(unittest.TestCase):
    """A finding says what is wrong and what to write instead, with names spelt as the stock scripts spell them."""
    def test_forms_of_other_languages_get_a_hint(self):
        for text, hint in (('function f() { $a[1][2] = 3; }', 'write $a[i, j]'),
                           ('function f(%v) { if (%v $= "1") echo(1); }', 'compare text with =='),
                           ('function f() { %x = 1 ? 2 : 3; }', 'use if / else'),
                           ('function f() { %x = "a" SPC "b"; }', 'join with @')):
            errs = [l for l in lint(text, '--no-defaults') if l.startswith('E')]
            self.assertTrue(errs and hint in errs[0], (text, errs))
        errs = [l for l in lint('function f() { echo("a ? b"); %x = 1 }', '--no-defaults') if l.startswith('E')]
        self.assertTrue(errs and 'if / else' not in errs[0], errs)          # a ? inside a string is no hint
        self.assertTrue(has(errs, 'run the checker again'), errs)

    def test_miscased_keyword_is_not_also_an_unknown_call(self):
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, 'cmds.txt'); write_file(c, 'echo\n')
            lines = lint('function f()\n{\n   If (1) echo(1);\n}\n', '--no-defaults', '--commands', c)
        self.assertTrue(has(lines, "write 'if'"), lines)
        self.assertFalse(has(lines, '[unknown-call]'), lines)

    def test_curly_quote_named_in_words(self):
        errs = lint('function f() { echo(\xe2\x80\x9chi\xe2\x80\x9d); }', '--no-defaults')
        self.assertTrue(has(errs, 'a curly quote') and not has(errs, "'\xe2'"), errs)

    def test_names_in_the_stock_spelling(self):
        lines = lint('function vehicle::onDestoryed(%a) { }\nfunction f(%v) { order(%v, Bogus, 1); }', '--no-defaults')
        self.assertTrue(has(lines, 'onDestroyed, onDisabled'), lines)
        self.assertTrue(has(lines, 'HoldFire, HoldPosition'), lines)

    def test_order_without_value_says_what_happens(self):
        lines = lint('function f(%v) { order(%v, HoldFire); order(%v, Speed); order(%v, Guard); }', '--no-defaults')
        self.assertTrue(has(lines, 'HoldFire with no value: a switch with no value is read as off'), lines)
        self.assertTrue(has(lines, 'Speed with no value runs at low [R, 1.004]'), lines)
        self.assertTrue(has(lines, 'Guard needs a value'), lines)


class Version12(unittest.TestCase):
    """What version 1.2 changed."""
    def test_short_typos_get_a_suggestion(self):             # difflib's measure passed these by
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, 'cmds.txt'); write_file(c, 'echo\nsay\ndeleteObject\n')
            lines = lint('function f() { ehco(1); ecoh(1); sya(0, 1, "x"); delteObject(1); zq(1); }', '--no-defaults', '--commands', c)
        for typo, right in (('ehco', 'echo'), ('ecoh', 'echo'), ('sya', 'say'), ('delteObject', 'deleteObject')):
            self.assertTrue(any("'%s'" % typo in l and "did you mean '%s'" % right in l for l in lines), (typo, lines))
        self.assertTrue(any("'zq'" in l and 'did you mean' not in l for l in lines), lines)
        self.assertTrue(cs_lint.one_edit('ehco', 'echo') and cs_lint.one_edit('sya', 'say') and cs_lint.one_edit('ech', 'echo'))
        self.assertFalse(cs_lint.one_edit('eocho', 'chose') or cs_lint.one_edit('abcd', 'dcba'))

    def test_calls_above_the_error_are_still_checked(self):   # dropped by the game, but lines to fix all the same
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, 'cmds.txt'); write_file(c, 'echo\n')
            lines = lint('function f()\n{\n   ehco(1); %x = 1\n   echo(2);\n}\n', '--no-defaults', '--commands', c)
        self.assertTrue(any(l.startswith('E syntax error') for l in lines), lines)
        self.assertTrue(any("'ehco'" in l and l.startswith('W ') for l in lines), lines)
        self.assertNotIn('ehco', [x['name'] for x in cs_lint.analyse('function f()\n{\n   ehco(1); %x = 1\n   echo(2);\n}\n')['calls']])

    def test_team_tag_texts_name_their_basis(self):
        st = [w for _, w in cs_lint.analyse('function f(%v) { setTeam(%v, IDSTR_TEAM_RED); say(*IDSTR_TEAM_RED, 0, "x"); }')['warn']]
        self.assertTrue(any('setTeam()' in w and '[R, 1.004]' in w for w in st), st)
        self.assertTrue(any('say()' in w and 'unstarred tag number [S]' in w and 'everybody' not in w for w in st), st)

    def test_concatenated_script_text_without_semicolon(self):
        warn = lambda t: [w for _, w in cs_lint.analyse(t)['warn'] if "ends without ';'" in w]
        self.assertTrue(warn('function f(%d) { schedule("deleteObject(" @ %d @ ")", 5); }'))
        self.assertTrue(warn('function f(%d) { eval("$x = " @ %d @ " + 1"); }'))
        self.assertFalse(warn('function f(%d) { schedule("deleteObject(" @ %d @ ");", 5); }'))
        self.assertFalse(warn('function f(%d) { schedule("deleteObject(" @ %d @ "); ", 5); }'))
        self.assertFalse(warn('function f(%d) { eval("$x = " @ %d); }'))                         # last piece not typed text
        self.assertFalse(warn('function f(%d) { eval("function g() { echo(" @ %d @ "); }"); }'))
        self.assertFalse(warn('function f(%d) { eval("x(" @ %d @ "\\x29\\x3b"); }'))                # \x29\x3b is ");"

    def test_bare_formation_is_stock(self):                 # missionStdLib.cs onJoinOnMe(): orderSquadMate($Order::Recipient, Formation);
        warn = [w for _, w in cs_lint.analyse('function onJoinOnMe() { orderSquadMate($Order::Recipient, Formation); '
                                              'order("MissionGroup/a", Formation, Delta); }')['warn']]
        self.assertEqual(warn, [])

    def test_pilot_id_states_1004_first(self):
        w = [w for _, w in cs_lint.analyse('function f(%v) { setPilotId(%v, 5); }')['warn']]
        self.assertTrue(w and 'no pilot [E, 1.004]' in w[0] and 'campaign roster' in w[0] and '[R, 1.000]' in w[0], w)
        w = [w for _, w in cs_lint.analyse('exec("DMstdLib.cs");\nPilot P { id = 5; name = "P"; };\n')['warn']]
        self.assertTrue(w and 'never uses it' in w[0] and '[E, 1.004]' in w[0], w)

    def test_function_holding_the_error_is_dropped(self):    # the game loses it [R, retail 1.000]
        f = cs_lint.analyse('function ok() { echo(1); }\nfunction lost()\n{\n   echo(1)\n   two();\n}\nfunction after() { }\n')
        self.assertEqual([x['name'] for x in f['functions']], ['ok'])
        self.assertEqual([c['name'] for c in f['calls']], ['echo'])
        self.assertEqual([x['name'] for x in f['dropped']['functions']], ['lost'])
        self.assertEqual(f['error'][0], 4)

    def test_stock_redefinitions(self):                       # stock stdlib.cs defines loadSinglePlayMission()
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, 'cmds.txt'); write_file(c, 'loadSinglePlayMission\nsay\n')
            lines = lint('function loadSinglePlayMission(%m) { }\nfunction say(%a) { }', '--no-defaults', '--commands', c)
        self.assertFalse(has(lines, "'loadSinglePlayMission' has the same name"), lines)
        self.assertTrue(has(lines, "'say' has the same name"), lines)

    def test_help_texts(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            cs_lint.main(['--help'])
        self.assertIn('2 for a wrong command line', ' '.join(out.getvalue().split()))
        doc = cs_lint.__doc__
        self.assertIn('Line: N - SYNTAX ERROR.', doc)
        self.assertNotIn('numbers like .5', doc)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            cs_lint.main(['--no-such-option', 'x.cs'])
        self.assertEqual(e.exception.code, 2)


@unittest.skipUnless(CMDS and IMPROVED, 'the command table or improved_names.csv is not here')
class Improved(unittest.TestCase):
    """--exe improved: 1.004 and the commands of improved_names.csv."""
    ONLY = 'only Starsiege Improved has it'

    def clean(self, text, *opts): self.assertEqual(lint(text, *opts), [], text)
    def found(self, text, *names):
        """With the default target exactly these commands are reported as Improved's."""
        lines = lint(text)
        self.assertEqual(sorted(l.split("'")[1] for l in lines if self.ONLY in l), sorted(names), '%s\n%s' % (text, lines))
        self.assertEqual(len(lines), len(names), lines)

    def test_table(self):
        rows, _ = cs_lint.load_names(IMPROVED, 'name')
        stock = {r['name'].lower() for r in cs_lint.load_names(CMDS, 'name')[0]} | {b.lower() for b in cs_lint.BUILTINS}
        names = [r['name'].lower() for r in rows]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual([r['name'] for r in rows if r['kind'] == 'command' and r['name'].lower() in stock], [])   # nothing the stock game has
        for r in rows:
            self.assertIn(r['kind'], ('command', 'callback', 'variable'), r)
            self.assertIn(r['certainty'], ('played', 'run', 'built'), r)
            self.assertIn(r['side'], ('server', 'client', 'both', ''), r)
            self.assertEqual(r['name'][0] == '$', r['kind'] == 'variable', r)
            if 'source_note' in r: self.assertTrue(r['source_note'], r)     # the copy given out has no such column
            if r['max_args']: self.assertLessEqual(int(r['min_args']), int(r['max_args']), r)

    def test_known_with_the_option(self):
        text = 'function f(%a) { echo(String::Replace(%a, "a", "b"), getWord(%a, 0)); %v = Loadout::spawn("p", "ai", 0, 0, 5); echo(%v); }'
        self.clean(text, '--exe', 'improved')
        self.found(text, 'String::Replace', 'getWord', 'Loadout::spawn')
        self.assertTrue(has(lint(text), "--exe improved for a script meant for that build"))
        self.assertTrue(has(lint(text, '--exe', '1000'), self.ONLY))

    def test_rules_of_1004_hold(self):
        text = 'function f(%v) { ehco(1); getHUDName(); LSCreate(1); order(%v, Atack, 1); }'
        self.assertEqual(lint(text, '--exe', 'improved'), lint(text))
        self.assertEqual(len(lint(text)), 4)
        self.assertTrue(has(lint('function f(%a) { echo(String::Replce(%a, "a", "b")); }', '--exe', 'improved'), "did you mean 'String::Replace'"))
        self.assertFalse(has(lint('function f(%a) { echo(String::Replce(%a, "a", "b")); }'), 'Improved'))

    def test_argument_counts(self):
        run = lambda t: lint(t, '--exe', 'improved')
        self.assertTrue(has(run('function f(%a) { echo(String::left(%a)); }'), "'String::left' is called with 1 argument(s); it takes 2 (a command of "
                            "Starsiege Improved, counted in that build's notes and test script: String::left(text, count))"))
        self.assertTrue(has(run('function f() { echo(sprintf()); }'), 'it takes 1 or more'))
        self.assertEqual(run('function f(%a) { echo(sprintf("%1 %2 %3", %a, 2, 3), String::rpad(%a, 4), String::rpad(%a, 4, "."), escapeString(%a)); }'), [])

    def test_stock_commands_that_differ(self):
        text = 'function f() { nightVision(); Control::performClick("a", 5, 5); }'
        self.clean(text, '--exe', 'improved')
        self.clean(text, '--exe', 'slopsiege')                    # the same build by its other name
        self.assertEqual(len(lint(text)), 2)
        self.assertTrue(has(lint('function f() { Control::performClick(); }', '--exe', 'improved'), 'it takes 1 to 3'))

    def test_findings_that_name_the_difference(self):
        for text, note in (('function f(%v) { setPilotId(%v, 5); }', '$server::CampaignPilots'),
                           ('Pilot a { id = 28; skill = 0.5; };', 'gets a fixed default'),
                           ('function f(%v) { setPilotId(%v, 28); schedule("f(" @ %v @ ");", 5); }', 'this leak is mended')):
            stock, imp = lint(text), lint(text, '--exe', 'improved')
            self.assertEqual((len(stock), len(imp)), (1, 1), (stock, imp))
            self.assertTrue(has(imp, note) and not has(stock, note), (stock, imp))

    def test_guarded_calls_pass(self):
        for text in (
                'function f(%a) { if (isFunction("String::len")) echo(String::len(%a)); }',
                'function f(%a) { if (isfunction("string::len") == true) { echo(getWord(%a, 0)); } else echo("no"); }',
                'function f(%a) { if (!isFunction("String::len")) return; echo(String::len(%a)); }',
                'function f(%a) { if (isFunction("String::len") == "False") { echo("no"); return 0; } return String::len(%a); }',
                'function f(%a) { if (!(isFunction("String::len"))) echo("no"); else echo(String::len(%a)); }',
                'function f(%a) { if (isFunction("String::len") && String::len(%a) > 3) echo(getWord(%a, 0)); }',
                'function f(%a) { if (%a != "" && isFunction("String::len")) echo(String::len(%a)); }',
                'function f(%a) { if (!isFunction("String::len") || String::len(%a) == 0) return; echo(getWord(%a, 0)); }',
                'function f() { if (isFunction("chr")) schedule("echo(chr(65));", 1); }',
                '$improved = isFunction("chr");\nfunction f() { if ($improved) { echo(chr(65)); } if (!$improved) return; echo(chr(66)); }',
                'if (isFunction("chr"))\n{\n   function letter(%n) { return chr(%n); }\n}'):
            self.clean(text); self.clean(text, '--exe', 'improved')

    def test_calls_outside_the_guard_are_found(self):
        self.found('function f(%a) { if (isFunction("chr")) echo(chr(1)); echo(chr(2)); }', 'chr')
        self.found('function f(%a) { if (isFunction("chr")) echo(1); else echo(chr(2)); }', 'chr')
        self.found('function f(%a) { if (isFunction("chr") || %a) echo(chr(2)); }', 'chr')
        self.found('function f(%a) { if (!isFunction("chr") && %a) return; echo(chr(2)); }', 'chr')
        self.found('function f(%a) { if (!isFunction("chr")) echo("no"); echo(chr(2)); }', 'chr')            # no return
        self.found('function f(%a) { if (%a) { if (!isFunction("chr")) return; } echo(chr(2)); }', 'chr')
        self.found('function f(%a) { if (isFunction(%a)) echo(chr(2)); }', 'isFunction', 'chr')              # which name is not seen
        self.found('function f() { if (isFunction("echo")) echo(chr(2)); }', 'isFunction', 'chr')
        self.found('function f() { echo(isFunction("chr")); }', 'isFunction')
        self.found('$i = isFunction("chr");\n$i = 1;\nfunction f() { if ($i) echo(chr(2)); }', 'isFunction', 'chr')
        self.found('function f(%i) { if (%i == "") %i = isFunction("chr"); if (%i) echo(chr(2)); }', 'isFunction', 'chr')   # the caller may set it
        self.found('function f() { schedule("echo(chr(65));", 1); }', 'chr')
        lines = lint('function f()\n{\n   if (isFunction("chr")) echo(chr(1));\n   echo(chr(2));\n}\n')      # the line of the first unguarded call
        self.assertEqual(len(lines), 1)
        own = 'function isFunction(%n) { return true; }\nfunction f() { if (isFunction("chr")) echo(chr(2)); }'     # a function of the script: no test
        self.found(own, 'chr')

    def test_stand_in_function(self):
        own = 'function round(%x) { return floor(%x + 0.5); }\nfunction f() { echo(round(2.5)); }'
        self.clean(own)
        self.assertTrue(has(lint(own, '--exe', 'improved'), "'round' has the same name as an engine command"))
        text = 'if (!isFunction("round"))\n{\n   function round(%x) { return floor(%x + 0.5); }\n}\nfunction f() { echo(round(2.5)); }'
        self.clean(text); self.clean(text, '--exe', 'improved')

    def test_without_the_table(self):
        text = 'function f() { echo(chr(65)); }'
        keep = cs_lint.find_default
        try:
            cs_lint.find_default = lambda names, want_dir=False: None if names[:1] == ['improved_names.csv'] else keep(names, want_dir)
            lines = lint(text)                                   # the default target goes on as before the table
            self.assertTrue(has(lines, "call to 'chr'") and not has(lines, 'Improved'), lines)
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cs_lint.main(['--exe', 'improved', __file__]), 2)
            self.assertIn('improved_names.csv was not found', err.getvalue())
            self.clean(text, '--exe', 'improved', '--commands', IMPROVED)      # named by hand; the stock table is still found
        finally:
            cs_lint.find_default = keep


class Version16(unittest.TestCase):
    """The rules of 1.6: each one has a script that must be reported and one that must not."""
    def rule(self, which, text, n=1, *opts, **k):
        got = [l for l in lint(text, '--only', which, *opts, **k) if '[%s]' % which in l]
        self.assertEqual(len(got), n, '%s: %r' % (text, got)); return got

    def test_flyer_shutdown(self):
        made = 'function f()\n{\n   %s = newObject("Ship", Flyer, 110);\n   setPosition(%s, 0, 0, 200);\n   MORE\n}\n'
        got = self.rule('flyer-shutdown', made.replace('MORE', 'order(%s, ShutDown, false);'))
        self.assertIn('fall out of the air', got[0])
        self.rule('flyer-shutdown', made.replace('MORE', 'order("Ship", ShutDown, off);'))            # by the name it was made with
        self.rule('flyer-shutdown', made.replace('MORE', 'order(%s, ShutDown, true);'), 0)            # does what it says
        self.rule('flyer-shutdown', made.replace('MORE', 'order(%s, ShutDown, false); order(%s, Guard, "MissionGroup/Away");'), 0)     # stock HA3.cs
        self.rule('flyer-shutdown', made.replace('MORE', '$s = %s; order(%s, ShutDown, false); schedule("order($s, guard, 1);", 5);'), 0)    # stock CE3.cs
        self.rule('flyer-shutdown', made.replace('MORE', 'order(%s, ShutDown, false);').replace('Flyer, 110', 'Herc, 1'), 0)
        self.rule('flyer-shutdown', 'function f(%v) { order(%v, ShutDown, false); }', 0)              # nothing says it is a flyer
        self.rule('flyer-shutdown', made.replace('MORE', 'if (%x) %s = $other; order(%s, ShutDown, false);'), 0)    # may be another vehicle

    def test_flyer_shutdown_and_a_guard_elsewhere(self):
        """Every way a script can send the flyer up after the ShutDown; and orders that do not."""
        a = 'function a(%k)\n{\n   %s = newObject("Ship", Flyer, 110);\n   %o = newObject("Other", Flyer, 110);\n   MORE\n}\n'
        up = 'function up(%v) { order(%v, Guard, "MissionGroup/x"); }\n'
        off = 'order(%s, ShutDown, false); '
        timer = 'schedule("order(" @ %s @ ", Guard, \\"MissionGroup/x\\");", 2); '
        for more in (off + timer, timer + off, off + 'up(%s);', off + 'schedule("up(" @ %s @ ");", 2);', off + 'mid(%s);', '%t = %s; ' + off + 'order(%t, Guard, 1);',
                     off + 'order(%s, %k, 1);', off + 'myLibraryUp(%s);', '%g = newObject("G", SimGroup); addToSet(%g, %s); ' + off + 'order(%g, Guard, 1);'):
            self.rule('flyer-shutdown', a.replace('MORE', more) + up + 'function mid(%v) { up(%v); }\n', 0)
        for more in ('order(%s, Guard, 1); ' + off, off + 'order(%o, Guard, 1);', off + 'setPosition(%s, 1, 2, 3);', off + 'schedule("order(" @ %s @ ", Speed, high);", 2);'):
            self.rule('flyer-shutdown', a.replace('MORE', more) + up)
        ship = '$s = newObject("Ship", Flyer, 110);\nfunction off() { order($s, ShutDown, false); }\nfunction go() { order($s, Guard, "MissionGroup/x"); }\n'
        self.rule('flyer-shutdown', ship + 'function b() { off(); go(); }', 0)                            # the Guard is in the caller
        self.rule('flyer-shutdown', ship + 'function b() { schedule("off();", 5); schedule("go();", 6); }', 0)
        self.rule('flyer-shutdown', ship + 'function b() { go(); schedule("off();", 5); }')                # the Guard comes first

    def test_flyer_guard_point(self):
        text = '$ship.id = newObject("Ship", Flyer, 110);\nfunction go() { order($ship.id, Guard, 100, 200, 300); }\n'
        got = self.rule('flyer-guard-point', text)[0]
        self.assertIn('circles', got); self.assertIn('every 0.3 s or so', got)
        self.rule('flyer-guard-point', text.replace('100, 200, 300', '"MissionGroup/Pad"'), 0)
        self.rule('flyer-guard-point', text.replace('Flyer, 110', 'Tank, 6'), 0)
        self.rule('flyer-guard-point', text + 'function other() { $ship.id = getNextObject("Ships", 0); }\n', 0)

    def test_team_interior(self):
        text = 'function f() { %b = newObject("Hall", StaticInterior, "hall.dis"); setTeam(%b, *IDSTR_TEAM_RED); }'
        self.assertIn('hall.dis', self.rule('team-interior', text)[0])
        self.rule('team-interior', text.replace('StaticInterior, "hall.dis"', 'StaticShape, "hall.dts"'), 0)

    def test_group_position(self):
        text = 'function f() { %g = newObject("Squad", SimGroup); setPosition(%g, 1, 2, 3); }'
        self.rule('group-position', text, 1, '--strict')
        self.rule('group-position', text, 0)                                                        # stock does it: only with --strict
        self.rule('group-position', text.replace('SimGroup', 'Herc, 1'), 0, '--strict')

    @unittest.skipUnless(os.path.isdir(os.path.join(ROOT, 'game_missions', 'retail')), 'stock missions not present')
    def test_what_the_mission_file_shows(self):
        mis = os.path.join(ROOT, 'game_missions', 'retail', 'multiplayer', 'DM_City_on_the_Edge.mis')
        text = 'function f() { %b = getObjectId("MissionGroup\\\\City\\\\hBigHealing1"); setTeam(%b, "Blue Team"); setTeam("MissionGroup/redBase/hPolicefin1", "Blue Team"); }'
        self.assertIn('hBigHealing.dis', self.rule('team-interior', text, 1, '--mis', mis)[0])         # the .dts building beside it passes
        hc2 = os.path.join(ROOT, 'game_missions', 'retail', 'campaign', 'Human', 'HC2.MIS')
        text = 'function f() { $goad = getObjectId("MissionGroup\\\\vehicles\\\\Cybrid\\\\Goad"); setPosition($goad, 1, 2, 3); }'
        self.rule('group-position', text, 1, '--strict', '--mis', hc2)
        placed = text.replace('1, 2, 3);', '1, 2, 3); setPosition("MissionGroup/vehicles/Cybrid/Goad/Goad1", 9, 9, 9);')     # stock HD1.cs's way
        self.rule('group-position', placed, 0, '--strict', '--mis', hc2)

    def test_posted_value(self):
        post = 'function f(%%v) { postAction(%%v, %s); }'
        self.assertIn('"+0.5"', self.rule('posted-value', post % 'IDACTION_SPEED, 0.5')[0])
        self.assertIn('"-0"', self.rule('posted-value', post % 'IDACTION_WEAPON_SELECT, 0')[0])
        self.assertIn('"-0"', self.rule('posted-value', post % 'IDACTION_WEAPON_SELECT, 00')[0])
        self.rule('posted-value', 'function postAction(%a, %b, %c) { }\nfunction f(%v) { postAction(%v, IDACTION_SPEED, 0); }', 0)      # its own function
        self.assertIn('IDACTION_FIRE -1', self.rule('posted-value', post % 'IDACTION_FIRE, 0')[0])
        self.assertIn('arrive as 1 alone', self.rule('posted-value', post % 'IDACTION_YAW, 1.5')[0])
        self.rule('posted-value', 'function f(%v) { schedule("postAction(" @ %v @ ", IDACTION_SPEED, 1);", 1); schedule("postAction($v, IDACTION_SPEED, 0.2);", 2); }')
        for ok in ('IDACTION_SPEED, 1', 'IDACTION_SPEED, -1', 'IDACTION_SPEED, 1.0', 'IDACTION_YAW, -0.5', 'IDACTION_WEAPON_SELECT, "-0"', 'IDACTION_SPEED, "+0.5"',
                   'IDACTION_TARGET_SELECTED, 0', 'IDACTION_STOP, 0.0', 'IDACTION_SPEED, %x', 'Attach, 0'):
            self.rule('posted-value', post % ok, 0)
        self.rule('posted-value', 'bindAction(keyboard, make, w, TO, IDACTION_SPEED, 0.2);', 0)         # a key map's value is another matter

    def test_channel_full(self):
        def talk(n, ch='5', wav=', "a.wav"', between=''): return 'function f(%p)\n{\n' + between.join('   say(0, %s, "Line %d"%s);\n' % (ch, i, wav) for i in range(n)) + '}\n'
        self.assertIn('setChannel(5, 1, 8)', self.rule('channel-full', talk(5))[0])
        self.rule('channel-full', talk(4), 0)                                                       # one plays, three wait
        self.rule('channel-full', talk(9, wav=''), 0)                                               # with no sound nothing waits: stock CTFstdLib.cs greets so
        self.rule('channel-full', talk(5).replace('{\n', '{\n   say(0, 5, "x", "x.wav"); setChannel(5, 1, 8);\n'), 0)      # eight may wait
        self.rule('channel-full', talk(6, between='   setChannel(5, 1, 8);\n'), 0)
        self.rule('channel-full', talk(3) + talk(3).replace('f(', 'g('), 0)                          # two functions
        join = 'function player::onAdd(%p) { say(%p, 5, "x", "x.wav"); setChannel(CH, 1, 8); }\n'
        self.rule('channel-full', join.replace('CH', '5') + talk(6), 0)                              # set for each player as he joins
        self.rule('channel-full', join.replace('CH', '6') + talk(6))                                 # another channel
        self.rule('channel-full', talk(6, between='   setChannel(6, 1, 8);\n'))
        self.rule('channel-full', talk(6, between='   flushChannel(6);\n'))
        self.rule('channel-full', talk(6, between='   flushChannel(5);\n'), 0)
        self.rule('channel-full', 'function f(%a) { ' + ' else '.join('if (%%a == %d) say(0, 5, "x", "x.wav");' % i for i in range(6)) + ' }', 0)

    def test_server_file_by_its_content(self):
        text = '$server::HostName = "My server";\n$MissionCycling::Stage0 = "DM_Avalanche";\nfunction f() { flybyCamera(1); }\n'
        self.assertIn('client', self.rule('client-only', text, name='myhost.cs')[0])
        self.rule('client-only', text.split('\n', 2)[2], 0, name='myhost.cs')                        # nothing of a server in it

    def test_timer_zero_with_a_tab(self):                       # float() of "-<TAB>0" ended the whole checker
        self.rule('timer-zero', 'function f() { schedule("f();", "-\t0"); }')
        self.rule('timer-zero', 'function f() { schedule("f();", - 0.0); }')
        self.rule('timer-zero', 'function f() { schedule("f();", "0.5"); }', 0)

    def test_the_form_of_a_call(self):
        self.assertTrue(has(lint('function f() { killChannel(); }'), 'killChannel(channel)'))
        self.assertTrue(has(lint('function f() { if (isSafe(1)) echo("x"); }'), 'isSafe(team, centreObject, radius'))

    def test_text_helpers(self):
        """The two scanners are one regular expression each: the edges of a string, a backslash and a comment."""
        for text, clean, mask in (('a // b\nc', 'a     \nc', 'a // b\nc'), ('"x // y" # z', '"x // y"    ', '"      " # z'),
                                  ("'it' // q", "'it'     ", "'  ' // q"), ('"a\\"b" c', '"a\\"b" c', '"    " c'), ('"open\nx // y', '"open\nx     ', '"    \nx // y'),
                                  ('"end\\', '"end\\', '"    ')):
            self.assertEqual(cs_lint._blank_comments(text), clean); self.assertEqual(cs_lint._mask_strings(text), mask)

    def test_a_folder_is_read_once(self):
        """Files are kept for one run only: a file changed between two runs of main() in one process is read again."""
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, 'a.cs'), os.path.join(d, 'b.cs')
            def run():
                out = io.StringIO()
                with contextlib.redirect_stdout(out): cs_lint.main(['--quiet', d])
                return out.getvalue()
            write_file(a, 'function f(%p) { $list[%p].x = 1; }\n'); write_file(b, 'function g(%p) { $list[%p] = %p; }\n')
            self.assertEqual(run(), '')
            write_file(b, 'function g(%p) { echo(%p); }\n')
            self.assertIn('[dot-unset-entry]', run())


class Version17(unittest.TestCase):
    """The rules of 1.7, the repairs and the copy of a callback."""
    MP, DM = 'exec("multiplayerStdLib.cs");\n', 'exec("multiplayerStdLib.cs");\nexec("DMstdLib.cs");\n'
    CTF = 'exec("multiplayerStdLib.cs");\nexec("CTFstdLib.cs");\n'
    STOCK = os.path.join(ROOT, 'game_scripts', 'stock1004')

    def rule(self, which, text, n=1, *opts, **k):
        got = [l for l in lint(text, '--only', which, *opts, **k) if '[%s]' % which in l]
        self.assertEqual(len(got), n, '%s: %r' % (text, got)); return got

    def folder(self, files, checked, *opts):
        """The findings of one file that lies in a folder with others."""
        with tempfile.TemporaryDirectory() as d:
            for name, text in files.items(): write_file(os.path.join(d, name), text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out): cs_lint.main(['--quiet', os.path.join(d, checked)] + [o.replace('DIR', d) for o in opts])
            return out.getvalue()

    def fixed(self, text, *opts, name='t.cs'):
        """(the repaired text, [rule of every repair made])"""
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, name)
            with open(p, 'wb') as f: f.write(text.encode('latin-1'))
            got, done = cs_lint.repaired(cs_lint.loaded(p, *opts))
            return got, [x['rule'] for x in done]

    # ---- planet sounds
    def test_planet_sounds(self):
        call = 'function onMissionStart()\n{\n   %s();\n}\n'
        for name, use in (('europaSounds', 'iceSounds()'), ('plutoSounds', 'iceSounds()'), ('mercurySounds', 'earthquakeSounds()'), ('moonSounds', 'meteorSounds()'),
                          ('titanSounds', 'meteorSounds()'), ('temperateSounds', 'stormSounds()'), ('EUROPAsounds', 'iceSounds()')):
            got = self.rule('planet-sounds', call % name)[0]
            self.assertTrue(got.startswith('N ') and use in got and 'plays nothing' in got, got)
        self.assertIn("not Dynamix's own", self.rule('planet-sounds', call % 'europaSounds')[0])
        for name in ('iceSounds', 'marsSounds', 'venusSounds', 'desertSounds'): self.rule('planet-sounds', call % name, 0)      # these have sounds
        self.rule('planet-sounds', call % 'moonSounds(); meteorSounds', 0)                                     # stock cb3.cs
        self.rule('planet-sounds', call % 'moonSounds(); addToAmbientSoundSource', 0)
        self.rule('planet-sounds', call % 'moonSounds(); say(0, 0, "", IDSFX_AMBIENT_RAIN); echo', 0)            # community CTF_Stab.cs
        self.assertIn('. The game has no sounds for Europa. A choice', self.rule('planet-sounds', call % 'europaSounds')[0])
        self.rule('planet-sounds', call % 'moonSounds' + 'function moonSounds() { playSound(0, "x.wav", IDPRF_2D); }', 0)
        self.rule('planet-sounds', call % 'moonSounds(); // cs_lint: ok, quiet on purpose\n   echo', 0)

    def test_planet_sounds_of_a_library(self):
        a, own = 'exec("my.cs");\nfunction f()\n{\n   moonSounds();\n}\n', 'function moonSounds()\n{\n   addToAmbientSoundSource(1, "x.wav", IDPRF_2D);\n}\n'
        self.assertNotIn('planet-sounds', self.folder({'a.cs': a, 'my.cs': own}, 'a.cs'))
        self.assertIn('planet-sounds', self.folder({'a.cs': a, 'my.cs': '$x = 1;\n'}, 'a.cs'))
        self.assertNotIn('planet-sounds', self.folder({'a.cs': a, 'my.cs': 'function g()\n{\n   windSounds();\n}\n'}, 'a.cs'))
        self.assertNotIn('planet-sounds', self.folder({'a.cs': a[15:], 'other.cs': own}, 'a.cs', '--lib', os.path.join('DIR', 'other.cs')))
        self.assertIn('planet-sounds', self.folder({'a.cs': a[15:], 'missionStdLib.cs': 'function moonSounds()\n{\n}\n'}, 'a.cs', '--lib', os.path.join('DIR', 'missionStdLib.cs')))

    def test_a_note_is_no_warning(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 't.cs'); write_file(p, 'function f() { moonSounds(); }\n'); out = io.StringIO()
            with contextlib.redirect_stdout(out): code = cs_lint.main([p])
            self.assertEqual(code, 0); self.assertIn('1 file(s) checked, 0 with findings; 1 note(s)', out.getvalue())
            out = io.StringIO()
            with contextlib.redirect_stdout(out): cs_lint.main(['--json', p])
            got = json.loads(out.getvalue())[p]; self.assertEqual((got['messages'], [m['rule'] for m in got['notes']]), ([], ['planet-sounds']))     # apart: a program that counts messages counts faults

    @unittest.skipUnless(os.path.isdir(STOCK), 'the stock scripts are not here')
    def test_planet_sounds_against_the_library(self):
        text = cs_lint.read(os.path.join(self.STOCK, 'missionStdLib.cs')).replace('\r\n', '\n')
        masked = cs_lint._mask_strings(cs_lint._blank_comments(text)); bodies = {n.lower(): masked[a:b] for n, a, b in cs_lint._functions(masked)}
        silent = {n for n, b in bodies.items() if n.endswith('sounds') and 'addtoambientsoundsource' not in b.lower()}
        self.assertEqual(silent, set(cs_lint.SILENT_SOUNDS))
        for n, use in cs_lint.SILENT_SOUNDS.items():
            other = re.search(r'(\w+Sounds)\(\);', use[1]).group(1)
            self.assertIn('addtoambientsoundsource', bodies[other.lower()].lower())
        for line in ('function meteorSounds() // for Titan', 'function earthquakeSounds() // for Mercury', 'function stormSounds() // for Temperate'): self.assertIn(line, text)

    # ---- what a replaced callback did
    def test_callback_words(self):
        for head, body, word in ((self.DM, 'player::onAdd(%p)', 'welcome'),
                                 (self.CTF, 'onMissionStart()', 'scoringFreeze'), (self.CTF, 'vehicle::onDestroyed(%a, %b)', 'the kill counts for the score'),
                                 (self.MP, 'vehicle::onDestroyed(%a, %b)', 'kicked the next time'), (self.MP, 'BlueAmmo::trigger::onContact(%t, %v)', 'this pad does nothing'),
                                 (self.MP, 'YellowAmmo::trigger::onLeave(%t, %v)', 'pads with a rest time')):
            got = self.rule('callback-replaced', head + 'function %s\n{\n   $x = 1;\n}\n' % body)[0]
            self.assertIn(word, got); self.assertIn('--own-callback', got); self.assertNotIn('Those no longer run', got)

    @unittest.skipUnless(os.path.isdir(STOCK), 'the stock scripts are not here')
    def test_callback_table_names_real_functions(self):
        for lib, names in cs_lint.CALLBACK_DID.items():
            text = cs_lint.read(os.path.join(self.STOCK, cs_lint.STOCK_FILE_NAMES[lib])).lower()
            for n in names: self.assertRegex(text, r'function %s\(' % re.escape(n), (lib, n))
        text = cs_lint.read(os.path.join(self.STOCK, 'multiplayerStdLib.cs'))
        for lib, sets in cs_lint.LIBRARY_SETS.items():
            top = cs_lint._blank_comments(cs_lint.read(os.path.join(self.STOCK, cs_lint.STOCK_FILE_NAMES[lib])))
            for v, value in sets.items(): self.assertRegex(top, r'(?i)%s = (\$\w+ = )*%s;' % (re.escape(v), re.escape(value)))

    # ---- the old console form and ordinary text
    def test_old_form_needs_a_command_word(self):
        for text in ('editBox "New" "Enter a name" Ted::matListName\n', 'Ted::flymode 1\n', 'set Pref::debrisDetail 0.1\n', 'if test "$1" == ""\n  echo x\nendif\n', 'newServer\n'):
            self.rule('old-console-form', text); self.rule('not-a-script', text, 0)
        for text in ('Read this First\n\nCopy the files into the game folder.\n', 'Test', 'This is your readme file for the maps\n1. unzip\n', "Congrats!  You have the whole pack\n",
                     'If you want the maps, copy them.\n', 'Install: add exec("x.cs"); to autoexec.cs\n'):
            got = lint(text); self.assertTrue(has(got, 'ordinary text') and len(got) == 1, got)
        for text in ('function f( { echo(1); }\n', 'This is a script\nfunction f()\n{\n}\n', 'using System.IO;\nnamespace X\n{\n}\n', 'sayy("x")\n$x = 1;\n'):
            self.assertTrue(has(lint(text), 'E syntax error'), text)

    # ---- the } that is missing
    def test_missing_brace_names_the_function(self):
        got = lint('function a()\n{\n   echo(1);\n}\nfunction b()\n{\n   echo(2);\n\nfunction c()\n{\n   echo(3);\n}\n')[0]
        self.assertIn("function 'b', which begins at line 5, is still open", got); self.assertIn("function 'c' at line 9 begins inside it", got)
        got = lint('function a()\n{\n   if (1)\n   {\n      echo(1);\n}\n')[0]
        self.assertTrue("'a', which begins at line 1" in got and 'begins inside it' not in got, got)
        self.assertIn('the { of line 2 is still open', lint('if ($x)\n{\n   echo(1);\n')[0])

    def test_nothing_behind_the_equals_sign(self):
        got = self.rule('empty-setting', '$server::TimeLimit =\n$server::MassLimit = 0;\n')
        self.assertIn('takes both for one statement', got[0])
        self.rule('empty-setting', '%rules =\n   $a @ "text";\n$x =\n   getDistance(1, 2);\n', 0)
        self.rule('empty-setting', '$a = $b = $c = 200;\n$a = $b =\n   200;\n', 0)
        self.assertIn('Nothing stands behind the = at the end of line 1', lint('$x =\nfunction f() { }\n')[0])

    def test_single_quoted_script_text(self):                 # '...' keeps its backslashes [R, ParserForms 4]
        text = "function f() { schedule('echo(\"a: \", $x @ \"\\\\\" @ $y);echo(\"b\");', 1); }"
        self.assertEqual(self.rule('script-text', text, 0), [])
        self.rule('script-text', 'function f() { schedule("echo(\\"a\\\\\\" @ $y);", 1); }')               # in "..." the two are one, which takes the quote with it
        self.rule('script-text', "function f() { schedule('echo(1)', 1); }")

    def test_set_before_exec(self):
        got = self.rule('set-before-exec', '$killPoints = 5;\n' + self.DM)
        self.assertTrue('it is 3 from then on' in got[0] and 'setRules()' in got[0], got)
        self.rule('set-before-exec', '$padWaitTime = 60;\n' + self.MP)
        self.rule('set-before-exec', self.DM + '$killPoints = 5;\n', 0)
        self.rule('set-before-exec', '$killPoints = 3.0;\n' + self.DM, 0)                                       # the same value
        self.rule('set-before-exec', '$killPoints = 5;\n' + self.DM + 'function onMissionStart() { $killPoints = 5; }', 0)
        self.rule('set-before-exec', '$killPoints = 1;\n' + self.CTF, 0)                                       # stock CTF maps: the library reads it, and does not set it
        for text, n in (('$killPoints = 3;\n', 1), ('$other = 1;\n', 0)):                                       # the library's copy in the map's folder decides
            self.assertEqual(self.folder({'dm_a.cs': '$killPoints = 5;\nexec("DMstdLib.cs");\n', 'DMstdLib.cs': text}, 'dm_a.cs').count('[set-before-exec]'), n)

    @unittest.skipUnless(os.path.isdir(STOCK), 'the stock scripts are not here')
    def test_ctf_kills(self):
        own = self.CTF + 'function vehicle::onDestroyed(%a, %b)\n{\n   %m = getFancyDeathMessage(getHUDName(%a), getHUDName(%b));\n   say(0, 0, %m);\n   MORE\n}\n'
        self.assertIn('genericKills', self.rule('ctf-kills', own.replace('MORE', ''), name='ctf_a.cs')[0])
        self.rule('ctf-kills', own.replace('MORE', '%p.genericKills++;'), 0, name='ctf_a.cs')
        self.rule('ctf-kills', own.replace('MORE', 'my_count(%b);') + 'function my_count(%b) { %b.genericKills = %b.genericKills + 1; }', 0, name='ctf_a.cs')
        own = own.replace('MORE', '')
        self.rule('ctf-kills', own + 'function initScoreBoard()\n{\n   $ScoreBoard::PlayerColumnFunction1 = "getKills";\n   serverInitScoreBoard();\n}\n', 0, name='ctf_a.cs')
        self.rule('ctf-kills', own + 'function getPlayerGenericKills(%p) { return getKills(%p); }', 0, name='ctf_a.cs')
        self.rule('ctf-kills', own.replace('CTFstdLib', 'DMstdLib'), 0, name='dm_a.cs')

    # ---- the repairs
    def test_syntax_repairs(self):
        for bad, good in (('say(0, 1, \x93hello\x94);', 'say(0, 1, "hello");'), ('say(0, 1, \xe2\x80\x9chello\xe2\x80\x9d);', 'say(0, 1, "hello");'), ('echo("hello\x94);', 'echo("hello");'),
                          ('function f(%x) { If (%x) echo(1); }', 'function f(%x) { if (%x) echo(1); }'), ('Function f() { echo(1); }', 'function f() { echo(1); }'),
                          ('say(0, 1, "x", );', 'say(0, 1, "x");'), ('echo(1);;', 'echo(1);'), ('function f()\n{\n   echo(1);\n};\necho(2);', 'function f()\n{\n   echo(1);\n}\necho(2);'),
                          ('echo(1)\necho(2);', 'echo(1);\necho(2);'), ('function f() { return 1 }\necho(1);', 'function f() { return 1; }\necho(1);'), ('$x = .5;', '$x = 0.5;'),
                          ('Pilot P\n{\n   id = 28;\n   skill = 1.0\n   accuracy = 1.0;\n};', 'Pilot P\n{\n   id = 28;\n   skill = 1.0;\n   accuracy = 1.0;\n};'),
                          ('for (%i = 0; %i < 3; ++%i) echo(%i);', 'for (%i = 0; %i < 3; %i++) echo(%i);'), ('$x = $a[1][2];', '$x = $a[1, 2];'), ('$x = $a SPC $b;', '$x = $a @ " " @ $b;'),
                          ('exec("x.cs";\n$x = 1;', 'exec("x.cs");\n$x = 1;'), ('if ($x == 1 { echo(1); }', 'if ($x == 1) { echo(1); }'), ('if ($x); { echo(1); }', 'if ($x) { echo(1); }'),
                          ('/* one\ntwo */\necho(1);', '// /* one\n// two */\necho(1);'), ('echo(1); /* why */\necho(2);', 'echo(1); // /* why */\necho(2);'),
                          ('function f()\n{\n   echo(1);   // one\n\nfunction g()\n{\n   echo(2);\n}\n', 'function f()\n{\n   echo(1);   // one\n}\n\nfunction g()\n{\n   echo(2);\n}\n'),
                          ('function f()\r\n{\r\n   echo(1);\r\n', 'function f()\r\n{\r\n   echo(1);\r\n}\r\n')):
            if '\nskill' in bad or 'Pilot' in bad: self.assertIn(good[:60], self.fixed(bad)[0]); continue
            self.assertEqual(self.fixed(bad)[0], good, bad)

    def test_syntax_that_only_the_author_can_mend(self):
        for text in ('f(g(1, 2);', 'function f()\n{\n   if ($x)\n   {\n      echo(1);\n}\n', 'if ($a == 1) || ($b == 2) echo(1);', 'say(0, 1, Welcome to the server);', 'echo("a"\n"b");', '$x = ;',
                     'say(0, 1, "Welcome to "The_Islands" today");', 'echo(1); /* a */ echo(2);', 'f()\n{\n   echo(1);\n}\n', 'If you want the maps, copy them;\n$x = 1;', 'if ($x);\necho(1);'):
            self.assertEqual(self.fixed(text), (text, []), text)

    def test_repairs_of_warnings(self):
        f = 'function f(%v, %o)\n{\n   LINE\n}\n'
        for bad, good in (('setTeam(%v, IDSTR_TEAM_RED);', 'setTeam(%v, *IDSTR_TEAM_RED);'), ('if (getTeam(%v) == IDSTR_TEAM_BLUE) echo(1);', 'if (getTeam(%v) == *IDSTR_TEAM_BLUE) echo(1);'),
                          ('say(*IDSTR_TEAM_RED, 1, "x");', 'say(IDSTR_TEAM_RED, 1, "x");'), ('if (getTeam(%v == *IDSTR_TEAM_RED)) echo(1);', 'if (getTeam(%v) == *IDSTR_TEAM_RED) echo(1);'),
                          ('%t = getTeam("MissionGroup/a"); echo(%t);', '%t = getTeam(getObjectId("MissionGroup/a")); echo(%t);'), ('if (%v = 5) echo(1);', 'if (%v == 5) echo(1);'),
                          ('if (%v.status = *IDSTR_OBJ_ACTIVE) echo(1);', 'if (%v.status == *IDSTR_OBJ_ACTIVE) echo(1);'), ('if ($Client::InMapView == false) echo(1);', 'if (!$Client::InMapView) echo(1);'),
                          ('schedule("echo(1)", 5);', 'schedule("echo(1);", 5);'), ('schedule("deleteObject(" @ %v @ ")", 5);', 'schedule("deleteObject(" @ %v @ ");", 5);'),
                          ('postAction(%v, IDACTION_ZOOM_ADJ, 0.5);', 'postAction(%v, IDACTION_ZOOM_ADJ, "+0.5");'),
                          ('%t = getTeam(%v); schedule("say(0, 1, " @ %t @ ");", 5);', '%t = getTeam(%v); schedule("say(0, 1, \\"" @ %t @ "\\");", 5);')):
            self.assertEqual(self.fixed(f.replace('LINE', bad))[0], f.replace('LINE', good), bad)
        self.assertEqual(self.fixed('function a::vehicle:onAttacked(%v, %w)\n{\n   echo(1);\n}\n')[0], 'function a::vehicle::onAttacked(%v, %w)\n{\n   echo(1);\n}\n')
        self.assertEqual(self.fixed('$Inet::Master1 = "1.2.3.4:29000";\n', name='master.cs')[0], '$Inet::Master1 = "IP:1.2.3.4:29000";\n')
        self.assertEqual(self.fixed('$teamHittingPenalty = true;\n')[0], '$enableTeamHittingPenalty = true;\n')
        self.assertEqual(self.fixed('function f(%v)\n{\n   %p = playerManager::vehicleIdToPlayerNum(%v);\n   if (%p == 2048) return;\n   echo(%p);\n}\n')[0].count('%p == 0'), 1)
        self.assertEqual(self.fixed('echo(1);\r\nm\xa8')[0], 'echo(1);\r\n')

    def test_scheduled_locals(self):
        call = 'function vehicle::onAttacked(%v, %w)\n{\n   SET\n   schedule("deleteObject(%x);", 5);\n}\n'
        for value, n in (('%x = %v;', 0), ('%x = getObjectId("a");', 1), ('%x = 5;', 1), ('%x = "a b";', 0), ('%x = getTeam(%v);', 0), ('', 0), ('%x = 1; %x = $name;', 0)):
            got, done = self.fixed(call.replace('SET', value))
            self.assertEqual(done, ['schedule-local'] * n, value)
            if n: self.assertIn('schedule("deleteObject(" @ %x @ ");", 5);', got)
        self.assertIn('schedule("deleteObject(" @ %v @ ");", 5);', self.fixed(call.replace('%x', '%v').replace('SET', ''))[0])
        self.assertIn('schedule("say(0, 1, \\"" @ %m @ "\\");", 5);', self.fixed('function f(%m)\n{\n   schedule("say(0, 1, \\"%m\\");", 5);\n}\n')[0])
        self.assertEqual(self.fixed('function f(%m)\n{\n   schedule("say(0, 1, %m);", 5);\n}\n')[1], [])                       # a word needs quotes, a number none
        self.assertEqual(self.fixed(call.replace('deleteObject(%x)', 'deleteObject(%v.marker)').replace('SET', ''))[1], [])     # now, or when the text runs?

    def test_order_freq(self):
        fields = '   skill = 1.0;\r\n   accuracy = 1.0;\r\n   aggressiveness = 1.0;\r\n   activateDist = 500.0;\r\n   deactivateBuff = 200.0;\r\n   targetFreq = 2.0;\r\n' \
                 '   trackFreq = 0.1;\r\n   fireFreq = 0.1;\r\n   LOSFreq = 0.1;   // sees well\r\n'
        got, done = self.fixed('Pilot A\r\n{\r\n   id = 28;\r\n' + fields + '};\r\n')
        self.assertEqual(done, ['pilot-fields']); self.assertIn('// sees well\r\n   orderFreq = 2.0;\r\n};', got)
        self.assertEqual(self.fixed('Pilot A\r\n{\r\n   id = 28;\r\n' + fields.replace('   skill = 1.0;\r\n', '') + '};\r\n')[1], [])       # skill is the author's to say
        self.assertIn('LOSFreq = 0.1; orderFreq = 2.0; };', self.fixed('Pilot A { id = 28; ' + re.sub(r'//[^\r]*|[\r\n]+ *', ' ', fields).strip() + ' };')[0])

    def test_a_repair_that_brings_a_new_finding_is_not_offered(self):
        two = 'function vehicle::onAdd(%v)\n{\n   echo(1);\n}\nfunction vehicle:onAdd(%v)\n{\n   echo(2);\n}\n'
        self.assertEqual(self.fixed(two), (two, []))                              # it would be defined twice
        self.assertEqual(self.fixed('killChannel( , );')[1], [])
        self.assertEqual(self.fixed('function f(%v) { setTeam(%v, IDSTR_TEAM_RED); }   // cs_lint: ok, a test')[1], [])

    def test_fixes_and_fix_on_the_command_line(self):
        text = 'function f(%v)\n{\n   setTeam(%v, IDSTR_TEAM_RED);\n}\n'
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.cs'); write_file(p, text)
            def run(*o):
                out = io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()): code = cs_lint.main(list(o))
                return code, out.getvalue()
            code, got = run('--fixes', p)
            self.assertEqual(code, 0); self.assertIn('3 old: setTeam(%v, IDSTR_TEAM_RED);', got); self.assertIn('new: setTeam(%v, *IDSTR_TEAM_RED);', got); self.assertIn(':3: [team-tag]', got)
            self.assertEqual(json.loads(run('--fixes', '--json', p)[1])[p][0]['changes'], [[3, '   setTeam(%v, IDSTR_TEAM_RED);', '   setTeam(%v, *IDSTR_TEAM_RED);']])
            self.assertEqual(os.listdir(d), ['a.cs'])
            run('--fix', p); run('--fix', p)
            self.assertEqual(sorted(os.listdir(d)), ['a.cs', 'a_fixed.cs', 'a_fixed2.cs']); self.assertEqual(cs_lint.read(p), text)
            self.assertEqual(cs_lint.read(os.path.join(d, 'a_fixed.cs')), text.replace('IDSTR', '*IDSTR'))
            self.assertEqual(run('--fix', d)[0], 2)

    def test_a_repair_that_wakes_a_callback_is_checked_on_the_chain(self):     # the chain is read with the repaired text, not with the file's
        for name in ('player:onAdd(%p)', 'vehicle:onDestroyed(%a, %b)'):       # awake, it would push DMstdLib.cs's aside
            text = self.DM + 'function %s\n{\n   echo(1);\n}\n' % name
            self.assertEqual(self.fixed(text, name='dm_a.cs'), (text, []))
        text = self.DM + 'function vehicle:onArrived(%v, %w)\n{\n   echo(1);\n}\n'
        self.assertEqual(self.fixed(text, name='dm_a.cs'), (text.replace('e:o', 'e::o'), ['single-colon']))

    def test_repairs_that_are_no_longer_certain(self):
        for text in ('%m = "a"\n   getName(%p) @ "c";\n', '%m = "a"\n   %b.name @ "c";\n', '%m = "a"\n   %b[1] @ "c";\n',      # the @ is missing, not the ;
                     '$x = ++$y;\n', 'while (--%i > 0) echo(%i);\n',                                                              # the value counts
                     'say(0, 1, \x93he said \x93no\x94 to me\x94);\n', 'say(0, 1, \x91it\x92s here\x92);\n', 'say(0, 1, "it\x94s here);\n'):    # where does the text end?
            self.assertEqual(self.fixed(text), (text, []), text)
        for bad, good in (('$x = 1\n%v.a.b[2] = 5;\n', '$x = 1;\n%v.a.b[2] = 5;\n'), ('$x = 1\nf(g(1), 2);\n', '$x = 1;\nf(g(1), 2);\n'), ('if ($x) ++$y;\n', 'if ($x) $y++;\n')):
            self.assertEqual(self.fixed(bad)[0], good)
        text = '$Inet::Master1 = " 1.2.3.4:29000";\n'; self.assertEqual(self.fixed(text, name='master.cs')[1], [])

    def test_repairs_are_judged_together(self):              # each alone would do; both would define the callback twice
        text = 'function vehicle:onArrived(%v, %w)\n{\n   echo(1);\n}\nfunction vehicle:::onArrived(%v, %w)\n{\n   echo(2);\n}\n'
        self.assertEqual(self.fixed(text)[1], ['single-colon'])

    def test_a_renamed_command_gets_its_new_name_at_every_call(self):
        self.assertEqual(self.fixed('LSCreate(1);\nlscreate(2);\n')[0], 'LS::Create(1);\nLS::Create(2);\n')
        self.assertEqual(self.fixed('LSCreate(1);\n', '--exe', '1000')[1], [])

    def test_a_script_changed_on_the_disk_is_read_anew(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'dm_a.cs'); write_file(p, self.DM)
            self.assertIsNone(cs_lint.own_callback(cs_lint.loaded(p), 'player::onAdd')['here'])
            write_file(p, self.DM + 'function player::onAdd(%p)\n{\n}\n')
            self.assertEqual(cs_lint.own_callback(cs_lint.loaded(p), 'player::onAdd')['here'], 3)

    def test_repair_tables(self):
        self.assertTrue(set(cs_lint.FIXERS) <= set(cs_lint.RULES))
        self.assertEqual(cs_lint.apply_edits('abcdef', [(1, 2, 'X'), (1, 3, 'Y'), (4, 4, '-')]), 'aXcd-ef')
        self.assertEqual(cs_lint.changed_lines('ab\ncd\nef', [(3, 4, 'X'), (8, 8, '!')]), [(2, 'cd', 'Xd'), (3, 'ef', 'ef!')])

    # ---- the copy of a callback
    @unittest.skipUnless(os.path.isdir(STOCK), 'the stock scripts are not here')
    def test_own_callback(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'dm_a.cs'); write_file(p, self.DM + 'function onMissionStart()\n{\n   marsSounds();\n}\n')
            own = lambda name: cs_lint.own_callback(cs_lint.loaded(p), name)
            got = own('vehicle::ondestroyed()')
            self.assertEqual((got['name'], got['from'], got['here']), ('vehicle::onDestroyed', 'DMstdLib.cs', None))
            self.assertIn('getFancyDeathMessage', got['text']); self.assertTrue(got['text'].startswith('// vehicle::onDestroyed() of DMstdLib.cs')); self.assertIn('// your own lines', got['text'])
            write_file(os.path.join(d, 'dm_b.cs'), cs_lint.read(p) + got['text'])
            out = lint(cs_lint.read(p) + got['text'], name='dm_b.cs'); self.assertEqual(out, [])           # the pasted map has nothing to report
            self.assertIn('leave the function early', own('vehicle::onAdd')['text']); self.assertNotIn('early', own('player::onAdd')['text'])
            self.assertEqual(own('player::onRemove')['from'], 'multiplayerStdLib.cs')
            self.assertEqual((own('onMissionStart')['here'], own('onMissionStart')['from']), (3, 'missionStdLib.cs'))
            none = own('vehicle::onArrived'); self.assertTrue(none['text'] is None and 'replaces nothing' in none['why'])
            out = io.StringIO()
            with contextlib.redirect_stdout(out): code = cs_lint.main(['--own-callback', 'onMissionStart', p])
            self.assertEqual(code, 0); self.assertIn('already stands in dm_a.cs, line 3', out.getvalue())

    def test_own_callback_of_a_library_beside_the_map(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'dm_a.cs'); write_file(p, 'exec("DMstdLib.cs");\nexec("my.cs");\n')
            write_file(os.path.join(d, 'my.cs'), '// mine\nfunction player::onAdd(%p)\n{\n   echo("}");   // }\n}\nfunction g() { }\n')
            got = cs_lint.own_callback(cs_lint.loaded(p), 'player::onAdd')
            self.assertEqual(got['from'], 'my.cs'); self.assertIn('function player::onAdd(%p)\n{\n   echo("}");   // }\n\n   // your own lines from here on\n}\n', got['text'])

    def test_own_callback_without_the_text(self):
        table = next((p for p in (os.path.join(HERE, 'stock_functions.csv'), os.path.join(ROOT, '.claude', 'skills', 'starsiege-cs-scripting', 'scripts', 'stock_functions.csv')) if os.path.isfile(p)), '')
        if not os.path.isfile(table): self.skipTest('no table')
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'dm_a.cs'); write_file(p, self.DM)
            got = cs_lint.own_callback(cs_lint.loaded(p, '--no-defaults', '--lib', table), 'player::onAdd')
            self.assertTrue(got['text'] is None and '--lib' in got['why'] and got['from'] == 'DMstdLib.cs', got)


class Version18(unittest.TestCase):
    """The rules of 1.8: what ended the stock game 1.004 in runs; and which replaced callbacks make no difference."""
    MP, DM = Version17.MP, Version17.DM
    rule, folder = Version17.rule, Version17.folder

    def test_fov(self):
        self.assertIn('ends the game', self.rule('fov', 'function f() { fov(68); }')[0])
        self.rule('fov', 'function f() { schedule("fov(90);", 5); }'); self.rule('fov', 'function f() { FOV($wide); }')
        self.rule('fov', '// fov(68);\nfunction f() { echo("fov(68);"); %x.fov = 5; }', 0)
        self.rule('fov', 'function fov(%n) { echo(%n); }\nfunction f() { fov(68); }', 0)                    # one of its own
        self.rule('fov', 'function f() { fov(_($client::fov, 68)); }', 0)                                    # Nova_Lib.cs: memstar's own fov()
        self.rule('fov', 'function f() { fov(68); }', 0, '--allow', 'fov')
        self.rule('fov', 'function f() { fov(68); } // cs_lint: ok, a test', 0)
        self.assertIn('from build 55 on', self.rule('fov', 'function f() { fov(68); }', 1, '--exe', 'improved')[0])

    def test_a_call_put_together(self):
        self.rule('fov', 'function f(%n) { schedule("fov(" @ %n @ ");", 5); }')
        self.rule('anim-number', 'function f(%s) { schedule("playAnimSequence(" @ %s @ ", 0, true);", 2); }', 0)          # as the C&D maps
        self.rule('anim-number', 'function f(%s, %n) { schedule("playAnimSequence(" @ %s @ ", 1" @ %n @ ");", 2); }', 0)

    def test_turret_owner(self):
        make = 'function f(%v, %x)\n{\n   %t = newObject("a", CLASS);\n   setTurretOwner(%t, %v);\n}\n'
        got = self.rule('turret-owner', make.replace('CLASS', 'Herc, 10'))[0]
        self.assertTrue('this is a Herc' in got and 'setHercOwner()' in got, got)
        self.assertNotIn('setHercOwner', self.rule('turret-owner', make.replace('CLASS', 'StaticShape, "a.dts"'))[0])
        self.rule('turret-owner', make.replace('CLASS', 'Turret, 1'), 0); self.rule('turret-owner', make.replace('CLASS', 'SimGroup'), 0)     # Gen. Raven's maps give it a group
        self.rule('turret-owner', make.replace('CLASS', 'Herc, 10').replace('setTurretOwner(%t', 'setTurretOwner(%x'), 0)                        # not known what it is
        self.rule('turret-owner', 'function f(%k)\n{\n   setTurretOwner($turret1, %k);\n   setTurretOwner(%k.turgroup, %k);\n}\n', 0)

    def test_text_of_4096(self):
        for n, hits in ((4095, 0), (4096, 1), (5000, 1)):
            for text in ('$x = "%s";' % ('a' * n), "$x = '%s';" % ('a' * n), '//%s\n$x = 1;' % ('a' * (n - 2)), '$y = 1;\r\n   //%s\r\n$x = 1;' % ('a' * (n - 2))):
                self.rule('text-4096', text, hits)
        self.rule('text-4096', '$x = "%s" @ "%s";' % ('a' * 3000, 'b' * 3000), 0)                             # two pieces
        self.rule('text-4096', '$x = ;\n$y = "%s";' % ('a' * 5000), 0)                                        # below the syntax error: never read
        self.assertIn('4096 characters', self.rule('text-4096', '$y = 1;\n$x = "%s";' % ('a' * 4096))[0])
        self.assertEqual([l for l in lint('$x = "%s";' % ('a' * 5000)) if l.startswith('E')], [])

    def test_object_name_of_256(self):
        self.rule('object-name-long', 'function f() { %o = getObjectId("MissionGroup/' + 'a' * 250 + '"); return %o; }')
        self.rule('object-name-long', 'function f(%o) { addToSet(%o, "' + 'a' * 200 + '" @ %o @ "' + 'b' * 56 + '"); }')
        self.rule('object-name-long', 'function f() { deleteObject("' + 'a' * 255 + '"); }', 0)
        self.rule('object-name-long', 'function f(%v) { setTeam(%v, "' + 'a' * 300 + '"); say(0, 0, "' + 'a' * 300 + '"); }', 0)     # not the object's name

    def test_anim_number(self):
        call = 'function f(%%s) { playAnimSequence(%%s, %s, true); }'
        self.assertIn('give false', self.rule('anim-number', call % '-1')[0])
        for n in ('12', '15', '99999999', '"40"'): self.assertIn('no shape of the game goes past 11', self.rule('anim-number', call % n)[0])
        for n in ('0', '2', '11', '0.0', '0.5', 'true', 'Sequence01', '%s', '$n'): self.rule('anim-number', call % n, 0)     # 2: Arctic_Infiltration.cs; true: SandWar.cs; Sequence01: Canyon_Crusade_SE.cs
        self.rule('anim-number', 'function f(%s) { schedule("playAnimSequence(" @ %s @ ", 15);", 2); }')

    def test_death_messages(self):
        for bad in ('$deathMessage::activeCount = 0;', '$deathMessage::genericCount = "0";', 'deleteVariables("$deathMessage*");'): self.rule('death-messages', bad)
        for ok in ('$deathMessage::activeCount = 18;', '$deathMessage::activeCount = 0;\n$deathMessage::activeCount = 2;', 'deleteVariables("$deathMessage*");\n$deathMessage::genericCount = 1;',
                   'deleteVariables($deathPoints);', self.DM + 'function f(%a) { say(0, 0, getFancyDeathMessage(%a, %a)); }'): self.rule('death-messages', ok, 0)

    def test_death_messages_set_again(self):
        zero, wipe = '$deathMessage::activeCount = 0;\n', 'deleteVariables("$deathMessage*");\n'
        for ok in (zero + '$deathMessage::active[$deathMessage::activeCount] = "x";\n$deathMessage::activeCount++;', zero + '$deathMessage::activeCount += 1;', wipe + 'exec("deathMessages.cs");',
                   zero + 'exec("my_deaths.cs");', wipe + 'exec($file);', 'function getFancyDeathMessage(%a, %b) { return %a; }\n' + zero): self.rule('death-messages', ok, 0)
        for bad in ('exec("deathMessages.cs");\n' + wipe, zero + 'exec("multiplayerStdLib.cs");', '// exec("deathMessages.cs");\n' + zero): self.rule('death-messages', bad)
        self.assertNotIn('[death-messages]', self.folder({'a.cs': 'exec("b.cs");\n' + zero, 'b.cs': 'function add() { $deathMessage::activeCount++; }\n'}, 'a.cs'))

    def test_a_function_of_the_commands_name(self):
        self.rule('anim-number', 'function playAnimSequence(%s, %n) { echo(%n); }\nfunction f(%s) { playAnimSequence(%s, 40); }', 0)
        self.rule('turret-owner', 'function setTurretOwner(%t, %o) { echo(%o); }\nfunction f(%v) { %t = newObject("a", Herc, 10); setTurretOwner(%t, %v); }', 0)

    def test_death_messages_on_the_chain(self):
        files = {'dm_a.cs': 'function f(%a) { say(0, 0, getFancyDeathMessage(%a, %a)); }\n'}
        with tempfile.TemporaryDirectory() as top:
            for start, n in (('exec("show.cs");\n', 1), ('exec("show.cs");\nexec( "deathMessages.cs" );\n', 0), ('// exec("deathMessages.cs");\nexec("show.cs");\n', 1),
                             ('exec("not_at_hand.cs");\n', 0), ('$deathMessage::genericCount = 1;\n', 0)):
                d = tempfile.mkdtemp(dir=top); write_file(os.path.join(d, 'console.cs'), start)
                self.assertEqual(self.folder(files, 'dm_a.cs', '--lib', d).count('[death-messages]'), n, start)

    def test_a_callback_that_makes_no_difference(self):
        f = 'function %s\n{\n   $x = 1;\n}\n'
        no, yes = '$server::TeamPlay = false;\n', '$server::TeamPlay = true;\n'
        for text, word in ((self.MP + f % 'player::onRemove(%p)', 'nobody in the game sees a difference'), (self.MP + f % 'ZenAll::trigger::onLeave(%t, %v)', 'this kind of pad has none'),
                           (self.MP + f % 'vehicle::onAttacked(%a, %b)', 'which this map does not set'), (no + self.MP + f % 'vehicle::onDestroyed(%a, %b)', 'only in team play'),
                           (yes + self.DM + f % 'vehicle::onAdd(%v)', 'without teams'), (no + self.DM + f % 'vehicle::onAdd(%v)', 'every player there already')):
            self.rule('callback-replaced', text, 0, '--strict'); self.rule('callback-harmless', text, 0)
            self.assertIn(word, self.rule('callback-harmless', text, 1, '--strict')[0])
        for text in ('$enableTeamHittingPenalty = true;\n' + self.MP + f % 'vehicle::onAttacked(%a, %b)', self.MP + f % 'vehicle::onDestroyed(%a, %b)',
                     yes + self.MP + f % 'vehicle::onDestroyed(%a, %b)', no + '$server::AllowTeamPlay = true;\n' + self.MP + f % 'vehicle::onDestroyed(%a, %b)',
                     self.MP + 'function ZenHeal::trigger::onContact(%t, %v) { Zen::work(%t, %v, 100, 0, 60, true); }\n' + f % 'ZenHeal::trigger::onLeave(%t, %v)'):    # a rest time of its own
            self.rule('callback-replaced', text); self.rule('callback-harmless', text, 0, '--strict')

    def test_a_callback_that_hands_on_to_a_library_not_at_hand(self):     # the DUEL_ maps: vehicle::onDestroyed() only calls duelVehicle::onDestroyed()
        text = self.MP + 'exec("duelLib.cs");\nfunction vehicle::onDestroyed(%a, %b)\n{\n   duelVehicle::onDestroyed(%a, %b);\n}\n'
        self.assertNotIn('[callback-replaced]', self.folder({'a.cs': text}, 'a.cs'))
        self.assertIn('[callback-replaced]', self.folder({'a.cs': text, 'duelLib.cs': 'function duelVehicle::onDestroyed(%a, %b)\n{\n   $n++;\n}\n'}, 'a.cs'))

    def test_what_a_community_librarys_callback_did(self):
        lib = 'function vehicle::onArrived(%v, %w)\n{\n   my_count(%v);\n   say(0, 0, "x");\n}\nfunction my_count(%v)\n{\n   %v.laps = %v.laps + 1;\n   healObject(%v, 100);\n}\n'
        got = self.folder({'a.cs': self.MP + 'exec("my.cs");\nfunction vehicle::onArrived(%v, %w)\n{\n   $x = 1;\n}\n', 'my.cs': lib}, 'a.cs')
        self.assertIn('no longer happens on this map: it writes to the chat, it repairs or damages a vehicle, it counts .laps. To keep it', got)



class Version19(unittest.TestCase):
    """The rules of 1.9: a % left out in an index or before a dot, a walk that deletes, randomTransport(), and the paths a script makes itself."""
    rule, folder = Version17.rule, Version17.folder

    def test_bare_index(self):                                 # ^TFW^ Wilzuun's min()
        text = 'function f(%n0, %n1)\n{\n   for (%count = 0; %count < 2; %count = %count + 1)\n      if (%n[count] != "")\n         $x = 1;\n}\n'
        got = self.rule('bare-index', text)[0]
        self.assertTrue(got.startswith('W %n[count]') and 'Write %n[%count]' in got, got)
        self.rule('bare-index', text.replace('[count]', '[%count]'), 0)
        self.rule('bare-index', text.replace('%count = %count + 1', '%count++'))
        self.rule('bare-index', 'function f(%id) { $x = $list[%id]; $y = $list[id]; }')                  # the same array with %id
        self.rule('bare-index', 'function f(%p, %i) { %x = %p.item[%i]; %y = %p.item[i]; }')

    def test_bare_index_that_is_a_key(self):
        for ok in ('function f(%w, %s) { %palette = $worldTypes[%w, palette, %s]; }',                       # stock newMission.cs
                   'function f(%v) { for (%i = 0; %i < $list[count]; %i++) echo($list[%i]); }',
                   'function f() { $list[count] = 0; for (%count = 0; %count < 5; %count++) $list[%count] = 1; echo($list[count]); }',     # an entry of its own
                   'function f() { for (%count = 0; %count < 5; %count++) $list[%count] = $size[red]; }',
                   'function f(%red) { $x = $cost[red]; }',                                                  # nothing shows that %red was meant
                   'function f() { say(0, 0, "%n[count]"); %count++; }  // %n[count]'): self.rule('bare-index', ok, 0)

    def test_bare_dot(self):
        got = self.rule('bare-dot', 'function f(%player) { return floor($base + (player.aiCount / $mod)); }')[0]
        self.assertIn('Write %player.aiCount', got)
        self.rule('bare-dot', 'function f() { %v = newObject("a", Herc, 1); v.team = 1; v.x = 2; }')        # told once
        self.rule('bare-dot', 'function f() { %v = $x; Player.x = %v; }', 0)                                # no %player here

    def test_bare_dot_that_is_an_object(self):
        for ok in ('function f(%player) { return %player.kills; }', 'function f(%player, %v) { return %v.player.kills; }',
                   'function f(%base) { newObject("base", SimGroup); base.x = %base; }', 'Pilot Farmer { id = 28; };\nfunction f(%farmer) { Farmer.name = %farmer; }',
                   'function f(%o, %ship) { renameObject(%o, "ship"); ship.x = 1; }', 'function f(%player) { say(0, 0, "player.kills"); }  // player.kills'):
            self.rule('bare-dot', ok, 0)

    WALK = 'function f(%g)\n{\n   %v = getNextObject(%g, 0);\n   while (%v != 0)\n   {\n      BODY\n      %v = getNextObject(%g, %v);\n   }\n   return %n;\n}\n'

    def test_delete_walk(self):
        got = self.rule('delete-walk', self.WALK.replace('BODY', 'if (isGroupDestroyed(%v)) deleteObject(%v); else %n++;'))[0]
        self.assertIn('first object again', got); self.assertIn('%n is counted again', got)
        for body in ('%n++; if (isGroupDestroyed(%v)) { deleteObject(%v); }', 'if (isGroupDestroyed(%v)) deleteObject(%v); else healObject(%v, 100);',
                     'if (isGroupDestroyed(%v)) deleteObject(%v); else %n = %n + 1;', 'if (isGroupDestroyed(%v)) deleteObject(%v); else $alive[getTeam(%v)]++;'):
            self.rule('delete-walk', self.WALK.replace('BODY', body))
        self.rule('delete-walk', 'function f(%g) { for (%v = getNextObject(%g, 0); %v != 0; %v = getNextObject(%g, %v)) { if (%v.old) deleteObject(%v); else %n++; } return %n; }')
        self.rule('delete-walk', 'function f(%g) { while (%v = getNextObject(%g, %v)) { if (%v.old) deleteObject(%v); else %n++; } return %n; }')

    def test_delete_walk_that_works(self):
        for body in ('deleteObject(%v);', '%n++; deleteObject(%v);',                                      # DM_MonteCarlo.cs, the Nightfall maps: everything goes
                     'if (%v.old) deleteObject(%v);', '%count++; if (%v.old) deleteObject(%v);',        # nothing that shows is done with the others
                     'if (%v.old) { deleteObject(%v); return %n; } %n++;', 'if (%v.old) { deleteObject(%v); break; } else %n++;',
                     'if (%v.old) { deleteObject(%v); %v = 0; } else %n++;', 'if (%v.old) { %old[%k] = %v; %k++; } else %n++;', 'if (%v.old) deleteObject(%v.pad); else %n++;'):
            self.rule('delete-walk', self.WALK.replace('BODY', body), 0)
        for body in ('if (%v.old) { deleteObject(%v); } else { %n++; deleteObject(%v); }', '%n++; if (%v.old) deleteObject(%v); else deleteObject(%v);',     # each branch deletes
                     '%n++; if (%v.a) deleteObject(%v); else if (%v.b) deleteObject(%v); else deleteObject(%v);'):
            self.rule('delete-walk', self.WALK.replace('BODY', body), 0)
        for body in ('%i++; if (%i > 200) return; if (%v.old) deleteObject(%v);', '%n = %n + 1; if (%v.old) deleteObject(%v);'):       # a count that is only a limit, or is never read
            self.rule('delete-walk', self.WALK.replace('BODY', body).replace('   return %n;', '').replace('while (%v != 0)', 'while (%v != 0 && %i < 300)').replace('{\n', '{\n   %i = 0; %n = 0;\n', 1), 0)
        self.rule('delete-walk', self.WALK.replace('BODY', '%n++; if (%n > 200) return; if (%v.old) deleteObject(%v);'))                 # a limit, and handed back
        self.rule('delete-walk', self.WALK.replace('BODY', 'if (%v.a) deleteObject(%v); else if (%v.b) deleteObject(%v); else %n++;'))
        self.rule('delete-walk', 'function onMissionEnd() { for (%i = getNextObject("MissionCleanup", 0); %i != 0; %i = getNextObject("MissionCleanup", 0)) deleteObject(%i); }', 0)
        self.rule('delete-walk', 'function f(%g) { while (%v != 0) { %next = getNextObject(%g, %v); if (%v.old) deleteObject(%v); else %n++; %v = %next; } return %n; }', 0)

    def test_random_transport(self):
        call = 'exec("multiplayerStdLib.cs");\nfunction f(%%v, %%x) { randomTransport(%s); }\n'
        got = self.rule('random-transport', call % '%v, -104, 48, 273, -84, 68, 273')[0]                     # a beta's CTF_Balance_of_Power.cs
        self.assertTrue(got.endswith('Leave the two heights out: randomTransport(%v, -104, 48, -84, 68) [random-transport]'), got)
        self.assertIn('[S; read, not run]', got)
        self.assertIn('the third value is x2', self.rule('random-transport', call % '%v, -650, -950, 500')[0])     # TDM_Colosseum.cs
        self.rule('random-transport', call % '%v, 582'); self.rule('random-transport', call % '%v, 1, 2, 3, 4, 5')
        for ok in ('%v, 1, 2, 3, 4', '%v, %x, -591, %x, -591', '%v, 2800, 1055, 2800'): self.rule('random-transport', call % ok, 0)     # the last ends at 2800, 1055: CraterBase.cs
        self.rule('random-transport', call % '%v, 965, 842, 750', 0)                                      # randomInt() with the end below the beginning gives the beginning: TDM_Colosseum.cs
        self.rule('random-transport', call % '%v, 965, -842, 750'); self.rule('random-transport', call % '%v, 965, 842, 990'); self.rule('random-transport', call % '%v, %x, -591, %x')
        self.rule('random-transport', 'function f(%v) { schedule("randomTransport(" @ %v @ ", 1, 2, 3, 4, 5, 6);", 2); schedule("randomTransport(" @ %v @ ", 1, 2, 3, 4);", 2); }')

    def test_random_transport_of_the_scripts_own(self):
        seven = 'function randomTransport(%o, %x1, %y1, %z1, %x2, %y2, %z2) { setPosition(%o, %x1, %y1, %z1); }\n'
        use = 'function f(%v) { randomTransport(%v, 1, 2, 3, 4, 5, 6); }\n'
        self.rule('random-transport', seven + use, 0)
        self.assertNotIn('[random-transport]', self.folder({'a.cs': 'exec("multiplayerStdLib.cs");\n' + use, 'multiplayerStdLib.cs': seven}, 'a.cs'))     # a beta's folder
        self.assertIn('[random-transport]', self.folder({'a.cs': 'exec("multiplayerStdLib.cs");\n' + use, 'other.cs': seven}, 'a.cs'))

    MIS = os.path.join(ROOT, 'game_missions', 'retail', 'multiplayer', 'DM_City_on_the_Edge.mis')

    @unittest.skipUnless(os.path.isfile(MIS), 'stock missions not present')
    def test_paths_the_script_makes(self):
        def paths(text, n): return self.rule('mission-path', text, n, '--mis', self.MIS)
        use = 'function go() { order("MissionGroup/squad1", HoldFire, true); }\n'
        self.assertIn('is not in DM_City_on_the_Edge.mis', paths(use, 1)[0])
        for make in ('%g = newObject("squad1", SimGroup); addToSet("MissionGroup", %g);', 'addToSet("MissionGroup", newObject(squad1, SimGroup));',
                     'newObject("squad1", SimGroup); addToSet(MissionGroup, squad1);', '$g = newObject("Squad1", SimGroup); addToSet("MissionGroup", $g);',
                     '%g = newObject("squad" @ %i, SimGroup); addToSet("MissionGroup", %g);', '%n = "squad" @ 1; %g = newObject(%n, SimGroup); addToSet("MissionGroup", %g);',
                     '%g = newObject(strcat("squad", %i), "SimGroup"); addToSet(getObjectId("MissionGroup"), %g);', '%g.a = newObject("squad1", SimGroup); addToSet("MissionGroup", %g.a);'):
            paths('function make(%i) { ' + make + ' }\n' + use, 0)
        paths('function make() { %g = newObject("squad1", SimGroup); addToSet("MissionCleanup", %g); }\n' + use, 1)          # not in MissionGroup
        paths('function make() { %g = newObject("squad1", SimGroup); }\n' + use, 1)                                         # put nowhere
        self.assertIn('the script makes no object of that path', paths('function make() { %g = newObject("squad2", SimGroup); addToSet("MissionGroup", %g); }\n' + use, 1)[0])
        paths('function make(%v) { addToSet("MissionGroup", %v); }\n' + use, 1)                                             # something, of which nothing shows that it is this group

    @unittest.skipUnless(os.path.isfile(MIS), 'stock missions not present')
    def test_paths_in_groups_and_through_functions(self):
        def paths(text, n): return self.rule('mission-path', text, n, '--mis', self.MIS)
        use = 'function go() { order("MissionGroup/base/squad1/lead", HoldFire, true); order("MissionGroup/base", HoldFire, true); }\n'
        inner = 'function make() { %b = newObject("base", SimGroup); addToSet("MissionGroup", %b); %g = newObject("squad1", SimGroup); addToSet(PLACE, %g); %v = newObject("lead", Herc, 1); addToSet(%g, %v); }\n'
        for place in ('%b', '"MissionGroup/base"', '"MissionGroup\\\\base"', '"base"', '"MissionGroup/" @ "base"'): paths(inner.replace('PLACE', place) + use, 0)
        paths(inner.replace('PLACE', '"MissionGroup/camp"') + use, 0)                       # in another group, but what lies below a group the script makes is not judged
        paths(inner.replace('%b = newObject("base", SimGroup); addToSet("MissionGroup", %b);', '').replace('PLACE', '"MissionGroup/camp"') + use, 2)
        help = 'function mk(%name, %in) { %g = newObject(%name, SimGroup); addToSet(%in, %g); return %g; }\n'
        paths(help + 'function make() { %b = mk("base", "MissionGroup"); mk("squad1", %b); }\n' + use, 0)
        paths(help + 'function make() { mk("bases", "MissionGroup"); }\nfunction go() { order("MissionGroup/base1", HoldFire, true); }\n', 1)
        paths('function mk(%n) { return newObject(%n, SimGroup); }\nfunction make() { %g = mk("base"); addToSet("MissionGroup", %g); }\nfunction go() { order("MissionGroup/base", Clear); order("MissionGroup/camp", Clear); }\n', 1)
        paths('function make() { %x = "a" @ %x; %g = newObject(%x, SimGroup); addToSet(%g, %g); addToSet("MissionGroup", %g); }\nfunction go() { order("MissionGroup/aa", Clear); order("MissionGroup/zed", Clear); }\n', 1)     # made from itself: it ends; every name begins with a
        paths('function make() { %v = newObject("Hotel", Tank, 71); addToSet("MissionGroup/City/Hotel", %v); }\nfunction go() { order("MissionGroup/City/Hotel/Hotel", Clear); }\n', 0)     # MTC_Into_Thick_Air.cs names them so

    @unittest.skipUnless(os.path.isfile(MIS), 'stock missions not present')
    def test_paths_a_library_makes(self):
        files = {'a.cs': 'exec("myLib.cs");\nfunction go() { order("MissionGroup/my_ships", HoldFire, true); }\n',
                 'myLib.cs': 'function my_make() { $my_g = newObject("my_ships", SimGroup); addToSet("MissionGroup", $my_g); }\n'}
        self.assertNotIn('[mission-path]', self.folder(files, 'a.cs', '--mis', self.MIS))
        self.assertIn('[mission-path]', self.folder(dict(files, **{'myLib.cs': '$x = 1;\n'}), 'a.cs', '--mis', self.MIS))
        go = 'function go() { order("MissionGroup/NAME", HoldFire, true); }\n'                      # the map and its library are read as one text
        mk = 'function my_mk(%n) { %g = newObject(%n, SimGroup); addToSet("MissionGroup", %g); }\nfunction my_own() { my_mk("other"); }\n'
        for name, found in (('my_ships', False), ('my_shisp', True)):
            got = self.folder({'a.cs': 'exec("myLib.cs");\nfunction make() { my_mk("my_ships"); }\n' + go.replace('NAME', name), 'myLib.cs': mk}, 'a.cs', '--mis', self.MIS)
            self.assertEqual('[mission-path]' in got, found, got)
        for lib, put in (('function my_g() { return newObject("my_ships", SimGroup); }\n', 'my_g()'), ('function my_g() { $my_g = newObject("my_ships", SimGroup); }\n', '$my_g')):
            self.assertNotIn('[mission-path]', self.folder({'a.cs': 'exec("myLib.cs");\nfunction make() { addToSet("MissionGroup", %s); }\n' % put + go.replace('NAME', 'my_ships'),
                                                            'myLib.cs': lib}, 'a.cs', '--mis', self.MIS))

    @unittest.skipUnless(os.path.isfile(MIS), 'stock missions not present')
    def test_paths_of_groups_kept_in_an_array(self):
        def paths(make, n): return self.rule('mission-path', 'function make(%i) { ' + make + ' }\nfunction go() { order("MissionGroup/squad1", HoldFire, true); }\n', n, '--mis', self.MIS)
        for a in ('$g[%k]', '%g[%k]', '$g[%k, a]'):
            paths('for (%%k = 0; %%k < 3; %%k++) { %s = newObject("squad" @ %%k, SimGroup); addToSet("MissionGroup", %s); }' % (a, a), 0)
            paths('for (%%k = 0; %%k < 3; %%k++) { %s = newObject("camp" @ %%k, SimGroup); addToSet("MissionGroup", %s); }' % (a, a), 1)
        paths('addToSet("MissionGroup", $g[1]);', 1)
        paths('%g = newObject("x", SimGroup); renameObject(%g, "squad" @ %i); addToSet("MissionGroup", %g);', 0)
        paths('%g = newObject("x", SimGroup); renameObject(%i, "squad1"); addToSet("MissionGroup", %g);', 1)        # another object got the name


if __name__ == '__main__':
    unittest.main(verbosity=1)
