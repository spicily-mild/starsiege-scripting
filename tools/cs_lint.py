#!/usr/bin/env python3
"""Syntax checker and cross-referencer for Starsiege console scripts (.cs), standard library only.
Free to use and share; not to be sold.

An independent implementation of the script language's token and grammar rules as observed in
Starsiege 1.000-1.004 (the same AST node classes as the Darkstar console; behaviour checked
against the exe and against every stock script). It is an analysis tool, not the engine's parser.

usage:
  cs_lint.py [options] file.cs|dir [...]        (a wildcard such as maps/*.cs is expanded here, for Windows)

  --commands FILE  engine command names: a CSV with a 'name' column (cs_command_reference.csv) or
                   a plain list, one name per line. May be repeated.
  --lib PATH       where functions count as defined without being reported on: a .cs file, a
                   folder of them (the stock libraries), or a CSV with name,params columns made
                   by --list-functions. May be repeated. Added to the stock libraries (below),
                   which are read too unless --no-defaults is given.
  --tags FILE      known tag names (a CSV with a 'tag' column, or one name per line); with it,
                   IDxxx tags that are defined nowhere are reported
  --allow NAME     accept this command name; NAME* accepts a whole prefix (for add-ons such as
                   memstar's gl* and String::* commands). May be repeated.
  --mis FILE.mis   the mission the script belongs to: complete "MissionGroup/..." path strings
                   are checked against its object tree (needs mis_tree.py next to this file)
  --mis-dir DIR    folder searched (recursively) for <script name>.mis; a .mis with the script's
                   name in the script's own folder is always tried first
  --exe 1000|1004|improved   the build the script is for (default 1004, the latest release). With 1000, each call
                   to one of the 79 commands retail 1.000 does not have is reported (column
                   'retail_1000' of the commands CSV: every ME::, LS:: and Popup:: command among them;
                   the 1.000 exe answered "Unknown command" for each one called, all but the nine Ted::
                   commands [R, 1.000]; all but ignorePlayer and LS::flushTypes, which are 1.004's, came
                   with the 1.003 patch [E]). It accepts the eight commands only 1.000
                   has: LSCreate, LSRules, LSTextures, LSScript, LSApplyTextures, LSApplyLandScape and
                   LSEditor (1.003 renamed each to LS::Create, LS::Rules ...) and MissionEditor
                   (dropped in 1.003). With 1004 a call to one of those eight is reported.
                   improved: Starsiege Improved, a build made from 1.004: every rule for 1004 holds, and the commands
                   it adds (improved_names.csv) are known, with their argument counts where those are known. For the
                   other two a call to one of them is reported as an unknown command, with a word that Improved has
                   it, unless it runs only behind the test  if (isFunction("NAME"))  for such a name
  --strict         also report style-level findings: calls that pass more arguments than a script
                   function declares, % variables used at file scope, and a map's callback that
                   leaves out only the library's mission-log call
  --disable RULE   do not report this rule; several with commas or by repeating the option. Every
                   finding ends with its rule's name in brackets
  --only RULE      report only these rules (a syntax error is always reported)
  --rules          list every rule with what it reports, and stop
  --version        print the version and stop
  --json           print the collected facts and messages as JSON instead of text
  --list-functions print "name,params,file,calls" for every function defined in the files and stop
                   (the output is a valid --lib file: a way to carry the stock libraries' function
                   names, and the names each body calls, around without the scripts themselves)
  --no-defaults    do not look for the tables below; use only what the options name
  -q, --quiet      no summary line

Defaults. When an option is not given, these are used if they exist, looked for next to this file
and in ../docs, ../data, ../out and ../references beside it: cs_command_reference.csv
(--commands), tags.csv or cs_tags.txt (--tags), ../game_scripts/stock1004 or stock_functions.csv
(--lib), ../game_missions (--mis-dir), improved_names.csv (the names Starsiege Improved adds; a table
in another place is named with --commands). A script that the checked file exec()s is read as a
library when it sits in the same folder.

What it reports per file (E = error, W = warning):
  E  the first syntax error (such as .5 for 0.5, a prefix ++, /* */, a keyword not in lower case). The
     engine prints "<file> Line: N - SYNTAX ERROR.", runs the complete
     top-level statements BEFORE the broken one, and silently drops that statement and everything
     after it (a broken function body drops the whole function and the rest of the file)
  E  an if inside 23 others, an 'else if' counting one deeper: the game calls the 24th condition of a
     chain, or the 24th nested if, a SYNTAX ERROR, and in eval() text it ends the server [R, 1.004
     and 1.000]; 160 separate if blocks one after another loaded
  W  up to three stray characters at the very end, as left by .vol extractors (the rest of the
     file is then checked)
  W  calls to names that are neither an engine command nor defined in the given files/libs, with
     the closest known name when there is one
  W  suspect constructs: '=' as an if condition, single-colon callback names,
     a function defined twice, a function named like an engine command, a %local that is read
     but never set in its function, a bare word compared or computed with where the function has
     a %local of that name (the % left out), tags that are defined nowhere (with --tags)
  W  game-level mistakes: unknown order() keywords and values, callback names the engine never
     calls, team tags used the wrong way round (getTeam/setTeam take the starred text, say() the
     bare number), script text for schedule()/eval() that does not parse or ends without ;, %locals inside
     schedule() text
  W  wrong number of arguments, for commands whose range is known (min_args/max_args columns of
     the commands CSV; basis 'traced' = read from the handler, 'usage' = the engine's usage text,
     'sweep' = the usage line retail 1.000 prints when the command is called with no arguments)
  W  "MissionGroup/..." paths that do not exist in the mission file
  W  what game runs showed (1.003r and 1.004): a multiplayer script that makes vehicles and never deletes
     MissionCleanup's members (they survive every mission change); a newObject vehicle the file never
     places (it starts under the map); getPosition of a just-made vehicle right after placing it; a function that
     rebuilds the scoreboard on a timer; createServer(); a client-only command in a server-side script
     (column 'side' of the commands CSV)
  W  what game runs showed (1.003r and retail 1.000): newObject forms that end the server
     (a vehicle id of the wrong class or unknown, a .dis in a StaticShape, a .dts in a StaticInterior) or make
     nothing (class Drone, extra arguments); setPilotId or a Pilot block with an id of 1-15 (on a server these read the campaign roster,
     which multiplayer never fills: no pilot on 1.004 [E], the server ends on 1.000 [R]);
     the value of setPilotId() or order() used (they have none); getTeam() of a path string (reads Neutral);
     exec of a file the script writes itself with no appendSearchPath()
  W  setPilotId() on the same vehicle at every pass of a function that schedules itself (each call leaves about 2.6 KB of
     the server's memory taken: read in the exe, retail 1.000 and 1.004); playerManager::vehicleIdToPlayerNum()
     compared with 2048 (it gives 0 for an AI); a function that schedules itself again without one of the arguments
     it uses
  W  a Pilot block that leaves out one of its ten fields (read in the exe, retail 1.000 and 1.004: the
     field holds whatever was in memory; every stock block sets all ten)
  W  the stock and community way of redefining a callback (copy the chain's last definition, then
     append): a multiplayer map's callback that calls none of what the earlier definition on its chain
     calls, directly or through the map's own functions, while the map calls those nowhere else (the
     stock bodies from ../game_scripts/stock1004, or the 'calls' column of stock_functions.csv);
     DMstdLib's vehicle::onDestroyed without its log and death-message steps. Where only a mission-log
     call is left out (logStandardMissionStart() in onMissionLoad(), as 23 of the 24 stock maps with
     their own onMissionLoad() do), the finding needs --strict
A file with a line  // cs_lint: skip-file  is not checked (for test files that are wrong on purpose).
A line that ends in  // cs_lint: ok  (best with the reason: // cs_lint: ok, deleted in the same call) has its
W findings passed; a syntax error (E) is never passed. The summary counts what was passed.
Exit status: 1 if any file has a syntax error, otherwise 0 (warnings do not change it); 2 for a wrong
command line.
"""
import sys, os, re, csv, json, argparse, difflib, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                           # for mis_tree and cs_read

VERSION = '1.5'

# ======================================================================================================================
# HOW THIS FILE IS LAID OUT
#
#   Part 1  the word lists     what the game knows: order keywords, callback names, vehicle ids. Plain lists; a name
#                              is added by typing it into its list.
#   Part 2  the rules          one function for each rule, in the order --rules prints them. A rule's name is the text
#                              in brackets at the end of a finding: search this file for it and you are at its function.
#   Part 3  the machinery      the reader of the script language (lexer, parser), what a rule is handed (Script, Known),
#                              the tables, the command line. A rule can be added or changed without reading Part 3.
#
# A rule is a function with the line  @rule(name, 'W', what it reports)  above it. It is handed the script as s and
# gives back each finding as  yield line, text. The manual (CS_LINT.md, "Adding or changing a rule") shows it step by
# step and lists what s holds; test_cs_lint.py is run after every change (python test_cs_lint.py).
# ======================================================================================================================

RULES = {}              # rule name -> (severity, what it reports), in the order of Part 2; --rules prints it
CHECKS = {}             # rule name -> its function
STRICT_RULES = set()    # reported only with --strict
PARSE_RULES = []        # rules that need the script's text and nothing else: analyse() reports these (other tools call it)


def rule(name, severity, what, strict=False, parse=False):
    """Marks the function below it as the rule `name`. severity: 'W' a warning, 'E' a syntax error. what: one line
    for --rules and the manual. strict=True: reported only with --strict. parse=True: the rule looks only at the
    script's own text (no table, no other file, nothing on the disk), so analyse() can report it too."""
    def register(fn):
        if name in RULES: raise ValueError("two rules are called '%s'" % name)
        RULES[name] = (severity, what); CHECKS[name] = fn
        if strict: STRICT_RULES.add(name)
        if parse: PARSE_RULES.append(name)
        return fn
    return register


class Msg(str):
    """A finding's text that also carries the name of its rule (.rule), and (.at) the path of the file it is in when
    that is not the file checked (a library on the checked map's chain): the line is then that file's."""
    def __new__(cls, rule, text, at=None):
        s = super().__new__(cls, text); s.rule = rule; s.at = at if at is not None else getattr(text, 'at', None); return s


class At(str):
    """A rule's finding text for a line of another file (path): yield line, At(text, path). check() keeps it in Msg.at."""
    def __new__(cls, text, path):
        s = super().__new__(cls, text); s.at = path; return s


# ======================================================================================================================
# PART 1: THE WORD LISTS
# ======================================================================================================================

# order(vehicle, Keyword, value): the keywords the engine knows, in lower case, and what each takes after it:
#   0 nothing, 1 a value, 's' a speed word, 'b' a switch (true/on/set switch it on), None not judged. Formation is not
#   judged: stock scripts give it a formation name and also call it bare (missionStdLib.cs onJoinOnMe():
#   orderSquadMate($Order::Recipient, Formation); HA3.cs, HB4.CS, training4.cs) [S]; what the bare form does is not recorded
ORDERS = {'clear': 0, 'attack': 1, 'guard': 1, 'formation': None, 'speed': 's', 'retreat': 0, 'rotation': None,
          'height': None, 'flythrough': 'b', 'zigzag': 'b', 'acknowledge': 'b', 'makeleader': 'b',
          'holdfire': 'b', 'holdposition': 'b', 'cloak': 'b', 'useactiveradar': 'b', 'shutdown': 'b'}
BOOL_TRUE, BOOL_FALSE = {'true', 'on', 'set'}, {'false', 'off', '0'}
SPEEDS = {'low', 'medium', 'high'}

# the callbacks the engine calls, per kind of object, in lower case: vehicle::onDestroyed is 'ondestroyed' under 'vehicle'
EVENTS = {
    'vehicle': {'onadd', 'onattacked', 'onenabled', 'ondisabled', 'ondestroyed', 'onarrived', 'onscan',
                'onspot', 'onnewleader', 'onnewtarget', 'ontargeted', 'onmessage', 'onaction'},
    'structure': {'onadd', 'onattacked', 'ondestroyed', 'ondisabled', 'onenabled', 'onscan'},
    'turret': {'onadd', 'onattacked', 'ondestroyed', 'ondisabled', 'onenabled'},
    'trigger': {'onadd', 'oncontact', 'ondisabled', 'onenabled', 'onenter', 'onleave'},
    'player': {'onadd', 'onremove'},
}
HELPERS = {'vehicle::ondestroyedlog', 'player::onaddlog', 'player::onremovelog'}   # stock library functions

# the words of ORDERS and EVENTS as the stock scripts write them, for the messages (the lists above are lower case)
SHOWN = {w.lower(): w for w in (
    'Clear', 'Attack', 'Guard', 'Formation', 'Speed', 'Retreat', 'Rotation', 'Height', 'FlyThrough', 'ZigZag',
    'Acknowledge', 'MakeLeader', 'HoldFire', 'HoldPosition', 'Cloak', 'UseActiveRadar', 'ShutDown',
    'onAdd', 'onAttacked', 'onEnabled', 'onDisabled', 'onDestroyed', 'onArrived', 'onScan', 'onSpot', 'onNewLeader',
    'onNewTarget', 'onTargeted', 'onMessage', 'onAction', 'onContact', 'onEnter', 'onLeave', 'onRemove')}


def shown(words):
    """Lower-case words of ORDERS or EVENTS, sorted, in the spelling of the stock scripts, joined with commas."""
    return ', '.join(SHOWN.get(w, w) for w in sorted(words))

# vehicle ids per class, from the stock datVehicle.cs (buildHerc/buildTank/buildFlyer/buildDrone); drones are made as Tank
VEH_IDS = {
    'herc': {1, 2, 3, 4, 5, 10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 27, 28, 29, 30, 33, 35, 36, 37, 38, 39, 40, 42, 43, 44,
             50, 52, 55, 56},
    'tank': {6, 7, 8, 15, 16, 17, 25, 26, 31, 32, 41, 45, 51, 90, 133, 134, 137, 138, 150,
             60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 94, 95, 96, 135, 136},
    'flyer': {9, 18, 19, 91, 92, 93, 110, 111, 130, 131, 132},
}

# Commands of retail 1.000 that the 1.003 patch renamed or dropped, so they are in no row of the command table (whose
# rows are the commands of 1.004): lower case -> (as written, the later name or None). In the 1.000 exe's strings and
# not in 1.003's or 1.004's [E, every build compared]; Dynamix's stdlib.cs of the 1.000 disc calls all eight (its
# terrain-building function and lse(); MissionEditor("simCanvas", SERVER)) [S]; stock 1.004's stdlib.cs still calls
# the seven LS... ones in terrain() and lse() (lines 242-248, 349-354), which 1.004's exe no longer knows [S; E].
ONLY_1000 = {
    'lscreate': ('LSCreate', 'LS::Create'), 'lsrules': ('LSRules', 'LS::Rules'),
    'lstextures': ('LSTextures', 'LS::Textures'), 'lsscript': ('LSScript', 'LS::Script'),
    'lsapplytextures': ('LSApplyTextures', 'LS::ApplyTextures'),
    'lsapplylandscape': ('LSApplyLandScape', 'LS::ApplyLandScape'), 'lseditor': ('LSEditor', 'LS::Editor'),
    'missioneditor': ('MissionEditor', None),
}
ONLY_1004 = {'ignoreplayer', 'ls::flushtypes'}   # the two commands 1.004 added; 1.003 has the other 77 that 1.000 lacks [E]

TEAM_TAGS = {'idstr_team_red', 'idstr_team_blue', 'idstr_team_yellow', 'idstr_team_purple', 'idstr_team_neutral'}

# commands that take script text: which argument holds it (counted from 0), and whether the text runs later, outside
# the calling function
CODE_ARG = {'schedule': (0, True), 'eval': (0, False), 'addgeneralorder': (1, True), 'addsquadorder': (1, True)}

# commands that make a vehicle, and names of functions of other files that sound as if they did
MAKERS = {'newobject', 'cloneobject', 'clonevehicle', 'loadobject'}
SOUNDS_MADE = re.compile(r'(?i)make|create|spawn|clone|drop|new|add|build|load|generat')

# bindAction / bindCommand words (the exe's keyword tables [E]; every one of the 845 stock calls passes this check)
BIND_DEV = re.compile(r'(?i)^(keyboard|mouse|joystick|device)\d*$')
BIND_EVENTS = {'make', 'break', 'move'}
BIND_OBJ = re.compile(r'(?i)^(xaxis|yaxis|zaxis|rxaxis|ryaxis|rzaxis|slider|pov|xpov|ypov|upov|dpov|lpov|rpov|button|key)\d*$')
BIND_MODS = {'shift', 'control', 'alt', 'l_shift', 'r_shift', 'l_control', 'r_control', 'l_alt', 'r_alt'}
BIND_OPTS = {'none', 'value', 'flip', 'center', 'square', 'cube', 'deadzone', 'scale'}

# The stock libraries a map must exec itself (stock loadMission loads stdlib.cs and missionStdLib.cs for every map;
# multiplayerStdLib.cs, DMstdLib.cs and CTFstdLib.cs only when the map's exec() tree loads them [S]): lower case -> as written
GATED_LIBS = {'multiplayerstdlib.cs': 'multiplayerStdLib.cs', 'dmstdlib.cs': 'DMstdLib.cs', 'ctfstdlib.cs': 'CTFstdLib.cs'}

# Engine commands a script may define again without a finding. The scoreboard's counting commands are among them: a
# map counts its own way by defining a function of the name its column holds, as stock WAR_Martian_Standoff.cs does
# with getKills and getTeamKills [S]. Stock stdlib.cs defines loadSinglePlayMission() (the campaign's next mission) [S].
MAY_BE_REDEFINED = ('focus', 'unfocus', 'getkills', 'getdeaths', 'getteamkills', 'getteamdeaths', 'loadsingleplaymission')

LOG_NOTE = {   # missionStdLib.cs's mission-log calls: what they write, and what the stock maps do with them [S]
    'logstandardmissionstart': "logStandardMissionStart() writes \"Mission Started\" and the server's settings to the mission log, "
                               "only when $missionLogFile is set; 23 of the 24 stock maps with an onMissionLoad() of their own leave it out",
    'logstandardmissionend': "logStandardMissionEnd() writes the final scores to the mission log, only when $missionLogFile is set",
    'player::onaddlog': "player::onAddLog() writes the join to the mission log, only when $missionLogFile is set",
    'player::onremovelog': "player::onRemoveLog() writes the leaving to the mission log, only when $missionLogFile is set",
    'vehicle::ondestroyedlog': "vehicle::onDestroyedLog() writes the kill to the mission log, only when $missionLogFile is set",
}

# How a script is known by its text (regular expressions)
VEHICLE_MADE = re.compile(r'\b(?:newObject\s*\(\s*[^,()]+,\s*"?(?:Herc|Tank|Flyer|Drone)"?\s*[,)]|cloneVehicle\s*\()', re.I)
NEW_VEHICLE = re.compile(r'\bnewObject\s*\(\s*[^,()]+,\s*"?(?:Herc|Tank|Flyer|Drone)"?\s*[,)]', re.I)
MP_SCRIPT = re.compile(r'exec\s*\(\s*"?(?:multiplayerStdLib|DMstdLib|CTFstdLib|(?:dm|ctf|war|tdm)_\w+)(?:\.cs)?"?\s*\)', re.I)
# a script removes its vehicles when it deletes MissionCleanup's members itself (Hunter), or moves its vehicles into MissionGroup, whose
# members are deleted with it (stock WAR_Martian_Standoff.cs: addToSet("MissionGroup", %clone);), or into a group the
# script makes and puts into MissionGroup ([OF] Pincushion, MapVote.cs: addToSet(getObjectId("MissionGroup"), %mid);)
CLEANS_UP = r'getNextObject\s*\(\s*"?MissionCleanup|addToSet\s*\(\s*(getObjectId\s*\(\s*)?"?MissionGroup'
PLACES = r'\b(reDrop|setPosition|warp|dropPod|randomTransport)\s*\('       # the commands that put a vehicle somewhere
SKIP_FILE = re.compile(r'^\s*//\s*cs_lint:\s*skip-file\b', re.I | re.M)
OK_LINE = re.compile(r'//\s*cs_lint:\s*ok\b', re.I)      # a line whose W findings are intended

LATE_HANDLER = ("the engine fixes a vehicle's handlers when the vehicle is made (its name, then its script class): a "
                "vehicle that already exists when this definition runs keeps the plain vehicle::%s [R, 1.004, 1.000 and 1.003r]")


# ======================================================================================================================
# PART 2: THE RULES, one function each, in the order --rules prints them
#
# What a rule is handed, as s (the class Script in Part 3 has the full list):
#   s.functions     the functions the script defines: each has ['name'], ['params'], ['line']
#   s.calls         every call: ['name'], ['line'], ['argc'] (how many arguments), ['args'], ['fn'] (the function it is in)
#   s.typed_calls   the same without the calls found inside schedule() and eval() text
#   s.code          the script's text with every comment blanked;  s.masked: the insides of "strings" blanked as well
#   s.facts         everything else the parser noted (strings, tags, object blocks ...)
#   s.known         the tables and the other files: s.known.commands, s.known.functions, s.known.tags ...
# Small helpers: calls_to(list, 'name', ...), arg_word(call, i), arg_number(call, i), find(text, regex), line_at(text, pos).
# ======================================================================================================================


# ---- the file as a whole -------------------------------------------------------------------------------------------

def old_console_form(s):
    """True when nothing of the file could be read and the statement that failed to parse is a command word followed
    by space-separated arguments, with no parentheses and no ';' (the older console form used by the terrain editor
    scripts in ted.vol)."""
    def look():
        r = s.facts
        if not (r['error'] and not r['functions'] and not r['calls']): return False
        if r.get('dropped') and (r['dropped']['functions'] or r['dropped']['calls']): return False
        lines = s.text_cr.split('\n')
        n = r['error'][0]
        if not 1 <= n <= len(lines): return False
        line = re.split(r'//|#', re.sub(r'"[^"]*"', '""', lines[n - 1]))[0].strip()
        return bool(re.match(r'^[A-Za-z_][\w:]*(\s+[^\s(;{}]+)*$', line))
    return s.memo('old_console_form', look)


# The two messages of a file saved with a Unicode mark: nothing of such a file runs, so the usual "drops this statement
# and everything after it" does not fit them; the syntax rule prints them as they are.
WHOLE_FILE = ('the file starts with a UTF-8 mark', 'the file was saved as Unicode (UTF-16)')


