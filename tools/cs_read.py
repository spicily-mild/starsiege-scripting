#!/usr/bin/env python3
"""Read a Starsiege script the way the game loads it, and print what is in effect. Standard library only.

usage:  python -I cs_read.py FILE.cs [--lib DIR|FILE.cs]... [--server Server_X.cs] [--function NAME] [--all] [--as KIND]
                             [--no-defaults]

Run it before changing, reviewing or describing a script. Most scripts it is given are map scripts, and the seven parts
below are written for one. The kind of the file is told first, from its content and its name, because it decides when the
game runs it. A file that is no map or mission script gets a KIND line under its title, and is read where that kind runs:
a server file (Server_*.cs) once at the start of a dedicated server, before server.cs and before every map; a start-up
script, a data file, a string table where console.cs and datLoad.cs exec it; a key map, a client script, a campaign.cs
after the start of the game, on no mission's chain. "KIND: not known" says that the file does not tell: it is then read
as if loadMission() exec'd it, and the reading says so. It answers from the files themselves:

  1. What the map is meant for: the beginning of its file name, the author's comments at its head, its own
     setGameInfo("... GAME TYPE: ...") and welcome lines, its team settings.
  2. The order of execution, which decides everything: at game start console.cs and every file it execs (the string
     tables, squadActions.cs, stdlib.cs, datLoad.cs, a dedicated server's own file and server.cs ...); then, for every
     mission, loadMission() in stdlib.cs: missionStdLib.cs, its call of setAllowedItems(), the map script and the
     libraries the map execs, each exec() loading its file at that point; and last the calls loadMission() makes:
     onMissionPreLoad(), initScoreBoard(), onMissionLoad(). A file is looked for in the map's own folder, then among
     the --lib files, then in the --lib folders (the game's unpacked scripts); a stock script that is not at hand is known by its function names and
     what each calls (stock_functions.csv), whatever --lib gives. A definition inside an if/else block of console.cs is
     listed with its condition; with --server, the branch a dedicated server does not run is left out.
  3. What the map inherits: a map is the last link of that chain. Every function a library or a stock script defined
     before it is its own to call, and to be called by the game, unless the map defines the name again. A simple DM_
     map defines no scoreboard: it has DMstdLib.cs's.
  4. The map's own functions: which replace a definition loaded earlier, which are lost to a later exec(), which sit
     in or below the statement that holds a file's first syntax error (the game defines none of it).
  5. The callbacks the game and the libraries call, each with the file whose definition is in effect.
  6. The scoreboard: the initScoreBoard() in effect, its column table (each layout it sets), and for every column the
     function it names: where that function is defined, its body, the functions it calls, and where the values it
     returns are raised and set.
  7. What is outside the chain: names called or named as columns that no loaded file defines and that are no command;
     exec'd files that are not at hand.

  --function NAME   everything about one function: every definition in load order, the one in effect with its body,
                    what it calls and who calls it
  --all             list every function of the map's own files, not only those that replace or are replaced
  --lib DIR         a folder with the game's scripts (unpacked scripts.vol, the multiplayer folder); may be repeated
  --lib FILE.cs     one library file that is not in the map's folder: read where the chain execs it by its name, as a
                    file of the map's own (a file with a stock script's name is read as that stock script); may be
                    repeated. The stock folder is still found beside this script unless a --lib DIR is given
  --server FILE     a dedicated server's own file (Server_*.cs): loaded at game start, before any mission
  --as KIND         read the file as this kind, whatever its content says: map, server, library or client
  --no-defaults     do not look for the tables and the stock folder beside this script

It reads; it judges nothing. cs_lint.py is the checker.
"""
import argparse, csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cs_lint  # noqa: E402

# What stock console.cs execs at game start, in its order, when console.cs itself is not at hand (the string tables, which
# define no function, left out) [S, console.cs]; then stock loadMission() execs missionStdLib.cs and the map [S, stdlib.cs].
START = ('3DHardwareCard.cs', 'keyboardSetup.cs', 'show.cs', 'deathMessages.cs', 'censor.cs', 'squadActions.cs', 'cdAudioTracks.cs',
         'repath.cs', 'stdlib.cs', 'sound.cs', 'quickchat.cs', 'master.cs', 'datLoad.cs', 'server.cs', 'easyCamera.cs',
         'actionTable.cs')
CLIENT_ONLY = ('sound.cs', 'easycamera.cs', 'actiontable.cs')     # in the branch of console.cs a dedicated server does not run [S]
STOCK_NAMES = {n.lower() for n in START} | {'console.cs', 'missionstdlib.cs', 'multiplayerstdlib.cs', 'dmstdlib.cs', 'ctfstdlib.cs'}
# A console.cs that is not Dynamix's: the community server package SSP 7-1-2021 ships one that adds exec("nocd.cs") (and
# comments out two checks), so its line numbers from the nocd.cs exec on are 3 to 5 above stock 1.004's.
NOT_STOCK_CONSOLE = {'11cc1beaed9584dddcb3b69e5b8c408cb150a75b9dfc43743f0536edf873da5c':
                     'the community server package SSP 7-1-2021\'s console.cs, not stock: it adds exec("nocd.cs"); stock 1.004\'s '
                     'console.cs execs master.cs at line 177, datLoad.cs at 185, the server file at 202 and server.cs at 214'}
CACHE = {}
STOCK_CALLS = {}    # (stock file, lower-case function name) -> the names its body calls (stock_functions.csv, column calls)
KEYWORDS = {'if', 'else', 'while', 'for', 'return', 'function', 'break', 'continue'}
PREFIXES = {'dm': 'deathmatch (stock DMstdLib.cs)', 'ctf': 'capture the flag (stock CTFstdLib.cs)', 'war': 'War (stock WAR_Martian_Standoff.cs)',
            'tdm': 'team deathmatch', 'c&d': 'Command & Destroy (Gen. Raven)', 'race': 'NASHERC racing', 'ov': 'Overrun (OVStdLib.cs)',
            'duel': 'duel (duelStdLib.cs)', 'cnh': 'C&H (CnHStdLib.cs)', 'cvh': 'Cybrid vs. Human', 'h&s': 'Hide & Seek', 'ftag': 'Flag Tag',
            'pb': 'PaintBall', 'koth': 'King-of-the-Hill'}
# The callbacks the game and stock loadMission() call by name. The <kind>::<event> names are every event the engine calls
# for a vehicle, structure, turret, trigger and player (cs_lint.EVENTS, from the exe's callback tables [E] and the stock
# libraries' definitions [S]; the .cs skill's section 4), in the order the skill's table names them.
# Left out on purpose: the hooks the game calls on a client, such as onCinematicStart() (a client's drop [R, 1.003r]; the
# .cs skill's section 7): this list is read on a map's chain, which the server runs.
PLAIN_CALLBACKS = ('setDefaultMissionOptions', 'setAllowedItems', 'onMissionPreLoad', 'initScoreBoard', 'onMissionLoad', 'onMissionStart',
                   'onMissionEnd', 'onSPClientInit', 'setRules', 'getPlayerScore', 'getTeamScore', 'player::onAdd', 'player::onRemove',
                   'vehicle::onAdd', 'vehicle::onDestroyed', 'vehicle::onAttacked', 'vehicle::onScan', 'vehicle::onTargeted',
                   'vehicle::onSpot', 'vehicle::onArrived', 'vehicle::onNewLeader', 'vehicle::onDisabled', 'vehicle::onEnabled',
                   'vehicle::onNewTarget', 'vehicle::onAction', 'vehicle::onMessage',
                   'structure::onAdd', 'structure::onAttacked', 'structure::onDestroyed', 'structure::onScan', 'structure::onDisabled',
                   'structure::onEnabled', 'turret::onAdd', 'turret::onAttacked', 'turret::onDestroyed', 'turret::onDisabled',
                   'turret::onEnabled', 'trigger::onEnter', 'trigger::onContact', 'trigger::onLeave', 'trigger::onAdd',
                   'trigger::onEnabled', 'trigger::onDisabled')
NOT_ROOTS = ('setRules', 'getPlayerScore', 'getTeamScore')   # listed with the callbacks for the reader's eye; the game does not call them
# What loadMission() deletes before every mission (stdlib.cs: deleteFunctions("vehicle::*"), "*::vehicle::*", the same for
# structure, turret and trigger, and "onSPClientInit") [S]: such a function of a file run at game start answers on no map.
DELETED = re.compile(r'^(.+::)?(vehicle|structure|turret|trigger)::|^onspclientinit$', re.I)
HANDLER = re.compile(r'^(.+)::(vehicle|structure|turret|trigger)::(on\w+)$', re.I)


def base(name):
    return re.split(r'[\\/]', name.strip())[-1]