@rule('syntax', 'E', "the first syntax error of the file: the game runs what is above it and drops the rest")
def syntax(s):
    """The parser (Part 3) stops at the first statement it cannot read and notes it as s.facts['error']."""
    if s.facts['error'] and not old_console_form(s):
        line, why = s.facts['error']
        if why.startswith(WHOLE_FILE): yield line, why
        else: yield line, ('syntax error: %s  (the engine drops this statement and everything after it in the file; '
                           'nothing below it is checked: fix it and run the checker again)' % why)


@rule('trailing-chars', 'W', "up to three characters at the very end that do not parse (left by .vol extractors)", parse=True)
def trailing_chars(s):
    """Files pulled out of a .vol by the usual extractors keep the volume's padding: one to three stray bytes at the
    end (entries are aligned to four bytes). study() found that the file parses without them."""
    if s.facts['trailing']:
        line, junk = s.facts['trailing']
        yield line, ("the file ends with %d character(s) (%r) that do not parse. In a copy taken out of a "
                     ".vol they are the volume's padding and the game never sees them; if they were typed "
                     "(a ';' after a function's closing brace is the usual one) the game prints a syntax "
                     "error for this line but loses nothing, since no statement follows. Delete them"
                     % (len(junk), junk))


@rule('old-console-form', 'W', "a file in the older console form (set X y), which this checker does not read")
def old_console(s):
    if old_console_form(s):
        yield s.facts['error'][0], ("this file is not in the function-call syntax (name(arguments);) that this checker knows: it uses "
                                    "the older console command form, a command word followed by space-separated arguments (set X y, alias a \"b\", "
                                    "editBox \"title\" ...). The scripts in ted.vol (the terrain editor's) are written this way. Not checked.")


@rule('block-comment', 'W', "/* is not a comment in this language", parse=True)
def block_comment(s):
    """/* outside a // or # comment and outside a string."""
    for ln, raw in enumerate(s.lines, 1):
        if '/*' not in raw: continue
        code = re.sub(r'"(\\.|[^"\\])*"', '""', raw)
        code = re.split(r'//|#', code)[0]
        if '/*' in code: yield ln, "'/*' is not a comment in this language (only // and # are)"


# ---- the language --------------------------------------------------------------------------------------------------

@rule('assign-in-if', 'W', "= where == was meant, as an if condition", parse=True)
def assign_in_if(s):
    for line in s.facts['if_assigns']:
        yield line, "assignment '=' used as an if condition (did you mean '=='?)"


@rule('single-colon', 'W', "a function name with one ':' where '::' was meant", parse=True)
def single_colon(s):
    for f in s.functions:
        if f['name'].count(':') and not re.fullmatch(r'[A-Za-z_0-9]+(::[A-Za-z_0-9]+)*', f['name']):
            yield f['line'], "function name '%s' has a stray ':' (callbacks use '::'); the engine will never call it by the intended name" % f['name']


@rule('global-param', 'W', "a $global as a function parameter", parse=True)
def global_param(s):
    for line, name in s.facts['global_params']:
        yield line, "parameter %s is a global ($); parameters are normally %% locals" % name


@rule('unset-local', 'W', "a %local that is read but never set in its function (it is empty)", parse=True)
def unset_local(s):
    """s.facts['scopes'] has, for each function, the %locals it sets (its parameters among them) and those it reads.
    Not judged: a function that calls eval() or exec(), since text or a file run in its frame may set locals."""
    for sc in s.facts['scopes']:
        if sc['dynamic']: continue
        for name, line in sorted(sc['read'].items(), key=lambda x: x[1]):
            if name not in sc['set']:
                yield line, "%s is read in '%s' but never set there and is not a parameter, so it is always empty (a typo?)" % (name, sc['fn'])


@rule('bare-local', 'W', "a bare word in a comparison or sum where the function has a %local of that name (the % left out)", parse=True)
def bare_local(s):
    """A bare word compared or computed with (not one joined with @: that is a name being built)."""
    for sc in s.facts['scopes']:
        for word, line, op in dict.fromkeys(sc['bare']):
            if '%' + word.lower() in sc['set']:
                yield line, ("'%s' beside '%s' is a bare word, which the game reads as the text \"%s\" [E], not "
                             "as a variable; this function has %%%s: write %%%s if the variable was meant"
                             % (word, op, word, word, word))


@rule('redefined', 'W', "a function defined twice in one file: the later one replaces the earlier", parse=True)
def redefined(s):
    """Only definitions at the top of the file: one inside a function or an if/while/for takes effect only when that
    code runs [R, 1.004, 1.000, 1.003r] (stock show.cs defines Game::EndFrame in three functions, one per display mode)."""
    first = {}
    for f in s.functions:
        low = f['name'].lower()
        if not f.get('top', True): continue
        if low in first:
            yield f['line'], "function '%s' is defined again here (first at line %d); the later definition replaces the earlier one" % (f['name'], first[low])
        else:
            first[low] = f['line']


# ---- names: commands, functions, tags (these need the tables) ------------------------------------------------------

@rule('shadows-command', 'W', "a script function with the name of an engine command replaces the command")
def shadows_command(s):
    k = s.known
    if not k.commands: return
    for f in s.functions:
        low = f['name'].lower()
        if low in k.improved and (f['name'], f['line']) in improved_guards(s)['stock_functions']: continue   # a stand-in for the stock game
        if low in k.commands and low not in MAY_BE_REDEFINED:
            yield f['line'], ("function '%s' has the same name as an engine command and replaces it for every script "
                              "loaded afterwards, in every later map too; make sure it is intended, or give the function a name "
                              "of its own" % f['name'])


def unknown_names(s):
    """The first call of every name that nobody defines, in the order of the file: [(call, 'dot' or 'plain')]. 'dot' is
    %x.f(...), which calls dot_op_f(%x, ...) [R, DotOp, 1.003r and 1.000]. A name is known when it is an engine
    command, a function of the files and libraries given, or allowed with --allow. A call that runs only on Starsiege
    Improved (improved_guards) is passed over: the next call of the name counts."""
    def look():
        k = s.known; out, seen = [], set()
        for c in s.calls_and_columns:
            n = ('dot_op_' if c.get('method') else '') + c['name'].lower()
            if n in k.commands or n in k.functions or n in seen or n in k.allow or n.startswith(k.allow_prefix or ('\0',)): continue
            if n in k.improved and only_on_improved(s, c): continue
            seen.add(n); out.append((c, 'dot' if c.get('method') else 'plain'))
        return out
    return s.memo('unknown_names', look)


def one_edit(a, b):
    """True when b is a with one letter added, dropped or changed, or two neighbouring letters swapped (ehco: echo)."""
    if a == b or abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b):
        d = [i for i in range(len(a)) if a[i] != b[i]]
        return len(d) == 1 or (len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]])
    if len(a) > len(b): a, b = b, a
    i = next((i for i in range(len(a)) if a[i] != b[i]), len(a))
    return a[i:] == b[i + 1:]


def close_name(low, pool):
    """The known name closest to a misspelt one (lower case), or None: difflib's closest, else, for a short name that
    difflib's measure passes by (ehco, sya), the first known name one typing slip away."""
    near = difflib.get_close_matches(low, pool.keys(), n=1, cutoff=0.8)
    if near: return near[0]
    if len(low) < 3: return None
    return next((n for n in sorted(pool) if one_edit(low, n)), None)


@rule('unknown-call', 'W', "a call to a name that is no engine command and no function of the files given")
def unknown_call(s):
    k = s.known
    if not k.commands: return
    err = (s.facts['error'] or (0, ''))[1]
    for c, kind in unknown_names(s):
        if kind != 'plain' or c.get('column'): continue      # a scoreboard column's name: scoreboard-function reports it
        if "'%s' is not a keyword" % c['name'] in err: continue     # 'If (...)': the syntax error names it already
        old = ONLY_1000.get(c['name'].lower())
        if old:
            yield c['line'], ("call to '%s', a command of retail 1.000 only: the 1.003 patch %s, so 1.003 and 1.004 print "
                              "'%s: Unknown command.' (--exe 1000 for a script meant for 1.000)" % (
                                  c['name'], "renamed it '%s'" % old[1] if old[1] else 'dropped it', c['name']))
            continue
        if c['name'].lower() in k.improved:                          # with --exe improved it is a known command
            yield c['line'], ("call to '%s', which is not an engine command or a function defined in the files given: of the "
                              "game's builds only Starsiege Improved has it (--exe improved for a script meant for that build)" % c['name'])
            continue
        near = close_name(c['name'].lower(), k.suggest_pool)
        hint = " (did you mean '%s'?)" % k.suggest_pool[near] if near else ''
        yield c['line'], "call to '%s', which is not an engine command or a function defined in the files given%s" % (c['name'], hint)


@rule('dot-call', 'W', "%x.f(...) calls dot_op_f(%x, ...), and no dot_op_f is defined")
def dot_call(s):
    if not s.known.commands: return
    for c, kind in unknown_names(s):
        if kind == 'dot':
            yield c['line'], ("'.%s(...)' calls the function dot_op_%s, with the value before the dot as its first "
                              "argument; no dot_op_%s is defined in the files given (the game prints 'dot_op_%s: Unknown command.' "
                              "and returns False)" % (c['name'], c['name'], c['name'], c['name']))


@rule('class-not-call', 'W', "'echo hello;' declares an object, it calls nothing")
def class_not_call(s):
    """echo hello;  is  Class name;  to the engine [R, ParserForms 7]."""
    k = s.known
    if not k.commands: return
    for d in s.facts['datablocks']:
        low = d['cls'].lower()
        if d['name'] and not d['slots'] and (low in k.commands or low in k.functions):
            yield d['line'], ("'%s %s;' declares an object of class '%s' named '%s', not a call: the game prints "
                              "'Unknown class %s' and goes on with the next line; a call needs brackets, %s(\"%s\");"
                              % (d['cls'], d['name'], d['cls'], d['name'], d['cls'], d['cls'], d['name']))


@rule('library-not-loaded', 'W', "a call to a stock library function whose library this map does not exec")
def library_not_loaded(s):
    """The rule is for a map: a file whose own tree execs one of the multiplayer libraries (GATED_LIBS). A library, the
    editor's scripts and the like run when a map's libraries are loaded already: not judged here. And a tree
    with an exec'd file that is not at hand (not in the folder, not a stock script) is not judged either:
    that file may load the library. A scoreboard column names a function the board calls with the row's player
    number or team bit [S]: it counts as a call."""
    k = s.known
    if not k.commands: return
    tree_text = re.sub(r'//[^\n]*', '', s.raw + s.execd)
    reach = {re.split(r'[\\/]', m.group(1))[-1].lower() for m in re.finditer(r'\bexec\s*\(\s*"([^"\n]+)"\s*\)', tree_text, re.I)}
    reach = {x if x.endswith('.cs') else x + '.cs' for x in reach}
    try: at_hand = {f.lower() for f in os.listdir(os.path.dirname(os.path.abspath(s.path)))}
    except OSError: at_hand = set()
    if not (reach & set(GATED_LIBS)) or any(x not in at_hand and x not in k.stock_files for x in reach): return
    own = {f['name'].lower() for f in s.functions}; seen = set()
    for c in s.calls_and_columns:
        n = c['name'].lower()
        if n in k.gated and n not in k.ungated and not (k.gated[n] & reach) and n not in own and not c.get('method') and n not in seen:
            seen.add(n)
            libs = ' / '.join(sorted({GATED_LIBS[x] for x in k.gated[n]}))
            yield c['line'], ("call to '%s', which is defined in %s, and this file's exec() tree does not load "
                              "it: the call answers only if an earlier map left the function defined (functions survive a "
                              "mission change), else 'Unknown command'; exec the library or define the function" % (c['name'], libs))


@rule('arg-count', 'W', "an engine command called with too few or too many arguments")
def arg_count(s):
    """For commands whose range is known (the min_args and max_args columns of the commands CSV). A script function of
    the command's name answers instead of the command: not judged."""
    k = s.known
    for c in s.calls:
        n = c['name'].lower()
        if c.get('method') or 'argc' not in c or n in k.functions or n not in k.arg_ranges: continue
        lo, hi, basis, usage = k.arg_ranges[n]
        if c['argc'] < lo or (hi is not None and c['argc'] > hi):
            want = str(lo) if hi == lo else ('%d or more' % lo if hi is None else '%d to %d' % (lo, hi))
            src = {'traced': 'read in the exe [E]', 'usage': "the exe's usage text [E]",
                   'sweep': 'the usage line the game prints for it [R, 1.000]',
                   'improved': "a command of Starsiege Improved, counted in that build's notes and test script"}.get(basis, basis)
            yield c['line'], "'%s' is called with %d argument(s); it takes %s (%s%s)" % (
                c['name'], c['argc'], want, src, ': ' + usage if usage and basis in ('usage', 'improved') else '')


@rule('not-in-1000', 'W', "with --exe 1000: a command that retail 1.000 does not have")
def not_in_1000(s):
    """Commands retail 1.000 lacks [R, 1.000: a run of every command; E] (the retail_1000 column of the commands CSV)."""
    k = s.known
    if k.exe != '1000' or not k.not_in_1000: return
    seen = set(); own = {f['name'].lower() for f in s.functions}
    for c in s.calls_and_columns:
        n = c['name'].lower()
        if c.get('method') or n not in k.not_in_1000 or n in own or n in seen: continue
        seen.add(n)
        extra = (" (the mission editor's commands came with the 1.003 patch, Dynamix's 1.003 readme; the editor is "
                 "started with the -me argument)" if n.startswith('me::') else '')
        later = '1.004' if n in ONLY_1004 else '1.003 and 1.004'
        renamed = [v[0] for v in ONLY_1000.values() if v[1] and v[1].lower() == n]
        extra += " (retail 1.000's name for it: '%s')" % renamed[0] if renamed else ''
        yield c['line'], ("'%s' is not a command of retail 1.000: the 1.000 exe prints '%s: Unknown command.' "
                          "and the call does nothing [R, 1.000]; it is a command of %s%s" % (k.commands.get(n, c['name']), c['name'], later, extra))


@rule('unknown-tag', 'W', "an IDxxx tag that no string table defines")
def unknown_tag(s):
    k = s.known
    if k.tags is None: return
    seen = set()
    for tg, line in s.facts['taguses']:
        if tg.lower() not in k.tags and tg.lower() not in seen:
            seen.add(tg.lower())
            yield line, "tag %s is not defined in the stock string tables or in the files given" % tg


# ---- callbacks and teams -------------------------------------------------------------------------------------------

@rule('unknown-event', 'W', "a callback name the engine never calls (vehicle::onKilled)", parse=True)
def unknown_event(s):
    """The names the engine calls are in EVENTS (Part 1)."""
    for f in s.functions:
        parts = f['name'].lower().split('::')
        if len(parts) >= 2 and parts[-2] in EVENTS and parts[-1].startswith('on'):
            if parts[-1] not in EVENTS[parts[-2]] and '::'.join(parts[-2:]) not in HELPERS:
                yield f['line'], "'%s': the engine has no %s event called '%s' (it calls: %s) [E]" % (
                    f['name'], parts[-2], f['name'].split('::')[-1], shown(EVENTS[parts[-2]]))


@rule('team-tag', 'W', "a team tag the wrong way round: getTeam/setTeam take *IDSTR_TEAM_RED, say() the bare tag", parse=True)
def team_tag(s):
    for line, tag in s.facts['team_compares']:           # getTeam(%x) == IDSTR_TEAM_RED
        yield line, ("getTeam() returns the team's name text, but %s without a * is the tag's number, "
                     "so this comparison never matches; write *%s [S]" % (tag, tag))
    for c in s.typed_calls:
        n, a, at = c['name'].lower(), c.get('args') or [], c.get('argtoks') or []
        if n == 'setteam' and len(a) >= 2 and a[1] and a[1][0] == 'tag' and a[1][1].lower() in TEAM_TAGS:
            yield c['line'], ("setTeam() matches the team's name text; %s without a * is the tag's number, which matches "
                              "no team and leaves the object neutral. Write *%s [R, 1.004]" % (a[1][1], a[1][1]))
        if n == 'say' and at and len(at[0]) == 2 and at[0][0] == ('op', '*') and at[0][1][0] == 'tag' and at[0][1][1].lower() in TEAM_TAGS:
            yield c['line'], ("say() addresses a team by its unstarred tag number [S]: write %s without the *"
                              % at[0][1][1])


@rule('getteam-compare', 'W', "getTeam(%a == %b): the bracket closes in the wrong place", parse=True)
def getteam_compare(s):
    for line, op in s.facts['getteam_compares']:
        yield line, ("getTeam()'s argument is a comparison ('%s'), so it asks the team of the "
                     "comparison's result, not of the object; close the bracket after the object: "
                     "getTeam(%%x) %s ..." % (op, op))


@rule('getteam-path', 'W', "getTeam() of a path string reads Neutral: give it the object's id", parse=True)
def getteam_path(s):
    for c in calls_to(s.typed_calls, 'getteam'):
        a = c.get('args') or []
        if len(a) >= 1 and a[0] and a[0][0] == 'str' and re.search(r'[/\\]', a[0][1]):
            yield c['line'], ("getTeam() of a path string reads Neutral whatever the object's team [R, 1.003r and "
                              "1.000]; give it the id: getTeam(getObjectId(\"%s\"))" % a[0][1])


# ---- order() -------------------------------------------------------------------------------------------------------

def orders(s):
    """Every order() and orderSquadMate() typed with its keyword as a plain word: [(call, keyword as written, what the
    keyword takes (see ORDERS; 'unknown' for a keyword not in it), the value after it or None, how many arguments)].
    The value is (kind, text): kind 'id' a bare word, 'str' quoted text, 'int' a whole number, 'var' a variable."""
    out = []
    for c in calls_to(s.typed_calls, 'order', 'ordersquadmate'):
        a = c.get('args') or []; word = arg_word(c, 1)
        if word is not None:
            out.append((c, word, ORDERS.get(word.lower(), 'unknown'), a[2] if len(a) > 2 else None, len(a)))
    return out


@rule('order-keyword', 'W', "order() with a keyword the engine does not know", parse=True)
def order_keyword(s):
    for c, word, takes, val, n in orders(s):
        if word.lower() not in ORDERS:
            yield c['line'], ("order keyword '%s' is not one the engine knows (%s): the game prints 'parseOrder: unknown "
                              "order' and does nothing [R, 1.000 and 1.003r]" % (word, shown(ORDERS)))


@rule('order-value', 'W', "order() keyword without the value it needs", parse=True)
def order_value(s):
    for c, word, takes, val, n in orders(s):
        if word.lower() in ORDERS and takes in ('b', 's', 1) and n < 3:
            if takes == 'b':
                yield c['line'], ("order %s with no value: a switch with no value is read as off, as HoldFire was "
                                  "[R, 1.003r, HoldFire]; write true to switch it on, false to switch it off" % word)
            elif takes == 's':
                yield c['line'], ("order %s with no value runs at low [R, 1.004]; write low, medium or high" % word)
            else:
                yield c['line'], "order %s needs a value after the keyword (the object id or path it acts on)" % word


@rule('order-bool', 'W', "order() switch given something other than true/on/set (1 means off)", parse=True)
def order_bool(s):
    for c, word, takes, val, n in orders(s):
        if word.lower() not in ORDERS or takes != 'b' or not val: continue
        if val[0] in ('id', 'str') and val[1].lower() not in BOOL_TRUE | BOOL_FALSE:
            yield c['line'], ("order %s value '%s': only true/on/set switch it on; anything else is off [R, 1.003r, "
                              "HoldFire]" % (word, val[1]))
        elif val[0] == 'int' and val[1] != '0':
            yield c['line'], ("order %s value %s: only true/on/set switch it on; a number, even 1, means off [R, 1.003r, "
                              "HoldFire]" % (word, val[1]))


@rule('order-speed', 'W', "order Speed with a value other than low, medium, high", parse=True)
def order_speed(s):
    for c, word, takes, val, n in orders(s):
        if word.lower() in ORDERS and takes == 's' and val and val[0] in ('id', 'str') and val[1].lower() not in SPEEDS:
            yield c['line'], "order Speed value '%s' is not low/medium/high; the vehicle runs at the speed of low [R, 1.004]" % val[1]


# ---- key bindings and script text ----------------------------------------------------------------------------------

def bind_problem(argtoks, is_command):
    """What is wrong with a bindAction/bindCommand call's words, or None. Arguments holding a variable are not judged."""
    if any(t[0] == 'var' for x in argtoks for t in x): return None
    a = [''.join(t[1] for t in x) for x in argtoks]
    num = lambda x: re.fullmatch(r'[-+]?(\d+(\.\d*)?|\.\d+)', x) is not None
    if not a: return None
    if not BIND_DEV.match(a[0]): return "the device '%s' is not keyboard, mouse, joystick or device (numbered or not)" % a[0]
    up = [x.lower() for x in a]
    if 'to' not in up: return "there is no TO between the key and the action"
    t = up.index('to'); mid, after = a[1:t], a[t + 1:]
    if not mid: return "there is no key between the device and TO"
    i = 1 if mid[0].lower() in BIND_EVENTS else 0
    if not i and not BIND_OBJ.match(mid[0]): return "'%s' is not an event (make, break) or an axis, button or POV word" % mid[0]
    for m in mid[i:-1]:
        if m.lower() not in BIND_MODS: return "'%s' stands where a modifier goes (shift, control, alt or a one-sided form); one key per binding" % m
    if not after: return "there is nothing after TO"
    if is_command: return None
    j = 2 if len(after) > 1 and num(after[1]) else 1
    while j < len(after):
        o = after[j].lower()
        if o not in BIND_OPTS: return "'%s' after the action is not a number or an option (Flip, Center, Square, Cube, DeadZone, Scale, Value, None)" % after[j]
        if o in ('deadzone', 'scale'):
            if j + 1 >= len(after) or not num(after[j + 1]): return "%s needs a number (0 to 1) after it" % after[j]
            j += 1
        j += 1
    return None


@rule('bind-words', 'W', "bindAction/bindCommand with words the game's parser refuses", parse=True)
def bind_words(s):
    for c in calls_to(s.typed_calls, 'bindaction', 'bindcommand'):
        at = c.get('argtoks') or []
        why = bind_problem(at, c['name'].lower() == 'bindcommand') if at else None
        if why:
            yield c['line'], ("%s(): %s. The game prints \"malformed 'Device section'\" or \"malformed 'TO section'\" and "
                              "drops this binding [E]" % (c['name'], why))