# --- the kind of a file -----------------------------------------------------------------------------------------------
# The kinds of the .cs skill's section 2 and references/script-kinds.md, as far as a file tells its own. ON_CHAIN: read with
# loadMission()'s part of the chain. A map script and a single-player mission are one kind here: loadMission() runs both.
KINDS = {'map': 'a map or mission script', 'server': 'a server file: the settings of a dedicated server (starsiege.exe -s FILE)',
         'library': 'a library: a map script, or another library, execs it', 'client': 'a client script: it binds keys, on a player\'s machine',
         'start': 'a start-up script: console.cs, or a file it execs, runs it when the game starts', 'keymap': 'a key map: a player\'s keys and joystick',
         'campaign': 'a campaign\'s own file: its Campaign block', 'news': 'the source of a campaign\'s news or War Timeline (.ddb)',
         'data': 'a data file: vehicles, weapons or components', 'strings': 'a string table: IDSTR_... tags and their texts',
         'settings': 'a settings file with a name the game or a stock script knows', 'unknown': 'not known'}
ON_CHAIN = ('map', 'server', 'library', 'unknown')
WHEN = {
    'client': 'no mission and no server start runs it by itself: another script on the player\'s machine execs it (autoexec.cs, '
              'quickchat.cs, a key map, or a file one of them execs). Which one, this file does not tell',
    'start': 'no file of the start-up at hand execs it by this name',
    'keymap': 'the game runs the key map named in $client::InputConfig, chosen in the Options screen among keyMaps\\*.cs [E]; one '
              'whose name begins with "_" is a part that other key maps exec [S]',
    'campaign': 'the game runs a campaign folder\'s campaign.cs when that campaign is begun, before its first mission; loading a saved '
                'game does not run it [E]',
    'news': 'the game never runs it: it is exec\'d once by hand, and its last line writes the .ddb file the game reads [S; E, 1.004]',
    'data': 'data files run when the game starts (datLoad.cs and datVehicle.cs exec them) [S], but none of the start-up files at hand '
            'execs this one by its name: another script has to',
    'strings': 'string tables run when the game starts (console.cs execs the stock ones) [S], but none of the start-up files at hand '
               'execs this one by its name: another script has to'}
# Files that hold only settings, by name: when each is run (the .cs skill's references/script-kinds.md, sections 3, 4 and 7)
SETTINGS = {
    'motd.cs': 'the server execs it each time a player joins, before player::onAdd()',
    'defaultvehicles.cs': 'the Create Game screen execs it, and a server file\'s setAllowedItems() that names it [S]',
    'serverprefs.cs': 'written by the game; the Create Game screen execs it (loadServerPref() in stdlib.cs) [S]',
    'playerprefs.cs': 'written by the game; loadPlayerPref() in stdlib.cs execs it at each entry to the vehicle bay [S, R]',
    'defaultprefs.cs': 'written by the game; autoexec.cs execs it when the game starts [S]',
    'serverlocation.cs': 'the stock server files exec it on a line of their own, exec(serverLocation); [S]',
    'ircdefaults.cs': 'the game runs it on a start with no defaultPrefs.cs, and for the Options screen\'s DEFAULT button [E, retail 1.000]',
    'disallow.cs': 'retail 1.003 and 1.004 do not run it [R]: a script that wants it execs it'}
CONSOLE_STRINGS = {n + '.strings.cs' for n in ('editor', 'darkstar', 'gui', 'addendum', 'esf', 'commoneditor', 'mission', 'sim', 'itag', 'sfx',
                                               'action', 'multiplayer')}                                      # [S, console.cs]
START_NAMES = ({n.lower() for n in START} | CONSOLE_STRINGS | {'console.cs', 'autoexec.cs', 'datformation.cs', 'datirc.cs', 'datvehicle.cs'}
               | {'dat%s.cs' % n for n in ('projectile', 'weapon', 'turret', 'sensor', 'reactor', 'shield', 'engine', 'intmounts', 'armor')})
# A function that only a map, a mission or a library for one defines (stdlib.cs has its own empty two)
MISSION_FUNCTIONS = {'setdefaultmissionoptions', 'setdefaultmissionitems', 'onspclientinit', 'oncinematicstart'}
MISSION_EVENTS = {'onmissionstart', 'onmissionload', 'onmissionend', 'onmissionpreload'}
DATA_CALLS = re.compile(r'(?<![\w:.%$])(new(?:Weapon|Component|Configuration|Bullet|Missile|Energy|Beam|Mine|Bomb|Armor|Sensor|Reactor|Shield|Engine|Turret|'
                        r'Mountable|MountPoint|HardPoint)|(?:herc|tank|flyer|drone|turret)Base)\s*\(', re.I)


def tell_kind(f, mission_beside=False):
    """(kind, [what tells it]) of a File: a key of KINDS. The content decides; a name decides only where the game or a stock
    script knows the file by that name, or where nothing in the content speaks against it. 'unknown' when neither tells.
    mission_beside: a .mis of the same name lies beside the file."""
    name = f.name.lower(); top = f.top(); funcs = {n.lower() for n, _, _, _ in f.funcs}
    def seen(rx, flags=re.I):
        m = re.search(rx, top, flags)
        return (re.sub(r'\s+', ' ', m.group(0)).strip(), f.line(m.start() + len(m.group(0)) - len(m.group(0).lstrip()))) if m else None
    def say(hit): return '%s (line %d)' % (hit[0].rstrip(' =({,'), hit[1])
    brief = seen(r'\bMissionBriefInfo\s+\w+')
    lib = seen(r'\bexec\s*\(\s*"?(?!missionstdlib)[^")\s]*[^")\s\\/]stdlib[^")]*"?\s*\)') or seen(r'\bexec\s*\(\s*"?training_fns(\.cs)?"?\s*\)')
    amap = seen(r'\bexec\s*\(\s*"?(?:dm|ctf|war|tdm)_\w+(?:\.cs)?"?\s*\)')
    settings = seen(r'\$server::\w+\s*=(?!=)'); host = seen(r'\$server::hostname\s*=(?!=)'); stage = seen(r'\$missioncycling::stage\w*\s*=(?!=)')
    # 1. a mission of its own, for certain
    if brief: return 'map', [say(brief)]
    if mission_beside and not (name.startswith('server_') and (host or stage)): return 'map', ['a .mis of the same name beside it']
    # 2. a dedicated server's file. A script that execs server.cs itself starts a server from inside a running game: no -s file
    own_server = seen(r'\bexec\s*\(\s*"?server(?:\.cs)?"?\s*\)')
    if name not in SETTINGS and name not in START_NAMES and not own_server:
        hints = [say(h) for h in (host, stage, seen(r'\$server::mission\s*=(?!=)')) if h]
        if name.startswith('server_') and settings: return 'server', ['its name'] + (hints or [say(settings)])
        if hints and (host or stage) and not (lib or amap or funcs & MISSION_FUNCTIONS): return 'server', hints
    # 3. a library or a start-up script the game knows by its name
    if name in START_NAMES and not lib: return 'start', ['its name, which the stock start-up scripts exec [S]' if name != 'console.cs' else
                                                          'its name: the game itself runs console.cs first [S]']
    if 'stdlib' in name: return 'library', ['its name']
    # 4. a map or mission script
    if lib or amap: return 'map', [say(lib or amap)]
    own = funcs & (MISSION_FUNCTIONS | MISSION_EVENTS)
    if own and re.search(r'(^|_)lib|lib\d*\.cs$|_fns\.cs$', name): return 'library', ['its name and its mission functions']
    if funcs & MISSION_FUNCTIONS or own and re.fullmatch(r'training\d+\.cs', name): return 'map', ['its mission functions']
    m = re.match(r'([a-z&]+)[_ ]', name); execs = seen(r'\bexec\s*\(')
    if m and m.group(1) in PREFIXES:                       # DM_Avalanche.cs; TDM_Arena_rules.cs may be a part of a map, so a name alone is not enough
        if funcs & MISSION_EVENTS: return 'map', ['its prefix and its mission function']
        if execs: return 'map', ['its prefix and the file it execs, %s' % say(execs)]
    # 5. files of settings, blocks and calls: each by what it holds, and only when it holds no other's
    if name in SETTINGS and not f.funcs: return 'settings', ['its name']
    if re.fullmatch(r'prefs\d+\.cs', name) and seen(r'\$pref::\w+') and not f.funcs: return 'settings', ['its name', say(seen(r'\$pref::\w+'))]
    found = []
    keys = seen(r'\b(?:new|edit)ActionMap\s*\(') or seen(r'\bbindAction\s*\('); bind = seen(r'(?<![\w:.%$])bind(?:Command)?\s*\(')
    camp = seen(r'^\s*Campaign\s+\w+\s*\{', re.I | re.M); news = seen(r'\b(?:scanXWrite|encyclopediaWrite)\s*\(')
    m = DATA_CALLS.search(top); data = (m.group(1) + '()', f.line(m.start())) if m else None
    tags = seen(r'^[ \t]*ID\w+\s*=\s*\d+\s*,', re.I | re.M)
    if camp: found.append(('campaign', camp))
    if news: found.append(('news', news))
    if data and not f.funcs: found.append(('data', data))
    if keys and not f.funcs: found.append(('keymap', keys))
    elif keys or bind: found.append(('client', keys or bind))
    if tags and not data and not f.funcs: found.append(('strings', tags))
    if own_server or seen(r'\bexec\s*\(\s*"?(?:stdlib|datload)(?:\.cs)?"?\s*\)'):
        found = [('unknown', own_server)] if own_server else []       # a console.cs under another name, or a script that starts a server
    if len(found) == 1 and found[0][0] != 'unknown': return found[0][0], [say(found[0][1])]
    if own_server: return 'unknown', ['it starts a server itself, %s' % say(own_server)]
    if len(found) > 1: return 'unknown', ['it holds what several kinds hold: ' + ', '.join('%s: %s' % (k, say(h)) for k, h in found)]
    return 'unknown', []


class File:
    def __init__(self, path, kind, name=None):
        self.path, self.name, self.kind = path, name or os.path.basename(path), kind      # kind: map, folder, stock
        self.text = cs_lint.read(path)
        self.clean = cs_lint._blank_comments(self.text)
        self.masked = cs_lint._mask_strings(self.clean)
        self._facts = None
        self._calls = {}
        self.funcs = []                                 # (name, position of 'function', body start, body end)
        for m in re.finditer(r'\bfunction\s+([A-Za-z_][\w:]*)\s*\([^)]*\)\s*\{', self.masked):
            depth, i = 1, m.end()
            while i < len(self.masked) and depth:
                depth += {'{': 1, '}': -1}.get(self.masked[i], 0); i += 1
            self.funcs.append((m.group(1), m.start(), m.end(), i))

    @property
    def facts(self):
        if self._facts is None:
            try: self._facts = cs_lint.analyse(self.text)
            except Exception as x: self._facts = dict(functions=[], calls=[], error=(0, 'the parser failed: %s' % x))
        return self._facts

    def line(self, pos): return self.text.count('\n', 0, pos) + 1

    def top(self):
        """The top level of the file: its text without comments, every function blanked out (positions and lines kept)."""
        out, at = [], 0
        for _, start, _, end in self.funcs:
            if start < at: continue                         # a function written inside another
            out.append(self.clean[at:start]); out.append(re.sub(r'[^\n]', ' ', self.clean[start:end])); at = end
        return ''.join(out) + self.clean[at:]

    def enclosing(self, pos):
        inner = None
        for name, start, _, end in self.funcs:
            if start <= pos < end: inner = name            # the last one that holds it is the innermost
        return inner

    def calls_of(self, name, line):
        """(names called in the body, names called inside its string literals: schedule and eval text), cached."""
        key = (name.lower(), line)
        if key not in self._calls:
            body = self.body(name, line); clean = cs_lint._blank_comments(body); masked = cs_lint._mask_strings(clean)
            direct = list(dict.fromkeys(m.group(1) for m in re.finditer(r'(?<![%$.\w:])([A-Za-z_][\w:]*)\s*\(', masked) if m.group(1).lower() not in KEYWORDS))
            instr = []
            for s in re.finditer(r'"((?:[^"\\\n]|\\.)*)"|\'([^\'\n]*)\'', clean):
                for m in re.finditer(r'(?<![%$.\w:])([A-Za-z_][\w:]*)\s*\(', s.group(1) or s.group(2) or ''):
                    if m.group(1).lower() not in KEYWORDS and m.group(1) not in instr: instr.append(m.group(1))
            cols = [(m.group(1).lower(), m.group(2), m.group(3)) for m in
                    re.finditer(r'\$ScoreBoard::(Player|Team)ColumnFunction(\d+)\s*=\s*"?([A-Za-z_][\w:]*)"?\s*;', clean, re.I)]
            self._calls[key] = (direct, instr, cols)
        return self._calls[key]

    def body(self, name, line=None):
        """The text of a function's body, braces included; the definition at `line` when a name is defined twice, else
        the last one (the game keeps the later of two definitions of a name in one file)."""
        best = None
        for n, start, bstart, end in self.funcs:
            if n.lower() != name.lower(): continue
            best = (bstart, end)
            if line is not None and self.line(start) == line: break
        return self.text[best[0] - 1:best[1]] if best else ''

    def lines_of(self, name):
        """The lines of every definition of a name in this file, in order."""
        return [self.line(start) for n, start, _, _ in self.funcs if n.lower() == name.lower()]

    def inside_function(self, pos):
        """Is `pos` inside the body of a function (not counting a definition that starts at `pos`)?"""
        return any(start < pos < end for _, start, _, end in self.funcs)

    def cut_line(self, err_line):
        """The first line the game does not run, for a syntax error at `err_line`: the start of the top-level statement
        that holds the error (a function, an if/else, a block or a plain statement), since the statement holding the
        error is lost whole, with the rest of the file."""
        if not err_line or err_line < 1: return 0
        m = self.masked; pos = 0
        for _ in range(err_line - 1):
            pos = m.find('\n', pos) + 1
            if pos == 0: return err_line
        stack = []
        for i in range(pos):
            if m[i] == '{': stack.append(i)
            elif m[i] == '}' and stack: stack.pop()
        anchor = stack[0] if stack else pos
        while True:
            j = anchor - 1
            while j >= 0 and m[j] not in ';}': j -= 1
            k = j + 1
            while k < len(m) and m[k].isspace(): k += 1
            if m[j] == '}' and j >= 0 and re.match(r'else\b', m[k:k + 5]):
                depth, i = 0, j                              # an else: the if/else statement begins at its if
                while i >= 0:
                    depth += {'}': 1, '{': -1}.get(m[i], 0)
                    if depth == 0: break
                    i -= 1
                anchor = max(i, 0); continue
            return self.line(k) if k < len(m) else err_line

    def blocks(self):
        """The top-level if/else blocks: (first line, last line, condition, True for an else branch)."""
        if getattr(self, '_blocks', None) is not None: return self._blocks
        m, out, depth, stmt, last_if, i = self.masked, [], 0, 0, None, 0
        while i < len(m):
            ch = m[i]
            if ch == '{':
                if depth == 0:
                    head = m[stmt:i].strip()
                    g = re.match(r'(else\s+)?if\s*\((.*)\)\s*$', head, re.S)
                    if g: out.append([i, None, re.sub(r'\s+', ' ', g.group(2)).strip(), False]); last_if = out[-1][2]
                    elif head == 'else' and last_if is not None: out.append([i, None, last_if, True])
                    else: out.append([i, None, None, False])
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    out[-1][1] = i; stmt = i + 1
                    if not re.match(r'\s*else\b', m[i + 1:i + 12]) and out[-1][3] is False and out[-1][2] is None: last_if = None
            elif ch == ';' and depth == 0: stmt = i + 1; last_if = None
            i += 1
        self._blocks = [(self.line(a), self.line(b if b is not None else len(m) - 1), c, e) for a, b, c, e in out if c is not None]
        return self._blocks

    def block_at(self, line):
        for b in self.blocks():
            if b[0] <= line <= b[1]: return b
        return None