@rule('script-text', 'W', "script text passed to schedule() or eval() that does not parse or does not end in ';'", parse=True)
def script_text(s):
    """s.facts['script_texts'] has every piece of script text given to a command of CODE_ARG, parsed (Part 3,
    expand_script_text)."""
    for t in s.facts['script_texts']:
        if t['error']:
            yield t['line'], "the script text passed to %s() does not parse: %s" % (t['name'], t['error'])
    # text put together with @: only its last piece is judged, when it is typed text
    for c in s.typed_calls:
        n = c['name'].lower(); a, at = c.get('args') or [], c.get('argtoks') or []
        if n not in CODE_ARG: continue
        pos = CODE_ARG[n][0]
        if len(at) <= pos or len(a) <= pos or a[pos] is not None: continue
        toks = at[pos]
        if len(toks) < 3 or toks[-1][0] != 'str' or toks[-2] not in (('op', '@'), ('op', '$+')): continue
        end = unescape(re.sub(r'\\x([0-9a-fA-F]{2})', lambda m: chr(int(m.group(1), 16)), toks[-1][1])).rstrip()
        if end and not end.endswith((';', '}')):
            yield c['line'], ("the script text passed to %s() ends without ';' (its last piece is \"%s\"): eval text without "
                              "a final ';' did not set its global [R, 1.003r]; end the text like any statement: "
                              "... @ \"%s;\"" % (c['name'], toks[-1][1], toks[-1][1]))


@rule('team-in-text', 'W', "a team's name put into script text without quotes: it has a space in it", parse=True)
def team_in_text(s):
    """The team names are two words ("Blue Team"): "f(" @ %team @ ");" gives f(Blue Team);, a syntax error when the text
    runs (Harvest_StdLib.cs's updatePosition() never runs for it [C]). Judged only when the value plainly is a team's name:
    getTeam(...), *IDSTR_TEAM_..., or a %local whose last value above in the same function is one of them."""
    starts = sorted(f['line'] for f in s.facts['functions'])
    lines = s.code_cr.split('\n')
    for c in s.typed_calls:
        n, at = c['name'].lower(), c.get('argtoks') or []
        if n not in CODE_ARG or len(at) <= CODE_ARG[n][0]: continue
        toks = at[CODE_ARG[n][0]]
        for i in range(1, len(toks) - 1):
            if toks[i - 1] not in (('op', '@'), ('op', '$+')): continue
            got = None
            if toks[i][0] == 'var' and toks[i][1].startswith('%') and toks[i + 1] in (('op', '@'), ('op', '$+')):
                above = [x for x in starts if x <= c['line']]
                body = '\n'.join(lines[(above[-1] if above else 1) - 1:c['line']])
                sets = re.findall(re.escape(toks[i][1]) + r'(?!\w)\s*=(?!=)\s*([^;]*);', body, re.I)
                if sets and re.match(r'getTeam\s*\([^()]*\)\s*$|\*\s*IDSTR_TEAM_(YELLOW|BLUE|RED|PURPLE)\s*$', sets[-1].strip(), re.I): got = toks[i][1]
            elif toks[i][0] != 'str' and str(toks[i][1]).lower() == 'getteam': got = 'getTeam(...)'
            elif toks[i] == ('op', '*') and str(toks[i + 1][1]).lower() in TEAM_TAGS: got = '*' + toks[i + 1][1]
            if not got: continue
            before = toks[i - 2] if i >= 2 else None
            if before and before[0] == 'str' and unescape(before[1]).rstrip(' ').endswith(('"', "'")): continue
            yield c['line'], ("%s is a team's name, two words (\"Blue Team\"), put into the text for %s() without quotes: the text "
                              "is a syntax error when it runs. Quote it: \"f(\\\"\" @ %s @ \"\\\");\"" % (got, c['name'], got))


@rule('schedule-local', 'W', "a %local named inside schedule() text: it is empty when the text runs", parse=True)
def schedule_local(s):
    """A %local named inside SCHEDULED text is empty when the text runs (game runs, five checks [R, 1.003r]: the text runs
    after the function has ended); eval runs at once in the caller, where the local still exists."""
    for t in s.facts['script_texts']:
        if t['name'].lower() != 'schedule': continue
        locs = sorted({v for v in re.findall(r'%[A-Za-z_]\w*', t['code'])})
        if locs:
            yield t['line'], ("%s named inside the scheduled text: the text runs after this function has ended, so "
                              "it is empty then [R, 1.003r]; concatenate the value in: \"f(\" @ %s @ \");\""
                              % (', '.join(locs), locs[0]))


@rule('timer-args', 'W', "a function that schedules itself again without one of its arguments: it is empty from then on", parse=True)
def timer_args(s):
    """Stock cb3.cs and cd3.cs: distCheck(%id1, ... %dir, %params) leaves %params out of its own schedule() text [S].
    Judged only where the text can be read for sure (text_call) and the function reads the argument before it sets it.
    Not reported: an argument the function plainly takes as one that may be missing or marks the first call, because an if tests it
    (if(%period) in DM_Burst_Arena.cs, if(%arg == wait) in HC3_CAGE.cs, if(!%y) in Harvest_StdLib.cs [C]), and one
    used only in code that runs once."""
    if not any(c.get('fn') and c['fn'].lower() in str(c.get('argtoks')).lower() for c in calls_to(s.typed_calls, 'schedule')): return
    last = {f['name'].lower(): f['line'] for f in s.functions}
    for f, toks in function_tokens(s):
        if not f['params']: continue
        again = self_schedules(f, toks) if last[f['name'].lower()] == f['line'] else []
        if not again: continue
        i, args = max(again, key=lambda x: len(x[1]))
        at = None
        for p in f['params'][len(args):]:
            uses = [k for k, t in enumerate(toks) if t[0] == 'var' and t[1].lower() == p.lower()]
            if not uses or toks[uses[0] + 1][:2] == ('op', '=') or any(tested_alone(toks, k) for k in uses): continue
            at = at or branches(toks)
            uses = [k for k in uses if not once_only(toks, at, k)]
            if not uses: continue
            yield toks[i][2], ("%s() schedules itself again with %d of its %d arguments: %s is left out, so from the second pass on it is "
                               "empty, and line %d uses it (stock cb3.cs and cd3.cs lose distCheck()'s %%params so [S]). Pass it on in the "
                               "text, inside escaped quotes when it may be empty or hold a space: ... @ \", \\\"\" @ %s @ \"\\\");\""
                               % (f['name'], len(args), len(f['params']), p, toks[uses[0]][2], p))


@rule('timer-zero', 'W', "a function that schedules itself again with 0 seconds: the game hangs", parse=True)
def timer_zero(s):
    """The new text is due at once, so the frame never ends; a negative delay counts as 0 [E, 1.004]. Judged only for a
    typed number. Not reported: a schedule() inside an if that tests an argument the text passes on changed (a countdown
    that ends in the same moment)."""
    for f, toks in function_tokens(s):
        for i, args in self_schedules(f, toks):
            a = next(a for k, a in calls_in(toks, 'schedule') if k == i)
            words = [t[1] for t in a[1]] if len(a) > 1 else []
            if not words or not re.fullmatch(r'-?\s*(\d+\.?\d*|\.\d+)', ''.join(words)): continue
            wait = float(''.join(words).replace(' ', ''))
            if wait > 0: continue
            if any(t[0] == 'var' and t[1].lower() in [q.lower() for q in f['params']] for p in branches(toks)[i]
                   for t in toks[(p if p >= 0 else ~p):close_of(toks, (p if p >= 0 else ~p) + 1)]): continue
            yield toks[i][2], ("%s() schedules itself again with %s seconds: the text is due at once, then the next one, and the game "
                               "hangs [E, 1.004; not run]. Use 0.1 or more" % (f['name'], ''.join(words)))


@rule('text-too-long', 'W', "a schedule() text of 768 characters or more, or an echo() line of more than 500", parse=True)
def text_too_long(s):
    """The game writes both past the space it has [E, 1.004]; an echo() of 1,500 characters ended a dedicated server
    [R, 1.004]. Only the typed pieces are counted, so the real text may be longer still."""
    for c in s.typed_calls:
        n, at = c['name'].lower(), c.get('argtoks') or []
        if n not in ('schedule', 'echo', 'dbecho') or c.get('method') or not at: continue
        toks = at[0] if n == 'schedule' else [t for a in at[n == 'dbecho':] for t in a]
        size = sum(len(unescape(t[1])) for t in toks if t[0] == 'str')
        if n == 'schedule' and size >= 768:
            yield c['line'], ("the text for schedule() has %d characters or more: the game has room for 767, and a longer one can crash it "
                              "[E, 1.004; not run]. Put the work into a function and schedule only its call" % size)
        elif n != 'schedule' and size > 500:
            yield c['line'], ("%s() prints a line of %d characters or more: keep it under about 500 (a line of 1,500 ended a dedicated server "
                              "[R, 1.004]). Print it in several lines" % (c['name'], size))


@rule('unset-flag', 'W', "$Client::InMapView or $Client::InCommandMenu compared with false: not true while it is unset", parse=True)
def unset_flag(s):
    """An unset value is false for if and !, but not == false [R, 1.000 and 1.003r]; these two are unset until the player
    has opened the view once."""
    for line, m in find(s.code, r'\$Client::(InMapView|InCommandMenu)\s*==\s*false\b'):
        yield line, ("$Client::%s is unset until the player has opened that view once, and an unset value is not == false "
                     "[R, 1.003r and 1.000]. Write !$Client::%s" % (m.group(1), m.group(1)))


@rule('master-address', 'W', "a $Inet::Master address without IP: in front, or a gap in the numbers", parse=True)
def master_address(s):
    """master.cs: a line without the word in front is passed over with no message, and the server stops at the first
    number that is empty [E, 1.004; not run]."""
    seen = {}
    for line, m in find(s.code_cr, r'\$Inet::Master(\d+)\s*=\s*"([^"\r\n]*)"'):
        n, value = int(m.group(1)), m.group(2).strip()
        seen[n] = (line, value)
        if value and not re.match(r'(?i)IPX?:', value):
            yield line, ('$Inet::Master%d = "%s": the address needs IP: in front ("IP:%s"); without it the game passes over the line with '
                         'no message [E, 1.004]' % (n, value, value))
    filled = sorted(n for n, v in seen.items() if v[1])
    for n in filled:
        if 1 in filled and n > 1 and n - 1 not in filled:
            yield seen[n][0], ("$Inet::Master%d is set but $Inet::Master%d is not: a server reports only to the addresses before the "
                               "first empty number [E, 1.004]. Number them from 1 with no gap" % (n, n - 1))
            break


@rule('kick-in-onremove', 'W', "kick() or ban() directly inside player::onRemove: it can crash the server", parse=True)
def kick_in_onremove(s):
    """The server calls it before it has finished with the leaving player [E, 1.004; not run]. In a schedule() text it is
    another moment and not reported."""
    for f, toks in function_tokens(s):
        if f['name'].lower() != 'player::onremove': continue
        for i, a in calls_in(toks, 'kick', 'ban', 'net::kick'):
            yield toks[i][2], ("%s() directly inside player::onRemove: for the leaving player it can crash the server, for another one it "
                               "can remove the wrong player's vehicle [E, 1.004; not run]. Kick another player a moment later: "
                               'schedule("kick(" @ %%other @ ");", 1);' % toks[i][1])


def tested_alone(toks, k):
    """The variable at toks[k] is itself what an if asks about: if(%p), if(!%p), if(%p == word or number), if(isObject(%p))."""
    if toks[k + 1][:2] in (('op', '.'), ('op', '[')): return False
    i = next((i for i in range(k - 1, -1, -1) if toks[i][:2] == ('kw', 'if') and close_of(toks, i + 1) > k), None)
    if i is None: return False
    before, after = toks[k - 1], toks[k + 1]
    joins = ('(', ')', '&&', '||', '!')
    if toks[k - 2][0] == 'id' and before[1] == '(': return toks[k - 2][1].lower() == 'isobject'
    if before[1] in joins and after[1] in joins: return True
    compares = ('==', '!=', '<', '>', '<=', '>=')
    def constant(j, step):                                                # one word, text or number, and nothing joined to it
        if toks[j][:2] in (('op', '-'), ('op', '*')): j += step
        return toks[j][0] in ('id', 'str', 'int', 'flt', 'tag') and toks[j + step][1] in joins
    return after[1] in compares and before[1] in joins and constant(k + 2, 1) or before[1] in compares and after[1] in joins and constant(k - 2, -1)


# ---- pilots and vehicles (what game runs showed, 1.003r and retail 1.000) ------------------------------------------

@rule('no-return-value', 'W', "the value of setPilotId() or order() is used: they return nothing")
def no_return_value(s):
    """Neither has a return value (the console prints False for that)."""
    for m in re.finditer(r'(?:[=!(,]|&&|\|\||\breturn)\s*(setPilotId|order)\s*\(', s.masked_cr, re.I):
        yield line_at(s.text_cr, m.start(1)), ("the value of %s() is used here, but it has no return value: the game gives False every "
                                               "time, whether it worked or not [R, 1.003r and 1.000]. Read the result back instead (getHUDName, the vehicle's behaviour)" % m.group(1))


@rule('pilot-timer', 'W', "setPilotId() again and again on the same vehicle by a function on a timer: each call leaks memory", parse=True)
def pilot_timer(s):
    """Each setPilotId() builds three decision networks over the vehicle's old ones and frees none of those, about 2.6 KB
    [E, retail 1.000 and 1.004; measured in a long run]. Reported in a function that schedules itself, when the call is made at every pass
    that goes on (the schedule() stands beside it or deeper) and the vehicle plainly is one that was there before: a
    parameter passed on as it came, a $global the function does not set, a member met with getNextObject(), an id. Not
    reported: a vehicle made in the same pass (most community waves), or one from any other call; a path in quotes
    ("MissionGroup/redHercs" may be a group, and only a vehicle takes a pilot)."""
    if not re.search(r'(?i)setpilotid', s.raw) or not re.search(r'(?i)schedule', s.raw): return
    calls = {}                                                            # function -> every name it calls or schedules
    for f, toks in function_tokens(s):
        names = calls.setdefault(f['name'].lower(), set())
        names |= {toks[i][1].lower() for i in range(len(toks) - 1) if toks[i][0] == 'id' and toks[i + 1][:2] == ('op', '(')}
        for i, a in calls_in(toks, 'schedule', 'eval'):
            got = text_call(a[0]) if a else None
            names.add(got[0].lower() if got else 'make')                  # text that cannot be read may do anything
    def makes(name, seen):
        if name in MAKERS: return True
        if name in calls:
            if name in seen: return False
            seen.add(name); return any(makes(n, seen) for n in calls[name])
        return name != 'addtoset' and bool(SOUNDS_MADE.search(name))
    for f, toks in function_tokens(s):
        again = self_schedules(f, toks); pilots = calls_in(toks, 'setpilotid') if again else []
        if not pilots: continue
        at = branches(toks); params = [p.lower() for p in f['params']]
        for i, a in pilots:
            after = [x for x in again if at[x[0]][:len(at[i])] == at[i]]
            if not after or not a or once_only(toks, at, i): continue
            who = a[0]; first = who[0][1].lower() if who else ''
            sets = [k for k in range(len(toks) - 1) if toks[k][0] == 'var' and toks[k][1].lower() == first and toks[k + 1][0] == 'op'
                    and toks[k + 1][1] in ('=', '++', '--') + ASSIGN_OPS]
            if len(who) == 1 and first in params:
                n = params.index(first)
                same = not sets and any(len(x[1]) > n and [y for p in x[1][n] if isinstance(p, list) for y in p] == [who[0][:2]] and
                                        not ''.join(p for p in x[1][n] if isinstance(p, str)) for x in after)
            elif len(who) == 1 and first.startswith('%'):
                same = bool(sets) and all(toks[k + 1][1] == '=' and toks[k + 2][1].lower() == 'getnextobject' for k in sets) and \
                       not makes(f['name'].lower(), set())
            elif first.startswith('$'):
                same = not sets and all(t[0] == 'id' or t[:2] == ('op', '.') for t in who[1:]) and not makes(f['name'].lower(), set())
            else:
                same = len(who) == 1 and who[0][0] == 'int'
            if same:
                yield toks[i][2], ("setPilotId() in %s(), which schedules itself again: every call on a vehicle that has a pilot leaves about 2.6 KB "
                                   "of the server's memory taken until the server is restarted (deleting the vehicle does not give it back) [E, "
                                   "retail 1.000 and 1.004]. Set the pilot once, where the vehicle is made, or only when it has to change; to "
                                   "stop the AI or set it going use order() (HoldFire, HoldPosition, Attack, Guard)" % f['name'])


@rule('no-effect', 'W', "a registered command that does nothing in the game (nightVision, playVoice, goto)")
def no_effect(s):
    for c in s.typed_calls:
        if c['name'].lower() in ('nightvision', 'playvoice', 'goto') and not c.get('method') and c['name'].lower() not in s.known.functions:
            yield c['line'], "%s() is registered by the game but has nothing behind it: the call does nothing [E, 1.004]" % c['name']


@rule('pilot-id', 'W', "a pilot id of 1-15 (the campaign roster's, empty in multiplayer: no pilot on 1.004)", parse=True)
def pilot_id(s):
    """setPilotId with a number of 1-15, and, in a multiplayer script, a Pilot block with such an id."""
    for c in calls_to(s.typed_calls, 'setpilotid'):
        val = arg_number(c, 1)
        if isinstance(val, int) and 1 <= val <= 15:
            yield c['line'], ("setPilotId(vehicle, %d): pilot ids 1-15 are read only from the campaign roster, which "
                              "multiplayer never fills, so on 1.004 the vehicle gets no pilot [E, 1.004]; a Pilot block of "
                              "that id in the map is not used (ids 5 and 12 showed the vehicle's name, not the block's [R, "
                              "1.004 and 1.003r]); on retail 1.000 the call ends the server [R, 1.000]. Give the map's Pilot "
                              "blocks ids of 28 or more, as the community does (blocks with ids 16-24 do not name the pilot [R])" % val)
    if MP_SCRIPT.search(s.text_cr):
        for m in re.finditer(r'\bPilot\s+[A-Za-z_]\w*\s*\{[^{}]*?\bid\s*=\s*(\d+)\s*;', s.masked_cr, re.I):
            if 1 <= int(m.group(1)) <= 15:
                yield line_at(s.text_cr, m.start(1)), ("Pilot block with id %s: a multiplayer server never uses it, as pilot ids 1-15 are "
                                                       "read only from the campaign roster, which multiplayer never fills: on 1.004 "
                                                       "setPilotId with it gives no pilot [E, 1.004] (ids 5 and 12 showed the vehicle's "
                                                       "name, not the block's [R, 1.004 and 1.003r]), on retail 1.000 it ends the server "
                                                       "[R, 1.000]. Use an id of 28 or more, as the community does (blocks with ids "
                                                       "16-24 do not name the pilot [R])" % m.group(1))


PILOT_FIELDS = ('skill', 'accuracy', 'aggressiveness', 'activateDist', 'deactivateBuff',
                'targetFreq', 'trackFreq', 'fireFreq', 'LOSFreq', 'orderFreq')


@rule('pilot-fields', 'W', "a Pilot block that leaves out one of its ten fields (it holds whatever was in memory)", parse=True)
def pilot_fields(s):
    """A Pilot block names ten values; the game sets none that the block leaves out, so a left-out field holds whatever
    was in memory [E, retail 1.000 and 1.004]. Every stock block sets all ten [S]. Field names are not case-sensitive."""
    for m in re.finditer(r'\bPilot\s+[A-Za-z_]\w*\s*\{([^{}]*)\}', s.masked_cr, re.I):
        have = {f.lower() for f in re.findall(r'\b([A-Za-z_]\w*)\s*=', m.group(1))}
        missing = [f for f in PILOT_FIELDS if f.lower() not in have]
        if missing:
            yield line_at(s.text_cr, m.start()), ("Pilot block %s leaves out %s: a field left out holds whatever was in memory "
                                                  "[E, retail 1.000 and 1.004]; set all ten (skill, accuracy, aggressiveness, "
                                                  "activateDist, deactivateBuff, targetFreq, trackFreq, fireFreq, LOSFreq, "
                                                  "orderFreq), as every stock block does [S]"
                                                  % (m.group(0).split('{')[0].split()[-1], ', '.join(missing)))


def new_objects(s):
    """Every newObject() typed in the script with its class as a plain word: [(call, class as written)]."""
    out = []
    for c in calls_to(s.typed_calls, 'newobject'):
        if arg_word(c, 1) is not None: out.append((c, arg_word(c, 1)))
    return out


def own_vehicle_ids(s):
    """Vehicle ids the script defines itself (newHerc(id, ...) and the rest, as datVehicle.cs's helpers do): class -> ids."""
    own = {}
    for c in calls_to(s.typed_calls, 'newherc', 'newtank', 'newflyer', 'newdrone'):
        if c.get('argtoks'):
            v = arg_number(c, 0); k = c['name'].lower()
            if isinstance(v, int): own.setdefault('tank' if k == 'newdrone' else k[3:], set()).add(v)
    return own


@rule('vehicle-id', 'W', "newObject with a vehicle id that the stock data do not define for that class (ends the server)", parse=True)
def vehicle_id(s):
    """The ids of each class are in VEH_IDS (Part 1)."""
    own = own_vehicle_ids(s)
    for c, cls in new_objects(s):
        low = cls.lower()
        if low in VEH_IDS and c['argc'] == 3:
            val = arg_number(c, 2)
            if val is not None and val not in VEH_IDS[low] and val not in own.get(low, ()):
                yield c['line'], ("newObject(name, %s, %s): this id is not a %s in the stock datVehicle.cs; a wrong id or an id "
                                  "of another class ended the server at once, with no error line [R, 1.003r "
                                  "and 1.000: Herc 0, -1, 25, 999, \"abc\"; Tank 1; Flyer 1]. Fine if a data script "
                                  "defines it first (newHerc(id, ...) and its file, as datVehicle.cs does; then it worked "
                                  "[R, retail 1.000])" % (cls, 'that text' if val == 'text' else val, cls))


@rule('newobject-drone', 'W', "newObject with the class Drone makes nothing", parse=True)
def newobject_drone(s):
    for c, cls in new_objects(s):
        if cls.lower() == 'drone':
            yield c['line'], ("newObject with the class Drone returned 0, no object [R, 1.003r and 1.000]; "
                              "drones are made as Tank: newObject(name, Tank, id)")


@rule('newobject-args', 'W', "newObject of a vehicle with arguments after the id makes nothing", parse=True)
def newobject_args(s):
    for c, cls in new_objects(s):
        if cls.lower() in VEH_IDS and c['argc'] > 3:
            yield c['line'], ("newObject(name, %s, id) takes nothing after the vehicle id: with extra arguments it returned 0, "
                              "no object [R, 1.003r and 1.000]" % cls)