class Reading:
    def __init__(self, main, libdirs, table, commands, siblings=None, server=None, main_name=None, libfiles=(), kind=None):
        """siblings: {lower-case file name: (path, name)} to use in place of the map's folder (a corpus file's neighbours).
        libfiles: single library files (--lib FILE.cs), looked for after the map's folder and before the libdirs.
        kind: a key of KINDS, to read the file as that; None tells it from the file (tell_kind)."""
        self.main = os.path.abspath(main); self.folder = None if siblings is not None else os.path.dirname(self.main)
        self.siblings = siblings or {}
        self.libfiles = {os.path.basename(p).lower(): os.path.abspath(p) for p in libfiles}
        self.libdirs, self.table, self.commands = libdirs, table, commands
        self.defs, self.parsed, self.order, self.log = {}, {}, [], []
        self.missing, self.later, self.lost, self.nested, self.stack, self.seq, self.quiet = [], [], [], [], [], 0, []
        self._stocknames = None
        self._reach = None
        self.server, self.server_done, self.at_start = server, False, True
        self.deleted, self.main_end, self.main_arg = [], None, main_name
        f = CACHE[(self.main, 'map', main_name)] = CACHE.get((self.main, 'map', main_name)) or File(self.main, 'map', main_name)
        self.main_name = f.name
        if kind: self.kind, self.told = kind, ['given with --as']
        else:
            beside = os.path.splitext(self.main)[0]
            self.kind, self.told = tell_kind(f, self.folder is not None and any(os.path.isfile(beside + e) for e in ('.mis', '.MIS', '.Mis')))
        if self.kind == 'server':
            if server and os.path.abspath(server) != self.main:
                self.log.append((-1, 'NOTE: the file read is itself a server file, and a server has one: --server %s is not used' % os.path.basename(server)))
            self.server = server = self.main
        # 1. game start
        self.log.append((-1, 'AT GAME START: console.cs, top to bottom' + (' (a dedicated server: the branch only a client runs is left out)' if server else '')))
        console = self.main if self.kind == 'start' and self.main_name.lower() == 'console.cs' else None
        for d in self.libdirs:                         # the first --lib folder that holds a console.cs gives it
            for f in (sorted(os.listdir(d)) if os.path.isdir(d) else []):
                if f.lower() == 'console.cs' and not console: console = os.path.join(d, f)
        if console:
            import hashlib
            with open(console, 'rb') as fh: note = NOT_STOCK_CONSOLE.get(hashlib.sha256(fh.read()).hexdigest())
            if note: self.log.append((0, 'NOTE: this console.cs is ' + note))
            self.load(console, 0, 'map' if console == self.main else 'stock', '', self.main_arg if console == self.main else None)
        else:
            self.log.append((0, 'NOTE: no console.cs at hand: the stock 1.004 start order is assumed, and a stock library that is '
                                'not at hand is known by its function names only. For the exact chain give --lib DIR with '
                                'your game\'s unpacked scripts.vol'))
            for name in START:
                if server and name.lower() in CLIENT_ONLY: continue
                if server and name.lower() == 'server.cs': self.load_server(1)
                self.exec_name(name, 1, 'console.cs')
        if server and not self.server_done:
            self.log.append((-1, 'A DEDICATED SERVER\'S OWN FILE (console.cs execs it at game start, before server.cs)'))
            self.load(server, 0, 'map' if self.kind == 'server' else 'folder', '', main_name if self.kind == 'server' else None); self.server_done = True
        self.at_start = False
        if self.main in self.parsed and self.kind == 'unknown':     # a file the start-up at hand execs by this name
            self.kind, self.told = 'start', ['a file of the start-up execs it by this name']
        if self.kind not in ON_CHAIN:
            if self.main not in self.parsed:
                self.log.append((-1, 'THIS FILE: ' + (SETTINGS.get(self.main_name.lower()) or WHEN.get(self.kind) or 'when it runs, its name does not tell')))
                self.load(self.main, 0, 'map', '', main_name)
            return
        # 2. every mission
        self.log.append((-1, 'FOR EVERY MISSION: loadMission() in stdlib.cs'))
        self.delete_handlers()
        self.exec_name('missionStdLib.cs', 0, 'loadMission()')
        # stdlib.cs loadMission(): exec("missionStdLib.cs"); ... setAllowedItems(); exec(strcat(%mission, ".cs")) [S]: the call
        # comes before the map is loaded, so the definition that answers it is one loaded before the map
        self.allowed_before = self.effect('setAllowedItems'); self.map_seq = self.seq
        self.log.append((0, 'loadMission() calls setAllowedItems() before it execs the map [%s]' % (
            self.where(self.allowed_before) if self.allowed_before else
            'not defined before the map: the call fails ("setAllowedItems: Unknown command.") unless an earlier mission\'s script defined it')))
        calls = lambda none: ', '.join('%s() [%s]' % (n, self.where(self.effect(n)) if self.effect(n) else none)
                                       for n in ('onMissionPreLoad', 'initScoreBoard', 'onMissionLoad'))
        if self.kind == 'server':
            self.log.append((0, 'then loadMission() execs the mission\'s own script, which execs its libraries: NOT PART OF THIS READING. For a map with this '
                                'file on its chain: cs_read.py MAP.cs --server %s' % self.main_name))
            self.log.append((0, 'then it loads the .mis and calls, in this order (each as it stands before the map: where the map or one of its libraries '
                                'defines it again, that one is called): ' + calls('not defined before the map')))
            return
        if self.main in self.parsed: pass                      # missionStdLib.cs itself: loaded above, not a second time
        else: self.load(self.main, 0, 'map', {
            'map': 'the map script, exec\'d by loadMission()',
            'library': 'a library: read at the place where a map script execs it',
            'unknown': 'its kind is not known: read here AS IF loadMission() exec\'d it, or a map script did'}[self.kind], main_name)
        self.log.append((0, 'then loadMission() loads the .mis and calls, in this order: ' + calls('not defined')))

    # --- loading ------------------------------------------------------------------------------------------------------
    def find(self, name):
        want = base(name).lower()
        for cand in (want, want + '.cs'):
            if cand in self.siblings:
                return self.siblings[cand], ('stock-here' if self.is_stock(cand) else 'folder')
        places = ([(self.folder, 'folder')] if self.folder else []) + [(None, 'file')] + [(d, 'stock') for d in self.libdirs]
        for folder, kind in places:
            if kind == 'file':                         # a --lib FILE.cs: the map's own unless it has a stock script's name
                for cand in (want, want + '.cs'):
                    if cand in self.libfiles:
                        return self.libfiles[cand], ('stock-here' if cand in self.table or cand in STOCK_NAMES else 'folder')
                continue
            try: names = os.listdir(folder)
            except OSError: continue
            for cand in (want, want + '.cs'):
                for f in names:
                    if f.lower() == cand:
                        if self.is_stock(cand): return os.path.join(folder, f), ('stock-here' if kind == 'folder' else 'stock')
                        return os.path.join(folder, f), kind
        return None, None

    def kind_text(self):
        if self.main_name.lower() == 'missionstdlib.cs' and self.kind == 'library': return 'the mission library: loadMission() execs it before every map or mission script [S]'
        return KINDS[self.kind]

    def delete_handlers(self):
        """loadMission()'s first step: the vehicle::, structure::, turret:: and trigger:: functions and onSPClientInit() of the
        files run at game start are gone before a map loads (stock's squadActions.cs is exec'd again by missionStdLib.cs)."""
        for lname in [n for n in self.defs if DELETED.search(n)]:
            gone = [d for d in self.defs[lname] if isinstance(d['file'], File) and d['file'].kind != 'stock']
            if not gone: continue
            self.deleted += gone; self.defs[lname] = [d for d in self.defs[lname] if d not in gone]
            if not self.defs[lname]: del self.defs[lname]
        if self.deleted:
            self.log.append((0, 'loadMission() first deletes the vehicle::, structure::, turret:: and trigger:: functions and onSPClientInit(): of the files above, ' +
                             ', '.join('%s() [%s]' % (d['name'], self.where(d)) for d in self.deleted[:8]) + (' ...' if len(self.deleted) > 8 else '')))

    def is_stock(self, lname):
        """A stock script's name: in the function table, or a file of that name in a --lib folder."""
        if lname in self.table or lname in STOCK_NAMES: return True
        if self._stocknames is None:
            self._stocknames = set()
            for d in self.libdirs:
                try: self._stocknames |= {f.lower() for f in os.listdir(d)}
                except OSError: pass
        return lname in self._stocknames

    def add(self, name, params, f, line, kind):
        self.seq += 1
        self.defs.setdefault(name.lower(), []).append(dict(name=name, params=params, file=f, line=line, kind=kind, seq=self.seq))

    def exec_name(self, name, depth, why):
        path, kind = self.find(name); b = base(name); shown = None
        if isinstance(path, tuple): path, shown = path
        key = b.lower() if b.lower().endswith('.cs') else b.lower() + '.cs'
        if path:
            if os.path.abspath(path) in self.stack: self.log.append((depth, '%s (%s): already being loaded, not followed again' % (b, why))); return
            if self.kind != 'map' and os.path.abspath(path) == self.main: kind, shown = 'map', self.main_arg
            if kind == 'stock-here': kind, why = 'stock', why + '; the copy in the %s\'s folder is the one read' % ('map' if self.kind == 'map' else 'file')
            self.load(path, depth, kind, why, shown)
        elif key in self.table:
            self.log.append((depth, '%s (%s): a stock script, not at hand; its %d functions are known by name only' % (b, why, len(self.table[key]))))
            for n, p in self.table[key]: self.add(n, p, b, None, 'stock')
        elif key in STOCK_NAMES:
            self.quiet.append(b)                       # a stock script that is not at hand and has no function in the table
        elif key == 'autoexec.cs':
            self.log.append((depth, 'autoexec.cs (%s): the player\'s or the server\'s own start-up file, not at hand: whatever it defines or execs is in effect '
                                    'for every map. The stock one execs defaultPrefs.cs (the saved $pref:: and $IRC:: values), sets $AccessKey, '
                                    'console prefs and the alt-key camera binds, and defines no function' % why))
        elif key == 'serverlocation.cs':
            self.log.append((depth, 'serverLocation.cs (%s): not at hand; the stock one is a single line that sets $location, the place the stock server '
                                    'files put before the server\'s name, and defines no function' % why))
        else:
            self.log.append((depth, '%s (%s): NOT AT HAND (not in the %s): what it defines is unknown' % (
                b, why, 'map\'s folder, not a stock script' if self.kind == 'map' else 'file\'s folder, nor among the stock scripts at hand')))
            self.missing.append((b, why))

    def load_server(self, depth):
        if self.kind == 'server':
            self.log.append((depth, '%s   <-- THIS FILE: console.cs execs it once, at the start of the server, before server.cs, which loads the first mission' % self.main_name))
            self.load(self.server, depth, 'map', '', self.main_arg, quiet_head=True); self.server_done = True
            return
        self.log.append((depth, '%s (the dedicated server\'s own file, given with --server: console.cs execs it before server.cs)' % os.path.basename(self.server)))
        self.load(self.server, depth, 'folder', '', None, quiet_head=True); self.server_done = True

    def runs(self, cond, is_else):
        """Does a top-level branch run on this reading? True, False, or None when it is not known (no --server given)."""
        if not self.server or not cond: return None
        c = re.sub(r'\s+', '', cond).lower()
        if re.fullmatch(r'\$cmdlineserver(\|\|.*)?', c): val = True
        elif re.fullmatch(r'!\$cmdlineserver(&&.*)?', c): val = False
        else: return None
        return (not val) if is_else else val

    def load(self, path, depth, kind, why='', name=None, quiet_head=False):
        path = os.path.abspath(path)
        f = self.parsed.get(path) or CACHE.get((path, kind, name)) or File(path, kind, name)
        self.parsed[path] = CACHE[(path, kind, name)] = f; self.order.append(f)
        err = f.facts.get('error')
        cut = f.cut_line(err[0]) if err else None
        events = [(fn['line'], 0, fn) for fn in f.facts['functions']]
        events += [(c['line'], 1, c) for c in f.facts['calls'] if c['name'].lower() == 'exec']
        if err: events = [ev for ev in events if ev[0] < cut]      # the statement holding the error is lost whole, and all below it
        if kind == 'stock' and not events and not err: self.quiet.append(f.name); return     # a string table, a settings file
        if not quiet_head:
            self.log.append((depth, '%s%s' % (f.name, (' (%s)' % why) if why else '') + ('   <-- THIS FILE' if path == self.main and self.kind != 'map' else '') +
                             (('   <-- SYNTAX ERROR at line %s%s: the game runs nothing of this file from line %s on' % (
                                 err[0], ', inside the statement that begins at line %d' % cut if cut and cut < err[0] else '', cut or err[0])) if err else '')))
        elif err:
            self.log.append((depth, '<-- SYNTAX ERROR at line %s: the game runs nothing of this file from line %s on' % (err[0], cut or err[0])))
        self.stack.append(path)
        skipped = set()
        for line, what, e in sorted(events, key=lambda x: (x[0], x[1])):
            blk = f.block_at(line) if not (what == 1 and e.get('fn')) else None
            cond_note = None
            if blk:
                first, last, cond, is_else = blk; run = self.runs(cond, is_else)
                if run is False:
                    if blk not in skipped:
                        skipped.add(blk); self.log.append((depth + 1, 'lines %d-%d of %s: the branch %s, which a dedicated server does not run: left out' % (
                            first, last, f.name, ('else of if (%s)' if is_else else 'if (%s)') % cond)))
                    continue
                if run is None: cond_note = ('only when not (%s)' if is_else else 'only when %s') % cond
            if what == 0:
                pos = next((st for n, st, _, _ in f.funcs if n.lower() == e['name'].lower() and f.line(st) == line), None)
                if e.get('top', True): self.add(e['name'], e['params'], f, line, kind)
                elif self.at_start and blk and pos is not None and not f.inside_function(pos):
                    self.add(e['name'], e['params'], f, line, kind)              # in a top-level if/else of a file run at game start
                    if cond_note: self.defs[e['name'].lower()][-1]['cond'] = cond_note
                else: self.nested.append((f, line, e['name']))
            else:
                a0 = e['args'][0] if e.get('args') and e['args'][0] else None
                arg = a0[1] if a0 and a0[0] in ('str', 'id') else None      # exec("file.cs") and exec(stdlib): a bare word is text
                block = f.masked.count('{', 0, e['span'][0]) - f.masked.count('}', 0, e['span'][0]) > 0 if e.get('span') else False
                where = 'line %d of %s' % (line, f.name) + ((', inside an if/else block: ' + (cond_note or 'only when its condition holds'))
                                                            if block and not e.get('fn') and (cond_note or not blk) else '')
                if e.get('fn'):
                    if kind != 'stock': self.later.append((f, line, e['fn'], arg or 'a name built at run time'))
                elif arg is None:
                    what_var = a0[1] if a0 and a0[0] == 'var' else 'a name built at run time'
                    if 'cmdlineserverprefs' in what_var.lower() and self.server and not self.server_done: self.load_server(depth + 1); continue
                    self.log.append((depth + 1, 'exec(%s) (%s): the name is set at run time, not followed%s' % (
                        what_var, where, ': a dedicated server\'s own file, give it with --server' if 'cmdlineserverprefs' in what_var.lower() else '')))
                else: self.exec_name(arg, depth + 1, where)
        if err:
            for name, start, _, _ in f.funcs:
                if f.line(start) >= cut and not f.inside_function(start): self.lost.append((f, f.line(start), name, err[0]))
        self.stack.pop()
        if path == self.main: self.main_end = self.seq

    # --- questions ----------------------------------------------------------------------------------------------------
    def reach(self):
        """Every name that code the game runs calls, with who calls it first: {lower name: text}. The game runs the
        top level of each loaded file, the callbacks it calls by name, and the scoreboard's column functions; from there
        only definitions IN EFFECT are followed (a call inside a replaced definition never runs). A name not in here is
        called by nothing: the map needs no definition of it."""
        if self._reach is not None: return self._reach
        via, queue = {}, []
        def add(name, why):
            if name.lower() not in via: via[name.lower()] = why; queue.append(name.lower())
        for n in PLAIN_CALLBACKS + ('setAllowedItems',):
            if n in NOT_ROOTS: continue                 # called only when a script or a scoreboard column calls them
            if self.effect(n): add(n, 'the game or loadMission() calls it by name')
        for lname, ds in self.defs.items():
            if HANDLER.match(lname) or lname.startswith('remote') or '::camera::' in lname: add(ds[-1]['name'], 'the game calls it by name')
        for f in dict.fromkeys(self.order):
            for c in f.facts['calls']:
                if not c.get('fn'): add(c['name'], 'the top level of %s (line %d)' % (f.name, c['line']))
        # A file that is no map: a map, a key, the console or another machine may call its functions, and none of them is in
        # this reading. So each is taken as called, once what the reading does show has been followed.
        rest = [] if self.kind in ('map', 'unknown') else [d['name'] for ds in self.defs.values() for d in ds[-1:]
                                                           if isinstance(d['file'], File) and d['file'].kind != 'stock']
        while queue or rest:
            if not queue: add(rest.pop(0), NOT_TOLD); continue
            low = queue.pop(0); d = self.effect(low)
            if not d or not isinstance(d['file'], File): continue
            direct, instr, cols = d['file'].calls_of(d['name'], d['line'])
            for c in direct: add(c, '%s() [%s]' % (d['name'], self.where(d)))
            for c in instr:
                if self.effect(c) or c.lower() in self.commands: add(c, '%s() [%s], in scheduled or eval text' % (d['name'], self.where(d)))
            if low == 'initscoreboard':
                for side, n, fn in cols: add(fn, 'the scoreboard: %s column %s, set by initScoreBoard() [%s]' % (side, n, self.where(d)))
        self._reach = via
        return via

    def effect(self, name):
        d = self.defs.get(name.lower())
        return d[-1] if d else None

    def where(self, d):
        if isinstance(d['file'], File): return '%s:%d' % (d['file'].name, d['line']) + (' (%s)' % d['cond'] if d.get('cond') else '')
        return '%s (stock, not at hand: known by name)' % d['file']

    def resolve(self, name):
        d = self.effect(name)
        if d: return self.where(d)
        if name.lower() in self.commands: return 'no file of the chain defines it; it is in the command list'
        lost = [l for l in self.lost if l[2].lower() == name.lower()]
        gone = [d for d in self.deleted if d['name'].lower() == name.lower()]
        if gone: return 'NOT IN EFFECT ON ANY MAP: %s, and loadMission() deletes it before every mission' % self.where(gone[-1])
        if lost: return 'OUTSIDE THE CHAIN: written at %s:%d, in or below the statement that holds the syntax error at line %d, so never defined' % (lost[0][0].name, lost[0][1], lost[0][3])
        return 'OUTSIDE THE CHAIN: no loaded file defines it and it is no command'

    def body_of(self, d):
        return d['file'].body(d['name'], d['line']) if isinstance(d['file'], File) else ''

    def calls_of_def(self, d):
        """The names a definition's body calls (not those in its schedule and eval text): from the file when it is at
        hand, else from the function table (stock_functions.csv)."""
        if isinstance(d['file'], File): return self.calls_in(self.body_of(d))
        f = d['file'].lower(); f = f if f.endswith('.cs') else f + '.cs'
        return list(STOCK_CALLS.get((f, d['name'].lower()), []))

    def calls_in(self, body):
        masked = cs_lint._mask_strings(cs_lint._blank_comments(body))
        seen = []
        for m in re.finditer(r'(?<![%$.\w:])([A-Za-z_][\w:]*)\s*\(', masked):
            n = m.group(1)
            if n.lower() not in KEYWORDS and n not in seen: seen.append(n)
        return seen

    def trace(self, pattern):
        """Where a dot-operator variable (.name) or a $global is raised, lowered or set, in every loaded file."""
        out = []
        for f in dict.fromkeys(self.order):
            for m in re.finditer(pattern + r'\s*(\+\+|--|\+=|-=|\*=|=(?!=))\s*([^;\n]{0,50})', f.masked, re.I):
                op = m.group(1)
                rhs = f.clean[m.start(2):m.end(2)].strip()
                did = {'++': 'raised by 1', '--': 'lowered by 1', '+=': 'raised by ' + rhs, '-=': 'lowered by ' + rhs, '*=': 'multiplied by ' + rhs}.get(op, 'set to ' + rhs)
                out.append((f, f.line(m.start()), f.enclosing(m.start()) or 'the top level', did))
        return out

    def values(self, body):
        """The dot-operator variables and $globals a body reads, each with where it changes."""
        masked = cs_lint._mask_strings(cs_lint._blank_comments(body)); out = []
        for field in dict.fromkeys(m.group(1) for m in re.finditer(r'%\w+\.(\w+)', masked)):
            out.append(('.%s' % field, self.trace(r'\.' + re.escape(field) + r'\b')))
        for g in dict.fromkeys(m.group(0) for m in re.finditer(r'\$[A-Za-z_][\w:]*', masked)):
            if g.lower().startswith('$scoreboard::'): continue
            out.append((g, self.trace(re.escape(g) + r'(?![\w:])' + INDEX)))
        return out