@rule('shape-file', 'W', "a .dis in a StaticShape or a .dts in a StaticInterior (ends the server)", parse=True)
def shape_file(s):
    for c, cls in new_objects(s):
        a = c.get('args') or []
        if cls.lower() in ('staticshape', 'staticinterior') and len(a) >= 3 and a[2] and a[2][0] == 'str':
            ext = a[2][1].lower().rsplit('.', 1)[-1]
            if (cls.lower(), ext) in (('staticshape', 'dis'), ('staticinterior', 'dts')):
                yield c['line'], ("newObject(name, %s, \"%s\"): a StaticShape takes a .dts and a StaticInterior a .dis; the other "
                                  "way round ended the server [R, 1.003r and 1.000]" % (cls, a[2][1]))


@rule('remoteeval-long', 'W', "a remoteEval text argument over 255 characters is cut", parse=True)
def remoteeval_long(s):
    for c in calls_to(s.typed_calls, 'remoteeval'):
        for x in (c.get('argtoks') or [])[2:]:
            if len(x) == 1 and x[0][0] == 'str' and len(x[0][1]) > 255:
                yield c['line'], ("remoteEval: a text of %d characters; an argument over 255 characters is cut on the way [E], "
                                  "and the community split longer text over two arguments (M.I.B. ClientScript, "
                                  "remoteLongScript) [C]" % len(x[0][1]))
                break


# ---- handlers (what game runs showed: 1.004, 1.000, 1.003r) --------------------------------------------------------

def _vehicle_handler(name):
    """'onDestroyed' in lower case for a name of the form <name>::vehicle::onX, else None."""
    parts = name.lower().split('::')
    return parts[-1] if len(parts) == 3 and parts[1] == 'vehicle' and parts[2].startswith('on') and parts[0] else None


@rule('late-handler', 'W', "a <name>::vehicle::onX handler defined after the vehicle can exist", parse=True)
def late_handler(s):
    """A name's vehicle handler defined after the vehicle is made is not used for it: one defined inside a function or
    an if/while/for body, or by the text given to schedule() or eval()."""
    for f in s.functions:
        ev = _vehicle_handler(f['name'])
        if ev and not f.get('top', True):
            yield f['line'], ("'%s' is defined inside a function or an if/while/for body, so it exists only once that code "
                              "has run; " % f['name'] + LATE_HANDLER % ev + ". Define it at the top of the file")
    for c in s.calls:
        for ev, fname in c.get('defines', ()):
            yield c['line'], ("'%s' is defined by the text passed to %s(); " % (fname, c['name']) + LATE_HANDLER % ev
                              + ". Define it at the top of the file")


@rule('trigger-handler', 'W', "a <name>::trigger:: handler for a trigger made by newObject: never called", parse=True)
def trigger_handler(s):
    """A trigger made by newObject(name, SimTrigger) gets only the plain trigger:: handlers, not <name>::trigger::
    (1.004 and 1.000)."""
    trig_named = {}
    for f in s.functions:
        parts = f['name'].lower().split('::')
        if len(parts) == 3 and parts[0] and parts[1] == 'trigger' and parts[2].startswith('on'):
            trig_named.setdefault(parts[0], (f['name'], f['line']))
    for c in calls_to(s.calls, 'newobject'):
        a = c.get('args') or []
        if len(a) >= 2 and a[0] and a[1] and a[0][0] in ('id', 'str') \
                and a[1][0] in ('id', 'str') and a[1][1].lower() == 'simtrigger' and a[0][1].lower() in trig_named:
            fname, line = trig_named[a[0][1].lower()]
            yield c['line'], ("newObject(%s, SimTrigger): the engine calls only the plain trigger:: handlers for a trigger "
                              "made by script, so '%s' (line %d) is not called for it [R, 1.004 and 1.000]. Handle it "
                              "in the plain trigger:: handler, testing getObjectName(%%trigger), or copy a trigger of the "
                              ".mis with storeObject()/loadObject(), which keeps its class's handlers" % (a[0][1], fname, line))


@rule('rename-handler', 'W', "renameObject() does not give a vehicle the new name's handlers", parse=True)
def rename_handler(s):
    named = {}                                           # the names that have a vehicle handler -> its line
    for f in s.functions:
        if _vehicle_handler(f['name']): named.setdefault(f['name'].split('::')[0].lower(), f['line'])
    for c in calls_to(s.calls, 'renameobject'):
        if len(c.get('args') or []) < 2: continue
        new = c['args'][1]
        made_as = {(x.get('args') or [None])[0][1].lower() for x in s.calls
                   if x['name'].lower() == 'newobject' and x.get('fn') == c.get('fn') and (x.get('args') or [None])[0]
                   and x['args'][0][0] in ('id', 'str')}       # made with that name already: only the case changes
        if new and new[0] in ('id', 'str') and new[1].lower() in named and new[1].lower() not in made_as:
            yield c['line'], ("renameObject(..., %s) does not give the object the handlers of %s (line %d): a vehicle "
                              "keeps the handlers of the name it had when it was made [R, 1.004, 1.000 and 1.003r]. Make "
                              "it with that name in newObject() instead" % (new[1], new[1], named[new[1].lower()]))


@rule('guard-new-marker', 'W', "a Guard order on a nav marker made in the same function (the AI goes to 0,0)", parse=True)
def guard_new_marker(s):
    """A Guard order on a nav marker made by newObject(name, ESNavMarker) earlier in the same function, not in schedule()
    text. The new marker reads 0 0 in the tick it was made, and a guard ordered then went to the map's origin; ordered
    1 s later it went to the marker [R, 1.003r]. The marker is known by its name argument or by the
    variable the call is assigned to on its line."""
    lines = s.lines
    made = {}                                            # function -> {reference: line made}
    for c in s.calls:
        if c.get('later') or not c.get('fn'): continue
        n, a = c['name'].lower(), c.get('args') or []
        refs = made.setdefault(c['fn'], {})
        if n == 'newobject' and len(a) >= 2 and a[1] and a[1][0] in ('id', 'str') and a[1][1].lower() == 'esnavmarker':
            if a[0] and a[0][0] in ('id', 'str'): refs[a[0][1].lower()] = c['line']
            if 0 < c['line'] <= len(lines):
                m = re.search(r'(%[A-Za-z_]\w*|\$[A-Za-z_][\w:]*)\s*=\s*newObject\s*\(', lines[c['line'] - 1], re.I)
                if m: refs[m.group(1).lower()] = c['line']
        elif n in ('order', 'ordersquadmate') and len(a) >= 3 and a[1] and a[1][0] in ('id', 'str') \
                and a[1][1].lower() == 'guard' and a[2] and a[2][0] in ('var', 'id', 'str') and a[2][1].lower() in refs:
            yield c['line'], ("Guard order on the nav marker made at line %d in this same function: a new marker "
                              "reads 0 0 in the tick it is made, and a guard ordered then went to the map's origin, not "
                              "to the marker [R, 1.003r]. Give the order a moment later, e.g. schedule(\"order(\" @ "
                              "%%ai @ \", Guard, \" @ %%marker @ \");\", 1);" % refs[a[2][1].lower()])


# ---- dot-operator variables ----------------------------------------------------------------------------------------
# A rule of the game: an array entry carries dot-operator variables only when it holds an object's id; seen in a run
# [R, 1.003r]: on an empty entry or on a pilot id the game prints 'Could not locate object'. Both rules read the text.

DOT_ON_ENTRY = r'\$([A-Za-z_][\w:]*)\[[^\]\[]+\]\.[A-Za-z_]\w*'      # $a[i].x


def _entries_assigned(text):
    """Bases of the arrays a text gives an entry a value: $a[i] = ..., and $a11 = ... (arrays are names: $a[11] is $a11,
    as SS_Chess.cs sets its $square entries)."""
    out = set()
    for m in re.finditer(r'\$([A-Za-z_][\w:]*)\[[^;]*?\]\s*=(?!=)', text): out.add(m.group(1).lower())
    for m in re.finditer(r'\$([A-Za-z_][\w:]*?)_?\d+\s*=(?!=)', text): out.add(m.group(1).lower())
    return out


def dot_entries(s):
    """What the two rules look at: (the arrays of which an entry is given a value, in this file or in the other files
    checked with it (a map and its library); the arrays given a bare number below 2048, with the line: a count or a
    pilot id, not an object (vehicles are in the 8000s, players 2049+; 0 is the empty marker))."""
    def look():
        text = s.code
        assigned = _entries_assigned(text); small = {}
        for o in s.known.files:
            if o == s.path: continue
            try: assigned |= _entries_assigned(_blank_comments(read(o).replace('\r\n', '\n')))
            except Exception: pass
        for m in re.finditer(r'\$([A-Za-z_][\w:]*)\[[^\]\[]+\]\s*=(?!=)\s*([^;]*);', text):
            v = m.group(2).strip()
            if re.fullmatch(r'\d+', v) and 0 < int(v) < 2048: small.setdefault(m.group(1).lower(), line_at(text, m.start()))
        return assigned, small
    return s.memo('dot_entries', look)


@rule('dot-unset-entry', 'W', "$a[i].x where no entry of $a is ever given a value")
def dot_unset_entry(s):
    """Left out for a library: a file named as stock names its libraries (missionStdLib, DMstdLib: 'lib' in the name)
    that defines no onMission* function and uses the entries only inside functions (the map that execs it sets them)."""
    text = s.code; assigned, small = dot_entries(s)
    library = 'lib' in os.path.basename(s.path).lower() and not re.search(r'(?i)\bfunction\s+onMission\w*\s*\(', text)
    seen, depth_at = set(), None
    for m in re.finditer(DOT_ON_ENTRY, text):
        base = m.group(1).lower()
        if base in seen or base in assigned: continue
        seen.add(base)
        if library:
            if depth_at is None: depth_at = brace_depths(text)      # brace depth at each position, for "inside a function"
            if all(depth_at[u.start()] > 0 for u in re.finditer(r'\$' + re.escape(m.group(1)) + r'\[', text, re.I)): continue
        yield line_at(text, m.start()), ("dot-operator variable on an entry of $%s, but no entry of $%s is ever given a value in this file: an "
                                         "empty entry is 0 and is not an object ('Could not locate object'); assign it the object's id first "
                                         "($a[%%p] = %%p; then $a[%%p].x)" % (m.group(1), m.group(1)))


@rule('dot-number-entry', 'W', "$a[i].x where the entries hold small numbers, not object ids")
def dot_number_entry(s):
    text = s.code; assigned, small = dot_entries(s)
    seen = set()
    for m in re.finditer(DOT_ON_ENTRY, text):
        base = m.group(1).lower()
        if base in seen or base not in assigned or base not in small: continue
        seen.add(base)
        yield line_at(text, m.start()), ("dot-operator variable on an entry of $%s, whose entries are given bare numbers below 2048 (line %d): "
                                         "a count or a pilot id is not an object ('Could not locate object: 40'); a dot-operator variable needs an entry "
                                         "that holds an object's id (a player ID or a vehicle ID)" % (m.group(1), small[base]))


# ---- a map against the libraries on its chain [S] ------------------------------------------------------------------

ONDESTROYED_STEPS = ("replaces the one in DMstdLib.cs and has neither of its first two steps: "
                     "vehicle::onDestroyedLog(%destroyed, %destroyer); and the death message, say(0, 0, "
                     "getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer))) when it is not empty [S]. "
                     "Repeat them (and antiTeamKill(%destroyer) for a team kill in team play), unless the map means to drop them")


def chain_reading(s, path=None):
    """cs_read.py's reading of a script's chain (path: another script than s, read with s's options), or None. The
    --lib folders and tables as cs_read takes them; a --lib FILE.cs is read where the chain execs it, as the map's own,
    and its folder is searched too. Kept per script (s.memo) for its own path."""
    def make(p):
        k = s.known
        try:
            import cs_read
            files = [os.path.abspath(d) for d in k.libs if os.path.isfile(d) and d.lower().endswith('.cs')]
            given = [os.path.dirname(f) for f in files]
            table, commands, dirs = cs_read.read_tables(k.no_defaults, [d for d in k.libs if os.path.isdir(d) or d.lower().endswith('.csv')]
                                                        + list(dict.fromkeys(given)))
            return cs_read.Reading(p, dirs, table, commands, libfiles=files)
        except Exception: return None
    if path is not None: return make(path)
    return s.memo('chain_reading', lambda: make(s.path))


def ondestroyed_on_chain(rd):
    """The vehicle::onDestroyed in effect on a reading's chain when it replaces DMstdLib.cs's (defined before it on the
    chain), is in a file that is not a stock script, and calls neither of DMstdLib's first two steps, itself or through
    the script's own functions; else None."""
    import cs_read
    ds = rd.defs.get('vehicle::ondestroyed') or []
    name = lambda d: (d['file'].name if isinstance(d['file'], cs_read.File) else str(d['file'])).lower()
    if len(ds) < 2 or not any(name(d) == 'dmstdlib.cs' for d in ds[:-1]): return None
    cur = ds[-1]
    if not isinstance(cur['file'], cs_read.File) or name(cur) in rd.table or name(cur) in cs_read.STOCK_NAMES: return None
    steps = {'vehicle::ondestroyedlog', 'getfancydeathmessage'}
    seen, todo = set(), [cur]                                 # its calls, through the script's own functions in effect
    while todo:                                               # (a step left in a // comment is not a step)
        d = todo.pop()
        for c in rd.calls_of_def(d):
            c = c.lower()
            if c in steps: return None
            ds2 = rd.defs.get(c)
            if c in seen or not ds2 or not isinstance(ds2[-1]['file'], cs_read.File) or name(ds2[-1]) in cs_read.STOCK_NAMES: continue
            seen.add(c); todo.append(ds2[-1])
    return cur


def dmstdlib_known(rd):
    """True when a reading's chain holds DMstdLib.cs's vehicle::onDestroyed (its body or its table row)."""
    import cs_read
    name = lambda d: (d['file'].name if isinstance(d['file'], cs_read.File) else str(d['file'])).lower()
    return any(name(d) == 'dmstdlib.cs' for d in rd.defs.get('vehicle::ondestroyed') or [])


@rule('ondestroyed-steps', 'W', "a deathmatch map's vehicle::onDestroyed without DMstdLib's log and death message")
def ondestroyed_steps(s):
    """A deathmatch map that defines vehicle::onDestroyed again with neither of DMstdLib.cs's first two steps (the
    log call and the death message): 49 of the 269 deathmatch maps of the script collection that define their own
    leave both out, 220 keep them. Followed down the map's chain as cs_read.py reads it: the definition in effect may be
    in a library the map execs after DMstdLib.cs (its folder, a --lib file or folder); the finding is then given at
    that library's line. A library checked alone is checked on the chain of each script in its folder that execs it."""
    code = s.code_cr; low = code.lower()
    execs_dm = re.search(r'exec\s*\(\s*"dmstdlib\.cs"', low)
    rd = None
    if s.path:
        k = s.known
        libtext = ''.join(read(d) for d in k.libs if os.path.isfile(d) and d.lower().endswith('.cs'))
        if execs_dm or MP_SCRIPT.search(_blank_comments(s.raw) + _blank_comments(s.execd) + _blank_comments(libtext)):
            rd = chain_reading(s)
    if rd is not None and dmstdlib_known(rd):                  # the chain decides: only the definition in effect is judged
        cur = ondestroyed_on_chain(rd)
        if cur and os.path.abspath(cur['file'].path) == os.path.abspath(s.path):
            yield cur['line'], "this vehicle::onDestroyed " + ONDESTROYED_STEPS
            return
        if cur:
            yield cur['line'], At("this vehicle::onDestroyed, in effect on the chain of %s (exec'd after DMstdLib.cs), %s"
                                  % (os.path.basename(s.path), ONDESTROYED_STEPS), cur['file'].path)
            return
    elif execs_dm:                                             # no chain at hand (DMstdLib's body unknown): this file only
        m = re.search(r'function\s+vehicle::ondestroyed\s*\([^)]*\)\s*\{(.*?)\n\}', low, re.S)
        if m and 'ondestroyedlog' not in m.group(1) and 'getfancydeathmessage' not in m.group(1):
            yield line_at(code, m.start()), "this vehicle::onDestroyed " + ONDESTROYED_STEPS
            return
    if not s.path: return
    if not re.search(r'function\s+vehicle::ondestroyed\s*\(', low): return
    folder, me = os.path.dirname(os.path.abspath(s.path)), os.path.basename(s.path).lower()
    try: names = sorted(os.listdir(folder))
    except OSError: return
    for f in names:                                            # the library alone: each script of its folder that execs it
        q = os.path.join(folder, f)
        if not f.lower().endswith('.cs') or f.lower() == me or not os.path.isfile(q): continue
        try: text = read(q)
        except Exception: continue
        if not re.search(r'\bexec\s*\(\s*"' + re.escape(me) + r'"\s*\)', _blank_comments(text), re.I): continue
        rd = chain_reading(s, q)
        cur = ondestroyed_on_chain(rd) if rd else None
        if cur and os.path.abspath(cur['file'].path) == os.path.abspath(s.path):
            yield cur['line'], ("this vehicle::onDestroyed, in effect on the chain of %s (exec'd after DMstdLib.cs), %s"
                                % (f, ONDESTROYED_STEPS))
            return


STOCK_FILE_NAMES = {n.lower(): n for n in ('multiplayerStdLib.cs', 'DMstdLib.cs', 'CTFstdLib.cs', 'missionStdLib.cs', 'stdlib.cs')}


def comment_above(d):
    """The // comment lines right above a definition, joined (up to three lines), when its file's text is at hand."""
    f = d.get('file')
    if not hasattr(f, 'text') or not d.get('line'): return ''
    lines = f.text.replace('\r\n', '\n').split('\n')
    got, n = [], d['line'] - 2
    while n >= 0 and len(got) < 3 and lines[n].strip().startswith('//'):
        got.insert(0, lines[n].strip().lstrip('/').strip()); n -= 1
    return '; '.join(g for g in got if g)


def replaced_callbacks(s):
    """A callback that a multiplayer map defines again, replacing the definition of an earlier file on its chain, and
    that calls none of that definition's calls (itself or through the map's own functions), while nothing else of the
    map's own files calls them either: what the earlier definition did no longer happens. The way the stock and
    community scripts write it: copy the last definition on the chain, then append. DMstdLib's vehicle::onDestroyed
    has its own, finer rule (ondestroyed-steps). -> [(line, True when only mission-log calls are left out, text)].
    The chain is read by cs_read.py (the stock bodies from ../game_scripts/stock1004, or the 'calls' column of
    stock_functions.csv)."""
    def look():
        path, k = s.path, s.known
        if not MP_SCRIPT.search(_blank_comments(s.raw) + _blank_comments(s.execd)): return []
        import cs_read
        rd = chain_reading(s)                                  # a --lib FILE.cs is on the chain when the map execs it
        if rd is None: return []
        main = rd.parsed.get(rd.main)
        if main is None: return []
        callbacks = {n.lower() for n in cs_read.PLAIN_CALLBACKS if n not in cs_read.NOT_ROOTS}
        given = set(rd.libfiles.values())                      # a --lib FILE.cs is a library here, like the stock ones
        mine = lambda f: f.kind != 'stock' and os.path.abspath(f.path) not in given
        own = {}                                               # the map's own files' definitions in effect: name -> def
        for lname, ds in rd.defs.items():
            if isinstance(ds[-1]['file'], cs_read.File) and mine(ds[-1]['file']): own[lname] = ds[-1]
        def reached(d, depth=0, seen=None):                    # the names a definition calls, through the map's own functions
            seen = seen if seen is not None else set()
            names = {c.lower() for c in rd.calls_of_def(d)}
            for c in list(names):
                if c in own and c not in seen and depth < 4:
                    seen.add(c); names |= reached(own[c], depth + 1, seen)
            return names
        elsewhere = set()                                      # what the map's own files call anywhere (top level included)
        for f in dict.fromkeys(rd.order):
            if mine(f): elsewhere |= {c['name'].lower() for c in f.facts['calls']}
        out = []
        for lname, ds in rd.defs.items():
            if lname not in callbacks and not cs_read.HANDLER.match(lname): continue
            cur = ds[-1]
            if cur['file'] is not main: continue
            before = [d for d in ds[:-1] if d['file'] is not main]
            if not before: continue
            prev = before[-1]; pfile = (prev['file'].name if isinstance(prev['file'], cs_read.File) else prev['file'])
            if lname == 'vehicle::ondestroyed' and pfile.lower() == 'dmstdlib.cs': continue
            pcalls = [c for c in rd.calls_of_def(prev) if c.lower() not in ('echo', 'dbecho')]
            if not pcalls: continue
            got = reached(cur)
            if any(c.lower() in got for c in pcalls): continue
            pcalls = [c for c in pcalls if c.lower() not in elsewhere]    # a job moved to another of the map's functions
            if not pcalls: continue
            pfile = STOCK_FILE_NAMES.get(pfile.lower(), pfile)
            where = '%s line %d' % (pfile, prev['line']) if prev.get('line') else pfile
            notes = [LOG_NOTE[c.lower()] for c in pcalls if c.lower() in LOG_NOTE]
            said = comment_above(prev)
            # What is left out only writes to the mission log, and only when $missionLogFile is set (missionStdLib.cs's
            # onMissionLoad(), onMissionEnd() and the ...Log() helpers); 23 of the 24 stock maps with an onMissionLoad() of
            # their own leave the call out [S]: a rule of its own, reported only with --strict
            log_only = all(c.lower() in LOG_NOTE for c in pcalls)
            out.append((cur['line'], log_only, "%s() replaces the definition in %s, and calls none of what it calls: %s. Those no longer run on "
                        "this map. To keep them, copy that definition (the last one on the chain) and append what this map adds; "
                        "if the map means to drop them, a comment over the function can say so%s%s"
                        % (cur['name'], where, ', '.join(c + '()' for c in pcalls), ' [S: ' + '; '.join(notes) + ']' if notes else '',
                           '. The library\'s comment over it: %s' % said if said else '')))
        return out
    return s.memo('replaced_callbacks', look)


@rule('callback-replaced', 'W', "a map's callback that drops everything the library's definition did")
def callback_replaced(s):
    for line, log_only, text in replaced_callbacks(s):
        if not log_only: yield line, text


@rule('mission-log', 'W', "with --strict: a map's callback that leaves out only the library's mission-log call", strict=True)
def mission_log(s):
    for line, log_only, text in replaced_callbacks(s):
        if log_only: yield line, text


@rule('scoreboard-function', 'W', "a scoreboard column that names a function nobody defines")
def scoreboard_function(s):
    """A scoreboard column whose function is no engine command, no stock function and not defined in the files given."""
    k = s.known
    if not k.commands: return
    code = s.code_cr
    for m in re.finditer(r'\$ScoreBoard::(?:Player|Team)ColumnFunction\w*\s*=\s*"?([\w:]+)"?\s*;', code, re.I):
        n = m.group(1).lower()
        if n not in k.commands and n not in k.functions:
            yield line_at(code, m.start()), ("the scoreboard column function '%s' is no engine command, no stock library function and is not "
                                             "defined in the files given: the board calls it by this name with a player ID (a team column: "
                                             "the team's bit)" % m.group(1))


@rule('player-2048', 'W', "vehicleIdToPlayerNum() compared with 2048: it gives 0 for an AI, never 2048", parse=True)
def player_2048(s):
    """playerManager::vehicleIdToPlayerNum() gives 0 for everything that is not a player's vehicle [R, 1.004 and 1.000]. A
    January 1999 build's scripts test for 2048; the game as sold has 0 in the same lines of multiplayerStdLib.cs [S].
    The value is looked for in the comparison itself and in a %local whose value there can only be from this command."""
    if '2048' not in s.raw or 'vehicleidtoplayernum' not in s.raw.lower(): return
    get, sets_it = 'playermanager::vehicleidtoplayernum', ('=', '++', '--') + ASSIGN_OPS
    ends = ('(', ')', '&&', '||', ';', ',', '=', '!')                     # what may stand round a whole side of the comparison
    for f, toks in function_tokens(s):
        at, last = branches(toks), {p.lower(): (False, False, ()) for p in f['params']}
        whole = {i: close_of(toks, i + 1) for i, _ in calls_in(toks, get)}         # each call to the command: its first and last token
        for i, t in enumerate(toks[:-1]):
            if t[0] == 'var' and toks[i + 1][0] == 'op' and toks[i + 1][1] in sets_it:
                from_it = toks[i + 1][1] == '=' and i + 2 in whole and toks[whole[i + 2] + 1][1] in ends
                never_other = from_it and last.get(t[1].lower(), (True,))[0]
                last[t[1].lower()] = (never_other, from_it, at[i])
            if t[:2] not in (('op', '=='), ('op', '!=')): continue
            for step in (1, -1):                                          # 2048 to the right of the sign, or to the left
                number, side = i + step, i - step
                if toks[number][:2] not in (('int', '2048'), ('str', '2048')) or toks[number + step][1] not in ends: continue
                if toks[side][0] == 'var':
                    never_other, from_it, where = last.get(toks[side][1].lower(), (False, False, ()))
                    if toks[side][1][0] != '%' or not from_it or not (never_other or at[i][:len(where)] == where): continue
                    far, what = side, toks[side][1] + ' is from playerManager::vehicleIdToPlayerNum(), which'
                else:
                    far = next((a if step > 0 else b for a, b in whole.items() if (b if step > 0 else a) == side), None)
                    if far is None: continue
                    what = 'playerManager::vehicleIdToPlayerNum()'
                if toks[far - step][1] not in ends: continue
                yield t[2], ("%s gives 0 for an AI's vehicle and for all that is no player's, never 2048 [R, 1.004 and 1.000]: this %s 2048 is "
                             "%s true. Compare with 0, as stock multiplayerStdLib.cs does: if(%%player == 0) return;  // it's the server"
                             % (what, t[1], 'never' if t[1] == '==' else 'always'))


# ---- servers and the life of a mission (what game runs showed, 1.003r and 1.004; all read from the text) -------------

def is_multiplayer_map(s):
    """The script execs a multiplayer library or a multiplayer map, or is named as one (dm_, ctf_, war_, tdm_)."""
    return bool(MP_SCRIPT.search(s.code)) or bool(re.match(r'(?i)(dm|ctf|war|tdm)_', os.path.basename(s.path)))


@rule('scoreboard-timer', 'W', "a function that rebuilds the scoreboard on a timer")
def scoreboard_timer(s):
    """A function that rebuilds the scoreboard and schedules itself: it resets the board on the players' screens."""
    for name, a, b in s.function_bodies:
        if re.search(r'\b(serverInitScoreBoard|initScoreBoard)\s*\(', s.masked[a:b], re.I) and \
           re.search(r'schedule\s*\(\s*"\s*' + re.escape(name) + r'\s*\(', s.code[a:b], re.I):
            yield line_at(s.code, a), ("%s rebuilds the scoreboard and schedules itself: remaking the board on a timer resets it on the "
                                       "players' screens [R, 1.003r]; build it once, the column functions return the current values" % name)


@rule('vehicles-kept', 'W', "a multiplayer script that makes vehicles and never removes them")
def vehicles_kept(s):
    """A multiplayer script makes vehicles but never deletes MissionCleanup's members: they survive every mission
    change. Fine when the script, a file it execs or a file loaded with it cleans up (CLEANS_UP, Part 1)."""
    text, masked = s.code, s.masked
    made = next((m for m in VEHICLE_MADE.finditer(text) if masked[m.start()] != ' '), None)   # the call is code; its class may be quoted
    if is_multiplayer_map(s) and made and not re.search(CLEANS_UP, text, re.I) and not re.search(CLEANS_UP, s.execd + s.loaded_with, re.I):
        yield line_at(text, made.start()), ("this script makes vehicles but never removes them: every script-made vehicle survives each "
                                            "mission change on a server [R, 1.004 and 1.003r]. Move each one into MissionGroup, which is deleted with its "
                                            "members (stock WAR: addToSet(\"MissionGroup\", %clone); works on every exe), or put it in MissionCleanup and delete "
                                            "them in onMissionEnd: for(%i = getNextObject(\"MissionCleanup\", 0); %i != 0; %i = "
                                            "getNextObject(\"MissionCleanup\", 0)) deleteObject(%i);  (HunterStdLib.cs)")


@rule('vehicle-unplaced', 'W', "a vehicle made by newObject that the file never places (it starts at 0,0,0)")
def vehicle_unplaced(s):
    """A vehicle from newObject that neither the file nor a file loaded with it ever places (PLACES, Part 1)."""
    text, masked = s.code, s.masked
    if re.search(PLACES, text, re.I) or re.search(PLACES, s.execd + s.loaded_with, re.I): return
    for nv in NEW_VEHICLE.finditer(text):
        # not a vehicle made and deleted again in one function (made only to be written out with storeObject())
        fn = next(((a, b) for _, a, b in s.function_bodies if a <= nv.start() < b), None)
        var = re.search(r'(%\w+|\$[\w:]+)\s*=\s*$', text[:nv.start()])
        if fn and var and re.search(r'\bdeleteObject\s*\(\s*' + re.escape(var.group(1)) + r'(?![\w.\[:])', masked[nv.end():fn[1]], re.I):
            continue
        yield line_at(text, nv.start()), ("a vehicle made by newObject starts at 0,0,0, which is under the ground on most maps, and this "
                                          "file never places one: reDrop() it, or put it somewhere with setPosition / warp / dropPod [C, R]")
        break


@rule('position-same-tick', 'W', "getPosition of a vehicle in the tick it was made and placed reads 0,0,0")
def position_same_tick(s):
    """A vehicle made by newObject in a function, placed with setPosition or warp, and its position read in the same
    function: it read 0,0,0 [R, 1.003r] (a vehicle placed by reDrop read its place at once). Only for a vehicle
    just made: nothing shows it for an object that already existed (community scripts move and read those freely)."""
    text, masked = s.code, s.masked
    for name, a, b in s.function_bodies:
        body = masked[a:b]
        for m in re.finditer(r'(%\w+|\$[\w:]+)\s*=\s*newObject\s*\(\s*[^,()]+,\s*"?(?:Herc|Tank|Flyer|Drone)"?\s*[,)]', text[a:b], re.I):
            v = re.escape(m.group(1)); rest = body[m.end():]
            pl = re.search(r'\b(?:setPosition|warp)\s*\(\s*' + v + r'(?![\w.\[:])', rest, re.I)
            if not pl: continue
            end = rest.find(';', pl.end())
            g = re.search(r'\bgetPosition\s*\(\s*' + v + r'(?![\w.\[:])', rest[end:], re.I) if end >= 0 else None
            if g:
                yield line_at(text, a + m.end() + end + g.start()), ("getPosition(%s ...) of a vehicle just made by newObject and placed "
                                                                     "with setPosition or warp read 0,0,0 [R, 1.003r] (after reDrop it read its place at once); read it a "
                                                                     "tick later, from scheduled text" % m.group(1))
                break


@rule('exec-written-file', 'W', "exec of a file the script itself writes, with no appendSearchPath()")
def exec_written_file(s):
    """exec of a file the same script writes with fileWrite, with no appendSearchPath(): the new file is not found."""
    text, masked = s.text_cr, s.masked_cr
    if re.search(r'\bappendSearchPath\s*\(', masked, re.I): return
    written = {}
    for m in re.finditer(r'\bfileWrite\s*\(\s*"([^"\n]+)"', text, re.I):
        if masked[m.start()] != ' ': written.setdefault(m.group(1).lower(), line_at(text, m.start()))
    for m in re.finditer(r'\bexec\s*\(\s*"([^"\n]+)"\s*\)', text, re.I):
        name = m.group(1).lower()
        if masked[m.start()] != ' ' and name in written:
            yield line_at(text, m.start()), ("exec of \"%s\", which this script writes with fileWrite (line %d): a file that did "
                                             "not exist when the game started is not in its file index, so exec prints 'invalid script file' [R, "
                                             "1.003r and 1.000]. Ship the file with the script so it exists at start-up (three community scripts "
                                             "write and exec such a file), or call appendSearchPath(); before the exec (that worked on 1.003r; on "
                                             "retail 1.000 it returned False and the new file stayed unfound)" % (m.group(1), written[name]))


@rule('team-hit-penalty', 'W', "$teamHittingPenalty is never read ($enableTeamHittingPenalty is)")
def team_hit_penalty(s):
    m = re.search(r'(?<![\w:])\$teamHittingPenalty\s*=(?!=)', s.masked, re.I)
    if m:
        yield line_at(s.code, m.start()), ("$teamHittingPenalty is never read: the stock multiplayerStdLib.cs comment names it, but "
                                           "its vehicle::onAttacked tests $enableTeamHittingPenalty (set that to true to turn the team-hit penalty on) [S]")


@rule('createserver', 'W', "createServer() makes no server in 1.004")
def createserver(s):
    m = re.search(r'\bcreateServer\s*\(', s.masked)
    if m:
        yield line_at(s.code, m.start()), ("createServer() made no server in 1.004 (it printed 'newNetProvider: Unknown command') [R, 1.004]; "
                                           "a script hosts with $server::Mission set and exec(\"server.cs\")")


@rule('client-only', 'W', "a client-only command in a map or server script")
def client_only(s):
    """A command that only works on a client (the 'side' column of the commands CSV), in a multiplayer map or a
    Server_*.cs script, which run on the server. Not when the script defines a function of that name itself."""
    if not (is_multiplayer_map(s) or os.path.basename(s.path).lower().startswith('server_')): return
    for c in s.known.client_only:
        m = re.search(r'(?<![\w:.$%])' + re.escape(c) + r'\s*\(', s.masked, re.I)
        if m and not re.search(r'\bfunction\s+' + re.escape(c) + r'\s*\(', s.masked, re.I):
            yield line_at(s.code, m.start()), ("%s only works on a client (the game says so when the server calls it [R, 1.000]); "
                                               "a map or server script runs on the server" % c)


# ---- the mission file ----------------------------------------------------------------------------------------------

def mission(s):
    """The script's .mis and the object paths in it: (file or None, set of paths in lower case with / or None, the
    error when it could not be read or None). Needs mis_tree.py next to this file."""
    def look():
        mf = find_mis(s.path, s.known.mis, s.known.mis_dir)
        if not mf: return None, None, None
        try:
            import mis_tree
            return mf, {norm_path(x[0]) for x in mis_tree.tree(mf)}, None
        except Exception as e:
            return mf, None, e
    return s.memo('mission', look)


@rule('mission-path', 'W', "a \"MissionGroup/...\" path that is not in the mission file")
def mission_path(s):
    """Complete "MissionGroup/..." path strings against the mission's object tree; a string that ends in / or that is
    the start of a known path (completed by @ or strcat) is not judged."""
    mf, known, error = mission(s)
    if not known: return
    seen = set()
    for v, line in s.facts['strings']:
        q = norm_path(unescape(v))
        if q.startswith('missiongroup') and q not in known and q not in seen and not v.rstrip().endswith(('/', '\\')):
            seen.add(q)
            if any(k.startswith(q) for k in known): continue
            yield line, 'path "%s" is not in %s' % (unescape(v), os.path.basename(mf))


@rule('mis-unreadable', 'W', "the mission file could not be read")
def mis_unreadable(s):
    mf, known, error = mission(s)
    if error is not None: yield 0, 'could not read mission file %s: %s' % (mf, error)


# ---- style, only with --strict -------------------------------------------------------------------------------------

@rule('extra-args', 'W', "with --strict: more arguments than the script function declares", strict=True)
def extra_args(s):
    k = s.known
    for c in s.calls:
        n = c['name'].lower()
        if c.get('method') or 'argc' not in c or n not in k.functions: continue
        if c['argc'] > k.params.get(n, 99):
            yield c['line'], "'%s' is called with %d argument(s) but the script function declares %d; the extra ones are ignored" % (c['name'], c['argc'], k.params[n])


@rule('file-locals', 'W', "with --strict: %locals used outside every function", strict=True)
def file_locals(s):
    fl = s.facts['filelocals']
    if fl:
        names = sorted(fl, key=lambda v: fl[v])
        yield fl[names[0]], ("file-scope %% variable(s) %s: outside a function these live in the global table "
                             "(shared by every file's top-level code, invisible inside functions), and if this file is exec()ed from "
                             "inside a function they are that function's locals; $globals are clearer" % ', '.join(names))


# ======================================================================================================================
# PART 3: THE MACHINERY. Nothing below has to be read to add or change a rule.
# ======================================================================================================================

# ---- small helpers for rules ---------------------------------------------------------------------------------------

def calls_to(calls, *names):
    """The calls of a list (s.calls, s.typed_calls) to one of the names given; upper and lower case do not matter."""
    names = {n.lower() for n in names}
    return [c for c in calls if c['name'].lower() in names]


def arg_word(call, i):
    """Argument i of a call (counted from 0) when it is typed as one bare word or one quoted text: that text. None for
    anything else (a variable, a number, a sum) and when the call has no such argument."""
    a = call.get('args') or []
    return a[i][1] if len(a) > i and a[i] and a[i][0] in ('id', 'str') else None


def arg_number(call, i):
    """Argument i of a call (counted from 0) when it is typed as a whole number (12, -1, "12"): that number. 'text' for
    other quoted text; None for anything else and when the call has no such argument."""
    at = call.get('argtoks') or []
    return _literal_int(at[i]) if len(at) > i else None


def close_of(toks, i):
    """The place of the bracket that closes the one at toks[i] (tokens as lex() makes them), or None."""
    depth = 0
    for j in range(i, len(toks)):
        if toks[j][0] != 'op': continue
        if toks[j][1] in ('(', '[', '{'): depth += 1
        elif toks[j][1] in (')', ']', '}'):
            depth -= 1
            if depth == 0: return j
    return None


def split_at(toks, *seps):
    """The pieces of a token list between the operators named, those inside brackets left alone."""
    out, cur, depth = [], [], 0
    for t in toks:
        if t[0] == 'op' and t[1] in ('(', '[', '{'): depth += 1
        elif t[0] == 'op' and t[1] in (')', ']', '}'): depth -= 1
        elif t[0] == 'op' and t[1] in seps and depth == 0:
            out.append(cur); cur = []; continue
        cur.append(t)
    if cur or out: out.append(cur)
    return out


def calls_in(toks, *names):
    """The calls to one of the names in a token list: [(place of the name, [the tokens of each argument])]."""
    out = []
    for i in range(len(toks) - 1):
        if toks[i][0] == 'id' and toks[i][1].lower() in names and toks[i + 1][:2] == ('op', '(') and (i == 0 or toks[i - 1][:2] != ('op', '.')):
            end = close_of(toks, i + 1)
            if end is not None: out.append((i, split_at(toks[i + 2:end], ',')))
    return out


def function_tokens(s):
    """Every function of the script that the game loads, for rules that follow a value through it:
    [(function as in s.functions, the tokens (kind, text, line) of its body)]."""
    def look():
        toks, here, out = lex(s.raw), {(f['name'], f['line']): f for f in s.functions}, []
        for i in range(len(toks) - 2):
            if toks[i][:2] != ('kw', 'function') or toks[i + 2][:2] != ('op', '('): continue
            f, end = here.get((toks[i + 1][1], toks[i + 1][2])), close_of(toks, i + 2)
            if f is None or end is None: continue
            last = close_of(toks, end + 1)
            if last is not None: out.append((f, list(toks[end + 2:last])))
        return out
    return s.memo('function_tokens', look)


def branches(toks):
    """For each token of a function's body, the if and else bodies it stands in, outermost first, as a tuple of numbers:
    () is code that every pass through the function reaches (no return is looked for). A number is the place i of the
    if for its body and ~i (below 0) for its else. A loop's body counts as reached."""
    at = [()] * len(toks); n = len(toks)
    def mark(a, b, path):
        for k in range(a, min(b, n)): at[k] = path
    def head(i): return (close_of(toks, i + 1) or n - 1) + 1            # the place after the ( ) of an if, while or for
    def stmt(i, path):                                                    # one statement from i: the place after it
        if i >= n: return n
        t = toks[i][:2]
        if t == ('op', '{'):
            at[i] = path; i += 1
            while i < n and toks[i][:2] != ('op', '}'): i = stmt(i, path)
            mark(i, i + 1, path); return i + 1
        if t == ('kw', 'if'):
            j = head(i); mark(i, j, path); k = stmt(j, path + (i,))
            if k < n and toks[k][:2] == ('kw', 'else'): at[k] = path; k = stmt(k + 1, path + (~i,))
            return k
        if t in (('kw', 'while'), ('kw', 'for')):
            j = head(i); mark(i, j, path); return stmt(j, path)
        if t == ('kw', 'function'):                                       # a function made inside this one is not run by it
            j = head(i + 1); e = (close_of(toks, j) or n - 1) + 1
            mark(i, e, path + (i,)); return e
        depth, j = 0, i
        while j < n and not (depth == 0 and toks[j][:2] == ('op', ';')):
            if toks[j][0] == 'op': depth += (toks[j][1] in ('(', '[', '{')) - (toks[j][1] in (')', ']', '}'))
            j += 1
        mark(i, j + 1, path); return j + 1
    i = 0
    while i < n: i = stmt(i, ())
    return at


TRUE_WORDS, FALSE_WORDS = ('true', '1'), ('false', '0')


def improved_guards(s):
    """Which code of the script runs only on Starsiege Improved, and which only on the stock game, by the test for a missing
    command: isFunction("NAME") with a name of improved_names.csv. The stock game has no isFunction(): the call prints
    'isFunction: Unknown command.' and gives False. Known for sure, and nothing else: the test, or a variable that the
    file sets only by such a test, as the condition of an if or a while or a part of it (!, &&, ||, == true, == false,
    brackets); and what follows  if (!isFunction("NAME")) return;  to the end of that block.
    -> dict(improved=[(start, end) in s.raw], tests=the places of the isFunction calls that are such tests,
            stock_functions={(name, line)} of the functions defined for the stock game only)"""
    def look():
        out = dict(improved=[], tests=set(), stock_functions=set())
        names = s.known.improved
        if not names or 'isfunction' in s.known.functions or not re.search(r'\bisFunction\b', s.raw, re.I): return out
        toks = lex(s.raw); offs, n = toks.offs, len(toks)
        def op(i, *v): return i < n and toks[i][0] == 'op' and toks[i][1] in v
        def test_at(a, b):                                    # the tokens a to b are one call isFunction("NAME")
            return (b - a == 4 and toks[a][0] == 'id' and toks[a][1].lower() == 'isfunction' and op(a + 1, '(')
                    and toks[a + 2][0] == 'str' and toks[a + 2][1].lower() in names and op(a + 3, ')'))
        # variables that hold the answer: every value the file gives them is such a test
        good, bad = {}, set()
        for i in range(n):
            if toks[i][0] == 'str':                             # set inside script text: not followed
                bad.update(v.lower() for v in re.findall(r'([$%][A-Za-z_][\w:]*)\s*(?:=(?!=)|\+\+|--|[-+*/%&|^]=)', toks[i][1]))
            if toks[i][0] != 'var': continue
            v = toks[i][1].lower()
            if op(i + 1, '='):
                if test_at(i + 2, i + 6) and op(i + 6, ';'): good.setdefault(v, []).append(i + 2)
                else: bad.add(v)
            elif op(i + 1, '++', '--', '[', '.') or op(i + 1, *ASSIGN_OPS): bad.add(v)
        bad.update(p.lower() for f in s.functions for p in f['params'])
        flags = {v: at for v, at in good.items() if v not in bad}
        for at in flags.values(): out['tests'].update(offs[i] for i in at)

        def parts(a, b, *seps):                               # the pieces of a to b between operators outside brackets
            cut, depth, start = [], 0, a
            for i in range(a, b):
                if op(i, '(', '[', '{'): depth += 1
                elif op(i, ')', ']', '}'): depth -= 1
                elif depth == 0 and op(i, *seps): cut.append((start, i)); start = i + 1
            return cut + [(start, b)]
        def literal(a, b):
            w = toks[a][1].lower() if b - a == 1 and toks[a][0] in ('id', 'str', 'int') else ''
            return 1 if w in TRUE_WORDS else -1 if w in FALSE_WORDS else 0
        def means(a, b):
            """What the condition from a to b says: (when true, when false), 1 for Improved, -1 for the stock game, 0 nothing."""
            if a >= b: return 0, 0
            ors, ands = parts(a, b, '||'), parts(a, b, '&&')
            if len(ors) > 1 and len(ands) > 1: return 0, 0      # both without brackets: not judged
            if len(ors) > 1 or len(ands) > 1:
                each = [means(x, y) for x, y in (ors if len(ors) > 1 else ands)]
                def one(k): return next((m[k] for m in each if m[k]), 0)               # one part is enough
                def every(k): return each[0][k] if len({m[k] for m in each}) == 1 else 0
                return (every(0), one(1)) if len(ors) > 1 else (one(0), every(1))
            for sign in ('==', '!='):
                p = parts(a, b, sign)
                if len(p) != 2: continue
                x, y = p if literal(*p[1]) else p[::-1]
                m, value = means(*x), literal(*y) * (1 if sign == '==' else -1)
                return m if value > 0 else m[::-1] if value < 0 else (0, 0)
            if op(a, '!') and (b - a == 2 or op(b - 1, ')') and close_of(toks, a + 1 if op(a + 1, '(') else a + 2) == b - 1):
                return means(a + 1, b)[::-1]
            if op(a, '(') and close_of(toks, a) == b - 1: return means(a + 1, b - 1)
            if test_at(a, b): out['tests'].add(offs[a]); return 1, -1
            if b - a == 1 and toks[a][0] == 'var' and toks[a][1].lower() in flags: return 1, -1
            return 0, 0
        def both(side, more): return 1 if 1 in (side, more) else side or more        # code inside two conditions
        def mark(a, b, side):
            if side > 0 and a < b: out['improved'].append((offs[a], offs[min(b, n) - 1] + 1))
        def condition(a, b, side):
            """Marks a condition; what stands after a && is reached only when the part before it was true (|| : false)."""
            mark(a, b, side)
            for sep, k in (('&&', 0), ('||', 1)):
                p = parts(a, b, sep)
                if len(p) < 2 or len(parts(a, b, '||' if sep == '&&' else '&&')) > 1: continue
                for i, (x, y) in enumerate(p[:-1]):
                    if means(x, y)[k] > 0: mark(p[i + 1][0], b, 1); break
        def leaves(a, b):                                     # the body from a to b ends in a return of its own
            if op(a, '{'):
                a, b = a + 1, b - 1
                last = [x for x, y in parts(a, b, ';') if x < y]
                return bool(last) and toks[last[-1]][:2] == ('kw', 'return')
            return a < n and toks[a][:2] == ('kw', 'return')
        def stmt(i, side, inside):
            """One statement from i. -> (the place after it, what the code after it in this block is: 0 when nothing new)"""
            if op(i, '{'):
                i += 1
                while i < n and not op(i, '}'):
                    i, then = stmt(i, side, inside)
                    side = both(side, then)
                return i + 1, 0
            word = toks[i][1] if toks[i][0] == 'kw' else ''
            if word in ('if', 'while', 'for') and op(i + 1, '('):
                end = close_of(toks, i + 1)
                if end is None: return n, 0
                if word == 'for': mark(i, end + 1, side); return stmt(end + 1, side, inside)[0], 0
                yes, no = means(i + 2, end)
                condition(i + 2, end, side)
                j = stmt(end + 1, both(side, yes), inside)[0]
                if word == 'while': return j, 0
                gone = inside and leaves(end + 1, j)
                if j < n and toks[j][:2] == ('kw', 'else'): return stmt(j + 1, both(side, no), inside)[0], no if gone else 0
                return j, no if gone else 0
            if word == 'function' and i + 2 < n and op(i + 2, '('):
                if side < 0: out['stock_functions'].add((toks[i + 1][1], toks[i + 1][2]))
                end = close_of(toks, i + 2)
                return (n, 0) if end is None else (stmt(end + 1, side, True)[0], 0)
            j, depth = i, 0
            while j < n and not (depth == 0 and op(j, ';')):
                if op(j, '(', '[', '{'): depth += 1
                elif op(j, ')', ']', '}'):
                    if depth == 0: break
                    depth -= 1
                j += 1
            mark(i, j, side)
            return max(j + (not op(j, '}')), i + 1), 0
        i = 0
        try:
            while i < n: i = stmt(i, 0, False)[0]
        except RecursionError: return dict(improved=[], tests=set(), stock_functions=set())
        return out
    return s.memo('improved_guards', look)