# An array element is a name too ($Kills[*IDSTR_TEAM_BLUE], $t4Slot[1]): a change to one is a change to the array's name
NOT_TOLD = 'nothing in this reading'
INDEX = r'(?:\s*\[[^\]\n]*\])?'


def short(body, width=150):
    s = re.sub(r'\s+', ' ', cs_lint._blank_comments(body)).strip()
    if s.startswith('{') and s.endswith('}'): s = s[1:-1].strip()
    return s if len(s) <= width else s[:width - 4] + ' ...'


def show_changes(r, vals, indent, out):
    for name, where in vals:
        if not where: out.append('%s%s: set nowhere in the loaded files' % (indent, name)); continue
        groups = {}
        for f, line, fn, did in where: groups.setdefault((did, fn, f.name), []).append(line)
        parts = ['%s in %s (%s:%s)' % (did, fn if fn == 'the top level' else fn + '()', fname, ', '.join(map(str, lines[:4])) + (' ...' if len(lines) > 4 else ''))
                 for (did, fn, fname), lines in list(groups.items())[:8]]
        out.append('%s%s: %s%s' % (indent, name, '; '.join(parts), ' ...' if len(groups) > 8 else ''))


def explain(r, name, indent, out, depth=0, seen=None, label=''):
    """One function: where it is defined, its body, what it reads and calls (two levels)."""
    seen = seen if seen is not None else set()
    d = r.effect(name)
    out.append('%s%s%s: %s' % (indent, label, name, r.resolve(name)))
    if not d or name.lower() in seen: return
    seen.add(name.lower())
    body = r.body_of(d)
    if not body: return
    out.append('%s   %s' % (indent, short(body)))
    show_changes(r, r.values(body), indent + '   ', out)
    if depth < 2:
        for c in r.calls_in(body):
            if c.lower() != name.lower(): explain(r, c, indent + '   ', out, depth + 1, seen, 'calls ')


def scoreboard(r, out):
    d = r.effect('initScoreBoard')
    out.append('6. THE SCOREBOARD (a table: a column is a header and the name of a function; a cell is its return for the row)')
    if not d: out.append('   no initScoreBoard() in the loaded files'); return []
    out.append('   initScoreBoard() in effect: %s%s' % (r.where(d), '' if isinstance(d['file'], File) else '   (its columns are in that file: not at hand)'))
    if not (isinstance(d['file'], File) and d['file'].kind != 'stock'):
        out.append('   the map writes no board of its own: it inherits this one, called by loadMission() at every load')
    body = r.body_of(d)
    if not body: return []
    clean = cs_lint._blank_comments(body); named = []
    for side in ('Player', 'Team'):
        layouts, cur, marks = [], {}, []
        for m in re.finditer(r'\$ScoreBoard::%sColumn(Header|Function)(\d+)\s*=\s*([^;]+);' % side, clean, re.I):
            key = (m.group(1).lower(), int(m.group(2)))
            if key in cur: layouts.append((cur, marks)); cur, marks = {}, []
            if not cur: marks = [m.start()]
            cur[key] = m.group(3).strip()
        if cur: layouts.append((cur, marks))
        if not layouts: out.append('   %s table: no column set' % side.lower()); continue
        prev_end = 0
        for i, (cols, marks) in enumerate(layouts):
            cond = re.findall(r'(else\s+if\s*\([^{;]*\)|if\s*\([^{;]*\)|else)\s*\{?\s*$', clean[prev_end:marks[0]].rstrip(), re.I)
            prev_end = marks[0]
            out.append('   %s table%s%s:' % (side.lower(), ', layout %d of %d' % (i + 1, len(layouts)) if len(layouts) > 1 else '',
                                           ' (under: %s)' % re.sub(r'\s+', ' ', cond[-1]).strip() if cond and len(layouts) > 1 else ''))
            for n in sorted({k[1] for k in cols}):
                fn = cols.get(('function', n), '').strip('"'); head = cols.get(('header', n), '(no header)')
                out.append('     %d  %-24s %s' % (n, head, fn or '(no function)'))
                if fn and fn not in named: named.append(fn)
    out.append('   the functions the columns name:')
    for fn in named: explain(r, fn, '     ', out)
    return named


def server_settings(f, out):
    """A server file's name for the server and its mission list, from its top level."""
    top = f.top(); value = lambda v: re.sub(r'\s+', ' ', v).strip()
    for rx in (r'\$server::hostname\s*=(?!=)\s*([^;\n]+);', r'\$server::mission\s*=(?!=)\s*([^;\n]+);'):
        for m in re.finditer(rx, top, re.I): out.append('   %s = %s   (line %d)' % (m.group(0).split('=')[0].strip(), value(m.group(1)), f.line(m.start())))
    stages = {}
    for m in re.finditer(r'\$missioncycling::stage(\d+)\s*=(?!=)\s*([^;\n]+);', top, re.I): stages[int(m.group(1))] = value(m.group(2)).strip('"')
    names = [stages[n] or '(empty)' for n in sorted(stages)]
    if names: out.append('   the missions it runs in turn ($MissionCycling::Stage%s): %s%s' % (
        '%d to %d' % (min(stages), max(stages)) if len(stages) > 1 else min(stages), ', '.join(names[:12]), ' ... and %d more' % (len(names) - 12) if len(names) > 12 else ''))


def replaced_by_libraries(r, mine, out):
    """The functions of a server file that a stock game-type library defines too: on a map that execs it, the library's answer."""
    for lib in ('multiplayerStdLib.cs', 'DMstdLib.cs', 'CTFstdLib.cs'):
        have = {n.lower() for n, _ in r.table.get(lib.lower(), [])}
        names = [d['name'] for d in mine if d['name'].lower() in have]
        if names: out.append('     on a map that execs %s, that library\'s own replace%s: %s' % (lib, 's' if len(names) == 1 else '', ', '.join(n + '()' for n in names)))