def only_on_improved(s, c):
    """The call c is not reached on the stock game (improved_guards), or is the test itself. A call inside schedule() or
    eval() text goes by the call that holds the text, found by its line."""
    g = improved_guards(s)
    if not g['improved'] and not g['tests']: return False
    def covered(x):
        if not x.get('span'): return False
        at = x['span'][0]
        return any(a <= at <= b for a, b in g['improved'])
    if c.get('span'):
        if covered(c): return True
        return c['name'].lower() == 'isfunction' and s.raw.rfind(c['name'], 0, c['span'][0]) in g['tests']
    holders = [x for x in s.typed_calls if x.get('span') and x['line'] == c['line'] and x['name'].lower() in CODE_ARG]
    return bool(holders) and all(covered(x) for x in holders)


def once_only(toks, at, i):
    """The code at toks[i] stands in an if body that sets a variable its own condition tests, as in
    if(!$done) { $done = true; ... }: it is not run again at the next pass. at: branches(toks)."""
    def names(a, b, assigned=False):                                      # the variables from a to b, a dot field with them: $x, %v.done
        out, k = set(), a
        while k < b:
            if toks[k][0] != 'var': k += 1; continue
            name = toks[k][1].lower(); k += 1
            while k + 1 < b and toks[k][:2] == ('op', '.') and toks[k + 1][0] == 'id': name += '.' + toks[k + 1][1].lower(); k += 2
            if not assigned or k < b and toks[k][0] == 'op' and toks[k][1] in ('=', '++', '--') + ASSIGN_OPS: out.add(name)
        return out
    for p in at[i]:
        test = p if p >= 0 else ~p
        body = [k for k in range(len(toks)) if p in at[k]]
        if names(test, close_of(toks, test + 1)) & names(body[0], body[-1] + 1, True): return True
    return False


def text_call(toks):
    """The call that script text makes, read from the tokens of the text argument: "f(" @ %a @ ", 5);" and the same with
    strcat() or $+. -> (function name, [arguments]); an argument is a list of pieces, typed text as a str (its quotes
    left out) and each value put in as its token list. None where the text cannot be read for sure: the name or a
    bracket comes from a value, or two values stand in one argument with no quotes round them (either may hold a comma)."""
    def pieces(ts):
        if len(ts) > 2 and ts[0][0] == 'id' and ts[0][1].lower() == 'strcat' and close_of(ts, 1) == len(ts) - 1:
            return [p for a in split_at(ts[2:-1], ',') for p in pieces(a)]
        parts = split_at(ts, '@', '$+')
        return [ts] if len(parts) < 2 else [p for a in parts for p in pieces(a)]
    text, values = '', []
    for p in pieces(toks):
        if len(p) == 1 and p[0][0] == 'str':
            if '\\x' in p[0][1].lower(): return None
            text += unescape(p[0][1])
        else:
            text += chr(0xE000 + len(values)); values.append([x[:2] for x in p])
    m = re.match(r'\s*([A-Za-z_][\w:]*)\s*\(', text, re.A)
    if not m: return None
    args, cur, bare, quote, depth = [], [], 0, '', 0
    for ch in text[m.end():]:
        value = ord(ch) >= 0xE000
        if value: cur.append(values[ord(ch) - 0xE000]); bare += not quote
        elif quote and ch == quote: quote = ''
        elif not quote and ch in '"\'': quote = ch; cur.append('')
        elif not quote and depth == 0 and ch in ',)':
            if bare > 1: return None
            if ch == ',' or args or cur: args.append(cur)
            if ch == ')': return m.group(1), args
            cur, bare = [], 0
        else:
            if not quote: depth += (ch in '([') - (ch in ')]')
            if ch.isspace() and not quote: continue
            if cur and isinstance(cur[-1], str): cur[-1] += ch
            else: cur.append(ch)
    return None


def self_schedules(f, toks):
    """The schedule() calls of a function's body whose text calls the function itself: [(place, the arguments)]."""
    out = []
    for i, a in calls_in(toks, 'schedule'):
        got = text_call(a[0]) if a else None
        if got and got[0].lower() == f['name'].lower(): out.append((i, got[1]))
    return out


def find(text, regex, flags=re.I):
    """Every place a regular expression matches in a text (s.code, s.masked): [(line, match)]."""
    return [(line_at(text, m.start()), m) for m in re.finditer(regex, text, flags)]


def line_at(text, pos):
    """The line number of a position in a text."""
    return text.count('\n', 0, pos) + 1


def brace_depths(text):
    """For each position of a text, how many { are open there."""
    depth_at, d = [], 0
    for ch in text:
        depth_at.append(d)
        if ch == '{': d += 1
        elif ch == '}': d = max(0, d - 1)
    return depth_at


def _literal_int(toks):
    """The value of an argument written as a whole number (12, -1, "12"); 'text' for other quoted text; None otherwise."""
    try:
        if len(toks) == 1 and toks[0][0] == 'int': return int(toks[0][1], 0 if toks[0][1].lower().startswith('0x') else 10)
        if len(toks) == 2 and toks[0] == ('op', '-') and toks[1][0] == 'int': return -int(toks[1][1], 10)
        if len(toks) == 1 and toks[0][0] == 'str':
            s = toks[0][1].strip()
            return int(s, 10) if re.fullmatch(r'-?\d+', s) else 'text'
    except ValueError: pass
    return None