def report(r, show_all=False):
    out, main = [], r.parsed[r.main]
    own = [f for f in dict.fromkeys(r.order) if f.kind != 'stock']
    out.append('READING OF %s' % main.name); K = r.kind; a_map = K == 'map'
    if not a_map:
        out.append('KIND: %s%s' % (r.kind_text(), '   (%s%s)' % ('' if K == 'unknown' else 'told from: ', '; '.join(r.told)) if r.told else ''))
        if K == 'unknown': out.append('      ' + ('' if r.told else 'Neither its content nor its name tells. ') + 'It is read below as if loadMission() exec\'d it; if another script execs it, what '
                                      'comes before it is what that script\'s chain has (--as map, server, library or client reads it as that)')
    out.append('')
    # 1
    out.append('1. WHAT IT IS MEANT FOR')
    if K not in ('map', 'library', 'unknown'): m, named = None, False              # a prefix is a map's: the KIND line says what this is
    else: named = True; m = re.match(r'^([A-Za-z&]+)[_ ]', main.name)
    if m and m.group(1).lower() in PREFIXES: out.append('   prefix %s_: %s' % (m.group(1), PREFIXES[m.group(1).lower()]))
    elif m: out.append('   the file name begins "%s_"; if that is a game-type prefix, it is not a common one: the author\'s words below say what the map is' % m.group(1))
    elif named: out.append('   no prefix in the file name')
    head = []
    for ln in main.text.splitlines()[:40]:
        s = ln.strip()
        if s.startswith('//') or s.startswith('#'):
            s = s.lstrip('/#').strip()
            if s and not re.match(r'^[-=*_#]+$', s): head.append(s)
        elif s and head: break
    for s in head[:12]: out.append('   comment: %s' % s[:140])
    for pat, label in ((r'\$missionName\s*=\s*([^;]+);', '$missionName ='), (r'GAME TYPE:\s*(?:<[fF]\d>)?\s*([^\\"<]{2,70})', 'its GAME TYPE line:'),
                       (r'"([^"\n]*[Ww]elcome[^"\n]{0,140})', 'its welcome line:')):
        g = re.search(pat, main.clean)
        if g: out.append('   %s %s' % (label, g.group(1).strip()))
    for g in re.finditer(r'\$server::(TeamPlay|AllowDeathmatch|AllowTeamPlay|AllowTeam(?:Red|Blue|Yellow|Purple)|disableTeam(?:Red|Blue|Yellow|Purple))'
                         r'\s*=(?!=)\s*([^;\n]+);', main.clean, re.I):
        out.append('   $server::%s = %s   (line %d)' % (g.group(1), g.group(2).strip(), main.line(g.start())))
    if K == 'server': server_settings(main, out)
    out.append('')
    # 2
    out.append('2. THE ORDER OF EXECUTION (it decides everything: a later definition replaces an earlier one of the same name)')
    for depth, text in r.log:
        out.append(('   ' + text) if depth < 0 else ('      ' + '   ' * depth + text))
    for f, line, fn, arg in r.later: out.append('      later, when %s() runs: exec of %s (%s:%d)' % (fn, arg, f.name, line))
    if r.quiet:
        q = list(dict.fromkeys(r.quiet))
        out.append('   also loaded at game start, defining no function known here: %s%s' % (', '.join(q[:8]), ' and %d more' % (len(q) - 8) if len(q) > 8 else ''))
    if K == 'server':
        out.append('   what this file sets and defines stays for every map the server runs, until a later file sets or defines it again; its')
        out.append('   vehicle::, structure::, turret:: and trigger:: functions and onSPClientInit do not: loadMission() deletes them first')
    elif K in ON_CHAIN:
        out.append('   also in effect: whatever earlier maps on the same server defined (functions survive a mission change), except the')
        out.append('   vehicle::, structure::, turret:: and trigger:: handlers and onSPClientInit, which loadMission() deletes first')
    out.append('')
    # 3
    out.append('3. WHAT THE MAP INHERITS (functions in effect that the map did not write: they are its own to call and to be called)' if a_map else
               '3. FUNCTIONS OF OTHER FILES IN EFFECT%s' % (' before a map loads' if K == 'server' else ''))
    by_file, order = {}, []; first_seq = {}
    for lname, ds in r.defs.items():
        d = ds[-1]
        if isinstance(d['file'], File) and d['file'].kind != 'stock': continue
        key = d['file'].name if isinstance(d['file'], File) else d['file']
        if key not in by_file: by_file[key] = []; order.append((d['seq'], key))
        by_file[key].append(d['name']); first_seq[key] = min([first_seq.get(key, d['seq'])] + [x['seq'] for x in ds if x['file'] is d['file']])
    first = lambda names: sorted(names, key=lambda n: (n.lower() not in [c.lower() for c in PLAIN_CALLBACKS], n.lower()))
    for _, key in sorted(order):
        names = first(by_file[key])
        after = not a_map and r.main_end is not None and first_seq[key] > r.main_end
        out.append('   from %-22s %3d in effect: %s%s%s' % (key, len(names), ', '.join(names[:12]), ' ...' if len(names) > 12 else '',
                                                           '   [loaded AFTER this file: its top level cannot call them]' if after else ''))
    if not by_file: out.append('   nothing known: no stock script is at hand and there is no function table')
    out.append('')
    # 4
    out.append('4. FUNCTIONS OF THE MAP\'S OWN FILES' if a_map else '4. FUNCTIONS OF THIS FILE, AND OF THE FILES IT EXECS THAT ARE NOT STOCK')
    mine = {}
    for lname, ds in r.defs.items():
        for d in ds:
            if isinstance(d['file'], File) and d['file'].kind != 'stock': mine.setdefault(lname, []).append(d)
    replaced, lost_to, twice, plain = [], [], [], []
    for lname, ds in sorted(mine.items()):
        allv = r.defs[lname]; cur = allv[-1]
        if cur in ds:
            before = [d for d in allv[:-1] if d['file'] is not cur['file']]
            (replaced if before else plain).append((cur, before))
            if len([d for d in ds if d['file'] is cur['file']]) > 1: twice.append((cur, [d for d in ds if d['file'] is cur['file']]))
        else: lost_to.append((ds[-1], cur))
    out.append('   %d in effect; %d of them replace a definition loaded earlier:' % (len(replaced) + len(plain), len(replaced)))
    for cur, before in replaced:
        out.append('     %-34s %-28s replaces %s' % (cur['name'] + '()', r.where(cur), ', '.join(dict.fromkeys(r.where(b) for b in before))))
        for b in before:
            if b['file'] is main and cur['file'] is not main:
                out.append('     %-34s the %s\'s own definition at %s is NOT in effect: it is written above the exec that loads %s' % ('', 'map' if a_map else 'file', r.where(b), cur['file'].name))
    for mine_d, cur in lost_to:
        out.append('     %-34s %-28s NOT in effect: %s was loaded after it' % (mine_d['name'] + '()', r.where(mine_d), r.where(cur)))
    for cur, same in twice:
        out.append('     %-34s defined %d times in %s (lines %s): the last one is in effect' % (cur['name'] + '()', len(same), cur['file'].name, ', '.join(str(d['line']) for d in same)))
    for d in r.deleted: out.append('     %-34s %-28s DELETED by loadMission() before every mission: in effect on no map' % (d['name'] + '()', r.where(d)))
    if K == 'server': replaced_by_libraries(r, [cur for cur, _ in replaced + plain], out)
    for f, line, name, errline in r.lost:
        out.append('     %-34s %s:%d   NEVER DEFINED: in or below the statement that holds the syntax error at line %d' % (name + '()', f.name, line, errline))
    for f, line, name in r.nested:
        if f.kind != 'stock': out.append('     %-34s %s:%d   written inside another function or block: exists only once that code has run' % (name + '()', f.name, line))
    if show_all:
        for cur, _ in plain: out.append('     %-34s %s' % (cur['name'] + '()', r.where(cur)))
    else: out.append('     (--all lists the other %d)' % len(plain))
    out.append('')
    # 5
    if K in ON_CHAIN:
        out.append('5. CALLBACKS IN EFFECT (what the game and the libraries call by name)' if K != 'server' else
                   '5. CALLBACKS IN EFFECT BEFORE A MAP LOADS (the map, or a library it execs, may define each again: then that one answers)')
    else: out.append('5. CALLBACKS: not read, this file is on no mission\'s chain by itself' if K != 'start' else
                     '5. CALLBACKS: not read here; read a map to see which definition of each is in effect on it')
    for name in PLAIN_CALLBACKS if K in ON_CHAIN else ():
        d = r.effect(name)
        if not d: continue
        if name == 'setAllowedItems' and d['seq'] > getattr(r, 'map_seq', d['seq']):
            out.append('     %-28s %s   called at the NEXT mission\'s load, before that map is exec\'d; for this map loadMission() called %s'
                       % (name + '()', r.where(d), r.where(r.allowed_before) if r.allowed_before else 'one defined before it (none in the loaded files)'))
        else: out.append('     %-28s %s' % (name + '()', r.where(d)))
    named = [d[-1] for l, d in sorted(r.defs.items()) if HANDLER.match(l) and isinstance(d[-1]['file'], File) and d[-1]['file'].kind != 'stock']
    if named:
        out.append('     %d handlers bound to an object\'s name or class (<name>::vehicle::onX and the like): %s%s' % (
            len(named), ', '.join(d['name'] for d in named[:6]), ' ...' if len(named) > 6 else ''))
    remotes = [d[-1]['name'] for l, d in sorted(r.defs.items()) if l.startswith('remote') and isinstance(d[-1]['file'], File) and d[-1]['file'].kind != 'stock']
    if remotes: out.append('     %d remote functions (any machine can call them with remoteEval): %s%s' % (len(remotes), ', '.join(remotes[:8]), ' ...' if len(remotes) > 8 else ''))
    out.append('')
    # 6
    if K in ON_CHAIN and not (K == 'server' and not r.effect('initScoreBoard')): columns = scoreboard(r, out)
    else:
        columns = []
        out.append('6. THE SCOREBOARD: %s' % ('none before a map loads: the map or the library it execs defines initScoreBoard()' if K == 'server' else 'not read, as part 5'))
    if K == 'server' and columns: out.append('   (a map or a library that defines initScoreBoard() again replaces this one)')
    out.append('')
    # 7
    out.append('7. OUTSIDE THE CHAIN')
    seen, n = set(), 0
    reached, idle = r.reach(), 0
    for f in own:
        for c in f.facts['calls']:
            low = c['name'].lower()
            if c.get('method') or low in seen or low in r.defs or low in r.commands or low in KEYWORDS: continue
            seen.add(low)
            if low not in reached: idle += 1; continue           # called only by code that never runs: nothing needs it
            n += 1
            if n <= 20: out.append('     %s()  called at %s:%d: %s' % (c['name'], f.name, c['line'], r.resolve(c['name'])))
    if idle: out.append('     (%d more names are called only inside functions that nothing calls: they need no definition)' % idle)
    if n > 20: out.append('     ... and %d more' % (n - 20))
    for fn in columns:
        if not r.effect(fn) and fn.lower() not in r.commands and fn.lower() in reached:
            n += 1; out.append('     %s  named as a scoreboard column: %s' % (fn, r.resolve(fn)))
    for b, why in r.missing: out.append('     %s (%s): not at hand' % (b, why))
    if not n and not r.missing: out.append('     nothing: every name the %s call is defined in the chain or is a command' % ('map\'s own files' if a_map else 'file and what it execs'))
    if n and not a_map: out.append('     (a map, or a script that runs before this file, may define a name listed above: neither is in this reading)')
    if r.missing: out.append('     (a name listed above may be defined in a file that is not at hand)')
    return out


def one_function(r, name):
    out = ['%s(): every definition, in the order the game loads them' % name]
    if r.kind != 'map': out.append('   (%s is read as: %s)' % (r.main_name, r.kind_text() if r.kind != 'unknown' else 'a map script, though its kind is not known'))
    ds = r.defs.get(name.lower(), [])
    if not ds: out.append('   ' + r.resolve(name))
    for i, d in enumerate(ds):
        out.append('   %d. %-34s %s' % (i + 1, r.where(d), 'IN EFFECT' if d is ds[-1] else 'replaced'))
    for l in r.lost:
        if l[2].lower() == name.lower(): out.append('   written at %s:%d, in or below the statement that holds the syntax error at line %d: never defined' % (l[0].name, l[1], l[3]))
    if ds:
        d = ds[-1]; body = r.body_of(d)
        if body:
            out.append(''); out.append('the one in effect, %s:' % r.where(d))
            out.append('function %s(%s)' % (d['name'], ', '.join(d['params']) if isinstance(d['params'], list) else '...'))
            out += body.split('\n')[:80]
            out.append(''); out.append('what it reads, and where those values change:')
            show_changes(r, r.values(body), '   ', out)
            out.append('what it calls:')
            for c in r.calls_in(body): out.append('   %s: %s' % (c, r.resolve(c)))
    why = r.reach().get(name.lower())
    out.append('')
    if why == NOT_TOLD:
        out.append('is it called by anything the game runs?  not known from this file: nothing in this reading calls it, but a map, a key, the console or '
                   'another machine may')
    else: out.append('is it called by anything the game runs?  %s' % ('yes: first reached from ' + why if why else
               'nothing in this reading calls it; the file\'s kind is not known, so a script that execs it may' if r.kind == 'unknown' else
               'NO: nothing the game runs calls it (callbacks, top level, scoreboard columns, and what those call): the map needs no definition of it'))
    whose = 'the map\'s own files' if r.kind == 'map' else 'this file and what it execs'
    out.append('who calls it, in %s:' % whose)
    n = 0
    for f in dict.fromkeys(r.order):
        if f.kind == 'stock': continue
        for c in f.facts['calls']:
            if c['name'].lower() == name.lower(): n += 1; out.append('   %s:%d, in %s' % (f.name, c['line'], (c.get('fn') or 'the top level')))
        for m in re.finditer(r'\$ScoreBoard::\w+ColumnFunction\d+\s*=\s*"%s"' % re.escape(name), f.clean, re.I):
            n += 1; out.append('   %s:%d, named as a scoreboard column' % (f.name, f.line(m.start())))
    if not n: out.append('   nobody in ' + whose + ' (the game or a library may call it by name)')
    return out


def read_tables(no_defaults, libs):
    """(function table by stock file, command names, folders of stock scripts). A .csv among libs is a function table
    (stock_functions.csv: name, params, file, calls); the defaults fill what is not given, unless no_defaults."""
    table, commands = {}, set()
    tabs = [l for l in libs if l.lower().endswith('.csv')]; libs = [l for l in libs if not l.lower().endswith('.csv')]
    if not no_defaults:
        d = cs_lint.find_default(['cs_command_reference.csv'])
        if d:
            with open(d, newline='', encoding='utf-8', errors='replace') as f:
                commands = {row['name'].lower() for row in csv.DictReader(f) if row.get('name')}
        if not tabs:       # beside this script; in the source tree, in the skill folder it is copied into
            d = cs_lint.find_default(['stock_functions.csv', os.path.join('.claude', 'skills', 'starsiege-cs-scripting', 'scripts', 'stock_functions.csv')])
            tabs = [d] if d else []
        if not libs:
            d = cs_lint.find_default([os.path.join('..', 'game_scripts', 'stock1004')], want_dir=True)
            if d: libs = [d]
    for d in tabs:
        with open(d, newline='', encoding='utf-8', errors='replace') as f:
            for row in csv.DictReader(f):
                if row.get('name') and row.get('file'):
                    table.setdefault(row['file'].lower(), []).append((row['name'], int(row.get('params') or 0)))
                    STOCK_CALLS.setdefault((row['file'].lower(), row['name'].lower()), (row.get('calls') or '').split())
    return table, commands, libs


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('file'); ap.add_argument('--lib', action='append', default=[]); ap.add_argument('--function')
    ap.add_argument('--as', dest='kind', choices=ON_CHAIN[:3] + ('client',)); ap.add_argument('--all', action='store_true'); ap.add_argument('--no-defaults', action='store_true'); ap.add_argument('--server')
    opt = ap.parse_args(argv)
    bad = [p for p in [opt.file] + opt.lib + ([opt.server] if opt.server else []) if not os.path.exists(p)]
    if bad: print('cs_read.py: no such file or folder: ' + ', '.join(bad), file=sys.stderr); return 2
    odd = [p for p in opt.lib if os.path.isfile(p) and not p.lower().endswith(('.cs', '.csv'))]
    if odd: print('cs_read.py: --lib takes a folder, a .cs library file or a function table (.csv): ' + ', '.join(odd), file=sys.stderr); return 2
    files = [p for p in opt.lib if os.path.isfile(p) and p.lower().endswith('.cs')]
    table, commands, libs = read_tables(opt.no_defaults, [p for p in opt.lib if p not in files])
    r = Reading(opt.file, libs, table, commands, server=opt.server, libfiles=files, kind=opt.kind)
    print('\n'.join(one_function(r, opt.function) if opt.function else report(r, opt.all)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