def unescape(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            c = s[i + 1]
            if c == 'n': out.append('\n'); i += 2; continue
            if c == 't': out.append('\t'); i += 2; continue
            if c == 'x' and i + 3 < len(s): out.append('?'); i += 4; continue
            out.append(c); i += 2; continue
        out.append(s[i]); i += 1
    return ''.join(out)


# ---- the lexer: text -> tokens -------------------------------------------------------------------------------------

KEYWORDS = {'break', 'nil', 'class', 'return', 'else', 'global', 'while', 'if', 'for', 'continue',
            'function', 'instant'}          # case-sensitive, exactly as written
OPS3 = ('<<=', '>>=')
OPS2 = ('==', '!=', '>=', '<=', '&&', '||', '::', '--', '++', '$+', '<<', '>>',
        '+=', '-=', '*=', '/=', '%=', '&=', '^=', '|=')
OPS1 = '@[]()+-*/<>|.!:;{},&%^~='
LETTER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_'
IDTAIL = LETTER + '0123456789:'
re_num = re.compile(r'0[xX][0-9a-fA-F]+|\d+\.\d+(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+|\d+')
# console built-ins registered by the console itself, outside the plugin tables [E]
BUILTINS = ('cls', 'floor', 'sqrt', 'echo', 'dbecho', 'strcat', 'quit', 'export', 'deleteVariables',
            'exportFunctions', 'deleteFunctions', 'exec', 'eval', 'debug', 'trace')


class SyntaxErr(Exception):
    def __init__(self, line, msg): self.line, self.msg = line, msg


class Toks(list):
    """A token list that also keeps each token's character offset."""
    def __init__(self): super().__init__(); self.offs = []


def lex(text):
    """Returns [(kind, value, line)]. kinds: op, kw, var, tag, id, int, flt, str, bad. The list's .offs holds each
    token's character offset in text (where it starts), for the argument text of a call (corpus index)."""
    toks, i, n, line = Toks(), 0, len(text), 1
    def add(t):                         # every token is added before i moves past it
        toks.append(t); toks.offs.append(i)
    while i < n:
        c = text[i]
        if c == '\n': line += 1; i += 1; continue
        if c in ' \t\v\f\r': i += 1; continue
        if c == '#' or text.startswith('//', i):
            while i < n and text[i] not in '\n\r': i += 1
            continue
        if c == '"':
            j = i + 1
            while j < n and text[j] not in '"\n\r':
                j += 2 if text[j] == '\\' and j + 1 < n and text[j + 1] not in '\n\r' else 1
            if j < n and text[j] == '"':
                add(('str', text[i + 1:j], line)); i = j + 1
            else:
                add(('bad', 'unterminated string', line)); i = j
            continue
        if c == "'":                       # '...' to the next quote or end of line (closing quote optional)
            j = i + 1                      # a backslash keeps the next character in the string, backslash and all [R, ParserForms 4]
            while j < n and text[j] not in "'\n":
                j += 2 if text[j] == '\\' and j + 1 < n and text[j + 1] != '\n' else 1
            add(('str', text[i + 1:j], line)); i = j + 1 if j < n and text[j] == "'" else j
            continue
        if text[i:i + 3] in OPS3: add(('op', text[i:i + 3], line)); i += 3; continue
        if c in '$%' and i + 1 < n and text[i + 1] in LETTER:
            j = i + 2
            while j < n and text[j] in IDTAIL: j += 1
            add(('var', text[i:j], line)); i = j; continue
        if c in '$%' and i + 1 < n and text[i + 1] in '0123456789':
            j = i + 1
            while j < n and text[j] in '0123456789': j += 1
            if j < n and text[j] in LETTER:  # $1abc: illegal token
                add(('bad', 'illegal variable name ' + text[i:j + 1], line)); i = j; continue
        if text[i:i + 2] in OPS2: add(('op', text[i:i + 2], line)); i += 2; continue
        if c in LETTER:
            j = i + 1
            while j < n and text[j] in IDTAIL: j += 1
            w = text[i:j]
            if w in KEYWORDS: add(('kw', w, line))
            elif w.startswith('ID') and len(w) > 2: add(('tag', w, line))
            else: add(('id', w, line))
            i = j; continue
        if c in '0123456789':
            m = re_num.match(text, i); w = m.group(0)
            add(('flt' if ('.' in w or (('e' in w or 'E' in w) and not w.lower().startswith('0x'))) else 'int', w, line))
            i = m.end(); continue
        if c in OPS1: add(('op', c, line)); i += 1; continue
        if i == 0 and (text.startswith('\xef\xbb\xbf') or text.startswith('\xff\xfe') or text.startswith('\xfe\xff')):
            # a Unicode mark at the start: the file was saved as UTF-8 or Unicode (UTF-16), not ANSI text. Runs of each
            # form exec'd by a server, the same on 1.004, 1.003r and retail 1.000 [R]: a UTF-8 mark is a syntax error at
            # line 1 and nothing of the file runs; a UTF-16 file runs nothing and prints no error at all. No script of
            # the corpus starts with such a mark. The syntax rule prints these messages as they are (WHOLE_FILE).
            if c == '\xef':
                add(('bad', WHOLE_FILE[0] + ' (it was saved as UTF-8, not ANSI text): the game prints a syntax error at '
                     'line 1 and runs nothing of the file [R, 1.004, 1.003r and retail 1.000]; save it again as ANSI '
                     '(Notepad: Encoding ANSI)', line))
            else:
                add(('bad', WHOLE_FILE[1] + ' (Notepad\'s "Unicode"), not ANSI text: the game runs nothing of the file '
                     'and prints no error at all [R, 1.004, 1.003r and retail 1.000]; save it again as ANSI (Notepad: '
                     'Encoding ANSI)', line))
            i = n; continue
        if c in '\x91\x92\x93\x94' or (c == '\xe2' and text[i+1:i+2] == '\x80' and text[i+2:i+3] in '\x98\x99\x9c\x9d'):
            # a word processor's curly quote outside a string (latin-1 reading of cp1252 or UTF-8): Rock's admin
            # guide warns that text pasted from a document gives syntax errors for this reason [C]
            add(('bad', 'a curly quote (text pasted from a word processor): type a straight " or \'', line))
            i += 3 if c == '\xe2' else 1; continue
        add(('bad', 'illegal character %r' % c, line)); i += 1
    i = n; add(('eof', '', line))
    return toks


# ---- the parser: tokens -> what the script holds (the "facts") ------------------------------------------------------

# binary operators, loosest first; all left-associative
BIN = [('||',), ('&&',), ('|',), ('^',), ('&',), ('==', '!='), ('<', '<=', '>', '>='),
       ('@', '$+'), ('<<', '>>'), ('+', '-'), ('*', '/', '%')]
PREC = {op: lvl for lvl, ops in enumerate(BIN) for op in ops}
ASSIGN_OPS = ('+=', '-=', '*=', '/=', '%=', '&=', '^=', '|=', '<<=', '>>=')


def new_facts():
    """What the parser notes about a script. The first two lines are what --json prints and other tools read; the
    rest is noted for single rules (Part 2) and filled by the parser, study() and expand_script_text()."""
    return dict(functions=[], calls=[], datablocks=[], objects=[], tags=[], warn=[], strings=[],
                barewords=[], vars=set(), taguses=[], filelocals={}, error=None,
                if_assigns=[], global_params=[], scopes=[], team_compares=[], getteam_compares=[], script_texts=[], trailing=None,
                dropped=dict(functions=[], calls=[]))


IF_DEPTH_LIMIT = 24   # [R, 1.004 and 1.000]: 23 conditions load, the 24th is a SYNTAX ERROR


class Parser:
    def __init__(self, toks, facts):
        self.t, self.p, self.f = toks, 0, facts
        self.depth = 0                      # function nesting depth
        self.cond = 0                       # if / else / while / for bodies we are inside
        self.ifd = 0                        # if inside if; an 'else if' counts one deeper
        self.cur_fn = None
        self.scope = None                   # locals of the function being parsed: dict(set=…, read=…)

    def peek(self, k=0):
        i = self.p + k
        return self.t[i] if i < len(self.t) else self.t[-1]
    def is_op(self, v, k=0): t = self.peek(k); return t[0] == 'op' and t[1] == v
    def is_kw(self, v, k=0): t = self.peek(k); return t[0] == 'kw' and t[1] == v

    def next(self):
        t = self.t[self.p]
        if t[0] == 'bad': raise SyntaxErr(t[2], t[1])
        self.p += 1; return t

    def expect(self, v):
        t = self.peek()
        if not (t[0] == 'op' and t[1] == v):
            raise SyntaxErr(t[2], "expected '%s' but found %s" % (v, self.show(t)))
        return self.next()

    @staticmethod
    def show(t): return 'end of file' if t[0] == 'eof' else "'%s'" % (t[1] if t[0] != 'str' else '"%s"' % t[1])

    # ---- statements ----
    def program(self):
        """The top-level statements. The game drops the statement that holds a syntax error, a function among them, and
        everything after it: the functions and calls of the broken statement are taken out of the facts before the error
        goes on (the error itself stays in facts['error']; what was taken out is in facts['dropped'])."""
        while self.peek()[0] != 'eof':
            nf, nc = len(self.f['functions']), len(self.f['calls'])
            try:
                self.stmt()
            except SyntaxErr:
                self.f['dropped'] = dict(functions=self.f['functions'][nf:], calls=self.f['calls'][nc:])
                del self.f['functions'][nf:], self.f['calls'][nc:]
                raise

    def block(self):
        if self.is_op('{'):
            self.next()
            while not self.is_op('}'):
                if self.peek()[0] == 'eof': raise SyntaxErr(self.peek()[2], "missing '}'")
                self.stmt()
            self.next()
        else:
            self.stmt()

    def stmt(self):
        t = self.peek(); k, v, line = t
        if k == 'bad': raise SyntaxErr(line, v)
        if k == 'kw':
            if v == 'if':
                self.next(); self.expect('('); c = self.expr(); self.expect(')')
                if c[0] == 'assign': self.f['if_assigns'].append(line)          # rule assign-in-if
                self.ifd += 1
                if self.ifd >= IF_DEPTH_LIMIT:
                    raise SyntaxErr(line, "this is if number %d inside one another (an 'else if' counts as one deeper): the game "
                                          "calls the %dth a SYNTAX ERROR, in eval() text it ends the server [R, 1.004 and 1.000; "
                                          "seen for an else-if chain and for nested if; a mix of the two not run]: split the "
                                          "chain into separate if blocks or functions" % (self.ifd, IF_DEPTH_LIMIT))
                self.cond += 1; self.block()
                if self.is_kw('else'): self.next(); self.block()
                self.cond -= 1; self.ifd -= 1; return
            if v == 'while':
                self.next(); self.expect('('); c = self.expr(); self.expect(')')
                self.cond += 1; self.block(); self.cond -= 1; return
            if v == 'for':
                self.next(); self.expect('(')
                for sep in (';', ';', ')'):
                    if self.is_op(sep): raise SyntaxErr(line, "for() needs all three expressions; none may be empty")
                    self.expr(); self.expect(sep)
                self.cond += 1; self.block(); self.cond -= 1; return
            if v == 'function':
                self.function_decl(); return
            if v == 'instant':
                self.object_decl(); return
            if v in ('break', 'continue'):
                self.next(); self.expect(';'); return
            if v == 'return':
                self.next()
                if not self.is_op(';'): self.expr()
                self.expect(';'); return
            raise SyntaxErr(line, "unexpected keyword '%s'" % v)
        if k == 'tag' and self.is_op('=', 1):            # IDxxx = number [, "text"];
            self.next(); self.next(); self.expr()
            if self.is_op(','): self.next(); self.expr()
            self.expect(';'); self.f['tags'].append((v, line)); return
        if k == 'id' and v not in KEYWORDS and v.lower() in KEYWORDS:
            try:
                self.plain_stmt(t)
            except SyntaxErr as e:           # 'If', 'Function', 'ELSE' ...: an ordinary word to the engine
                raise SyntaxErr(e.line, "%s  ('%s' is not a keyword: keywords are lower-case only, write '%s')" % (e.msg, v, v.lower()))
            return
        self.plain_stmt(t)

    def plain_stmt(self, t):
        k, v, line = t
        if k == 'id':
            n1 = self.peek(1)
            if n1[0] == 'id' and (self.peek(2)[0] == 'op' and self.peek(2)[1] in ('{', ';')):
                self.next(); self.next()                # Class name { slots };   or   Class name;
                self.f['datablocks'].append(dict(cls=v, name=n1[1], line=line, slots=self.slots_opt()))
                self.expect(';'); return
            if n1[0] == 'op' and n1[1] == '{':
                self.next(); self.f['datablocks'].append(dict(cls=v, name='', line=line, slots=self.slots_opt()))
                self.expect(';'); return
        e = self.expr()
        if e[0] not in ('call', 'assign'):
            raise SyntaxErr(line, 'a statement must be a function call or an assignment')
        if not self.is_op(';'):
            raise SyntaxErr(self.peek()[2] if self.peek()[2] == line else line, "missing ';' (found %s)" % self.show(self.peek()))
        self.next()

    def function_decl(self):
        self.next(); nt = self.peek()
        if nt[0] == 'tag': raise SyntaxErr(nt[2], "function name '%s' starts with 'ID', which the engine reads as a tag" % nt[1])
        if nt[0] != 'id': raise SyntaxErr(nt[2], 'expected a function name but found %s' % self.show(nt))
        self.next(); self.expect('('); params = []
        if not self.is_op(')'):
            while True:
                pt = self.next()
                if pt[0] != 'var': raise SyntaxErr(pt[2], 'function parameters must be variables (%%name), found %s' % self.show(pt))
                if pt[1][0] == '$': self.f['global_params'].append((pt[2], pt[1]))   # rule global-param
                params.append(pt[1])
                if self.is_op(','): self.next(); continue
                break
        self.expect(')')
        if not self.is_op('{'): raise SyntaxErr(self.peek()[2], "function body must be in { }")
        self.f['functions'].append(dict(name=nt[1], params=params, line=nt[2], top=(self.depth == 0 and self.cond == 0)))
        prev = self.cur_fn, self.scope
        self.cur_fn = nt[1]; self.depth += 1
        self.scope = dict(set={p.lower() for p in params}, read={}, dynamic=False, bare=[])
        self.block()
        sc = self.scope
        self.depth -= 1; self.cur_fn, self.scope = prev
        # the function's %locals, for the rules unset-local and bare-local: those it sets (parameters among them),
        # those it reads with the line, whether eval() or exec() runs in it, the bare words it compares or computes with
        self.f['scopes'].append(dict(fn=nt[1], set=sc['set'], read=sc['read'], dynamic=sc['dynamic'], bare=sc['bare']))

    def slots_opt(self):
        slots = []
        if self.is_op('{'):
            self.next()
            if self.is_op('}'): raise SyntaxErr(self.peek()[2], 'a { } block needs at least one field assignment')
            while not self.is_op('}'): slots.append(self.slot_assign())
            self.next()
        return slots

    def slot_assign(self):
        t = self.next()
        if t[0] not in ('id', 'tag', 'kw'): raise SyntaxErr(t[2], 'expected a field name but found %s' % self.show(t))
        if t[0] != 'id': raise SyntaxErr(t[2], "'%s' cannot be used as a field name" % t[1])
        if self.is_op('['):
            self.next(); self.aidx(); self.expect(']')
            if self.is_op('['): self.next(); self.expr(); self.expect(']')
        self.expect('=')
        if self.is_op('{'):
            self.next(); self.expr_list('}'); self.expect('}')
        else:
            self.expr()
        self.expect(';'); return t[1]

    def object_decl(self):
        line = self.next()[2]; ct = self.next()
        if ct[0] != 'id': raise SyntaxErr(ct[2], 'expected a class name after instant')
        if not (self.is_op('{') or self.is_op(';')): self.expr()
        if self.is_op('{'):
            self.next()
            if self.is_op('}'): raise SyntaxErr(self.peek()[2], 'an instant { } block needs at least one field or sub-object')
            while not self.is_op('}') and not self.is_kw('instant'): self.slot_assign()
            while self.is_kw('instant'): self.object_decl()
            self.expect('}')
        self.expect(';'); self.f['objects'].append((ct[1], line))

    def split_args(self, a, b):
        """Top-level arguments between token positions a..b, each as its list of tokens."""
        args, cur, depth = [], [], 0
        for t in self.t[a:b]:
            if t[0] == 'op' and t[1] in '([{': depth += 1
            elif t[0] == 'op' and t[1] in ')]}': depth -= 1
            elif t[0] == 'op' and t[1] == ',' and depth == 0:
                args.append(cur); cur = []; continue
            cur.append(t)
        if cur or args: args.append(cur)
        return args

    # ---- expressions ----
    def expr_list(self, closer):
        n, nodes = 0, []
        self.last_args = nodes
        if self.is_op(closer): return n
        while True:
            nodes.append(self.expr()); n += 1
            if self.is_op(','): self.next(); continue
            self.last_args = nodes
            return n

    def aidx(self):
        self.expr()
        while self.is_op(','): self.next(); self.expr()

    def expr(self, minp=0):
        left = self.unary()
        while True:
            t = self.t[self.p]
            if t[0] != 'op': break
            p = PREC.get(t[1])
            if p is None or p < minp: break
            self.p += 1
            right = self.expr(p + 1)
            if p == 5: self.team_compare(left, right, t[2])
            if p != 7 and self.scope is not None:        # a bare word compared or computed with (joined with @: a name being built)
                self.scope['bare'] += [(x[1], x[2], t[1]) for x in (left, right) if x[0] == 'const' and len(x) == 3]
            left = ('bin', t[1])
        return left

    def team_compare(self, a, b, line):
        for x, y in ((a, b), (b, a)):
            if x[0] == 'call' and x[1].lower() == 'getteam' and y[0] == 'tag' and y[1].lower() in TEAM_TAGS:
                self.f['team_compares'].append((line, y[1]))                    # rule team-tag

    def unary(self):
        t = self.peek()
        if t[0] == 'op' and t[1] in ('-', '!', '~', '*'):
            self.next(); self.unary(); return ('un', t[1])
        return self.postfix(self.primary())

    def assign_tail(self, node):
        """After a variable or slot access: '=', '++', '--' or an assignment operator."""
        t = self.peek()
        if t[0] != 'op': return node
        if t[1] == '=':
            self.next()
            if node[0] == 'slot' and self.is_op('{'):
                self.next(); self.expr_list('}'); self.expect('}')
            else:
                self.expr()
            return ('assign',)
        if t[1] in ('++', '--'): self.next(); return ('assign',)
        if t[1] in ASSIGN_OPS: self.next(); self.expr(); return ('assign',)
        return node

    def primary(self):
        t = self.next(); k, v, line = t
        if k == 'var':
            low = v.lower()
            self.f['vars'].add(low)
            indexed = self.is_op('[')
            if indexed:
                self.next(); self.aidx(); self.expect(']')
            if v[0] == '%':
                nt = self.peek()
                writes = nt[0] == 'op' and (nt[1] == '=' or nt[1] in ('++', '--') or nt[1] in ASSIGN_OPS)
                if self.depth == 0:
                    self.f['filelocals'].setdefault(low, line)
                elif self.scope is not None and not indexed:     # %a[%i] is a different variable per index
                    if writes: self.scope['set'].add(low)
                    else: self.scope['read'].setdefault(low, line)
            return self.assign_tail(('var',))
        if k == 'str':
            self.f['strings'].append((v, line)); return ('str', v)
        if k in ('int', 'flt'): return ('num',)
        if k == 'tag':
            self.f['taguses'].append((v, line)); return ('tag', v)
        if k == 'id':
            if self.is_op('('):
                self.next(); start = self.p
                n = self.expr_list(')'); argnodes = self.last_args; self.expect(')')
                if v.lower() == 'getteam' and n == 1 and argnodes[0][0] == 'bin' and PREC[argnodes[0][1]] in (5, 6):
                    self.f['getteam_compares'].append((line, argnodes[0][1]))   # rule getteam-compare
                toks = self.split_args(start, self.p - 1)
                offs = getattr(self.t, 'offs', None)
                span = (offs[start - 1] + 1, offs[self.p - 1]) if offs else None    # the text between ( and )
                self.f['calls'].append(dict(name=v, argc=n, line=line, fn=self.cur_fn, span=span,
                                            args=[(x[0][0], x[0][1]) if len(x) == 1 else None for x in toks],
                                            argtoks=[[(y[0], y[1]) for y in x] for x in toks]))
                if self.scope is not None and v.lower() in ('eval', 'exec'):
                    self.scope['dynamic'] = True     # text or a file run in this function's frame may set locals
                return ('call', v)
            self.f['barewords'].append((v, line)); return ('const', v, line)
        if k == 'kw' and v == 'break': return ('const', v)
        if k == 'op' and v == '(':
            e = self.expr(); self.expect(')'); return ('paren',) if e[0] != 'assign' else e
        if k == 'op' and v == '.':
            raise SyntaxErr(line, "a number cannot start with '.'; write 0.5, not .5")
        if k == 'op' and v in ('++', '--'):
            raise SyntaxErr(line, "prefix %s is not supported; write %%x%s after the variable" % (v, v))
        raise SyntaxErr(line, 'unexpected %s' % self.show(t))

    def postfix(self, node):
        while self.is_op('.'):
            dot = self.next(); nt = self.next()
            if nt[0] != 'id': raise SyntaxErr(dot[2], "expected a field name after '.'")
            if self.is_op('('):
                self.next(); n = self.expr_list(')'); self.expect(')')
                self.f['calls'].append(dict(name=nt[1], argc=n, line=nt[2], fn=self.cur_fn, method=True)); node = ('call', nt[1])
                continue
            if self.is_op('['):
                self.next(); self.aidx(); self.expect(']')
                if self.is_op('['): self.next(); self.expr(); self.expect(']')
            node = self.assign_tail(('slot',))
        return node


# Forms of other script languages that are not in this one, as a hint added to the syntax error on their line
# (SKILL.md 1.5). Each is looked for in the line's code, with comments and the insides of strings blanked out.
OTHER_LANGUAGE = [
    (re.compile(r'\]\s*\['), "$a[i][j] is not in this language: write $a[i, j]"),
    (re.compile(r'!?\$='), "$= and !$= are not in this language: compare text with == and !="),
    (re.compile(r'\?'), "?: is not in this language: use if / else"),
    (re.compile(r'\b(?:SPC|TAB|NL)\b'), "SPC, TAB and NL are not in this language: join with @ \" \" @"),
]


def language_hint(text, line):
    """The hint for a form of another language on this line of the text, or ''."""
    lines = text.split('\n')
    if not 1 <= line <= len(lines): return ''
    code = re.sub(r'"(?:[^"\\]|\\.)*"', '""', lines[line - 1])
    code = re.split(r'//|#', code)[0]
    for rx, hint in OTHER_LANGUAGE:
        if rx.search(code): return hint
    return ''


def parse(text):
    facts = new_facts()
    try:
        Parser(lex(text), facts).program()
    except SyntaxErr as e:
        hint = language_hint(text.replace('\r\n', '\n').replace('\r', '\n'), e.line)
        facts['error'] = (e.line, e.msg + ('  (%s)' % hint if hint and hint not in e.msg else ''))
    return facts


def expand_script_text(facts):
    """Script text given to schedule(), eval() and the order menus (CODE_ARG) is parsed too: its calls join
    facts['calls'] (marked 'later': True when the text runs after the calling function has ended), its tags join the
    tag uses, the vehicle handlers it defines are noted on the call ('defines'), and each text is kept in
    facts['script_texts'] with its syntax error, if any. One level deep: text inside such text is not opened."""
    for c in list(facts['calls']):
        n, a = c['name'].lower(), c.get('args') or []
        if n in CODE_ARG and len(a) > CODE_ARG[n][0] and a[CODE_ARG[n][0]] and a[CODE_ARG[n][0]][0] == 'str':
            pos, later = CODE_ARG[n]
            code = unescape(a[pos][1])
            sub = new_facts(); error = None
            try:
                p = Parser(lex(code), sub); p.depth = 1; p.program()
            except SyntaxErr as e:
                error = e.msg
            facts['script_texts'].append(dict(name=c['name'], line=c['line'], code=code, error=error))
            c['defines'] = [(_vehicle_handler(sf['name']), sf['name']) for sf in sub['functions'] if _vehicle_handler(sf['name'])]
            for sc in sub['calls']:
                if sc.get('span'): sc['argtext'] = code[sc['span'][0]:sc['span'][1]]    # as the game will run it, unescaped
                sc['line'] = c['line']; sc['fn'] = c.get('fn'); sc['span'] = None; sc['later'] = n == 'schedule'; facts['calls'].append(sc)   # its span is in the inner text
            for tg, _ in sub['taguses']: facts['taguses'].append((tg, c['line']))


# ---- what a rule is handed -----------------------------------------------------------------------------------------

class Script:
    """One script as a rule sees it (a rule calls it s).

    What the parser noted:
      s.functions     [dict]: name, params (the %names), line, top (False when defined inside a function or an if body)
      s.calls         [dict]: name, line, argc (number of arguments), fn (the function it stands in, None at the top),
                      args (per argument (kind, text) when it is one token, else None; kinds: 'id' a bare word, 'str'
                      quoted text, 'int', 'flt', 'var', 'tag'), argtoks (per argument its tokens). %x.f() has
                      method=True and no args. Calls found inside schedule()/eval() text have 'later' (True: the text
                      runs after the function has ended). The calls of the statement that holds the first syntax error,
                      above the error, are in s.calls too (dropped=True): the game drops them, but they are lines to fix
                      all the same; facts['calls'], which other tools index, leaves them out
      s.typed_calls   s.calls without those found inside script text
      s.lines         the file's lines as typed
      s.facts         all of it: also ['strings'] [(text, line)], ['taguses'] [(tag, line)], ['datablocks'], ['tags'],
                      ['filelocals'], ['error'] (line, text) of the first syntax error, and the notes for single rules
    The text, for rules that search it (each made when first asked for, then kept):
      s.raw           the file as read
      s.code          comments blanked out, the same length and lines (\\r\\n made \\n)
      s.masked        s.code with the inside of every "string" blanked too: what is found here is code
      s.text_cr, s.code_cr, s.masked_cr   the same three with a lone carriage return made a line end as well (some
                      rules were written on that reading; kept apart so that no finding moves)
      s.function_bodies   [(name, start, end)] of each function body in s.masked
      s.execd         the text of the files the script execs from its own folder; s.loaded_with: of the scripts that
                      exec this one, and all they exec
    Beyond the script:
      s.path          the file's path (None when only its text was given, as in analyse())
      s.known         the tables, the libraries, the other files, the options: see Known
      s.memo(key, f)  f() the first time, the kept result afterwards: for work that two rules share
    """
    def __init__(self, text, facts, path=None, known=None):
        self.raw, self.facts, self.path, self.known = text, facts, path, known
        self._kept = {}

    def memo(self, key, make):
        if key not in self._kept: self._kept[key] = make()
        return self._kept[key]

    functions = property(lambda self: self.facts['functions'])
    calls = property(lambda self: self.memo('calls', lambda: self.facts['calls'] + [
        dict(c, dropped=True) for c in (self.facts.get('dropped') or {}).get('calls', ())]))
    lines = property(lambda self: self.facts.get('lines') or [])
    typed_calls = property(lambda self: self.memo('typed_calls', lambda: [c for c in self.calls if 'later' not in c]))
    code = property(lambda self: self.memo('code', lambda: _blank_comments(self.raw.replace('\r\n', '\n'))))
    masked = property(lambda self: self.memo('masked', lambda: _mask_strings(self.code)))
    text_cr = property(lambda self: self.memo('text_cr', lambda: self.raw.replace('\r\n', '\n').replace('\r', '\n')))
    code_cr = property(lambda self: self.memo('code_cr', lambda: _blank_comments(self.text_cr)))
    masked_cr = property(lambda self: self.memo('masked_cr', lambda: _mask_strings(self.code_cr)))
    function_bodies = property(lambda self: self.memo('function_bodies', lambda: _functions(self.masked)))
    execd = property(lambda self: self.memo('execd', lambda: _exec_texts(self.path)))
    loaded_with = property(lambda self: self.memo('loaded_with', lambda: _loaded_with(self.path)))

    @property
    def calls_and_columns(self):
        """s.calls and, as calls, the functions named by the scoreboard's columns: the board calls each with the row's
        player ID or team bit [S]. Such an entry has column=True and no argc."""
        def look():
            calls = list(self.calls)
            for m in re.finditer(r'^[^/\n]*\$scoreboard::(?:player|team)columnfunction\d+\s*=\s*"([A-Za-z_][\w:]*)"\s*;',
                                 self.raw, re.I | re.M):
                calls.append(dict(name=m.group(1), line=self.raw.count('\n', 0, m.start(1)) + 1, args=[], column=True))
            return calls
        return self.memo('calls_and_columns', look)


class Known:
    """What the checker knows beyond the one script (a rule reaches it as s.known). Names are keyed in lower case.
      commands      engine commands: lower-case name -> name as registered; empty when no command table was found
      arg_ranges    lower-case command -> (fewest arguments, most or None, where the range is from, the usage text)
      client_only   commands that only work on a client, as registered
      not_in_1000   commands retail 1.000 lacks
      improved      the commands only Starsiege Improved has (improved_names.csv), whatever --exe says; with --exe improved
                    they are in commands and arg_ranges too
      tags          the known IDxxx tags, or None when no tag table was given
      functions     every function of the libraries and of the files checked: lower-case name -> as written
      params        lower-case function name -> how many parameters it declares
      gated         lower-case function name -> the libraries of GATED_LIBS that define it; ungated: names that some
                    other file defines too; stock_files: file names of the stock scripts the function table knows
      allow         names accepted with --allow; allow_prefix: the NAME* forms
      files         the paths of all files checked in this run
      exe, mis, mis_dir, libs, no_defaults   the options --exe, --mis, --mis-dir, --lib (the stock libraries first), --no-defaults
    """
    def __init__(self):
        self.commands, self.arg_ranges, self.client_only, self.not_in_1000, self.has_1000_col = {}, {}, set(), set(), False
        self.improved = {}
        self.tags = None
        self.functions, self.params = {}, {}
        self.gated, self.ungated, self.stock_files = {}, set(), set(GATED_LIBS)
        self.allow, self.allow_prefix = set(), ()
        self.files = []
        self.exe, self.mis, self.mis_dir, self.libs, self.no_defaults = '1004', None, None, [], False
        self._lib_seen, self._pool = set(), None

    @property
    def suggest_pool(self):
        """Every known name, for "did you mean": lower case -> as written."""
        if self._pool is None: self._pool = {**self.commands, **self.functions}
        return self._pool

    def read_commands(self, path):
        """A commands CSV (cs_command_reference.csv) or a plain list of names."""
        rows, plain = load_names(path, 'name')
        for r in rows:
            if not r['name']: continue
            low = r['name'].lower(); self.commands[low] = r['name']
            if not plain and r.get('side', '') == 'client': self.client_only.add(r['name'])
            if not plain and 'retail_1000' in r:
                self.has_1000_col = True
                if r['retail_1000'] == 'no': self.not_in_1000.add(low)
            if not plain and r.get('min_args', '') != '':
                self.arg_ranges[low] = (int(r['min_args']), int(r['max_args']) if r.get('max_args', '') != '' else None,
                                        r.get('args_basis', ''), r.get('usage_text_in_exe', ''))

    def read_improved(self, path):
        """improved_names.csv: the names only Starsiege Improved has. Its callbacks and variables are for the reader."""
        if self.exe == 'improved': self.arg_ranges['control::performclick'] = (1, 3, 'improved', 'Control::performClick(name[, x, y])')   # the stock command, mended there
        for r in load_names(path, 'name')[0]:
            low = r['name'].lower()
            if r['kind'] != 'command' or low in self.commands: continue
            self.improved[low] = r['name']
            if self.exe != 'improved': continue
            self.commands[low] = r['name']
            if r['min_args'] != '':
                self.arg_ranges[low] = (int(r['min_args']), int(r['max_args']) if r['max_args'] != '' else None, 'improved', r['usage'])

    def learn(self, funcs, origin=None):
        """Functions that count as defined; origin: the file they are from, when it is a library given by name."""
        for f in funcs:
            low = f['name'].lower(); self.functions[low] = f['name']
            self.params[low] = f['params'] if isinstance(f['params'], int) else len(f['params'])
            o = (f.get('file') or origin or '').lower()
            if o: self.stock_files.add(o)
            if o in GATED_LIBS: self.gated.setdefault(low, set()).add(o)
            else: self.ungated.add(low)

    def seen(self, path):
        """Marks a file as read, so that it is not read again as a library."""
        self._lib_seen.add(os.path.normcase(os.path.abspath(path)))

    def load_lib(self, path, by_name=False):
        """Reads a library: a .cs file or a CSV made by --list-functions. by_name: a library given with --lib (or a
        stock one), whose file name says where its functions are from. -> its facts (None for a CSV or a file read before)"""
        key = os.path.normcase(os.path.abspath(path))
        if key in self._lib_seen: return None
        self._lib_seen.add(key)
        if path.lower().endswith('.csv'):
            self.learn(dict(name=r['name'], params=int(r.get('params') or 0), file=r.get('file', '')) for r in load_names(path, 'name')[0] if r['name'])
            return None
        fa = analyse_lib(path); self.learn(fa['functions'], os.path.basename(path) if by_name else None)
        if self.tags is not None: self.tags.update(t.lower() for t, _ in fa['tags'])
        return fa


def study(text):
    """Reads a script's text: parses it, opens the script text inside it, and runs the rules that need nothing but the
    text (PARSE_RULES). -> the Script; its .facts['warn'] holds those rules' findings as [(line, Msg)], by line."""
    try: facts = parse(text)
    except RecursionError:                               # e.g. one if / else if chain of several hundred links
        facts = new_facts(); facts['error'] = (1, 'nested too deeply for this checker (a very long if / else if chain?): not checked')
        return Script(text, facts)
    if facts['error']:
        # Files pulled out of a .vol by the usual extractors keep the volume's padding: one to
        # three stray bytes at the end (entries are aligned to four bytes). The game's own copy
        # does not have them, and even if it did, a syntax error in the last statement of a file
        # drops nothing but that statement.
        body = text.rstrip(' \t\r\n\x00\x1a')
        for k in (0, 1, 2, 3):
            if len(body) <= k: break
            alt = parse(body[:len(body) - k])
            junk = body[len(body) - k:] + ''.join(c for c in text[len(body):] if c in '\x00\x1a')
            if alt['error'] is None and junk:
                alt['trailing'] = (body.count('\n') + 1, junk)      # rule trailing-chars
                facts = alt
                break
    facts['lines'] = text.split('\n')
    expand_script_text(facts)
    s = Script(text, facts)
    facts['warn'] = sorted(run_rules(s, PARSE_RULES), key=lambda x: x[0])
    return s


def analyse(text):
    """What the parser notes about a script's text, with the findings of the rules that need only the text in ['warn'].
    The function other tools call (cs_read.py, dat_lint.py)."""
    return study(text).facts


def run_rules(s, names):
    """The findings of the rules named, on one script: [(line, Msg)]."""
    return [(line, Msg(name, text)) for name in names for line, text in CHECKS[name](s) or ()]


def dot_checks(path, others=()):
    """The two dot-operator rules on one file alone (others: files checked with it). -> [(line, Msg)]"""
    try: text = read(path)
    except Exception: return []
    k = Known(); k.files = [path] + list(others)
    return run_rules(Script(text, new_facts(), path, k), ('dot-unset-entry', 'dot-number-entry'))


def lifecycle_checks(path, client_only=()):
    """The rules on servers and the life of a mission on one file alone. -> [(line, Msg)]"""
    try: text = read(path)
    except Exception: return []
    k = Known(); k.files = [path]; k.client_only = client_only
    return run_rules(Script(text, new_facts(), path, k), ('vehicles-kept', 'vehicle-unplaced', 'position-same-tick', 'scoreboard-timer',
                                                          'team-hit-penalty', 'createserver', 'client-only'))


# ---- reading text and files ----------------------------------------------------------------------------------------

def read(path):
    with open(path, 'rb') as f: return f.read().decode('latin-1')


def cs_files(paths):
    for p in paths:
        if os.path.isdir(p):
            for r, _, fs in os.walk(p):
                for f in sorted(fs):
                    if f.lower().endswith('.cs'): yield os.path.join(r, f)
        else:
            yield p


def norm_path(s):
    return re.sub(r'[\\/]+', '/', s).strip('/').lower()


def find_mis(script, mis, mis_dir):
    if mis: return mis
    base = os.path.splitext(os.path.basename(script))[0].lower() + '.mis'
    own = os.path.dirname(os.path.abspath(script))
    for f in sorted(os.listdir(own)) if os.path.isdir(own) else []:
        if f.lower() == base: return os.path.join(own, f)
    if mis_dir:
        for r, _, fs in os.walk(mis_dir):
            for f in sorted(fs):
                if f.lower() == base: return os.path.join(r, f)
    return None


def find_default(names, want_dir=False):
    for d in (HERE, os.path.join(HERE, '..', 'docs'), os.path.join(HERE, '..', 'data'),
              os.path.join(HERE, '..', 'out'), os.path.join(HERE, '..', 'references'), os.path.join(HERE, '..')):
        for n in names:
            p = os.path.normpath(os.path.join(d, n))
            if (os.path.isdir(p) if want_dir else os.path.isfile(p)): return p
    return None


def load_names(path, column):
    """Names from a CSV with the given column, or from a plain one-per-line list. -> (rows, plain)"""
    with open(path, encoding='latin-1') as f: lines = f.read().splitlines()
    if lines and column in [h.strip() for h in lines[0].split(',')]:
        return list(csv.DictReader(lines)), False
    return [{column: l.strip()} for l in lines if l.strip() and not l.startswith('#')], True


def is_improved_table(path):
    """improved_names.csv, under any name: a CSV with the columns name and kind."""
    try:
        with open(path, encoding='latin-1') as f: return f.readline().strip().lower().startswith('name,kind,min_args')
    except OSError: return False


def _blank_comments(text):
    """The text with every // and # comment replaced by spaces (same length). A // or # inside a string starts none."""
    out, i, n, q = list(text), 0, len(text), None
    while i < n:
        c = text[i]
        if q:
            if c == '\\': i += 2; continue
            if c == q or c == '\n': q = None
        elif c in '"\'': q = c
        elif c == '#' or text.startswith('//', i):
            j = text.find('\n', i); j = n if j == -1 else j
            out[i:j] = ' ' * (j - i); i = j; continue
        i += 1
    return ''.join(out)


def _mask_strings(text):
    """The text with the inside of every "..." and '...' replaced by spaces (same length), so that code is not found in
    scheduled or eval'd text and braces in strings do not count."""
    out, i, n = list(text), 0, len(text)
    while i < n:
        c = text[i]
        if c in '"\'':
            j = i + 1
            while j < n and text[j] != c and text[j] != '\n':
                j += 2 if text[j] == '\\' and c == '"' else 1
            for k in range(i + 1, min(j, n)): out[k] = ' '
            i = j + 1
        else: i += 1
    return ''.join(out)


def _functions(masked):
    """[(name, body_start, body_end)] by brace matching on string-masked, comment-free text."""
    found = []
    for m in re.finditer(r'\bfunction\s+([A-Za-z_][\w:]*)\s*\([^)]*\)\s*\{', masked):
        depth, i = 1, m.end()
        while i < len(masked) and depth:
            if masked[i] == '{': depth += 1
            elif masked[i] == '}': depth -= 1
            i += 1
        found.append((m.group(1), m.end(), i))
    return found


CALL_RX = re.compile(r'(?<![%$.\w:])([A-Za-z_][\w:]*)\s*\(')
NOT_CALLS = {'if', 'else', 'while', 'for', 'return', 'function', 'break', 'continue'}


def body_calls(text):
    """[(name, line of 'function', [names its body calls, in order, once each])] for every definition in the text; calls
    inside strings (schedule and eval text) are not counted."""
    masked = _mask_strings(_blank_comments(text.replace('\r\n', '\n').replace('\r', '\n')))
    out = []
    for name, b, e in _functions(masked):
        start = masked.rfind('function', 0, b)
        calls = list(dict.fromkeys(m.group(1) for m in CALL_RX.finditer(masked, b, e) if m.group(1).lower() not in NOT_CALLS))
        out.append((name, masked.count('\n', 0, start) + 1, calls))
    return out


def _exec_texts(path, seen=None):
    """The text of the files a script execs that sit in its own folder, followed recursively (a test map execs its
    libraries: dm_my_x.cs < myTestStdLib.cs). Used where a rule is met by a library, e.g. the clean-up."""
    seen = seen if seen is not None else {os.path.abspath(path)}
    try: text = read(path)
    except Exception: return ''
    out = ''
    for m in re.finditer(r'\bexec\s*\(\s*"([^"]+\.cs)"\s*\)', text, re.I):
        q = os.path.join(os.path.dirname(os.path.abspath(path)), m.group(1))
        if not os.path.isfile(q):            # the same name in another case (the game's names are not case-sensitive)
            d = os.path.dirname(q)
            hit = [f for f in os.listdir(d) if f.lower() == m.group(1).lower()] if os.path.isdir(d) else []
            q = os.path.join(d, hit[0]) if hit else q
        if os.path.isfile(q) and os.path.abspath(q) not in seen:
            seen.add(os.path.abspath(q))
            try: out += '\n' + read(q) + _exec_texts(q, seen)
            except Exception: pass
    return out


def _loaded_with(path):
    """The text of everything loaded together with a library file: for each script in its folder that execs it, that
    script and all it execs (a case file's vehicles are placed by a check file the same map loads)."""
    d = os.path.dirname(os.path.abspath(path)); base = os.path.basename(path).lower()
    out = ''
    try: names = os.listdir(d)
    except OSError: return ''
    for f in names:
        q = os.path.join(d, f)
        if not f.lower().endswith('.cs') or os.path.abspath(q) == os.path.abspath(path) or not os.path.isfile(q): continue
        try: text = read(q)
        except Exception: continue
        if re.search(r'\bexec\s*\(\s*"' + re.escape(base) + r'"\s*\)', text, re.I):
            out += '\n' + text + _exec_texts(q)
    return out


_LIB_CACHE = {}                                         # a library's reading, kept for later main() calls in one process


def analyse_lib(path):
    """analyse() of a library file, read once per process while the file is unchanged (the corpus census calls main()
    once per script: without this, every call parsed the 149 stock libraries again, 95% of its time)."""
    try: st = os.stat(path); key = (os.path.abspath(path), st.st_mtime_ns, st.st_size)
    except OSError: return analyse(read(path))
    if key not in _LIB_CACHE: _LIB_CACHE[key] = analyse(read(path))
    return _LIB_CACHE[key]


# ---- the command line ----------------------------------------------------------------------------------------------

def build_parser():
    ap = argparse.ArgumentParser(
        prog='cs_lint.py', usage='cs_lint.py [options] file.cs|folder [...]',
        description='Checks Starsiege (Dynamix, 1999) .cs console scripts: the syntax errors that make the game drop the '
                    'rest of a file, calls to names that do not exist, wrong argument counts, and the mistakes that '
                    'game runs showed. It reads the scripts; it changes nothing.',
        epilog='Each finding is "file:line: E|W text [rule]": E is a syntax error, W a warning. A line that ends in '
               '"// cs_lint: ok, <why>" has its warnings passed. Exit status: 1 when a file has a syntax error, else 0; 2 for a wrong command line. '
               '--rules lists every rule, --help-all prints the full description.')
    ap.add_argument('files', nargs='*', help='.cs files, folders (every .cs file inside) or wildcards (maps\\*.cs)')
    ap.add_argument('--mis', metavar='FILE', help='the .mis the script belongs to: its "MissionGroup/..." paths are checked '
                                                  'against the mission (a .mis of the same name beside the script is found by itself)')
    ap.add_argument('--mis-dir', metavar='DIR', help='a folder searched for <script name>.mis')
    ap.add_argument('--lib', action='append', default=[], metavar='PATH',
                    help='a library the script uses that is not in its folder: a .cs file, a folder of them, or a CSV made '
                         'by --list-functions. May be repeated; the stock libraries are always known')
    ap.add_argument('--allow', action='append', default=[], metavar='NAME',
                    help="accept this name as a command; NAME* accepts a whole prefix (--allow 'gl*' for an add-on's "
                         'commands). May be repeated')
    ap.add_argument('--exe', choices=['1000', '1004', 'improved', 'slopsiege'], default='1004',
                    help='the build the script is for (default 1004): with 1000, calls to the 79 commands retail 1.000 '
                         'lacks are reported, and the eight commands only 1.000 has are accepted; improved: Starsiege Improved, '
                         'which is 1.004 and the commands of improved_names.csv')
    ap.add_argument('--strict', action='store_true', help='also report style-level findings (%s)' % ', '.join(sorted(STRICT_RULES)))
    ap.add_argument('--disable', action='append', default=[], metavar='RULE',
                    help='do not report this rule (a name from --rules); several with commas or by repeating the option')
    ap.add_argument('--only', action='append', default=[], metavar='RULE', help='report only these rules (and syntax errors)')
    ap.add_argument('--rules', action='store_true', help='list every rule with what it reports, and stop')
    ap.add_argument('--json', action='store_true', help='print the facts and findings as JSON instead of text')
    ap.add_argument('--list-functions', action='store_true',
                    help='print name,params,file,calls of every function defined in the files (a valid --lib file) and stop')
    ap.add_argument('--commands', action='append', default=[], metavar='FILE',
                    help='engine command names: a CSV with a name column or a plain list (default: cs_command_reference.csv beside this file)')
    ap.add_argument('--tags', metavar='FILE', help='known tag names (default: cs_tags.txt beside this file)')
    ap.add_argument('--no-defaults', action='store_true', help='do not look for the tables beside this file; use only what the options name')
    ap.add_argument('-q', '--quiet', action='store_true', help='no summary line')
    ap.add_argument('--version', action='version', version='cs_lint.py %s (Starsiege 1.000 to 1.004)' % VERSION)
    ap.add_argument('--help-all', action='store_true', help='print the full description of the options and checks')
    return ap


def print_rules():
    print('cs_lint.py %s: the rules. E = syntax error, W = warning. Switch one off with --disable NAME.' % VERSION)
    print('The marks in a finding say what it rests on: [S] the scripts shipped with the game, [C] community scripts,')
    print('[R, version] seen in a game run on that exe (1.000, 1.003r = the 2021 community exe, 1.004), [E] read in the exe.\n')
    width = max(len(n) for n in RULES)
    for name, (sev, what) in RULES.items():
        print('%s  %-*s  %s' % (sev, width, name, what))


def list_functions(files):
    """--list-functions: name,params,file,calls of every function defined in the files (a valid --lib file)."""
    out = csv.writer(sys.stdout, lineterminator='\n'); out.writerow(['name', 'params', 'file', 'calls'])
    for p in cs_files(files):
        text = read(p); bodies = {}
        for name, line, calls in body_calls(text): bodies.setdefault((name.lower(), line), calls)
        for f in analyse(text)['functions']:
            out.writerow([f['name'], len(f['params']), os.path.basename(p), ' '.join(bodies.get((f['name'].lower(), f['line']), []))])


def read_tables(opt):
    """The tables and options as a Known: the commands, the tags, the libraries named with --lib (the stock ones first)."""
    k = Known()
    k.exe = opt.exe
    for path in opt.commands: k.read_commands(path)
    if k.commands:
        for b in BUILTINS: k.commands.setdefault(b.lower(), b)
        for path in opt.improved: k.read_improved(path)
    if opt.exe == '1000' and not k.has_1000_col:
        print("cs_lint.py: --exe 1000: no commands CSV with a 'retail_1000' column was given, so no call is checked "
              "against retail 1.000", file=sys.stderr)
    k.allow = {a.lower() for a in opt.allow if not a.endswith('*')}
    k.allow_prefix = tuple(a[:-1].lower() for a in opt.allow if a.endswith('*'))
    if opt.tags:
        k.tags = {r['tag'].lower() for r in load_names(opt.tags, 'tag')[0] if r['tag']}
    k.exe, k.mis, k.mis_dir, k.libs, k.no_defaults = opt.exe, opt.mis, opt.mis_dir, opt.lib, opt.no_defaults
    if k.commands and k.exe == '1000':                  # retail 1.000's own commands, which no later build has
        for low, (name, _) in ONLY_1000.items(): k.commands.setdefault(low, name)
    for p in cs_files(opt.lib): k.load_lib(p, by_name=True)
    return k


def read_scripts(files, k):
    """Reads the files to check and, as libraries, the scripts they exec() from their own folder. -> {path: Script}"""
    scripts = {}
    for p in cs_files(files):
        k.seen(p)
        scripts[p] = s = study(read(p)); s.path, s.known = p, k
        k.learn(s.facts['functions'])
        if k.tags is not None: k.tags.update(t.lower() for t, _ in s.facts['tags'])
    k.files = list(scripts)
    for p, s in list(scripts.items()):                  # scripts exec()ed from the same folder count as libraries
        todo = [(p, s.facts)]
        while todo:
            src, fa = todo.pop()
            folder = os.path.dirname(os.path.abspath(src))
            for c in fa['calls']:
                a = c.get('args') or []
                if c['name'].lower() != 'exec' or not a or not a[0] or a[0][0] != 'str': continue
                want = os.path.basename(a[0][1]).lower()
                for f in (os.listdir(folder) if os.path.isdir(folder) else []):
                    if f.lower() == want and want.endswith('.cs'):
                        sub = k.load_lib(os.path.join(folder, f))
                        if sub: todo.append((os.path.join(folder, f), sub))
    return scripts


# what is different on Starsiege Improved, for findings that are true of the stock game: said with --exe improved only
IMPROVED_NOTES = {
    'pilot-id': "with $server::CampaignPilots set in the server file such an id gives the campaign's pilot of that number",
    'pilot-fields': 'a field left out gets a fixed default, from build 36 on',
    'pilot-timer': 'this leak is mended, from build 42 on'}


def on_improved(m):
    """The finding m as --exe improved gives it: with its note, or None where the stock game's fault is no fault there."""
    if m.rule == 'no-effect' and m.lower().startswith('nightvision'): return None       # the command works there
    note = IMPROVED_NOTES.get(m.rule)
    return Msg(m.rule, '%s. That is the stock game; on Starsiege Improved %s' % (m, note), m.at) if note else m


def check(s, strict):
    """Every finding of one script: {(line, severity, Msg)}. The rules of PARSE_RULES ran when the text was read
    (study); the others run here. A rule that fails is named on stderr and left out."""
    found = {(line, RULES[m.rule][0], m) for line, m in s.facts['warn']}
    for name, fn in CHECKS.items():
        if name in PARSE_RULES or (name in STRICT_RULES and not strict): continue
        try:
            for line, text in fn(s) or (): found.add((line, RULES[name][0], Msg(name, text)))    # text may be an At
        except Exception as e:
            import traceback
            where = traceback.extract_tb(e.__traceback__)[-1]
            print("cs_lint.py: the rule '%s' stopped at line %d of %s (%s: %s); its findings for %s are left out"
                  % (name, where.lineno, os.path.basename(where.filename), type(e).__name__, e, s.path), file=sys.stderr)
    if s.known.exe == 'improved': found = {(line, sev, x) for line, sev, m in found for x in [on_improved(m)] if x is not None}
    return found


def main(argv):
    for s in (sys.stdout, sys.stderr):                 # Windows consoles are rarely UTF-8 or Latin-1
        try: s.reconfigure(errors='backslashreplace')
        except Exception: pass
    opt = build_parser().parse_args(argv)
    if opt.help_all: print(__doc__); return 0
    if opt.rules: print_rules(); return 0
    if not opt.files:
        print('usage: cs_lint.py [options] file.cs|folder [...]     (cs_lint.py --help for the options)'); return 2
    off = {n.strip().lower() for x in opt.disable for n in x.split(',') if n.strip()}
    only = {n.strip().lower() for x in opt.only for n in x.split(',') if n.strip()}
    for n in sorted((off | only) - set(RULES)):
        near = difflib.get_close_matches(n, RULES, n=1)
        print("cs_lint.py: no rule is called '%s'%s (--rules lists them)" % (n, " (did you mean '%s'?)" % near[0] if near else ''),
              file=sys.stderr)
    if (off | only) - set(RULES): return 2
    if 'syntax' in off:
        print("cs_lint.py: the rule 'syntax' cannot be switched off: the game drops the rest of the file", file=sys.stderr); return 2
    files = []
    for p in opt.files:                                # a wildcard the shell did not expand (Windows)
        hits = sorted(glob.glob(p)) if not os.path.exists(p) and any(ch in p for ch in '*?[') else []
        files.extend(hits or [p])
    opt.files = files
    missing = [p for p in opt.files + opt.lib + opt.commands + [x for x in (opt.tags, opt.mis) if x] if not os.path.exists(p)]
    if missing: print('cs_lint.py: no such file or folder: ' + ', '.join(missing), file=sys.stderr); return 2

    if opt.list_functions: list_functions(opt.files); return 0

    opt.improved = [p for p in opt.commands if is_improved_table(p)]
    opt.commands = [p for p in opt.commands if p not in opt.improved]
    if not opt.no_defaults:
        if not opt.improved:
            d = find_default(['improved_names.csv', os.path.join('..', 'starsiege-improved-scripting', 'scripts', 'improved_names.csv')])
            opt.improved = [d] if d else []                 # the second place: the skill folders side by side, the table in the one for Improved
        if not opt.commands:
            d = find_default(['cs_command_reference.csv']); opt.commands = [d] if d else []
        if not opt.tags: opt.tags = find_default(['tags.csv', 'cs_tags.txt'])
        # the stock libraries are always read: a --lib (a community library) is added to them, never put in their place
        d = find_default([os.path.join('..', 'game_scripts', 'stock1004')], want_dir=True) or find_default(['stock_functions.csv'])
        if d and os.path.abspath(d) not in [os.path.abspath(p) for p in opt.lib]: opt.lib = [d] + opt.lib
        if not opt.mis_dir: opt.mis_dir = find_default([os.path.join('..', 'game_missions')], want_dir=True)

    if opt.exe == 'slopsiege': opt.exe = 'improved'          # the same build under the name it will probably be released with
    if opt.exe == 'improved' and not (opt.improved and opt.commands):
        print("cs_lint.py: --exe improved: %s was not found (beside cs_lint.py, in ../docs, or in the skill folder starsiege-improved-scripting "
              "beside this skill's), so the script cannot be checked for Starsiege Improved (--commands FILE names it)" % ('cs_command_reference.csv' if opt.improved else 'improved_names.csv'), file=sys.stderr)
        return 2
    k = read_tables(opt)
    scripts = read_scripts(opt.files, k)
    results = {p: s.facts for p, s in scripts.items()}

    all_msgs, moved = {}, {}
    passed = 0                                       # W findings on lines marked // cs_lint: ok
    by_abs = {os.path.abspath(p): p for p in scripts}
    def ok_lines_of(path):
        try: return {i + 1 for i, l in enumerate(read(path).split('\n')) if OK_LINE.search(l)}
        except Exception: return set()
    for p, s in scripts.items():
        if SKIP_FILE.search(s.raw):                     # a file that is wrong on purpose (a test of the engine's errors)
            all_msgs[p] = []; s.facts['error'] = None; continue    # not checked: neither a finding nor a failed exit
        msgs = check(s, opt.strict)
        ok_lines = {i + 1 for i, l in enumerate(s.raw.split('\n')) if OK_LINE.search(l)}
        # rules switched off (--disable, --only), and the style-level ones without --strict; a syntax error always stays
        msgs = {x for x in msgs if x[1] == 'E' or (x[2].rule not in off and (not only or x[2].rule in only)
                                                   and (opt.strict or x[2].rule not in STRICT_RULES))}
        # a finding on a line of another file (a library on this map's chain) is given under that file
        away = {x for x in msgs if x[2].at and os.path.abspath(x[2].at) != os.path.abspath(p)}
        for x in away:
            q = by_abs.get(os.path.abspath(x[2].at), x[2].at)
            if x[1] == 'W' and x[0] in ok_lines_of(q): passed += 1; continue
            moved.setdefault(q, []).append(x)
        msgs -= away
        kept = [x for x in msgs if not (x[1] == 'W' and x[0] in ok_lines)]
        passed += len(msgs) - len(kept)
        all_msgs[p] = sorted(kept)
    for q, xs in moved.items():                         # once per file, line and rule: two maps of one library, or the library checked too
        have = {(x[0], x[2].rule) for x in all_msgs.get(q, [])}
        for x in sorted(xs):
            if (x[0], x[2].rule) not in have: have.add((x[0], x[2].rule)); all_msgs.setdefault(q, []).append(x)
        all_msgs[q] = sorted(all_msgs[q])

    if opt.json:
        out = {p: dict(error=r['error'], functions=r['functions'], datablocks=r['datablocks'], objects=r['objects'],
                       calls=[{k: v for k, v in c.items() if k != 'argtoks'} for c in r['calls']],
                       messages=[dict(line=l, severity=s, rule=m.rule, text=m) for l, s, m in all_msgs[p]]) for p, r in results.items()}
        for q in all_msgs:                              # a library on a checked map's chain, not checked itself
            if q not in out: out[q] = dict(library=True, messages=[dict(line=l, severity=s, rule=m.rule, text=m) for l, s, m in all_msgs[q]])
        json.dump(out, sys.stdout, indent=1); return 1 if any(r['error'] for r in results.values()) else 0
    bad = errors = warnings = libs_bad = 0
    def shown(p):                                       # a library not checked itself: relative to here when it is below here
        if p in results: return p
        r = os.path.relpath(p)
        return p if r.startswith('..') or os.path.isabs(r) else r
    for p, msgs in all_msgs.items():
        if msgs:
            if p in results: bad += 1
            else: libs_bad += 1
        for line, sev, m in msgs:
            print('%s:%d: %s %s [%s]' % (shown(p), line, sev, m, m.rule))
            if sev == 'E': errors += 1
            else: warnings += 1
    if not opt.quiet:
        note = ': %d syntax error(s), %d warning(s)' % (errors, warnings) if bad or libs_bad else ''
        if libs_bad: note += '; and %d library file(s) on a checked map\'s chain, not checked themselves, with findings' % libs_bad
        if not k.commands: note += '  (no command table found: unknown-command and argument checks were skipped)'
        if not os.path.isfile(os.path.join(HERE, 'cs_read.py')):
            note += '  (cs_read.py is not beside cs_lint.py: the callback-replaced check was skipped)'
        if passed: note += '; %d finding(s) passed by // cs_lint: ok' % passed
        print('%d file(s) checked, %d with findings%s' % (len(results), bad, note))
    return 1 if any(r['error'] for r in results.values()) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
