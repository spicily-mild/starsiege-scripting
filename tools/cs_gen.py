#!/usr/bin/env python3
"""cs_gen.py: makes Starsiege .cs scripts from a JSON spec. Standard library only.
Free to use and share; not to be sold.

The eighteen kinds:
  server_config   a dedicated server config (Server_*.cs), in the form of the stock Server_*.cs files
  map_script      a multiplayer map script for deathmatch, team deathmatch or capture the flag, in the
                  form of Dynamix's DM_Template.cs and CTF_Template.cs; with "ai_respawns", computer vehicles that
                  come back, and with "player_pods" a fireball where a player drops in (both need respawnLib.cs, a
                  library given with this tool, not yet run in the game)
  overrun_map, swarm_map, overrun_convoy_map, mercs_sandd_map, paintball_map, cnh_map, nasherc_map, hunter_map
                  a map script for a community game mode, in the form its maps share; the mode's community
                  library (named in the script's head with its sha256) is needed and not included
  campaign_definition
                  a single-player campaign's campaign.cs, in the form every campaign's shares
  campaign_news   a campaign's news, scanX.cs, in the form of Dynamix's campaign\\Human\\scanX.cs
  campaign_timeline
                  a campaign's War Timeline, encyclopedia.cs, in the form of Dynamix's campaign\\Human\\encyclopedia.cs
  campaign_mission
                  the script of a campaign's mission: its briefing, objectives and fixed functions, with a marked place
                  for the author's own code. It is no finished mission
  campaign_folder the scripts of a whole campaign from one spec: the four campaign files above, joined, and a readme.txt
  four_horsemen   more maps for Rock's Four Horsemen, a game for a dedicated server: one small file with the bases of each map
                  (needs Rock's own files, not included, and horsemenNavs.cs, a library given with this tool, not yet run)
  mode_on_stock_map
                  Capture and Hold, King of the Hill or Overrun on a multiplayer map that came with the game, which is copied
                  and not changed: the map's own pads become the bases, the throne or the start (needs the mode's community
                  library, not included; not yet run in the game)
  cinematic       a scene the game plays by itself, as a map of its own or inside a mission: a list of shots with their seconds,
                  from which the chain of fades, cameras and sounds is made (not yet run in the game)

usage:
  cs_gen.py build SPEC.json OUT.cs [--facts FILE]
                                           check the spec and write the script; a refused spec writes nothing
  cs_gen.py build SPEC.json OUTFOLDER [--facts FILE]
                                           the same for a campaign_folder spec: writes campaign/<Folder>/... into
                                           OUTFOLDER. A file that is there and different is kept: nothing is written
  cs_gen.py project FILE [OUTFOLDER] [--facts FILE]
                                           check a project file (ss-project 1: a campaign or a map with its objects); with
                                           OUTFOLDER write its scripts there, beside a list ss-built.txt. A second build replaces
                                           only files that nobody changed. The .mis files are made by another tool
  cs_gen.py check DIR [--lint FILE | --no-lint]
                                           rebuild every vector from DIR's specs and DIR's facts.json, and keys.json;
                                           compare the bytes, run cs_lint.py (beside cs_gen.py, or FILE) on each output
  cs_gen.py facts OUT.json                 make the facts from the stock scripts, the tool tables and the community
                                           libraries of the scripts corpus (where they are)
  cs_gen.py vectors DIR                    write the test vectors: specs, outputs, refusals, facts.json, keys.json,
                                           vectors.csv (also needs the tables)
  cs_gen.py keys OUT.json [--facts FILE]   write the list of the keys of every kind, for a page that draws forms: names in
                                           plain words, a sentence of help, type, limits, choices, an example

The manual is CS_GEN.md. Every line the generator can write is a form that a stock or a community script
uses, or, where a script needs a library given with this tool, a form that library's own head gives (the script's head
then names the library and says that it has not been run). mode_on_stock_map puts such forms together in a new way, and its
scripts say that too. One exception: "private" writes $Server::HostPublicGame = false;, which no known stock or community
script sets. The 1.004 executable sends heartbeats to the master servers only while $Server::HostPublicGame and
$ServerHeartBeat are both true [E, 1.004]; with neither set, a stock 1.004 server stalls about 30 seconds, more than
once, in a host name lookup [R, 1.004]. The comment next to each form below names the file it is taken from.
build(), build_files(), check() and check_project() are pure: they take the spec and the facts (plain dicts, lists, strings and numbers)
and touch no file, so that they can be ported line for line to JavaScript and gated byte for byte against the vectors.
"""
import sys, os, json, hashlib, re, subprocess, csv, tempfile, shutil, math, itertools, struct

VERSION = '1.7'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

TERMS = 'Free to use and share; not to be sold.'      # the terms of the checker's manual (CS_LINT.md)


# ======================================================================================================================
# PART 1: THE CORE (pure: no file, no OS, no locale). Port this part to JavaScript line for line.
#
# Types, as JSON gives them: an object is a dict, an array a list, a string a str, true/false a bool (test bool
# BEFORE number: in Python a bool is also an int), a number an int or a float. A whole number written 16.0 is
# accepted as 16 (a JavaScript JSON parser cannot tell 16.0 from 16). Messages never repeat a number the spec gave
# (they name its place: "item 2"), and repeat a string only after it has passed the plain-text test, so both ports
# write the same bytes.
#
# A value that is refused comes back as None (JavaScript: null). Later checks test it only with "is True",
# "is False" or "is None" (JavaScript: === true, === false, === null), never by its truth: a refused "team_play"
# is neither true nor false.
# ======================================================================================================================

KINDS = ['map_script', 'server_config']
TEAMS = ['red', 'blue', 'yellow', 'purple']             # the order of the stock map scripts' AllowTeam lines (DM_Avalanche.cs)
TEAM_WORD = {'red': 'Red', 'blue': 'Blue', 'yellow': 'Yellow', 'purple': 'Purple'}
CONFIG_TEAM_ORDER = ['red', 'yellow', 'blue', 'purple']  # the order of stock Server_TDM_ALL.cs and Server_CTF.cs
BIG = 999999      # a number of more than 6 digits becomes 1.23456e+06 once arithmetic touches it (1.004; retail 1.000 rounds: 1.23457e+06)

COMMON_KEYS = ['author', 'exe', 'kind', 'line_end']
SERVER_KEYS = ['allow_mixed_tech', 'combat_value_limit', 'components', 'custom_maps_ok', 'drop_in_progress',
               'factory_veh_only', 'frag_limit', 'hostname', 'items_form', 'log_file', 'mass_limit', 'max_players', 'missions',
               'password', 'private', 'start_stage', 'team_combat_value_limit', 'team_damage', 'team_mass_limit',
               'team_play', 'teams', 'tech_level_limit', 'time_limit', 'vehicles', 'weapons']
MAP_KEYS = ['ai_respawns', 'allow_deathmatch', 'allow_team_play', 'ctf', 'disable_teams', 'game_type', 'hud_map_offset_x',
            'hud_map_offset_y', 'mission_log', 'mission_name', 'music', 'orders', 'pads', 'planet_sound', 'player_pods', 'teams', 'triggers',
            'weather_sound']
MAP_ORDER_KEYS = ['to', 'who']
MAP_TRIGGER_KEYS = ['class', 'say']
ITEM_KEYS = ['all', 'off', 'on']
PAD_KEYS = ['ammo_rate', 'heal_rate', 'pad_wait_time', 'zen_wait_time']
CTF_KEYS = ['carrier_value', 'death_points', 'flag_time', 'flag_value', 'kill_points', 'max_flag_count']
# Dynamix's CTF_Template.cs values, all but max_flag_count: the template says 4, all six stock CTF_ maps set 8
# (CTF_Winter_Wasteland.cs: "no of flags required by a team to end the game"). And the variable each key sets
CTF_DEFAULTS = {'max_flag_count': 8, 'flag_value': 5, 'carrier_value': 2, 'kill_points': 1, 'death_points': 1,
                'flag_time': 240}
CTF_VARS = [['max_flag_count', '$maxFlagCount'], ['flag_value', '$flagValue'], ['carrier_value', '$carrierValue'],
            ['kill_points', '$killPoints'], ['death_points', '$deathPoints'], ['flag_time', '$flagTime']]
CTF_MIN = {'max_flag_count': 1, 'flag_value': 0, 'carrier_value': 0, 'kill_points': 0, 'death_points': 0,
           'flag_time': 1}
PAD_VARS = [['heal_rate', '$healRate'], ['ammo_rate', '$ammoRate'], ['pad_wait_time', '$padWaitTime'],
            ['zen_wait_time', '$zenWaitTime']]
# ai_respawns and player_pods: respawnLib.cs, a library given with this tool, does the work
RESPAWN_LIB = 'respawnLib.cs'
RESPAWN_KEYS = ['cybrid_ship', 'groups', 'human_ship', 'pod_height', 'pod_sound', 'ship_hover', 'ship_jumper', 'ship_load',
                'ship_longest', 'ship_lost', 'wait']
RESPAWN_GROUP_KEYS = ['group', 'orders', 'place', 'squad', 'way']
RESPAWN_REDROP = 'redrop'                                # rwn_add()'s word for the place: the drop points of the vehicle's own team
RESPAWN_WAYS = ['normal', 'pod', 'ship']                 # rwn_add()'s own words
SQUAD_FORMS = ['Delta', 'SingleFile', 'Pickup']          # the formations of datFormation.cs that begin with a place for the leader, 0,0,0
RESPAWN_LOST = ['for_good', 'next_ship']                 # $rwn_shipLost's
# each key and the setting of respawnLib.cs it changes, in the library's order
RESPAWN_VARS = [['wait', '$rwn_wait'], ['pod_height', '$rwn_podHeight'], ['pod_sound', '$rwn_podSound'],
                ['ship_load', '$rwn_shipLoad'], ['ship_longest', '$rwn_shipLongest'], ['ship_hover', '$rwn_shipHover'],
                ['ship_lost', '$rwn_shipLost'], ['ship_jumper', '$rwn_shipJumper'], ['human_ship', '$rwn_human'], ['cybrid_ship', '$rwn_cybrid']]
RESPAWN_SHIP_KEYS = ['ship_load', 'ship_longest', 'ship_hover', 'ship_lost', 'ship_jumper', 'human_ship', 'cybrid_ship']
RESPAWN_POD_KEYS = ['pod_height', 'pod_sound']
RESPAWN_HEIGHT_MIN = 100         # this tool's own limits. The library lets a pod end 10 m above the ground (rwn_bring()) and
RESPAWN_HEIGHT_MAX = 10000       # counts 400 m of fall a second
LOG_FILE_MAX = 31                # characters of a log's name: this tool's own limit
GAME_PREFIXES = [['dm_', 'deathmatch'], ['tdm_', 'team deathmatch'], ['ctf_', 'capture the flag']]     # the stock maps' DM_ and CTF_, the community's TDM_
MAP_PREFIXES = {'dm': ['DM_'], 'tdm': ['TDM_', 'DM_'], 'ctf': ['CTF_']}
# characters that word processors and keyboards put in, by their code: what each is, with what to write in its place
BAD_CHARS = {'9': 'a tab', '10': 'a line break', '13': 'a line break', '160': 'a fixed space: write a plain one',
             '173': 'a hidden hyphen: take it out', '8203': 'a hidden space: take it out', '65279': 'a hidden mark: take it out',
             '8208': 'a long hyphen: write -', '8209': 'a long hyphen: write -', '8211': 'a long dash: write -', '8212': 'a long dash: write -',
             '8216': 'a curly apostrophe: write \'', '8217': 'a curly apostrophe: write \'',
             '8220': 'a curly quotation mark, as word processors make them',
             '8221': 'a curly quotation mark, as word processors make them',
             '8222': 'a curly quotation mark, as word processors make them', '8230': 'three dots in one character: write ...',
             '228': 'a letter with two dots: write ae', '246': 'a letter with two dots: write oe', '252': 'a letter with two dots: write ue',
             '196': 'a letter with two dots: write Ae', '214': 'a letter with two dots: write Oe', '220': 'a letter with two dots: write Ue',
             '223': 'a German double s: write ss'}


def is_obj(v):
    return isinstance(v, dict)


def is_list(v):
    return isinstance(v, list)


def is_str(v):
    return isinstance(v, str)


def is_bool(v):
    return isinstance(v, bool)


def is_whole(v):
    """A JSON number with a whole value (JavaScript: typeof v === 'number' && Number.isInteger(v))."""
    if isinstance(v, bool):
        return False
    if isinstance(v, int):
        return True
    if isinstance(v, float):
        return v == v and v not in (float('inf'), float('-inf')) and v == int(v)
    return False


def num_text(v):
    """A whole number as the script writes it (JavaScript: String(v))."""
    return str(int(v))


def plain(s):
    """True when every character is printable ASCII (32-126)."""
    i = 0
    while i < len(s):
        c = ord(s[i])
        if c < 32 or c > 126:
            return False
        i += 1
    return True


def hex4(n):
    """The number in hexadecimal, capitals, at least four digits (JavaScript: n.toString(16).toUpperCase(), 0 put before it)."""
    digits = '0123456789ABCDEF'
    out = ''
    while n > 0 or len(out) < 4:
        out = digits[n % 16] + out
        n = n // 16
    return out


def bad_char(s, breaks):
    """Says which character is the first that is not printable ASCII, and where: the end of a refusal. '' when there is none, or
    s is no text. breaks: line breaks (character 10) are right. All before that character is ASCII, so a port counts the same
    places; the character itself may take two places of a JavaScript string: read it with codePointAt()."""
    if not is_str(s):
        return ''
    i = 0
    start = 0           # where the line begins
    while i < len(s):
        n = ord(s[i])
        if (n < 32 or n > 126) and not (breaks and n == 10):
            what = 'one that the game\'s scripts cannot be given'
            if str(n) in BAD_CHARS:
                what = BAD_CHARS[str(n)]
            elif n < 32 or n == 127:
                what = 'a control character: take it out'
            elif n >= 192 and n <= 591 and n != 215 and n != 247:
                what = 'an accented letter: write the plain one'
            if i - start > 15:
                start = i - 15
            before = ''
            if i > start:
                before = ', after "' + s[start:i] + '",'
            return '. Character ' + str(i + 1) + before + ' is ' + what + ' (U+' + hex4(n) + ')'
        if n == 10:
            start = i + 1
        i += 1
    return ''


def bare_prefix(name):
    """The name is only the prefix of a game type, with no name after it."""
    i = 0
    while i < len(GAME_PREFIXES):
        if lower_ascii(name) == GAME_PREFIXES[i][0]:
            return True
        i += 1
    return False


def lower_ascii(s):
    """Lower case of ASCII letters only (no locale)."""
    out = ''
    i = 0
    while i < len(s):
        c = s[i]
        if 'A' <= c <= 'Z':
            c = chr(ord(c) + 32)
        out += c
        i += 1
    return out


def has_quote_or_backslash(s):
    return s.find('"') >= 0 or s.find('\\') >= 0


def name_chars_ok(s, extra):
    """Letters, digits, '_' and the characters in extra."""
    i = 0
    while i < len(s):
        c = s[i]
        ok = ('A' <= c <= 'Z') or ('a' <= c <= 'z') or ('0' <= c <= '9') or c == '_' or extra.find(c) >= 0
        if not ok:
            return False
        i += 1
    return True


def contains(lst, v):
    i = 0
    while i < len(lst):
        if lst[i] == v:
            return True
        i += 1
    return False


def contains_ci(lst, low):
    """contains(), the entries of lst taken in lower case. low is lower case already."""
    i = 0
    while i < len(lst):
        if lower_ascii(lst[i]) == low:
            return True
        i += 1
    return False


def sorted_keys(o):
    """The keys of an object in code-point order (JavaScript: Object.keys(o).sort(), the same for ASCII keys)."""
    keys = []
    for k in o:
        keys.append(k)
    keys.sort()
    return keys


def get(spec, key, default):
    if key in spec:
        return spec[key]
    return default


class Checker:
    """Collects refusals (errors) and warnings in the order the checks run."""
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.notes = []            # check_project() only: what is good to know, and stops nothing

    def err(self, key, text):
        self.errors.append(key + ': ' + text)

    def warn(self, key, text):
        self.warnings.append(key + ': ' + text)

    def note(self, key, text):
        self.notes.append(key + ': ' + text)


def check_enum(c, spec, key, choices, default, prefix=''):
    """A string from choices, exactly as written there. Returns the value, or None when refused. prefix: as in
    check_whole()."""
    if not (key in spec):
        return default
    v = spec[key]
    if not is_str(v):
        c.err(prefix + key, 'must be one of: ' + ', '.join(choices))
        return None
    if contains(choices, v):
        return v
    i = 0
    while i < len(choices):
        if plain(v) and lower_ascii(v) == lower_ascii(choices[i]):
            c.err(prefix + key, '"' + v + '" must be written "' + choices[i] + '" (the case matters)')
            return None
        i += 1
    if plain(v):
        c.err(prefix + key, '"' + v + '" is not one of: ' + ', '.join(choices))
    else:
        c.err(prefix + key, 'must be one of: ' + ', '.join(choices))
    return None


def check_bool(c, spec, key, default):
    if not (key in spec):
        return default
    v = spec[key]
    if not is_bool(v):
        c.err(key, 'must be true or false')
        return None
    return v


def check_whole(c, spec, key, default, lo, hi, why, prefix=''):
    """A whole number from lo to hi. why: the source of the range, said in the refusal. prefix: the key of the
    object that holds it ('pads.'), for the message."""
    if not (key in spec):
        return default
    v = spec[key]
    if not is_whole(v) or v < lo or v > hi:
        c.err(prefix + key, 'must be a whole number from ' + str(lo) + ' to ' + str(hi) + why)
        return None
    return int(v)


def check_text(c, spec, key, default, required, in_quotes):
    """Plain text (printable ASCII). in_quotes: it goes inside "..." in the script, so no " and no \\."""
    if not (key in spec):
        if required:
            c.err(key, 'is required')
        return default
    v = spec[key]
    if not is_str(v):
        c.err(key, 'must be text')
        return None
    if not plain(v):
        c.err(key, 'must be plain text: printable ASCII characters only, on one line' + bad_char(v, False))
        return None
    if in_quotes and has_quote_or_backslash(v):
        c.err(key, 'must not hold " or \\ (it is written inside "..." in the script)')
        return None
    return v


def check_keys(c, spec, allowed, where):
    keys = sorted_keys(spec)
    i = 0
    while i < len(keys):
        k = keys[i]
        if not contains(allowed, k):
            if plain(k):
                c.err(where + k, 'is not a key of this kind (see the manual for the keys)')
            else:
                c.err(where + '(a key)', 'is not plain text')
        i += 1


def check_teams(c, spec, key, default, least, why):
    """A list of team colours, each once, at least `least` of them."""
    if not (key in spec):
        return default
    v = spec[key]
    if not is_list(v):
        c.err(key, 'must be a list of team colours: red, blue, yellow, purple')
        return None
    out = []
    bad = False
    i = 0
    while i < len(v):
        t = v[i]
        if not is_str(t) or not contains(TEAMS, t):
            if is_str(t) and plain(t) and contains(TEAMS, lower_ascii(t)):
                c.err(key, '"' + t + '" must be written "' + lower_ascii(t) + '" (the case matters)')
            else:
                c.err(key, 'item ' + str(i + 1) + ' is not one of: red, blue, yellow, purple')
            bad = True
        elif contains(out, t):
            c.err(key, '"' + t + '" is named twice')
            bad = True
        else:
            out.append(t)
        i += 1
    if bad:
        return None
    if len(out) < least:
        if least == 1:
            c.err(key, 'needs at least 1 team' + why)
        else:
            c.err(key, 'needs at least ' + str(least) + ' teams' + why)
        return None
    return out


def check_items(c, spec, key, ids, form):
    """vehicles / weapons / components: {"all": true|false (|"default" for vehicles), "on": [ids], "off": [ids]}."""
    if not (key in spec):
        return {'all': True, 'on': [], 'off': []}
    v = spec[key]
    if not is_obj(v):
        c.err(key, 'must be an object with the keys all, on, off')
        return None
    check_keys(c, v, ITEM_KEYS, key + '.')
    out = {'all': True, 'on': [], 'off': []}
    ok = True
    if 'all' in v:
        a = v['all']
        if is_bool(a):
            out['all'] = a
        elif key == 'vehicles' and a == 'default':
            if form != 'set_allowed_items':
                c.err(key + '.all', '"default" (exec("defaultVehicles.cs")) is written only with "items_form": "set_allowed_items"')
                ok = False
            else:
                out['all'] = 'default'
        else:
            if key == 'vehicles':
                c.err(key + '.all', 'must be true, false or "default"')
            else:
                c.err(key + '.all', 'must be true or false')
            ok = False
    seen = []
    parts = ['on', 'off']
    p = 0
    while p < len(parts):
        part = parts[p]
        if part in v:
            lst = v[part]
            if not is_list(lst):
                c.err(key + '.' + part, 'must be a list of ids')
                ok = False
            else:
                i = 0
                while i < len(lst):
                    n = lst[i]
                    if not is_whole(n):
                        c.err(key + '.' + part, 'item ' + str(i + 1) + ' is not a whole number')
                        ok = False
                    elif not contains(ids, int(n)):
                        # the id itself is not repeated: JavaScript prints a large number differently (1e+21)
                        c.err(key + '.' + part, 'item ' + str(i + 1) + ' is not an id the stock data files define')
                        ok = False
                    elif contains(seen, int(n)):
                        c.err(key + '.' + part, 'item ' + str(i + 1) + ' names an id that is already named')
                        ok = False
                    else:
                        seen.append(int(n))
                        out[part].append(int(n))
                    i += 1
        p += 1
    if not ok:
        return None
    return out


def check_server(c, spec, facts, exe):
    hostname = check_text(c, spec, 'hostname', None, True, True)
    if hostname is not None:
        if campaign_blank(hostname):
            c.err('hostname', 'must not be empty or spaces only: it is the server\'s name in the server list')
        elif len(hostname) >= 22:
            c.err('hostname', 'must be less than 22 characters (the stock configs\' rule)')
    check_text(c, spec, 'password', '', False, True)
    # No upper limit is known: Dynamix's press kit, "no hard coded limit in the game"; community configs set 17,
    # 20 and 64. BIG keeps the number whole in the script.
    mp = check_whole(c, spec, 'max_players', 16, 1, BIG, '')
    if mp is not None and mp > 16:
        c.warn('max_players', 'more than 16: the stock configs say "16 is highest recommended" (Server_WAR.cs: '
               '"12 is highest recommended for this game")')
    check_whole(c, spec, 'frag_limit', 0, 0, BIG, ' (0 = no limit)')
    check_whole(c, spec, 'time_limit', 20, 0, 1440, ' minutes (0 or blank = 1440, a whole day; the game\'s '
                'own message: "a positive number less then or equal to 1440 ... or leave it blank")')
    for k in ['mass_limit', 'combat_value_limit', 'team_mass_limit', 'team_combat_value_limit']:
        check_whole(c, spec, k, 0, 0, BIG, ' (0 = no limit)')
    check_whole(c, spec, 'tech_level_limit', 0, 0, 128, ' (0 = no limit; the stock configs: "less then or equal to 128")')
    team_play = check_bool(c, spec, 'team_play', False)
    check_bool(c, spec, 'drop_in_progress', True)          # the defaults of build_server()
    check_bool(c, spec, 'allow_mixed_tech', True)
    check_bool(c, spec, 'factory_veh_only', False)
    private = check_bool(c, spec, 'private', False)
    if private is False and exe == '1004':
        c.warn('private', 'this server tells the public server lists that it is there, and looks for Dynamix\'s old list servers, '
               'which are gone. A stock 1.004 server stood still for about 30 seconds each time, 2 and 4 minutes after its start, and '
               'its players froze (seen in runs; by the program it goes on every 2 minutes; how long it takes depends on the machine). '
               'For friends or a test, write "private": true. For a public server, put list servers that exist into master.cs, and '
               'take the dead ones out')
    check_bool(c, spec, 'custom_maps_ok', False)
    check_log_file(c, spec)
    teams = None
    if 'teams' in spec:
        if team_play is False:
            c.err('teams', 'is written only with "team_play": true (a deathmatch server sets no teams)')
        else:
            teams = check_teams(c, spec, 'teams', None, 2, ' (the manual: at least two teams)')
    elif team_play is True:
        c.err('teams', 'is required with "team_play": true: a list of at least two of red, blue, yellow, purple')
    if 'team_damage' in spec:
        td = check_bool(c, spec, 'team_damage', None)
        if td is not None and exe == '1000':
            c.err('team_damage', '$server::TeamDamage exists from the 1.003 patch: retail 1.000 has no such variable')
    custom = get(spec, 'custom_maps_ok', False) is True
    missions = None
    if not ('missions' in spec):
        c.err('missions', 'is required: a list of at least one map name')
    elif not is_list(spec['missions']) or len(spec['missions']) == 0:
        c.err('missions', 'must be a list of at least one map name')
    else:
        missions = spec['missions']
        i = 0
        while i < len(missions):
            m = missions[i]
            label = 'missions item ' + str(i + 1)
            if not is_str(m) or len(m) == 0:
                c.err(label, 'must be a map name')
            elif not plain(m) or has_quote_or_backslash(m):
                c.err(label, 'must be plain text without " or \\' + bad_char(m, False))
            elif ends_with_ci(m, '.mis') or ends_with_ci(m, '.cs') or m.find('/') >= 0:
                # stock stdlib.cs loadMission(): $server::MissionFileName = %mission @ ".mis";
                c.err(label, 'must be the map\'s name alone, with no folder and no .mis or .cs (the game adds '
                      '".mis" and ".cs" to it)')
            elif no_file_name(m):
                c.err(label, 'has one of : * ? < > | in it. No file can have such a name')
            elif bare_prefix(m):
                c.err(label, '"' + m + '" is only the beginning of a map\'s name: write the whole name, such as ' + m + 'My_Map')
            else:
                stock = find_stock_map(facts, m)
                if stock is None:
                    if custom:
                        c.warn(label, '"' + m + '" is not a stock map: ' + m + '.mis and ' + m + '.cs must be in the '
                               'server\'s multiplayer folder, or the cycle stops at this stage with no mission')
                        check_custom_teams(c, label, m, team_play, teams)
                    else:
                        c.err(label, '"' + m + '" is not a stock map; a stage naming a map that does not exist stops '
                              'the cycle and leaves the server with no mission. For a map of your own, set '
                              '"custom_maps_ok": true')
                elif facts['stock_maps'][stock]['team_play'] and team_play is False:
                    c.err(label, '"' + m + '" is a team map (its script sets $server::TeamPlay true): on a dedicated '
                          'server the config\'s $server::TeamPlay stands, so set "team_play": true')
                elif facts['stock_maps'][stock]['team_play'] and team_play is True and teams is not None:
                    # each stock team map allows fixed colours, and every stock config that runs it allows
                    # the same (Server_CTF.cs: Blue and Purple; Server_WAR.cs: Red and Yellow)
                    allow = facts['stock_maps'][stock]['allow_teams']
                    names = []
                    shared = 0
                    j = 0
                    while j < len(TEAMS):
                        t = TEAMS[j]
                        if (t in allow) and allow[t] is True:
                            names.append(t)
                            if contains(teams, t):
                                shared += 1
                        j += 1
                    if shared < 2:
                        c.warn(label, stock + '.cs allows only the teams ' + ', '.join(names) + ' (as the stock '
                               'configs that run it do): "teams" names fewer than two of them')
            i += 1
    if 'start_stage' in spec:
        n = len(missions) if missions is not None else 1
        check_whole(c, spec, 'start_stage', 0, 0, n - 1, ' (a stage of "missions", counted from 0)')
    form = check_enum(c, spec, 'items_form', ['top_level', 'set_allowed_items'], 'top_level')
    if form == 'set_allowed_items' and exe == '1000':
        c.warn('items_form', 'retail 1.000\'s loadMission() never calls setAllowedItems() (stock 1.004\'s does, in '
               'stdlib.cs), so on 1.000 the allow lines inside it do not run: write "top_level" for a 1.000 server')
    veh = check_items(c, spec, 'vehicles', facts['data']['vehicle'], form)
    check_items(c, spec, 'weapons', facts['data']['weapon'], form)
    check_items(c, spec, 'components', facts['data']['component'], form)
    if veh is not None and veh['all'] is False and exe == '1000':
        c.warn('vehicles.all', 'on retail 1.000 allowVehicle(all, FALSE) leaves the cheat vehicles allowed; '
               'the 1.003 patch made it act on every vehicle (the 1.003 readme)')
    if veh is not None and veh['all'] == 'default' and exe == '1000':
        c.warn('vehicles.all', 'retail 1.000 ships no defaultVehicles.cs (the 1.004 patch adds it); a copy that opens with '
               'allowVehicle(all, false), as 1.004\'s does, leaves the cheat vehicles allowed on 1.000; the 1.003 patch made '
               'it act on every vehicle (the 1.003 readme)')
    parts = [['vehicles', 'player can take a vehicle'], ['weapons', 'weapon is allowed'], ['components', 'component is allowed']]
    i = 0
    while i < len(parts):
        k = parts[i][0]
        v = get(spec, k, None)
        if is_obj(v) and is_list(get(v, 'on', [])):
            if get(v, 'all', True) is False and len(get(v, 'on', [])) == 0:
                c.warn(k, '"all" is false and "on" names nothing: no ' + parts[i][1] + ', unless the script of a map allows '
                       'some. Name in "on" what you want to allow')
            if get(v, 'all', True) is True and len(get(v, 'on', [])) > 0:
                c.warn(k + '.on', 'changes nothing, as everything is allowed already. To allow only what "on" names, write '
                       '"all": false')
        i += 1


def check_log_file(c, spec):
    """log_file: a file name alone, as the "log.txt" of stock autoexec.cs. "" is the game's own way to say: no log."""
    v = check_text(c, spec, 'log_file', '', False, True)
    if v is None or len(v) == 0:
        return
    low = lower_ascii(v)
    dot = low.find('.')
    if len(v) > LOG_FILE_MAX or not name_chars_ok(v, '.-') or dot < 1 or not (ends_with_ci(v, '.txt') or ends_with_ci(v, '.log')):
        c.err('log_file', 'must be the name of a file, with no folder, that ends with .txt or .log, such as my_server_log.txt: letters, '
              'digits and _ - . only, ' + str(LOG_FILE_MAX) + ' characters at most (this tool\'s own limit)')
    elif contains(CAMPAIGN_DEVICES, low[0:dot]):
        c.err('log_file', '"' + v + '": Windows keeps the name before the dot for a device. No file can have it')
    elif low == 'console.log' or low == 'readme.txt':
        c.err('log_file', '"' + v + '" is a file of the game\'s own. Give the log a name that no file in the game\'s folder has yet')


def check_custom_teams(c, label, m, team_play, teams):
    """A map that is not stock, by its name: a CTF_ or TDM_ map is a team map. The .mis itself is not read here."""
    ctf = lower_ascii(m).find('ctf_') == 0
    if not ctf and lower_ascii(m).find('tdm_') != 0:
        return
    if team_play is False:
        c.warn(label, '"' + m + '" is a team map by its name, but this server is without team play: every player is then on red, '
               'and everybody is everybody\'s enemy. Set "team_play": true and name the teams of the map in "teams"')
    elif ctf and team_play is True and teams is not None and not (len(teams) == 2 and contains(teams, 'blue') and
                                                                  contains(teams, 'purple')):
        # all six stock CTF_ maps; CTFstdLib.cs lets a team bring a flag home at its own base only
        c.warn(label, 'most capture the flag maps are for blue and purple, as all six stock ones. "teams" must name the teams that '
               'have a base on "' + m + '": a team without one cannot bring a flag home')


def no_file_name(s):
    """True when the text holds a character that no Windows file name can have (/, \\ and " have refusals of their own)."""
    bad = ':*?<>|'
    i = 0
    while i < len(s):
        if bad.find(s[i]) >= 0:
            return True
        i += 1
    return False


def ends_with_ci(s, tail):
    """s ends with tail, without case (ASCII)."""
    if len(s) < len(tail):
        return False
    return lower_ascii(s[len(s) - len(tail):]) == lower_ascii(tail)


def find_stock_map(facts, name):
    """The stock map's name as the facts hold it, matched without case (a file name; stock Server_DM_ALL.cs
    writes "DM_Terran_conquest" for DM_Terran_Conquest), or None."""
    want = lower_ascii(name)
    keys = sorted_keys(facts['stock_maps'])
    i = 0
    while i < len(keys):
        if lower_ascii(keys[i]) == want:
            return keys[i]
        i += 1
    return None


def music_unknown(c, key, i, t, facts):
    """A cdAudioCycle() track that the stock 1.004 cdAudioTracks.cs does not register. Not plain text (or empty, or
    holding " or \\, which would break the quoted name): refused. Otherwise warned, not refused: community maps name
    tracks that only a community cdAudioTracks.cs registers (OV_Anvil.cs: "SS2", which the cdAudioTracks.cs of the
    community release nightfall_v1.1 registers; stock 1.004's has it only commented out)."""
    blank = True
    if is_str(t) and plain(t):
        j = 0
        while j < len(t):
            if t[j] != ' ':
                blank = False
            j += 1
    if not is_str(t) or not plain(t) or blank or has_quote_or_backslash(t):
        c.err(key, 'item ' + str(i + 1) + ' must be a track name: plain text, not empty, without " or \\' + bad_char(t, False))
        return
    c.warn(key, 'item ' + str(i + 1) + ', "' + t + '", is not a track name of the stock 1.004 cdAudioTracks.cs (' +
           ', '.join(facts['cd_tracks']) + '): it plays only on a server whose cdAudioTracks.cs registers it (the '
           'community release nightfall_v1.1\'s registers "SS2", "SS5", "Impact", "Teaser" and "March")')


def warn_silent(c, key, planet, facts, weather_key, heard):
    """missionStdLib.cs has a function for each planet, but some of them play nothing: five are empty, and titanSounds()
    has its only sound commented out. What to use instead is the checker's own text (its note "planet-sounds"), from facts.json,
    and after it how this kind's spec says that. weather_key: the kind's key for the sound of the weather, '' for none.
    heard: the script starts another sound, so nothing has to be suggested."""
    if facts['planet_sounds'][planet] is not False:
        return
    text = '"' + planet + '" is silent: ' + planet + 'Sounds() of the stock missionStdLib.cs plays no sound. It does no harm'
    if not heard:
        sound = facts['silent_planets'][planet][0]
        text += '. ' + facts['silent_planets'][planet][1] + '. '
        if key == 'sounds':                                        # nasherc_map: the planet's and the weather's in one list
            if sound in facts['planet_sounds']:
                text += 'Here that is "' + sound + '" in its place'
            else:
                text += 'Here that is "' + sound + '" beside it in "sounds"'
        elif sound in facts['planet_sounds']:
            text += 'Here that is "planet_sound": "' + sound + '"'
        elif weather_key == 'weather_sounds':
            text += 'Here that is "weather_sounds": ["' + sound + '"] beside it'
        elif weather_key != '':
            text += 'Here that is "' + weather_key + '": "' + sound + '" beside it'
        else:
            text += 'This kind has no key for it: write that line into the finished script, below ' + planet + 'Sounds();'
    c.warn(key, text)


def check_planet_sound(c, spec, facts, weather_key, heard):
    planet = check_enum(c, spec, 'planet_sound', sorted_keys(facts['planet_sounds']), None)
    if planet is not None:
        warn_silent(c, 'planet_sound', planet, facts, weather_key, heard)


def respawn_same_path(v):
    """A path of the .mis as it is compared: lower case, / for \\ (getObjectId() takes both)."""
    low = lower_ascii(v)
    out = ''
    i = 0
    while i < len(low):
        if low[i] == '\\':
            out += '/'
        else:
            out += low[i]
        i += 1
    return out


def respawn_path(c, g, key, at):
    """place or orders of a group: a path of the .mis; left out or "" (respawnLib.cs's own way to say "none"): ''."""
    if not (key in g):
        return ''
    if is_str(g[key]) and len(g[key]) == 0:
        return ''
    return mission_check_path(c, at + '.' + key, g[key])


def respawn_check_squad(c, g, at, facts, gt, dm_too):
    """squad of a group: true for the library's own formation, or the name of one. dm_too: a host may start the map as a deathmatch."""
    if not ('squad' in g):
        return
    v = g['squad']
    if not is_bool(v):
        if not is_str(v) or mission_class_fault(v) is not None:
            c.err(at + '.squad', 'must be true, or the name of a formation: letters, digits and _ only, such as SingleFile')
            return
        names = sorted_keys(facts['formations'])
        found = ''
        i = 0
        while i < len(names):
            if lower_ascii(names[i]) == lower_ascii(v):
                found = names[i]
            i += 1
        if found != '' and found != v:
            c.err(at + '.squad', '"' + v + '" must be written "' + found + '", as the game\'s datFormation.cs has it')
            return
        most = facts['own_libraries'][RESPAWN_LIB]['squad_most']
        if found == '':
            c.warn(at + '.squad', 'the game has no formation "' + v + '" (datFormation.cs). You must make it yourself: write a line with '
                   'newFormation() into the script, above the line with rwn_squad()')
        elif facts['formations'][v] < most:
            c.warn(at + '.squad', 'the formation "' + v + '" has ' + num_text(facts['formations'][v]) + ' places, the one of the leader among '
                   'them: put no more vehicles into this group')
    if v is not False and gt == 'dm':
        c.warn(at + '.squad', 'in a deathmatch every vehicle is everybody\'s enemy: the members of this squad will shoot at each other')
    elif v is not False and dm_too:
        c.warn(at + '.squad', 'when a host starts this map as a deathmatch (allow_deathmatch), the members of this squad will shoot at each other')


def respawn_has_squad(g):
    return 'squad' in g and g['squad'] is not False


def check_respawns(c, spec, facts, gt):
    """ai_respawns and player_pods of a map_script."""
    if 'player_pods' in spec:
        pp = spec['player_pods']
        if is_str(pp) and pp == 'inside':
            c.err('player_pods', '"inside" is not offered: a player\'s vehicle carried down in a pod "has a tendency to crash the '
                  'game" (Com. Sentinal\'s tutorial), and nobody has tried it with respawnLib.cs. Write "meteor"')
        else:
            check_enum(c, spec, 'player_pods', ['meteor'], None)
    if not ('ai_respawns' in spec):
        return
    lib = facts['own_libraries'][RESPAWN_LIB]
    r = spec['ai_respawns']
    if not is_obj(r):
        c.err('ai_respawns', 'must be an object with "groups" and, if you like, the settings ' +
              'wait, pod_height, pod_sound, ' + ', '.join(RESPAWN_SHIP_KEYS))
        return
    check_keys(c, r, RESPAWN_KEYS, 'ai_respawns.')
    ways = []
    if not ('groups' in r):
        c.err('ai_respawns.groups', 'is required: a list with one item for each group of computer vehicles that comes back')
    elif not is_list(r['groups']) or len(r['groups']) < 1:
        c.err('ai_respawns.groups', 'must be a list with one item for each group of computer vehicles that comes back')
    else:
        groups = r['groups']
        seen = []
        places = []
        i = 0
        while i < len(groups):
            g = groups[i]
            at = 'ai_respawns.groups item ' + str(i + 1)
            if not is_obj(g):
                c.err(at, 'must be an object with the keys ' + ', '.join(RESPAWN_GROUP_KEYS))
                i += 1
                continue
            check_keys(c, g, RESPAWN_GROUP_KEYS, at + '.')
            if not ('group' in g):
                c.err(at + '.group', 'is required: the path of the vehicles\' group in the .mis, such as MissionGroup/AI/red')
            else:
                v = mission_check_path(c, at + '.group', g['group'])
                if v is not None:
                    if contains(seen, respawn_same_path(v)):
                        c.err(at + '.group', '"' + v + '" is the group of an earlier item: a vehicle comes back in one way only')
                    seen.append(respawn_same_path(v))
            way = None
            if not ('way' in g):
                c.err(at + '.way', 'is required: normal, pod or ship')
            else:
                way = check_enum(c, g, 'way', RESPAWN_WAYS, None, at + '.')
            redrop = is_str(get(g, 'place', None)) and lower_ascii(g['place']) == RESPAWN_REDROP
            place = None
            if redrop and g['place'] != RESPAWN_REDROP:
                c.err(at + '.place', '"' + g['place'] + '" must be written "' + RESPAWN_REDROP + '" (the case matters)')
            elif redrop and way == 'ship':
                c.err(at + '.place', '"' + RESPAWN_REDROP + '" is not for a ship: it needs a landing place of its own. Give the path of a marker '
                      'with open ground for 100 m round it')
            elif not redrop:
                place = respawn_path(c, g, 'place', at)
            orders = respawn_path(c, g, 'orders', at)
            respawn_check_squad(c, g, at, facts, gt, get(spec, 'allow_deathmatch', False) is True)
            if place is not None and place != '':
                places.append([at + '.place', place])
            if orders is not None and orders != '':
                places.append([at + '.orders', orders])
            if way == 'ship' and gt == 'dm':
                c.err(at + '.way', '"ship" is for team play (tdm and ctf): in a deathmatch every vehicle is everybody\'s enemy, so '
                      'the vehicles a ship brings would shoot at it. Write "pod"')
                way = None
            if way == 'ship' and place == '':
                c.warn(at + '.place', 'a ship needs a landing place: give the path of a marker with open ground for 100 m round it. '
                       'Without one it comes down where the first vehicle destroyed had stood')
            if way is not None:
                ways.append(way)
            i += 1
        i = 0
        while i < len(places):
            p = respawn_same_path(places[i][1])
            if contains(seen, p):
                # rwn_addPlaces() would take the vehicles themselves for places, and they are deleted when they come back
                c.err(places[i][0], '"' + places[i][1] + '" is a group of vehicles in this list: give a marker, another '
                      'object that stays, or a group of markers')
            else:
                # inside such a group a marker may stand (rwn_add() passes over it), or one of the vehicles, whose copy has no
                # name any more: only the .mis knows, so this is said, not refused
                inside = False
                j = 0
                while j < len(seen):
                    if p.find(seen[j] + '/') == 0:
                        inside = True
                    j += 1
                if inside:
                    c.warn(places[i][0], '"' + places[i][1] + '" stands in a group of vehicles that come back. That is good for a '
                           'marker. It must not be one of the vehicles: what comes back is a copy without a name, so after its first '
                           'death nothing has this path any more')
            i += 1
    check_whole(c, r, 'wait', None, 1, BIG, ' (seconds)', 'ai_respawns.')
    check_whole(c, r, 'pod_height', None, RESPAWN_HEIGHT_MIN, RESPAWN_HEIGHT_MAX, ' (metres; the limits are this tool\'s own)',
                'ai_respawns.')
    if 'pod_sound' in r and not is_bool(r['pod_sound']):
        c.err('ai_respawns.pod_sound', 'must be true or false')
    check_whole(c, r, 'ship_load', None, 1, lib['ship_load_max'], ' (respawnLib.cs lands no more from one ship)', 'ai_respawns.')
    check_whole(c, r, 'ship_longest', None, 0, BIG, ' (seconds; 0: a ship waits until it is full)', 'ai_respawns.')
    check_whole(c, r, 'ship_hover', None, 1, BIG, ' (seconds)', 'ai_respawns.')
    check_enum(c, r, 'ship_lost', RESPAWN_LOST, None, 'ai_respawns.')
    if 'ship_jumper' in r and not is_bool(r['ship_jumper']):
        c.err('ai_respawns.ship_jumper', 'must be true or false')
    ids = []
    i = 0
    while i < len(lib['ships']):
        ids.append(str(lib['ships'][i]))
        i += 1
    ships = ['human_ship', 'cybrid_ship']
    i = 0
    while i < len(ships):
        if ships[i] in r:
            v = r[ships[i]]
            if not is_whole(v) or not contains(lib['ships'], v):
                c.err('ai_respawns.' + ships[i], 'must be the number of a dropship that carries vehicles in the campaign: ' +
                      ', '.join(ids) + ' (respawnLib.cs takes no other: it would use its standard ship)')
        i += 1
    if len(ways) == 0:
        return
    ship = contains(ways, 'ship')
    # a tdm that may be started as a deathmatch: rwn_add() takes pods there
    pods = contains(ways, 'pod') or (ship and get(spec, 'allow_deathmatch', False) is True)
    # one vehicle to a ship: no group is too small for that
    load = get(r, 'ship_load', lib['settings']['$rwn_shipLoad'])
    if ship and not (is_whole(load) and load == 1):
        c.warn('ai_respawns.groups', 'a group that comes back by ship should have as many vehicles as a ship carries, or more '
               '(ship_load; ' + num_text(lib['settings']['$rwn_shipLoad']) + ' when you leave it out). A smaller group comes back only when '
               'all of it is destroyed, or after the time ship_longest')
    if ship and get(spec, 'allow_deathmatch', False) is True:
        c.warn('allow_deathmatch', 'when a host starts this map as a deathmatch, respawnLib.cs uses pods in place of the ships')
    i = 0
    while i < len(RESPAWN_VARS):
        k = RESPAWN_VARS[i][0]
        if k in r:
            if contains(RESPAWN_SHIP_KEYS, k) and not ship:
                c.warn('ai_respawns.' + k, 'changes nothing: no group of this map comes back by ship')
            if contains(RESPAWN_POD_KEYS, k) and not pods:
                c.warn('ai_respawns.' + k, 'changes nothing: no group of this map comes back by pod')
            if k == 'wait' and not pods and not contains(ways, 'normal'):
                c.warn('ai_respawns.wait', 'changes nothing: it is for "normal" and "pod". When a ship sets out is decided by '
                       'ship_load and ship_longest')
        i += 1


def check_map_prefix(c, name, gt):
    """The prefix names the game type: the stock maps' and most community maps' convention. Some community maps go without one
    (Night_Time.cs, a deathmatch), so another name is said, not refused."""
    low = lower_ascii(name)
    own = MAP_PREFIXES[gt]
    i = 0
    while i < len(own):
        if low.find(lower_ascii(own[i])) == 0:
            return
        i += 1
    other = ''
    i = 0
    while i < len(GAME_PREFIXES):
        if low.find(GAME_PREFIXES[i][0]) == 0:
            other = ' By this name they will expect ' + GAME_PREFIXES[i][1] + '.'
        i += 1
    c.warn('mission_name', '"' + name + '" does not start with ' + ' or '.join(own) + '. You may keep it: some community maps go '
           'without. The beginning of the name tells players and server owners what is played there: DM_ deathmatch, TDM_ team '
           'deathmatch, CTF_ capture the flag.' + other + ' If you change the name, change that of the .mis too')


def check_map_orders(c, spec):
    """orders of a map_script: who goes where at the start."""
    if not ('orders' in spec):
        return
    lst = spec['orders']
    if not is_list(lst) or len(lst) < 1:
        c.err('orders', 'must be a list of at least one object with the keys who and to')
        return
    squads = []                    # the groups that respawnLib.cs leads itself
    r = get(spec, 'ai_respawns', None)
    groups = get(r, 'groups', None) if is_obj(r) else None
    i = 0
    while is_list(groups) and i < len(groups):
        if is_obj(groups[i]) and is_str(get(groups[i], 'group', None)) and respawn_has_squad(groups[i]):
            squads.append(respawn_same_path(groups[i]['group']))
        i += 1
    seen = []
    i = 0
    while i < len(lst):
        o = lst[i]
        at = 'orders item ' + str(i + 1)
        if not is_obj(o):
            c.err(at, 'must be an object with the keys who and to')
            i += 1
            continue
        check_keys(c, o, MAP_ORDER_KEYS, at + '.')
        if not ('who' in o):
            c.err(at + '.who', 'is required: the path of a computer vehicle, or of a group of them, in the .mis')
        else:
            v = mission_check_path(c, at + '.who', o['who'])
            if v is not None:
                low = respawn_same_path(v)
                if contains(seen, low):
                    c.err(at + '.who', '"' + v + '" has an order already: only the later one would count')
                seen.append(low)
                j = 0
                while j < len(squads):
                    if low == squads[j] or low.find(squads[j] + '/') == 0:
                        c.err(at + '.who', '"' + v + '" is a squad of ai_respawns, or stands in one, and respawnLib.cs gives a squad all its orders. '
                              'Write where it goes into the key orders of that group')
                    elif squads[j].find(low + '/') == 0:
                        # parseOrder() goes through a group and the groups inside it (read in 1.004's program)
                        c.err(at + '.who', '"' + v + '" holds a squad of ai_respawns, and an order for a group goes to the groups inside it too. '
                              'respawnLib.cs gives a squad all its orders: name the other vehicles or groups one by one')
                    j += 1
        if not ('to' in o):
            c.err(at + '.to', 'is required: the path of what they guard, or of a group of markers they patrol, in the .mis')
        else:
            mission_check_path(c, at + '.to', o['to'])
        i += 1


def check_map_triggers(c, spec, facts):
    """triggers of a map_script: what is said when a vehicle enters one."""
    if not ('triggers' in spec):
        return
    lst = spec['triggers']
    if not is_list(lst) or len(lst) < 1:
        c.err('triggers', 'must be a list of at least one object with the keys class and say')
        return
    seen = []
    i = 0
    while i < len(lst):
        o = lst[i]
        at = 'triggers item ' + str(i + 1)
        if not is_obj(o):
            c.err(at, 'must be an object with the keys class and say')
            i += 1
            continue
        check_keys(c, o, MAP_TRIGGER_KEYS, at + '.')
        if not ('class' in o):
            c.err(at + '.class', 'is required: the Script Class of the trigger in the .mis')
        else:
            v = o['class']
            f = mission_class_fault(v)
            if f is not None:
                c.err(at + '.class', f)
            elif contains(facts['library_triggers'], lower_ascii(v)):
                c.err(at + '.class', '"' + v + '" is the Script Class of a pad or a flag of the game, and this function would take the place of the '
                      'one the game has for it. Give your trigger a class of its own')
            else:
                if contains(seen, lower_ascii(v)):
                    c.err(at + '.class', '"' + v + '" is the class of an earlier item: only the later function would count')
                seen.append(lower_ascii(v))
        if not ('say' in o):
            c.err(at + '.say', 'is required: what everybody reads when a vehicle enters')
        elif not is_str(o['say']) or not plain(o['say']) or has_quote_or_backslash(o['say']) or campaign_blank(o['say']):
            c.err(at + '.say', 'must be plain text on one line, not empty and without " and \\' + bad_char(o['say'], False))
        i += 1


def check_map(c, spec, facts, exe):
    gt = None
    if not ('game_type' in spec):
        c.err('game_type', 'is required: dm, tdm or ctf')
    else:
        gt = check_enum(c, spec, 'game_type', ['dm', 'tdm', 'ctf'], None)
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        low = lower_ascii(name)
        if len(name) == 0:
            c.err('mission_name', 'must not be empty')
        elif not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif bare_prefix(name):
            c.err('mission_name', 'needs a name after ' + name + ', such as ' + name + 'My_Map')
        elif find_stock_map(facts, name) is not None:
            c.err('mission_name', '"' + name + '" is a stock map: a loose ' + name + '.cs would replace the stock '
                  'map\'s script. Give the new map a name of its own')
        elif contains(CAMPAIGN_DEVICES, low):
            c.err('mission_name', '"' + name + '" is a name Windows keeps for a device: no file can have it')
        elif (contains(facts['stock_scripts'], low) or contains_ci(sorted_keys(facts['libraries']), low + '.cs') or
              contains_ci(sorted_keys(facts['own_libraries']), low + '.cs')):
            c.err('mission_name', '"' + name + '" is the name of a script that the game or its maps load: the map\'s script would '
                  'take its place. Give the map a name of its own')
        elif gt is not None:
            check_map_prefix(c, name, gt)
    least = 1
    why = ''
    if gt == 'tdm':
        least = 2
        why = ' (DM_Template.cs: "All TDM\'s must include at least 2 teams")'
    if gt == 'ctf':
        least = 2
        why = ' (CTF_Template.cs: "All CTF\'s must include 2 or more teams")'
    allowed = check_teams(c, spec, 'teams', TEAMS, least, why)
    # every game type: the stock CTF maps, WAR_Martian_Standoff.cs, Starsiege_Football.cs and the deathmatch map
    # DM_City_on_the_Edge.cs set $server::disableTeam...
    dis = check_teams(c, spec, 'disable_teams', None, 0, '')
    if allowed is not None and dis is not None:
        # CTF_Template.cs's own lines (all four of each true, for the mapper to edit): in the Create Game screen
        # disableTeam... wins and the team is written false at Start; a dedicated server never reads disableTeam...
        # [E, retail 1.000 and 1.004]. A stock form, so warned, not refused
        both = []
        i = 0
        while i < len(TEAMS):
            if contains(allowed, TEAMS[i]) and contains(dis, TEAMS[i]):
                both.append(TEAMS[i])
            i += 1
        if len(both) > 0:
            c.warn('disable_teams', 'also in teams: ' + ', '.join(both) + '. The Create Game screen does not let a '
                   'host pick a team named in both; a dedicated server reads only $server::AllowTeam... and allows it')
    # The modes the Create Game menu offers for the map ($server::TeamPlay is the mode itself; see build_map()):
    # allow_deathmatch for a team deathmatch, allow_team_play for a deathmatch; capture the flag keeps
    # CTF_Template.cs's fixed lines
    if 'allow_deathmatch' in spec:
        if gt is not None and gt != 'tdm':
            c.err('allow_deathmatch', 'is written only for "game_type": "tdm" (a deathmatch map allows deathmatch, '
                  'as DM_Template.cs; a capture the flag map keeps CTF_Template.cs\'s false)')
        else:
            check_bool(c, spec, 'allow_deathmatch', None)
    if 'allow_team_play' in spec:
        if gt is not None and gt != 'dm':
            c.err('allow_team_play', 'is written only for "game_type": "dm" (a team map allows team play, as '
                  'DM_Template.cs and CTF_Template.cs)')
        else:
            check_bool(c, spec, 'allow_team_play', None)
    if 'music' in spec:
        m = spec['music']
        if not is_list(m) or len(m) < 1:
            # cdAudioCycle takes one track or more: Dynamix's scripts name 1 to 4, the community's 1 to 7
            c.err('music', 'must be a list of at least one track name')
        else:
            # a name is matched whatever its case: stock 1.004's cdAudioTracks.cs registers "CloudBurst" and "SS4"; ten stock
            # maps write "Cloudburst" (five of them cdAudioCycle("Gnash", "Cloudburst", "Cyberntx"); DM_*.cs, CTF_*.cs), and eight
            # stock campaign missions write ss4 as a bare word (HA1.cs: cdAudioCycle(Newtech, ss4, Gnash))
            i = 0
            while i < len(m):
                t = m[i]
                found = False
                if is_str(t) and plain(t):
                    j = 0
                    while j < len(facts['cd_tracks']):
                        if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                            found = True
                        j += 1
                if not found:
                    music_unknown(c, 'music', i, t, facts)
                i += 1
    if 'mission_log' in spec:
        ml = check_bool(c, spec, 'mission_log', None)
        if ml is True and not ('music' in spec):
            c.err('mission_log', 'is written only with "music": without music the map writes no onMissionLoad(), and '
                  'missionStdLib.cs\'s own, which writes the log, stays in effect')
    # missionStdLib.cs marks each weather sound "for" a planet (windSounds() "for Mars"), but stock
    # CTF_Winter_Wasteland.cs pairs windSounds() with iceSounds(): any pair is a stock form, so none is refused
    check_planet_sound(c, spec, facts, 'weather_sound', 'weather_sound' in spec)
    check_enum(c, spec, 'weather_sound', sorted_keys(facts['weather_sounds']), None)
    if 'pads' in spec:
        p = spec['pads']
        if gt == 'ctf':
            c.err('pads', 'is written only for dm and tdm (no stock CTF map sets these values)')
        elif not is_obj(p):
            c.err('pads', 'must be an object with the keys ' + ', '.join(PAD_KEYS))
        else:
            check_keys(c, p, PAD_KEYS, 'pads.')
            i = 0
            while i < len(PAD_KEYS):
                k = PAD_KEYS[i]
                if not (k in p):
                    c.err('pads.' + k, 'is required (this tool writes the four values together, as stock '
                          'DM_Cold_Titan_Night.cs and three other stock maps do)')
                else:
                    check_whole(c, p, k, None, 0, BIG, '', 'pads.')
                i += 1
    if 'ctf' in spec:
        o = spec['ctf']
        if gt is not None and gt != 'ctf':
            c.err('ctf', 'is written only for "game_type": "ctf"')
        elif not is_obj(o):
            c.err('ctf', 'must be an object with the keys ' + ', '.join(CTF_KEYS))
        else:
            check_keys(c, o, CTF_KEYS, 'ctf.')
            i = 0
            while i < len(CTF_KEYS):
                k = CTF_KEYS[i]
                check_whole(c, o, k, None, CTF_MIN[k], BIG, '', 'ctf.')
                i += 1
    # the middle of the map view: both or none, as swarm_map
    if ('hud_map_offset_x' in spec) or ('hud_map_offset_y' in spec):
        check_whole(c, spec, 'hud_map_offset_x', None, -BIG, BIG, ' (whole metres: round a fraction)')
        check_whole(c, spec, 'hud_map_offset_y', None, -BIG, BIG, ' (whole metres: round a fraction)')
    if ('hud_map_offset_x' in spec) and not ('hud_map_offset_y' in spec):
        c.err('hud_map_offset_y', 'is required with hud_map_offset_x (the maps set both)')
    if ('hud_map_offset_y' in spec) and not ('hud_map_offset_x' in spec):
        c.err('hud_map_offset_x', 'is required with hud_map_offset_y (the maps set both)')
    check_respawns(c, spec, facts, gt)
    check_map_orders(c, spec)
    check_map_triggers(c, spec, facts)


def check(spec, facts):
    """The spec's refusals and warnings: {"errors": [...], "warnings": [...]}. Pure."""
    c = Checker()
    if not is_obj(spec):
        c.err('spec', 'must be a JSON object')
        return {'errors': c.errors, 'warnings': c.warnings}
    kind = None
    if not ('kind' in spec):
        c.err('kind', 'is required: ' + ', '.join(KINDS))
    else:
        kind = check_enum(c, spec, 'kind', KINDS, None)
    if kind is None:
        return {'errors': c.errors, 'warnings': c.warnings}
    allowed = []
    for k in COMMON_KEYS:
        allowed.append(k)
    for k in KIND_KEYS[kind]:
        allowed.append(k)
    check_keys(c, spec, allowed, '')
    check_text(c, spec, 'author', None, True, False)
    if 'author' in spec and is_str(spec['author']) and len(spec['author']) == 0:
        c.err('author', 'must not be empty')
    exe = check_enum(c, spec, 'exe', ['1000', '1004'], '1004')
    check_enum(c, spec, 'line_end', ['lf', 'crlf'], 'lf')
    KIND_CHECK[kind](c, spec, facts, exe)
    return {'errors': c.errors, 'warnings': c.warnings}


class GenError(Exception):
    """A refused spec: .errors holds the messages."""
    def __init__(self, errors):
        Exception.__init__(self, '\n'.join(errors))
        self.errors = errors


def tf_upper(b):
    return 'TRUE' if b else 'FALSE'      # stock Server_*.cs write TRUE / FALSE


def tf_lower(b):
    return 'true' if b else 'false'      # Dynamix's DM_Template.cs / CTF_Template.cs write true / false


def head(spec, lines):
    # The head: an // Author: line (catalogues read the maker from a file's first bytes), the tool, untested, the terms
    lines.append('// Author: ' + spec['author'])
    lines.append('// Made with cs_gen.py ' + VERSION + ' (Starsiege scripting tools)')
    lines.append('// Untested until loaded in the game.')
    lines.append('// ' + TERMS)


def item_lines(out, indent, cmd, items, names):
    """allowVehicle / allowWeapon / allowComponent lines: the keyword `all` first, then one line per id with the
    name from the stock configs' comments (stock Server_TDM.cs: allowWeapon( all, FALSE ); then
    allowWeapon( 101, TRUE ); //Laser; Server_CTF.cs: allowVehicle( 29, FALSE ); //Prometheus)."""
    if items['all'] == 'default':
        out.append(indent + 'exec("defaultVehicles.cs");')       # stock 1.004 Server_DM_ALL.cs, Server_CTF_ALL.cs, Server_TDM_ALL.cs, Server_Football.cs; community setAllowedItems() (40 configs, e.g. server_ctf_all.cs of the SSP server templates)
    else:
        out.append(indent + cmd + '(all, ' + tf_upper(items['all']) + ');')   # retail 1.000's Server_DM_ALL.cs (top level); stock 1.004's Server_*.cs inside setAllowedItems() (Server_DM_ALL.cs: allowComponent(all, TRUE); Server_TDM.cs: allowVehicle( all, false);)
    parts = [['on', True], ['off', False]]
    p = 0
    while p < len(parts):
        lst = items[parts[p][0]]
        i = 0
        while i < len(lst):
            n = num_text(lst[i])
            line = indent + cmd + '(' + n + ', ' + tf_upper(parts[p][1]) + ');'
            if n in names:
                line = line + ' //' + names[n]
            out.append(line)
            i += 1
        p += 1


def norm_items(spec, key):
    v = get(spec, key, {})
    out = {'all': get(v, 'all', True), 'on': [], 'off': []}
    for part in ['on', 'off']:
        lst = get(v, part, [])
        i = 0
        while i < len(lst):
            out[part].append(int(lst[i]))
            i += 1
    return out


def build_server(spec, facts, out):
    team_play = get(spec, 'team_play', False)
    out.append('//')
    out.append('// Dedicated server config. Start the server with:  Starsiege.exe -s <the name of this file>')
    out.append('// Use notepad, not a word processor. File must be saved as text only.')   # stock Server_DM_ALL.cs
    log = get(spec, 'log_file', '')
    if log != '':
        out.append('//')
        out.append('// This server keeps a log: the file ' + log + ' in the game\'s main folder, beside Starsiege.exe.')
        out.append('// THE LOG HOLDS THE NAMES AND NETWORK ADDRESSES (IP) OF THE PLAYERS. Do not pass it on or put it on the web as it is.')
        out.append('// It gets the kills, the final scores of each map and, on DM_ and TDM_ maps, the players who join. The script of a')
        out.append('// map can leave lines out. The file only grows: delete it now and then, while the server is off.')
    out.append('')
    # The settings, in the order and form of stock Server_DM_ALL.cs / Server_TDM_ALL.cs (one assignment each);
    # the name is written whole, as community configs do ($server::Hostname = "Overrun"; Server_OV.cs of Overrun 3.5: Orogogus, Pincushion, Dolf Kooz)
    out.append('// Must be less then 22 characters')                        # stock Server_DM_ALL.cs
    out.append('$server::Hostname = "' + spec['hostname'] + '";')
    out.append('// Password protection. Leave blank for none.')             # stock Server_DM_ALL.cs
    out.append('$server::Password = "' + get(spec, 'password', '') + '";')
    out.append('$server::MaxPlayers = ' + num_text(get(spec, 'max_players', 16)) + ';')
    out.append('// Number of kills before server cycles. If zero, kills are never reset.')   # stock
    out.append('$server::FragLimit = ' + num_text(get(spec, 'frag_limit', 0)) + ';')
    out.append('// Time limit in minutes before server cycles.')            # stock
    out.append('$server::TimeLimit = ' + num_text(get(spec, 'time_limit', 20)) + ';')
    out.append('$server::MassLimit = ' + num_text(get(spec, 'mass_limit', 0)) + ';')
    out.append('$server::CombatValueLimit = ' + num_text(get(spec, 'combat_value_limit', 0)) + ';')
    out.append('// TeamPlay false = deathmatch. TeamPlay true = teams')     # stock
    out.append('$server::TeamPlay = ' + tf_upper(team_play) + ';')
    out.append('$server::TeamMassLimit = ' + num_text(get(spec, 'team_mass_limit', 0)) + ';')
    out.append('$server::TeamCombatValueLimit = ' + num_text(get(spec, 'team_combat_value_limit', 0)) + ';')
    out.append('$server::TechLevelLimit = ' + num_text(get(spec, 'tech_level_limit', 0)) + ';')
    out.append('$server::DropInProgress = ' + tf_upper(get(spec, 'drop_in_progress', True)) + ';')
    out.append('$server::AllowMixedTech = ' + tf_upper(get(spec, 'allow_mixed_tech', True)) + ';')
    out.append('$server::FactoryVehOnly = ' + tf_upper(get(spec, 'factory_veh_only', False)) + ';')
    if team_play:
        teams = spec['teams']
        i = 0
        while i < len(CONFIG_TEAM_ORDER):                                  # stock Server_TDM_ALL.cs, Server_CTF.cs
            t = CONFIG_TEAM_ORDER[i]
            out.append('$server::AllowTeam' + TEAM_WORD[t] + ' = ' + tf_upper(contains(teams, t)) + ';')
            i += 1
    if 'team_damage' in spec:
        # the 1.003 and 1.004 readmes; community Server_OV.cs (Overrun 3.5: Orogogus, Pincushion, Dolf Kooz): $server::TeamDamage = true;
        # 1.003 and 1.004: friendly damage in multiplayer is cut to 1 percent unless it is true [E, 1.003 and 1.004]
        out.append('// Damage between team-mates: TRUE full, FALSE cut to 1 percent (1.003 patch on; not in retail 1.000)')
        out.append('$server::TeamDamage = ' + tf_upper(spec['team_damage']) + ';')
    if get(spec, 'private', False):
        out.append('')
        out.append('// Keep the server off the public server lists')
        out.append('$serverHeartBeat = false;')               # stock console.cs (the mission editor's branch)
        # no known stock or community script sets this one: a reading of the 1.004 executable (heartbeats only
        # while both switches are true), and a stock 1.004 server with neither set stalled in a host name lookup
        out.append('$Server::HostPublicGame = false;')
    if log != '':
        out.append('')
        out.append('// The game\'s mission log. Leave blank for none.')
        out.append('$missionLogFile = "' + log + '";')         # stock autoexec.cs: // $missionLogFile = "log.txt"; missionStdLib.cs reads it at each line it writes. RocksServerAdmin.cs (Rock) sets it from a server's scripts
    out.append('')
    out.append('// Mission rotation list. This is the order the worlds will cycle in.')   # stock
    missions = spec['missions']
    i = 0
    while i < len(missions):
        out.append('$MissionCycling::Stage' + str(i) + ' = "' + missions[i] + '";')     # stock Server_DM_ALL.cs
        i += 1
    out.append('$server::Mission = $MissionCycling::Stage' + num_text(get(spec, 'start_stage', 0)) + ';')   # stock
    out.append('')
    form = get(spec, 'items_form', 'top_level')
    veh = norm_items(spec, 'vehicles')
    wea = norm_items(spec, 'weapons')
    com = norm_items(spec, 'components')
    names = facts['names']
    if form == 'top_level':
        # retail 1.000's Server_*.cs: the calls at the file's top level, once when the server starts
        out.append('//Vehicles')
        item_lines(out, '', 'allowVehicle', veh, names['vehicle'])
        out.append('//Components')
        item_lines(out, '', 'allowComponent', com, names['component'])
        out.append('//Weapons')
        item_lines(out, '', 'allowWeapon', wea, names['weapon'])
    else:
        # stock 1.004's Server_*.cs and community configs: the same calls in setAllowedItems(), which stock 1.004's
        # stdlib.cs loadMission() calls before each map script (retail 1.000's loadMission() has no such call) (server_ctf_all.cs of the SSP server templates; Server_OV.cs of
        # Overrun 3.5; Server_ODM_ALL.cs of odm.zip)
        out.append('// These items will be allowed by default -- your mission script can change these')
        out.append('// by calling allowVehicle, allowComponent, or allowWeapon')
        out.append('function setAllowedItems()')
        out.append('{')
        out.append('   //Vehicles')
        item_lines(out, '   ', 'allowVehicle', veh, names['vehicle'])
        out.append('   //Components')
        item_lines(out, '   ', 'allowComponent', com, names['component'])
        out.append('   //Weapons')
        item_lines(out, '   ', 'allowWeapon', wea, names['weapon'])
        out.append('}')


def respawn_value(k, v):
    """A setting's value as respawnLib.cs writes it: $rwn_wait = 60; $rwn_podSound = false; $rwn_shipLost = "for_good";
    $rwn_shipJumper is a number there, how many get out: the key ship_jumper is on (1) or off (0)."""
    if k == 'ship_jumper' and is_bool(v):
        return '1' if v else '0'
    if is_bool(v):
        return tf_lower(v)
    if is_str(v):
        return '"' + v + '"'
    return num_text(v)


def respawn_head(spec, facts, out):
    """The head's part on respawnLib.cs: the library, and for each group what the .mis must hold."""
    lib = facts['own_libraries'][RESPAWN_LIB]
    out.append('//')
    own_library_head(facts, RESPAWN_LIB, out)
    if 'ai_respawns' in spec:
        r = spec['ai_respawns']
        groups = r['groups']
        ship = False
        redrop = False
        squads = 0
        still = []                     # the groups that nobody orders at the start
        out.append('//')
        out.append('// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):')
        i = 0
        while i < len(groups):
            g = groups[i]
            place = get(g, 'place', '')
            orders = get(g, 'orders', '')
            if g['way'] == 'ship':
                ship = True
                out.append('// ' + str(i + 1) + '. The vehicles in the group ' + g['group'] + ' come back by dropship.')
                if place == '':
                    out.append('//    It lands where the first one destroyed had stood.')
                else:
                    out.append('//    It lands at ' + place + ':')
                    out.append('//    a marker (or a group of markers, one is taken at random) with open ground for 100 m round it.')
            else:
                if g['way'] == 'pod':
                    out.append('// ' + str(i + 1) + '. The vehicles in the group ' + g['group'] + ' come back by drop pod.')
                else:
                    out.append('// ' + str(i + 1) + '. The vehicles in the group ' + g['group'] + ' come back without a pod or a ship.')
                if place == RESPAWN_REDROP:
                    redrop = True
                    out.append('//    They arrive at the next free drop point, as players do: see DROP POINTS below.')
                elif place == '':
                    out.append('//    Each arrives where it stood at the start.')
                else:
                    out.append('//    They arrive at ' + place + ':')
                    out.append('//    a marker, or a group of markers (one is taken at random).')
            if respawn_has_squad(g):
                squads += 1
                most = lib['squad_most']
                if is_str(g['squad']) and g['squad'] in facts['formations'] and facts['formations'][g['squad']] < most:
                    most = facts['formations'][g['squad']]
                out.append('//    They are a squad, ' + num_text(most) + ' vehicles at most: one leads, the others follow in formation.')
                if orders == '':
                    out.append('//    The leader guards the place where he stood at the start.')
                else:
                    out.append('//    The leader guards ' + orders + ':')
                    out.append('//    an object, or a group of markers he patrols.')
            elif orders == '':
                out.append('//    Then each guards the place where it stood at the start.')
            else:
                out.append('//    Then they guard ' + orders + ':')
                out.append('//    an object, or a group of markers they patrol.')
            if not respawn_has_squad(g) and not map_orders_group(spec, g['group']):
                still.append(str(i + 1))
            i += 1
        if redrop:
            # respawnLib.cs, "WHICH PLACE"
            out.append('// DROP POINTS: this script cannot see whether the .mis has them. Look in the mission editor:')
            if spec['game_type'] != 'dm' or get(spec, 'allow_team_play', True) is True:
                out.append('// with teams, MissionGroup/DropPointGroup1 is for Yellow, 2 for Blue, 3 for Red and 4 for Purple. A team without a')
                out.append('// group gets any drop point of the map, the players\' too.')
            if spec['game_type'] == 'dm' or get(spec, 'allow_deathmatch', False) is True:
                out.append('// In a deathmatch it is MissionGroup/DropPointGroup, the same as for the players.')
            out.append('// Have as many drop points as vehicles that can come back at once: else some stand on top of each other.')
        # the library's own head: how to use it, 3; good to know
        out.append('// One side to a group. The vehicles stand in the group itself, not in a group inside it.')
        if len(still) == len(groups):
            out.append('// This script gives them no order at the start: only those that come back get one.')
        elif len(still) > 0:
            out.append('// No order at the start, only for those that come back: group ' + ', '.join(still) + '.')
        if squads > 0:
            # respawnLib.cs, "SQUADS"
            out.append('// Give a squad no orders of your own, and put no player\'s vehicle into its group: the game would drive it for him.')
        out.append('// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.')
        if ship:
            load = num_text(get(r, 'ship_load', lib['settings']['$rwn_shipLoad']))
            if load == '1':
                out.append('// A ship carries one vehicle.')
            else:
                out.append('// A ship carries ' + load + ' at most: give a group that comes by ship at least as many vehicles.')
            jumper = respawn_value('ship_jumper', get(r, 'ship_jumper', lib['settings']['$rwn_shipJumper'])) != '0'
            lost = get(r, 'ship_lost', lib['settings']['$rwn_shipLost'])
            if jumper:
                out.append('// ' + ('The one' if load == '1' else 'One of those') + ' aboard jumps out of a ship that is shot down high in the '
                           'air. He lands and goes to his post.')
            else:
                out.append('// Nobody gets out of a ship that is shot down.')
            if lost == 'for_good':
                out.append('// ' + ('Who does not get out is' if jumper else 'Those aboard are') + ' lost until the map is loaded again, also when all '
                           'players have left the server.')
            # respawnLib.cs, "GOOD TO KNOW": read in the 1.004 program, not seen
            out.append('// If you add order() lines: do not hold a computer vehicle with HoldPosition on a map with ships. A ship that')
            out.append('// leaves is deleted. A held vehicle that aimed at it could end the server at its next order (read, not seen).')
    if 'player_pods' in spec:
        out.append('//')
        out.append('// Where a player drops in, a fireball comes down from the sky too. It leaves nothing on the ground.')


def map_orders_group(spec, group):
    """The key orders sends this group, a group round it or something in it somewhere at the start."""
    lst = get(spec, 'orders', [])
    low = respawn_same_path(group)
    i = 0
    while i < len(lst):
        who = respawn_same_path(lst[i]['who'])
        if who == low or low.find(who + '/') == 0 or who.find(low + '/') == 0:
            return True
        i += 1
    return False


def map_needs_head(spec, out):
    """The head's part on orders and triggers: what the .mis must hold."""
    if not ('orders' in spec) and not ('triggers' in spec):
        return
    out.append('//')
    out.append('// The .mis must hold what this script names:')
    lst = get(spec, 'orders', [])
    i = 0
    while i < len(lst):
        out.append('// - the computer vehicle or the group ' + lst[i]['who'])
        out.append('//   and what it guards or patrols, ' + lst[i]['to'])
        i += 1
    lst = get(spec, 'triggers', [])
    i = 0
    while i < len(lst):
        out.append('// - a trigger with the Script Class ' + lst[i]['class'])
        i += 1


def respawn_copy(facts, library, name, first, last, out):
    """The map's copy of a stock library's callback, whole, with our lines before or after the body. The stock text comes
    from facts.json's "stock_callbacks"; the comment over it is the form of DMstdLib.cs ("left over from missionStdLib.cs")."""
    lines = facts['stock_callbacks'][library][name]
    out.append('')
    out.append(lines[0])
    out.append(lines[1])
    i = 0
    while i < len(first):
        out.append(first[i])
        i += 1
    if len(first) > 0:
        out.append('')
    out.append('   // left over from ' + library)
    i = 2
    while i < len(lines) - 1:
        out.append(lines[i])
        i += 1
    out.append('')
    i = 0
    while i < len(last):
        out.append(last[i])
        i += 1
    out.append('}')


def build_map(spec, facts, out):
    gt = spec['game_type']
    name = spec['mission_name']
    teams = get(spec, 'teams', TEAMS)
    allow_dm = gt == 'dm'
    if gt == 'tdm':
        allow_dm = get(spec, 'allow_deathmatch', False) is True
    allow_tp = True
    if gt == 'dm':
        allow_tp = get(spec, 'allow_team_play', True) is True
    out.append('//')
    if gt == 'ctf':
        out.append('// Capture the flag map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
        out.append('// All CTF\'s must include 2 or more teams.')               # CTF_Template.cs
    elif gt == 'tdm':
        out.append('// Team deathmatch map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
        out.append('// All TDM\'s must include at least 2 teams.')              # DM_Template.cs
        if allow_dm:
            out.append('// AllowDeathmatch true: a host may also start it as a deathmatch, which drops at')
            out.append('// MissionGroup\\DropPointGroup: the .mis needs that group beside the teams\' groups.')
    else:
        out.append('// Deathmatch map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
        out.append('// All DM\'s must include DropPointGroup.')                 # DM_Template.cs
        if not allow_tp:
            out.append('// AllowTeamPlay false: deathmatch only (the Create Game menu does not offer it for teams).')
    if gt != 'dm':
        # the engine reads TeamPlay and the AllowTeam... list once, when the server is made; only the Create Game
        # screen calls setDefaultMissionOptions() [E, retail 1.000 and 1.004]
        out.append('// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.')
    respawns = 'ai_respawns' in spec or 'player_pods' in spec
    if respawns:
        respawn_head(spec, facts, out)
    map_needs_head(spec, out)
    out.append('')
    out.append('$missionName = "' + name + '";')                                # DM_Template.cs, CTF_Template.cs
    out.append('')
    if gt == 'ctf':
        # CTF_Template.cs: the flag and score values before the exec() lines
        o = get(spec, 'ctf', {})
        i = 0
        while i < len(CTF_VARS):
            k = CTF_VARS[i][0]
            out.append(CTF_VARS[i][1] + ' = ' + num_text(get(o, k, CTF_DEFAULTS[k])) + ';')
            i += 1
        out.append('')
        out.append('exec("multiplayerStdLib.cs");')
        out.append('exec("CTFstdLib.cs");')
    else:
        out.append('exec("multiplayerStdLib.cs");')                             # DM_Template.cs
        out.append('exec("DMstdLib.cs");')
    if respawns:
        out.append('exec("respawnLib.cs");')            # respawnLib.cs, how to use it, 1: after the stock libraries
        changed = []
        if 'ai_respawns' in spec:
            r = spec['ai_respawns']
            settings = facts['own_libraries'][RESPAWN_LIB]['settings']
            i = 0
            while i < len(RESPAWN_VARS):
                k = RESPAWN_VARS[i][0]
                if k in r and respawn_value(k, r[k]) != respawn_value(k, settings[RESPAWN_VARS[i][1]]):
                    changed.append(RESPAWN_VARS[i][1] + ' = ' + respawn_value(k, r[k]) + ';')   # the library's step 2; TDM_Respawns.cs
                i += 1
        if len(changed) > 0:
            out.append('')
            out.append('// Settings of respawnLib.cs that this map changes')
            i = 0
            while i < len(changed):
                out.append(changed[i])
                i += 1
    if 'hud_map_offset_x' in spec:
        # after the exec lines: DM_Moonstrike.cs, CTF_Titanic_Assault.cs; the comment: DM_Twin_Siege.cs, DM_Heavens_Peak.cs.
        # loadMission() (stdlib.cs) sets both 0 before it execs the map and reads them after it
        out.append('')
        out.append('// move the map')
        out.append('$server::HudMapViewOffsetX = ' + num_text(spec['hud_map_offset_x']) + ';')
        out.append('$server::HudMapViewOffsetY = ' + num_text(spec['hud_map_offset_y']) + ';')
    out.append('')
    out.append('function setDefaultMissionOptions()')
    out.append('{')
    # The templates' three lines. TeamPlay is the mode played; AllowDeathmatch and AllowTeamPlay are the modes the
    # Create Game menu offers for the map, not tied to TeamPlay. DM_Template.cs keeps both true ("Do not edit this
    # line!!!"; STDLIBIN.DOC: it "can be used for any straight DM or 4 team TDM"). CTF_Template.cs and the stock
    # team maps (the CTF_ maps, WAR_Martian_Standoff.cs, Starsiege_Football.cs) write AllowDeathmatch false, and the
    # community TDM maps that do say why: the map has no deathmatch drop points (TDM_Balance_of_Power.cs: "reds
    # would be dropped on 1 base"; SS function.doc: "no DM dropPoints"). So tdm writes false unless
    # allow_deathmatch is true; dm writes AllowTeamPlay true unless allow_team_play is false (community
    # Night_Time.cs: "DeathMatch only for this map", AllowTeamPlay false)
    out.append('   $server::TeamPlay = ' + tf_lower(gt != 'dm') + ';')
    out.append('   $server::AllowDeathmatch = ' + tf_lower(allow_dm) + ';')
    out.append('   $server::AllowTeamPlay = ' + tf_lower(allow_tp) + ';')
    out.append('')
    i = 0
    while i < len(TEAMS):                                                       # DM_Template.cs, CTF_Template.cs
        t = TEAMS[i]
        out.append('   $server::AllowTeam' + TEAM_WORD[t] + ' = ' + tf_lower(contains(teams, t)) + ';')
        i += 1
    if gt == 'ctf' or ('disable_teams' in spec) or len(teams) < len(TEAMS):
        # CTF_Template.cs and the stock maps that allow fewer than four teams (CTF_Winter_Wasteland.cs,
        # WAR_Martian_Standoff.cs, Starsiege_Football.cs, DM_City_on_the_Edge.cs: each the opposite of its AllowTeam).
        # The Create Game screen ticks every team box again when the host picks a game type, so only disableTeam...
        # keeps a team out there [E, retail 1.000 and 1.004]. The stock deathmatch maps that allow all four write none
        dis = None
        if 'disable_teams' in spec:
            dis = spec['disable_teams']
        else:
            dis = []
            i = 0
            while i < len(TEAMS):
                if not contains(teams, TEAMS[i]):
                    dis.append(TEAMS[i])
                i += 1
        out.append('')
        i = 0
        while i < len(TEAMS):
            t = TEAMS[i]
            out.append('   $server::disableTeam' + TEAM_WORD[t] + ' = ' + tf_lower(contains(dis, t)) + ';')
            i += 1
    out.append('}')
    if 'music' in spec:
        m = spec['music']
        quoted = []
        i = 0
        while i < len(m):
            quoted.append('"' + m[i] + '"')
            i += 1
        out.append('')
        out.append('function onMissionLoad()')                                  # DM_Template.cs, CTF_Template.cs
        out.append('{')
        if get(spec, 'mission_log', False):
            # stock CTF_Balance_of_Power.cs keeps missionStdLib.cs's call; the comment is DMstdLib.cs's form
            out.append('   // left over from missionStdLib.cs')
            out.append('   logStandardMissionStart();')
            out.append('')
        out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')
        out.append('}')
    body = []
    if gt == 'ctf':
        body.append('   initGlobalVars();')     # CTF_Template.cs; CTF_Winter_Wasteland.cs: "a necessary call to CTFstdlib.cs"
    if 'pads' in spec:
        p = spec['pads']
        i = 0
        while i < len(PAD_VARS):                # stock DM_Cold_Titan_Night.cs, DM_Heavens_Peak.cs, DM_Impact.cs, DM_Lunacy.cs
            body.append('   ' + PAD_VARS[i][1] + ' = ' + num_text(p[PAD_VARS[i][0]]) + ';')
            i += 1
    if 'weather_sound' in spec:
        body.append('   ' + spec['weather_sound'] + 'Sounds();')     # stock CTF_Winter_Wasteland.cs: windSounds(); then iceSounds();
    if 'planet_sound' in spec:
        body.append('   ' + spec['planet_sound'] + 'Sounds();')      # DM_Template.cs's list; missionStdLib.cs defines them
    if 'ai_respawns' in spec:
        if len(body) > 0:
            body.append('')
        body.append('   // the vehicles that come back: group, way, place, orders')
        groups = spec['ai_respawns']['groups']
        i = 0
        while i < len(groups):                  # respawnLib.cs, how to use it, 3; TDM_Respawns.cs
            g = groups[i]
            body.append('   rwn_add("' + cnh_script_path(g['group']) + '", "' + g['way'] + '", "' +
                        cnh_script_path(get(g, 'place', '')) + '", "' + cnh_script_path(get(g, 'orders', '')) + '");')
            if respawn_has_squad(g):            # respawnLib.cs, "SQUADS"; TDM_Squads.cs
                body.append('   rwn_squad("' + cnh_script_path(g['group']) + '", "' + (g['squad'] if is_str(g['squad']) else '') + '");')
            i += 1
    if 'orders' in spec:
        # stock WAR_Martian_Standoff.cs: $yellowHerc1 = getObjectId("MissionGroup/yellowHercs/h1"); and in onMissionStart(), last,
        # order( $yellowHerc1, guard, $yellowHerc1Path ); with the path as text. HA1.cs: order(getObjectId("..."), guard, ...);
        if len(body) > 0:
            body.append('')
        body.append('   // where the computer vehicles go')
        i = 0
        while i < len(spec['orders']):
            o = spec['orders'][i]
            body.append('   order(getObjectId("' + cnh_script_path(o['who']) + '"), Guard, "' + cnh_script_path(o['to']) + '");')
            i += 1
    if len(body) > 0:
        out.append('')
        out.append('function onMissionStart()')
        out.append('{')
        i = 0
        while i < len(body):
            out.append(body[i])
            i += 1
        out.append('}')
    if 'pads' in spec:
        # Copied whole from stock DM_Cold_Titan_Night.cs (the same in DM_Heavens_Peak.cs, DM_Impact.cs, DM_Lunacy.cs).
        # They replace multiplayerStdLib.cs's default pads (fixed 100 heal, 5 percent ammo, no wait), which read none
        # of the values above; they act on triggers whose script class is ZenHeal, ZenAmmo or ZenAll.
        pads = [['Healing', 'ZenHeal', 'IDMULT_CHAT_HEALPAD', '$healRate, 0'],
                ['Ammo', 'ZenAmmo', 'IDMULT_CHAT_AMMOPAD', '0, $ammoRate'],
                ['ZenAll', 'ZenAll', 'IDMULT_CHAT_ALLPAD', '$healRate, $ammoRate']]
        out.append('')
        out.append('// The pads, as stock DM_Cold_Titan_Night.cs writes them')
        i = 0
        while i < len(pads):
            out.append('')
            out.append('// ' + pads[i][0] + ' Pad Functionality')
            out.append('//------------------------------------------------------------------------------')
            out.append('function ' + pads[i][1] + '::trigger::onEnter(%this, %object)')
            out.append('{')
            out.append('   Zen::onEnter(%this, %object, *' + pads[i][2] + ', true, true);')
            out.append('}')
            out.append('function ' + pads[i][1] + '::trigger::onContact(%this, %object)')
            out.append('{')
            out.append('   Zen::work(%this, %object, ' + pads[i][3] + ', $padWaitTime, true);')
            out.append('}')
            i += 1
    if 'triggers' in spec:
        # the function: stock DM_Lunacy.cs, EasterEgg::trigger::onEnter(%this, %object). There the player who enters reads the text;
        # Say(0, 0, "..."), to everybody, is DM_Impact.cs's
        i = 0
        while i < len(spec['triggers']):
            o = spec['triggers'][i]
            out.append('')
            out.append('// a vehicle enters a trigger of the Script Class ' + o['class'] + ': everybody reads this')
            out.append('function ' + o['class'] + '::trigger::onEnter(%this, %object)')
            out.append('{')
            out.append('   say(0, 0, "' + o['say'] + '");')
            out.append('}')
            i += 1
    if respawns:
        stock = 'DMstdLib.cs'
        if gt == 'ctf':
            stock = 'CTFstdLib.cs'
        out.append('')
        out.append('function onMissionEnd()')                                   # respawnLib.cs's example; TDM_Respawns.cs
        out.append('{')
        out.append('   // left over from missionStdLib.cs')
        out.append('   logStandardMissionEnd();')
        out.append('')
        out.append('   // added by this map: what respawnLib.cs still had running stops')
        out.append('   rwn_stop();')
        out.append('}')
        if 'player_pods' in spec:
            respawn_copy(facts, stock, 'vehicle::onAdd', [],                    # respawnLib.cs, how to use it, 6
                         ['   // added by this map: a fireball where a player drops in', '   rwn_playerPod(%this);'], out)
        if 'ai_respawns' in spec:
            first = []
            if gt == 'ctf':                                                     # respawnLib.cs, "CAPTURE THE FLAG"
                first = ['   // A proposal, in no script we know. CTFstdLib.cs counts the vehicles of a team: it adds only players\',',
                         '   // but takes off everybody\'s. So a computer vehicle\'s death could hide its team\'s flag while players are',
                         '   // still there. This line adds one for it; the stock lines below take it off again.',
                         '   if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);']
            respawn_copy(facts, stock, 'vehicle::onDestroyed', first,           # respawnLib.cs, how to use it, 4
                         ['   // added by this map: the computer vehicle comes back later', '   rwn_onDestroyed(%destroyed);'], out)


# ---- the kinds: their keys, their check and their build, looked up by the spec's "kind" (JavaScript: plain objects
# holding the functions). KINDS is in the order the refusal names them. A kind that needs a community library names it
# in KIND_LIBRARIES (the file name as facts.json's "libraries" holds it): the check lints its scripts with that
# library's functions known ----
KIND_KEYS = {'map_script': MAP_KEYS, 'server_config': SERVER_KEYS}
KIND_CHECK = {'map_script': check_map, 'server_config': check_server}
KIND_BUILD = {'map_script': build_map, 'server_config': build_server}
KIND_LIBRARIES = {'map_script': [], 'server_config': []}
# The libraries given with this tool that a kind's script needs: [file name as facts.json's "own_libraries" holds it, the keys
# that ask for it]; no keys: every script of the kind needs it. A kind that needs none has no entry
KIND_OWN_LIBRARIES = {'map_script': [[RESPAWN_LIB, ['ai_respawns', 'player_pods']]]}


def own_libraries(spec):
    """The names of the libraries given with this tool that the spec's script needs, in order."""
    out = []
    if not (spec['kind'] in KIND_OWN_LIBRARIES):
        return out
    libs = KIND_OWN_LIBRARIES[spec['kind']]
    i = 0
    while i < len(libs):
        needed = len(libs[i][1]) == 0
        j = 0
        while j < len(libs[i][1]):
            if libs[i][1][j] in spec:
                needed = True
            j += 1
        if needed:
            out.append(libs[i][0])
        i += 1
    return out


def own_library_head(facts, name, out):
    """The lines that name a library given with this tool, from facts.json's "own_libraries"."""
    out.append('// Needs ' + name + ' beside it (given with this tool; not yet run in the game).')
    out.append('// The copy this script was made for has the sha256')
    out.append('// ' + facts['own_libraries'][name]['sha256'])


def library_head(facts, name, out):
    """The lines that name the community library a script needs, from facts.json's "libraries": the file, its
    version, its authors and date as its own head gives them, and the sha256 of the copy the kind was built against.
    A library whose text names no version, author or date has null there: the line leaves it out and says so."""
    lib = facts['libraries'][name]
    line = '// Needs ' + name
    if lib['version'] is not None:
        line = line + ' ' + lib['version']
    who = []
    missing = []
    if lib['authors'] is not None:
        who.append(lib['authors'])
    else:
        missing.append('author')
    if lib['date'] is not None:
        who.append(lib['date'])
    else:
        missing.append('date')
    if lib['version'] is None:
        missing.insert(0, 'version')
    if len(who) > 0:
        line = line + ' (' + ', '.join(who) + ')'
    out.append(line + ',')
    out.append('// not included with this file. The copy this script was made for has the sha256')
    out.append('// ' + lib['sha256'])
    if len(missing) > 0:
        words = missing[0]
        if len(missing) == 2:
            words = missing[0] + ' or ' + missing[1]
        if len(missing) == 3:
            words = missing[0] + ', ' + missing[1] + ' or ' + missing[2]
        out.append('// (' + name + ' names no ' + words + ' in its own text.)')


# ---- the game-mode kinds: each kind's check, build and registration between its two marks ----

# ==== kind overrun_map: start ====
# ---- overrun_map: an Overrun map script for OVStdLib.cs 3.5 (Orogogus, [OF] Pincushion, SDS Dolf Kooz), in the one
# shape of the 14 Overrun maps (of 19) that add nothing of their own: OV_Venus.cs of Orogogus and [OF] Pincushion (its
# copy in starsparkle2.zip), OV_01011101.cs, OV_Anvil.cs, OV_EaglesNest.cs, OV_FortApache.cs, OV_Oasis.cs,
# OV_SnowValley.cs, OV_TitanDusk.cs, and Killin is fun's OV_Becks_Last_Stand.cs, OV_Circular_Logic.cs,
# OV_Escape_From_Titan.cs, OV_Final_Battle.cs, OV_Rebel_Hideaway.cs. The library does the rest: teams, rules,
# scoreboard, every callback. The maps write the indent as a tab; this tool writes three spaces (plain ASCII 32-126) ----
OV_LIBRARY = 'OVStdLib.cs'
OV_KEYS = ['attacker_tech', 'drop_zones', 'mission_name', 'music', 'planet_sound', 'weather_sound']
OV_DZ_MAX = 99999     # the library adds the eight up (OVdzSum()): their sum stays below 1000000, written whole (see BIG)
# OVStdLib.cs 3.5, lines 10-30, word for word: the library's own requirements of a mission
OV_REQUIREMENTS = [
    '// Want to design an Overrun mission?',
    '//',
    '// REQUIREMENTS:',
    '// - A nav point called "MissionGroup/purpleBase/NavPurple" must exist.',
    '//   It defines the center of the attackers\' drop zone. Set "Team: Purple".',
    '// - At least 3 SimShape objects should be designated as targets, typically',
    '//   2 generators and a radar.  These objects (and human players) will be',
    '//   attacked by the AI.  The name of one special object should be "radar".',
    '//   All should be given meaningful "Short Names".  Also set "Team: Purple"',
    '//   and "Script Class: target".  All targets should be Visible, Sensorable,',
    '//   take 4000-20000 damage, and be Targetable.  Never Indestructible.',
    '//   Do NOT make turrets targets.  AI will attack them anyway.',
    '// - There must be a SimGroup "MissionGroup/Triggers" containing an object',
    '//   called "Starter".  Script class: Starter.',
    '// - The Starter trigger should be placed on a Zen pad called',
    '//   "MissionGroup/StarterPad".',
    '//',
    '// OPTIONS:',
    '// - A set of up to 4 posts called "MissionGroup/DirPosts/*Spawn" where * is',
    '//   n, s, e, or w.  These will allow players to select spawn directions.',
    '//   The posts must have Script Class set to their object name, eg. nSpawn.']
# the maps' two comment blocks in onMissionLoad(), word for word (OV_Venus.cs and the 13 others)
OV_TECH_COMMENT = '// AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.'
OV_DZ_COMMENT = ['// Drop zones. Set an entry to 0 to disable drops from that direction.',
                 '// Non-zero integer values indicate relative frequency.',
                 '// Eg. setting $OVdz[0]=3 $OVdz[4]=1 and all the rest to 0 will cause',
                 '// 3 out of 4 drops to be north of the base.',
                 '// 0=N, 1=NE, 2=E, 3=SE, 4=S, 5=SW, 6=W, 7=NW']


def check_overrun_map(c, spec, facts, exe):
    # $missionName is the map's title: OVStdLib.cs's setRules() shows it on the rules screen and its log writes it;
    # any plain text (OV_Final_Battle.cs carries OV_Circular_Logic's name)
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        # a title of spaces only is empty too: setRules() would show a blank name (every map writes one)
        blank = True
        i = 0
        while i < len(name):
            if name[i] != ' ':
                blank = False
            i += 1
        if blank is True:
            c.err('mission_name', 'must not be empty or spaces only')
    # OVStdLib.cs's OVMissionLoad(): any other value prints "invalid tech" and no attacker type is counted
    check_whole(c, spec, 'attacker_tech', 1, 1, 3, ' (the maps\' comment: "1 = Cybrid, 2 = Human, 3 = mixed")')
    if 'drop_zones' in spec:
        v = spec['drop_zones']
        if not is_list(v) or len(v) != 8:
            # the library never sets $OVdz[...] at load: an entry the map does not set keeps the last map's value
            c.err('drop_zones', 'must be a list of eight whole numbers, one per direction: N, NE, E, SE, S, SW, W, NW '
                  '($OVdz[0] to $OVdz[7]; every Overrun map sets all eight)')
        else:
            ok = True
            total = 0
            i = 0
            while i < len(v):
                n = v[i]
                if not is_whole(n) or n < 0 or n > OV_DZ_MAX:
                    c.err('drop_zones', 'item ' + str(i + 1) + ' must be a whole number from 0 to ' + str(OV_DZ_MAX) +
                          ' (0 = no drops from that direction)')
                    ok = False
                else:
                    total += int(n)
                i += 1
            if ok and total == 0:
                # OVStdLib.cs's OVdzSum()
                c.warn('drop_zones', 'all eight are 0: OVStdLib.cs then turns every direction back on ("No drop zones? '
                       'Reactivating all drop zones.")')
    if 'music' in spec:
        # the same rule as map_script's: the names stock 1.004's cdAudioTracks.cs registers, in any case
        m = spec['music']
        if not is_list(m) or len(m) < 1:
            c.err('music', 'must be a list of at least one track name')
        else:
            i = 0
            while i < len(m):
                t = m[i]
                found = False
                if is_str(t) and plain(t):
                    j = 0
                    while j < len(facts['cd_tracks']):
                        if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                            found = True
                        j += 1
                if not found:
                    music_unknown(c, 'music', i, t, facts)
                i += 1
    check_planet_sound(c, spec, facts, 'weather_sound', 'weather_sound' in spec)
    check_enum(c, spec, 'weather_sound', sorted_keys(facts['weather_sounds']), None)


def build_overrun_map(spec, facts, out):
    library_head(facts, OV_LIBRARY, out)
    out.append('//')
    out.append('// This is an Overrun mission.  It requires multiplayer/OVStdLib.cs.')      # OV_Venus.cs's head
    out.append('// Save it in the multiplayer folder beside its .mis, under the same name.')
    out.append('//')
    out.append('// ' + OV_LIBRARY + ' says:')
    i = 0
    while i < len(OV_REQUIREMENTS):
        out.append(OV_REQUIREMENTS[i])
        i += 1
    out.append('//------------------------------------------------------------------------------')   # OV_Venus.cs
    out.append('')
    overrun_script(spec, [], out)


def overrun_script(spec, more, out):
    """An Overrun map's script below its head. more: lines that stand below the exec() lines (mode_on_stock_map)."""
    # before the exec: OVStdLib.cs runs setRules() while it loads, which reads $missionName (every Overrun map)
    out.append('$missionName = "' + spec['mission_name'] + '";')
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                                          # OV_Venus.cs
    out.append('exec("' + OV_LIBRARY + '");')
    out.append('')
    i = 0
    while i < len(more):
        out.append(more[i])
        i += 1
    out.append('function onMissionStart()')                                              # OV_Venus.cs
    out.append('{')
    if 'weather_sound' in spec:
        # OV_Rebel_Hideaway.cs (Killin is fun): windSounds(); alone; with a planet's after it, stock CTF_Winter_Wasteland.cs
        out.append('   ' + spec['weather_sound'] + 'Sounds();')
    if 'planet_sound' in spec:
        out.append('   ' + spec['planet_sound'] + 'Sounds();')                          # OV_Venus.cs: venusSounds();
    out.append('   OVMissionStart();')
    out.append('}')
    out.append('')
    out.append('function onMissionLoad()')                                               # OV_Venus.cs
    out.append('{')
    if 'music' in spec:
        m = spec['music']
        quoted = []
        i = 0
        while i < len(m):
            quoted.append('"' + m[i] + '"')
            i += 1
        out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')     # OV_Venus.cs; OV_DullWR.cs has none
        out.append('')
    out.append('   ' + OV_TECH_COMMENT)
    out.append('   $OVattackerTech = ' + num_text(get(spec, 'attacker_tech', 1)) + ';')
    out.append('')
    i = 0
    while i < len(OV_DZ_COMMENT):
        out.append('   ' + OV_DZ_COMMENT[i])
        i += 1
    dz = get(spec, 'drop_zones', [1, 1, 1, 1, 1, 1, 1, 1])       # 16 of the 19 maps: all eight 1
    row = ''
    i = 0
    while i < 8:
        if i == 0 or i == 4:
            row = '  '
        row = row + ' $OVdz[' + str(i) + ']=' + num_text(dz[i]) + ';'          # OV_Venus.cs: two rows of four
        if i == 3 or i == 7:
            out.append(row)
        i += 1
    out.append('')
    out.append('   OVMissionLoad();')
    out.append('}')


KINDS.append('overrun_map')
KIND_KEYS['overrun_map'] = OV_KEYS
KIND_CHECK['overrun_map'] = check_overrun_map
KIND_BUILD['overrun_map'] = build_overrun_map
KIND_LIBRARIES['overrun_map'] = [OV_LIBRARY]
# ==== kind overrun_map: end ====

# ==== kind swarm_map: start ====
# Swarm (a game of tag: everyone hunts "IT"), the community's maps by NTDF-Vyper[Squad Leader] (swarm scripts and
# maps.zip): seven maps of one shape, 23-27 lines and no function, on swarmStdLib.cs (six maps) or
# movingSwarmStdLib.cs (SWARM Titan Run.cs). The library defines every callback; the map sets values only.
SWARM_KEYS = ['drop_radius', 'hud_map_offset_x', 'hud_map_offset_y', 'library', 'mission_name', 'moving_sphere_speed',
              'warning_buffer', 'warning_distance', 'win_score']
SWARM_LIBS = ['swarmStdLib.cs', 'movingSwarmStdLib.cs']        # as the maps exec them (SWARM Kick the Can.cs, SWARM Titan Run.cs)
# The libraries' own top-level values (swarmStdLib.cs 7a3b2990 lines 17 and 32-34: $dropRadius 300, $warningBuffer 250,
# $warningDistance 750, $winScore 150; movingSwarmStdLib.cs becee525 lines 17, 32-34 and 49: $dropRadius 400, the same
# three, $movingSphereSpeed 100), each read at run time. Typed here because facts.json does not yet hold a library's
# top-level values (an exception to the rule that a library's facts come from the corpus); test_cs_gen.py compares them
# with the corpus copies named in LIBRARIES wherever those are at hand, so a drift fails the tests.
SWARM_DEFAULTS = {'win_score': 150, 'warning_distance': 750, 'warning_buffer': 250, 'moving_sphere_speed': 100}
SWARM_DROP_RADIUS = {'swarmStdLib.cs': 300, 'movingSwarmStdLib.cs': 400}


def check_swarm(c, spec, facts, exe):
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        if not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif find_stock_map(facts, name) is not None:
            c.err('mission_name', '"' + name + '" is a stock map: a loose ' + name + '.cs would replace the stock '
                  'map\'s script. Give the new map a name of its own')
        elif lower_ascii(name).find('swarm_') != 0:
            # Dynamix's SWARM_Mai_Lay_Dan.cs; the community's maps are named "SWARM Arena" and the like
            c.err('mission_name', 'this tool names a swarm map SWARM_... (the prefix of Dynamix\'s swarm maps)')
        elif len(name) <= 6:
            c.err('mission_name', 'needs a name after the prefix SWARM_')
    lib = check_enum(c, spec, 'library', SWARM_LIBS, 'swarmStdLib.cs')
    # swarmStdLib.cs playerWonGame(): getPlayerScore(%playerNum) >= $winScore ends the game, so 0 would end it at
    # the first kill
    check_whole(c, spec, 'win_score', SWARM_DEFAULTS['win_score'], 1, BIG, ' (the points that win the game)')
    # getDropCoord() and checkCenter(): a drop is kept only within $dropRadius of MissionGroup\CenterPoint, else
    # it is tried again every 0.05 seconds, so 0 would try for ever
    lib_radius = SWARM_DROP_RADIUS['swarmStdLib.cs']
    if lib is not None:
        lib_radius = SWARM_DROP_RADIUS[lib]
    radius = check_whole(c, spec, 'drop_radius', lib_radius, 1, BIG, ' (metres from MissionGroup\\CenterPoint)')
    # boundryCheck(): IT is warned from $warningDistance and destroyed at $warningDistance + $warningBuffer
    wdist = check_whole(c, spec, 'warning_distance', SWARM_DEFAULTS['warning_distance'], 1, BIG,
                        ' (metres from MissionGroup\\CenterPoint)')
    wbuf = check_whole(c, spec, 'warning_buffer', SWARM_DEFAULTS['warning_buffer'], 0, BIG,
                       ' (metres past warning_distance)')
    if lib is not None and radius is not None and 'drop_radius' in spec and radius < lib_radius:
        # CheckForObjects(): a drawn point is drawn again while any object with an id from 8195 to 8249 is within
        # 120 metres of it ("getDistance(%i, $marker)/3" <= 40)
        c.warn('drop_radius', 'is smaller than the library\'s own $dropRadius: the library draws a drop point again '
               'while any mission object (ids 8195 to 8249) is within 120 metres of it (CheckForObjects()), so a '
               'small radius may leave no point to find; the maps use 300 and 400')
    if lib is not None and radius is not None and wdist is not None and wbuf is not None:
        if wdist + wbuf <= radius:
            # checkCenter() keeps a drop up to $dropRadius from the centre; boundryCheck() destroys IT from
            # $warningDistance + $warningBuffer and takes its snuffs and sacks
            c.err('warning_distance', 'with warning_buffer must reach past drop_radius: the library drops players '
                  'up to drop_radius from the centre (checkCenter()) and destroys IT from warning_distance + '
                  'warning_buffer, taking its snuffs and sacks (boundryCheck())')
        elif wdist <= radius:
            # boundryCheck(): IT at or past $warningDistance is warned every 10 seconds; at the sixth check there it
            # is destroyed ($warnCount == 5)
            c.warn('warning_distance', 'is not past drop_radius: IT can drop where the library warns it every 10 '
                   'seconds and destroys it after five warnings (boundryCheck())')
    if lib == 'movingSwarmStdLib.cs' and ('warning_distance' in spec or 'warning_buffer' in spec):
        # movingSwarmStdLib.cs vehicle::onAdd: say($spawningPlayer,0,"Mission boundary is 800m from the beam, ...");
        c.warn('warning_distance', 'movingSwarmStdLib.cs tells every player who drops "Mission boundary is 800m '
               'from the beam" (vehicle::onAdd), fixed text, whatever warning_distance and warning_buffer are')
    if lib == 'movingSwarmStdLib.cs':
        # movingSwarmStdLib.cs movingSphere(), lines 1003-1009: setPosition(getobjectID($CenterPoint), $moveX, moveY, ...)
        # with no $ before moveY: a text, which counts as 0; SWARM Titan Run has its centre at Y = 0
        c.warn('library', 'movingSwarmStdLib.cs sets the Y of the centre to 0 at the first drop and then moves it along X '
               'only (movingSphere() writes moveY without its $): place MissionGroup\\CenterPoint at Y = 0 in the .mis')
    if 'moving_sphere_speed' in spec:
        if lib is not None and lib != 'movingSwarmStdLib.cs':
            c.err('moving_sphere_speed', 'is written only with "library": "movingSwarmStdLib.cs" (swarmStdLib.cs '
                  'has no $movingSphereSpeed)')
        else:
            check_whole(c, spec, 'moving_sphere_speed', SWARM_DEFAULTS['moving_sphere_speed'], 0, BIG,
                        ' (the most metres the centre moves along X at a drop)')
    has_x = 'hud_map_offset_x' in spec
    has_y = 'hud_map_offset_y' in spec
    # whole numbers, as the stock maps write them (DM_Mercury_Rising.cs: $server::HudMapViewOffsetX = 500;)
    check_whole(c, spec, 'hud_map_offset_x', 0, -BIG, BIG, ' (whole metres: round a fraction)')
    check_whole(c, spec, 'hud_map_offset_y', 0, -BIG, BIG, ' (whole metres: round a fraction)')
    if has_x and not has_y:
        c.err('hud_map_offset_y', 'is required with hud_map_offset_x (the maps set both)')
    if has_y and not has_x:
        c.err('hud_map_offset_x', 'is required with hud_map_offset_y (the maps set both)')
    if not has_x and not has_y:
        c.warn('hud_map_offset_x', 'not given: 0 and 0 are written. The library says "Don\'t forget to move the '
               'overhead map": give the centre of the map (the X and Y of MissionGroup\\CenterPoint)')


def build_swarm(spec, facts, out):
    name = spec['mission_name']
    lib = get(spec, 'library', 'swarmStdLib.cs')
    moving = lib == 'movingSwarmStdLib.cs'
    # The library's head is its banner only ("SWARM standard library"): it names no author, version or date
    library_head(facts, lib, out)
    out.append('//')
    out.append('// Swarm map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
    # swarmStdLib.cs setDefaultMissionOptions(): TeamPlay true, Blue and Purple; only the Create Game screen calls it
    # [E, retail 1.000 and 1.004]; Dynamix's server_SWARM.cs sets $server::TeamPlay = true;
    out.append('// ' + lib + '\'s setDefaultMissionOptions() sets TeamPlay true with Blue and Purple; a')
    out.append('// dedicated server does not run it: set TeamPlay TRUE and those teams in its config.')
    out.append('// ' + lib + ' says:')
    out.append('// Don\'t forget to move the overhead map.  This should be defined in')        # swarmStdLib.cs, movingSwarmStdLib.cs
    out.append('// the map script where centerX and CenterY are the values')
    out.append('')
    # before the exec, as five of the seven maps (SWARM Kick the Can.cs): the library calls setRules() when it is
    # exec'd ("this has to be called after the definition of setRules"), and setRules() reads $missionName
    out.append('// before the exec: the library\'s rules text is made from it when the library is exec\'d')
    out.append('$missionName = "' + name + '";')
    out.append('')
    out.append('exec("' + lib + '");')                                         # SWARM Kick the Can.cs, SWARM Titan Run.cs
    out.append('')
    # after the exec, as all seven maps: the library's own top-level lines would overwrite them. Not in a function:
    # a map's onMissionStart() would replace the library's (swarmStdLib.cs: setKillValues(), initStats(), boundryCheck())
    out.append('//----------------------------------')                          # the maps' copy of the library's block head
    out.append('//--- Default variable settings ----')
    out.append('//==================================')
    out.append('// after the exec: the library sets each of these at its top level')
    out.append('$winScore = ' + num_text(get(spec, 'win_score', SWARM_DEFAULTS['win_score'])) + ';')
    # swarmStdLib.cs maps write the four values (SWARM Kick the Can.cs); the movingSwarmStdLib.cs map writes
    # $winScore and $movingSphereSpeed (SWARM Titan Run.cs), so its other values are written when given
    if not moving or ('drop_radius' in spec):
        out.append('$dropRadius = ' + num_text(get(spec, 'drop_radius', SWARM_DROP_RADIUS[lib])) + ';')
    if not moving or ('warning_distance' in spec):
        out.append('$warningDistance = ' + num_text(get(spec, 'warning_distance', SWARM_DEFAULTS['warning_distance'])) + ';')
    if not moving or ('warning_buffer' in spec):
        out.append('$warningBuffer = ' + num_text(get(spec, 'warning_buffer', SWARM_DEFAULTS['warning_buffer'])) + ';')
    if moving:
        out.append('$movingSphereSpeed = ' + num_text(get(spec, 'moving_sphere_speed', SWARM_DEFAULTS['moving_sphere_speed'])) + ';')
    out.append('')
    out.append('//============================')                                # the maps' copy of the library's block head
    out.append('//--------MOVE THE MAP--------')
    out.append('//============================')
    # stdlib.cs loadMission() sets both 0 before it execs the map and passes them to setHudMapViewOffset() after it
    out.append('$server::HudMapViewOffsetX = ' + num_text(get(spec, 'hud_map_offset_x', 0)) + ';')
    out.append('$server::HudMapViewOffsetY = ' + num_text(get(spec, 'hud_map_offset_y', 0)) + ';')


KINDS.append('swarm_map')
KIND_KEYS['swarm_map'] = SWARM_KEYS
KIND_CHECK['swarm_map'] = check_swarm
KIND_BUILD['swarm_map'] = build_swarm
KIND_LIBRARIES['swarm_map'] = ['swarmStdLib.cs', 'movingSwarmStdLib.cs']
# ==== kind swarm_map: end ====

# ==== kind overrun_convoy_map: start ====
# Overrun Convoy (ovcStdlib.cs 1.0.1, by dolf, with code from [OF] Pincushion's OVStdLib.cs): the shape of the seven
# maps of OverRunConvoy.zip. Each is a stock DM map script with its setDefaultMissionOptions() taken out (the library
# sets TeamPlay and the teams at its top level, ovcStdlib.cs:97-111) and these added: $numRocks and $rock1..N before the
# exec lines, exec("ovcStdlib.cs") as the last exec, OCVonMissionStart() in onMissionStart(), and $OVattackerTech,
# $OVconvoyTech and OVConMissionLoad() in onMissionLoad() (OVC_Avalanche.cs, OVC_Fog.cs, OVC_Cybrid_Setback.cs,
# OVC_siberia.cs; ovconvoy.cs by Dolf Kooz). The stock terrain handlers two maps keep (the water towers of
# ovc_City_on_the_Edge.cs, Buddha and Door1 of OVC_Terran_Conquest.cs) are not offered: they belong to one .mis each.
OVC_LIB = 'ovcStdlib.cs'
OVC_KEYS = ['ai_to_human_ratio', 'attacker_tech', 'convoy_tech', 'extra_ai', 'mission_name', 'music', 'planet_sound',
            'rocks']
OVC_TECH_WHY = ' (the maps\' comment: "1 = Cybrid, 2 = Human, 3 = mixed")'
# ovcStdlib.cs's own instruction lines (ovcStdlib.cs:18-36, the blank comment lines left out), quoted in the head
OVC_SAYS = ['// create the drop group DropPointGroup2 near the pad and start nav',
            '// create a zen pad and trigger, name them:',
            '// trigger ->  $OVCtriggerText = "MissionGroup/Starter";',
            '// zenpad ->   $OVCzenPadText  = "MissionGroup/StarterPad";',
            '// Create a nav point for the start and the end',
            '//  start nav point -> $StartNavText = "MissionGroup/startNavPoint";',
            '//  end nav Point   -> $endNav = "MissionGroup/endNavPoint";',
            '// Create the 4 paths the convoy would take',
            '//   $transportPath1  = "MissionGroup/TankPath1" ;',
            '//   $transportPath2  = "MissionGroup/TankPath2" ;',
            '//   $transportPath3  = "MissionGroup/TankPath3" ;',
            '//   $transportPath4  = "MissionGroup/TankPath4" ;']
# this tool's line, put under the first of OVC_SAYS: that instruction names the blue team's group, and the library makes
# every player yellow. Yellow drops at DropPointGroup1, blue at DropPointGroup2 [E, 1.004]; Red against Yellow in stock
# WAR_Martian_Standoff.mis, which holds only the groups 1 and 3
OVC_DROP_NOTE = '// (This tool: the players are yellow, whose group is DropPointGroup1. Use that name, not DropPointGroup2.)'


def ovc_shape_name(s):
    """A shape file name as the stock RegisterObjects.cs names a StaticShape ("xSnowRock1.dts"): letters, digits and _,
    then .dts in any case."""
    if len(s) <= 4 or not ends_with_ci(s, '.dts'):
        return False
    return name_chars_ok(s[0:len(s) - 4], '')


def ovc_blank(s):
    """True when the text is empty or only spaces (plain() has already refused tabs and line ends)."""
    i = 0
    while i < len(s):
        if s[i] != ' ':
            return False
        i += 1
    return True


def check_overrun_convoy_map(c, spec, facts, exe):
    # $missionName: OVConMissionLoad() writes it at the start of the rules (setGameInfo, ovcStdlib.cs:155-164), and
    # stock DMstdLib.cs's setRules() reads it when the library is exec'd; the maps write a title, not the file name
    # ("Cybrid Setback", "DM_Avalanche", "OV_Convoy")
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None and ovc_blank(name):
        c.err('mission_name', 'must not be empty or only spaces (it opens the rules text: OVConMissionLoad() in '
              'ovcStdlib.cs)')
    # the maps' comment, "AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed."; dropConvoy() makes the middle convoy
    # vehicles only for "1", "2" or "3" (ovcStdlib.cs:904-920)
    check_whole(c, spec, 'attacker_tech', 1, 1, 3, OVC_TECH_WHY)
    check_whole(c, spec, 'convoy_tech', 2, 1, 3, OVC_TECH_WHY)
    # "library Variables - can be modified for each mission" (ovcStdlib.cs:48); checkAICount() drops
    # (players * $AItoHumanRatio) + $extraAI attackers (ovcStdlib.cs:1115-1117)
    ratio = check_whole(c, spec, 'ai_to_human_ratio', 2, 0, BIG, '')
    extra = check_whole(c, spec, 'extra_ai', 3, 0, BIG, '')
    if ratio is not None and extra is not None and ratio == 0 and extra == 0:
        c.err('extra_ai', 'with "ai_to_human_ratio" 0 too, checkAICount() in ovcStdlib.cs never drops an attacker')
    # makeRocks() schedules placeRocks($rockN) for a random N from 1 to $numRocks, and placeRocks() makes
    # newObject("Rock", StaticShape, $rockN) (ovcStdlib.cs:1444-1473): each $rockN is a shape file name
    if 'rocks' in spec:
        r = spec['rocks']
        if not is_list(r):
            c.err('rocks', 'must be a list of shape file names (may be empty)')
        else:
            i = 0
            while i < len(r):
                if not is_str(r[i]) or not plain(r[i]) or not ovc_shape_name(r[i]):
                    c.err('rocks', 'item ' + str(i + 1) + ' is not a shape file name: letters, digits and _, then .dts '
                          '(the maps\' xSnowRock1.dts, xMarsrock1.dts; stock RegisterObjects.cs lists the shapes)')
                i += 1
    # every one of the seven maps has cdAudioCycle(...) in its onMissionLoad()
    if not ('music' in spec):
        c.err('music', 'is required: a list of at least one track name (every Overrun Convoy map has one)')
    else:
        m = spec['music']
        if not is_list(m) or len(m) < 1:
            c.err('music', 'must be a list of at least one track name')
        else:
            i = 0
            while i < len(m):
                t = m[i]
                found = False
                if is_str(t) and plain(t):
                    j = 0
                    while j < len(facts['cd_tracks']):
                        if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                            found = True
                        j += 1
                if not found:
                    music_unknown(c, 'music', i, t, facts)
                i += 1
    check_planet_sound(c, spec, facts, '', False)


def build_overrun_convoy_map(spec, facts, out):
    library_head(facts, OVC_LIB, out)
    out.append('//')
    out.append('// Overrun Convoy map script. Save it beside the map\'s .mis, under the same name.')
    # ovcStdlib.cs:97-111 sets these at its top level; the server config of OverRunConvoy.zip
    # (Server_overrun_Convoy.cs) sets TeamPlay TRUE with Yellow and Blue
    out.append('// A dedicated server keeps its config\'s TeamPlay and teams: set TeamPlay TRUE with Yellow and Blue there.')
    out.append('// ' + OVC_LIB + ' says:')
    i = 0
    while i < len(OVC_SAYS):
        out.append(OVC_SAYS[i])
        if i == 0:
            out.append(OVC_DROP_NOTE)
        i += 1
    out.append('')
    out.append('$missionName = "' + spec['mission_name'] + '";')         # every map; read by OVConMissionLoad()
    out.append('')
    rocks = get(spec, 'rocks', [])
    i = 0
    while i < len(rocks):                                                # OVC_Avalanche.cs, OVC_siberia.cs
        out.append('$rock' + str(i + 1) + ' = "' + rocks[i] + '";')
        i += 1
    # always written: the library never sets it, and a global survives a mission change (OVC_Fog.cs: $numRocks = 0;)
    out.append('$numRocks = ' + str(len(rocks)) + ';')
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                          # every map
    out.append('exec("DMstdLib.cs");')                                   # six of the seven maps
    out.append('exec("' + OVC_LIB + '");')                               # every map, the last exec
    if ('ai_to_human_ratio' in spec) or ('extra_ai' in spec):
        # ovcStdlib.cs:60-61, "move to the main CS script if they need to be modified": its own lines, after the exec
        # (before it they would be set again by the library's top level, ovcStdlib.cs:54, :94)
        out.append('')
        if 'ai_to_human_ratio' in spec:
            out.append('// e.g.; a setting of 2 would give 2 AI for each human player')     # ovcStdlib.cs:53-54
            out.append('$AItoHumanRatio = ' + num_text(spec['ai_to_human_ratio']) + ';')
        if 'extra_ai' in spec:
            out.append('// extra AI, more than the ratio')                                  # ovcStdlib.cs:93-94
            out.append('$extraAI = ' + num_text(spec['extra_ai']) + ';')
    out.append('')
    out.append('function onMissionStart()')                              # OVC_Avalanche.cs, OVC_siberia.cs
    out.append('{')
    if 'planet_sound' in spec:
        out.append('   ' + spec['planet_sound'] + 'Sounds();')          # missionStdLib.cs defines them
    out.append('   OCVonMissionStart();')                                # ovcStdlib.cs:144-150
    out.append('}')
    m = spec['music']
    quoted = []
    i = 0
    while i < len(m):
        quoted.append('"' + m[i] + '"')
        i += 1
    out.append('')
    out.append('function onMissionLoad()')                               # OVC_Cybrid_Setback.cs
    out.append('{')
    out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')
    out.append('')
    out.append('// AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.')     # every map
    out.append('   $OVattackerTech = ' + num_text(get(spec, 'attacker_tech', 1)) + ';')
    out.append('   $OVconvoyTech = ' + num_text(get(spec, 'convoy_tech', 2)) + ';')
    out.append('')
    out.append('   OVConMissionLoad();')                                 # ovcStdlib.cs:144-189
    out.append('}')


KINDS.append('overrun_convoy_map')
KIND_KEYS['overrun_convoy_map'] = OVC_KEYS
KIND_CHECK['overrun_convoy_map'] = check_overrun_convoy_map
KIND_BUILD['overrun_convoy_map'] = build_overrun_convoy_map
KIND_LIBRARIES['overrun_convoy_map'] = [OVC_LIB]
# ==== kind overrun_convoy_map: end ====

# ==== kind mercs_sandd_map: start ====
# A Seek and Destroy map of the community mod Mercenaries, Inc. (Orogogus), on its library MI_SandD_StdLib.cs. All ten
# maps of the mod that exec it are one shape, 18-19 lines (MI_Pluto_1a_SandD.cs, MI_Mars_3_SandD.cs, MI_Earth_2a_SandD.cs
# and their b/c variants): $missionName, $MissionCycling::Stage0 = its lobby, $MIminDistance and $MImaxDistance, an
# onMissionStart() with one planet sound, and exec("MI_SandD_StdLib.cs") last. The library defines the map's other
# callbacks (setDefaultMissionOptions, onMissionLoad, player::onAdd/onRemove, vehicle::OnAdd/OnDestroyed), so the kind
# writes none of them, and no music (no map of the mod has an onMissionLoad of its own: the library's is the mission's).
MERCS_KEYS = ['lobby', 'location', 'location_comment', 'map_name', 'max_distance', 'min_distance', 'planet_sound']
MERCS_LIB = 'MI_SandD_StdLib.cs'
# the library's onMissionLoad() defaults (MI_SandD_StdLib.cs 0.2.2: if($MIminDistance == "") $MIminDistance = 1000;
# ... $MImaxDistance = 1500;), the values of nine of the ten maps
MERCS_MIN_DEFAULT = 1000
MERCS_MAX_DEFAULT = 1500


def check_mercs_name(c, spec, key, facts, what, stock):
    """A mission's file name (the map, or the lobby its Stage0 names): letters, digits and _, not a stock map's.
    what: what the name is, for the message; stock: why a stock map's name is refused."""
    v = check_text(c, spec, key, None, True, True)
    if v is None:
        return None
    if len(v) == 0:
        c.err(key, 'must not be empty')
        return None
    if not name_chars_ok(v, ''):
        c.err(key, 'must be letters, digits and _ only (it is the file name of ' + what + ')')
        return None
    if find_stock_map(facts, v) is not None:
        c.err(key, '"' + v + '" is a stock map: ' + stock)
        return None
    return v


def check_mercs_sandd_map(c, spec, facts, exe):
    name = check_mercs_name(c, spec, 'map_name', facts, 'the map\'s .cs and .mis',
                            'a loose .cs of that name would replace the stock map\'s script. Give the map a name of its own')
    # the lobby is checked as a file name only: a name that is no lobby of MercsIncLobbyList.cs passes
    lobby = check_mercs_name(c, spec, 'lobby', facts, 'the lobby\'s mission',
                             'a stock map is no Mercenaries, Inc. lobby (MercsIncLobbyList.cs lists the mod\'s lobbies)')
    if name is not None and lobby is not None and lower_ascii(name) == lower_ascii(lobby):
        # the map's Stage0 sends the server back to its lobby when the mission ends; naming itself, it never goes back
        c.err('lobby', 'must name the lobby, not the map itself (the map sends the server back to the lobby when the '
              'mission ends)')
    loc = check_text(c, spec, 'location', None, True, True)
    if loc is not None:
        # the name a player sees for the mission: refused when it holds no character but spaces
        i = 0
        while i < len(loc) and loc[i] == ' ':
            i = i + 1
        if i == len(loc):
            c.err('location', 'must not be empty or only spaces')
    check_text(c, spec, 'location_comment', None, False, False)
    # 1 or more: Mercs::moveMarker starts with %distance = 0 and loops while(%distance < $MIminDistance || ...); with a
    # min of 0 the loop never runs and %x2/%y2 stay unset, so setPosition($marker, %x2, %y2, ...) gets no place; and
    # onMissionLoad() puts its default in for a value that == ""
    why = (' (MI_SandD_StdLib.cs: with 0, the loop in Mercs::moveMarker never runs and the enemies get no place; '
           'onMissionLoad() takes "" as unset)')
    lo = check_whole(c, spec, 'min_distance', MERCS_MIN_DEFAULT, 1, BIG, why)
    hi = check_whole(c, spec, 'max_distance', MERCS_MAX_DEFAULT, 1, BIG, why)
    if lo is not None and hi is not None:
        # Mercs::moveMarker: while(%distance < $MIminDistance || %distance > $MImaxDistance) draws points until one is
        # between the two; with min above max none is, and the loop never ends (the server hangs)
        if lo > hi:
            c.err('min_distance', 'must not be more than max_distance: MI_SandD_StdLib.cs (Mercs::moveMarker) then '
                  'looks for a place for the enemies without end, and the server hangs')
        elif lo == hi:
            c.warn('min_distance', 'equals max_distance: MI_SandD_StdLib.cs (Mercs::moveMarker) then needs a point '
                   'at exactly that distance from the first player, which its random draws almost never give: the '
                   'server can hang')
    check_planet_sound(c, spec, facts, '', False)


def build_mercs_sandd_map(spec, facts, out):
    name = spec['map_name']
    library_head(facts, MERCS_LIB, out)
    # the library's text holds no version, author or date (line 1 is an exec): the author and the version are quoted
    # from the mod's other files
    out.append('// The mod, Mercenaries, Inc., is by Orogogus')
    out.append('// (its lobby scripts, e.g. MercsIncPlutoA.cs: "AUTHORS:    Orogogus"); the copy is the one of')
    out.append('// mercs_0_2_2.zip (MercsInc_WhatsNew.txt: "7/11/01 v0.2.2"). That copy reads $MIminDistance and')
    out.append('// $MImaxDistance; the copies before it set them and never read them (MercsInc_WhatsNew.txt,')
    out.append('// 7/12/01: "weren\'t really working before").')
    out.append('//')
    out.append('// Mercenaries, Inc. Seek and Destroy map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
    out.append('// The mod runs it only from a lobby: list "' + name + '" in the mission template the lobby\'s script')
    out.append('// execs, as MercsIncMissionTemplatePlutoA.cs lists MI_Pluto_1a_SandD (%MImisTemplate[n], its')
    out.append('// Location, %MImisTemplateType[n] = "Seek and Destroy", parameters and pay), and the lobby')
    out.append('// ' + spec['lobby'] + ' in MercsIncLobbyList.cs, the file that "lists all available lobbies" (MercsInc_WhatsNew.txt).')
    out.append('')
    line = '$missionName = "' + spec['location'] + '";'                     # MI_Pluto_1a_SandD.cs, every map of the mod
    if 'location_comment' in spec:
        line = line + '  // ' + spec['location_comment']                     # MI_Pluto_1a_SandD.cs: // DM_Fear_In_Isolation, Nighttime
    out.append(line)
    out.append('$MissionCycling::Stage0 = "' + spec['lobby'] + '";')            # MI_Pluto_1a_SandD.cs: back to its lobby
    out.append('')
    # MI_Pluto_1a_SandD.cs (2000/2500; the other nine maps 1000/1500), at the top level before the exec. Written always:
    # nothing clears them when a mission ends, so a map without them keeps the last map's values
    out.append('// Mercs::moveMarker places each enemy battle group\'s marker between these distances from player 0\'s')
    out.append('// vehicle; each vehicle of the group then goes 50 to 150 from the marker (MI_SandD_StdLib.cs)')
    out.append('$MIminDistance = ' + num_text(get(spec, 'min_distance', MERCS_MIN_DEFAULT)) + ';')
    out.append('$MImaxDistance = ' + num_text(get(spec, 'max_distance', MERCS_MAX_DEFAULT)) + ';')
    if 'planet_sound' in spec:
        out.append('')
        out.append('function onMissionStart()')                                 # MI_Mars_3_SandD.cs: MarsSounds();
        out.append('{')
        out.append('  ' + spec['planet_sound'] + 'Sounds();')                   # stock missionStdLib.cs defines them
        out.append('}')
    out.append('')
    out.append('exec("' + MERCS_LIB + '");')                                   # the last line of every map of the mod


KINDS.append('mercs_sandd_map')
KIND_KEYS['mercs_sandd_map'] = MERCS_KEYS
KIND_CHECK['mercs_sandd_map'] = check_mercs_sandd_map
KIND_BUILD['mercs_sandd_map'] = build_mercs_sandd_map
KIND_LIBRARIES['mercs_sandd_map'] = [MERCS_LIB]
# ==== kind mercs_sandd_map: end ====

# ==== kind paintball_map: start ====
# Paintball (PB): a deathmatch map whose script execs the community library PBstdLib.cs (by :e: PyRo; "PB was created
# by MaNiaK", PB Readme.txt) after DMstdLib.cs. Two forms: "minimal", the readme's ("All you do under
# exec("DMstdLib.cs"); is add exec("PBstdLib.cs); and you are set"): $missionName and the three exec() lines, the
# library's own setDefaultMissionOptions(), onMissionStart(), onMissionLoad() and vehicle::onAttacked() in effect; and
# "full", the form of PB_Indoor_Arena.cs: the same with the library's setDefaultMissionOptions() copied (TeamPlay as
# a value: PB_MaNiaK_City.cs writes true), onMissionStart() with marsSounds(), and onMissionLoad() with the map's
# tracks and, as PB_Indoor_Arena.cs, the library's setGameInfo() text with the mission written in. The library's one-hit
# vehicle::onAttacked() is in effect in every map that execs it and is not copied (PB_Indoor_Arena.cs's copy is the
# same body). Not offered: the per-map player::onAdd() welcome and the water-tower structure::onDestroyed() of the
# other PB maps (see the manual).
PB_KEYS = ['download_info', 'form', 'game_info', 'mission_creator', 'mission_name', 'mission_title', 'music',
           'team_play']
PB_FULL_ONLY = ['download_info', 'game_info', 'mission_creator', 'mission_title', 'music', 'team_play']
PB_INFO_KEYS = ['download_info', 'mission_creator', 'mission_title']
PB_LIB = 'PBstdLib.cs'
# the six maps of PB pyros map.zip by :e: PyRo, as their files are named there (test_cs_gen.py checks this list
# against the corpus's record of that container): a script saved under one of these names replaces that map's own
PB_MAPS = ['PB_City_on_the_Edge', 'PB_Guardian_Walkway', 'PB_Hot_Stuff', 'PB_Indoor_Arena', 'PB_Land_Down_under',
           'PB_MaNiaK_City']


def pb_text(c, spec, key):
    """Plain text written inside "..." (the setGameInfo() text), not empty and not spaces only. Returns it, or
    None."""
    v = check_text(c, spec, key, None, False, True)
    if v is None:
        return None
    blank = True
    i = 0
    while i < len(v):
        if v[i] != ' ':
            blank = False
        i += 1
    if blank:
        c.err(key, 'must not be empty or spaces only')
        return None
    return v


def check_paintball(c, spec, facts, exe):
    form = check_enum(c, spec, 'form', ['minimal', 'full'], 'minimal')
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        if not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif lower_ascii(name).find('pb_') != 0:
            # the six maps that exec PBstdLib.cs are all named PB_... (PB pyros map.zip)
            c.err('mission_name', 'this tool names a paintball map PB_... (the prefix of the PB maps)')
        elif len(name) == 3:
            c.err('mission_name', 'needs a name after PB_')
        else:
            i = 0
            while i < len(PB_MAPS):
                if lower_ascii(PB_MAPS[i]) == lower_ascii(name):
                    c.warn('mission_name', 'is the name of one of the six PB maps by :e: PyRo (PB pyros map.zip): a '
                           'script saved under it replaces that map\'s own .cs in the multiplayer folder')
                i += 1
    if form == 'minimal':
        i = 0
        while i < len(PB_FULL_ONLY):
            if PB_FULL_ONLY[i] in spec:
                c.err(PB_FULL_ONLY[i], 'is written only with "form": "full" (the minimal form is PB Readme.txt\'s: '
                      '$missionName and the three exec() lines, the rest is PBstdLib.cs\'s)')
            i += 1
        # PBstdLib.cs:33-37, the onMissionLoad() in effect in a map that has none of its own: its setGameInfo() text
        # holds "<F2>MISSION:<F0>  $missionname" (a variable inside quotes is not replaced) and ":e: PyRo"
        c.warn('form', 'in the minimal form PBstdLib.cs writes the info screen: it names :e: PyRo as the mission\'s '
               'creator and shows the word $missionname in place of the map\'s name. For your own texts there, use '
               '"form": "full"')
    elif form == 'full':
        check_bool(c, spec, 'team_play', False)
        if not ('music' in spec):
            c.err('music', 'is required with "form": "full": the map\'s onMissionLoad() replaces PBstdLib.cs\'s, '
                  'which plays the music (PBstdLib.cs names "Purge", "Terror", "Watching")')
        else:
            m = spec['music']
            if not is_list(m) or len(m) < 1:
                c.err('music', 'must be a list of at least one track name')
            else:
                # any case, as the PB maps write them ("Newtech" in PB_Hot_Stuff.cs, "NewTech" in PB_MaNiaK_City.cs)
                i = 0
                while i < len(m):
                    t = m[i]
                    found = False
                    if is_str(t) and plain(t):
                        j = 0
                        while j < len(facts['cd_tracks']):
                            if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                                found = True
                            j += 1
                    if not found:
                        music_unknown(c, 'music', i, t, facts)
                    i += 1
        info = check_bool(c, spec, 'game_info', True)
        if info is False:
            i = 0
            while i < len(PB_INFO_KEYS):
                if PB_INFO_KEYS[i] in spec:
                    c.err(PB_INFO_KEYS[i], 'is written only with "game_info": true (it is part of the setGameInfo() '
                          'text)')
                i += 1
        elif info is True:
            pb_text(c, spec, 'mission_title')
            pb_text(c, spec, 'download_info')
            if 'mission_creator' in spec:
                pb_text(c, spec, 'mission_creator')
            elif is_str(get(spec, 'author', None)) and has_quote_or_backslash(spec['author']):
                c.err('mission_creator', 'is required when "author" holds " or \\ (the creator is written inside '
                      '"..." in the setGameInfo() text, and is "author" when not given)')
    if exe == '1000':
        c.warn('exe', 'retail 1.000\'s loadMission() never calls setAllowedItems() (stock 1.004\'s does, in stdlib.cs): '
               'on 1.000 the vehicle, weapon and component bans of PBstdLib.cs\'s setAllowedItems() do not run')


def pb_title(name):
    """The mission's name in the setGameInfo() text, from mission_name: PB_Indoor_Arena gives Indoor Arena (as
    PB_Indoor_Arena.cs writes it)."""
    out = ''
    i = 3
    while i < len(name):
        ch = name[i]
        if ch == '_':
            ch = ' '
        out += ch
        i += 1
    return out


def build_paintball(spec, facts, out):
    name = spec['mission_name']
    form = get(spec, 'form', 'minimal')
    library_head(facts, PB_LIB, out)
    out.append('//')
    out.append('// Paintball map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
    out.append('// PB Readme.txt says:')                                         # PB pyros map.zip (:e: PyRo)
    out.append('//    PB Maps are pretty simple to make expecially with the PBstdLib.cs file. All you do under')
    out.append('//    exec("DMstdLib.cs"); is add exec("PBstdLib.cs); and you are set. If you wish to make')
    out.append('//    PB maps that is all it takes is adding that to your script.')
    # the readme's own exec line, quoted as it stands, has no quote after .cs: copied, it is a syntax error
    out.append('// (The readme\'s second exec lacks the quote after .cs. Write exec("PBstdLib.cs"); as below.)')
    out.append('// PBstdLib.cs says (over its setAllowedItems()):')                 # PBstdLib.cs:44-45
    out.append('//    This is to allow certain weapons only. It is very useful in banning waeapons and components that cause lag')
    out.append('//    it is useful because you dont have to set it in the Server Setup part you just make your server and they are banned.')
    if get(spec, 'exe', '1004') == '1000':
        out.append('// Retail 1.000\'s loadMission() never calls setAllowedItems(): on 1.000 its vehicle, weapon and')
        out.append('// component bans do not run.')
    else:
        # stock 1.004 stdlib.cs: setAllowedItems(); then exec( strcat( %mission, ".cs" ) ); the Create Game screen of a
        # hosted game execs the map's script when the map is picked [E, retail 1.000 and 1.004]
        out.append('// On a dedicated server the bans start with the mission after the first PB map: stdlib.cs calls')
        out.append('// setAllowedItems() before it execs a map\'s script. In a hosted game they should start with the')
        out.append('// first map: the Create Game screen execs the script when the map is picked (read in the game\'s')
        out.append('// program, not tried). They stay until a file defines setAllowedItems() again.')
    # PBstdLib.cs:39-42; stdlib.cs deletes the vehicle:: callbacks at each loadMission(), the library defines it again
    out.append('// PBstdLib.cs\'s vehicle::onAttacked() (healObject(%attacked, -50000);) is in effect in this map.')
    team_play = get(spec, 'team_play', False) is True
    if form == 'full' and team_play:
        out.append('// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and the teams')
        out.append('// red and blue in its config.')
    out.append('')
    out.append('$missionName = "' + name + '";')                                # PB_Indoor_Arena.cs and the five other PB maps
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                                 # all six PB maps; PB Readme.txt
    out.append('exec("DMstdLib.cs");')
    out.append('exec("PBstdLib.cs");')
    if form != 'full':
        return
    # PB_Indoor_Arena.cs: PBstdLib.cs:9-26 copied (TeamPlay true in PB_MaNiaK_City.cs), indented with spaces
    out.append('')
    out.append('function setDefaultMissionOptions()')
    out.append('{')
    out.append('   $server::TeamPlay = ' + tf_lower(team_play) + ';')
    out.append('   $server::AllowDeathmatch = true;')
    out.append('   $server::AllowTeamPlay = true;')
    out.append('')
    out.append('   // what can the client choose for a team')
    out.append('   $server::AllowTeamRed = true;')
    out.append('   $server::AllowTeamBlue = true;')
    out.append('   $server::AllowTeamYellow = false;')
    out.append('   $server::AllowTeamPurple = false;')
    out.append('')
    out.append('   // what can the server admin choose for available teams')
    out.append('   $server::disableTeamRed = false;')
    out.append('   $server::disableTeamBlue = false;')
    out.append('   $server::disableTeamYellow = true;')
    out.append('   $server::disableTeamPurple = true;')
    out.append('}')
    out.append('')
    out.append('function onMissionStart()')                                     # all six PB maps; PBstdLib.cs:28-31
    out.append('{')
    out.append('   marsSounds();')
    out.append('}')
    m = spec['music']
    quoted = []
    i = 0
    while i < len(m):
        quoted.append('"' + m[i] + '"')
        i += 1
    out.append('')
    out.append('function onMissionLoad()')                                      # all six PB maps
    out.append('{')
    out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')
    if get(spec, 'game_info', True) is True:
        # PBstdLib.cs:35's text, with the mission's name written in where the library writes $missionname, as
        # PB_Indoor_Arena.cs:38 does; the creator and the download line are the map's
        creator = get(spec, 'mission_creator', spec['author'])
        title = get(spec, 'mission_title', pb_title(name))
        text = ('<F2>GAME TYPE:<F0>  Paintball\\n\\n<F2>MISSION:<F0>  ' + title + '\\n\\n<F2>MISSION CREATOR:<F0> ' +
                creator + ' \\n\\n<F2>RULES:<F0>\\n\\n 1. No seeking weapons of any kind this includes mines.\\n 2. Try '
                'to keep it fair.\\n 3. Try to keep from doing Kamakazi kills \\n <F0>')
        if 'download_info' in spec:
            text = text + '\\n\\n<F2>DOWNLOAD INFO:<F0>\\n\\n' + spec['download_info']
        out.append('   setGameInfo("' + text + '");')
    out.append('}')


KINDS.append('paintball_map')
KIND_KEYS['paintball_map'] = PB_KEYS
KIND_CHECK['paintball_map'] = check_paintball
KIND_BUILD['paintball_map'] = build_paintball
KIND_LIBRARIES['paintball_map'] = [PB_LIB]
# ==== kind paintball_map: end ====

# ==== kind cnh_map: start ====
# Capture and Hold: a map script for Orogogus's CnHStdLib.cs v1.003 (the copy beside 10 of the 11 maps that exec it:
# cnhpack.zip). The library holds the whole mode (Capture::trigger::onEnter, captureWork, giveSpoils, captureScore, the
# scoreboard, the rules text); a map gives $missionName, the two exec() lines, setDefaultMissionOptions(), one block of
# fields per trigger of script class Capture in onMissionStart(), its sounds, and its music.
CNH_KEYS = ['allow_deathmatch', 'bases', 'mission_name', 'music', 'planet_sound', 'teams', 'weather_sounds']
CNH_BASE_KEYS = ['name', 'points', 'seconds_to_hold', 'spoils', 'trigger']
CNH_TEAMS = ['yellow', 'purple']        # 10 of the 11 maps (CnH_Mercury.cs); CnH_Stonehenge.cs allows red and blue


def cnh_path(c, label, v):
    """A path of the mission's objects as getObjectId() takes it, its parts separated by one backslash, starting at
    MissionGroup (CnHStdLib.cs's header: getObjectId("MissionGroup\\\\Bases\\\\OmegaTrigger")). Returns it, or None."""
    if not is_str(v):
        c.err(label, 'must be a path of the mission\'s objects, such as MissionGroup\\B1\\trigger')
        return None
    # getObjectId() takes "MissionGroup/..." too (stock maps); this tool writes the one form of the 11 Capture and
    # Hold maps and of the library's header, the backslash, so that a path reads as in them
    if not plain(v) or v.find('"') >= 0:
        c.err(label, 'must be plain text without ": the names of the mission\'s groups and objects with one \\ '
              'between them, such as MissionGroup\\B1\\trigger' + bad_char(v, False))
        return None
    if v.find('/') >= 0:
        c.err(label, 'is written with \\ between the names, as the Capture and Hold maps write it (CnH_Mercury.cs: '
              '"MissionGroup\\\\B1\\\\trigger"): write \\ in place of /')
        return None
    if lower_ascii(v).find('missiongroup\\') != 0:
        c.err(label, '"' + v + '" must start with MissionGroup\\ (CnHStdLib.cs: getObjectId("MissionGroup\\\\Bases'
              '\\\\OmegaTrigger"))')
        return None
    if v.find('\\\\') >= 0 or v[len(v) - 1] == '\\':
        c.err(label, '"' + v + '" has an empty name in it: write one \\ between two names (in a JSON file "\\\\")')
        return None
    return v


def cnh_script_path(v):
    """The path as the script writes it inside "...": each \\ doubled (CnH_Mercury.cs: "MissionGroup\\\\B1\\\\trigger")."""
    out = ''
    i = 0
    while i < len(v):
        if v[i] == '\\':
            out += '\\\\'
        else:
            out += v[i]
        i += 1
    return out


def cnh_has_text(s):
    """True when the text holds a character other than a space."""
    i = 0
    while i < len(s):
        if s[i] != ' ':
            return True
        i += 1
    return False


def mode_check_sounds(c, spec, facts, exe, weather_key, heard):
    """music, planet_sound and weather_sounds of a game mode's map. weather_key and heard: as in warn_silent()."""
    # music: the check of map_script, run on that key alone, so that the messages are the same
    sub = {'game_type': 'tdm', 'mission_name': 'TDM_Parts'}
    if 'music' in spec:
        sub['music'] = spec['music']
    c2 = Checker()
    check_map(c2, sub, facts, exe)
    i = 0
    while i < len(c2.errors):
        c.errors.append(c2.errors[i])
        i += 1
    i = 0
    while i < len(c2.warnings):         # a track stock 1.004 does not register is warned (music_unknown())
        c.warnings.append(c2.warnings[i])
        i += 1
    check_planet_sound(c, spec, facts, weather_key, heard)
    if 'weather_sounds' in spec:
        # CnH_Battlefield_Earth_2.cs: temperateSounds(); stormSounds(); windSounds(); (two weather sounds)
        ws = spec['weather_sounds']
        names = sorted_keys(facts['weather_sounds'])
        if not is_list(ws) or len(ws) < 1:
            c.err('weather_sounds', 'must be a list of at least one of: ' + ', '.join(names))
        else:
            seen = []
            i = 0
            while i < len(ws):
                w = ws[i]
                if is_str(w) and contains(names, w):
                    if contains(seen, w):
                        c.err('weather_sounds', '"' + w + '" is named twice')
                    seen.append(w)
                elif is_str(w) and plain(w) and contains(names, lower_ascii(w)):
                    c.err('weather_sounds', '"' + w + '" must be written "' + lower_ascii(w) + '" (the case matters)')
                else:
                    c.err('weather_sounds', 'item ' + str(i + 1) + ' is not one of: ' + ', '.join(names))
                i += 1


def mode_options(facts, gt, name, teams, allow_dm):
    """setDefaultMissionOptions() as map_script writes it for a deathmatch or team deathmatch map, and its head line for a
    dedicated server: [the line, the function's lines]."""
    sub = {'game_type': gt, 'mission_name': name, 'teams': teams}
    if gt == 'tdm':
        sub['allow_deathmatch'] = allow_dm
    made = []
    build_map(sub, facts, made)
    server_line = ''
    options = []
    inside = False
    i = 0
    while i < len(made):
        if made[i].find('// A dedicated server') == 0:
            server_line = made[i]
        if made[i] == 'function setDefaultMissionOptions()':
            inside = True
        if inside:
            options.append(made[i])
            if made[i] == '}':
                inside = False
        i += 1
    return [server_line, options]


def check_cnh(c, spec, facts, exe):
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        if not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif lower_ascii(name).find('cnh_') != 0:
            c.err('mission_name', 'this tool names a Capture and Hold map CnH_... (the prefix of every map that execs '
                  'CnHStdLib.cs)')
        elif len(name) == 4:
            c.err('mission_name', 'needs a name after CnH_')
    # 2 to 4 teams: the library scores the four team ids (getTeamScore(1), (2), (4), (8); vehicle::onAdd names the
    # four colours); the maps allow two. A team mode: a single team would have nobody to take a base from
    check_teams(c, spec, 'teams', CNH_TEAMS, 2, ' (Capture and Hold is played by teams)')
    check_bool(c, spec, 'allow_deathmatch', True)
    mode_check_sounds(c, spec, facts, exe, 'weather_sounds', 'weather_sounds' in spec)
    if not ('bases' in spec):
        c.err('bases', 'is required: one base for each trigger of script class Capture in the mission')
        return
    bases = spec['bases']
    if not is_list(bases) or len(bases) < 1:
        c.err('bases', 'must be a list of at least one base, one for each trigger of script class Capture in the mission')
        return
    triggers = []
    i = 0
    while i < len(bases):
        b = bases[i]
        at = 'bases item ' + str(i + 1)
        if not is_obj(b):
            c.err(at, 'must be an object with the keys ' + ', '.join(CNH_BASE_KEYS))
            i += 1
            continue
        check_keys(c, b, CNH_BASE_KEYS, at + '.')
        if not ('trigger' in b):
            c.err(at + '.trigger', 'is required: the path of the base\'s trigger, such as MissionGroup\\B1\\trigger')
        else:
            t = cnh_path(c, at + '.trigger', b['trigger'])
            if t is not None:
                if contains(triggers, lower_ascii(t)):
                    # two blocks on one object: the later block's fields replace the earlier's
                    c.err(at + '.trigger', '"' + t + '" is the trigger of an earlier base')
                triggers.append(lower_ascii(t))
        if not ('name' in b):
            c.err(at + '.name', 'is required: the base\'s name, which the library says when a team seizes it')
        else:
            n = b['name']
            if not is_str(n) or not plain(n) or has_quote_or_backslash(n):
                c.err(at + '.name', 'must be plain text without " or \\ (it is written inside "..." in the script)' + bad_char(n, False))
            elif not cnh_has_text(n):
                c.err(at + '.name', 'must not be empty or only spaces (the library says it: "... seizes NAME for ...")')
        check_whole(c, b, 'points', 10, 0, BIG, '', at + '.')
        # captureScore(): "%capturedPad.heldFor++;" then "if(%capturedPad.heldFor == %capturedPad.secondsToHold)"
        check_whole(c, b, 'seconds_to_hold', 60, 1, BIG, ' (CnHStdLib.cs counts the seconds held by 1 and scores when '
                    'the count equals it)', at + '.')
        if 'spoils' in b:
            sp = b['spoils']
            if not is_list(sp):
                c.err(at + '.spoils', 'must be a list of paths of the objects the base gives to the team that seizes it')
            else:
                # a spoil named twice, or under two bases, is not refused: giveSpoils() only gives it to the
                # seizing team again (CnHStdLib.cs: setTeam(), order(... Shutdown, false) for each item)
                j = 0
                while j < len(sp):
                    cnh_path(c, at + '.spoils item ' + str(j + 1), sp[j])
                    j += 1
        i += 1


def build_cnh(spec, facts, out):
    name = spec['mission_name']
    teams = get(spec, 'teams', CNH_TEAMS)
    # map_script's team deathmatch form gives setDefaultMissionOptions() (TeamPlay true, AllowDeathmatch, AllowTeamPlay
    # true, AllowTeam..., disableTeam... the opposite when fewer than four teams): the form of every CnH map
    # (CnH_Mercury.cs), and its line for a dedicated server
    made = mode_options(facts, 'tdm', name, teams, get(spec, 'allow_deathmatch', True))
    library_head(facts, 'CnHStdLib.cs', out)
    out.append('// CnHStdLib.cs says:')                       # 778d509c, lines 30-36 (line 30's trailing space left out)
    out.append('// In the .cs file for your map, you must include a line to run this file, i.e.')
    out.append('//')
    out.append('// exec("CnHStdLib.cs");')
    out.append('//')
    out.append('// and also you must specify the paths of the various pad triggers.  These must')
    out.append('// have a script class of Capture, and the path specification should follow')
    out.append('// this format:')
    out.append('//')
    out.append('// That format is the onMissionStart() below: one block for each such trigger.')
    out.append('// Capture and Hold map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
    out.append(made[0])
    out.append('')
    cnh_script(spec, made[1], [], out)


def cnh_script(spec, options, more, out):
    """A Capture and Hold map's script below its head. options: setDefaultMissionOptions(); more: lines that stand below the
    exec() lines (mode_on_stock_map)."""
    out.append('$missionName = "' + spec['mission_name'] + '";')   # CnH_Mercury.cs: before the exec, which builds the rules text
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                # CnH_Mercury.cs, every CnH map: this order
    out.append('exec("CnHStdLib.cs");')
    out.append('')
    i = 0
    while i < len(more):
        out.append(more[i])
        i += 1
    i = 0
    while i < len(options):
        out.append(options[i])
        i += 1
    out.append('')
    out.append('function onMissionStart()')                    # CnHStdLib.cs's header: the blocks in onMissionStart()
    out.append('{')
    bases = spec['bases']
    i = 0
    while i < len(bases):
        b = bases[i]
        v = '  %capture' + str(i + 1)
        spoils = get(b, 'spoils', [])
        if i > 0:
            out.append('')
        # the fields in the order of CnH_Mercury.cs and CnH_Battlefield_Earth_2.cs; a cnh_map's timeToCapture 5, zen 1 and the four
        # 0 state fields as in all 41 blocks of the 11 maps ("The following should all be set to 0": the header)
        out.append(v + ' = getObjectId("' + cnh_script_path(b['trigger']) + '");')
        out.append(v + '.timeToCapture = 5;')
        out.append(v + '.timeCounted = 0;')
        out.append(v + '.lastVehicle = 0;')
        out.append(v + '.owner = 0;')
        out.append(v + '.secondsToHold = ' + num_text(get(b, 'seconds_to_hold', 60)) + ';')
        out.append(v + '.heldFor = 0;')
        out.append(v + '.name = "' + b['name'] + '";')
        out.append(v + '.points = ' + num_text(get(b, 'points', 10)) + ';')
        out.append(v + '.zen = ' + num_text(get(b, 'zen', 1)) + ';')    # 0 only from mode_on_stock_map: no spec key
        out.append(v + '.spoils = ' + str(len(spoils)) + ';')    # the list's length: giveSpoils() loops 0 to .spoils - 1
        j = 0
        while j < len(spoils):
            out.append(v + '.spoil[' + str(j) + '] = "' + cnh_script_path(spoils[j]) + '";')
            j += 1
        i += 1
    sounds = []
    if 'planet_sound' in spec:
        sounds.append('  ' + spec['planet_sound'] + 'Sounds();')   # CnH_Battlefield_Earth_2.cs: temperateSounds();
    if 'weather_sounds' in spec:
        ws = spec['weather_sounds']
        i = 0
        while i < len(ws):
            sounds.append('  ' + ws[i] + 'Sounds();')               # then stormSounds(); windSounds();
            i += 1
    if len(sounds) > 0:
        out.append('')
        i = 0
        while i < len(sounds):
            out.append(sounds[i])
            i += 1
    out.append('}')
    if 'music' in spec:
        m = spec['music']
        quoted = []
        i = 0
        while i < len(m):
            quoted.append('"' + m[i] + '"')
            i += 1
        out.append('')
        out.append('function onMissionLoad()')                  # CnH_Mercury.cs: cdAudioCycle("CloudBurst", "Newtech", "Mechsoul");
        out.append('{')
        out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')
        out.append('}')


KINDS.append('cnh_map')
KIND_KEYS['cnh_map'] = CNH_KEYS
KIND_CHECK['cnh_map'] = check_cnh
KIND_BUILD['cnh_map'] = build_cnh
KIND_LIBRARIES['cnh_map'] = ['CnHStdLib.cs']
# ==== kind cnh_map: end ====

# ==== kind nasherc_map: start ====
# NASHERC racing: a map script on Com. Sentinal [M.I.B.]'s NASHERCstdLib.cs 2.0, in the form of the 55 maps of the
# M.I.B. Map Packs and the NASHERC Racing Fan Pack that hold no code of their own (RACE_WC_Atlanta.cs by Gen. Deathrow
# [M.I.B.] and the other 54: Atlanta, Bristol, Charlotte, Crater, Daytona, LA, Martinsville, New York, Sears Point,
# Talladega, Texas, five series each). The library holds the whole race (5 laps, two checkpoints, the start gates, the
# series' limits); a map sets its values after the exec() and fills the library's hooks.
NA_KEYS = ['checkpoint1', 'checkpoint2', 'download_message', 'file_name', 'mission_creator', 'music', 'series',
           'sounds', 'track_name']
# the five series NASHERCstdLib.cs recognises (its comment, "1.  "Winston Cup" & "WC" ..."; setDefaultMissionOptions()
# and setDefaultMissionItems() test $Series against exactly these names), each with its abbreviation
NA_SERIES = [['Winston Cup', 'WC'], ['Busch', 'BSH'], ['Seeker', 'SK'], ['Craftsman Tank', 'TK'], ['Goad/Talon', 'GT']]
NA_POINT = ['x', 'y', 'z', 'rot']          # the order of each checkpoint block (NASHERCstdLib.cs, every map)
NA_POINT_WORD = {'x': 'x coordinate', 'y': 'y coordinate', 'z': 'z coordinate', 'rot': 'rotation coordinate (degrees)'}
# the line of 101 of the 116 maps (and of the library itself): its text is built from $missionCreator when it runs.
# A text of the map's own goes after its last sentence, as the 10 maps of RACE_*_FartWay.cs write theirs
# ("...cjb.net. And wuts with the sensors? I dunno you tell me =P")
NA_DOWNLOAD_HEAD = ('$downloadMessage = "You can download this & other missions made by " @ $missionCreator @ " in the '
                    '\\"MIB Map Packs\\" on the MIB Website at www.starsiegemeninblack.cjb.net.')
NA_DOWNLOAD = NA_DOWNLOAD_HEAD + '";'
# the hooks every map writes after the two that carry its sounds and music, blank ("//Blank function"), in the maps'
# order; the second group under the maps' head "Extra optional functions (for advanced scripters)"
NA_HOOKS = [['NashercPlayerOnAdd', '%player'], ['NashercPlayerOnRemove', '%player'],
            ['NashercVehicleOnAdd', '%vehicleId'], ['NashercVehicleOnAttacked', '%attacked, %attacker'],
            ['NashercVehicleOnDestroyed', '%destroyed, %destroyer']]
NA_EXTRA_HOOKS = [['NashercOnStartCountdown', ''], ['NashercOnStartRace', ''], ['NashercOnFinishRace', ''],
                  ['NashercCheckpoint1OnArrived', '%trigger, %vehicleId'],
                  ['NashercCheckpoint2OnArrived', '%trigger, %vehicleId'],
                  ['NashercFinishLineOnArrived', '%trigger, %vehicleId'],
                  ['NashercPitRoadOnEnter', '%trigger, %vehicleId'], ['NashercPitRoadOnLeave', '%trigger, %vehicleId']]
# the track-building instructions every map copies from the library (RACE_WC_Atlanta.cs's wording, trailing blanks
# left out)
NA_INSTRUCTIONS = [
    '//Making a custom NASHERC RaceTrack',
    '//------------------------------------------------------------------------------',
    '//First, make sure you filled out all of the global variables above.',
    '//',
    '//The following is instructions on how to make a custom race track in the',
    '//Starsiege Mission Editor:',
    '//',
    '//#1 - First you must have a track built that is fully enclosed and has',
    '//a pit road. Make sure that the pit road is placed so that it doesn\'t',
    '//become a short-cut. I recommend that your pit road contain 2-3 zen pads.',
    '//Make sure that your Zen pad triggers have the script class "ZenAll".',
    '//',
    '//#2 - Next, you must place certain triggers around the track.',
    '//VERY IMPORTANT: Make sure that all of the triggers in the map have',
    '//"Is Sphere" disabled. IF they DO NOT have it disabled, then errors in',
    '//lap scoring WILL occur. The following is a list of the triggers that',
    '//you need and where they must be placed in order to work correctly.',
    '//The name of each trigger refers to the script class that must be used:',
    '//',
    '//    A. - The "finishline" trigger should be placed at the start/finish line.',
    '//    B. - The "checkpoint1" trigger should be placed 1/3 of the way around',
    '//         the track.',
    '//    C. - The "checkpoint2" trigger should be placed 2/3 of the way around',
    '//         the track.',
    '//    D. - The "pitroad" trigger should be placed at the beginning of pit road.',
    '//    E. - The "exitpitroad" trigger should be placed at the end of pit road.',
    '//',
    '//#3 - Next, you must make a folder in Missiongroup called "StartGates".',
    '//Inside that folder, you must put in 2 bridges. Name one of them "StartGate"',
    '//and name the other one "BackWall". Make sure that their script class is',
    '//named this as well as their object names. Rotate the bridges so that they',
    '//become walls. Place the one called "StartGate" right before the',
    '//"finishline" trigger. Make sure that you allow enough space between the',
    '//"startGate" wall and the "finishline" trigger. Then, lower the "StartGate"',
    '//wall into the ground so that a herc can see over it. Next, place the',
    '//"BackWall" wall about 100-150 meters behind the "StartGate" wall. Leave',
    '//the "BackWall" wall high, so that nothing can see over it.',
    '//',
    '//#4 - Next, place 10 deathmatch drop points between the "StartGate" & the',
    '//"Backwall".',
    '//',
    '//#5 - Finally, get the coordinates for the checkpoint triggers & write them',
    '//in their proper location at the top of the script.',
    '//',
    '//Now, your custom NASHERC RaceTrack should work perfectly IF you followed',
    '//the directions above for making the track & filled in the global variables',
    '//at the top of the script.',
    '//------------------------------------------------------------------------------',
]


def na_decimal_ok(s):
    """A coordinate as the mission editor shows it: an optional '-', digits, and an optional '.' with digits
    ("968.682", "-114.6", "76"). Checked character by character, so that it is written exactly as given."""
    n = len(s)
    i = 0
    if i < n and s[i] == '-':
        i += 1
    start = i
    while i < n and '0' <= s[i] <= '9':
        i += 1
    if i == start:
        return False
    if i < n and s[i] == '.':
        i += 1
        start = i
        while i < n and '0' <= s[i] <= '9':
            i += 1
        if i == start:
            return False
    return i == n


def na_blank(s):
    """True when the text holds no character other than a space (an empty text included)."""
    i = 0
    while i < len(s):
        if s[i] != ' ':
            return False
        i += 1
    return True


def na_series_abbr(series):
    i = 0
    while i < len(NA_SERIES):
        if NA_SERIES[i][0] == series:
            return NA_SERIES[i][1]
        i += 1
    return None


def na_check_point(c, spec, key):
    """checkpoint1 / checkpoint2: {"x", "y", "z", "rot"}, each a decimal written as text."""
    if not (key in spec):
        c.err(key, 'is required: {"x": "...", "y": "...", "z": "...", "rot": "..."}, the checkpoint trigger\'s '
              'position and rotation in degrees, as text (NASHERCstdLib.cs: "Be sure to fill these out if you\'re '
              'making a custom track")')
        return
    v = spec[key]
    if not is_obj(v):
        c.err(key, 'must be an object with the keys x, y, z, rot')
        return
    check_keys(c, v, NA_POINT, key + '.')
    i = 0
    while i < len(NA_POINT):
        k = NA_POINT[i]
        if not (k in v):
            c.err(key + '.' + k, 'is required')
        elif not is_str(v[k]):
            # text, so that both ports write the editor's digits as they are ("96.2706"), never a number re-printed
            c.err(key + '.' + k, 'must be text, as the mission editor shows the number (e.g. "-191.844"); '
                  'the tool writes it as given')
        elif not na_decimal_ok(v[k]):
            c.err(key + '.' + k, 'must be a decimal number: an optional -, digits, and an optional . followed by '
                  'digits (e.g. "-191.844", "76")')
        i += 1


def check_nasherc(c, spec, facts, exe):
    names = []
    i = 0
    while i < len(NA_SERIES):
        names.append(NA_SERIES[i][0])
        i += 1
    series = check_enum(c, spec, 'series', names, 'Winston Cup')    # the library's own default
    fname = check_text(c, spec, 'file_name', None, True, True)
    if fname is not None:
        if not name_chars_ok(fname, ''):
            c.err('file_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif series is not None:
            # the M.I.B. Map Pack readme: "The series is designated on the maps by a secondary prefix after "RACE""
            # ("RACE_WC_Daytona"); all 116 maps are named so
            want = 'RACE_' + na_series_abbr(series) + '_'
            if lower_ascii(fname).find(lower_ascii(want)) != 0 or len(fname) == len(want):
                c.err('file_name', 'this tool names a NASHERC map ' + want + '<track> for the series ' + series +
                      ' (the M.I.B. Map Pack readme: "The series is designated on the maps by a secondary prefix '
                      'after "RACE"")')
    track = check_text(c, spec, 'track_name', None, True, True)
    if track is not None and na_blank(track):
        c.err('track_name', 'must hold a character other than a space (every player reads it in the game info and '
              'the welcome)')
    if 'mission_creator' in spec:
        mc = check_text(c, spec, 'mission_creator', None, False, True)
        if mc is not None and len(mc) == 0:
            c.err('mission_creator', 'must not be empty')
    elif 'author' in spec and is_str(spec['author']) and plain(spec['author']) and has_quote_or_backslash(spec['author']):
        c.err('mission_creator', 'is required when author holds " or \\ (without it the author is written as '
              '$missionCreator, inside "...")')
    dm = check_text(c, spec, 'download_message', None, False, True)
    if dm is not None and na_blank(dm):
        c.err('download_message', 'must hold a character other than a space: it is added after the maps\' own '
              'download message (RACE_WC_FartWay.cs\'s form); leave the key out for that message alone')
    na_check_point(c, spec, 'checkpoint1')
    na_check_point(c, spec, 'checkpoint2')
    if 'sounds' in spec:
        s = spec['sounds']
        allnames = sorted_keys(facts['planet_sounds'])
        w = sorted_keys(facts['weather_sounds'])
        i = 0
        while i < len(w):
            allnames.append(w[i])
            i += 1
        allnames.sort()
        if not is_list(s) or len(s) < 1 or len(s) > 2:
            # the maps call one or two (RACE_WC_Atlanta.cs: temperateSounds(); RACE_WC_Martinsville.cs:
            # temperateSounds(); stormSounds();)
            c.err('sounds', 'must be a list of one or two sound names, as the maps call one or two: ' +
                  ', '.join(allnames))
        else:
            seen = []
            planets = 0
            weathers = 0
            i = 0
            while i < len(s):
                t = s[i]
                if is_str(t) and contains(allnames, t):
                    if contains(seen, t):
                        c.err('sounds', '"' + t + '" is named twice')
                    elif t in facts['planet_sounds']:
                        planets += 1
                        # the weather's names are those that are no planet's: with one of them the script has a sound
                        weather = False
                        j = 0
                        while j < len(s):
                            if is_str(s[j]) and contains(w, s[j]):
                                weather = True
                            j += 1
                        warn_silent(c, 'sounds', t, facts, '', weather)
                    else:
                        weathers += 1
                    seen.append(t)
                elif is_str(t) and plain(t) and contains(allnames, lower_ascii(t)):
                    c.err('sounds', '"' + t + '" must be written "' + lower_ascii(t) + '" (the case matters)')
                else:
                    c.err('sounds', 'item ' + str(i + 1) + ' is not a sound of missionStdLib.cs: ' + ', '.join(allnames))
                i += 1
            # the maps' pairs are one planet sound and one weather sound (temperate + storm, desert + wind,
            # earthquake + titan): two of one family set up two sounds on the same object (missionStdLib.cs: every
            # planet sound on the terrain, every weather sound on terrainPal)
            if planets > 1:
                c.err('sounds', 'two planet sounds: a pair is one planet sound (' +
                      ', '.join(sorted_keys(facts['planet_sounds'])) + ') and one weather sound (' +
                      ', '.join(sorted_keys(facts['weather_sounds'])) + ')')
            if weathers > 1:
                c.err('sounds', 'two weather sounds: a pair is one planet sound (' +
                      ', '.join(sorted_keys(facts['planet_sounds'])) + ') and one weather sound (' +
                      ', '.join(sorted_keys(facts['weather_sounds'])) + ')')
    if 'music' in spec:
        m = spec['music']
        if not is_list(m) or len(m) < 1:
            c.err('music', 'must be a list of at least one track name')
        else:
            # a name is matched whatever its case and written as given: the maps write "NewTech", stock 1.004's
            # cdAudioTracks.cs registers "Newtech"
            seen = []
            i = 0
            while i < len(m):
                t = m[i]
                found = False
                if is_str(t) and plain(t):
                    j = 0
                    while j < len(facts['cd_tracks']):
                        if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                            found = True
                        j += 1
                if not found:
                    music_unknown(c, 'music', i, t, facts)
                elif contains(seen, lower_ascii(t)):
                    # no map names a track twice (their lists: CloudBurst, NewTech, Mechsoul, with Terror or without)
                    c.err('music', '"' + t + '" is named twice')
                else:
                    seen.append(lower_ascii(t))
                i += 1


def na_hook(out, name, params, body):
    out.append('')
    out.append('function ' + name + '(' + params + ')')
    out.append('{')
    i = 0
    while i < len(body):
        out.append('   ' + body[i])
        i += 1
    out.append('}')


def build_nasherc(spec, facts, out):
    fname = spec['file_name']
    series = get(spec, 'series', 'Winston Cup')
    creator = get(spec, 'mission_creator', spec['author'])
    library_head(facts, 'NASHERCstdLib.cs', out)
    out.append('//')
    out.append('// NASHERC racing map script. Save it as ' + fname + '.cs beside ' + fname + '.mis, in the')
    # the NASHERC Racing Fan Pack readme: "move all of the remaining .cs and .mis files into your Starsiege\multiplayer
    # folder. (These are the maps and scripts)"
    out.append('// multiplayer folder, with NASHERCstdLib.cs.')
    # NASHERCstdLib.cs reads $Series in setDefaultMissionOptions() and setDefaultMissionItems(), which only the Create
    # Game screen calls [E, retail 1.000 and 1.004]; stock 1.004's loadMission() calls the config's setAllowedItems()
    out.append('// On a dedicated server $Series is only text (the game info, the welcome): the Create Game')
    out.append('// screen alone runs the library\'s series limits; the server\'s config sets the allowed items.')
    out.append('')
    # the maps' own head (RACE_WC_Atlanta.cs)
    out.append('// FILENAME: ' + fname + '.cs')
    out.append('//')
    out.append('// TRACK CREATOR: ' + creator)
    out.append('//')
    out.append('// Original NASHERC Racing script created by Com. Sentinal [M.I.B.].')
    out.append('//------------------------------------------------------------------------------')
    out.append('')
    # the three libraries in this order, as all 116 maps: NASHERCstdLib.cs last, so that its definitions replace
    # DMstdLib.cs's (player::onAdd, vehicle::onAdd, the scoreboard)
    out.append('exec("multiplayerStdLib.cs");')
    out.append('exec("DMstdLib.cs");')
    out.append('exec("NASHERCstdLib.cs");')
    out.append('')
    # the values after the exec(): the library's own top-level lines set them to its defaults when it runs
    out.append('//Fill out these global variables before you make a custom race track!!!')
    out.append('//------------------------------------------------------------------------------')
    out.append('$missionName = "' + spec['track_name'] + '"; //Track Name')
    out.append('')
    out.append('//Different series allow different vehicles, weapons, components,')
    out.append('//mass limits, and tech mixing options.')
    out.append('//Keep the series name & abbreviation the same if you don\'t want')
    out.append('//to change the current restrictions.')
    out.append('//If you want to change the series, merely change the series name')
    out.append('//and abbreviation to one of the following:')
    out.append('//')
    out.append('//1.  "Winston Cup" & "WC"        //Allows Emans, Goads, Talons, & Seekers')
    out.append('//2.  "Busch" & "BSH"             //Allows Knight\'s Apocs (turbines)')
    out.append('//3.  "Seeker" & "SK"             //Allows Seekers (turbines & rockets)')
    out.append('//4.  "Craftsman Tank" & "TK"     //Allows Bolos, Preds, & Disrupters (turbines)')
    out.append('//5.  "Goad/Talon" & "GT"         //Allows Goads & Talons')
    out.append('//')
    out.append('//The script will automatically recognize the series name you chose')
    out.append('//and will use its restriction settings in the game.')
    out.append('')
    out.append('$Series = "' + series + '";  //Series name')
    out.append('$SeriesAbbreviation = "' + na_series_abbr(series) + '";  //Series Abbreviation')
    out.append('')
    out.append('//The mission creator is used in the download message and in other areas of the script.')
    out.append('//The download message is used if you have any custom message you would')
    out.append('//like to add when a player joins the game.')
    out.append('')
    out.append('$missionCreator = "' + creator + '";')
    # written again after $missionCreator in every map: the library builds its text from $missionCreator when it runs
    if 'download_message' in spec:
        out.append(NA_DOWNLOAD_HEAD + ' ' + spec['download_message'] + '";')
    else:
        out.append(NA_DOWNLOAD)
    out.append('')
    out.append('//These are the coordinates where you respawn if you die during the race.')
    out.append('//You always start at the last checkpoint you crossed.')
    out.append('//Be sure to fill these out if you\'re making a custom track.')
    out.append('//------------------------------------------------------------------------------')
    cps = ['1', '2']
    p = 0
    while p < len(cps):
        n = cps[p]
        pt = spec['checkpoint' + n]
        out.append('')
        out.append('//Checkpoint #' + n + ' coordinates')
        i = 0
        while i < len(NA_POINT):
            k = NA_POINT[i]
            gap = '  '
            if n == '1' and k == 'x':
                gap = ' '          # the library's and the maps' spacing
            out.append('$checkpoint' + n + k + ' = ' + pt[k] + ';' + gap + '//Checkpoint #' + n + ' ' + NA_POINT_WORD[k])
            i += 1
        p += 1
    out.append('')
    i = 0
    while i < len(NA_INSTRUCTIONS):
        out.append(NA_INSTRUCTIONS[i])
        i += 1
    out.append('')
    out.append('')
    out.append('//If you want to customize your map\'s script in any way, modify the')
    out.append('//provided functions below.')
    out.append('//------------------------------------------------------------------------------')
    body = []
    if 'sounds' in spec:
        i = 0
        while i < len(spec['sounds']):
            body.append(spec['sounds'][i] + 'Sounds();')
            i += 1
    else:
        body.append('//Blank function')
    na_hook(out, 'NashercOnMissionStart', '', body)
    body = ['//Blank function']
    if 'music' in spec:
        m = spec['music']
        quoted = []
        i = 0
        while i < len(m):
            quoted.append('"' + m[i] + '"')
            i += 1
        body = ['cdAudioCycle(' + ', '.join(quoted) + ');']
    na_hook(out, 'NashercOnMissionLoad', '', body)
    i = 0
    while i < len(NA_HOOKS):
        na_hook(out, NA_HOOKS[i][0], NA_HOOKS[i][1], ['//Blank function'])
        i += 1
    out.append('')
    out.append('')
    out.append('//Extra optional functions (for advanced scripters)')
    out.append('//These functions are run whenever certain NASHERC race-related events occur.')
    out.append('//------------------------------------------------------------------------------')
    i = 0
    while i < len(NA_EXTRA_HOOKS):
        na_hook(out, NA_EXTRA_HOOKS[i][0], NA_EXTRA_HOOKS[i][1], ['//Blank function'])
        i += 1


KINDS.append('nasherc_map')
KIND_KEYS['nasherc_map'] = NA_KEYS
KIND_CHECK['nasherc_map'] = check_nasherc
KIND_BUILD['nasherc_map'] = build_nasherc
KIND_LIBRARIES['nasherc_map'] = ['NASHERCstdLib.cs']
# ==== kind nasherc_map: end ====

# ==== kind hunter_map: start ====
# A Hunter map (HunterStdLib.cs, dun_Starscaper: the Tribes 2 mode ported to Starsiege), in the one shape of his maps
# HUNT_Broadside.cs and HUNT_Fear_in_Isolation.cs (hunter.zip); HUNT_Heavens_Peak.cs adds the stock pads. The library
# holds the whole game, onMissionStart() included, so the map writes only values and the stock callbacks below.
HUNTER_KEYS = ['greed_enabled', 'hoard_enabled', 'mission_name', 'music', 'pads', 'planet_sound', 'teams']
# HunterStdLib.cs's own comment lines, quoted whole in the head: lines 14-16 (the two switches) and 18-27 (the map)
HUNTER_SAYS_SWITCHES = [
    '//$GreedEnabled and $HoardEnabled are for map-specific settings',
    '//To override these and establish a server-wide rule, set',
    '//$server::GreedMode and $server::HoardMode.']
HUNTER_SAYS_MAP = [
    '//Requirements for map design',
    '//There must be a group located in MissionGroup called "Templates".',
    '//    It must contain a 2x2x5 trigger called "Contact" with script class "flag"',
    '//    It must contain a flag of each color called "[Color]Flag"',
    '//    It must contain a nav point called "navYard" with label "King\'s Area"',
    '//    It must contain a nav point called "navHoard" with label "Convoy"',
    '//There must be a collisionless visual effect (such as the teleport filler) called "Nexus/NexusBeam" in MissionGroup',
    '//There must be a small trigger with script class "nexus" centered on MissionGroup/Nexus/NexusBeam.',
    '//There must be a nav point called "Nexus/navNexus" with label "Nav Alpha" centered on MissionGroup/Nexus/NexusBeam.',
    '//There must be a 400x400x400 SPHERICAL trigger with script class "camper" and contact rate 1 centered on MissionGroup/Nexus/NexusBeam']
# HUNT_Heavens_Peak.cs:8-11, each with its comment
HUNTER_PAD_LINES = [['heal_rate', '$healRate = ', '//Amount of healing per pad tick'],
                    ['ammo_rate', '$ammoRate = ', '//Amount of reloading per pad tick'],
                    ['pad_wait_time', '$padWaitTime = ', '//Heal or Ammo Pad recharge time, in seconds'],
                    ['zen_wait_time', '$zenWaitTime = ', '//Zen Pad recharge time, in seconds']]


def hunter_pad_comment(line, comment):
    """The value line, padded with spaces so that its comment starts in column 29, as HUNT_Heavens_Peak.cs:8-14
    write them ($healRate = 100;            //Amount ...); one space when the line is longer."""
    if len(line) >= 28:
        return line + ' ' + comment
    while len(line) < 28:
        line = line + ' '
    return line + comment


def check_hunter_map(c, spec, facts, exe):
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        if not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif lower_ascii(name).find('hunt_') != 0 or len(name) < 6:
            # the six maps of hunter.zip and its two server configs name every map HUNT_ and a name after it
            c.err('mission_name', 'this tool names a Hunter map HUNT_ and a name after it (as every map of '
                  'hunter.zip is named)')
    # HunterStdLib.cs:9-12 sets each only when it is empty, and globals live on across a mission change on a server:
    # the six maps write both, so both are always written (false unless given)
    check_bool(c, spec, 'greed_enabled', False)
    check_bool(c, spec, 'hoard_enabled', False)
    # every Hunter map offers team play (AllowTeamPlay true); the maps allow two teams or four
    check_teams(c, spec, 'teams', TEAMS, 2, ' (every Hunter map may be played as Team Hunter; DM_Template.cs: "All '
                'TDM\'s must include at least 2 teams")')
    if not ('planet_sound' in spec):
        c.err('planet_sound', 'is required: each Hunter map calls one in onMissionLoad(): ' +
              ', '.join(sorted_keys(facts['planet_sounds'])))
    else:
        check_planet_sound(c, spec, facts, '', False)
    if not ('music' in spec):
        c.err('music', 'is required: each Hunter map names its tracks in onMissionLoad()')
    else:
        m = spec['music']
        if not is_list(m) or len(m) < 1:
            c.err('music', 'must be a list of at least one track name')
        else:
            # a name is matched whatever its case, as in map_script (HUNT_Broadside.cs writes "NewTech")
            i = 0
            while i < len(m):
                t = m[i]
                found = False
                if is_str(t) and plain(t):
                    j = 0
                    while j < len(facts['cd_tracks']):
                        if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                            found = True
                        j += 1
                if not found:
                    music_unknown(c, 'music', i, t, facts)
                i += 1
    if 'pads' in spec:
        p = spec['pads']
        if not is_obj(p):
            c.err('pads', 'must be an object with the keys ' + ', '.join(PAD_KEYS))
        else:
            check_keys(c, p, PAD_KEYS, 'pads.')
            i = 0
            while i < len(PAD_KEYS):
                k = PAD_KEYS[i]
                if not (k in p):
                    c.err('pads.' + k, 'is required (this tool writes the four values together, as '
                          'HUNT_Heavens_Peak.cs and stock DM_Heavens_Peak.cs do)')
                else:
                    check_whole(c, p, k, None, 0, BIG, '', 'pads.')
                i += 1


def build_hunter_map(spec, facts, out):
    name = spec['mission_name']
    teams = get(spec, 'teams', TEAMS)
    out.append('//')
    out.append('// Hunter map script. Save it as ' + name + '.cs beside ' + name + '.mis.')
    library_head(facts, 'HunterStdLib.cs', out)
    trig = facts['libraries']['TrigonometryStdLib.cs']
    out.append('// HunterStdLib.cs runs exec("trigonometryStdLib.cs"): TrigonometryStdLib.cs ' + trig['version'])
    out.append('// (' + trig['authors'] + '), not included either. The copy this script was made for has the sha256')
    out.append('// ' + trig['sha256'])
    # the engine reads TeamPlay and the AllowTeam... list once, when the server is made; only the Create Game screen
    # calls setDefaultMissionOptions() [E, retail 1.000 and 1.004]
    out.append('// A dedicated server does not run setDefaultMissionOptions(): its config\'s $server::TeamPlay')
    out.append('// picks Hunter (FALSE) or Team Hunter (TRUE: set these teams in the config too).')
    if 'pads' in spec:
        # the names of the six functions below; HUNT_Heavens_Peak.mis itself has no trigger of these classes
        out.append('// The .mis needs triggers of script class ZenHeal, ZenAmmo or ZenAll: the pad functions below run')
        out.append('// only for those.')
    out.append('// HunterStdLib.cs says:')
    i = 0
    while i < len(HUNTER_SAYS_SWITCHES):
        out.append(HUNTER_SAYS_SWITCHES[i])
        i += 1
    out.append('// HunterStdLib.cs says:')
    i = 0
    while i < len(HUNTER_SAYS_MAP):
        out.append(HUNTER_SAYS_MAP[i])
        i += 1
    out.append('')
    out.append('$missionName = "' + name + '";')                                  # HUNT_Broadside.cs
    out.append('')
    # HUNT_Broadside.cs and the five other maps: both switches, with their comments, before the exec() lines
    out.append(hunter_pad_comment('$GreedEnabled = ' + tf_lower(get(spec, 'greed_enabled', False) is True) + ';',
                           '//Whether game run under greed mode'))
    out.append(hunter_pad_comment('$HoardEnabled = ' + tf_lower(get(spec, 'hoard_enabled', False) is True) + ';',
                           '//Whether game run under hoard mode'))
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                                   # every Hunter map, in this order
    out.append('exec("HunterStdLib.cs");')
    if 'pads' in spec:
        # HUNT_Heavens_Peak.cs:8-11, moved after the exec() lines: stock multiplayerStdLib.cs sets $padWaitTime = 40
        # and $zenWaitTime = 70 when it is run (1.004 lines 701-702), so above them the two values were lost
        p = spec['pads']
        out.append('')
        out.append('// after the exec() lines: multiplayerStdLib.cs sets $padWaitTime and $zenWaitTime when it is run')
        i = 0
        while i < len(HUNTER_PAD_LINES):
            out.append(hunter_pad_comment(HUNTER_PAD_LINES[i][1] + num_text(p[HUNTER_PAD_LINES[i][0]]) + ';',
                                   HUNTER_PAD_LINES[i][2]))
            i += 1
    out.append('')
    out.append('function setDefaultMissionOptions()')                             # every Hunter map: these three values
    out.append('{')
    out.append('   $server::TeamPlay = false;')
    out.append('   $server::AllowDeathmatch = true;')
    out.append('   $server::AllowTeamPlay = true;')
    out.append('')
    few = len(teams) < len(TEAMS)
    if few:
        out.append('   // what can the client choose for a team')                # HUNT_Broadside.cs
    i = 0
    while i < len(TEAMS):
        t = TEAMS[i]
        out.append('   $server::AllowTeam' + TEAM_WORD[t] + ' = ' + tf_lower(contains(teams, t)) + ';')
        i += 1
    if few:
        # HUNT_Broadside.cs, HUNT_Circular_Logic.cs: each the opposite of its AllowTeam, when fewer than four
        out.append('')
        out.append('   // what can the server admin choose for available teams')
        i = 0
        while i < len(TEAMS):
            t = TEAMS[i]
            out.append('   $server::disableTeam' + TEAM_WORD[t] + ' = ' + tf_lower(not contains(teams, t)) + ';')
            i += 1
    out.append('}')
    m = spec['music']
    quoted = []
    i = 0
    while i < len(m):
        quoted.append('"' + m[i] + '"')
        i += 1
    out.append('')
    # every Hunter map: the planet sound in onMissionLoad(), since HunterStdLib.cs has its own onMissionStart()
    out.append('function onMissionLoad()')
    out.append('{')
    out.append('   ' + spec['planet_sound'] + 'Sounds();')
    out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')
    out.append('}')
    if 'pads' in spec:
        # copied whole from HUNT_Heavens_Peak.cs, which has them from stock DM_Heavens_Peak.cs
        pads = [['Healing', 'ZenHeal', 'IDMULT_CHAT_HEALPAD', '$healRate, 0'],
                ['Ammo', 'ZenAmmo', 'IDMULT_CHAT_AMMOPAD', '0, $ammoRate'],
                ['ZenAll', 'ZenAll', 'IDMULT_CHAT_ALLPAD', '$healRate, $ammoRate']]
        i = 0
        while i < len(pads):
            out.append('')
            out.append('// ' + pads[i][0] + ' Pad Functionality')
            out.append('//------------------------------------------------------------------------------')
            out.append('function ' + pads[i][1] + '::trigger::onEnter(%this, %object)')
            out.append('{')
            out.append('   Zen::onEnter(%this, %object, *' + pads[i][2] + ', true, true);')
            out.append('}')
            out.append('function ' + pads[i][1] + '::trigger::onContact(%this, %object)')
            out.append('{')
            out.append('   Zen::work(%this, %object, ' + pads[i][3] + ', $padWaitTime, true);')
            out.append('}')
            i += 1


KINDS.append('hunter_map')
KIND_KEYS['hunter_map'] = HUNTER_KEYS
KIND_CHECK['hunter_map'] = check_hunter_map
KIND_BUILD['hunter_map'] = build_hunter_map
KIND_LIBRARIES['hunter_map'] = ['HunterStdLib.cs']
# ==== kind hunter_map: end ====

# ==== kind campaign_definition: start ====
# A single-player campaign's definition file, campaign.cs, in the form of Dynamix's campaign\Human\campaign.cs and
# campaign\Cybrid (Advanced)\campaign.cs: the Campaign campaignInfo block, exec(<pilot data file>) and
# function campaignInitInventories() { exec(<planet init file>); }. The five campaign definitions of the corpus (the two
# stock ones, dun_Starscaper's Post-Prometheus, Mercurial and ShatteredStar's Haunts and Traces) are these three forms
# with values. No community library: the missions are not written here (each stock and community mission is its own code).
CAMPAIGN_KEYS = ['campaign_end_smk', 'cinematic_rec', 'cinematic_smk', 'cur_date', 'cur_mission', 'encyclopedia',
                 'flush_old_news', 'inventory_file', 'name', 'pilot_file', 'player_race', 'player_team', 'scan_x', 'tech_level',
                 'use_planet_inv']
# the four tags the stock campaign.cs head lists for playerTeam, in its order, and the three for playerRace
CAMPAIGN_TEAMS = ['yellow', 'blue', 'red', 'purple']
CAMPAIGN_TEAM_TAG = {'yellow': '*IDSTR_TEAM_YELLOW', 'blue': '*IDSTR_TEAM_BLUE', 'red': '*IDSTR_TEAM_RED',
                     'purple': '*IDSTR_TEAM_PURPLE'}
CAMPAIGN_RACES = ['human_imperial', 'human_rebel', 'cybrid']
CAMPAIGN_RACE_TAG = {'human_imperial': '*IDSTR_RACE_HUMAN_IMPERIAL', 'human_rebel': '*IDSTR_RACE_HUMAN_REBEL',
                     'cybrid': '*IDSTR_RACE_CYBRID'}
CAMPAIGN_DATE_MAX = 99999999     # 8 digits (Human\scanX.cs's head: "use 8-digt number for the date"); written as given
# Dynamix's comment block over the block, as both stock campaign.cs files have it (their trailing spaces left out)
CAMPAIGN_HEAD = [
    '//------------------------------------------------------------------------------',
    '// Campaign Data',
    '//',
    '// Campaign campaignInfo',
    '// {',
    '//    name;                // string: name of the campaign',
    '//    usePlanetInv;        // bool:   otherwise, infinite amounts of all components',
    '//    scanX;               // string: scanX file to use',
    '//    encyclopedia;        // string: encyclopedia to use',
    '//    curMission;          // string: mission to start on the campaign',
    '//    playerTeam;          // string: team of the player',
    '//                         //         *IDSTR_TEAM_YELLOW',
    '//                         //         *IDSTR_TEAM_BLUE',
    '//                         //         *IDSTR_TEAM_RED',
    '//                         //         *IDSTR_TEAM_PURPLE',
    '//    playerRace;          // string: race of player',
    '//                         //         *IDSTR_RACE_HUMAN_IMPERIAL',
    '//                         //         *IDSTR_RACE_HUMAN_REBEL',
    '//                         //         *IDSTR_RACE_CYBRID',
    '//    techLevel;           // int:    current tech level access for the player',
    '//    cinematicRec;        // string: in game <*.rec> cinematic to be played',
    '//    cinematicSmk;        // string: in game <*.smk> cinematic to be played',
    '//    campaignEndSmk;      // string: in game <*.smk> cinematic to be played at campaign end',
    '// }',
    '//------------------------------------------------------------------------------']


def campaign_check_file(c, spec, key, default, suffix, folders, may_be_empty, why):
    """A file name written inside "..." in campaign.cs. folders: it may name folders with \\ between them (written \\\\
    in the script, as Post-Prometheus's exec("campaign\\\\Post-Prometheus\\\\DatPilot_pp.cs");). why: the source of
    the suffix, said in the refusal. Returns the value, or None when refused."""
    if not (key in spec):
        return default
    v = spec[key]
    if not is_str(v):
        c.err(key, 'must be text')
        return None
    if not plain(v):
        c.err(key, 'must be plain text: printable ASCII characters only, on one line' + bad_char(v, False))
        return None
    if len(v) == 0:
        if may_be_empty:
            return v
        c.err(key, 'must not be empty: exec() runs the file it names')
        return None
    if folders:
        if not name_chars_ok(v, ' .-()\\'):
            c.err(key, 'must be letters, digits, spaces and _ . - ( ) only, with \\ between folders (as the '
                  'campaign.cs files of the corpus write them; no / and no ")')
            return None
        if v.find('\\\\') >= 0:
            c.err(key, 'must have one \\ between folders: the tool writes it as \\\\ inside "..." itself')
            return None
        if v[0] == '\\' or v[len(v) - 1] == '\\':
            c.err(key, 'must not start or end with \\ (a folder of the game\'s folder: '
                  '"campaign\\Post-Prometheus\\DatPilot_pp.cs")')
            return None
    elif not name_chars_ok(v, '.-'):
        c.err(key, 'must be a file name alone: letters, digits and _ . - only (as "cinHA.rec", "human_finale.smk")')
        return None
    if v[0] == ' ' or v[len(v) - 1] == ' ':
        c.err(key, 'must not start or end with a space')
        return None
    if not ends_with_ci(v, suffix):
        c.err(key, 'must end with ' + suffix + why)
        return None
    # each name between \ (and the file name): not empty, no space at either end, not ".."; "." only first, as
    # the community's ".\\campaign\\Human\\scanX.ddb" (a copy of the stock Human campaign.cs); the file name more
    # than its suffix
    part = ''
    first = True
    i = 0
    while i <= len(v):
        if i == len(v) or v[i] == '\\':
            if len(part) == 0 or part[0] == ' ' or part[len(part) - 1] == ' ':
                c.err(key, 'must not have an empty name or a space at either end of a name between \\')
                return None
            if part == '..' or (part == '.' and not first):
                c.err(key, 'must not name the folder above (..): paths are folders of the game\'s folder, '
                      'as every campaign.cs of the corpus writes them')
                return None
            if i == len(v) and len(part) <= len(suffix):
                c.err(key, 'must have a file name before ' + suffix)
                return None
            first = False
            part = ''
        else:
            part += v[i]
        i += 1
    return v


def campaign_blank(s):
    """True when s is empty or only spaces."""
    i = 0
    while i < len(s):
        if s[i] != ' ':
            return False
        i += 1
    return True


def check_campaign(c, spec, facts, exe):
    # the order of the block's fields in the stock files
    nm = check_text(c, spec, 'name', None, True, True)
    if nm is not None and campaign_blank(nm):
        c.warn('name', 'empty or only spaces: only Dynamix\'s training\\campaign.cs writes name = ""; every '
               'campaign of the corpus names itself (stock name = *IDCMP_NAME_HUMAN;, Post-Prometheus '
               'name = "Post-Prometheus (Alliance)";)')
    check_bool(c, spec, 'use_planet_inv', True)
    check_bool(c, spec, 'flush_old_news', False)
    sx = campaign_check_file(c, spec, 'scan_x', 'scanX.ddb', '.ddb', True, True,
                             ' (the compiled file the block names: stock scanX = "scanX.ddb";), or be empty')
    if sx is not None and len(sx) == 0:
        c.warn('scan_x', 'empty: only Dynamix\'s training\\campaign.cs writes scanX = ""; every campaign of the '
               'corpus names its news file (stock "scanX.ddb")')
    en = campaign_check_file(c, spec, 'encyclopedia', 'encyclopedia.ddb', '.ddb', True, True,
                             ' (the compiled file the block names: stock encyclopedia = "encyclopedia.ddb";), or be '
                             'empty')
    if en is not None and len(en) == 0:
        c.warn('encyclopedia', 'empty: only Dynamix\'s training\\campaign.cs writes encyclopedia = ""; every '
               'campaign of the corpus names its encyclopedia (stock "encyclopedia.ddb")')
    m = check_text(c, spec, 'cur_mission', None, True, True)
    if m is not None:
        if len(m) == 0:
            c.err('cur_mission', 'must not be empty: it names the mission the campaign starts on')
        elif ends_with_ci(m, '.cs') or ends_with_ci(m, '.mis'):
            # the main screen runs exec(<the current mission>) (script-kinds: "nextMission is a script file name")
            c.err('cur_mission', 'must be the mission\'s file name alone, with no .cs or .mis (stock curMission = "ha0", '
                  'whose files are HA0.cs and HA0.mis)')
        elif not name_chars_ok(m, ''):
            c.err('cur_mission', 'must be letters, digits and _ only (a mission file name in the campaign\'s own '
                  'folder, as stock "ha0" and "CA0")')
    d = None
    if not ('cur_date' in spec):
        c.err('cur_date', 'is required: the campaign\'s starting date, 8 digits (stock Human 28281002) or 7 '
              '(stock Cybrid 3583860)')
    else:
        # 0: the tool's own lower bound (no date below it)
        d = check_whole(c, spec, 'cur_date', None, 0, CAMPAIGN_DATE_MAX, ' (a date of 8 digits, as stock Human '
                        '28281002, or 7, as stock Cybrid 3583860)')
    if d is not None and d < 1000000:
        # the two stock scanX.cs heads on the dates the campaign's news are sorted by: Human 8 digits, Cybrid 7;
        # Dynamix's Dec 11 1998 campaign.cs wrote curDate = 2828.1002, the shipped Human one 28281002
        c.warn('cur_date', 'fewer than 7 digits: Dynamix\'s Human\\scanX.cs says "use 8-digt number for the date.  A '
               'decimal will be automatically placed into the date after the 4th digit", its Cybrid (Advanced)\\'
               'scanX.cs "use 7-digit number for the date.  A decimal will be automatically placed into the date '
               'after the 3rd digit"')
    tm = check_enum(c, spec, 'player_team', CAMPAIGN_TEAMS, 'yellow')
    if tm is not None and tm != 'yellow':
        c.warn('player_team', 'not yellow: every campaign of the corpus writes playerTeam = *IDSTR_TEAM_YELLOW, and '
               'their missions and libraries take the player as yellow (stock missions setHostile(*IDSTR_TEAM_YELLOW, '
               '*IDSTR_TEAM_RED); Post-Prometheus\'s library: "Thumper functions assume Yellow Team is friendly"); '
               'the other teams come only from the list in the stock head comment')
    rc = check_enum(c, spec, 'player_race', CAMPAIGN_RACES, 'human_rebel')
    if rc == 'cybrid' and (not ('pilot_file' in spec) or not ('inventory_file' in spec)):
        c.warn('player_race', 'cybrid with the Human campaign\'s default pilot_file or inventory_file '
               '(DatPilot_hu.cs, hu_planet_init.cs): the stock Cybrid (Advanced)\\campaign.cs runs '
               'exec("DatPilot_cy.cs"); and exec("cy_planet_init.cs");')
    # the stock campaigns start at 3 and missionStdLib.cs's rewards raise it one step at a time to 10
    # (campaignInfo.techlevel=10;); the stock data files' components go up to 10; the lower bound 1 is the tool's own
    check_whole(c, spec, 'tech_level', 3, 1, 10, ' (the stock campaigns start at 3; missionStdLib.cs raises it to 10)')
    campaign_check_file(c, spec, 'cinematic_rec', '', '.rec', False, True,
                        ' (stock cinematicRec = "cinHA.rec";), or be empty')
    campaign_check_file(c, spec, 'cinematic_smk', '', '.smk', False, True,
                        ' (Dynamix\'s 1998 campaign.cs: cinematicSmk = "mission1.smk";), or be empty')
    campaign_check_file(c, spec, 'campaign_end_smk', '', '.smk', False, True,
                        ' (stock campaignEndSmk = "human_finale.smk";), or be empty')
    campaign_check_file(c, spec, 'pilot_file', 'DatPilot_hu.cs', '.cs', True, False,
                        ' (the script exec() runs: stock exec("DatPilot_hu.cs");)')
    campaign_check_file(c, spec, 'inventory_file', 'hu_planet_init.cs', '.cs', True, False,
                        ' (the script exec() runs: stock exec("hu_planet_init.cs");)')


def campaign_quoted(s):
    """A file name as it goes inside "..." in the script: each \\ doubled."""
    out = ''
    i = 0
    while i < len(s):
        if s[i] == '\\':
            out += '\\\\'
        else:
            out += s[i]
        i += 1
    return '"' + out + '"'


def build_campaign(spec, facts, out):
    out.append('//')
    out.append('// Campaign definition. Save it as campaign.cs in the campaign\'s own folder, campaign\\<Folder>\\ in')
    out.append('// the game\'s folder: the NEW GAME screen\'s campaign list names the campaign by that folder.')
    out.append('// The missions are not made here: each is <name>.cs with <name>.mis in the same folder, the first')
    out.append('// named by curMission, each next one by the nextMission of its MissionBriefInfo block.')
    out.append('// The forms of Dynamix\'s campaign\\Human\\campaign.cs and campaign\\Cybrid (Advanced)\\campaign.cs;')
    out.append('// the comment block below is theirs.')
    out.append('')
    if get(spec, 'flush_old_news', False):
        # Mods\German.cs of the community's SSPDEV pack (Dynamix, Jenetrix, PlagueDog): scanXFlush(); before scanXLoad(...),
        # encyclopediaFlush(); before encyclopediaLoad(...). To write the two into a campaign.cs is a proposal of this tool
        out.append('// These two lines take the news and the War Timeline of a campaign played before out of the game\'s memory.')
        out.append('// Without them this campaign may show the other one\'s. They have the form of the community\'s German.cs')
        out.append('// (Jenetrix, PlagueDog). That a campaign.cs needs them is a proposal: by reading, not by a test, and no')
        out.append('// known campaign.cs has them.')
        out.append('scanXFlush();')
        out.append('encyclopediaFlush();')
        out.append('')
    i = 0
    while i < len(CAMPAIGN_HEAD):
        out.append(CAMPAIGN_HEAD[i])
        i += 1
    out.append('Campaign campaignInfo')                                          # stock Human\campaign.cs
    out.append('{')
    out.append('   name = "' + spec['name'] + '";')                              # Post-Prometheus: name = "Post-Prometheus (Alliance)";
    out.append('   usePlanetInv = ' + tf_lower(get(spec, 'use_planet_inv', True)) + ';')    # stock true; training\campaign.cs false
    out.append('   scanX = ' + campaign_quoted(get(spec, 'scan_x', 'scanX.ddb')) + ';')     # stock; Haunts "campaign\\haunts\\scanX.ddb"
    out.append('   encyclopedia = ' + campaign_quoted(get(spec, 'encyclopedia', 'encyclopedia.ddb')) + ';')
    out.append('   curMission = "' + spec['cur_mission'] + '";')
    out.append('   curDate = ' + num_text(spec['cur_date']) + ';')
    out.append('   playerTeam = ' + CAMPAIGN_TEAM_TAG[get(spec, 'player_team', 'yellow')] + ';')
    out.append('   playerRace = ' + CAMPAIGN_RACE_TAG[get(spec, 'player_race', 'human_rebel')] + ';')
    out.append('   techLevel = ' + num_text(get(spec, 'tech_level', 3)) + ';')
    out.append('   cinematicRec = "' + get(spec, 'cinematic_rec', '') + '";')       # stock; Traces cinematicRec = "";
    if 'cinematic_smk' in spec:
        out.append('   cinematicSmk = "' + spec['cinematic_smk'] + '";')         # Dynamix's 1998 campaign.cs; stock training\campaign.cs
    out.append('   campaignEndSmk = "' + get(spec, 'campaign_end_smk', '') + '";')  # stock; Post-Prometheus campaignEndSmk = "";
    out.append('};')
    out.append('')
    out.append('//------------------------------------------------------------------------------')
    out.append('')
    out.append('exec(' + campaign_quoted(get(spec, 'pilot_file', 'DatPilot_hu.cs')) + ');')    # stock exec("DatPilot_hu.cs");
    out.append('')
    out.append('function campaignInitInventories()')                            # stock Human\campaign.cs
    out.append('{')
    out.append('exec(' + campaign_quoted(get(spec, 'inventory_file', 'hu_planet_init.cs')) + ');')
    out.append('}')


KINDS.append('campaign_definition')
KIND_KEYS['campaign_definition'] = CAMPAIGN_KEYS
KIND_CHECK['campaign_definition'] = check_campaign
KIND_BUILD['campaign_definition'] = build_campaign
KIND_LIBRARIES['campaign_definition'] = []
# ==== kind campaign_definition: end ====

# ==== shared by the campaign kinds: start ====
# The parts more than one campaign kind uses: the campaign folder's name, a mission's file name, a date, and a long
# text cut into pieces. A limit that is this tool's own is said to be so.
CAMPAIGN_NAME_MAX = 31           # a folder's or a mission's name: this tool's own limit
CAMPAIGN_FOLDER_SHIPPED = 17     # the longest folder name that shipped: Dynamix's campaign\Cybrid (Advanced)
CAMPAIGN_STOCK_FOLDERS = ['human', 'cybrid (advanced)']
# names Windows keeps for devices: no file or folder can have them
CAMPAIGN_DEVICES = ['con', 'prn', 'aux', 'nul', 'com1', 'com2', 'com3', 'com4', 'com5', 'com6', 'com7', 'com8', 'com9',
                    'lpt1', 'lpt2', 'lpt3', 'lpt4', 'lpt5', 'lpt6', 'lpt7', 'lpt8', 'lpt9']
CAMPAIGN_OWN_FILES = ['campaign', 'scanx', 'encyclopedia', 'readme']      # the other files of a campaign's folder
CAMPAIGN_PIECE = 90              # characters of text in one "..." (stock's longest: 115 in scanX.cs, 98 in encyclopedia.cs)


def campaign_check_folder(c, spec):
    """The campaign's folder under campaign\\, by its name alone. Returns it, or None when refused."""
    v = check_text(c, spec, 'folder', None, True, False)
    if v is None:
        return None
    if len(v) < 1 or len(v) > CAMPAIGN_NAME_MAX:
        c.err('folder', 'must be 1 to ' + str(CAMPAIGN_NAME_MAX) + ' characters (this tool\'s own limit)')
        return None
    if not name_chars_ok(v, ' -()'):
        c.err('folder', 'must be the folder\'s name alone: letters, digits, spaces and _ - ( ) only, with no path '
              '("My Campaign" for the folder campaign\\My Campaign)')
        return None
    if v[0] == ' ' or v[len(v) - 1] == ' ':
        c.err('folder', 'must not start or end with a space')
        return None
    if contains(CAMPAIGN_STOCK_FOLDERS, lower_ascii(v)):
        c.err('folder', '"' + v + '" is the folder of a campaign that comes with the game: its files would be '
              'overwritten')
        return None
    if contains(CAMPAIGN_DEVICES, lower_ascii(v)):
        c.err('folder', '"' + v + '" is a name Windows keeps for a device: no folder can have it')
        return None
    if len(v) > CAMPAIGN_FOLDER_SHIPPED:
        c.warn('folder', 'longer than the longest campaign folder that shipped, Dynamix\'s "Cybrid (Advanced)": a '
               'longer one has not been tried')
    return v


def campaign_mission_refusal(v, facts):
    """Why v cannot be the file name of a mission of one's own (without .cs and .mis), or None when it can. v is text
    in printable ASCII. The caller gives the message its place: c.err(<key>, <this text>)."""
    if len(v) < 1 or len(v) > CAMPAIGN_NAME_MAX:
        return 'must be 1 to ' + str(CAMPAIGN_NAME_MAX) + ' characters (this tool\'s own limit)'
    if ends_with_ci(v, '.cs') or ends_with_ci(v, '.mis'):
        return 'must be the mission\'s file name alone, with no .cs or .mis (stock "HA1", whose files are HA1.cs and HA1.mis)'
    if not name_chars_ok(v, ''):
        return 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)'
    low = lower_ascii(v)
    if contains(CAMPAIGN_DEVICES, low):
        return '"' + v + '" is a name Windows keeps for a device: no file can have it'
    if contains(CAMPAIGN_OWN_FILES, low):
        return '"' + v + '" is the name of another file of the campaign\'s folder'
    if contains(facts['stock_scripts'], low):
        return '"' + v + '" is the name of a script that comes with the game: the game may run that one instead'
    return None


def campaign_mission_warning(v, facts):
    """A warning's text when a known community campaign has a mission of this name, else None. The caller gives it its
    place: c.warn(<key>, <this text>)."""
    low = lower_ascii(v)
    if low in facts['community_missions']:
        return ('"' + v + '" is also a mission of ' + ' and '.join(facts['community_missions'][low]) + ': where the '
                'game\'s search path names several campaign folders, the wrong one may run')
    return None


def campaign_check_date(c, obj, prefix):
    """The required "date" of a news item or an event. Returns the number, or None when refused."""
    if not ('date' in obj):
        c.err(prefix + 'date', 'is required: a whole number, the year and four digits more (stock Human 28281001, for '
              '2828.1001; stock Cybrid 3583858, for 358.3858)')
        return None
    return check_whole(c, obj, 'date', None, 0, CAMPAIGN_DATE_MAX, ' (8 digits, as stock Human 28281001, or 7, as '
                       'stock Cybrid 3583858; no point)', prefix)


def campaign_check_dates(c, key, dates):
    """The warnings on a list's dates: dates holds one number for each item, None for a refused one."""
    i = 0
    while i < len(dates):
        if dates[i] is not None and dates[i] < 1000000:
            # the head comments of the two stock scanX.cs files; the oldest events of stock Cybrid
            # (Advanced)\encyclopedia.cs write 0008870, 0070000
            c.warn(key, 'a date of fewer than 7 digits, first in item ' + str(i + 1) + ': Dynamix\'s Human\\scanX.cs '
                   'says "use 8-digt number for the date", its Cybrid (Advanced)\\scanX.cs "use 7-digit number for '
                   'the date"; right only for the oldest dates of a Cybrid campaign')
            break
        i += 1
    # a 7-digit date beside 8-digit ones: a lost digit, which sorts the item to the front. No news or timeline file
    # known has both (every file of the corpus counted; the short dates above are left out here)
    seven = None
    eight = False
    i = 0
    while i < len(dates):
        if dates[i] is not None and dates[i] >= 10000000:
            eight = True
        elif dates[i] is not None and dates[i] >= 1000000 and seven is None:
            seven = i
        i += 1
    if eight and seven is not None:
        c.warn(key, 'dates of 7 digits and of 8 in one list, the first of 7 in item ' + str(seven + 1) + ': the game '
               'sorts by the whole number, so those of 7 come first; no known campaign has both (a digit may be '
               'missing)')
    i = 1
    while i < len(dates):
        j = 0
        while j < i:
            if dates[i] is not None and dates[i] == dates[j]:
                c.warn(key, 'items ' + str(j + 1) + ' and ' + str(i + 1) + ' have the same date: the game sorts by '
                       'date, and which of the two comes first is not sure (in the shipped .ddb files such pairs '
                       'often stand the other way round)')
                break
            j += 1
        i += 1


def campaign_plain(s, breaks):
    """Printable ASCII; with breaks true, line breaks (character 10) too."""
    i = 0
    while i < len(s):
        n = ord(s[i])
        if (n < 32 or n > 126) and not (breaks and n == 10):
            return False
        i += 1
    return True


def campaign_empty(s):
    """True when s holds nothing but spaces and line breaks, or nothing at all."""
    i = 0
    while i < len(s):
        if s[i] != ' ' and s[i] != '\n':
            return False
        i += 1
    return True


def campaign_check_prose(c, obj, key, breaks, prefix):
    """A required text of a campaign file, not empty. breaks: it may have line breaks. Returns it, or None when
    refused. The caller checks its length."""
    if not (key in obj):
        c.err(prefix + key, 'is required')
        return None
    v = obj[key]
    if not is_str(v):
        c.err(prefix + key, 'must be text')
        return None
    if not campaign_plain(v, breaks):
        if breaks:
            c.err(prefix + key, 'must be plain text: printable ASCII characters and line breaks (\\n in the JSON) only, '
                  'no tab and no accented letter' + bad_char(v, breaks))
        else:
            c.err(prefix + key, 'must be plain text on one line: printable ASCII characters only, no line break, no '
                  'tab and no accented letter' + bad_char(v, breaks))
        return None
    if campaign_empty(v):
        c.err(prefix + key, 'must not be empty or only spaces: no entry of the known campaigns is')
        return None
    return v


def campaign_escaped(s, rich):
    """Text as it goes inside "..." in the script: a line break as \\n, " as \\", \\ as \\\\ (stock scanX.cs has all three).
    rich: a rich text, in which < opens a layout tag; a plain < is written << (stock Cybrid (Advanced)\\encyclopedia.cs:
    "Construct <<NAP> kept PROMETHEUS bound")."""
    out = ''
    i = 0
    while i < len(s):
        if s[i] == '\n':
            out += '\\n'
        elif s[i] == '"':
            out += '\\"'
        elif s[i] == '\\':
            out += '\\\\'
        elif s[i] == '<' and rich:
            out += '<<'
        else:
            out += s[i]
        i += 1
    return out


def campaign_rich_length(s):
    """The length of a rich text as the game gets it: each < is written << and counts as two."""
    n = len(s)
    i = 0
    while i < len(s):
        if s[i] == '<':
            n += 1
        i += 1
    return n


def campaign_field(out, lead, s, joint, rich):
    """One text field: lead ('   longTxt = '), then the text in pieces of at most CAMPAIGN_PIECE characters, each in its
    own "...", every piece after the first on a new line behind joint (its indent and '@ '), then ;. A piece ends after
    a space or a line break; a word that is longer is cut. The text is cut before it is escaped, so no \\n, \\" or <<
    is ever split."""
    line = lead
    i = 0
    while i < len(s):
        end = len(s)
        if len(s) - i > CAMPAIGN_PIECE:
            end = i + CAMPAIGN_PIECE
            while end > i and s[end - 1] != ' ' and s[end - 1] != '\n':
                end -= 1
            if end == i:
                end = i + CAMPAIGN_PIECE
        line = line + '"' + campaign_escaped(s[i:end], rich) + '"'
        if end < len(s):
            out.append(line)
            line = joint
        i = end
    out.append(line + ';')


def campaign_run_steps(folder, script, made, other, out):
    """The head's lines on how the .ddb is made from a scanX.cs or an encyclopedia.cs. No script and no document of the
    community tells it: the exec() line has the form of Post-Prometheus's campaign.cs
    (exec("campaign\\\\Post-Prometheus\\\\pp_planet_init.cs");)."""
    out.append('// The game does not read this file. It reads ' + made + ', which this file makes when it is run once:')
    out.append('//   1. Put this file into its folder, then start the game (it finds new files only when it starts).')
    out.append('//   2. At the main menu, before you open any campaign, turn the console on: click the small white mark')
    out.append('//      under the version number. Press ~ to open it.')
    out.append('//   3. Type this line and press Enter:')
    out.append('//        exec(' + campaign_quoted('campaign\\' + folder + '\\' + script) + ');')
    out.append('//   4. Look for ' + made + ' in the same folder, and close the game.')
    out.append('// Start the game again before you do the same with ' + other + ', if you have one.')
    out.append('// These steps are a proposal: they follow from the forms of the scripts and were not tried in the game.')
# ==== shared by the campaign kinds: end ====

# ==== kind campaign_news: start ====
# A campaign's news, scanX.cs, in the form of Dynamix's campaign\Human\scanX.cs: one ScanXEntry block for each item and
# scanxWrite(), which writes them into the .ddb file the game reads. The 12 news files of the corpus (1200 blocks: the stock
# Human and Cybrid (Advanced) ones, Dynamix's 1998/99 copies, the French and German sets, Maestro's Traces) are this form
# with values. No community library.
NEWS_KEYS = ['folder', 'news']
NEWS_ITEM_KEYS = ['date', 'signed', 'source', 'text', 'ticker']
# the 16 types stock Gui.Strings.cs defines (IDSTR_SCANX_NEWSNET = 00130603, "News Net"; ...), written bare as all 1200
# blocks do. Types of one's own: dun_Starscaper's Post-Prometheus tried three, "New scannex logos, dont work yet."
NEWS_SOURCES = ['news_net', 'mars_rebel', 'cybrid', 'alliance', 'inquisitor', 'machinator', 'melanie', 'imperial_navy',
                'orbital_guard', 'venus_rebel', 'police', 'provocateur', 'dystopian', 'cardinal_spear', 'caanon',
                'harabec']
NEWS_TYPE = {'news_net': 'IDSTR_SCANX_NEWSNET', 'mars_rebel': 'IDSTR_SCANX_MARS', 'cybrid': 'IDSTR_SCANX_CYBRID',
             'alliance': 'IDSTR_SCANX_ALLI', 'inquisitor': 'IDSTR_SCANX_INQU', 'machinator': 'IDSTR_SCANX_MACH',
             'melanie': 'IDSTR_SCANX_MELAN', 'imperial_navy': 'IDSTR_SCANX_NAVY',
             'orbital_guard': 'IDSTR_SCANX_ORBIT', 'venus_rebel': 'IDSTR_SCANX_VENUS', 'police': 'IDSTR_SCANX_POLICE',
             'provocateur': 'IDSTR_SCANX_PROVOCATEURS', 'dystopian': 'IDSTR_SCANX_DYSTOPIAN',
             'cardinal_spear': 'IDSTR_SCANX_CARDINAL', 'caanon': 'IDSTR_SCANX_CAANON',
             'harabec': 'IDSTR_SCANX_HARABEC'}
# the first line of a news text: for each type the one the two stock scanX.cs files write most (test_cs_gen.py counts it)
NEWS_SIGNED = {'news_net': 'NEWS NET:', 'mars_rebel': 'VOICE OF FREE MARS:', 'cybrid': '<EXEMPLAR SECT>:',
               'alliance': 'VOICE OF THE ALLIANCE:', 'inquisitor': '<INQUISITOR SECT>:',
               'machinator': '<MACHINATOR SECT>:', 'melanie': 'MELANIE:', 'imperial_navy': 'IMPERIAL NAVY:',
               'orbital_guard': 'ORBITAL GUARD:', 'venus_rebel': 'UMBRAL THORN:', 'police': 'IMPERIAL POLICE (Mars):',
               'provocateur': '<PROVOCATEUR SECT>:', 'dystopian': 'DYSTOPIAN SNO-MEN:',
               'cardinal_spear': 'CARDINAL SPEAR:', 'caanon': 'ICEHAWK:', 'harabec': 'PHOENIX:'}
NEWS_TICKER_MAX = 215      # the longest that shipped: aa86 of the French Human scanX.cs
NEWS_TICKER_USUAL = 75     # the longest in English: Dynamix's 1998 Human scanX.cs
NEWS_TEXT_MAX = 1481       # the longest that shipped: aa13 of Traces' scanX.cs (Maestro)
NEWS_TEXT_USUAL = 524      # the longest in stock Human\scanX.cs
NEWS_COUNT_USUAL = 178     # the most in one file: stock Human\scanX.cs


def news_signed(item):
    """The first line of the item's text, as typed or the source's own; '' for none."""
    if 'signed' in item:
        return item['signed']
    return NEWS_SIGNED[item['source']]


def check_campaign_news(c, spec, facts, exe):
    campaign_check_folder(c, spec)
    if not ('news' in spec):
        c.err('news', 'is required: a list of at least one news item')
        return
    news = spec['news']
    if not is_list(news) or len(news) < 1:
        c.err('news', 'must be a list of at least one news item')
        return
    dates = []
    i = 0
    while i < len(news):
        it = news[i]
        at = 'news item ' + str(i + 1)
        if not is_obj(it):
            c.err(at, 'must be an object with the keys ' + ', '.join(NEWS_ITEM_KEYS))
            dates.append(None)
            i += 1
            continue
        check_keys(c, it, NEWS_ITEM_KEYS, at + '.')
        dates.append(campaign_check_date(c, it, at + '.'))
        src = None
        if not ('source' in it):
            c.err(at + '.source', 'is required: one of ' + ', '.join(NEWS_SOURCES))
        else:
            src = check_enum(c, it, 'source', NEWS_SOURCES, None, at + '.')
        tk = campaign_check_prose(c, it, 'ticker', False, at + '.')
        if tk is not None:
            if len(tk) > NEWS_TICKER_MAX:
                c.err(at + '.ticker', 'must be at most ' + str(NEWS_TICKER_MAX) + ' characters: the longest that ever '
                      'shipped (no limit of the game is known)')
            elif len(tk) > NEWS_TICKER_USUAL:
                c.warn(at + '.ticker', 'longer than ' + str(NEWS_TICKER_USUAL) + ' characters: no English headline that '
                       'shipped is')
        sg = None                      # None: not known (refused, or its source is)
        if 'signed' in it:
            sg = it['signed']
            if not is_str(sg):
                c.err(at + '.signed', 'must be text: the first line of the news, or "" for none')
                sg = None
            elif not campaign_plain(sg, False):
                c.err(at + '.signed', 'must be plain text on one line: printable ASCII characters only (the tool '
                      'writes the line break after it)' + bad_char(sg, False))
                sg = None
            elif len(sg) > 0 and campaign_empty(sg):
                c.err(at + '.signed', 'must not be only spaces: "" for no first line')
                sg = None
        elif src is not None:
            sg = NEWS_SIGNED[src]
        tx = campaign_check_prose(c, it, 'text', True, at + '.')
        if tx is not None and sg is not None and len(sg) > 0 and tx[0:len(sg)] == sg:
            c.warn(at + '.text', 'starts with the line the tool writes before it, so the news has it twice: leave it '
                   'out of the text, or write "signed": ""')
        if tx is not None and sg is not None:
            n = len(tx)
            if len(sg) > 0:
                n = n + len(sg) + 1
            if n > NEWS_TEXT_MAX:
                c.err(at + '.text', 'must be at most ' + str(NEWS_TEXT_MAX) + ' characters with its first line: the '
                      'longest that ever shipped (no limit of the game is known)')
            elif n > NEWS_TEXT_USUAL:
                c.warn(at + '.text', 'longer than ' + str(NEWS_TEXT_USUAL) + ' characters with its first line: no news '
                       'of the stock campaigns is')
        i += 1
    if len(news) > NEWS_COUNT_USUAL:
        c.warn('news', 'more than ' + str(NEWS_COUNT_USUAL) + ' items: no news file that shipped has more')
    campaign_check_dates(c, 'news', dates)


def build_campaign_news(spec, facts, out):
    folder = spec['folder']
    out.append('//')
    out.append('// The news of a campaign, shown on its OmniWeb screen and in the ticker. Save it as scanX.cs in the')
    out.append('// campaign\'s own folder, campaign\\' + folder + '\\ in the game\'s folder.')
    campaign_run_steps(folder, 'scanX.cs', 'ScanX.ddb', 'encyclopedia.cs', out)
    out.append('// campaign.cs names ScanX.ddb in its scanX line.')
    out.append('// The blocks and the last line are the form of Dynamix\'s campaign\\Human\\scanX.cs.')
    out.append('')
    i = 0
    while i < len(spec['news']):
        it = spec['news'][i]
        sg = news_signed(it)
        tx = it['text']
        if len(sg) > 0:
            tx = sg + '\n' + tx                        # stock: longTxt = "NEWS NET HISTORICAL ARCHIVES:\nCybrids walk among us! ..."
        out.append('ScanXEntry aa' + str(i + 1))       # stock Human\scanX.cs: ScanXEntry aa1
        out.append('{')
        # stock: shortTxt in one "...", which no news file cuts; over 90 characters it is cut here in longTxt's form
        campaign_field(out, '   shortTxt = ', it['ticker'], '           @ ', False)
        campaign_field(out, '   longTxt = ', tx, '           @ ', False)      # stock: 11 spaces and @ before each piece
        out.append('   date = ' + num_text(it['date']) + ';')
        out.append('   type = ' + NEWS_TYPE[it['source']] + ';')              # the bare constant, as every news block
        out.append('};')
        out.append('')
        i += 1
    # stock Human\scanX.cs, last line: " scanxWrite("campaign\\human\\ScanX.ddb");", with its leading space
    out.append(' scanxWrite(' + campaign_quoted('campaign\\' + folder + '\\ScanX.ddb') + ');')


KINDS.append('campaign_news')
KIND_KEYS['campaign_news'] = NEWS_KEYS
KIND_CHECK['campaign_news'] = check_campaign_news
KIND_BUILD['campaign_news'] = build_campaign_news
KIND_LIBRARIES['campaign_news'] = []
# ==== kind campaign_news: end ====

# ==== kind campaign_timeline: start ====
# A campaign's War Timeline, encyclopedia.cs, in the form of Dynamix's campaign\Human\encyclopedia.cs: one EncyclopediaEntry
# block for each event and encyclopediaWrite(), which writes them into the .ddb file the game reads. The 11 timeline files of
# the corpus (1261 blocks: the stock ones, Dynamix's 1998/99 copies, the French and German sets, ShatteredStar's Haunts) are
# this form with values. No community library.
TIMELINE_KEYS = ['events', 'folder']
TIMELINE_ITEM_KEYS = ['date', 'text', 'title']
TIMELINE_TITLE_MAX = 142       # the longest that shipped: the French Cybrid encyclopedia.cs
TIMELINE_TITLE_USUAL = 108     # the longest in English: stock Cybrid (Advanced)\encyclopedia.cs
TIMELINE_TEXT_MAX = 1069       # the longest that shipped: Post-Prometheus's Encyclopedia.ddb (dun_Starscaper)
TIMELINE_TEXT_USUAL = 857      # the longest in a stock file: Cybrid (Advanced)\encyclopedia.cs
TIMELINE_COUNT_USUAL = 237     # the most in one file: stock Human\encyclopedia.cs


def check_campaign_timeline(c, spec, facts, exe):
    campaign_check_folder(c, spec)
    if not ('events' in spec):
        c.err('events', 'is required: a list of at least one event')
        return
    events = spec['events']
    if not is_list(events) or len(events) < 1:
        c.err('events', 'must be a list of at least one event')
        return
    dates = []
    i = 0
    while i < len(events):
        it = events[i]
        at = 'events item ' + str(i + 1)
        if not is_obj(it):
            c.err(at, 'must be an object with the keys ' + ', '.join(TIMELINE_ITEM_KEYS))
            dates.append(None)
            i += 1
            continue
        check_keys(c, it, TIMELINE_ITEM_KEYS, at + '.')
        dates.append(campaign_check_date(c, it, at + '.'))
        tt = campaign_check_prose(c, it, 'title', False, at + '.')
        if tt is not None:
            if len(tt) > TIMELINE_TITLE_MAX:
                c.err(at + '.title', 'must be at most ' + str(TIMELINE_TITLE_MAX) + ' characters: the longest that ever '
                      'shipped (no limit of the game is known)')
            elif len(tt) > TIMELINE_TITLE_USUAL:
                c.warn(at + '.title', 'longer than ' + str(TIMELINE_TITLE_USUAL) + ' characters: no English title that '
                       'shipped is')
        tx = campaign_check_prose(c, it, 'text', True, at + '.')
        if tx is not None:
            n = campaign_rich_length(tx)
            if n > TIMELINE_TEXT_MAX:
                c.err(at + '.text', 'must be at most ' + str(TIMELINE_TEXT_MAX) + ' characters (each < counts as two): '
                      'the longest that ever shipped (no limit of the game is known)')
            elif n > TIMELINE_TEXT_USUAL:
                c.warn(at + '.text', 'longer than ' + str(TIMELINE_TEXT_USUAL) + ' characters (each < counts as two): no '
                       'event of the stock campaigns is')
        i += 1
    if len(events) > TIMELINE_COUNT_USUAL:
        c.warn('events', 'more than ' + str(TIMELINE_COUNT_USUAL) + ' items: no timeline that shipped has more')
    campaign_check_dates(c, 'events', dates)


def build_campaign_timeline(spec, facts, out):
    folder = spec['folder']
    out.append('//')
    out.append('// The War Timeline of a campaign. Save it as encyclopedia.cs in the campaign\'s own folder,')
    out.append('// campaign\\' + folder + '\\ in the game\'s folder.')
    campaign_run_steps(folder, 'encyclopedia.cs', 'Encyclopedia.ddb', 'scanX.cs', out)
    out.append('// campaign.cs names Encyclopedia.ddb in its encyclopedia line.')
    out.append('// The blocks and the last line are the form of Dynamix\'s campaign\\Human\\encyclopedia.cs.')
    out.append('')
    i = 0
    while i < len(spec['events']):
        it = spec['events'][i]
        # stock Cybrid (Advanced)\encyclopedia.cs: EncyclopediaEntry cc1 (Human starts at bb1, its news use bb too)
        out.append('EncyclopediaEntry cc' + str(i + 1))
        out.append('{')
        campaign_field(out, '\ttimelineTxt = ', it['title'], '\t\t\t@ ', False)     # stock: a tab; cc78's title in two pieces
        campaign_field(out, '   eventRichTxt = ', it['text'], '\t\t\t@ ', True)      # stock: 3 spaces; three tabs and @
        out.append('\tdate = ' + num_text(it['date']) + ';')
        out.append('};')
        out.append('')
        i += 1
    # stock Human\encyclopedia.cs, last line: encyclopediaWrite("campaign\\human\\Encyclopedia.ddb");
    out.append('encyclopediaWrite(' + campaign_quoted('campaign\\' + folder + '\\Encyclopedia.ddb') + ');')


KINDS.append('campaign_timeline')
KIND_KEYS['campaign_timeline'] = TIMELINE_KEYS
KIND_CHECK['campaign_timeline'] = check_campaign_timeline
KIND_BUILD['campaign_timeline'] = build_campaign_timeline
KIND_LIBRARIES['campaign_timeline'] = []
# ==== kind campaign_timeline: end ====

# ==== kind campaign_mission: start ====
# The script of a campaign's mission: the MissionBriefInfo block and the objectives in the form of dun_Starscaper's
# Post-Prometheus (aa6.cs), whose 12 missions write plain text where Dynamix's write string tags; the drop points
# (Dynamix's CB1.cs); the fixed functions of Dynamix's missions (HA0.cs, HA2.cs, HE2.cs); and a marked place for the
# author's own code. In the 63 campaign missions read (35 stock, 12 of Post-Prometheus, 16 of the Ghost SS Expansion) actors, orders,
# triggers and the end of the mission are the mission's own. Three of them are made when the spec asks: a group that has to be destroyed
# ("destroy", which can end the mission), a group sent along a path ("patrols"), the first nav marker ("first_nav"). No community library.
MISSION_KEYS = ['border', 'drop_points', 'end_cinematic_rec', 'end_cinematic_smk', 'end_date', 'first_nav', 'location', 'long_brief',
                'lost_text', 'media', 'mis_made', 'music', 'name', 'next_mission', 'objectives', 'operation', 'own_code', 'patrols', 'planet',
                'rewards', 'short_brief', 'sound_vol', 'straight_on', 'success_wav', 'title', 'won_text']
MISSION_DESTROY_KEYS = ['class', 'group']
MISSION_PATROL_KEYS = ['group', 'path']
MISSION_NAV_MAX = 200            # characters of first_nav's path: it stands inside a schedule() text, which must stay under 768
MISSION_OBJECTIVE_KEYS = ['destroy', 'long', 'picture', 'primary', 'short', 'start']
MISSION_DROP_KEYS = ['desc', 'name']
MISSION_BORDER_KEYS = ['center', 'lost_at', 'voice', 'warn_at']
MISSION_REWARD_KEYS = ['components', 'pilots', 'tech_level', 'vehicles', 'weapons']
MISSION_ITEM_KEYS = ['count', 'id', 'planet']
MISSION_PILOT_KEYS = ['id', 'planet']
# the ten planets of a campaign's inventories, each with its tag (*IDSTR_PLANET_MARS, stock Gui.Strings.cs)
MISSION_PLANETS = ['desert', 'europa', 'ice', 'mars', 'mercury', 'moon', 'pluto', 'temperate', 'titan', 'venus']
MISSION_PLANET_TAG = {'desert': '*IDSTR_PLANET_DESERT', 'europa': '*IDSTR_PLANET_EUROPA', 'ice': '*IDSTR_PLANET_ICE',
                      'mars': '*IDSTR_PLANET_MARS', 'mercury': '*IDSTR_PLANET_MERCURY', 'moon': '*IDSTR_PLANET_MOON',
                      'pluto': '*IDSTR_PLANET_PLUTO', 'temperate': '*IDSTR_PLANET_TEMPERATE',
                      'titan': '*IDSTR_PLANET_TITAN', 'venus': '*IDSTR_PLANET_VENUS'}
# the planet's sounds as a stock mission of that planet calls them: ce4.cs, CC3.cs, HA0.cs, ca3.cs, CB4.cs, HE3.cs, cd3.cs,
# hd2.cs, hc1.cs (all in onSPClientInit() but hd2.cs, in onMissionStart()). '' for europa: no mission is there
MISSION_SOUNDS = {'desert': 'desertSounds();', 'europa': '', 'ice': 'iceSounds();', 'mars': 'marsSounds();',
                  'mercury': 'mercurySounds();', 'moon': 'moonSounds();', 'pluto': 'plutoSounds();',
                  'temperate': 'temperateSounds();', 'titan': 'titanSounds();', 'venus': 'venusSounds();'}
MISSION_STARTS = ['active', 'ignore']
MISSION_START_TAG = {'active': '*IDSTR_OBJ_ACTIVE', 'ignore': '*IDSTR_OBJ_IGNORE'}      # the two the briefs of the corpus use
MISSION_VOICES = ['human', 'cybrid']
# the two lines at the border: HA2.cs leavingArea(), leftArea(); CB1.cs warnLeaving(), leftArea()
MISSION_VOICE_WARN = {'human': '*IDSTR_GEN_TCM1, "GEN_TCM01.wav"', 'cybrid': '*IDSTR_CYB_NEX01, "CYB_NEX01.wav"'}
MISSION_VOICE_LOST = {'human': '*IDSTR_GEN_TCM2, "GEN_TCM02.wav"', 'cybrid': '*IDSTR_CYB_NEX02, "CYB_NEX02.wav"'}
MISSION_TEXT_USUAL = 1334        # the longest shown in a briefing: IDSTR_AB2_BRF of Post-Prometheus, as the game gets it (each
                                 # line break one character; 1350 as its strings file writes it)
MISSION_OBJECTIVES_MAX = 9       # the most in one mission: stock HE1.cs, Post-Prometheus's ab6.cs
MISSION_DROPS_MAX = 3            # the most in one mission: stock CB1.cs, CC1.cs, cd1.cs, Post-Prometheus's ab6.cs
# this tool's own limits, from the borders that shipped: a warning at 1000 to 8500 m, the end at 2000 to 9000 m
MISSION_WARN_MIN = 1000
MISSION_WARN_MAX = 8500
MISSION_LOST_MIN = 2000
MISSION_LOST_MAX = 9000
MISSION_COUNT_MAX = 99           # of one reward: this tool's own limit (the missions give 1, 2 or 4)


def mission_check_text(c, obj, key, breaks, default, prefix):
    """A text of the brief that may be empty. default None: the key is required. Returns it, or None when refused."""
    if not (key in obj):
        if default is None:
            c.err(prefix + key, 'is required ("" for none)')
        return default
    v = obj[key]
    if not is_str(v):
        c.err(prefix + key, 'must be text')
        return None
    if not campaign_plain(v, breaks):
        if breaks:
            c.err(prefix + key, 'must be plain text: printable ASCII characters and line breaks (\\n in the JSON) only, '
                  'no tab and no accented letter' + bad_char(v, breaks))
        else:
            c.err(prefix + key, 'must be plain text on one line: printable ASCII characters only, no line break, no '
                  'tab and no accented letter' + bad_char(v, breaks))
        return None
    return v


def mission_check_line(c, obj, key, prefix, why):
    """A required text on one line, not blank. why: said when it is. Returns it, or None when refused."""
    if not (key in obj):
        c.err(prefix + key, 'is required')
        return None
    v = mission_check_text(c, obj, key, False, None, prefix)
    if v is not None and campaign_empty(v):
        c.err(prefix + key, 'must not be empty or only spaces: ' + why)
        return None
    mission_warn_long(c, prefix + key, v)
    return v


def mission_warn_long(c, label, v):
    # the longest known: a title of 30 characters, a location of 41, a short briefing of 85, an objective's line of 77, a
    # drop point's of 26, a chapter's name of 26; over CAMPAIGN_PIECE the text is written in pieces
    if v is not None and len(v) > CAMPAIGN_PIECE:
        c.warn(label, 'longer than ' + str(CAMPAIGN_PIECE) + ' characters: no known mission has so long a line here, and '
               'how much of it the screen shows is not known')


def mission_check_file(c, obj, key, suffixes, prefix, why):
    """A file name alone, or ''. suffixes: the ends it may have. why: a mission that names one, said in the refusals.
    Returns it ('' when the key is left out), or None when refused."""
    if not (key in obj):
        return ''
    v = obj[key]
    if not is_str(v):
        c.err(prefix + key, 'must be text')
        return None
    if len(v) == 0:
        return v
    if not name_chars_ok(v, '.-'):
        c.err(prefix + key, 'must be a file name alone: letters, digits and _ . - only, with no folder' + why)
        return None
    i = 0
    while i < len(suffixes):
        if ends_with_ci(v, suffixes[i]) and len(v) > len(suffixes[i]):
            return v
        i += 1
    c.err(prefix + key, 'must be a file name that ends with ' + ' or '.join(suffixes) + why)
    return None


def mission_check_path(c, label, v):
    """The path of an object of the mission's .mis, from MissionGroup down, with \\ or / between the names (HA2.cs:
    "MissionGroup/NavPoints/NavAlpha"; Post-Prometheus's ab6.cs: "MissionGroup\\\\DropPointGroup1\\\\north"). Returns it, or
    None when refused."""
    if not is_str(v) or not plain(v) or v.find('"') >= 0:
        c.err(label, 'must be the path of an object of the .mis, in plain text without ", such as '
              'MissionGroup/NavPoints/NavAlpha' + bad_char(v, False))
        return None
    low = lower_ascii(v)
    if low.find('missiongroup/') != 0 and low.find('missiongroup\\') != 0:
        c.err(label, 'must start with MissionGroup and a / or \\, as every path of the stock missions '
              '(MissionGroup/NavPoints/NavAlpha)')
        return None
    part = ''
    i = 0
    while i <= len(v):
        if i == len(v) or v[i] == '/' or v[i] == '\\':
            if campaign_blank(part) or part[0] == ' ' or part[len(part) - 1] == ' ':
                c.err(label, 'has an empty name in it, or a space at the end of a name: write one / or \\ between two '
                      'names (in the JSON, \\ is written \\\\)')
                return None
            part = ''
        else:
            part += v[i]
        i += 1
    return v


def mission_check_id(c, spec, key, facts):
    """A mission's file name in the key name or next_mission. Returns it, or None when refused."""
    v = check_text(c, spec, key, None, False, False)
    if v is None:
        return None
    r = campaign_mission_refusal(v, facts)
    if r is not None:
        c.err(key, r)
        return None
    w = campaign_mission_warning(v, facts)
    if w is not None:
        c.warn(key, w)
    return v


def mission_class_fault(v):
    """Why v cannot be the Script Class of vehicles whose handler this tool writes (function <class>::vehicle::onDestroyed), or None."""
    if not is_str(v) or len(v) < 1 or len(v) > CAMPAIGN_NAME_MAX or not name_chars_ok(v, ''):
        return ('must be a Script Class: letters, digits and _ only, 1 to ' + str(CAMPAIGN_NAME_MAX) + ' characters (this tool\'s own '
                'limit), such as Raiders')
    if '0' <= v[0] <= '9' or v.find('ID') == 0 or contains(CIN_WORDS, lower_ascii(v)):
        return ('"' + v + '" begins the name of a function in the script, and the game cannot read such a name: it must not start with a '
                'digit or with ID, and it must not be a word of the script language')
    return None


def mission_check_destroy(c, spec, o, at, groups, classes):
    """The key destroy of an objective. groups, classes: those of the objectives before it, in lower case; this one's are added."""
    d = o['destroy']
    if not is_obj(d):
        c.err(at + '.destroy', 'must be an object with the keys ' + ', '.join(MISSION_DESTROY_KEYS))
        return
    check_keys(c, d, MISSION_DESTROY_KEYS, at + '.destroy.')
    if not ('group' in d):
        c.err(at + '.destroy.group', 'is required: the path of the group of vehicles in the .mis')
    else:
        v = mission_check_path(c, at + '.destroy.group', d['group'])
        if v is not None:
            low = respawn_same_path(v)
            if contains(groups, low):
                c.err(at + '.destroy.group', '"' + v + '" is the group of an earlier objective: the script would hold two functions of one '
                      'name, and the second would replace the first')
            groups.append(low)
    if not ('class' in d):
        c.err(at + '.destroy.class', 'is required: the Script Class that each vehicle of the group has in the .mis')
    else:
        f = mission_class_fault(d['class'])
        if f is not None:
            c.err(at + '.destroy.class', f)
        elif contains(classes, lower_ascii(d['class'])):
            c.err(at + '.destroy.class', '"' + d['class'] + '" is the class of an earlier objective: the script would hold two functions of '
                  'one name, and the second would replace the first')
        else:
            classes.append(lower_ascii(d['class']))
    if get(o, 'start', 'active') == 'ignore':
        if get(spec, 'own_code', None) is False:
            c.err(at + '.start', 'must not be "ignore" with destroy: only an active objective is completed, and there is no code of your own '
                  'that makes this one active')
        else:
            c.warn(at + '.start', '"ignore" with destroy: when the group is destroyed before your own code makes this objective active, '
                   'nothing completes it')


def mission_check_orders(c, spec):
    """first_nav, patrols, own_code, mis_made: what the script does besides, and where the author's code stands."""
    if 'first_nav' in spec:
        v = mission_check_path(c, 'first_nav', spec['first_nav'])
        if v is not None and len(v) > MISSION_NAV_MAX:
            c.err('first_nav', 'must be ' + str(MISSION_NAV_MAX) + ' characters at most (this tool\'s own limit)')
    if 'patrols' in spec:
        lst = spec['patrols']
        if not is_list(lst) or len(lst) < 1:
            c.err('patrols', 'must be a list of at least one object with the keys ' + ', '.join(MISSION_PATROL_KEYS))
            lst = []
        seen = []
        i = 0
        while i < len(lst):
            o = lst[i]
            at = 'patrols item ' + str(i + 1)
            if not is_obj(o):
                c.err(at, 'must be an object with the keys ' + ', '.join(MISSION_PATROL_KEYS))
                i += 1
                continue
            check_keys(c, o, MISSION_PATROL_KEYS, at + '.')
            if not ('group' in o):
                c.err(at + '.group', 'is required: the path of the group of vehicles in the .mis')
            else:
                v = mission_check_path(c, at + '.group', o['group'])
                if v is not None:
                    if contains(seen, respawn_same_path(v)):
                        c.err(at + '.group', '"' + v + '" is sent along a path already: it can follow one only')
                    seen.append(respawn_same_path(v))
            if not ('path' in o):
                c.err(at + '.path', 'is required: the path of a marker, or of a group of markers, in the .mis')
            else:
                mission_check_path(c, at + '.path', o['path'])
            i += 1
    check_bool(c, spec, 'own_code', None)
    check_bool(c, spec, 'mis_made', False)


def mission_check_objectives(c, spec):
    if not ('objectives' in spec):
        c.err('objectives', 'is required: a list of 1 to 9 objectives')
        return
    lst = spec['objectives']
    if not is_list(lst) or len(lst) < 1 or len(lst) > MISSION_OBJECTIVES_MAX:
        c.err('objectives', 'must be a list of 1 to 9 objectives (no known mission has none, or more than 9)')
        return
    primaries = 0                  # those that are primary, or whose value was refused
    active = 0                     # of those, the ones that start active, or whose start was refused
    picture = None
    groups = []
    classes = []
    i = 0
    while i < len(lst):
        o = lst[i]
        at = 'objectives item ' + str(i + 1)
        if not is_obj(o):
            c.err(at, 'must be an object with the keys ' + ', '.join(MISSION_OBJECTIVE_KEYS))
            primaries += 1
            active += 1
            i += 1
            continue
        check_keys(c, o, MISSION_OBJECTIVE_KEYS, at + '.')
        pr = get(o, 'primary', True)
        if not is_bool(pr):
            c.err(at + '.primary', 'must be true or false')
            pr = None
        st = check_enum(c, o, 'start', MISSION_STARTS, 'active', at + '.')
        if pr is not False:
            primaries += 1
            if st != 'ignore':
                active += 1
        mission_check_line(c, o, 'short', at + '.', 'it is the line in the list of objectives')
        mission_check_text(c, o, 'long', True, '', at + '.')
        pic = mission_check_file(c, o, 'picture', ['.bmp'], at + '.', ' (Post-Prometheus: "aa6_obj1.bmp"), or "" for none')
        if pic is not None and len(pic) > 0 and picture is None:
            picture = i
        if 'destroy' in o:
            mission_check_destroy(c, spec, o, at, groups, classes)
        i += 1
    if primaries == 0:
        c.err('objectives', 'must have at least one primary objective: the primary ones decide whether the mission is '
              'won (every known mission has one)')
    elif active == 0:
        c.warn('objectives', 'no primary objective starts active: every known mission starts with one, and an objective on '
               'ignore does not stand in the way of a win')
    if picture is not None:
        c.warn('objectives', 'a picture is named, first in item ' + str(picture + 1) + ': the file must lie beside the '
               'mission (the shipped ones are 235 x 212 pixels, 8 bit)')


def mission_check_drops(c, spec):
    if not ('drop_points' in spec):
        return
    lst = spec['drop_points']
    if not is_list(lst) or len(lst) > MISSION_DROPS_MAX:
        c.err('drop_points', 'must be a list of at most 3 drop points (no known mission has more)')
        return
    i = 0
    while i < len(lst):
        o = lst[i]
        at = 'drop_points item ' + str(i + 1)
        if not is_obj(o):
            c.err(at, 'must be an object with the keys ' + ', '.join(MISSION_DROP_KEYS))
        else:
            check_keys(c, o, MISSION_DROP_KEYS, at + '.')
            if not ('name' in o):
                c.err(at + '.name', 'is required: the path of the drop point in the .mis')
            else:
                mission_check_path(c, at + '.name', o['name'])
            mission_check_line(c, o, 'desc', at + '.', 'it is the text the player chooses by')
        i += 1


def mission_check_border(c, spec):
    if not ('border' in spec):
        return
    b = spec['border']
    if not is_obj(b):
        c.err('border', 'must be an object with the keys ' + ', '.join(MISSION_BORDER_KEYS))
        return
    check_keys(c, b, MISSION_BORDER_KEYS, 'border.')
    if not ('center' in b):
        c.err('border.center', 'is required: the path of the object in the .mis that the distances are measured from')
    else:
        mission_check_path(c, 'border.center', b['center'])
    if not ('warn_at' in b):
        c.err('border.warn_at', 'is required: the distance of the warning, in metres')
    if not ('lost_at' in b):
        c.err('border.lost_at', 'is required: the distance at which the mission is lost, in metres')
    wa = check_whole(c, b, 'warn_at', None, MISSION_WARN_MIN, MISSION_WARN_MAX, ' metres (this tool\'s own limits: the '
                     'smallest and the largest that shipped)', 'border.')
    lo = check_whole(c, b, 'lost_at', None, MISSION_LOST_MIN, MISSION_LOST_MAX, ' metres (this tool\'s own limits: the '
                     'smallest and the largest that shipped)', 'border.')
    if wa is not None and lo is not None and wa >= lo:
        c.err('border.lost_at', 'must be more than warn_at: the warning comes first (HA2.cs: 3800, then 4200)')
    check_enum(c, b, 'voice', MISSION_VOICES, 'human', 'border.')


def mission_check_rewards(c, spec, facts):
    if not ('rewards' in spec):
        return
    r = spec['rewards']
    if not is_obj(r):
        c.err('rewards', 'must be an object with the keys ' + ', '.join(MISSION_REWARD_KEYS))
        return
    check_keys(c, r, MISSION_REWARD_KEYS, 'rewards.')
    given = 0
    if 'tech_level' in r:
        given += 1
        check_whole(c, r, 'tech_level', None, 1, 10, ' (the stock campaigns start at 3; missionStdLib.cs raises it to 10)',
                    'rewards.')
    lists = [['vehicles', 'vehicle'], ['weapons', 'weapon'], ['components', 'component'], ['pilots', '']]
    k = 0
    while k < len(lists):
        key = lists[k][0]
        pilots = key == 'pilots'
        keys = MISSION_PILOT_KEYS if pilots else MISSION_ITEM_KEYS
        lst = get(r, key, [])
        if not is_list(lst):
            c.err('rewards.' + key, 'must be a list of objects with the keys ' + ', '.join(keys))
            given += 1
            lst = []
        given += len(lst)
        unknown = None
        unnamed = None
        i = 0
        while i < len(lst):
            o = lst[i]
            at = 'rewards.' + key + ' item ' + str(i + 1)
            if not is_obj(o):
                c.err(at, 'must be an object with the keys ' + ', '.join(keys))
                i += 1
                continue
            check_keys(c, o, keys, at + '.')
            if not ('planet' in o):
                c.err(at + '.planet', 'is required: the planet whose stores get it' + ('' if pilots else ', or stash'))
            elif pilots:
                # hu_planet_init.cs on inventoryPilotSet: "a planet name (cannot use the stash here)"; no script does
                check_enum(c, o, 'planet', MISSION_PLANETS, None, at + '.')
            else:
                places = ['stash']
                j = 0
                while j < len(MISSION_PLANETS):
                    places.append(MISSION_PLANETS[j])
                    j += 1
                check_enum(c, o, 'planet', places, None, at + '.')
            if not ('id' in o):
                c.err(at + '.id', 'is required')
            elif pilots:
                n = check_whole(c, o, 'id', None, 1, BIG, '', at + '.')
                if (n is not None and unknown is None and not contains(facts['squad_pilots']['DatPilot_hu.cs'], n)
                        and not contains(facts['squad_pilots']['DatPilot_cy.cs'], n)):
                    unknown = i
            elif not is_whole(o['id']) or not contains(facts['data'][lists[k][1]], int(o['id'])):
                # the id itself is not repeated, as in check_items()
                c.err(at + '.id', 'is not a ' + lists[k][1] + ' id the stock data files define')
            elif key == 'vehicles' and unnamed is None and not (num_text(o['id']) in facts['names']['vehicle']):
                unnamed = i
            if not pilots:
                if not ('count' in o):
                    c.err(at + '.count', 'is required: how many of it')
                check_whole(c, o, 'count', None, 1, MISSION_COUNT_MAX, ' (this tool\'s own limit)', at + '.')
            i += 1
        if unknown is not None:
            c.warn('rewards.pilots', 'item ' + str(unknown + 1) + ' is no squad pilot of the stock DatPilot_hu.cs or '
                   'DatPilot_cy.cs: the campaign\'s own pilot file must have it')
        if unnamed is not None:
            # drones, artillery and flyers have vehicle ids too (datVehicle.cs), and 150 is a vehicle and a weapon
            c.warn('rewards.vehicles', 'item ' + str(unnamed + 1) + ' is a vehicle that no stock server config names and no '
                   'finished campaign gives: check that it is not the number of a weapon or a component')
        k += 1
    if given == 0:
        c.err('rewards', 'must give something: leave the key out for a mission without rewards')


def check_campaign_mission(c, spec, facts, exe):
    if not ('name' in spec):
        c.err('name', 'is required: the mission\'s file name, without .cs')
    name = mission_check_id(c, spec, 'name', facts)
    # left out, the screen shows filler text of its own in the place of campaign and location ("Yoke Offensive", "Mole
    # Deep") [R, retail 1.000], and every known brief gives all three a text
    mission_check_line(c, spec, 'title', '', 'every known mission has one')
    mission_check_line(c, spec, 'operation', '', 'every known mission has one')
    if not ('planet' in spec):
        c.err('planet', 'is required: one of ' + ', '.join(MISSION_PLANETS))
    elif check_enum(c, spec, 'planet', MISSION_PLANETS, None) == 'europa':
        c.warn('planet', 'no stock campaign has a mission on europa, and no stock inventory file fills its stores: your '
               'campaign needs an inventory file of its own that does, or use_planet_inv false')
    mission_check_line(c, spec, 'location', '', 'every known mission has one')
    if not ('end_date' in spec):
        c.err('end_date', 'is required: the date the campaign has after this mission, 8 digits (stock Human 28281131) or '
              '7 (stock Cybrid 3584500)')
    d = check_whole(c, spec, 'end_date', None, 0, CAMPAIGN_DATE_MAX, ' (8 digits, as stock Human 28281131, or 7, as '
                    'stock Cybrid 3584500; no point)')
    if d is not None and d < 1000000:
        c.warn('end_date', 'fewer than 7 digits: the missions of the known campaigns have 8, those of a Cybrid campaign 7')
    texts = [['short_brief', False], ['long_brief', True], ['won_text', True], ['lost_text', True]]
    i = 0
    while i < len(texts):
        k = texts[i][0]
        t = mission_check_text(c, spec, k, texts[i][1], None, '')
        if t is not None:
            if campaign_empty(t):
                c.warn(k, 'empty: every known mission has a text here')
            elif not texts[i][1]:
                mission_warn_long(c, k, t)
            elif campaign_rich_length(t) > MISSION_TEXT_USUAL:
                c.warn(k, 'longer than ' + str(MISSION_TEXT_USUAL) + ' characters (each < counts as two): no text of a '
                       'known briefing is')
        i += 1
    if 'next_mission' in spec and spec['next_mission'] != '':
        nx = mission_check_id(c, spec, 'next_mission', facts)
        if nx is not None and name is not None and lower_ascii(nx) == lower_ascii(name):
            # a run: a block that names its own mission loads it again after its debriefing [R, retail 1.000]
            c.err('next_mission', 'must not be this mission itself: it would be played again and again')
    md = mission_check_file(c, spec, 'media', ['.bmp', '.smk'], '', ' (Post-Prometheus: "aa3_brief.bmp"; the stock '
                            'missions: "ha0_briefing.smk"), or "" for none')
    if md is not None and len(md) > 0:
        c.warn('media', 'a file is named: a picture must lie beside the mission (the shipped ones are 235 x 212 pixels, 8 '
               'bit); the stock films lie in data\\movies')
    sv = mission_check_file(c, spec, 'sound_vol', ['.vol'], '', ' (Post-Prometheus: "ab4.vol"), or "" for none')
    if sv is not None and len(sv) > 0:
        c.warn('sound_vol', 'a sound volume is named: the file must lie beside the mission')
    sw = mission_check_file(c, spec, 'success_wav', ['.wav'], '', ' (stock "HA0_Debriefing.wav"), or "" for none')
    if sw is not None and len(sw) > 0 and sv is not None and len(sv) == 0:
        c.warn('success_wav', 'named without sound_vol: every known mission that names this sound also names a sound volume '
               '(the stock sounds are in it)')
    mission_check_file(c, spec, 'end_cinematic_rec', ['.rec'], '', ' (stock "cinHB.rec"), or "" for none')
    mission_check_file(c, spec, 'end_cinematic_smk', ['.smk'], '', ' (stock "cin_HB.smk"), or "" for none')
    so = check_bool(c, spec, 'straight_on', False)
    if so is True and get(spec, 'next_mission', '') == '':
        c.warn('straight_on', 'true, but no mission follows this one: no known mission does this')
    mission_check_objectives(c, spec)
    mission_check_drops(c, spec)
    if not ('music' in spec):
        c.err('music', 'is required: a list of at least one track name (every stock mission starts its music)')
    else:
        m = spec['music']
        if not is_list(m) or len(m) < 1:
            c.err('music', 'must be a list of at least one track name')
        else:
            # a name is matched whatever its case, as in map_script (HA0.cs: cdAudioCycle(ss3, cyberntx, ss4);)
            i = 0
            while i < len(m):
                t = m[i]
                found = False
                if is_str(t) and plain(t):
                    j = 0
                    while j < len(facts['cd_tracks']):
                        if lower_ascii(facts['cd_tracks'][j]) == lower_ascii(t):
                            found = True
                        j += 1
                if not found:
                    music_unknown(c, 'music', i, t, facts)
                i += 1
    mission_check_border(c, spec)
    mission_check_rewards(c, spec, facts)
    mission_check_orders(c, spec)


def mission_brief_line(out, field, value):
    """One field of a brief block in Post-Prometheus's layout: three spaces, the name filled up to 21 characters, '= '."""
    out.append(mission_lead(field) + value + ';')


def mission_lead(field):
    s = '   ' + field
    while len(s) < 24:
        s += ' '
    return s + '= '


def mission_brief_text(out, field, s, rich):
    # aa6.cs, failDescRichText: three tabs and @ before each further piece. A field that is one line in every known mission
    # (campaign, title, location, shortDesc, shortTxt, a drop point's desc) is cut in the same form over 90 characters
    campaign_field(out, mission_lead(field), s, '\t\t\t@', rich)


def mission_place(planet):
    return '-1' if planet == 'stash' else planet          # -1: the player's own stores (aa6.cs: InventoryWeaponAdjust(-1, 150, 1);)


def mission_head(spec, out):
    """What the script's head says of its content."""
    name = spec['name']
    own = get(spec, 'own_code', None)
    does = []
    rest = []                      # the objectives nothing here completes
    ends = False
    i = 0
    while i < len(spec['objectives']):
        o = spec['objectives'][i]
        if 'destroy' in o:
            does.append('objective ' + str(i + 1) + ' is completed when every vehicle in ' + o['destroy']['group'] + ' is destroyed (their Script '
                        'Class: ' + o['destroy']['class'] + ')')
            if get(o, 'primary', True):
                ends = True
        else:
            rest.append(str(i + 1))
        i += 1
    if ends:
        does.append('the mission is won when the last primary objective is completed in this way')
    lst = get(spec, 'patrols', [])
    i = 0
    while i < len(lst):
        does.append('the vehicles in ' + lst[i]['group'] + ' go along ' + lst[i]['path'])
        i += 1
    if 'first_nav' in spec:
        does.append('the player is shown the way to ' + spec['first_nav'])
    out.append('//')
    out.append('// A mission of a campaign. Save it as ' + name + '.cs in the campaign\'s own folder, beside ' + name + '.mis.')
    out.append('//')
    if len(does) == 0 and own is None:
        out.append('// THIS IS NO FINISHED MISSION. It holds the briefing, the objectives and the fixed functions. Nothing in it')
        out.append('// makes an enemy, gives an order or notices a victory. That is your own code: its place is marked at the')
        out.append('// end of this file. When the player has won, your code calls  win();')
    else:
        out.append('// NOT YET RUN IN THE GAME. It holds the briefing, the objectives and the fixed functions.' +
                   (' And this:' if len(does) > 0 else ''))
        i = 0
        while i < len(does):
            out.append('//   ' + does[i])
            i += 1
        if len(rest) > 0:
            out.append('// Nothing in this file completes objective ' + ', '.join(rest) + '.')
        if own is None:
            out.append('// The place for your own code is marked at the end of this file. When the player has won, your code calls  win();')
        else:
            out.append('//')
            out.append('// DO NOT WRITE INTO THIS FILE: the tool writes it anew each time.')
            if own:
                out.append('// Your own code goes into ' + name + '_code.cs, in the same folder. This file loads it with its last line, and')
                out.append('// onSPClientInit() calls your function init() when the mission is ready. When the player has won, your code')
                out.append('// calls  win();')
            else:
                out.append('// For code of your own, write "own_code": true for this mission. The code then goes into ' + name + '_code.cs.')


def mission_scheduled(text):
    """A line of script as the text of schedule(): each \\ and each " with a \\ before it."""
    out = ''
    i = 0
    while i < len(text):
        if text[i] == '\\' or text[i] == '"':
            out += '\\'
        out += text[i]
        i += 1
    return '"' + out + '"'


def build_campaign_mission(spec, facts, out):
    name = spec['name']
    own = get(spec, 'own_code', None)
    drops = get(spec, 'drop_points', [])
    n_obj = len(spec['objectives'])
    line = '//------------------------------------------------------------------------------'
    mission_head(spec, out)
    if 'border' in spec:
        out.append('// The mission is lost when the player goes too far away: leftArea().')
    out.append('//')
    out.append('// The blocks have the form of dun_Starscaper\'s Post-Prometheus campaign (aa6.cs), the functions that of')
    out.append('// Dynamix\'s missions (HA0.cs, HA2.cs, HE2.cs).')
    out.append('')
    out.append('MissionBriefInfo missionBriefInfo')                    # Post-Prometheus aa6.cs, its fields in its order
    out.append('{')
    mission_brief_text(out, 'campaign', spec['operation'], False)
    mission_brief_text(out, 'title', spec['title'], False)
    mission_brief_line(out, 'planet', MISSION_PLANET_TAG[spec['planet']])
    mission_brief_text(out, 'location', spec['location'], False)
    mission_brief_line(out, 'dateOnMissionEnd', num_text(spec['end_date']))
    if len(spec['short_brief']) == 0:
        mission_brief_line(out, 'shortDesc', '""')
    else:
        mission_brief_text(out, 'shortDesc', spec['short_brief'], False)
    # < in the three rich texts: aa6.cs "Under the leadership of <<Second-Thought\/\/Giver-of-Will>, ..."
    rich = [['longDescRichText', 'long_brief'], ['successDescRichText', 'won_text'], ['failDescRichText', 'lost_text']]
    i = 0
    while i < len(rich):
        if i == 1:
            mission_brief_line(out, 'media', '"' + get(spec, 'media', '') + '"')
        if len(spec[rich[i][1]]) == 0:
            mission_brief_line(out, rich[i][0], '""')
        else:
            mission_brief_text(out, rich[i][0], spec[rich[i][1]], True)
        i += 1
    mission_brief_line(out, 'nextMission', '"' + get(spec, 'next_mission', '') + '"')      # ab6.cs: nextMission = "";
    if get(spec, 'straight_on', False):
        mission_brief_line(out, 'scrambleNextMission', 'true')                             # aa1.cs
    mission_brief_line(out, 'soundVol', '"' + get(spec, 'sound_vol', '') + '"')
    mission_brief_line(out, 'successWavFile', '"' + get(spec, 'success_wav', '') + '"')
    if 'end_cinematic_rec' in spec:
        mission_brief_line(out, 'endCinematicRec', '"' + spec['end_cinematic_rec'] + '"')  # ab5.cs
    if 'end_cinematic_smk' in spec:
        mission_brief_line(out, 'endCinematicSmk', '"' + spec['end_cinematic_smk'] + '"')  # stock ha6.cs, after endCinematicRec
    out.append('};')
    i = 0
    while i < n_obj:
        o = spec['objectives'][i]
        out.append('')
        out.append('MissionBriefObjective missionObjective' + str(i + 1))                  # Post-Prometheus ab4.cs
        out.append('{')
        mission_brief_line(out, 'isPrimary', tf_lower(get(o, 'primary', True)))
        mission_brief_line(out, 'status', MISSION_START_TAG[get(o, 'start', 'active')])
        mission_brief_text(out, 'shortTxt', o['short'], False)
        if len(get(o, 'long', '')) == 0:
            mission_brief_line(out, 'longTxt', '""')                                       # ab4.cs, its objective 2
        else:
            mission_brief_text(out, 'longTxt', o['long'], False)
        mission_brief_line(out, 'bmpName', '"' + get(o, 'picture', '') + '"')
        out.append('};')
        i += 1
    i = 0
    while i < len(drops):
        o = drops[i]
        out.append('')
        out.append('DropPoint dropPoint' + str(i + 1))                                     # stock CB1.cs: DropPoint drop1; HA0.cs dropPoint1
        out.append('{')
        out.append('   name = ' + campaign_quoted(o['name']) + ';')
        campaign_field(out, '   desc = ', o['desc'], '\t\t\t@', False)
        out.append('};')
        i += 1
    out.append('')
    out.append('function player::onAdd(%this)')                                            # stock HA2.cs
    out.append('{')
    out.append('   $playerNum = %this;')
    out.append('}')
    out.append('')
    out.append('function vehicle::onAdd(%this)')                                           # stock HE2.cs
    out.append('{')
    out.append('   if(playerManager::vehicleIdToPlayerNum(%this) == $playerNum)')
    out.append('   {')
    out.append('      $playerId = %this;')
    out.append('   }')
    out.append('}')
    out.append('')
    out.append('function onMissionStart()')
    out.append('{')
    # Post-Prometheus ab4.cs: flushConsoleScheduler();	//To prevent self-scheduling functions from ghosting over
    out.append('   flushConsoleScheduler();     // stops the repeating checks of the mission before')
    quoted = []
    i = 0
    while i < len(spec['music']):
        quoted.append('"' + spec['music'][i] + '"')
        i += 1
    out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')      # stock HA0.cs; the names in quotes as in stock DM_Avalanche.cs
    out.append('}')
    out.append('')
    # the game calls onMissionStart(), then the player's vehicle::onAdd(), then this [R, retail 1.000 and 1.003r]: the
    # flush above does not reach the checks started here, and $playerId is set
    out.append('function onSPClientInit()')                                                # stock HA0.cs
    out.append('{')
    if MISSION_SOUNDS[spec['planet']] != '':
        out.append('   ' + MISSION_SOUNDS[spec['planet']])
    if 'border' in spec:
        b = spec['border']
        voice = get(b, 'voice', 'human')
        center = campaign_quoted(b['center'])
        # stock HA2.cs, in its init(), which its onSPClientInit() calls
        out.append('   checkBoundary(leave, $playerId, ' + center + ', ' + num_text(b['warn_at']) + ', leavingArea);')
        out.append('   checkBoundary(leave, $playerId, ' + center + ', ' + num_text(b['lost_at']) + ', leftArea);')
    if 'first_nav' in spec:
        # stock HA0.cs, initPlayer(): schedule("setNavMarker(\"MissionGroup/navMarkers/navAlpha\", true, -1);", 2.0);
        out.append('   schedule(' + mission_scheduled('setNavMarker(' + campaign_quoted(spec['first_nav']) + ', true, -1);') + ', 2.0);')
    lst = get(spec, 'patrols', [])
    i = 0
    while i < len(lst):
        # stock HA0.cs, initGuard(): order($guard, Guard, "MissionGroup/guardGroup/route"); the group by its path as in stock CE2.cs
        out.append('   order(' + campaign_quoted(lst[i]['group']) + ', Guard, ' + campaign_quoted(lst[i]['path']) + ');')
        i += 1
    if own is True:
        out.append('   init();')                                                           # stock HC2.cs, CA4.cs
    out.append('}')
    if 'border' in spec:
        out.append('')
        out.append('function leavingArea()')                                               # stock HA2.cs
        out.append('{')
        out.append('   if($playerId.leavingArea != True)')
        out.append('   {')
        out.append('      $playerId.leavingArea = True;')
        out.append('      Say(0, 9999, ' + MISSION_VOICE_WARN[voice] + ');')
        out.append('   }')
        out.append('}')
        out.append('')
        out.append('function leftArea()')                                                  # stock HA2.cs
        out.append('{')
        out.append('   if($playerId.leftArea != True)')
        out.append('   {')
        out.append('      $playerId.leftArea = True;')
        out.append('      Say(0, 9999, ' + MISSION_VOICE_LOST[voice] + ');')
        out.append('      forceToDebrief(*IDSTR_MISSION_FAILED);')
        out.append('   }')
        out.append('}')
    i = 0
    while i < n_obj:
        o = spec['objectives'][i]
        if 'destroy' in o:
            # stock CE2.cs, Convoy::vehicle::onDestroyed(), with one group. As a whole this function is in no script. Only a primary
            # objective can be the last one the mission waits for, so only its function ends the mission: the rewards come once
            status = 'missionObjective' + str(i + 1) + '.status'
            out.append('')
            out.append('function ' + o['destroy']['class'] + '::vehicle::onDestroyed(%this, %who)')
            out.append('{')
            out.append('   if(isGroupDestroyed(' + campaign_quoted(o['destroy']['group']) + ') && ' + status + ' == *IDSTR_OBJ_ACTIVE)')
            out.append('   {')
            out.append('      ' + status + ' = *IDSTR_OBJ_COMPLETED;')
            if get(o, 'primary', True):
                out.append('      if(missionObjStatus() == ALL_COMPLETED)')
                if 'rewards' in spec:
                    out.append('      {')
                    out.append('         doInventory();')
                    out.append('         schedule("forceToDebrief();", 3.0);')
                    out.append('      }')
                else:
                    out.append('         schedule("forceToDebrief();", 3.0);')
            out.append('   }')
            out.append('}')
        i += 1
    if 'rewards' in spec:
        r = spec['rewards']
        out.append('')
        out.append('function doInventory()')                                               # Post-Prometheus ab1.cs, aa4.cs
        out.append('{')
        if 'tech_level' in r:
            out.append('   campaignInfo.techlevel=' + num_text(r['tech_level']) + ';')
        lists = [['vehicles', 'inventoryVehicleAdjust', 'vehicle'], ['weapons', 'inventoryWeaponAdjust', 'weapon'],
                 ['components', 'inventoryComponentAdjust', 'component']]
        k = 0
        while k < len(lists):
            lst = get(r, lists[k][0], [])
            i = 0
            while i < len(lst):
                n = num_text(lst[i]['id'])
                line2 = ('   ' + lists[k][1] + '(' + mission_place(lst[i]['planet']) + ', ' + n + ', ' +
                         num_text(lst[i]['count']) + ');')
                if n in facts['names'][lists[k][2]]:
                    line2 = line2 + ' //' + facts['names'][lists[k][2]][n]
                out.append(line2)
                i += 1
            k += 1
        lst = get(r, 'pilots', [])
        i = 0
        while i < len(lst):
            out.append('   inventoryPilotSet(' + lst[i]['planet'] + ', ' + num_text(lst[i]['id']) + ', true);')   # aa4.cs
            i += 1
        out.append('}')
    out.append('')
    if own is False:
        out.append('// Nothing in this file calls this. Typed into the console of the game, it ends the mission as won.')
    elif 'rewards' in spec:
        out.append('// Your own code calls this when the player has won. Call it once: each call gives the rewards again.')
    else:
        out.append('// Your own code calls this when the player has won. Call it once.')
    out.append('function win()')                                                           # stock HA0.cs, HA2.cs
    out.append('{')
    i = 0
    while i < n_obj:
        out.append('   missionObjective' + str(i + 1) + '.status = *IDSTR_OBJ_COMPLETED;')
        i += 1
    if 'rewards' in spec:
        out.append('   doInventory();')                                                    # Post-Prometheus ab2.cs, win()
    out.append('   schedule("forceToDebrief();", 3.0);')                                   # stock HA2.cs
    out.append('}')
    if own is False:
        return
    out.append('')
    if own is True:
        out.append('// Your own code. It is read last: a function in it replaces one of the same name above.')
        out.append('exec("' + name + '_code.cs");')                                        # Post-Prometheus aa1.cs: exec("PPcampaignStdLib.cs");
        return
    out.append(line)
    out.append('// YOUR OWN CODE STARTS HERE')
    out.append('//')
    out.append('// What may stand here, as in the missions of Dynamix and dun_Starscaper:')
    out.append('//   your own functions: vehicles, orders, talk, checks')
    out.append('//   function vehicle::onDestroyed(%this, %who): the game calls it when a vehicle is destroyed')
    out.append('//   function trigger::onEnter(%this, %object): the game calls it when something enters a trigger')
    out.append('//   your own Pilot blocks and newFormation() lines')
    out.append('//')
    out.append('// The start: add a line to onSPClientInit() above that calls your own set-up function.')
    out.append('// Won:  win();')
    out.append('// Lost: set a primary objective to *IDSTR_OBJ_FAILED, then forceToDebrief();')           # stock HB4.CS
    out.append('// Do not write a function again that stands above: the game keeps only the last one.')
    out.append('//')
    out.append('// What this file has set for you:')
    out.append('//   $playerNum      the player\'s number')
    out.append('//   $playerId       the player\'s vehicle')
    if len(drops) > 0:
        out.append('//   $client::DropPointName      the path of the drop point the player chose (the game sets it)')   # stock CC1.cs
    out.append('//   missionObjective1.status    how an objective stands: *IDSTR_OBJ_ACTIVE, *IDSTR_OBJ_COMPLETED,')
    out.append('//                               *IDSTR_OBJ_FAILED or *IDSTR_OBJ_IGNORE')
    out.append(line)


KINDS.append('campaign_mission')
KIND_KEYS['campaign_mission'] = MISSION_KEYS
KIND_CHECK['campaign_mission'] = check_campaign_mission
KIND_BUILD['campaign_mission'] = build_campaign_mission
KIND_LIBRARIES['campaign_mission'] = []
# ==== kind campaign_mission: end ====

# ==== kind campaign_folder: start ====
# A whole campaign's folder from one spec. It joins the four campaign kinds above and adds nothing to a script: each .cs
# file is what build() of its own kind gives for the part of the spec that belongs to it. Only this kind makes several
# files, so it has build_files() in the place of build(). Its readme.txt is no script: plain text of this tool's own.
FOLDER_KEYS = ['campaign', 'events', 'folder', 'missions', 'news']
FOLDER_CAMPAIGN_KEYS = ['campaign_end_smk', 'cinematic_rec', 'inventory_file', 'name', 'pilot_file', 'player_race',
                        'player_team', 'start_date', 'tech_level', 'use_planet_inv']
FOLDER_STAND_IN = 'Campaign'        # a folder's name for the checks of the parts: the real one is checked once, by itself


def folder_cybrid(cp):
    return get(cp, 'player_race', 'human_rebel') == 'cybrid'


def folder_mission_name(missions, i):
    """The name of mission i (from 0) as the spec gives it, or None when there is none."""
    if is_list(missions) and i < len(missions) and is_obj(missions[i]) and 'name' in missions[i]:
        return missions[i]['name']
    return None


def folder_campaign_spec(spec, folder):
    """The part of the spec for campaign_definition. folder: the folder's name."""
    cp = spec['campaign']
    out = {}
    i = 0
    while i < len(FOLDER_CAMPAIGN_KEYS):
        k = FOLDER_CAMPAIGN_KEYS[i]
        if k in cp:
            out['cur_date' if k == 'start_date' else k] = cp[k]
        i += 1
    if not ('name' in out):
        out['name'] = folder
    if folder_cybrid(cp):
        # stock campaign\Cybrid (Advanced)\campaign.cs: exec("DatPilot_cy.cs"); exec("cy_planet_init.cs");
        if not ('pilot_file' in out):
            out['pilot_file'] = 'DatPilot_cy.cs'
        if not ('inventory_file' in out):
            out['inventory_file'] = 'cy_planet_init.cs'
    out['cur_mission'] = folder_mission_name(get(spec, 'missions', None), 0)
    # with the folder, as Haunts' campaign.cs: scanX = "campaign\\haunts\\scanX.ddb"; the bare name may open the news of
    # another campaign where the game's search path names its folder
    out['scan_x'] = 'campaign\\' + folder + '\\scanX.ddb'
    out['encyclopedia'] = 'campaign\\' + folder + '\\encyclopedia.ddb'
    out['flush_old_news'] = True
    return out


def folder_mission_spec(spec, i):
    """The part of the spec for campaign_mission: mission i (from 0), with the name of the one after it."""
    missions = spec['missions']
    out = {}
    j = 0
    while j < len(MISSION_KEYS):
        k = MISSION_KEYS[j]
        if k in missions[i]:
            out[k] = missions[i][k]
        j += 1
    if i < len(missions) - 1:
        out['next_mission'] = folder_mission_name(missions, i + 1)
    else:
        out['next_mission'] = ''
        if not ('end_date' in out):
            # stock Mission.Strings.cs: IDSTR_HE3_DATE = 00202304, "99999999"; // the date after last mission is infinite
            # (Cybrid: IDSTR_CE4_DATE = 00206503, "9999999";)
            out['end_date'] = 9999999 if folder_cybrid(spec['campaign']) else CAMPAIGN_DATE_MAX
    return out


def folder_take(c, sub, place, old, new, derived):
    """Moves the messages of a part's own check (sub) into c, with their place in front. old, new: a key that has another
    name in this kind's spec. derived: a key this kind fills in itself; a fault in it is a fault of a mission's name, which
    is told there, so its messages are left out."""
    pairs = [[sub.errors, c.errors], [sub.warnings, c.warnings]]
    p = 0
    while p < len(pairs):
        i = 0
        while i < len(pairs[p][0]):
            m = pairs[p][0][i]
            if m.find(derived + ': ') != 0:
                if m.find(old + ': ') == 0:
                    m = new + m[len(old):]
                pairs[p][1].append(place + m)
            i += 1
        p += 1


def folder_without(messages, key):
    """The messages but those on this key."""
    out = []
    i = 0
    while i < len(messages):
        if messages[i].find(key + ': ') != 0:
            out.append(messages[i])
        i += 1
    return out


def folder_check_digits(c, label, d, race):
    """True when the date d has the digits of the player's race, or when the race itself is refused."""
    if race == 'cybrid' and (d < 1000000 or d > 9999999):
        c.err(label, 'must have 7 digits: the player is a Cybrid (stock Cybrid 3583860)')
        return False
    if race != 'cybrid' and contains(CAMPAIGN_RACES, race) and d < 10000000:
        c.err(label, 'must have 8 digits: the player is human (stock Human 28281002)')
        return False
    return True


def folder_check_own_files(c, cp, missions):
    """The pilot and the inventory file are scripts the author brings (or stock ones). campaign.cs runs both, so one with
    the name of a file this tool writes would run campaign.cs again, or a mission at NEW GAME."""
    keys = ['pilot_file', 'inventory_file']
    k = 0
    while k < len(keys):
        v = get(cp, keys[k], None)
        if is_str(v) and plain(v):
            last = ''                  # the name after the last \, lower case
            i = 0
            while i < len(v):
                if v[i] == '\\':
                    last = ''
                else:
                    last += v[i]
                i += 1
            last = lower_ascii(last)
            own = last == 'campaign.cs' or last == 'scanx.cs' or last == 'encyclopedia.cs'
            i = 0
            while is_list(missions) and i < len(missions):
                nm = folder_mission_name(missions, i)
                if is_str(nm) and plain(nm) and last == lower_ascii(nm) + '.cs':
                    own = True
                i += 1
            if own:
                c.err('campaign.' + keys[k], 'has the name of a file this tool writes: give the script with the ' +
                      ('pilots' if keys[k] == 'pilot_file' else 'planets\' stores') + ' a name of its own')
        k += 1


def folder_check_campaign(c, spec, facts, exe):
    """Checks the object campaign. Returns the start date, or None when it is missing or refused."""
    if not ('campaign' in spec):
        c.err('campaign', 'is required: an object with the campaign\'s start_date at least')
        return None
    cp = spec['campaign']
    if not is_obj(cp):
        c.err('campaign', 'must be an object with the keys ' + ', '.join(FOLDER_CAMPAIGN_KEYS))
        return None
    check_keys(c, cp, FOLDER_CAMPAIGN_KEYS, 'campaign.')
    sub = Checker()
    check_campaign(sub, folder_campaign_spec(spec, FOLDER_STAND_IN), facts, exe)
    folder_take(c, sub, 'campaign.', 'cur_date', 'start_date', 'cur_mission')
    folder_check_own_files(c, cp, get(spec, 'missions', None))
    d = get(cp, 'start_date', None)
    if not is_whole(d) or d < 0 or d > CAMPAIGN_DATE_MAX:
        return None
    if not folder_check_digits(c, 'campaign.start_date', d, get(cp, 'player_race', 'human_rebel')):
        return None
    return d


def folder_check_missions(c, spec, start, facts, exe):
    """Checks the list of missions. start: the campaign's start date, or None. Returns the end date of each mission, None
    for a missing or refused one."""
    dates = []
    if not ('missions' in spec):
        c.err('missions', 'is required: a list of at least one mission, in the order they are played')
        return dates
    lst = spec['missions']
    if not is_list(lst) or len(lst) < 1:
        c.err('missions', 'must be a list of at least one mission, in the order they are played')
        return dates
    cp = get(spec, 'campaign', None)
    if not is_obj(cp):
        cp = {}
    race = get(cp, 'player_race', 'human_rebel')
    inv = get(cp, 'inventory_file', 'cy_planet_init.cs' if folder_cybrid(cp) else 'hu_planet_init.cs')
    fills = None                   # the planets the inventory file fills, where it is a stock one
    if is_str(inv) and plain(inv) and lower_ascii(inv) in facts['inventory_planets']:
        fills = facts['inventory_planets'][lower_ascii(inv)]
    names = []
    codes = []                     # the file of the author's own code of each mission that has one, without .cs, and its mission
    before = start
    before_is = 'campaign.start_date'
    i = 0
    while i < len(lst):
        m = lst[i]
        at = 'missions[' + str(i + 1) + ']'
        if not is_obj(m):
            c.err(at, 'must be an object with the keys of a mission (name, title, ...)')
            names.append(None)
            dates.append(None)
            i += 1
            continue
        if 'next_mission' in m:
            c.err(at + '.next_mission', 'must not be given: the tool writes it, from the order of the list')
        check_keys(c, m, MISSION_KEYS, at + '.')
        whole = {'missions': lst, 'campaign': cp}
        sub = Checker()
        part = folder_mission_spec(whole, i)
        check_campaign_mission(sub, part, facts, exe)
        if fills is None or get(cp, 'use_planet_inv', True) is False:
            # campaign_mission's one warning on a planet, europa, tells the author to do what he has done here
            sub.warnings = folder_without(sub.warnings, 'planet')
        folder_take(c, sub, at + '.', '', '', 'next_mission')
        nm = get(m, 'name', None)
        low = None
        if is_str(nm) and plain(nm):
            low = lower_ascii(nm)
            j = 0
            while j < len(names):
                if names[j] == low:
                    c.err(at + '.name', 'is the name of missions[' + str(j + 1) + '] too: each mission has files of its own, '
                          'and is played once')
                    break
                j += 1
        names.append(low)
        if get(m, 'own_code', None) is True and low is not None:
            codes.append([low + '_code', i])
        d = get(part, 'end_date', None)
        if not is_whole(d) or d < 0 or d > CAMPAIGN_DATE_MAX:
            d = None
        elif not folder_check_digits(c, at + '.end_date', d, race):
            d = None
        dates.append(d)
        if d is not None:
            if before is not None and d < before:
                c.err(at + '.end_date', 'is earlier than ' + before_is + ': the campaign\'s date cannot go back')
            elif before is not None and d == before:
                c.warn(at + '.end_date', 'is the same date as ' + before_is + ': the player gets no new news between the two')
            before = d
            before_is = at + '.end_date'
        pl = get(m, 'planet', None)
        # europa's warning is campaign_mission's own, above; with use_planet_inv false the stores are not used
        if (fills is not None and contains(MISSION_PLANETS, pl) and pl != 'europa' and not contains(fills, pl)
                and get(cp, 'use_planet_inv', True) is not False):
            c.warn(at + '.planet', 'the stock inventory file of this campaign puts nothing into the stores of ' + pl +
                   ', only into those of ' + ', '.join(fills) + ': name an inventory file of your own, or write '
                   '"use_planet_inv": false')
        i += 1
    i = 0
    while i < len(codes):
        j = 0
        while j < len(names):
            if names[j] == codes[i][0]:
                c.err('missions[' + str(j + 1) + '].name', 'is the name of the file with your own code for missions[' + str(codes[i][1] + 1) +
                      ']: the script of this mission would be written over it')
            j += 1
        i += 1
    return dates


def folder_item_dates(items):
    """The date of each news item or event, None for a missing or refused one."""
    out = []
    i = 0
    while i < len(items):
        d = None
        if is_obj(items[i]):
            d = get(items[i], 'date', None)
        if not is_whole(d) or d < 0 or d > CAMPAIGN_DATE_MAX:
            d = None
        out.append(d)
        i += 1
    return out


def folder_check_item_digits(c, key, item_dates, race):
    """The dates of a list, news or events, against the player's race: one length within a campaign, since the game compares
    dates as whole numbers. The 488 dates of stock Human, Haunts and Traces all have 8 digits, and none of stock Cybrid's 214
    has. A date of fewer than 7 digits has its warning in the list's own check (stock Cybrid: 0008870). A wrong date
    counts as refused (None) for the checks that follow."""
    first = None
    i = 0
    while i < len(item_dates):
        d = item_dates[i]
        if d is not None and ((race == 'cybrid' and d > 9999999) or
                              (race != 'cybrid' and contains(CAMPAIGN_RACES, race) and d >= 1000000 and d < 10000000)):
            item_dates[i] = None
            if first is None:
                first = i
        i += 1
    if first is not None and race == 'cybrid':
        c.err(key, 'must have dates of 7 digits, first wrong in item ' + str(first + 1) + ': the player is a Cybrid (stock '
              'Cybrid 3583858)')
    elif first is not None:
        c.err(key, 'must have dates of 8 digits, first wrong in item ' + str(first + 1) + ': the player is human (stock Human '
              '28281001)')


def folder_check_reach(c, key, item_dates, start, dates):
    """The dates of a list, news or events, against those of the campaign. By reading of the program, not by a test: a list
    holds everything dated up to the campaign's date, and the campaign's date is the end of the mission before. It opens
    at the last date the player saw; with no item at or before the start, the game reads in front of the list."""
    n = len(dates)
    early = False                  # an item dated at or before the start, or one whose date is refused
    late = None
    last = start if n == 1 else dates[n - 2]
    i = 0
    while i < len(item_dates):
        d = item_dates[i]
        if d is None or start is None or d <= start:
            early = True
        if d is not None and last is not None and d > last and late is None:
            late = i
        i += 1
    if not early:
        # every campaign that shipped with its files has some: stock Human 12 news and 100 events, stock Cybrid 13 and 44,
        # Post-Prometheus 42 and 188, Traces 24 news, Haunts 32 events
        c.err(key, 'must have at least one item dated at or before campaign.start_date, as every known campaign has: the '
              'game opens the list there, and with none it looks in front of the list (by reading, not by a test). Add '
              'something older, such as what led to this campaign')
    if late is not None:
        c.warn(key, 'dated after the start of the last mission, first in item ' + str(late + 1) + ': the player is shown '
               'only what is dated up to the end of the mission before, so nobody reads this one (by reading, not by a test)')


def folder_check_twice(c, item_dates, start, dates):
    """News on the very day a mission begins or ends. The ticker shows prevDate <= date <= curDate, both ends included (by
    reading, not by a test), so such an item comes twice; but not when it is the last campaign screen's own date."""
    n = len(dates)
    i = 0
    while i < len(item_dates):
        d = item_dates[i]
        same = None
        if d is not None:
            if start is not None and d == start and n > 1:
                same = 'campaign.start_date'
            j = 0
            while j < n - 2 and same is None:
                if dates[j] is not None and dates[j] == d:
                    same = 'missions[' + str(j + 1) + '].end_date'
                j += 1
        if same is not None:
            c.warn('news item ' + str(i + 1) + '.date', 'is the same date as ' + same + ': the ticker shows it before the '
                   'next mission and once more after it (by reading, not by a test)')
        i += 1


def check_campaign_folder(c, spec, facts, exe):
    campaign_check_folder(c, spec)
    start = folder_check_campaign(c, spec, facts, exe)
    dates = folder_check_missions(c, spec, start, facts, exe)
    race = None
    if is_obj(get(spec, 'campaign', None)):
        race = get(spec['campaign'], 'player_race', 'human_rebel')
    if 'news' in spec:
        sub = Checker()
        check_campaign_news(sub, {'folder': FOLDER_STAND_IN, 'news': spec['news']}, facts, exe)
        folder_take(c, sub, '', '', '', 'folder')
        if is_list(spec['news']) and len(spec['news']) > 0:
            days = folder_item_dates(spec['news'])
            folder_check_item_digits(c, 'news', days, race)
            if len(dates) > 0:
                folder_check_twice(c, days, start, dates)
                folder_check_reach(c, 'news', days, start, dates)
    else:
        c.warn('news', 'none: campaign.cs names the news file scanX.ddb all the same, and it will not be there; what the '
               'game does then is not known')
    if 'events' in spec:
        sub = Checker()
        check_campaign_timeline(sub, {'folder': FOLDER_STAND_IN, 'events': spec['events']}, facts, exe)
        folder_take(c, sub, '', '', '', 'folder')
        if is_list(spec['events']) and len(spec['events']) > 0:
            days = folder_item_dates(spec['events'])
            folder_check_item_digits(c, 'events', days, race)
            if len(dates) > 0:
                folder_check_reach(c, 'events', days, start, dates)
    else:
        c.warn('events', 'none: campaign.cs names the timeline file encyclopedia.ddb all the same, and it will not be there; '
               'what the game does then is not known (Traces shipped so)')


def folder_build_part(spec, kind, part, facts):
    """The text of one file: the part with the keys every kind has, given to build()."""
    part['kind'] = kind
    part['author'] = spec['author']
    if 'exe' in spec:
        part['exe'] = spec['exe']
    if 'line_end' in spec:
        part['line_end'] = spec['line_end']
    return build(part, facts)


def folder_row(out, indent, name, what):
    """One line of a list in readme.txt: the name filled up to 19 characters, then what it is."""
    s = name
    while len(s) < 19:
        s += ' '
    out.append(indent + s + ' ' + what)


def folder_named_files(spec, facts):
    """The files the spec names that this tool does not write: [name, what it is], each name once."""
    cp = spec['campaign']
    all_files = []
    keys = [['pilot_file', '.cs', 'the pilots'], ['inventory_file', '.cs', 'the planets\' stores'],
            ['cinematic_rec', '', 'the opening scene'], ['campaign_end_smk', '', 'the film at the end']]
    i = 0
    while i < len(keys):
        v = get(cp, keys[i][0], '')
        # a stock script is in every install
        if v != '' and not (keys[i][1] == '.cs' and contains(facts['stock_scripts'], lower_ascii(v[0:len(v) - 3]))):
            all_files.append([v, keys[i][2]])
        i += 1
    i = 0
    while i < len(spec['missions']):
        m = spec['missions'][i]
        of = ' of mission ' + str(i + 1)
        parts = [['media', 'the picture or film of the briefing'], ['sound_vol', 'the sounds'],
                 ['success_wav', 'inside the sound volume: the debriefing'],
                 ['end_cinematic_rec', 'the scene at the end'], ['end_cinematic_smk', 'the film at the end']]
        j = 0
        while j < len(parts):
            v = get(m, parts[j][0], '')
            if v != '':
                all_files.append([v, parts[j][1] + of])
            j += 1
        j = 0
        while j < len(m['objectives']):
            v = get(m['objectives'][j], 'picture', '')
            if v != '':
                all_files.append([v, 'the picture of objective ' + str(j + 1) + of])
            j += 1
        i += 1
    out = []
    i = 0
    while i < len(all_files):
        known = False
        j = 0
        while j < len(out):
            if lower_ascii(out[j][0]) == lower_ascii(all_files[i][0]):
                known = True
            j += 1
        if not known:
            out.append(all_files[i])
        i += 1
    return out


def folder_paths(m):
    """The objects of the .mis that a mission's script names."""
    out = []
    drops = get(m, 'drop_points', [])
    i = 0
    while i < len(drops):
        out.append(drops[i]['name'])
        i += 1
    more = []
    if 'border' in m:
        more.append(m['border']['center'])
    if 'first_nav' in m:
        more.append(m['first_nav'])
    i = 0
    while i < len(m['objectives']):
        if 'destroy' in m['objectives'][i]:
            more.append(m['objectives'][i]['destroy']['group'])
        i += 1
    lst = get(m, 'patrols', [])
    i = 0
    while i < len(lst):
        more.append(lst[i]['group'])
        more.append(lst[i]['path'])
        i += 1
    i = 0
    while i < len(more):
        if not contains(out, more[i]):
            out.append(more[i])
        i += 1
    return out


def folder_readme(spec, facts):
    """readme.txt, for a beginner: what is there, what is still to be made, how to start. No script has this text."""
    folder = spec['folder']
    missions = spec['missions']
    news = 'news' in spec
    events = 'events' in spec
    place = 'campaign\\' + folder + '\\'
    line = ''
    while len(line) < len(folder):
        line += '='
    out = []
    out.append(folder)
    out.append(line)
    out.append('')
    out.append('A campaign for Starsiege. Author: ' + spec['author'])
    out.append('Made with cs_gen.py ' + VERSION + ' (Starsiege scripting tools). Not tested in the game.')
    out.append(TERMS)
    out.append('')
    made = []                      # the missions whose .mis comes from another tool
    codes = []                     # those with a file for the author's own code
    marked = False                 # a mission has the marked place for it
    whole = False                  # a mission's script is the tool's alone
    i = 0
    while i < len(missions):
        if get(missions[i], 'mis_made', False):
            made.append(missions[i]['name'])
        if not ('own_code' in missions[i]):
            marked = True
        else:
            whole = True
            if missions[i]['own_code']:
                codes.append(i)
        i += 1
    if len(made) == 0 and not whole:
        out.append('THIS CAMPAIGN IS NOT FINISHED. The scripts hold the briefings, the objectives')
        out.append('and the order of the missions. The maps, the enemies and the moment of victory')
        out.append('are yours to make.')
    else:
        out.append('NOBODY HAS PLAYED THIS CAMPAIGN YET. The scripts hold the briefings, the objectives')
        out.append('and the order of the missions, and the head of each says what else it does.')
        out.append('What is still to be done stands below.')
    out.append('')
    out.append('This folder belongs in the game\'s folder, as ' + place)
    out.append('')
    out.append('')
    out.append('THE FILES THAT ARE HERE')
    out.append('')
    folder_row(out, '  ', 'campaign.cs', 'the campaign: its first mission, its date, its player')
    i = 0
    while i < len(missions):
        folder_row(out, '  ', missions[i]['name'] + '.cs', 'mission ' + str(i + 1) + ': ' + missions[i]['title'])
        i += 1
    if news:
        folder_row(out, '  ', 'scanX.cs', 'the news; it makes ScanX.ddb')
    if events:
        folder_row(out, '  ', 'encyclopedia.cs', 'the War Timeline; it makes Encyclopedia.ddb')
    folder_row(out, '  ', 'readme.txt', 'this text')
    out.append('')
    out.append('')
    out.append('WHAT YOU STILL HAVE TO MAKE')
    out.append('')
    n = 1
    if len(made) > 0:
        out.append('1. The maps that are made from your project file. This tool does not make them:')
        out.append('   mission_to_spec.py with mis_tool.py does, or the web page that opened the project.')
        out.append('   Put them into this folder, if they are not here yet:')
        i = 0
        while i < len(made):
            out.append('     ' + made[i] + '.mis')
            i += 1
        out.append('   A mission on ground of your own needs its terrain file (.ted.vol) here too.')
        n = 2
    if len(made) == len(missions):
        folder_readme_code(out, n, missions, marked, whole, codes)
        folder_readme_end(spec, facts, out, n + 1)
        return out
    if len(made) > 0:
        out.append('')
        out.append('2. A map for each of these missions. Make it in the game\'s mission editor and save')
        out.append('   it in this folder, with its terrain file (.ted.vol):')
    else:
        out.append('1. A map for each mission. Make it in the game\'s mission editor and save it in')
        out.append('   this folder, with its terrain file (.ted.vol):')
    i = 0
    while i < len(missions):
        if not contains(made, missions[i]['name']):
            folder_row(out, '     ', missions[i]['name'] + '.mis', 'planet: ' + missions[i]['planet'])
            paths = folder_paths(missions[i])
            j = 0
            while j < len(paths):
                out.append('       its script needs the object ' + paths[j])
                j += 1
            j = 0
            while j < len(missions[i]['objectives']):
                if 'destroy' in missions[i]['objectives'][j]:
                    d = missions[i]['objectives'][j]['destroy']
                    out.append('       each vehicle in ' + d['group'] + ' needs the Script Class ' + d['class'])
                j += 1
        i += 1
    # counted over the 35 stock campaign missions: a drop point in each (31 have one), a nav marker in each, no vehicle of
    # the player's and no PlayerSquad in any
    out.append('   Put into each map: a drop point (the place where the player starts), at least one')
    out.append('   nav marker, and every enemy and friend. Leave out the vehicles of the player and')
    out.append('   his squad: the game makes them when he drops in.')
    folder_readme_code(out, n + 1, missions, marked, whole, codes)
    folder_readme_end(spec, facts, out, n + 2)
    return out


def folder_readme_code(out, n, missions, marked, whole, codes):
    """readme.txt, on the author's own code. marked, whole: some mission has the marked place, or none. codes: those with a file for it."""
    out.append('')
    if not whole:
        out.append(str(n) + '. Your own code for each mission. Open the mission\'s .cs file and write below the')
        out.append('   line YOUR OWN CODE STARTS HERE. Without it no enemy moves, and nobody can win.')
        out.append('   When the player has won, your code calls  win();  once.')
        return
    if len(codes) > 0:
        out.append(str(n) + '. Your own code. These missions load a file that you write, in this folder. It needs a')
        out.append('   function init(), which starts it. When the player has won, it calls  win();  once.')
        i = 0
        while i < len(codes):
            folder_row(out, '     ', missions[codes[i]]['name'] + '_code.cs', 'mission ' + str(codes[i] + 1) + ': ' + missions[codes[i]]['title'])
            i += 1
    else:
        out.append(str(n) + '. Your own code, if you want some: write "own_code": true for the mission.')
    if marked:
        out.append('   A script with the line YOUR OWN CODE STARTS HERE has its place for code there. Do')
        out.append('   not write into the others: the tool writes them anew each time.')
    else:
        out.append('   Do not write into the scripts of the missions: the tool writes them anew each time.')


def folder_readme_end(spec, facts, out, n):
    """readme.txt, from the news on. n: the number of the next thing to do."""
    folder = spec['folder']
    news = 'news' in spec
    events = 'events' in spec
    place = 'campaign\\' + folder + '\\'
    if news or events:
        first = 'scanX' if news else 'encyclopedia'
        out.append('')
        if news and events:
            out.append(str(n) + '. The news and the War Timeline. The game does not read the two scripts. It reads')
            out.append('   ScanX.ddb and Encyclopedia.ddb, which the scripts make. Do this once for each:')
        elif news:
            out.append(str(n) + '. The news. The game does not read the script. It reads ScanX.ddb, which the')
            out.append('   script makes. Do this once:')
        else:
            out.append(str(n) + '. The War Timeline. The game does not read the script. It reads')
            out.append('   Encyclopedia.ddb, which the script makes. Do this once:')
        out.append('   - Put this folder in its place, then start the game.')
        out.append('   - At the main menu, before you open any campaign, click the small white mark')
        out.append('     under the version number. It turns the console on. Press ~ to open it.')
        out.append('   - Type this line and press Enter:')
        # the form of Post-Prometheus's campaign.cs, as in campaign_run_steps()
        out.append('       exec(' + campaign_quoted(place + first + '.cs') + ');')
        out.append('   - Look for the .ddb file in this folder, and close the game.')
        if news and events:
            out.append('   Then start the game again, and do the same with this line:')
            out.append('       exec(' + campaign_quoted(place + 'encyclopedia.cs') + ');')
        out.append('   These steps were not tried in the game.')
        n += 1
    files = folder_named_files(spec, facts)
    if len(files) > 0:
        out.append('')
        out.append(str(n) + '. The files your spec names. Put each into this folder (one with a path, where the')
        own = False                    # a scene or a picture: the stock ones lie in the two stock campaigns' folders
        i = 0
        while i < len(files):
            if ends_with_ci(files[i][0], '.rec') or ends_with_ci(files[i][0], '.bmp'):
                own = True
            i += 1
        if own:
            out.append('   path says), unless it comes with the game. But a scene (.rec) or a picture (.bmp)')
            out.append('   of the game\'s own campaigns has to be copied here too. They lie in campaign\\Human')
            out.append('   and campaign\\Cybrid (Advanced), and your campaign does not look there (by')
            out.append('   reading, not by a test).')
        else:
            out.append('   path says), unless it comes with the game:')
        i = 0
        while i < len(files):
            folder_row(out, '     ', files[i][0], files[i][1])
            i += 1
    out.append('')
    out.append('')
    out.append('HOW TO START IT')
    out.append('')
    out.append('1. Put this folder in its place, then start the game. It finds new files only when')
    out.append('   it starts.')
    out.append('2. Choose NEW GAME, then CAMPAIGN, then "' + folder + '" in the list.')
    out.append('3. Open BRIEFING first. START works only after that.')
    out.append('')
    out.append('campaign.cs is read only when a new game starts. After a change in it, start a new')
    out.append('game: a saved game keeps the old values.')
    out.append('The campaign ends after its last mission: ' + ('the game goes back to the main menu.'
               if get(spec['campaign'], 'campaign_end_smk', '') == '' else 'the film, the credits, the main menu.'))
    out.append('')
    out.append('To end a mission as won without playing it: at the main menu, click the small white')
    out.append('mark under the version number (it turns the console on). In the mission press ~, type')
    out.append('win();  and press Enter. This was not tried in the game.')


def build_files(spec, facts):
    """The files of a campaign_folder spec, in order: a list of [path, text], or GenError with the refusals. A path is
    relative to the game's folder, with / between the names. Pure: no file, no OS."""
    res = check(spec, facts)
    if len(res['errors']) > 0:
        raise GenError(res['errors'])
    if spec['kind'] != 'campaign_folder':
        raise GenError(['kind: ' + spec['kind'] + ' makes one file: use build()'])
    folder = spec['folder']
    base = 'campaign/' + folder + '/'
    out = []
    out.append([base + 'campaign.cs',
                folder_build_part(spec, 'campaign_definition', folder_campaign_spec(spec, folder), facts)])
    i = 0
    while i < len(spec['missions']):
        part = folder_mission_spec(spec, i)
        out.append([base + part['name'] + '.cs', folder_build_part(spec, 'campaign_mission', part, facts)])
        i += 1
    if 'news' in spec:
        out.append([base + 'scanX.cs',
                    folder_build_part(spec, 'campaign_news', {'folder': folder, 'news': spec['news']}, facts)])
    if 'events' in spec:
        out.append([base + 'encyclopedia.cs',
                    folder_build_part(spec, 'campaign_timeline', {'folder': folder, 'events': spec['events']}, facts)])
    eol = '\r\n' if get(spec, 'line_end', 'lf') == 'crlf' else '\n'
    out.append([base + 'readme.txt', eol.join(folder_readme(spec, facts)) + eol])
    return out


KINDS.append('campaign_folder')
KIND_KEYS['campaign_folder'] = FOLDER_KEYS
KIND_CHECK['campaign_folder'] = check_campaign_folder
KIND_BUILD['campaign_folder'] = None          # several files: build_files()
KIND_LIBRARIES['campaign_folder'] = []
# ==== kind campaign_folder: end ====

# ==== kind four_horsemen: start ====
# ---- four_horsemen: more maps for Rock's Four Horsemen 1.1 (RocksHorsemen.cs, rockshq.com), a game for a dedicated server.
# His Horsemen steer by a nav marker in each of the map's groups YellowBase, RedBase, BlueBase and PurpleBase. The library
# horsemenNavs.cs, given with this tool, makes the missing ones. This kind writes one small file for the folder RocksStuff: it
# loads horsemenNavs.cs and then has its hmn_place() lines for the maps of the spec, the form of that library's own list and
# head ("ADDING A MAP"). None of Rock's files is written or changed ----
FH_LIB = 'RocksHorsemen.cs'
FH_OWN = 'horsemenNavs.cs'
FH_FILE = 'horsemenMaps.cs'          # this tool's own name for the file
FH_KEYS = ['maps']
FH_MAP_KEYS = ['bases', 'mission']
FH_BASE_KEYS = ['x', 'y']
FH_FAR = 12288                       # metres: the terrain of all 75 stock missions spans -12288 to 12288


def fh_find(names, name):
    """The place of name in the list, without case (the game's variable names have none: horsemenNavs.cs's head), or -1."""
    i = 0
    while i < len(names):
        if lower_ascii(names[i]) == lower_ascii(name):
            return i
        i += 1
    return -1


def fh_base_name(facts, i):
    """The name of a map's base number i, counted from 0, in the library's order ($hmn_base[0] to $hmn_base[3])."""
    return facts['own_libraries'][FH_OWN]['settings']['$hmn_base[' + str(i) + ']']


def fh_library_places(facts, name):
    """The places horsemenNavs.cs's own list has for the map: {base name: [x, y]}, or None."""
    places = facts['own_libraries'][FH_OWN]['places']
    keys = sorted_keys(places)
    i = fh_find(keys, name)
    if i < 0:
        return None
    return places[keys[i]]


def fh_check_mission(c, at, m, seen):
    """A map's name, as the server file lists it. Returns it, or None when refused."""
    v = None
    if 'mission' in m:
        v = m['mission']
    if not ('mission' in m):
        c.err(at + '.mission', 'is required: the name of the map, its file name without .mis')
    elif not is_str(v) or not plain(v) or has_quote_or_backslash(v):
        c.err(at + '.mission', 'must be the name of a map, in plain text without " or \\')
    elif campaign_blank(v) or v[0] == ' ' or v[len(v) - 1] == ' ':
        c.err(at + '.mission', 'must not be empty, and must have no space at its start or end')
    elif ends_with_ci(v, '.mis') or ends_with_ci(v, '.cs') or v.find('/') >= 0:
        c.err(at + '.mission', 'must be the map\'s name alone, with no folder and no .mis or .cs')
    elif no_file_name(v):
        c.err(at + '.mission', 'has one of : * ? < > | in it. No file can have such a name')
    elif fh_find(seen, v) >= 0:
        c.err(at + '.mission', '"' + v + '" is the map of an earlier item: write all its bases there')
    else:
        return v
    return None


def fh_check_bases(c, at, m, facts):
    """The bases of a map. Returns their places [[x, y], ...], or None when something in them is refused."""
    if not ('bases' in m) or not is_list(m['bases']) or len(m['bases']) < 2 or len(m['bases']) > 4:
        # hmn_lookAgain(): with fewer than two bases there is no way to drive; Rock's RocksMakeAreaNavs() asks for four names
        c.err(at + '.bases', 'must be a list of two to four places, each with x and y. Better four, far apart')
        return None
    bases = m['bases']
    good = []
    twice = False
    i = 0
    while i < len(bases):
        b = bases[i]
        here = at + '.bases item ' + str(i + 1)
        if not is_obj(b):
            c.err(here, 'must be an object with x and y, such as {"x": -1200, "y": 800}')
        else:
            check_keys(c, b, FH_BASE_KEYS, here + '.')
            pos = []
            j = 0
            while j < len(FH_BASE_KEYS):
                k = FH_BASE_KEYS[j]
                if not (k in b):
                    c.err(here + '.' + k, 'is required (metres; x counts to the east, y to the north)')
                else:
                    n = check_whole(c, b, k, None, -FH_FAR, FH_FAR, ' (metres: the terrain of the stock maps ends there)', here + '.')
                    if n is not None:
                        pos.append(n)
                j += 1
            if len(pos) == len(FH_BASE_KEYS):
                j = 0
                while j < len(good):
                    if good[j][0] == pos[0] and good[j][1] == pos[1]:
                        twice = True
                        c.err(here, 'is the same place as an earlier base of this map')
                    j += 1
                good.append(pos)
        i += 1
    if twice or len(good) < len(bases):
        return None
    nearest = facts['own_libraries'][FH_OWN]['nearest']
    told = False
    i = 0
    while i < len(good):
        j = i + 1
        while j < len(good):
            dx = good[i][0] - good[j][0]
            dy = good[i][1] - good[j][1]
            if not told and dx * dx + dy * dy < nearest * nearest:
                told = True
                c.warn(at + '.bases', 'items ' + str(i + 1) + ' and ' + str(j + 1) + ' stand near each other: less than ' +
                       num_text(nearest) + ' m, the shortest way between two bases in horsemenNavs.cs\'s own list. Rock chose maps with '
                       '"four well spread-out bases"')
            j += 1
        i += 1
    return good


def fh_check_map(c, at, name, good, facts):
    """What is known of the map: does the entry change anything there? good: the places it gives."""
    n = len(good)
    stock = find_stock_map(facts, name)
    listed = fh_library_places(facts, name)
    has = []
    if stock is not None:
        has = facts['stock_maps'][stock]['base_navs']
        if facts['stock_maps'][stock]['team_play']:
            c.warn(at + '.mission', '"' + name + '" is a team map. Rock\'s game is for deathmatch maps')
    if len(has) == 4:
        why = ''
        if fh_find(facts['horsemen_server']['maps'], name) >= 0:
            why = ' and is in the list of Rock\'s server file'
        c.warn(at, '"' + name + '" has four bases of its own' + why + '. They stay, so this item changes nothing')
        return
    if len(has) > 0:
        used = []
        i = 0
        while i < n:
            if not contains(has, fh_base_name(facts, i)):
                used.append(str(i + 1))
            i += 1
        made = 'None of your bases is made'      # no stock map gives this today: all with a marker leave the first colour free
        if len(used) > 0:
            made = 'Of your bases only these are made: item ' + ' and item '.join(used)
        c.warn(at + '.bases', '"' + name + '" has a marker of its own in ' + ' and '.join(has) + ', and those stay. ' + made)
    total = 0
    i = 0
    while i < 4:
        b = fh_base_name(facts, i)
        if i < n or contains(has, b) or (listed is not None and b in listed):
            total += 1
        i += 1
    if listed is not None:
        rest = ''
        if n < 4:
            rest = '. A base you leave out keeps the library\'s place'
        c.warn(at, 'horsemenNavs.cs has places for "' + name + '" already. Yours are read later and count' + rest)
        nearest = facts['own_libraries'][FH_OWN]['nearest']
        told = False
        i = n
        while i < 4:                     # a base the item leaves out stands where the library has it
            b = fh_base_name(facts, i)
            j = 0
            while j < n:
                if b in listed and not told:
                    dx = good[j][0] - listed[b][0]
                    dy = good[j][1] - listed[b][1]
                    if dx * dx + dy * dy < nearest * nearest:
                        told = True
                        c.warn(at + '.bases', 'item ' + str(j + 1) + ' stands near ' + b + ' of horsemenNavs.cs\'s own list, which stays: '
                               'less than ' + num_text(nearest) + ' m. Better give all four')
                j += 1
            i += 1
    if total < 4:
        less = 'the map gets fewer than four bases'
        if stock is None:                # this tool does not see the .mis: the map may have a marker of its own
            less = 'this item gives fewer than four bases'
        c.warn(at + '.bases', less + '. Rock chose maps with four: the Horsemen come down in the middle of the bases and drive to '
               'a point on the way to each')


def check_four_horsemen(c, spec, facts, exe):
    if not ('maps' in spec) or not is_list(spec['maps']) or len(spec['maps']) < 1:
        c.err('maps', 'must be a list with one item for each map, such as {"mission": "DM_My_Map", "bases": [...]}')
        return
    maps = spec['maps']
    seen = []
    i = 0
    while i < len(maps):
        m = maps[i]
        at = 'maps item ' + str(i + 1)
        if not is_obj(m):
            c.err(at, 'must be an object with mission and bases')
        else:
            check_keys(c, m, FH_MAP_KEYS, at + '.')
            name = fh_check_mission(c, at, m, seen)
            good = fh_check_bases(c, at, m, facts)
            if name is not None:
                seen.append(name)
                if good is not None:
                    fh_check_map(c, at, name, good, facts)
        i += 1


def build_four_horsemen(spec, facts, out):
    maps = spec['maps']
    server = facts['horsemen_server']
    out.append('//')
    out.append('// More maps for Four Horsemen, the game by Rock (rockshq.com). Save it as ' + FH_FILE + ' in the folder RocksStuff.')
    out.append('//')
    own_library_head(facts, FH_OWN, out)
    library_head(facts, FH_LIB, out)
    out.append('//')
    out.append('// HOW TO USE IT')
    out.append('// 1. Set up Rock\'s game first: RocksFourHorsemen.zip, as the RocksGameScripts.doc in it says. Then put this file')
    out.append('//    and ' + FH_OWN + ' into the folder RocksStuff, beside ' + FH_LIB + '.')
    out.append('// 2. Write this as the very last line of his server file, ' + server['file'] + ', without the two slashes in front.')
    out.append('//    If it has a line that loads ' + FH_OWN + ', put this one in its place:')
    out.append('//      exec("RocksStuff\\\\' + FH_FILE + '");')
    new = []
    i = 0
    while i < len(maps):
        if fh_find(server['maps'], maps[i]['mission']) < 0:
            new.append(maps[i]['mission'])
        i += 1
    if len(new) > 0:
        # the form of Rocks4HServer.cs, the empty last line too: below it, the list of the stock Server_DM_ALL.cs would go on
        out.append('// 3. In the same file, put the maps on the server\'s list. Rock\'s own list ends with an empty line: write')
        out.append('//    these in its place, without the two slashes in front. If you changed the list, count on from its last')
        out.append('//    number and leave none out:')
        i = 0
        while i < len(new):
            out.append('//      $MissionCycling::Stage' + str(len(server['maps']) + i) + ' = "' + new[i] + '";')
            i += 1
        out.append('//      $MissionCycling::Stage' + str(len(server['maps']) + len(new)) + ' = "";')
    out.append('// Then look at the server\'s console: the lines with "horsemenNavs:" tell which bases were made.')
    out.append('')
    out.append('exec("RocksStuff\\\\' + FH_OWN + '");')           # horsemenNavs.cs's head; Rocks4HServer.cs loads his script so
    out.append('')
    out.append('// The bases of each map: map, base, metres to the east, metres to the north')
    i = 0
    while i < len(maps):
        if i > 0:
            out.append('')
        j = 0
        while j < len(maps[i]['bases']):                          # horsemenNavs.cs, "ADDING A MAP" and its own list
            b = maps[i]['bases'][j]
            out.append('hmn_place("' + maps[i]['mission'] + '", "' + fh_base_name(facts, j) + '", ' + num_text(b['x']) + ', ' +
                       num_text(b['y']) + ');')
            j += 1
        i += 1


KINDS.append('four_horsemen')
KIND_KEYS['four_horsemen'] = FH_KEYS
KIND_CHECK['four_horsemen'] = check_four_horsemen
KIND_BUILD['four_horsemen'] = build_four_horsemen
KIND_LIBRARIES['four_horsemen'] = [FH_LIB]
KIND_OWN_LIBRARIES['four_horsemen'] = [[FH_OWN, []]]
# ==== kind four_horsemen: end ====

# ==== kind mode_on_stock_map: start ====
# ---- mode_on_stock_map: a community game mode on a stock multiplayer map that was not made for it. The user copies the stock
# .mis unchanged under a new name; this kind writes the .cs. The map's own pads are handed over to the mode: a trigger answers
# by its object's name first, then by its script class (a run, 1.004 and 1.000), so the script gives both a function that calls
# the mode's own. A map that puts its own function in the place of a stock pad's, below the exec() lines: stock
# DM_Cold_Titan_Night.cs (ZenHeal::trigger::onEnter). A function of one class that calls another's: Harvest_StdLib.cs
# (][)ull and Orogogus: Scrap::structure::onDestroyed(%building, %vehicle);). What the modes' own kinds write is written by
# the same functions here: cnh_script(), overrun_script() ----
MOS_KIND = 'mode_on_stock_map'
MOS_MODES = ['capture_and_hold', 'king_of_the_hill', 'overrun']
MOS_LIBRARY = {'capture_and_hold': 'CnHStdLib.cs', 'king_of_the_hill': 'KOTHstdLib.cs', 'overrun': 'OVStdLib.cs'}
MOS_TITLE = {'capture_and_hold': 'Capture and Hold', 'king_of_the_hill': 'King of the Hill', 'overrun': 'Overrun'}
MOS_PREFIX = {'capture_and_hold': 'CnH_', 'king_of_the_hill': 'KOTH_', 'overrun': 'OV_'}     # the modes' own maps' names
MOS_SHARED_KEYS = ['mission_name', 'mode', 'music', 'planet_sound', 'stock_map']
MOS_MODE_KEYS = {'capture_and_hold': ['bases', 'teams'],
                 'king_of_the_hill': ['king_range', 'team_play', 'teams', 'throne', 'warn_range'],
                 'overrun': ['attacker_tech', 'drop_zones', 'start_pad']}
MOS_KEYS = ['attacker_tech', 'bases', 'drop_zones', 'king_range', 'mission_name', 'mode', 'music', 'planet_sound', 'start_pad',
            'stock_map', 'team_play', 'teams', 'throne', 'warn_range']
MOS_BASE_KEYS = ['name', 'pad', 'points', 'seconds_to_hold', 'spoils']
MOS_KOTH_TEAMS = ['red', 'blue']         # KOTH_Tundra.cs
MOS_KING_RANGE = 200                     # KOTH_Tundra.cs: $dist1 = 200; // Max distance
MOS_WARN_RANGE = 150                     # KOTH_Tundra.cs: $dist2 = 150; // Prewarn Distance
MOS_WARN_LEAST = 50                      # this tool's own: a stock pad's trigger reaches 20 m from its middle
MOS_FLAG = 'xKingFlag'                   # KOTH_Tundra.mis: the flag's name, and its shape xMarsFlag_Rebel.dts
# KingMe::trigger::onEnter() of KOTH_Tundra.cs (RedPhoenix), whole: the crowning stands in the mode's map, not in its library.
# A tab is written as three spaces
MOS_KING_ME = [
    'function KingMe::trigger::onEnter(%this, %vehicleId)',
    '{',
    '   %player = playerManager::vehicleIdToPlayerNum(%vehicleId);',
    '   %player.name = getName(%player);',
    '   %team = getTeam(playerManager::vehicleIdToPlayerNum(%vehicleId));',
    '   // Global Variable',
    '   if($activeKing == 1)',
    '   {',
    '   }',
    '   else',
    '   {',
    '      playAnimSequence($objPerimeter, 0.0, 1.0 ); // Activate the flag',
    '      Say("Everybody", 1, "" @ %player.name @ *IDMULT_CHAT_KING_CROWNED_2 @ %player.name @ "!");',
    '      $activeKing = 1; // Simple, 1 for yes, 0 for none!',
    '      setVehicleSpecialIdentity(%vehicleId, true, *IDSTR_TEAM_PURPLE);',
    '      schedule("CheckBoundary(" @ %vehicleId @ ");", 2); // Start dist check every 2 secs.',
    '      %playerNum = playerManager::vehicleIdToPlayerNum(%vehicleId);',
    '      dataStore(%playerNum, "isKing", "Yes"); // Remember he is the new king',
    '      dataStore(%playerNum, "crowned", getCrowns(%playerNum) + 1); // & that he has been crowned + 1',
    '',
    '      if($server::TeamPlay == true)',
    '      {',
    '         // Handles team colors for crown points',
    '         if(%team == *IDSTR_TEAM_RED)',
    '         {',
    '            $redCrowns++;',
    '         }',
    '         else if(%team == *IDSTR_TEAM_BLUE)',
    '         {',
    '            $blueCrowns++;',
    '         }',
    '         else if(%team == *IDSTR_TEAM_YELLOW)',
    '         {',
    '            $yellowCrowns++;',
    '         }',
    '         else if(%team == *IDSTR_TEAM_PURPLE)',
    '         {',
    '            $purpleCrowns++;',
    '         }',
    '      }',
    '   }',
    '}']


def mos_slashes(v):
    """A path with \\ between its names, as the modes' maps write it (the spec may have / too)."""
    out = ''
    i = 0
    while i < len(v):
        if v[i] == '/':
            out += '\\'
        else:
            out += v[i]
        i += 1
    return out


def mos_pads(m):
    """The pads of a stock map that a script can name: a path finds only the first object that has it."""
    out = []
    i = 0
    while i < len(m['pads']):
        if m['pads'][i]['reached']:
            out.append(m['pads'][i])
        i += 1
    return out


def mos_find_pad(m, v):
    """The pad the text names, by its name or by its path, without case; or None."""
    pads = mos_pads(m)
    want = lower_ascii(mos_slashes(v))
    i = 0
    while i < len(pads):
        if lower_ascii(pads[i]['name']) == want or lower_ascii(mos_slashes(pads[i]['path'])) == want:
            return pads[i]
        i += 1
    return None


def mos_check_pad(c, label, v, m, stock):
    """A pad of the stock map. Returns it, or None when refused."""
    pads = mos_pads(m)
    names = []
    i = 0
    while i < len(pads):
        names.append(pads[i]['name'])
        i += 1
    if not is_str(v) or not plain(v):
        c.err(label, 'must be the name of a pad. The pads of ' + stock + ' that a script can name are: ' + ', '.join(names))
        return None
    pad = mos_find_pad(m, v)
    if pad is None:
        c.err(label, '"' + v + '" is not a pad of ' + stock + ' that a script can name. Those are: ' + ', '.join(names))
    return pad


def mos_near(pads, at):
    """The pad nearest to a place [x, y]; the first of two that are as near."""
    best = None
    least = 0
    i = 0
    while i < len(pads):
        dx = pads[i]['x'] - at[0]
        dy = pads[i]['y'] - at[1]
        d = dx * dx + dy * dy
        if best is None or d < least:
            best = pads[i]
            least = d
        i += 1
    return best


def mos_teams(spec, m, usual):
    """The teams of the spec; else the mode's usual two where the map has drop points for both, else those it has them for."""
    if 'teams' in spec:
        return spec['teams']
    i = 0
    while i < len(usual):
        if not contains(m['drop_teams'], usual[i]):
            return m['drop_teams']
        i += 1
    return usual


def mos_answers(pad, facts):
    """The names a pad's trigger answers by, in the engine's order: its object's name when a stock pad function has that name,
    then its script class."""
    out = []
    if lower_ascii(pad['name']) != lower_ascii(pad['class']) and mos_stock_pad(pad['name'], facts) is not None:
        out.append(pad['name'])
    out.append(pad['class'])
    return out


def mos_stock_pad(name, facts):
    """The stock functions of the pads with that script class (facts.json's "stock_pads"), or None."""
    keys = sorted_keys(facts['stock_pads'])
    i = fh_find(keys, name)
    if i < 0:
        return None
    return facts['stock_pads'][keys[i]]


def mos_overrun_maps(facts):
    """The stock maps Overrun can use: a purple nav marker, and purple generators for targets."""
    out = []
    keys = sorted_keys(facts['stock_maps'])
    i = 0
    while i < len(keys):
        o = facts['stock_maps'][keys[i]]['overrun']
        if o is not None and len(o['targets']) > 0:
            out.append(keys[i])
        i += 1
    return out


def mos_check_map(c, spec, facts, mode):
    """The stock map. Returns its name as the game has it, or None when refused."""
    if not ('stock_map' in spec):
        c.err('stock_map', 'is required: the name of a multiplayer map that came with the game, such as DM_Avalanche')
        return None
    v = spec['stock_map']
    if not is_str(v) or not plain(v):
        c.err('stock_map', 'must be the name of a multiplayer map that came with the game, such as DM_Avalanche')
        return None
    stock = find_stock_map(facts, v)
    if stock is None:
        c.err('stock_map', '"' + v + '" is not a multiplayer map that came with the game (write the name without .mis). For a map '
              'of your own, use the kind of the mode, such as cnh_map or overrun_map')
        return None
    if mode is None:
        return stock
    m = facts['stock_maps'][stock]
    if mode == 'overrun':
        why = None
        if m['overrun'] is None:
            why = 'has no nav marker NavPurple in its group purpleBase, and OVStdLib.cs drops the attackers round that marker'
        elif len(m['overrun']['targets']) == 0:
            why = ('has no purple generator with a script class, and this tool hands the targets to OVStdLib.cs by their script '
                   'class')
        if why is not None:
            c.err('stock_map', stock + ' ' + why + '. Overrun can use these maps: ' + ', '.join(mos_overrun_maps(facts)))
            return None
    elif len(mos_pads(m)) == 0:
        c.err('stock_map', stock + ' has no repair or ammo pad, and this mode is played on the pads of the map')
        return None
    return stock


def mos_check_name(c, spec, mode):
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None and not name_chars_ok(name, ''):
        c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
    elif name is not None and mode is not None:
        if lower_ascii(name).find(lower_ascii(MOS_PREFIX[mode])) != 0:
            c.err('mission_name', 'this tool names this mode\'s maps ' + MOS_PREFIX[mode] + '..., as the mode\'s own maps are named')
        elif len(name) == len(MOS_PREFIX[mode]):
            c.err('mission_name', 'needs a name after ' + MOS_PREFIX[mode])


def mos_check_teams(c, spec, m, stock):
    teams = check_teams(c, spec, 'teams', None, 2, ' (they play against each other)')
    if teams is None:
        return
    none = []
    i = 0
    while i < len(teams):
        if not contains(m['drop_teams'], teams[i]):
            none.append(teams[i])
        i += 1
    if len(none) > 0:
        c.warn('teams', stock + ' has no drop points for: ' + ', '.join(none) + '. The game then drops those players at any drop '
               'point of the map (read in the 1.004 program, not seen). It has some for: ' + ', '.join(m['drop_teams']))


def mos_bases_spec(spec, m, stock):
    """The spec of kind cnh_map that writes this map's bases, options and sounds."""
    bases = []
    i = 0
    while i < len(spec['bases']):
        b = spec['bases'][i]
        # zen 0: the pad's own stock functions go on repairing or reloading. CnHStdLib.cs, 5/26/00: "Added a %padTrigger.zen
        # variable so that trigger pads don't have to act as zen pads"
        one = {'trigger': mos_slashes(mos_find_pad(m, b['pad'])['path']), 'name': b['name'], 'zen': 0}
        if 'points' in b:
            one['points'] = b['points']
        if 'seconds_to_hold' in b:
            one['seconds_to_hold'] = b['seconds_to_hold']
        if 'spoils' in b:
            paths = []
            j = 0
            while j < len(b['spoils']):
                paths.append(mos_slashes(m['spoils'][mos_find_spoil(m, b['spoils'][j])]))
                j += 1
            one['spoils'] = paths
        bases.append(one)
        i += 1
    out = {'mission_name': spec['mission_name'], 'bases': bases}
    mos_sounds(spec, m, out)
    return out


def mos_sounds(spec, m, out):
    """The spec's music and planet sound, else the stock map's own; and the stock map's own weather."""
    out['music'] = get(spec, 'music', m['music'])
    if 'planet_sound' in spec:
        out['planet_sound'] = spec['planet_sound']
    elif m['planet_sound'] is not None:
        out['planet_sound'] = m['planet_sound']
    if len(m['weather_sounds']) > 0:
        out['weather_sounds'] = m['weather_sounds']


def mos_find_spoil(m, v):
    """The place in the map's list of the turret or nav marker with that path, without case, or -1."""
    want = lower_ascii(mos_slashes(v))
    i = 0
    while i < len(m['spoils']):
        if lower_ascii(mos_slashes(m['spoils'][i])) == want:
            return i
        i += 1
    return -1


def mos_check_bases(c, spec, facts, exe, m, stock):
    """bases: each a pad of the map. The name, points and seconds are checked by the kind cnh_map."""
    if not ('bases' in spec) or not is_list(spec['bases']) or len(spec['bases']) < 1:
        c.err('bases', 'must be a list with one item for each base, such as {"pad": "' + mos_pads(m)[0]['name'] +
              '", "name": "Alpha Base"}')
        return
    bases = spec['bases']
    sub = []
    seen = []
    i = 0
    while i < len(bases):
        b = bases[i]
        at = 'bases item ' + str(i + 1)
        one = {'trigger': 'MissionGroup\\pad' + str(i + 1)}
        if not is_obj(b):
            c.err(at, 'must be an object with the keys ' + ', '.join(MOS_BASE_KEYS))
            one['name'] = 'x'
        else:
            check_keys(c, b, MOS_BASE_KEYS, at + '.')
            if not ('pad' in b):
                c.err(at + '.pad', 'is required: the name of a pad of the map')
            else:
                pad = mos_check_pad(c, at + '.pad', b['pad'], m, stock)
                if pad is not None:
                    if contains(seen, pad['path']):
                        c.err(at + '.pad', '"' + b['pad'] + '" is the pad of an earlier base')
                    seen.append(pad['path'])
            for k in ['name', 'points', 'seconds_to_hold']:
                if k in b:
                    one[k] = b[k]
            if 'spoils' in b:
                sp = b['spoils']
                if not is_list(sp):
                    c.err(at + '.spoils', 'must be a list of paths of the turrets and nav markers the base gives to the team that '
                          'seizes it')
                else:
                    j = 0
                    while j < len(sp):
                        if not is_str(sp[j]) or not plain(sp[j]) or mos_find_spoil(m, sp[j]) < 0:
                            c.err(at + '.spoils item ' + str(j + 1), 'is not the path of a turret or a nav marker of ' + stock +
                                  '. It has: ' + ', '.join(m['spoils']))
                        j += 1
        sub.append(one)
        i += 1
    c2 = Checker()
    check_cnh(c2, {'mission_name': 'CnH_Parts', 'bases': sub}, facts, exe)
    i = 0
    while i < len(c2.errors):
        c.errors.append(c2.errors[i])
        i += 1


def mos_check_king(c, spec, m, stock):
    check_bool(c, spec, 'team_play', False)
    if 'throne' in spec:
        mos_check_pad(c, 'throne', spec['throne'], m, stock)
    why = ' (metres from the flag on the throne)'
    far = check_whole(c, spec, 'king_range', MOS_KING_RANGE, MOS_WARN_LEAST, BIG, why)
    warn = check_whole(c, spec, 'warn_range', MOS_WARN_RANGE, MOS_WARN_LEAST, BIG, why)
    if far is not None and warn is not None and warn >= far:
        usual = ''
        if not ('warn_range' in spec):
            usual = '. You gave no warn_range, so the usual ' + str(MOS_WARN_RANGE) + ' counts: give a smaller one too'
        elif not ('king_range' in spec):
            usual = '. You gave no king_range, so the usual ' + str(MOS_KING_RANGE) + ' counts'
        c.err('warn_range', 'must be smaller than king_range: the King is warned at the first and loses the crown past the second' +
              usual)
    if m['turrets'] or m['vehicles']:
        c.warn('stock_map', stock + ' has turrets of a team or computer vehicles. KOTHstdLib.cs takes whatever destroys a player, and '
               'every vehicle that is destroyed, for a player, so its messages and points can then be wrong')


def mos_check_start(c, spec, facts, m, stock):
    if 'start_pad' in spec:
        pad = mos_check_pad(c, 'start_pad', spec['start_pad'], m, stock)
        if pad is not None:
            far = facts['overrun_range']
            dx = pad['x'] - m['overrun']['nav'][0]
            dy = pad['y'] - m['overrun']['nav'][1]
            if dx * dx + dy * dy >= far * far:
                c.err('start_pad', '"' + spec['start_pad'] + '" is too far from the purple base: OVStdLib.cs destroys every player '
                      'who is more than ' + num_text(far) + ' m from the marker NavPurple')


def check_mode_on_stock_map(c, spec, facts, exe):
    mode = None
    if not ('mode' in spec):
        c.err('mode', 'is required: ' + ', '.join(MOS_MODES))
    else:
        mode = check_enum(c, spec, 'mode', MOS_MODES, None)
    if mode is not None:
        i = 0
        while i < len(MOS_KEYS):
            k = MOS_KEYS[i]
            if k in spec and not contains(MOS_SHARED_KEYS, k) and not contains(MOS_MODE_KEYS[mode], k):
                c.err(k, 'is not a key of the mode ' + mode)
            i += 1
    stock = mos_check_map(c, spec, facts, mode)
    mos_check_name(c, spec, mode)
    # the stock map's own weather comes with it (mos_sounds())
    mode_check_sounds(c, spec, facts, exe, '', stock is not None and len(facts['stock_maps'][stock]['weather_sounds']) > 0)
    if mode is None or stock is None:
        return
    m = facts['stock_maps'][stock]
    if mode == 'capture_and_hold':
        mos_check_teams(c, spec, m, stock)
        mos_check_bases(c, spec, facts, exe, m, stock)
        if m['vehicles']:
            # vehicle::OnDestroyed of CnHStdLib.cs: a kill for the destroyer's team, whatever is destroyed; it returns before the
            # victim's death is counted when the destroyer is no player
            c.warn('stock_map', stock + ' has computer vehicles, and CnHStdLib.cs does not tell them from players. A team gets the '
                   'points of a kill for each one its players destroy, one of its own side too. A player whom they destroy costs his '
                   'team nothing')
    elif mode == 'king_of_the_hill':
        mos_check_teams(c, spec, m, stock)
        mos_check_king(c, spec, m, stock)
    else:
        # attacker_tech and drop_zones: the checks of overrun_map
        sub = {'mission_name': 'OV_Parts'}
        if 'attacker_tech' in spec:
            sub['attacker_tech'] = spec['attacker_tech']
        if 'drop_zones' in spec:
            sub['drop_zones'] = spec['drop_zones']
        check_overrun_map(c, sub, facts, exe)
        mos_check_start(c, spec, facts, m, stock)
    missing = []
    i = 0
    while i < len(m['own_handlers']):
        if not contains(m['own_without_effect'], m['own_handlers'][i]):
            missing.append(m['own_handlers'][i])
        i += 1
    if len(missing) > 0:
        c.warn('stock_map', 'the script that came with ' + stock + ' also has functions for: ' + ', '.join(missing) +
               '. They are not in the new script, so what they did is missing there')
    if lower_ascii(stock).find('ctf_') == 0:
        c.warn('stock_map', stock + ' is a capture the flag map. Its flags stand there, but nobody can take them')


def mos_hand(out, name, event, params, body):
    """One function of a pad."""
    out.append('function ' + name + '::' + event + '(' + params + ')')
    out.append('{')
    i = 0
    while i < len(body):
        out.append('   ' + body[i])
        i += 1
    out.append('}')


def mos_stock_body(facts, name, event, more):
    """The lines of the stock function of that pad, if it has one, and the lines more."""
    out = []
    stock = mos_stock_pad(name, facts)
    if stock is not None and event in stock:
        i = 0
        while i < len(stock[event]):
            out.append(stock[event][i])
            i += 1
    i = 0
    while i < len(more):
        out.append(more[i])
        i += 1
    return out


def mos_hand_over(out, pad, facts, owner, leave, players_only):
    """The pad's functions: the stock lines stay, so that it goes on working as a pad, and after them the mode's own function
    is called, that of the script class owner. leave: onLeave too. players_only: not for a computer vehicle, whose player
    number is 0. The form of the test: Nova_NetLib.cs, if(playerManager::vehicleIdToPlayerNum(%id) != 0) //Only check player
    vehicles. That it stands before this call is this tool's own"""
    enter = [owner + '::trigger::onEnter(%this, %object);']
    if players_only:
        enter = ['if(playerManager::vehicleIdToPlayerNum(%object) != 0) // players only', '{', '   ' + enter[0], '}']
    names = mos_answers(pad, facts)
    i = 0
    while i < len(names):
        mos_hand(out, names[i], 'trigger::onEnter', '%this, %object',
                 mos_stock_body(facts, names[i], 'trigger::onEnter', enter))
        if leave:
            mos_hand(out, names[i], 'trigger::onLeave', '%this, %object',
                     mos_stock_body(facts, names[i], 'trigger::onLeave', [owner + '::trigger::onLeave(%this, %object);']))
        i += 1


def mos_head(spec, facts, stock, server, notes, out):
    """The head: the mode and the map, the library, what to copy, and the lines for a dedicated server."""
    mode = spec['mode']
    lib = MOS_LIBRARY[mode]
    name = spec['mission_name']
    out.append('//')
    out.append('// ' + MOS_TITLE[mode] + ' on ' + stock + ', a map that came with the game and was not made for this mode.')
    out.append('// Not yet run in the game: the way it uses the map\'s own pads is new.')
    out.append('//')
    library_head(facts, lib, out)
    out.append('//')
    out.append('// HOW TO USE IT')
    out.append('// 1. In the game\'s multiplayer folder, make a copy of ' + stock + '.mis. Name the copy ' + name + '.mis.')
    out.append('//    Do not change it. If a file of that name is there already, keep it, and give the spec another mission_name.')
    out.append('// 2. This file is its script. Save it as ' + name + '.cs in the same folder. ' + lib + ' goes there too.')
    i = 0
    while i < len(notes):
        out.append(notes[i])
        i += 1
    out.append('// A dedicated server reads team play and the teams only once, at its start. Write this into its server file,')
    out.append('// without the two slashes in front:')
    i = 0
    while i < len(server):
        out.append('//      ' + server[i])
        i += 1
    # SERVERS_AND_LIFECYCLE.md, "When a player cannot join": two readmes of community maps on stock terrain
    if mode == 'king_of_the_hill':
        # setRules() of KOTHstdLib.cs sends tags that only the mode's strings file has (KING_OF_THE_HILL.md, "What players need")
        out.append('// Players need no .mis and no .cs, as the ground of the map came with the game. So say two readmes of other maps; it')
        out.append('// was not tried. A player without the mode\'s multiplayer.strings.cs may not see the text of the rules.')
    else:
        out.append('// Players need no new file, as the ground of the map came with the game. So say two readmes of other maps; it was')
        out.append('// not tried.')


def mos_server(team_play, teams):
    """The team lines of a server file, in the form of the stock Server_TDM_ALL.cs."""
    out = ['$server::TeamPlay = ' + tf_upper(team_play) + ';']
    if team_play:
        i = 0
        while i < len(CONFIG_TEAM_ORDER):
            t = CONFIG_TEAM_ORDER[i]
            out.append('$server::AllowTeam' + TEAM_WORD[t] + ' = ' + tf_upper(contains(teams, t)) + ';')
            i += 1
    return out


def mos_build_cnh(spec, facts, m, stock, out):
    teams = mos_teams(spec, m, CNH_TEAMS)
    server = mos_server(True, teams)
    server.append('$server::PointLimit = 500;')             # Server_CH.cs, the mode's own server file
    notes = ['// The first team with the points of $server::PointLimit wins. Without that line, below, nobody does.']
    mos_head(spec, facts, stock, server, notes, out)
    out.append('')
    more = []
    more.append('// The pads that are bases. The stock lines stay, so each goes on working as a pad. The last line hands over to')
    more.append('// CnHStdLib.cs')
    bases = spec['bases']
    i = 0
    while i < len(bases):
        more.append('')
        more.append('// ' + bases[i]['name'])
        mos_hand_over(more, mos_find_pad(m, bases[i]['pad']), facts, 'Capture', True, False)
        i += 1
    more.append('')
    # AllowDeathmatch false, as CnH_Grassy_Canyon.cs: the library gives points to teams only
    made = mode_options(facts, 'tdm', spec['mission_name'], teams, False)
    cnh_script(mos_bases_spec(spec, m, stock), made[1], more, out)


def mos_build_king(spec, facts, m, stock, out):
    teams = mos_teams(spec, m, MOS_KOTH_TEAMS)
    team_play = get(spec, 'team_play', False)
    if 'throne' in spec:
        pad = mos_find_pad(m, spec['throne'])
    else:
        pad = mos_near(mos_pads(m), m['middle'])
    notes = ['// 3. The texts of the mode are in its own multiplayer.strings.cs. Put that file into the main Starsiege folder and start',
             '//    the game again. Only one file of that name can be there: it takes the place of another mod\'s.',    # the mod's readme
             '// The throne is the pad ' + pad['name'] + '. A flag stands on it. KOTHstdLib.cs has some faults; the page KING_OF_THE_HILL.md,',
             '// given with this tool, says how to mend them.']
    mos_head(spec, facts, stock, mos_server(team_play, teams), notes, out)
    out.append('')
    out.append('$missionName = "' + spec['mission_name'] + '";')                            # KOTH_Tundra.cs, down to the exec lines
    out.append('')
    out.append('// The flag on the throne. The King\'s distances are measured from it')
    out.append('$objPerimeter = "MissionGroup\\\\' + MOS_FLAG + '";')
    out.append('')
    out.append('$dist1 = ' + num_text(get(spec, 'king_range', MOS_KING_RANGE)) + '; // Max distance')
    out.append('$dist2 = ' + num_text(get(spec, 'warn_range', MOS_WARN_RANGE)) + '; // Prewarn Distance')
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')
    out.append('exec("KOTHstdLib.cs");')
    out.append('')
    if team_play:                                              # KOTH_Tundra.cs: both modes allowed
        made = mode_options(facts, 'tdm', spec['mission_name'], teams, True)
    else:
        made = mode_options(facts, 'dm', spec['mission_name'], teams, True)
    i = 0
    while i < len(made[1]):
        out.append(made[1][i])
        i += 1
    out.append('')
    out.append('// The crowning, copied whole from KOTH_Tundra.cs by RedPhoenix')
    i = 0
    while i < len(MOS_KING_ME):
        out.append(MOS_KING_ME[i])
        i += 1
    out.append('')
    out.append('// The throne is this pad of the map. The stock line stays, so it goes on working as a pad. Then a player is handed over')
    out.append('// to the crowning. The test for players is this tool\'s own: without it a computer vehicle would close the throne')
    mos_hand_over(out, pad, facts, 'KingMe', False, True)
    out.append('')
    # onMissionStart() is the library's. onMissionLoad() is the map's: KOTH_Tundra.cs has its music there, and
    # Harvester and Hunter make objects and call the planet's sounds at the load
    out.append('function onMissionLoad()')
    out.append('{')
    out.append('   // the flag, put on the pad: the place of its trigger, at the height of the pad itself')
    out.append('   %flag = newObject("' + MOS_FLAG + '", StaticShape, "xMarsFlag_Rebel.dts");')
    out.append('   addToSet("MissionGroup", %flag);')
    # numbers, not warp() onto the trigger: on some maps the trigger's middle is metres above or below the pad. Stock
    # multiplayerStdLib.cs, in warp(): setPosition( %obj1, %obj2X, %obj2Y, %obj2Z );
    out.append('   setPosition(%flag, ' + num_text(pad['x']) + ', ' + num_text(pad['y']) + ', ' + pad['z'] + ');')
    out.append('')
    sub = {}
    mos_sounds(spec, m, sub)
    if 'weather_sounds' in sub:
        i = 0
        while i < len(sub['weather_sounds']):
            out.append('   ' + sub['weather_sounds'][i] + 'Sounds();')
            i += 1
    if 'planet_sound' in sub:
        out.append('   ' + sub['planet_sound'] + 'Sounds();')
    quoted = []
    i = 0
    while i < len(sub['music']):
        quoted.append('"' + sub['music'][i] + '"')
        i += 1
    out.append('   cdAudioCycle(' + ', '.join(quoted) + ');')
    out.append('}')


def mos_build_overrun(spec, facts, m, stock, out):
    if 'start_pad' in spec:
        pad = mos_find_pad(m, spec['start_pad'])
    else:
        pad = mos_near(mos_pads(m), m['overrun']['nav'])
    notes = ['// To start a game, drive onto the pad ' + pad['name'] + ' at the purple base and stay there for the countdown.']
    if 'start_pad' in spec:
        notes = ['// To start a game, drive onto the pad ' + pad['name'] + ' and stay there for the countdown.']
    # the stock line bigExplosion(%this); hurts the players near by
    notes.append('// The attackers go for the purple generators and the players. A generator that falls explodes, as on the stock map:')
    notes.append('// keep away from it.')
    mos_head(spec, facts, stock, mos_server(True, ['purple']), notes, out)            # Server_OV.cs: purple only
    out.append('')
    more = []
    more.append('// The purple generators are the targets. The stock lines stay, and the last line hands over to OVStdLib.cs')
    targets = m['overrun']['targets']
    i = 0
    while i < len(targets):
        mos_hand(more, targets[i], 'structure::onAdd', '%this', ['target::structure::onAdd(%this);'])
        mos_hand(more, targets[i], 'structure::onDestroyed', '%this, %vehicleId',
                 mos_stock_body(facts, targets[i], 'structure::onDestroyed', ['target::structure::onDestroyed(%this, %vehicleId);']))
        i += 1
    more.append('')
    more.append('// The pad that starts the game. It goes on working as a pad')
    mos_hand_over(more, pad, facts, 'starter', True, False)
    more.append('')
    sub = {'mission_name': spec['mission_name']}
    if 'attacker_tech' in spec:
        sub['attacker_tech'] = spec['attacker_tech']
    if 'drop_zones' in spec:
        sub['drop_zones'] = spec['drop_zones']
    sounds = {}
    mos_sounds(spec, m, sounds)
    sub['music'] = sounds['music']
    if 'planet_sound' in sounds:
        sub['planet_sound'] = sounds['planet_sound']
    overrun_script(sub, more, out)


def build_mode_on_stock_map(spec, facts, out):
    stock = find_stock_map(facts, spec['stock_map'])
    m = facts['stock_maps'][stock]
    if spec['mode'] == 'capture_and_hold':
        mos_build_cnh(spec, facts, m, stock, out)
    elif spec['mode'] == 'king_of_the_hill':
        mos_build_king(spec, facts, m, stock, out)
    else:
        mos_build_overrun(spec, facts, m, stock, out)


KINDS.append(MOS_KIND)
KIND_KEYS[MOS_KIND] = MOS_KEYS
KIND_CHECK[MOS_KIND] = check_mode_on_stock_map
KIND_BUILD[MOS_KIND] = build_mode_on_stock_map
KIND_LIBRARIES[MOS_KIND] = ['CnHStdLib.cs', 'KOTHstdLib.cs', 'OVStdLib.cs']
# ==== kind mode_on_stock_map: end ====

# ==== kind cinematic: start ====
# A scene the game plays by itself: the shots in their order, each with its seconds, and this tool writes the chain that Dynamix's
# twelve cin_*.cs share: fade out, black, the next camera, fade in. Two forms: a map of its own, which starts in onCinematicStart()
# (cin_HA.cs), or a part of the author's own mission, in the order of stock CA4.cs, cinematic() and path1::camera::waypoint4().
# Not yet run in the game. Times are whole hundredths of a second here, places whole thousandths of a metre, speeds whole
# millionths of a metre a second: no sum of decimal numbers can come out differently in another language.
CIN_KIND = 'cinematic'
CIN_KEYS = ['end', 'groups', 'music', 'name', 'preload', 'shots', 'stars', 'where', 'widescreen']
CIN_OWN_KEYS = ['preload', 'stars']                      # own_mission only
CIN_SHOT_KEYS = ['azimuth', 'black', 'camera', 'code', 'colour', 'distance', 'do', 'in', 'incidence', 'object', 'offset', 'other', 'out',
                 'own_colour', 'path', 'place', 'points', 'say', 'seconds']
CIN_POINT_KEYS = ['speed', 'x', 'y', 'z']
CIN_SAY_KEYS = ['at', 'channel', 'file', 'waypoint']
CIN_DO_KEYS = ['action', 'amount', 'at', 'marker', 'path', 'speed', 'target', 'waypoint', 'who']
CIN_GROUP_KEYS = ['at', 'formation', 'group', 'leader', 'path', 'places', 'shot', 'speed']
CIN_PLACE_KEYS = ['x', 'y']
CIN_END_KEYS = ['fade', 'then']
CIN_WHERE = ['own_mission', 'in_mission']
CIN_CAMERAS = ['path', 'flyby', 'tower', 'orbit', 'dominant']
CIN_CAMERA_TITLE = {'path': 'camera path', 'flyby': 'fly-by of', 'tower': 'tower, looks at', 'orbit': 'orbit of', 'dominant': 'over the shoulder of'}
# the keys that belong to some cameras or actions only: [key, those]
CIN_CAMERA_OWN = [['azimuth', ['orbit']], ['distance', ['orbit']], ['incidence', ['orbit']],
                  ['object', ['flyby', 'tower', 'orbit', 'dominant']], ['offset', ['flyby', 'dominant']], ['other', ['dominant']],
                  ['path', ['path']], ['place', ['tower']], ['points', ['path']]]
CIN_ACTIONS = ['guard', 'attack', 'speed', 'damage', 'animation', 'drop_pod']
CIN_ACTION_OWN = [['amount', ['damage']], ['marker', ['drop_pod']], ['path', ['guard']], ['speed', ['speed']], ['target', ['attack']]]
CIN_SPEEDS = ['low', 'medium', 'high']
CIN_SPEED_WORD = {'low': 'Low', 'medium': 'Medium', 'high': 'High'}
CIN_FORMATIONS = ['line', 'places']
CIN_COLOURS = ['black', 'white', 'green', 'own']         # black: 38 of the 40 changes of stock; HE1.cs white; cin_HA.cs green
CIN_COLOUR_TEXT = {'black': '0, 0, 0', 'white': '1, 1, 1', 'green': '0, 1.0, 0'}
CIN_THEN = ['black', 'back', 'debrief']
CIN_LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_'
# words a camera path cannot have for its name: the script's own, and the cameras focusCamera() knows by name
CIN_WORDS = ['break', 'class', 'continue', 'else', 'false', 'for', 'function', 'global', 'if', 'instant', 'nil', 'player', 'return', 'server',
             'splinecamera', 'true', 'while']
# this tool's own limits, and the numbers of the game in the units above
CIN_SHOTS_MAX = 20
CIN_SECONDS_MAX = 600
CIN_FADE_MAX = 10
CIN_PATH_MAX = 200               # characters: a scheduled text holds two paths and must stay under 768
CIN_FILE_MAX = 100
CIN_POINTS_MAX = 64
CIN_WAYPOINT_MAX = 99
CIN_FAR = 99999                  # metres
CIN_FADE_USUAL = 100             # 70 of the 102 fades of the twelve
CIN_BLACK_USUAL = 50             # 15 of the 40 changes; 18 have 0.1
CIN_AFTER_CAMERA = 25            # an object camera takes up to a third of a second (Dave Scott of Dynamix); cin_HB.cs waits 0.25 s
CIN_LAG = 65                     # the camera starts from rest: fitted to Dynamix's recordings, not read in the program
CIN_REST = 1                     # speed 0.000001: the camera stands at that point (26 points of the stock maps)
CIN_VOICES_NEAR = 200


def cin_units(v, scale):
    """The number in whole units (scale 100: hundredths), or None when it is no number, too large or has more digits. A port: v * scale
    and Math.floor() give the same."""
    if is_bool(v) or not (isinstance(v, int) or isinstance(v, float)):
        return None
    if not (v > -10000000 and v < 10000000):
        return None
    x = v * scale
    n = math.floor(x + 0.5)
    if x - n > 0.001 or n - x > 0.001:
        return None
    return n


def cin_text(n, scale, least):
    """Whole units as a number with a point, with at least `least` digits after it: cin_text(150, 100, 1) is 1.5."""
    out = ''
    if n < 0:
        out = '-'
        n = -n
    out += str(n // scale)
    rest = n % scale
    tail = ''
    s = scale // 10
    while s >= 1:
        tail += str(rest // s)
        rest = rest % s
        s = s // 10
    while len(tail) > least and tail[len(tail) - 1] == '0':
        tail = tail[0:len(tail) - 1]
    if len(tail) > 0:
        out += '.' + tail
    return out


def cin_sec(n):
    return cin_text(n, 100, 1)


def cin_colour_part(n):
    return cin_text(n, 100, 0)


def cin_digits(scale):
    n = 0
    while scale > 1:
        scale = scale // 10
        n += 1
    return n


def check_number(c, o, key, default, lo, hi, scale, why, prefix):
    """A number that may have a point. default, lo, hi and what it returns: in units, scale of them to 1."""
    if not (key in o):
        return default
    n = cin_units(o[key], scale)
    if n is None or n < lo or n > hi:
        c.err(prefix + key, 'must be a number from ' + cin_text(lo, scale, 0) + ' to ' + cin_text(hi, scale, 0) + ' with at most ' +
              str(cin_digits(scale)) + ' digits after the point' + why)
        return None
    return n


def cin_numbers(c, o, key, default, lo, hi, scale, what, prefix):
    """A list of three numbers, such as an offset."""
    if not (key in o):
        return default
    v = o[key]
    ok = is_list(v) and len(v) == 3
    out = []
    i = 0
    while ok and i < 3:
        n = cin_units(v[i], scale)
        if n is None or n < lo or n > hi:
            ok = False
        out.append(n)
        i += 1
    if not ok:
        c.err(prefix + key, 'must be a list of three numbers from ' + cin_text(lo, scale, 0) + ' to ' + cin_text(hi, scale, 0) + ', with at most ' +
              str(cin_digits(scale)) + ' digits after the point: ' + what)
        return None
    return out


def cin_three(v, scale):
    return cin_text(v[0], scale, 0) + ', ' + cin_text(v[1], scale, 0) + ', ' + cin_text(v[2], scale, 0)


def cin_slashes(v):
    """A path with / between its names: inside "..." a \\ would have to be written twice, in a scheduled text four times."""
    out = ''
    i = 0
    while i < len(v):
        if v[i] == '\\':
            out += '/'
        else:
            out += v[i]
        i += 1
    return out


def cin_path(c, o, key, required, prefix):
    """The path of an object of the .mis, as the script writes it; '' when it is left out, None when refused."""
    if not (key in o):
        if required:
            c.err(prefix + key, 'is required: the path of an object of the map, such as MissionGroup/scene/herc1')
            return None
        return ''
    v = mission_check_path(c, prefix + key, o[key])
    if v is not None and len(v) > CIN_PATH_MAX:
        c.err(prefix + key, 'must not be longer than ' + str(CIN_PATH_MAX) + ' characters (this tool\'s own limit)')
        return None
    if v is None:
        return None
    return cin_slashes(v)


def cin_first_letter(s):
    """The text can begin a name of the script: no digit in front, and not ID in capitals, which makes a tag of a word."""
    if CIN_LETTERS.find(s[0]) < 0:
        return False
    return s.find('ID') != 0


def cin_foreign(c, o, own, value, word, prefix):
    """Refuses the keys that belong to another camera or action than value."""
    i = 0
    while i < len(own):
        if own[i][0] in o and value is not None and not contains(own[i][1], value):
            c.err(prefix + own[i][0], 'does not belong to the ' + word + ' "' + value + '", only to: ' + ', '.join(own[i][1]))
        i += 1


def cin_file(c, o, key, required, prefix):
    if required and not (key in o):
        c.err(prefix + key, 'is required: a sound file, such as "voice1.wav"')
        return None
    v = mission_check_file(c, o, key, ['.wav'], prefix, ' (stock "cin_ha_01.wav")')
    if v is not None and len(v) > CIN_FILE_MAX:
        c.err(prefix + key, 'must not be longer than ' + str(CIN_FILE_MAX) + ' characters (this tool\'s own limit)')
        return None
    if v is not None and required and len(v) == 0:
        c.err(prefix + key, 'must not be empty')
        return None
    return v


def cin_moment(c, o, shot, prefix):
    """at and waypoint of a line of say or do: [the camera point or 0, hundredths], or None."""
    at = check_number(c, o, 'at', 0, 0, CIN_SECONDS_MAX * 100, 100, '', prefix)
    point = 0
    if 'waypoint' in o:
        if shot['camera'] is not None and shot['camera'] != 'path':
            c.err(prefix + 'waypoint', 'only a shot along a camera path has camera points')
            return None
        point = check_whole(c, o, 'waypoint', 0, 2, CIN_WAYPOINT_MAX, ': the points are counted from 1, and the first is where the '
                            'shot starts (leave waypoint out for that)', prefix)
        if point is not None and len(shot['points']) > 0 and point > len(shot['points']):
            c.err(prefix + 'waypoint', 'the camera path of this shot has fewer points')
            return None
    if at is None or point is None:
        return None
    if shot['seconds'] is not None and at > shot['seconds']:
        c.err(prefix + 'at', 'comes after the end of the shot, which its "seconds" give')
        return None
    return [point, at]


def cin_speed(c, o, key, default, prefix):
    return check_enum(c, o, key, CIN_SPEEDS, default, prefix)


def cin_code_fault(s):
    """Why the author's own lines would break the script, or '' when no such fault is seen: a text without its end, or a ( or {
    without its partner. Everything else is for the checker cs_lint.py."""
    open_marks = ''
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == '"' or ch == '\'':
            i += 1
            while i < len(s) and s[i] != ch and s[i] != '\n':
                if ch == '"' and s[i] == '\\':
                    i += 1
                i += 1
            if i >= len(s) or s[i] == '\n':
                return 'has a text without its closing ' + ch
        elif ch == '#' or (ch == '/' and i + 1 < len(s) and s[i + 1] == '/'):
            while i < len(s) and s[i] != '\n':
                i += 1
        elif ch == '(' or ch == '{':
            open_marks += ch
        elif ch == ')' or ch == '}':
            want = '(' if ch == ')' else '{'
            if len(open_marks) == 0 or open_marks[len(open_marks) - 1] != want:
                return 'has a ' + ch + ' with no ' + want + ' before it'
            open_marks = open_marks[0:len(open_marks) - 1]
        i += 1
    if len(open_marks) > 0:
        return 'has a ' + open_marks[len(open_marks) - 1] + ' that is never closed'
    return ''


def cin_check_points(c, v, at):
    """The camera points: a list of [x, y, z, speed] in units, [] when refused."""
    if not is_list(v) or len(v) < 2 or len(v) > CIN_POINTS_MAX:
        c.err(at, 'must be a list of 2 to ' + str(CIN_POINTS_MAX) + ' camera points')
        return []
    out = []
    i = 0
    while i < len(v):
        here = at + '[' + str(i + 1) + ']'
        if not is_obj(v[i]):
            c.err(here, 'must be an object such as {"x": 0, "y": 120, "z": 95, "speed": 5}')
        else:
            check_keys(c, v[i], CIN_POINT_KEYS, here + '.')
            one = []
            j = 0
            while j < 3:
                k = CIN_PLACE_KEYS[j] if j < 2 else 'z'
                if not (k in v[i]):
                    c.err(here + '.' + k, 'is required')
                else:
                    n = check_number(c, v[i], k, None, -CIN_FAR * 1000, CIN_FAR * 1000, 1000, '', here + '.')
                    if n is not None:
                        one.append(n)
                j += 1
            if not ('speed' in v[i]):
                c.err(here + '.speed', 'is required')
            else:
                n = check_number(c, v[i], 'speed', None, 1, 1000000000, 1000000, '. To hold the camera still write 0.000001, as the stock '
                                 'maps do: they never have 0', here + '.')
                if n is not None:
                    one.append(n)
            if len(one) == 4:
                out.append(one)
        i += 1
    if len(out) < len(v):
        return []
    i = 0
    while i < len(out):
        # the camera's line is closed: the point before the first is the last
        k = i - 1
        if k < 0:
            k = len(out) - 1
        if out[i][0] == out[k][0] and out[i][1] == out[k][1] and out[i][2] == out[k][2] and not (i == 0 and len(out) == 2):
            c.err(at + '[' + str(i + 1) + ']', 'stands on the same spot as ' + ('the last point (the camera\'s line is closed)' if i == 0 else 'the point before it') +
                  '. A community cinematic with two such points froze the game: move them apart; to stand still use the speed 0.000001')
            return []
        i += 1
    return out


def cin_leg(p, i):
    """Metres from camera point i to the next: along the closed Catmull-Rom curve, in 32 straight pieces. That the camera takes this
    curve is fitted to the times in Dynamix's recordings."""
    n = len(p)
    a = p[(i + n - 1) % n]
    b = p[i]
    d = p[(i + 1) % n]
    e = p[(i + 2) % n]
    total = 0.0
    last = [b[0] / 1000, b[1] / 1000, b[2] / 1000]
    k = 1
    while k <= 32:
        t = k / 32
        t2 = t * t
        t3 = t2 * t
        now = []
        j = 0
        while j < 3:
            m0 = (d[j] - a[j]) / 2000
            m1 = (e[j] - b[j]) / 2000
            now.append((2 * t3 - 3 * t2 + 1) * (b[j] / 1000) + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * (d[j] / 1000) + (t3 - t2) * m1)
            j += 1
        x = now[0] - last[0]
        y = now[1] - last[1]
        z = now[2] - last[2]
        total += math.sqrt(x * x + y * y + z * z)
        last = now
        k += 1
    return total


def cin_reach(p, point):
    """Hundredths of a second from the start of the shot until the camera is at the point (counted from 1), or None when it stands
    still before. Seconds of a leg: metres by the speed of the point it starts at; and once CIN_LAG."""
    t = 0.0
    i = 0
    while i < point - 1:
        if p[i][3] == CIN_REST:
            return None
        t += cin_leg(p, i) / (p[i][3] / 1000000)
        i += 1
    if t > 1000000:
        return None
    if point > 1:
        return math.floor(t * 100 + 0.5) + CIN_LAG
    return 0


def cin_rests(p):
    i = 0
    while i < len(p):
        if p[i][3] == CIN_REST:
            return True
        i += 1
    return False


def cin_colour(c, s, prefix):
    """The colour of the fade at the shot's end, as fadeEvent() takes it."""
    v = check_enum(c, s, 'colour', CIN_COLOURS, 'black', prefix)
    if v == 'own':
        if not ('own_colour' in s):
            c.err(prefix + 'own_colour', 'is required with "colour": "own"')
            return CIN_COLOUR_TEXT['black']
    elif 'own_colour' in s:
        c.err(prefix + 'own_colour', 'needs "colour": "own" beside it')
        return CIN_COLOUR_TEXT['black']
    if v is None:
        return CIN_COLOUR_TEXT['black']
    if v != 'own':
        return CIN_COLOUR_TEXT[v]
    n = cin_numbers(c, s, 'own_colour', None, 0, 100, 100, 'red, green and blue', prefix)
    if n is None:
        return CIN_COLOUR_TEXT['black']
    return cin_colour_part(n[0]) + ', ' + cin_colour_part(n[1]) + ', ' + cin_colour_part(n[2])


def cin_check_say(c, s, shot, at):
    if not ('say' in s):
        return
    if not is_list(s['say']):
        c.err(at + 'say', 'must be a list of sounds')
        return
    i = 0
    while i < len(s['say']):
        o = s['say'][i]
        here = at + 'say[' + str(i + 1) + ']'
        if not is_obj(o):
            c.err(here, 'must be an object such as {"at": 4, "file": "voice1.wav"}')
        else:
            check_keys(c, o, CIN_SAY_KEYS, here + '.')
            f = cin_file(c, o, 'file', True, here + '.')
            ch = check_whole(c, o, 'channel', 2, 2, 3, ': 2 for the first speaker, 3 for the second (the music has 1)', here + '.')
            m = cin_moment(c, o, shot, here + '.')
            if f is not None and ch is not None and m is not None:
                shot['say'].append([m[0], m[1], f, ch, here])
        i += 1


def cin_check_do(c, s, shot, at):
    if not ('do' in s):
        return
    if not is_list(s['do']):
        c.err(at + 'do', 'must be a list of actions')
        return
    i = 0
    while i < len(s['do']):
        o = s['do'][i]
        here = at + 'do[' + str(i + 1) + ']'
        if not is_obj(o):
            c.err(here, 'must be an object such as {"at": 9, "action": "guard", "who": "MissionGroup/tanks", "path": "MissionGroup/road"}')
        else:
            here = here + '.'
            check_keys(c, o, CIN_DO_KEYS, here)
            if not ('action' in o):
                c.err(here + 'action', 'is required: one of ' + ', '.join(CIN_ACTIONS))
            a = check_enum(c, o, 'action', CIN_ACTIONS, None, here)
            cin_foreign(c, o, CIN_ACTION_OWN, a, 'action', here)
            who = cin_path(c, o, 'who', True, here)
            what = None
            if a == 'guard':
                what = cin_path(c, o, 'path', True, here)
            elif a == 'attack':
                what = cin_path(c, o, 'target', True, here)
            elif a == 'drop_pod':
                what = cin_path(c, o, 'marker', True, here)
            elif a == 'speed':
                if not ('speed' in o):
                    c.err(here + 'speed', 'is required: one of ' + ', '.join(CIN_SPEEDS))
                what = cin_speed(c, o, 'speed', None, here)
            elif a == 'damage':
                if not ('amount' in o):
                    c.err(here + 'amount', 'is required (the stock cinematics take 1000 to 4000 for a building, 4500 to 25000 for a Herc)')
                n = check_whole(c, o, 'amount', None, 1, BIG, '', here)
                if n is not None:
                    what = num_text(n)
            elif a == 'animation':
                what = ''
            m = cin_moment(c, o, shot, here)
            if a is not None and who is not None and what is not None and m is not None:
                shot['do'].append([m[0], m[1], a, who, what, at + 'do[' + str(i + 1) + ']'])
        i += 1


def cin_check_shot(c, s, number, plan):
    """One shot, as the plan keeps it. A value that was refused is None."""
    at = 'shots[' + str(number) + ']'
    shot = {'camera': None, 'seconds': None, 'in': -1, 'out': CIN_FADE_USUAL, 'black': CIN_BLACK_USUAL, 'colour': CIN_COLOUR_TEXT['black'],
            'points': [], 'say': [], 'do': [], 'code': '', 'look': None, 'name': '', 'object': '', 'other': '', 'at': at}
    if not is_obj(s):
        c.err(at, 'must be an object such as {"camera": "path", "path": "path1", "seconds": 20}')
        return shot
    at = at + '.'
    check_keys(c, s, CIN_SHOT_KEYS, at)
    if not ('camera' in s):
        c.err(at + 'camera', 'is required: one of ' + ', '.join(CIN_CAMERAS))
    cam = check_enum(c, s, 'camera', CIN_CAMERAS, None, at)
    shot['camera'] = cam
    cin_foreign(c, s, CIN_CAMERA_OWN, cam, 'camera', at)
    if not ('seconds' in s):
        c.err(at + 'seconds', 'is required: how long this camera is on')
    shot['seconds'] = check_number(c, s, 'seconds', None, 100, CIN_SECONDS_MAX * 100, 100, '', at)
    if cam == 'path':
        if not ('path' in s):
            c.err(at + 'path', 'is required: the name of the Camera Path Rep in the map, such as path1')
        else:
            v = s['path']
            if not is_str(v) or len(v) < 1 or len(v) > CAMPAIGN_NAME_MAX or not name_chars_ok(v, '') or not cin_first_letter(v) or \
                    contains(CIN_WORDS, lower_ascii(v)):
                c.err(at + 'path', 'must be the name of the Camera Path Rep in the map, without a folder: 1 to ' + str(CAMPAIGN_NAME_MAX) +
                      ' letters, digits and _, no digit or capital ID in front, and no word of the script language')
            else:
                shot['name'] = v
                i = 0
                while i < len(plan):
                    if lower_ascii(plan[i]['name']) == lower_ascii(v):
                        c.err(at + 'path', '"' + v + '" is the camera path of shot ' + str(i + 1) + ' already. The game calls a path\'s functions '
                              'by its name, so the lines of both shots would run each time: make a second path in the map')
                    i += 1
        if 'points' in s:
            shot['points'] = cin_check_points(c, s['points'], at + 'points')
    elif cam is not None:
        o = cin_path(c, s, 'object', True, at)
        if o is not None:
            shot['object'] = o
        if cam == 'flyby':
            shot['look'] = cin_numbers(c, s, 'offset', [-6000, 40000, 2000], -CIN_FAR * 1000, CIN_FAR * 1000, 1000, 'metres to the side, ahead and up', at)
        if cam == 'tower':
            if not ('place' in s):
                c.err(at + 'place', 'is required: the place of the camera on the map, three numbers')
            shot['look'] = cin_numbers(c, s, 'place', None, -CIN_FAR * 1000, CIN_FAR * 1000, 1000, 'x, y and z on the map', at)
        if cam == 'orbit':
            shot['look'] = [check_number(c, s, 'distance', 20000, 1000, 10000000, 1000, '', at),
                            check_number(c, s, 'azimuth', 180000, -360000, 360000, 1000, '', at),
                            check_number(c, s, 'incidence', 20000, -90000, 90000, 1000, '', at)]
        if cam == 'dominant':
            o = cin_path(c, s, 'other', True, at)
            if o is not None:
                shot['other'] = o
            shot['look'] = cin_numbers(c, s, 'offset', [0, -25000, 12000], -CIN_FAR * 1000, CIN_FAR * 1000, 1000, 'metres to the side, ahead and up', at)
    if 'in' in s:
        shot['in'] = check_number(c, s, 'in', None, 0, CIN_FADE_MAX * 100, 100, '; 0 is a cut', at)
    shot['out'] = check_number(c, s, 'out', CIN_FADE_USUAL, 0, CIN_FADE_MAX * 100, 100, '; 0 is a cut', at)
    shot['black'] = check_number(c, s, 'black', CIN_BLACK_USUAL, 10, 300, 100, '', at)
    shot['colour'] = cin_colour(c, s, at)
    cin_check_say(c, s, shot, at)
    cin_check_do(c, s, shot, at)
    if 'code' in s:
        v = mission_check_text(c, s, 'code', True, None, at)
        if v is not None and campaign_empty(v):
            c.err(at + 'code', 'must not be empty: leave it out if you have no lines of your own')
        elif v is not None:
            fault = cin_code_fault(v)
            if fault != '':
                c.err(at + 'code', fault + ': the lines after it would be lost')
            else:
                shot['code'] = v
    return shot


def cin_check_groups(c, spec, plan):
    """The groups of vehicles: [group, leader, formation line or '', speed, path, shot or 0, hundredths, place in the spec]."""
    out = []
    if not ('groups' in spec):
        return out
    if not is_list(spec['groups']):
        c.err('groups', 'must be a list of groups')
        return out
    seen = []
    i = 0
    while i < len(spec['groups']):
        g = spec['groups'][i]
        at = 'groups[' + str(i + 1) + ']'
        if not is_obj(g):
            c.err(at, 'must be an object such as {"group": "MissionGroup/convoy", "leader": "MissionGroup/convoy/lead"}')
            i += 1
            continue
        at = at + '.'
        check_keys(c, g, CIN_GROUP_KEYS, at)
        group = cin_path(c, g, 'group', True, at)
        if group is not None:
            if contains(seen, lower_ascii(group)):
                c.err(at + 'group', '"' + group + '" is named twice. For a second order use "do" in a shot')
            seen.append(lower_ascii(group))
        leader = cin_path(c, g, 'leader', False, at)
        speed = cin_speed(c, g, 'speed', 'low', at)
        path = cin_path(c, g, 'path', False, at)
        places = ''
        f = check_enum(c, g, 'formation', CIN_FORMATIONS, '', at)
        if f is not None and f != '' and not ('leader' in g):
            c.err(at + 'formation', 'needs a leader: the others keep their places behind it')
        if f == 'line':
            places = '0,0,0,  0,-30,0,  0,-60,0,  0,-90,0'              # cin_HA.cs, its formation Delta
        if f == 'places':
            if not ('places' in g):
                c.err(at + 'places', 'is required with "formation": "places"')
            elif not is_list(g['places']) or len(g['places']) < 1 or len(g['places']) > 8:
                c.err(at + 'places', 'must be a list of 1 to 8 places: one for each vehicle behind the leader')
            else:
                places = '0,0,0'
                j = 0
                while j < len(g['places']):
                    p = g['places'][j]
                    here = at + 'places[' + str(j + 1) + ']'
                    if not is_obj(p):
                        c.err(here, 'must be an object such as {"x": 20, "y": -20}')
                    else:
                        check_keys(c, p, CIN_PLACE_KEYS, here + '.')
                        k = 0
                        places += ',  '
                        while k < 2:
                            if not (CIN_PLACE_KEYS[k] in p):
                                c.err(here + '.' + CIN_PLACE_KEYS[k], 'is required')
                            n = check_whole(c, p, CIN_PLACE_KEYS[k], None, -1000, 1000, ' (metres from the leader; below 0 for y is behind it)', here + '.')
                            if n is not None:
                                places += num_text(n) + ','
                            k += 1
                        places += '0'
                    j += 1
        elif 'places' in g:
            c.err(at + 'places', 'needs "formation": "places" beside it')
        shot = 0
        when_at = 0
        if ('shot' in g or 'at' in g) and not ('path' in g):
            c.err(at + 'path', 'is required with "shot" or "at": they say when the group sets off along its path')
        if 'at' in g and not ('shot' in g):
            c.err(at + 'shot', 'is required with "at": the shot from whose start the seconds are counted')
        if 'shot' in g:
            shot = check_whole(c, g, 'shot', 0, 1, CIN_SHOTS_MAX, '', at)
            if shot is not None and shot > len(plan):
                c.err(at + 'shot', 'there is no such shot')
                shot = None
            when_at = check_number(c, g, 'at', 0, 0, CIN_SECONDS_MAX * 100, 100, '', at)
            if shot is not None and when_at is not None and plan[shot - 1]['seconds'] is not None and when_at > plan[shot - 1]['seconds']:
                c.err(at + 'at', 'comes after the end of that shot, which its "seconds" give')
        out.append([group, leader, places, speed, path, shot, when_at])
        i += 1
    return out


def cin_check_chain(c, own, plan, fade):
    """What joins two shots: the fades and the seconds. Puts the length of each fade in into the plan."""
    ok = True
    i = 0
    while i < len(plan):
        p = plan[i]
        if i == 0:
            if own:
                if p['in'] is not None and p['in'] > 0:
                    c.warn(p['at'] + '.in', 'changes nothing: no stock cinematic fades its first shot in, and this tool does not either')
                p['in'] = 0
            elif p['in'] == 0:
                c.err(p['at'] + '.in', 'must not be a cut: a scene inside a mission begins with a fade out of the cockpit')
            elif p['in'] == -1:
                p['in'] = CIN_FADE_USUAL
        else:
            before = plan[i - 1]['out']
            if p['in'] == -1:
                p['in'] = 0 if before == 0 else CIN_FADE_USUAL
            elif p['in'] == 0 and before is not None and before > 0:
                c.err(p['at'] + '.in', 'is a cut, but the shot before it fades out: the picture would stay dark. Make that "out" 0 too')
            elif p['in'] is not None and p['in'] > 0 and before == 0:
                c.err(p['at'] + '.in', 'is a fade, but the shot before it ends with a cut. Give that one an "out" too')
        i += 1
    i = 0
    while i < len(plan):
        p = plan[i]
        last = i == len(plan) - 1
        need = 0
        if p['in'] is None or p['seconds'] is None or p['out'] is None or p['black'] is None or (last and fade is None):
            ok = False
        else:
            if p['in'] > 0:
                need = p['in']
                if p['camera'] != 'path' or (i == 0 and not own):
                    need += CIN_AFTER_CAMERA
            if last:
                need += fade
            elif p['out'] > 0:
                need += p['out'] + p['black']
            if need > p['seconds']:
                c.err(p['at'] + '.seconds', 'too short for its fades, and for the dark pause before the next shot if there is one')
                ok = False
        i += 1
    return ok


def cin_dark(plan, i):
    """Hundredths of a second into shot i at which nothing of it is seen any more."""
    p = plan[i]
    if i == len(plan) - 1:
        return p['seconds']
    if p['out'] > 0:
        return p['seconds'] - p['black']
    return p['seconds']


def cin_warn(c, spec, plan, then):
    s = spec['shots'][len(plan) - 1]
    lost = ['out', 'black']
    i = 0
    while i < 2:
        if lost[i] in s:
            c.warn(plan[len(plan) - 1]['at'] + '.' + lost[i], 'changes nothing: the last shot ends with the fade of "end"')
        i += 1
    i = 0
    while i < len(plan) - 1:
        if plan[i]['out'] == 0 and ('black' in spec['shots'][i] or 'colour' in spec['shots'][i]):
            c.warn(plan[i]['at'] + '.out', 'a cut has no colour and no pause: "black" and "colour" of this shot change nothing')
        i += 1
    heard = []
    start = 0
    i = 0
    while i < len(plan):
        p = plan[i]
        dark = cin_dark(plan, i)
        if p['camera'] == 'path':
            if len(p['points']) > 0:
                t = cin_reach(p['points'], len(p['points']))
                if t is not None and t < dark and not cin_rests(p['points']):
                    c.warn(p['at'] + '.seconds', 'longer than its camera path: by reckoning the camera is at the last point after about ' +
                           cin_sec(t) + ' seconds and then turns back towards the first. Make the path longer or slower, or the shot shorter')
            if i == len(plan) - 1 and then == 'black' and not cin_rests(p['points']):
                c.warn(p['at'] + '.path', 'this is the last camera path. Its last point needs the speed 0.000001, or the camera goes round and the '
                       'functions of the path run again' + (': none of the points you gave has it' if len(p['points']) > 0 else ''))
        both = [p['say'], p['do']]
        k = 0
        while k < 2:
            j = 0
            while j < len(both[k]):
                e = both[k][j]
                place = e[len(e) - 1]
                t = 0
                if e[0] > 0:
                    if len(p['points']) == 0:
                        t = None
                    else:
                        t = cin_reach(p['points'], e[0])
                        if t is None or t + e[1] > p['seconds']:
                            c.warn(place, 'by reckoning the camera is not at that point in time: the shot ends first, and this never happens. Take an '
                                   'earlier point, or leave waypoint out')
                            t = None
                if k == 0 and t is not None:
                    now = start + t + e[1]
                    near = False
                    n = 0
                    while n < len(heard):
                        if heard[n][0] == e[3] and now - heard[n][1] < CIN_VOICES_NEAR and heard[n][1] - now < CIN_VOICES_NEAR:
                            near = True
                        n += 1
                    if near:
                        c.warn(place, 'starts less than 2 seconds from another sound on the same channel: the second waits until the first has '
                               'ended. Two speakers take the channels 2 and 3')
                    heard.append([e[3], now])
                j += 1
            k += 1
        start += p['seconds']
        i += 1


def cin_check_preload(c, spec):
    if not ('preload' in spec):
        return
    v = spec['preload']
    if not is_list(v) or len(v) < 1:
        c.err('preload', 'must be a list of at least one block of the ground, such as "cin_ha.ted#2.dtb"')
        return
    i = 0
    while i < len(v):
        if not is_str(v[i]) or not name_chars_ok(v[i], '#.-') or not ends_with_ci(v[i], '.dtb') or len(v[i]) < 5 or len(v[i]) > CIN_FILE_MAX:
            c.err('preload', 'item ' + str(i + 1) + ' must be a block of the ground, such as "cin_ha.ted#2.dtb": letters, digits and _ - . # only, '
                  'with .dtb at the end, and not longer than ' + str(CIN_FILE_MAX) + ' characters')
        i += 1


def check_cinematic(c, spec, facts, exe):
    if not ('where' in spec):
        c.err('where', 'is required: own_mission for a map that is nothing but the scene, in_mission for a scene in a mission of yours')
    where = check_enum(c, spec, 'where', CIN_WHERE, None)
    own = where != 'in_mission'
    if not ('name' in spec):
        c.err('name', 'is required: the name of the scene, such as cin_mine')
    name = check_text(c, spec, 'name', None, False, False)
    if name is not None:
        r = campaign_mission_refusal(name, facts)
        if r is not None:
            c.err('name', r)
        elif not cin_first_letter(name):
            c.err('name', 'must not start with a digit or with ID in capitals: the script\'s functions start with it')
    check_bool(c, spec, 'widescreen', True)
    cin_file(c, spec, 'music', False, '')
    i = 0
    while i < len(CIN_OWN_KEYS):
        if CIN_OWN_KEYS[i] in spec and where == 'in_mission':
            c.err(CIN_OWN_KEYS[i], 'only for own_mission: inside a mission it would change the mission too')
        i += 1
    if own:
        check_bool(c, spec, 'stars', None)
        cin_check_preload(c, spec)
    fade = CIN_FADE_USUAL
    then = 'black' if own else 'back'
    if 'end' in spec:
        if not is_obj(spec['end']):
            c.err('end', 'must be an object such as {"fade": 2, "then": "back"}')
        else:
            check_keys(c, spec['end'], CIN_END_KEYS, 'end.')
            fade = check_number(c, spec['end'], 'fade', fade, 25, CIN_FADE_MAX * 100, 100, '', 'end.')
            then = check_enum(c, spec['end'], 'then', CIN_THEN, then, 'end.')
            if then == 'black' and where == 'in_mission':
                c.err('end.then', '"black" is only for own_mission: the player would be left in the dark')
            if then == 'debrief' and where == 'own_mission':
                c.err('end.then', '"debrief" is only for in_mission: a map of its own has no debriefing')
    plan = []
    if not ('shots' in spec):
        c.err('shots', 'is required: a list of 1 to ' + str(CIN_SHOTS_MAX) + ' shots, in the order they are shown')
    elif not is_list(spec['shots']) or len(spec['shots']) < 1 or len(spec['shots']) > CIN_SHOTS_MAX:
        c.err('shots', 'must be a list of 1 to ' + str(CIN_SHOTS_MAX) + ' shots, in the order they are shown')
    else:
        i = 0
        while i < len(spec['shots']):
            plan.append(cin_check_shot(c, spec['shots'][i], i + 1, plan))
            i += 1
    cin_check_groups(c, spec, plan)
    if len(plan) > 0 and cin_check_chain(c, own, plan, fade) and len(c.errors) == 0:
        cin_warn(c, spec, plan, then)


def cin_line(out, delay, text):
    """A line of a function: now, or by schedule() (cin_HA.cs)."""
    if delay == 0:
        out.append('   ' + text)
    else:
        out.append('   schedule( "' + campaign_escaped(text, False) + '", ' + cin_sec(delay) + ' );')


def cin_quoted(v):
    return '"' + v + '"'


def cin_do_text(e):
    """The command of an action: [.., .., action, who, what]."""
    who = cin_quoted(e[3])
    if e[2] == 'guard':
        return 'order( ' + who + ', Guard, ' + cin_quoted(e[4]) + ' );'                 # cin_HA.cs
    if e[2] == 'attack':
        return 'order( ' + who + ', Attack, ' + cin_quoted(e[4]) + ' );'                # CIN_HE2.cs
    if e[2] == 'speed':
        return 'order( ' + who + ', Speed, ' + CIN_SPEED_WORD[e[4]] + ' );'             # cin_HA.cs
    if e[2] == 'damage':
        return 'damageObject( ' + who + ', ' + e[4] + ' );'                             # cin_HB.cs
    if e[2] == 'animation':
        return 'playAnimSequence( ' + who + ', 0.0, 1.0 );'                             # cin_HB.cs, cin_HB3.cs
    return 'dropPod( ' + cin_quoted(e[4]) + ', ' + who + ' );'                          # hd2.cs


def cin_camera_text(p):
    who = cin_quoted(p['object'])
    if p['camera'] == 'path':
        return 'focusCamera( splineCamera, ' + p['name'] + ' );'                        # every cin_*.cs
    if p['camera'] == 'flyby':
        return 'setFlybyCamera( ' + who + ', ' + cin_three(p['look'], 1000) + ' );'     # HA2.cs
    if p['camera'] == 'tower':
        return 'setTowerCamera( ' + who + ', ' + cin_three(p['look'], 1000) + ' );'     # HA4.cs
    if p['camera'] == 'orbit':
        return 'setOrbitCamera( ' + who + ', ' + cin_three(p['look'], 1000) + ' );'     # HA3.cs
    return 'setDominantCamera( ' + who + ', ' + cin_quoted(p['other']) + ', ' + cin_three(p['look'], 1000) + ' );'      # HA4.cs, hd2.cs


def cin_fade(way, seconds, colour):
    return 'fadeEvent( 0, ' + way + ', ' + cin_sec(seconds) + ', ' + colour + ' );'


def cin_shot_lines(spec, plan, groups, i, base, fade, then, out):
    """What a shot does, counted from its start; base: hundredths from the start of the function until then."""
    p = plan[i]
    own = spec['where'] == 'own_mission'
    if p['in'] > 0:
        wait = 0 if p['camera'] == 'path' and i > 0 else CIN_AFTER_CAMERA
        cin_line(out, base + wait, cin_fade('in', p['in'], plan[i - 1]['colour'] if i > 0 else CIN_COLOUR_TEXT['black']))
    k = 0
    while k < len(groups):
        g = groups[k]
        if g[5] == i + 1:
            cin_line(out, base + g[6], cin_do_text([0, 0, 'guard', g[1] if g[1] != '' else g[0], g[4]]))
        k += 1
    cin_events(p, 0, base, out)
    if p['code'] != '':
        cin_line(out, base, spec['name'] + '_own' + str(i + 1) + '();')
    if i == len(plan) - 1:
        if then == 'black':
            cin_line(out, base + p['seconds'] - fade, cin_fade('out', fade, p['colour']))
        return
    if p['out'] > 0:
        cin_line(out, base + p['seconds'] - p['black'] - p['out'], cin_fade('out', p['out'], p['colour']))
    if plan[i + 1]['camera'] == 'path':
        cin_line(out, base + p['seconds'], cin_camera_text(plan[i + 1]))
    else:
        cin_line(out, base + p['seconds'], spec['name'] + '_shot' + str(i + 2) + '();')


def cin_events(p, point, base, out):
    """The sounds and the actions that are counted from a camera point (0: from the start of the shot)."""
    i = 0
    while i < len(p['say']):
        e = p['say'][i]
        if e[0] == point:
            cin_line(out, base + e[1], 'say( 0, ' + str(e[3]) + ', ' + cin_quoted(e[2]) + ' );')
        i += 1
    i = 0
    while i < len(p['do']):
        if p['do'][i][0] == point:
            cin_line(out, base + p['do'][i][1], cin_do_text(p['do'][i]))
        i += 1


def cin_pad_left(s, n):
    while len(s) < n:
        s = ' ' + s
    return s


def cin_add_new(lst, v):
    if v != '' and not contains(lst, v):
        lst.append(v)


def cin_head(spec, plan, groups, starts, over, then, out):
    """The shot list as a table, and what the map must hold."""
    own = spec['where'] == 'own_mission'
    name = spec['name']
    out.append('//')
    if own:
        out.append('// A cinematic: a scene that plays by itself. Save it as ' + name + '.cs beside ' + name + '.mis.')
        out.append('// Host it with Create Game: on a dedicated server nothing starts it.')
    else:
        out.append('// A scene inside a mission. This is no script of its own: copy the lines below this head into your mission\'s script,')
        out.append('// and call  ' + name + '_play();  where the scene shall begin. It plays once in a mission.')
        out.append('// It takes the view of every player. It is meant for a mission with one.')
    out.append('// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.')
    out.append('//')
    out.append('// The shots, in seconds from the start:')
    out.append('// shot |  from |    to | camera, and the sounds with their time')
    i = 0
    while i < len(plan):
        p = plan[i]
        what = p['name'] if p['camera'] == 'path' else p['object']
        out.append('// ' + cin_pad_left(str(i + 1), 4) + ' | ' + cin_pad_left(cin_sec(starts[i]), 5) + ' | ' +
                   cin_pad_left(cin_sec(starts[i] + p['seconds']), 5) + ' | ' + CIN_CAMERA_TITLE[p['camera']] + ' ' + what)
        j = 0
        while j < len(p['say']):
            e = p['say'][j]
            when_text = cin_sec(starts[i] + e[1])
            if e[0] > 0:
                when_text = 'point ' + str(e[0]) + ' + ' + cin_sec(e[1])
            out.append('//      |       |       |    ' + when_text + '  ' + e[2])
            j += 1
        i += 1
    if then == 'black':
        out.append('// It ends in black, at ' + cin_sec(over) + '.')
    elif then == 'back':
        out.append('// Then the cockpit comes back, from ' + cin_sec(over + 50) + ' on.')
    else:
        out.append('// Then the mission ends and the debriefing comes, at ' + cin_sec(over + 50) + '. The primary objectives decide whether it is won:')
        out.append('// set each one\'s status to *IDSTR_OBJ_COMPLETED before you call ' + name + '_play();')
    paths = []
    things = []
    sounds = []
    cin_add_new(sounds, get(spec, 'music', ''))
    i = 0
    while i < len(groups):
        cin_add_new(things, groups[i][0])
        cin_add_new(things, groups[i][1])
        cin_add_new(things, groups[i][4])
        i += 1
    i = 0
    while i < len(plan):
        cin_add_new(paths, plan[i]['name'])
        cin_add_new(things, plan[i]['object'])
        cin_add_new(things, plan[i]['other'])
        j = 0
        while j < len(plan[i]['do']):
            cin_add_new(things, plan[i]['do'][j][3])
            if plan[i]['do'][j][2] == 'guard' or plan[i]['do'][j][2] == 'attack' or plan[i]['do'][j][2] == 'drop_pod':
                cin_add_new(things, plan[i]['do'][j][4])
            j += 1
        j = 0
        while j < len(plan[i]['say']):
            cin_add_new(sounds, plan[i]['say'][j][2])
            j += 1
        i += 1
    out.append('//')
    out.append('// What the map must hold, with these very names:')
    if own:
        out.append('//   one drop point, far away, where the camera never looks')
    lists = [['a camera path (the name of its Camera Path Rep)', paths], ['', things]]
    i = 0
    while i < 2:
        j = 0
        while j < len(lists[i][1]):
            out.append('//   ' + lists[i][1][j] + (', ' + lists[i][0] if lists[i][0] != '' else ''))
            j += 1
        i += 1
    if len(sounds) > 0:
        out.append('// Sound files: ' + sounds[0] + (',' if len(sounds) > 1 else ''))
        j = 1
        while j < len(sounds):
            out.append('//   ' + sounds[j] + (',' if j < len(sounds) - 1 else ''))
            j += 1
    out.append('')


def build_cinematic(spec, facts, out):
    c = Checker()
    own = spec['where'] == 'own_mission'
    name = spec['name']
    plan = []
    i = 0
    while i < len(spec['shots']):
        plan.append(cin_check_shot(c, spec['shots'][i], i + 1, plan))
        i += 1
    groups = cin_check_groups(c, spec, plan)
    end = get(spec, 'end', {})
    fade = check_number(c, end, 'fade', CIN_FADE_USUAL, 25, CIN_FADE_MAX * 100, 100, '', 'end.')
    then = get(end, 'then', 'black' if own else 'back')
    cin_check_chain(c, own, plan, fade)
    # when each camera comes on. The first: at once on its path; an object camera half a second in (a proposal: cin_HB3.cs has one
    # at 6.5 s, none has one at the very start); inside a mission after the fade out, as in CA4.cs
    first = 125
    if own:
        first = 0 if plan[0]['camera'] == 'path' else 50
    starts = []
    over = first
    i = 0
    while i < len(plan):
        starts.append(over)
        over += plan[i]['seconds']
        i += 1
    wide = get(spec, 'widescreen', True)
    cin_head(spec, plan, groups, starts, over, then, out)
    begun = '$' + name + '_started'
    out.append(begun + ' = false;')
    out.append('')
    if own:
        out.append('function setDefaultMissionOptions()')                                  # all twelve
        out.append('{')
        out.append('   $server::TeamPlay = True;')
        out.append('}')
        out.append('')
        if 'preload' in spec:
            out.append('function onMissionPreLoad()')                                      # cin_HA.cs and ten more
            out.append('{')
            i = 0
            while i < len(spec['preload']):
                out.append('   preLoadFile("' + spec['preload'][i] + '");')
                i += 1
            out.append('}')
            out.append('')
        out.append('// The game calls this when you drop in, and again each time you close the map view: it must start only once')
        out.append('function onCinematicStart()')
    else:
        out.append('function ' + name + '_play()')
    out.append('{')
    out.append('   if( ' + begun + ' == true )')                                           # Hetch's MartianNight.cs has such a guard
    out.append('      return;')
    out.append('   ' + begun + ' = true;')
    out.append('')
    if own:
        if wide:
            out.append('   setWidescreen(true);')
        if 'stars' in spec:
            out.append('   setStarsVisibility(' + tf_lower(spec['stars']) + ');')          # cin_HB.cs, cin_CD.cs
    if get(spec, 'music', '') != '':
        out.append('   say( 0, 1, ' + cin_quoted(spec['music']) + ' );')                   # all twelve
    i = 0
    while i < len(groups):
        g = groups[i]
        lead = g[1] if g[1] != '' else g[0]
        if g[2] != '':
            out.append('   newFormation( ' + name + '_form' + str(i + 1) + ', ' + g[2] + ' );')      # cin_HA.cs
        if g[1] != '':
            out.append('   order( ' + cin_quoted(g[1]) + ', MakeLeader, true );')
        out.append('   order( ' + cin_quoted(lead) + ', Speed, ' + CIN_SPEED_WORD[g[3]] + ' );')
        if g[2] != '':
            out.append('   order( ' + cin_quoted(g[0]) + ', Formation, ' + name + '_form' + str(i + 1) + ' );')
        if g[4] != '' and g[5] == 0:
            out.append('   ' + cin_do_text([0, 0, 'guard', lead, g[4]]))
        i += 1
    if out[len(out) - 1] != '':
        out.append('')
    if not own:
        # stock CA4.cs, its function cinematic(), with its times
        cin_line(out, 50, cin_fade('out', 50, CIN_COLOUR_TEXT['black']))
        if wide:
            cin_line(out, 100, 'setWidescreen(true);')
    out.append('   // shot 1')
    cin_line(out, first, cin_camera_text(plan[0]))
    if not own:
        cin_line(out, first + 5, 'cameraLockFocus(true);')
    cin_shot_lines(spec, plan, groups, 0, first, fade, then, out)
    if then != 'black':
        out.append('')
        out.append('   // the way back. It does not wait for the camera: it comes even if the player has left the scene by the map view')
        cin_line(out, over - fade, name + '_end();')
    out.append('}')
    i = 0
    while i < len(plan):
        p = plan[i]
        if i > 0:
            out.append('')
            out.append('// shot ' + str(i + 1) + ', from ' + cin_sec(starts[i]) + ' to ' + cin_sec(starts[i] + p['seconds']) + ' seconds')
            body = []
            if p['camera'] == 'path':
                out.append('function ' + p['name'] + '::camera::waypoint1( %this )')
            else:
                out.append('function ' + name + '_shot' + str(i + 1) + '()')
                cin_line(body, 0, cin_camera_text(p))
            out.append('{')
            cin_shot_lines(spec, plan, groups, i, 0, fade, then, body)
            j = 0
            while j < len(body):
                out.append(body[j])
                j += 1
            if len(body) == 0:
                out.append('   // nothing of the scene hangs on this moment')
            out.append('}')
        n = 2
        while n <= CIN_WAYPOINT_MAX:
            body = []
            cin_events(p, n, 0, body)
            if len(body) > 0:
                out.append('')
                out.append('// shot ' + str(i + 1) + ': the camera is at point ' + str(n))
                out.append('function ' + p['name'] + '::camera::waypoint' + str(n) + '( %this )')
                out.append('{')
                j = 0
                while j < len(body):
                    out.append(body[j])
                    j += 1
                out.append('}')
            n += 1
        i += 1
    if then != 'black':
        out.append('')
        if then == 'back':
            out.append('// gives the view back')
        else:
            out.append('// ends the mission')
        out.append('function ' + name + '_end()')                                          # stock CA4.cs, path1::camera::waypoint4()
        out.append('{')
        cin_line(out, 0, cin_fade('out', fade, plan[len(plan) - 1]['colour']))
        if not own:
            cin_line(out, fade, 'cameraLockFocus(false);')
        if then == 'back':
            cin_line(out, fade + 25, 'setPlayerCamera();')
            if wide:
                cin_line(out, fade + 35, 'setWidescreen(False);')
            cin_line(out, fade + 50, cin_fade('in', 100, plan[len(plan) - 1]['colour']))
        else:
            if wide:
                cin_line(out, fade + 35, 'setWidescreen(False);')
            # HA2.cs, win(). With no text the game says by the objectives whether the mission is won; a text would change the words only
            cin_line(out, fade + 50, 'forceToDebrief();')
        out.append('}')
    i = 0
    while i < len(plan):
        if plan[i]['code'] != '':
            out.append('')
            out.append('// the author\'s own lines for shot ' + str(i + 1) + '')
            out.append('function ' + name + '_own' + str(i + 1) + '()')
            out.append('{')
            line = ''
            j = 0
            while j <= len(plan[i]['code']):
                if j == len(plan[i]['code']) or plan[i]['code'][j] == '\n':
                    if line == '':
                        out.append('')
                    else:
                        out.append('   ' + line)
                    line = ''
                else:
                    line += plan[i]['code'][j]
                j += 1
            out.append('}')
        i += 1


KINDS.append(CIN_KIND)
KIND_KEYS[CIN_KIND] = CIN_KEYS
KIND_CHECK[CIN_KIND] = check_cinematic
KIND_BUILD[CIN_KIND] = build_cinematic
KIND_LIBRARIES[CIN_KIND] = []
# ==== kind cinematic: end ====


def build(spec, facts):
    """The script's text for the spec, or GenError with the refusals. Pure: no file, no OS."""
    res = check(spec, facts)
    if len(res['errors']) > 0:
        raise GenError(res['errors'])
    if spec['kind'] == 'campaign_folder':
        raise GenError(['kind: campaign_folder makes several files: use build_files()'])
    out = []
    head(spec, out)
    KIND_BUILD[spec['kind']](spec, facts, out)
    eol = '\r\n' if get(spec, 'line_end', 'lf') == 'crlf' else '\n'
    return eol.join(out) + eol      # exactly one line end after the last line


# ---- the project file: one JSON file for a whole campaign or one multiplayer map ("ss-project 1") ----
# From it come the scripts (here) and the .mis files (another tool: mission_to_spec.py with mis_tool.py). check_project() finds what a
# script's spec alone cannot show: whether the names in the scripts are those of the map. Places count from 0, as in the JSON:
# missions[0] is the first mission. The format is this collection's own; the game never reads the file.
PROJECT_FORMAT = 'ss-project 1'
PROJECT_TYPES = ['campaign', 'map']
PROJECT_WORLDS = ['Desert', 'Europa', 'Ice', 'Mars', 'Mercury', 'Moon', 'Pluto', 'Temperate', 'Titan', 'Venus']
PROJECT_TEAMS = ['none', 'yellow', 'blue', 'red', 'purple']          # the order of the drop point groups: DropPointGroup, ...1 to ...4
# the nav texts of the game, by the end of their tag (stock Mission.Strings.cs, IDNAV_ALPHA and the 36 after it)
PROJECT_LABELS = ['alpha', 'bravo', 'charlie', 'delta', 'echo', 'foxtrot', 'golf', 'hotel', 'india', 'juliet', 'kilo', 'one', 'two', 'three',
                  'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'caanon', 'north', 'omega', 'heal', 'reload', 'yellow', 'blue', 'red',
                  'purple', 'transport', 'king', 'heretics', 'zenall', 'convoy', 'redgoal', 'bluegoal']
# each key with the type of its value: s text, n number, b true or false, o object, l list, p list of places [x, y]
PROJECT_KEYS = [['author', 's'], ['campaign', 'o'], ['events', 'l'], ['exe', 's'], ['folder', 's'], ['format', 's'], ['line_end', 's'],
                ['missions', 'l'], ['news', 'l'], ['type', 's']]
PROJECT_MISSION_KEYS = [['groups', 'l'], ['name', 's'], ['objects', 'l'], ['own_code', 'b'], ['own_mis', 'b'], ['planet', 's'],
                        ['script', 'o'], ['terrain', 'o']]
PROJECT_TERRAIN_KEYS = [['map', 's'], ['own', 's'], ['world', 's']]
PROJECT_GROUP_KEYS = [['class', 's'], ['id', 's'], ['name', 's'], ['patrol', 's']]
PROJECT_OBJECT_KEYS = [['above', 'n'], ['group', 's'], ['heading', 'n'], ['hidden', 'b'], ['id', 's'], ['indestructible', 'b'], ['kind', 's'],
                       ['label', 's'], ['name', 's'], ['pilot', 'n'], ['points', 'p'], ['team', 's'], ['vehicle', 'n'], ['x', 'n'], ['y', 'n']]
PROJECT_TYPE_WORDS = {'s': 'a text', 'n': 'a number', 'b': 'true or false', 'o': 'an object', 'l': 'a list', 'p': 'a list of places [x, y]'}
# [kind, its name in a sentence, in a campaign, on a map, the keys it needs, the keys it can have] besides id and kind
PROJECT_OBJECTS = [
    ['drop', 'a drop point', True, True, ['x', 'y'], ['heading', 'name', 'team']],
    ['turret', 'a turret', True, True, ['x', 'y', 'team'], ['indestructible', 'name']],
    ['vehicle', 'a vehicle', True, False, ['x', 'y', 'vehicle', 'team'], ['above', 'group', 'heading', 'name', 'pilot']],
    ['path', 'a path', True, False, ['points'], ['above', 'name']],
    ['nav', 'a nav marker', True, False, ['x', 'y', 'label'], ['hidden', 'name']],
    ['flag', 'a flag', False, True, ['x', 'y', 'team'], []],
    ['heal', 'a heal pad', False, True, ['x', 'y', 'team'], []],
    ['ammo', 'an ammo pad', False, True, ['x', 'y', 'team'], []],
    ['zen', 'a zen pad', False, True, ['x', 'y', 'team'], []]]
# the groups the .mis builder makes itself, in lower case, and those of the ground and the sky
PROJECT_RESERVED = ['volumes', 'world', 'environment', 'turrets', 'triggers', 'powergenerators', 'bluebase', 'purplebase', 'droppointgroup']
PROJECT_WORLD_GROUPS = ['missiongroup/volumes', 'missiongroup/world', 'missiongroup/environment']
# keys of a script that stand elsewhere in the project, or follow from it
PROJECT_DERIVED = [['author', 'stands at the top of the project'], ['exe', 'stands at the top of the project'],
                   ['line_end', 'stands at the top of the project'], ['name', 'stands beside "script", in the mission'],
                   ['mission_name', 'is the name of the mission, beside "script"'], ['planet', 'stands beside "script", in the mission'],
                   ['next_mission', 'follows from the order of the missions'], ['own_code', 'stands beside "script", in the mission'],
                   ['mis_made', 'follows from own_mis'], ['patrols', 'follows from the key patrol of the groups']]
PROJECT_MAP_ONLY = ['orders', 'triggers']      # keys of map_script that no other kind of script has
# the key that holds the mission's file name in the other kinds a map's script can be ('' : its script is not told its file name)
PROJECT_MAP_KINDS = {'cinematic': 'name', 'cnh_map': 'mission_name', 'hunter_map': 'mission_name', 'map_script': 'mission_name',
                     'mercs_sandd_map': 'map_name', 'mode_on_stock_map': 'mission_name', 'nasherc_map': 'file_name', 'overrun_convoy_map': '',
                     'overrun_map': '', 'paintball_map': 'mission_name', 'swarm_map': ''}
PROJECT_FAR = 12288                # metres: the ground of all 75 stock missions spans -12288 to 12288
PROJECT_MAP_NAME_MAX = 40
PROJECT_FLYER_LOW = 3              # metres: the lowest of 30 stock flyers measured stands 2.2 m over the ground
PROJECT_STAND_IN = 'MissionGroup/unknown'          # in the place of a path that is refused already
PROJECT_LIST = 'ss-built.txt'


def is_number(v):
    """A JSON number that is not endless (JavaScript: typeof v === 'number' && isFinite(v))."""
    return not is_bool(v) and isinstance(v, (int, float)) and v == v and v - v == 0


def project_fits(v, t):
    if t == 's':
        return is_str(v)
    if t == 'n':
        return is_number(v)
    if t == 'b':
        return is_bool(v)
    if t == 'o':
        return is_obj(v)
    if not is_list(v):
        return False
    i = 0
    while t == 'p' and i < len(v):
        if not is_list(v[i]) or len(v[i]) != 2 or not is_number(v[i][0]) or not is_number(v[i][1]):
            return False
        i += 1
    return True


def project_open_keys(c, o, keys, at):
    """A key that is not listed, or a value of the wrong type: the file may come from a newer tool, or it is damaged."""
    have = sorted_keys(o)
    i = 0
    while i < len(have):
        t = None
        j = 0
        while j < len(keys):
            if keys[j][0] == have[i]:
                t = keys[j][1]
            j += 1
        if t is None:
            c.err(at + (have[i] if plain(have[i]) else '(a key)'), 'is not a key of this format: it is misspelt, or the file comes from a newer tool')
        elif not project_fits(o[have[i]], t):
            c.err(at + have[i], 'must be ' + PROJECT_TYPE_WORDS[t])
        i += 1


def project_open_word(c, o, key, words, at):
    if key in o and is_str(o[key]) and not contains(words, o[key]):
        c.err(at + key, 'is none of the words of this format: ' + ', '.join(words))


def project_open_list(c, o, key, keys, at):
    """The items of a list of objects, each with its keys. Returns those that are objects, with their places."""
    out = []
    lst = get(o, key, [])
    i = 0
    while is_list(lst) and i < len(lst):
        here = at + key + '[' + str(i) + ']'
        if not is_obj(lst[i]):
            c.err(here, 'must be an object')
        else:
            project_open_keys(c, lst[i], keys, here + '.')
            out.append([lst[i], here + '.'])
        i += 1
    return out


def project_open(p):
    """What stops the opening of a project file, as a list of messages: another format, an unknown key or word, a value of the wrong
    type. A project that is not finished opens."""
    c = Checker()
    if not is_obj(p):
        c.err('project', 'must be a JSON object')
        return c.errors
    if get(p, 'format', None) != PROJECT_FORMAT:
        c.err('format', 'must be "' + PROJECT_FORMAT + '": the file is no project file, or it comes from a newer tool')
        return c.errors
    project_open_keys(c, p, PROJECT_KEYS, '')
    if not ('type' in p):
        c.err('type', 'is required: ' + ' or '.join(PROJECT_TYPES))
    project_open_word(c, p, 'type', PROJECT_TYPES, '')
    words = []
    i = 0
    while i < len(PROJECT_OBJECTS):
        words.append(PROJECT_OBJECTS[i][0])
        i += 1
    missions = project_open_list(c, p, 'missions', PROJECT_MISSION_KEYS, '')
    i = 0
    while i < len(missions):
        m = missions[i][0]
        at = missions[i][1]
        if is_obj(get(m, 'terrain', None)):
            project_open_keys(c, m['terrain'], PROJECT_TERRAIN_KEYS, at + 'terrain.')
            project_open_word(c, m['terrain'], 'world', PROJECT_WORLDS, at + 'terrain.')
        project_open_list(c, m, 'groups', PROJECT_GROUP_KEYS, at)
        objects = project_open_list(c, m, 'objects', PROJECT_OBJECT_KEYS, at)
        j = 0
        while j < len(objects):
            project_open_word(c, objects[j][0], 'kind', words, objects[j][1])
            project_open_word(c, objects[j][0], 'team', PROJECT_TEAMS, objects[j][1])
            project_open_word(c, objects[j][0], 'label', PROJECT_LABELS, objects[j][1])
            j += 1
        i += 1
    return c.errors


def project_name(o):
    """The name of an object: its own, or its id."""
    return get(o, 'name', get(o, 'id', ''))


def project_find(m, v):
    """What an "@id" means in a mission: ['group', it] or [its kind, it], or None."""
    lists = [get(m, 'groups', []), get(m, 'objects', [])]
    k = 0
    while k < 2:
        i = 0
        while i < len(lists[k]):
            if 'id' in lists[k][i] and v == '@' + lists[k][i]['id']:
                return ['group' if k == 0 else get(lists[k][i], 'kind', ''), lists[k][i]]
            i += 1
        k += 1
    return None


def project_group_path(g):
    return 'MissionGroup/' + get(g, 'name', '')


def project_object_path(p, m, o):
    """The path of an object in the .mis, or '' when it has no name of its own there (a flag, a pad)."""
    kind = get(o, 'kind', '')
    if kind == 'turret':
        return 'MissionGroup/Turrets/' + project_name(o)
    if kind == 'drop' and p['type'] == 'map':
        i = 0
        while PROJECT_TEAMS[i] != get(o, 'team', 'none'):
            i += 1
        return 'MissionGroup/DropPointGroup' + ('' if i == 0 else str(i)) + '/' + project_name(o)
    if kind == 'vehicle' and 'group' in o:
        f = project_find(m, o['group'])
        if f is not None and f[0] == 'group':
            return project_group_path(f[1]) + '/' + project_name(o)
    if kind == 'drop' or kind == 'vehicle' or kind == 'nav' or kind == 'path':
        return 'MissionGroup/' + project_name(o)
    return ''


def project_paths(p, m):
    """Every path of the .mis that the project makes, but for the ground, the sky and what the builder names itself; lower case."""
    out = []
    lst = get(m, 'groups', [])
    i = 0
    while i < len(lst):
        out.append(lower_ascii(project_group_path(lst[i])))
        i += 1
    lst = get(m, 'objects', [])
    i = 0
    while i < len(lst):
        v = lower_ascii(project_object_path(p, m, lst[i]))
        if v != '':
            out.append(v)
        j = 0
        while get(lst[i], 'kind', '') == 'path' and j < len(get(lst[i], 'points', [])):
            out.append(v + '/marker' + str(j + 1))
            j += 1
        i += 1
    return out


def project_has_path(p, m, v):
    """True when the .mis of this mission will have the path v."""
    low = respawn_same_path(v)
    if contains(project_paths(p, m), low):
        return True
    i = 0
    while i < len(PROJECT_WORLD_GROUPS):
        if low == PROJECT_WORLD_GROUPS[i] or low.find(PROJECT_WORLD_GROUPS[i] + '/') == 0:
            return True
        i += 1
    return False


def project_destroys(m, g):
    """The group is one that an objective destroys."""
    s = get(m, 'script', {})
    lst = get(s, 'objectives', [])
    i = 0
    while is_list(lst) and i < len(lst):
        if is_obj(lst[i]) and 'id' in g and get(lst[i], 'destroy', None) == '@' + g['id']:
            return True
        i += 1
    return False


def project_class(m, g):
    """The Script Class of the vehicles of a group: its own; its name, when an objective destroys it; else ''."""
    if 'class' in g:
        return g['class']
    return get(g, 'name', '') if project_destroys(m, g) else ''


def project_planet(m, facts):
    """The planet of a mission's ground in small letters, or None."""
    t = get(m, 'terrain', {})
    if 'map' in t:
        g = project_ground(facts, t['map'])
        return None if g is None else facts['grounds'][g]['planet']
    if 'world' in t:
        return lower_ascii(t['world'])
    return None


def project_ground(facts, name):
    """The stock mission of that name as its file writes it, or None."""
    names = sorted_keys(facts['grounds'])
    i = 0
    while i < len(names):
        if lower_ascii(names[i]) == lower_ascii(name):
            return names[i]
        i += 1
    return None


def project_teams(m):
    """The colours that have a drop point, in the order of the stock map scripts."""
    out = []
    objects = get(m, 'objects', [])
    i = 0
    while i < len(TEAMS):
        j = 0
        while j < len(objects):
            if get(objects[j], 'kind', '') == 'drop' and get(objects[j], 'team', 'none') == TEAMS[i] and not contains(out, TEAMS[i]):
                out.append(TEAMS[i])
            j += 1
        i += 1
    return out


def project_place_of(p, m, v):
    """The path a script's value stands for: "@id" is that object's, a typed path is itself. A value that is refused gives a stand-in."""
    if is_str(v) and v.find('@') == 0:
        f = project_find(m, v)
        if f is not None:
            return project_group_path(f[1]) if f[0] == 'group' else project_object_path(p, m, f[1])
        return PROJECT_STAND_IN
    if is_str(v) and not get(m, 'own_mis', False) and not project_has_path(p, m, v):
        return PROJECT_STAND_IN
    return v


def project_put_place(p, m, o, key):
    """A copy of the object o with the path in the place of its key's "@id"."""
    if not is_obj(o) or not (key in o):
        return o
    out = {}
    for k in o:
        out[k] = o[k]
    out[key] = project_place_of(p, m, o[key])
    return out


def project_script(m, all_keys):
    """The keys of a mission's script that are its own. all_keys: false leaves out those of PROJECT_MAP_ONLY, which are refused before."""
    s = get(m, 'script', {})
    out = {}
    keys = sorted_keys(s)
    i = 0
    while i < len(keys):
        derived = not all_keys and contains(PROJECT_MAP_ONLY, keys[i])
        j = 0
        while j < len(PROJECT_DERIVED):
            if PROJECT_DERIVED[j][0] == keys[i]:
                derived = True
            j += 1
        if not derived:
            out[keys[i]] = s[keys[i]]
        i += 1
    return out


def project_campaign_mission(p, m, facts):
    """The item of campaign_folder's list for one mission of the project."""
    out = {}
    s = project_script(m, True)
    for k in s:
        if k != 'kind':                            # refused with a reason of its own
            out[k] = s[k]
    if 'name' in m:
        out['name'] = m['name']
    if 'planet' in m:
        out['planet'] = m['planet']
    elif project_planet(m, facts) is not None:
        out['planet'] = project_planet(m, facts)
    out['own_code'] = get(m, 'own_code', False)
    if not get(m, 'own_mis', False):
        out['mis_made'] = True
    if is_list(get(out, 'objectives', None)):
        lst = []
        i = 0
        while i < len(out['objectives']):
            o = out['objectives'][i]
            if is_obj(o) and 'destroy' in o:
                new = {}
                for k in o:
                    if k != 'destroy':
                        new[k] = o[k]
                f = project_find(m, o['destroy'])
                if f is not None and f[0] == 'group' and mission_class_fault(project_class(m, f[1])) is None:
                    new['destroy'] = {'class': project_class(m, f[1]), 'group': project_group_path(f[1])}
                o = new
            lst.append(o)
            i += 1
        out['objectives'] = lst
    if 'border' in out:
        out['border'] = project_put_place(p, m, out['border'], 'center')
    if is_list(get(out, 'drop_points', None)):
        lst = []
        i = 0
        while i < len(out['drop_points']):
            lst.append(project_put_place(p, m, out['drop_points'][i], 'name'))
            i += 1
        out['drop_points'] = lst
    out = project_put_place(p, m, out, 'first_nav')
    patrols = []
    groups = get(m, 'groups', [])
    i = 0
    while i < len(groups):
        if 'patrol' in groups[i]:
            f = project_find(m, groups[i]['patrol'])
            if f is not None and f[0] == 'path':
                patrols.append({'group': project_group_path(groups[i]), 'path': project_object_path(p, m, f[1])})
        i += 1
    if len(patrols) > 0:
        out['patrols'] = patrols
    return out


def project_spec(p, facts):
    """The spec for check(), build() or build_files() that a project means: campaign_folder, or for a map map_script (with own_mis the
    kind its script names). p must have passed project_open()."""
    common = ['author', 'exe', 'line_end']
    if p['type'] == 'campaign':
        out = {'kind': 'campaign_folder'}
        common += ['campaign', 'events', 'folder', 'news']
        if 'missions' in p:
            out['missions'] = []
            i = 0
            while i < len(p['missions']):
                out['missions'].append(project_campaign_mission(p, p['missions'][i], facts))
                i += 1
    else:
        m = p['missions'][0]
        out = project_script(m, get(get(m, 'script', {}), 'kind', 'map_script') == 'map_script')
        if not ('kind' in out):
            out['kind'] = 'map_script'
        if out['kind'] == 'map_script':
            if 'name' in m:
                out['mission_name'] = m['name']
            gt = get(out, 'game_type', None)
            if not ('teams' in out) and (gt == 'tdm' or gt == 'ctf') and not get(m, 'own_mis', False):
                out['teams'] = project_teams(m)
        else:
            # what the other kinds call the name stands in the script itself
            keys = ['mission_name', 'name']
            i = 0
            while i < len(keys):
                if keys[i] in get(m, 'script', {}):
                    out[keys[i]] = m['script'][keys[i]]
                i += 1
    i = 0
    while i < len(common):
        if common[i] in p:
            out[common[i]] = p[common[i]]
        i += 1
    return out


def project_shift(s):
    """missions[1] of campaign_folder's messages is missions[0] of the project, and its keys but name and planet stand in "script"."""
    out = ''
    i = 0
    while i < len(s):
        if s.find('missions[', i) == i:
            j = i + 9
            while j < len(s) and '0' <= s[j] <= '9':
                j += 1
            if j == i + 9 or s[j:j + 1] != ']':    # no place: somebody's own text
                out += 'missions['
                i += 9
                continue
            out += 'missions[' + str(int(s[i + 9:j]) - 1) + ']'
            i = j + 1
            if i < len(s) and s[i] == '.' and s.find('.name', i) != i and s.find('.planet', i) != i:
                out += '.script'
        else:
            out += s[i]
            i += 1
    return out


def project_told_item(place, text):
    """': item 2 is not ...' and '... first in item 2: ...' count from 1: that item becomes the place, counted from 0. Returns [place, text]."""
    leads = [': item ', ', first in item ', ', first wrong in item ']
    k = 0
    while k < len(leads):
        i = text.find(leads[k])
        j = i + len(leads[k])
        n = j
        while i >= 0 and n < len(text) and '0' <= text[n] <= '9':
            n += 1
        if i >= 0 and n > j and (k > 0 or i == 0):
            here = place + '[' + str(int(text[j:n]) - 1) + ']'
            if k > 0:
                return [here, text[0:i] + text[n:]]
            rest = text[n:]
            if rest.find(', "') == 0:              # item 2, "x", is not ...
                rest = rest[1:].replace('", is ', '" is ', 1)
            return [here, ':' + rest]
        k += 1
    return [place, text]


def project_told(p, message):
    """A message of the script's own check, with its place as it is in the project: "missions[1].objectives item 2.short" is
    missions[0].script.objectives[1].short."""
    n = message.find(': ')
    place = message[0:n]
    text = message[n:]
    if p['type'] == 'campaign':
        place = project_shift(place)
        text = project_shift(text)
    elif place == 'mission_name' and not ('kind' in get(p['missions'][0], 'script', {})):
        place = 'missions[0].name'
    elif place != 'author' and place != 'exe' and place != 'line_end':
        place = 'missions[0].script.' + place
    out = ''
    i = 0
    while i < len(place):
        if place.find(' item ', i) == i:
            i += 6
            j = i
            while j < len(place) and '0' <= place[j] <= '9':
                j += 1
            out += '[' + str(int(place[i:j]) - 1) + ']'
            i = j
        else:
            out += place[i]
            i += 1
    if out.find('.destroy.') >= 0:                 # its class and its group are one word in the project
        out = out[0:out.find('.destroy.') + 8]
    told = project_told_item(out, text)
    return told[0] + told[1]


def project_take(c, sub, p, planets):
    """The messages of the script's own check. planets: the missions whose ground is refused, so nothing about their planet counts."""
    pairs = [[sub['errors'], c.errors], [sub['warnings'], c.warnings]]
    k = 0
    while k < 2:
        i = 0
        while i < len(pairs[k][0]):
            m = project_told(p, pairs[k][0][i])
            place = m[0:m.find(': ')]
            twice = False
            if ends_with_ci(place, '.destroy'):    # one group destroyed twice has one class too: told once
                j = 0
                while j < len(pairs[k][1]):
                    if pairs[k][1][j].find(place + ': ') == 0:
                        twice = True
                    j += 1
            # patrols is made from the groups: what is wrong in it is a name or an id that was refused there
            if not twice and not contains(planets, place) and place.find('.script.patrols[') < 0:
                pairs[k][1].append(m)
            i += 1
        k += 1


def project_id_fault(v):
    return len(v) < 1 or len(v) > CAMPAIGN_NAME_MAX or not name_chars_ok(v, '')


def project_ref(c, m, v, at, sorts, words):
    """An "@id" that must be one of sorts. words: those in a sentence. Returns what it means, or None when refused."""
    if not is_str(v) or v.find('@') != 0:
        c.err(at, 'must be "@" and the id of ' + words)
        return None
    f = project_find(m, v)
    if f is None:
        c.err(at, ('"' + v + '": nothing in this mission has this id' if plain(v) else 'nothing in this mission has this id') + '. It must be "@" and the id of ' + words)
        return None
    if not contains(sorts, f[0]):
        c.err(at, '"' + v + '" is not ' + words)
        return None
    return f


def project_check_ground(c, p, m, at, facts):
    """Returns True when the mission's planet is known."""
    if not ('terrain' in m):
        c.err(at + 'terrain', 'is required: {"map": a mission of the game} for its ground, or {"own": your .ted.vol, "world": its planet}')
        return False
    t = m['terrain']
    if 'map' in t:
        if 'own' in t or 'world' in t:
            c.err(at + 'terrain', 'must have "map" alone, or "own" and "world"')
            return False
        if project_ground(facts, t['map']) is None:
            c.err(at + 'terrain.map', 'must be one of the 24 multiplayer maps or the 35 campaign missions of the game, such as DM_Avalanche or HA0')
            return False
        return True
    if not ('own' in t) or not ('world' in t):
        c.err(at + 'terrain', 'must have "map", or "own" and "world"')
        return False
    v = t['own']
    if (campaign_blank(v) or not plain(v) or has_quote_or_backslash(v) or v.find('/') >= 0 or no_file_name(v) or ends_with_ci(v, '.vol')):
        c.err(at + 'terrain.own', 'must be the name of your terrain file without .ted.vol and without a folder: MyLand for MyLand.ted.vol')
    return True


def project_check_name(c, o, at, key, required):
    """A name in the .mis. Returns False when it is refused."""
    if not (key in o):
        if required:
            c.err(at + key, 'is required')
            return False
        return True
    if project_id_fault(o[key]):
        c.err(at + key, 'must be letters, digits and _ only, 1 to ' + str(CAMPAIGN_NAME_MAX) + ' characters')
        return False
    return True


def project_check_reserved(c, name, at):
    low = lower_ascii(name)
    if contains(PROJECT_RESERVED, low) or (len(low) == 15 and low.find('droppointgroup') == 0 and '0' <= low[14] <= '9'):
        c.err(at, '"' + name + '" is a name that the .mis has already, for a group of its own. Take another one')


def project_check_id(c, o, at, ids):
    if project_check_name(c, o, at, 'id', True):
        if contains(ids, o['id']):
            c.err(at + 'id', '"' + o['id'] + '" is the id of something else in this mission')
        ids.append(o['id'])


def project_check_path_once(c, path, at, paths):
    if path == '':
        return
    if contains(paths, lower_ascii(path)):
        c.err(at, 'two things would be ' + path + ' in the .mis: a script reaches only the first. Give one of them another name')
    paths.append(lower_ascii(path))


def project_check_groups(c, p, m, at, facts, ids, paths):
    groups = get(m, 'groups', [])
    if p['type'] == 'map' and 'groups' in m:
        c.err(at + 'groups', 'is for a campaign: a map holds no groups of vehicles')
        return
    i = 0
    while i < len(groups):
        g = groups[i]
        here = at + 'groups[' + str(i) + '].'
        project_check_id(c, g, here, ids)
        if project_check_name(c, g, here, 'name', True):
            project_check_reserved(c, g['name'], here + 'name')
            project_check_path_once(c, project_group_path(g), here + 'name', paths)
            if not ('class' in g) and project_destroys(m, g) and mission_class_fault(g['name']) is not None:
                c.err(here + 'class', 'is required here: an objective destroys this group, and its name cannot be the Script Class, since the '
                      'game cannot read a function name that starts so')
        if 'class' in g:
            f = mission_class_fault(g['class'])
            if f is not None:
                c.err(here + 'class', f)
        if 'patrol' in g:
            f = project_ref(c, m, g['patrol'], here + 'patrol', ['path'], 'a path')
            if f is not None and not ('above' in f[1]) and project_count(m, 'vehicle', g, facts['flyers']) > 0:
                c.warn(here + 'patrol', 'a flyer is in this group, and the path has no "above": it is sent along the ground')
        i += 1


def project_count(m, kind, group, vehicles):
    """How many objects of a kind. group: only the vehicles of this group; vehicles: only those with one of these ids (None: any)."""
    n = 0
    objects = get(m, 'objects', [])
    i = 0
    while i < len(objects):
        o = objects[i]
        if (get(o, 'kind', '') == kind and (group is None or ('id' in group and get(o, 'group', '') == '@' + group['id'])) and
                (vehicles is None or contains(vehicles, get(o, 'vehicle', None)))):
            n += 1
        i += 1
    return n


def project_check_spot(c, x, y, at):
    if x > PROJECT_FAR or x < -PROJECT_FAR or y > PROJECT_FAR or y < -PROJECT_FAR:
        c.err(at, 'lies outside the ground, which ends ' + str(PROJECT_FAR) + ' m from the middle')


def project_check_object(c, p, m, o, here, facts):
    """One object, but for its id. Returns False when its path cannot be told."""
    row = None
    i = 0
    while i < len(PROJECT_OBJECTS):
        if PROJECT_OBJECTS[i][0] == get(o, 'kind', None):
            row = PROJECT_OBJECTS[i]
        i += 1
    if row is None:
        c.err(here + 'kind', 'is required')
        return False
    kind = row[0]
    campaign = p['type'] == 'campaign'
    if not row[2 if campaign else 3]:
        c.err(here + 'kind', row[1] + (' belongs on a multiplayer map only' if campaign else ' belongs in a campaign only'))
        return False
    named = project_check_name(c, o, here, 'name', False)
    have = sorted_keys(o)
    i = 0
    while i < len(have):
        k = have[i]
        if k == 'name' and not contains(row[5], k):
            c.err(here + k, 'must not be given: ' + row[1] + ' gets the name that the scripts of the game look for')
        elif k != 'id' and k != 'kind' and not contains(row[4], k) and not contains(row[5], k):
            c.err(here + k, 'does not belong to ' + row[1])
        elif k == 'team' and kind == 'drop' and campaign:
            c.err(here + k, 'is for the drop points of a map: in a campaign the player\'s team stands under "campaign"')
        i += 1
    i = 0
    while i < len(row[4]):
        if not (row[4][i] in o):
            c.err(here + row[4][i], 'is required for ' + row[1])
        i += 1
    if 'x' in o and 'y' in o:
        project_check_spot(c, o['x'], o['y'], here + 'x')
    if kind == 'path' and 'points' in o:
        if len(o['points']) < 1:
            c.err(here + 'points', 'must have at least one place')
        i = 0
        while i < len(o['points']):
            project_check_spot(c, o['points'][i][0], o['points'][i][1], here + 'points[' + str(i) + ']')
            i += 1
    if (kind == 'vehicle' or kind == 'path') and 'above' in o and o['above'] < 0:
        c.err(here + 'above', 'must not be below 0: it would stand in the ground')
    if kind == 'vehicle':
        if 'vehicle' in o and not contains(facts['data']['vehicle'], o['vehicle']):
            c.err(here + 'vehicle', 'is not the number of a vehicle of the game')
        elif 'vehicle' in o and contains(facts['flyers'], o['vehicle']):
            if not ('above' in o):
                c.err(here + 'above', 'is required for a flyer: how many metres over the ground it starts')
            elif 0 <= o['above'] < PROJECT_FLYER_LOW:
                c.warn(here + 'above', 'is less than ' + str(PROJECT_FLYER_LOW) + ' m: this flyer stands in the ground, or as good as')
        if 'pilot' in o and not (o['pilot'] == 0 or (is_whole(o['pilot']) and 16 <= o['pilot'] <= 24)):
            c.err(here + 'pilot', 'must be 0, or 16 to 24: Dynamix\'s own pilots, which every game has')
        if 'group' in o:
            project_ref(c, m, o['group'], here + 'group', ['group'], 'a group of this mission')
    if kind == 'flag':
        if 'team' in o and o['team'] != 'blue' and o['team'] != 'purple':
            c.err(here + 'team', 'must be blue or purple, the two teams of capture the flag')
        if get(get(m, 'script', {}), 'game_type', None) != 'ctf':
            c.err(here + 'kind', 'a flag belongs on a map with "game_type": "ctf" only')
    if (kind == 'heal' or kind == 'ammo' or kind == 'zen') and get(o, 'team', '') == 'none':
        c.err(here + 'team', 'must be a colour: a pad belongs to a team')
    return named and ('name' in o or ('id' in o and not project_id_fault(o['id'])))


def project_check_objects(c, p, m, at, facts, ids, paths):
    objects = get(m, 'objects', [])
    flags = []
    i = 0
    while i < len(objects):
        o = objects[i]
        here = at + 'objects[' + str(i) + '].'
        project_check_id(c, o, here, ids)
        if project_check_object(c, p, m, o, here, facts):
            if p['type'] == 'campaign' and o['kind'] != 'turret' and not ('group' in o):
                project_check_reserved(c, project_name(o), here + ('name' if 'name' in o else 'id'))
            project_check_path_once(c, project_object_path(p, m, o), here + ('name' if 'name' in o else 'id'), paths)
        if get(o, 'kind', '') == 'flag' and 'team' in o:
            if contains(flags, o['team']):
                c.err(here + 'team', 'has a flag already: one for each team')
            flags.append(o['team'])
        i += 1


def project_check_typed(c, p, m, at, v, known):
    """A path typed into a script. known: the paths of the .mis the author brings, in lower case, or None when nobody looked."""
    if not is_str(v) or v == '':
        return
    if v.find('@') == 0:
        if get(m, 'own_mis', False):
            c.err(at, 'must be the path in your .mis, such as MissionGroup/NavPoints/NavAlpha: with own_mis the project has no objects')
        return
    if get(m, 'own_mis', False):
        if known is not None and not contains(known, respawn_same_path(v)):
            c.err(at, 'your .mis has no object of this path' + (': ' + v if plain(v) else ''))
    elif not project_has_path(p, m, v):
        c.err(at, 'the .mis will not have this path' + (': ' + v if plain(v) else '') + '. Write "@" and the id of an object of this mission')


def project_check_values(c, v, at, known):
    """Every path in a script of another kind, for the .mis the author brings. known: as in project_check_typed()."""
    if is_str(v):
        if respawn_same_path(v).find('missiongroup/') == 0 and not contains(known, respawn_same_path(v)):
            c.err(at, 'your .mis has no object of this path' + (': ' + v if plain(v) else ''))
    elif is_list(v):
        i = 0
        while i < len(v):
            project_check_values(c, v[i], at + '[' + str(i) + ']', known)
            i += 1
    elif is_obj(v):
        keys = sorted_keys(v)
        i = 0
        while i < len(keys):
            if plain(keys[i]):
                project_check_values(c, v[keys[i]], at + '.' + keys[i], known)
            i += 1


def project_check_script_places(c, p, m, at, known):
    """The places of a script where an object is meant."""
    s = get(m, 'script', {})
    own = get(m, 'own_mis', False)
    if p['type'] == 'map':
        kind = get(s, 'kind', 'map_script')
        if own and known is not None and (kind == 'cnh_map' or kind == 'cinematic'):
            project_check_values(c, s, at + 'script', known)       # the two other kinds with paths in their spec
            return
        r = get(s, 'ai_respawns', None)
        if r is not None and not own:
            c.err(at + 'script.ai_respawns', 'names groups of vehicles, and the .mis will have none: a map made from a project holds drop points, '
                  'turrets, flags and pads only. Bring your own .mis (own_mis), or take this out')
        if not own:
            if kind == 'map_script' and 'orders' in s:
                c.err(at + 'script.orders', 'sends computer vehicles, and the .mis will have none: a map made from a project holds drop points, turrets, '
                      'flags and pads only. Bring your own .mis (own_mis), or take this out')
            if kind == 'map_script' and 'triggers' in s:
                c.err(at + 'script.triggers', 'needs a trigger of your own, and the .mis will have only those of its pads and flags. Bring your own '
                      '.mis (own_mis), or take this out')
            return
        lst = get(s, 'orders', None)
        i = 0
        while kind == 'map_script' and is_list(lst) and i < len(lst):
            if is_obj(lst[i]):
                project_check_typed(c, p, m, at + 'script.orders[' + str(i) + '].who', get(lst[i], 'who', None), known)
                project_check_typed(c, p, m, at + 'script.orders[' + str(i) + '].to', get(lst[i], 'to', None), known)
            i += 1
        lst = get(r, 'groups', None) if is_obj(r) else None
        i = 0
        while is_list(lst) and i < len(lst):
            keys = ['group', 'place', 'orders']
            j = 0
            v = get(lst[i], 'place', None) if is_obj(lst[i]) else None
            if is_str(v) and lower_ascii(v) == RESPAWN_REDROP:
                keys = ['group', 'orders']         # a word of respawnLib.cs, no path; its case is check_respawns()'s
            while is_obj(lst[i]) and j < len(keys):
                project_check_typed(c, p, m, at + 'script.ai_respawns.groups[' + str(i) + '].' + keys[j], get(lst[i], keys[j], None), known)
                j += 1
            i += 1
        return
    lst = get(s, 'objectives', None)
    i = 0
    while is_list(lst) and i < len(lst):
        here = at + 'script.objectives[' + str(i) + ']'
        if is_obj(lst[i]) and 'destroy' in lst[i]:
            if own:
                c.err(here + '.destroy', 'must not be given with own_mis: this tool does not know the groups of your .mis')
            else:
                f = project_ref(c, m, lst[i]['destroy'], here + '.destroy', ['group'], 'a group of this mission')
                if f is not None and project_count(m, 'vehicle', f[1], None) == 0:
                    c.err(here + '.destroy', 'no vehicle of this mission is in the group "' + get(f[1], 'name', '') + '": the objective could '
                          'never be completed')
        elif is_obj(lst[i]) and get(lst[i], 'primary', True) is True and not get(m, 'own_code', False):
            c.warn(here, 'nothing completes this primary objective, so the mission cannot be won: give it "destroy", or write code of your own '
                   'for it (own_code)')
        i += 1
    b = get(s, 'border', None)
    if is_obj(b) and 'center' in b:
        if not own and is_str(b['center']) and b['center'].find('@') == 0:
            project_ref(c, m, b['center'], at + 'script.border.center', ['drop', 'nav', 'turret', 'vehicle'], 'an object of this mission that has a '
                        'place: a nav marker is best')
        else:
            project_check_typed(c, p, m, at + 'script.border.center', b['center'], known)
    lst = get(s, 'drop_points', None)
    i = 0
    while is_list(lst) and i < len(lst):
        here = at + 'script.drop_points[' + str(i) + '].name'
        v = get(lst[i], 'name', None) if is_obj(lst[i]) else None
        if not own and is_str(v) and v.find('@') == 0:
            project_ref(c, m, v, here, ['drop'], 'a drop point of this mission')
        else:
            project_check_typed(c, p, m, here, v, known)
        i += 1
    if 'first_nav' in s:
        v = s['first_nav']
        if not own and is_str(v) and v.find('@') == 0:
            f = project_ref(c, m, v, at + 'script.first_nav', ['nav'], 'a nav marker of this mission')
            if f is not None and get(f[1], 'hidden', False):
                c.err(at + 'script.first_nav', 'is a marker with "hidden": true: the first one the player is shown the way to must be seen')
        else:
            project_check_typed(c, p, m, at + 'script.first_nav', v, known)


def project_check_script_keys(c, p, m, at):
    """The keys of a script that do not belong there."""
    if not ('script' in m):
        c.err(at + 'script', 'is required: what the script of this mission says')
        return
    s = m['script']
    kind = get(s, 'kind', 'map_script')
    keys = sorted_keys(s)
    i = 0
    while i < len(keys):
        k = keys[i]
        why = None
        j = 0
        while j < len(PROJECT_DERIVED):
            if PROJECT_DERIVED[j][0] == k:
                why = PROJECT_DERIVED[j][1]
            j += 1
        if p['type'] == 'map' and is_str(kind) and kind in PROJECT_MAP_KINDS and kind != 'map_script' and (k == 'mission_name' or k == 'name'):
            why = None                             # its own kind asks for it
        if why is not None:
            text = 'must not be given: it ' + why
            v = s[k]
            if k == 'next_mission' and is_str(v) and plain(v) and v != '':
                known = False
                j = 0
                while j < len(p['missions']):
                    if lower_ascii(get(p['missions'][j], 'name', '')) == lower_ascii(v):
                        known = True
                    j += 1
                if not known:
                    text += '. And no mission of the project is called "' + v + '"'
            c.err(at + 'script.' + k, text)
        elif p['type'] == 'map' and kind != 'map_script' and contains(PROJECT_MAP_ONLY, k):
            c.err(at + 'script.' + k, 'is a key of map_script only: in this kind of script the functions it needs belong to the library of the mode. '
                  'Take the key out, and write the lines into the finished script yourself')
        i += 1
    if 'kind' in s and p['type'] == 'campaign':
        c.err(at + 'script.kind', 'must not be given: every mission of a campaign is a campaign_mission')
    elif 'kind' in s:
        if not is_str(kind) or not (kind in PROJECT_MAP_KINDS):
            c.err(at + 'script.kind', 'must be a kind of script for a map: ' + ', '.join(sorted_keys(PROJECT_MAP_KINDS)))
        elif kind != 'map_script' and not get(m, 'own_mis', False):
            c.err(at + 'script.kind', 'needs "own_mis": true: from a project come the maps of map_script only')
        elif PROJECT_MAP_KINDS[kind] != '' and kind != 'map_script' and get(s, PROJECT_MAP_KINDS[kind], None) != get(m, 'name', None):
            c.err(at + 'script.' + PROJECT_MAP_KINDS[kind], 'must be the name of the map, as beside "script": the game finds the script by it')


def project_check_map(c, p, m, at):
    """What a multiplayer map must have for its game."""
    s = get(m, 'script', {})
    gt = get(s, 'game_type', None)
    if get(s, 'kind', 'map_script') != 'map_script':
        return
    if 'name' in m:
        own = get(MAP_PREFIXES, gt, []) if is_str(gt) else []
        found = len(own) == 0
        i = 0
        while i < len(own):
            if lower_ascii(m['name']).find(lower_ascii(own[i])) == 0:
                found = True
            i += 1
        if not found or len(m['name']) > PROJECT_MAP_NAME_MAX:
            c.err(at + 'name', 'must start with ' + (' or '.join(own) if len(own) > 0 else 'DM_, TDM_ or CTF_') + ', as the maps of this game do, and '
                  'have ' + str(PROJECT_MAP_NAME_MAX) + ' characters at most')
    if get(m, 'own_mis', False):
        if (gt == 'tdm' or gt == 'ctf') and not ('teams' in s):
            c.err(at + 'script.teams', 'is required with own_mis: the teams that have drop points in your .mis. Without it all four would be open')
        return
    teams = project_teams(m)
    if gt == 'dm':
        n = 0
        objects = get(m, 'objects', [])
        i = 0
        while i < len(objects):
            if get(objects[i], 'kind', '') == 'drop' and get(objects[i], 'team', 'none') == 'none':
                n += 1
            i += 1
        if n == 0:
            c.err(at + 'objects', 'has no drop point with team "none": in a deathmatch no player could start')
    if gt == 'tdm' and len(teams) < 2:
        c.err(at + 'objects', 'has drop points for fewer than two teams: a team deathmatch needs two')
    if gt == 'ctf':
        need = ['blue', 'purple']
        i = 0
        while i < 2:
            if not contains(teams, need[i]):
                c.err(at + 'objects', 'has no drop point for team ' + need[i] + ': capture the flag needs one')
            n = 0
            j = 0
            while j < len(get(m, 'objects', [])):
                if get(m['objects'][j], 'kind', '') == 'flag' and get(m['objects'][j], 'team', '') == need[i]:
                    n += 1
                j += 1
            if n == 0:
                c.err(at + 'objects', 'has no flag for team ' + need[i] + ': capture the flag needs one')
            i += 1
    if is_list(get(s, 'teams', None)):
        i = 0
        while i < len(s['teams']):
            if contains(TEAMS, s['teams'][i]) and not contains(teams, s['teams'][i]):
                c.err(at + 'script.teams', 'names ' + s['teams'][i] + ', which has no drop point on this map: its players could not start')
            i += 1


def project_check_campaign_mission(c, p, m, at, facts):
    """What a mission of a campaign must have."""
    if get(m, 'own_mis', False):
        if not ('planet' in m):
            c.err(at + 'planet', 'is required with own_mis: one of ' + ', '.join(MISSION_PLANETS))
        return
    real = project_planet(m, facts)
    if 'planet' in m and real is not None and contains(MISSION_PLANETS, m['planet']) and m['planet'] != real:
        c.warn(at + 'planet', 'is not the planet of the ground, which is ' + real + ': the briefing and the sounds would not fit what the player sees')
    if project_count(m, 'drop', None, None) == 0:
        c.err(at + 'objects', 'has no drop point: the player could not start. Every mission of the game has one')
    navs = 0
    hidden = 0
    objects = get(m, 'objects', [])
    i = 0
    while i < len(objects):
        if get(objects[i], 'kind', '') == 'nav':
            navs += 1
            if get(objects[i], 'hidden', False):
                hidden += 1
        i += 1
    if navs == 0:
        c.note(at + 'objects', 'has no nav marker. Every campaign mission of the game has one, and whether a mission runs without is not known')
    elif not ('first_nav' in get(m, 'script', {})):
        c.warn(at + 'script.first_nav', 'is not given: the player sees the label of no marker until he presses N')
    if navs > 1 and hidden == 0:
        c.note(at + 'objects', 'has more than one nav marker and hides none: the player sees all of them from the start')


def project_functions(text):
    """The names of the functions a script defines at the beginning of a line."""
    out = []
    line = ''
    i = 0
    while i <= len(text):
        if i == len(text) or text[i] == '\n' or text[i] == '\r':
            j = 0
            while j < len(line) and (line[j] == ' ' or line[j] == '\t'):
                j += 1
            if lower_ascii(line[j:j + 8]) == 'function' and (line[j + 8:j + 9] == ' ' or line[j + 8:j + 9] == '\t'):
                name = ''
                j += 9
                while j < len(line) and line[j] != '(' and line[j] != '{' and line[j] != '/':
                    if line[j] != ' ' and line[j] != '\t':
                        name += line[j]
                    j += 1
                out.append(name)
            line = ''
        else:
            line += text[i]
        i += 1
    return out


def project_check_code(c, m, at, text, made):
    """The author's own code. text: that of his file, or None when it is not there. made: the script this tool writes, or ''."""
    file = get(m, 'name', '') + '_code.cs'
    if text is None:
        c.warn(at + 'own_code', 'the file ' + file + ' is not there yet: the game would print an error and go on without it. Write it, with a '
               'function init() in it')
        return
    theirs = project_functions(text)
    if not contains_ci(theirs, 'init'):
        c.warn(at + 'own_code', file + ' has no function init(), which the script calls when the mission is ready')
    ours = project_functions(made)
    i = 0
    while i < len(theirs):
        f = theirs[i]
        low = lower_ascii(f)
        if plain(f) and contains_ci(ours, low):
            more = ''
            if low == 'onspclientinit':
                more = '. Put what is to happen at the start into init()'
            elif ends_with_ci(low, '::vehicle::ondestroyed'):
                more = '. The objective is then not completed, unless yours does it'
            c.warn(at + 'own_code', file + ' has a function ' + f + '() too, and it takes the place of the one this tool writes' + more)
        n = low.find('::vehicle::')
        if plain(f) and n > 0 and not get(m, 'own_mis', False):
            found = False
            groups = get(m, 'groups', [])
            j = 0
            while j < len(groups):
                if lower_ascii(project_class(m, groups[j])) == low[0:n]:
                    found = True
                j += 1
            objects = get(m, 'objects', [])
            j = 0
            while j < len(objects):
                if get(objects[j], 'kind', '') == 'vehicle' and lower_ascii(project_name(objects[j])) == low[0:n]:
                    found = True
                j += 1
            if not found:
                c.warn(at + 'own_code', file + ' has a function ' + f + '(), but no group has the class ' + f[0:n] + ' and no vehicle that name: the '
                       'game will never call it')
        i += 1


def check_project(p, facts, at_hand=None):
    """What is wrong in a project file: {"opening": [...], "errors": [...], "warnings": [...], "notes": [...]}, each a list of messages with
    the place of a key in front. "opening": the file cannot be read by this version, and nothing else was looked at. "errors" stop the
    building. at_hand: what the caller found in the folder it builds into, or None when it did not look:
    {"mis": {name: [every path in that .mis, lower case]}, "drops": {name: how many drop points it has}, "code": {name: the text of
    name_code.cs}}, the names in lower case; "drops" may be left out. Pure."""
    c = Checker()
    opening = project_open(p)
    out = {'opening': opening, 'errors': c.errors, 'warnings': c.warnings, 'notes': c.notes}
    if len(opening) > 0:
        return out
    campaign = p['type'] == 'campaign'
    missions = get(p, 'missions', [])
    if not campaign:
        keys = ['folder', 'campaign', 'news', 'events']
        i = 0
        while i < len(keys):
            if keys[i] in p:
                c.err(keys[i], 'is for a campaign: a map has none')
            i += 1
        if len(missions) != 1:
            c.err('missions', 'must hold exactly one map')
            return out
    planets = []
    borrowed = None
    i = 0
    while i < len(missions):
        m = missions[i]
        at = 'missions[' + str(i) + '].'
        own = get(m, 'own_mis', False)
        low = lower_ascii(get(m, 'name', ''))
        known = None
        if own and at_hand is not None and low in at_hand['mis']:
            known = at_hand['mis'][low]
        project_check_script_keys(c, p, m, at)
        if not campaign:
            keys = ['own_code', 'planet']
            j = 0
            while j < len(keys):
                if keys[j] in m:
                    c.err(at + keys[j], 'is for a mission of a campaign: a map has none')
                j += 1
        if own:
            keys = ['terrain', 'groups', 'objects']
            j = 0
            while j < len(keys):
                if keys[j] in m:
                    c.err(at + keys[j], 'must not be given with own_mis: what stands in your .mis counts')
                j += 1
        else:
            if not project_check_ground(c, p, m, at, facts) and not ('planet' in m):
                planets.append(at + 'planet')
            elif campaign and borrowed is None and 'map' in get(m, 'terrain', {}):
                borrowed = at + 'terrain'
            ids = []
            paths = []
            project_check_groups(c, p, m, at, facts, ids, paths)
            project_check_objects(c, p, m, at, facts, ids, paths)
        project_check_script_places(c, p, m, at, known)
        if own and known is None:
            c.note(at + 'own_mis', 'your .mis was not looked at. It needs ' + ('a drop point, where the player starts' if campaign else
                   'the drop points of its game') + ', and every path the script names')
        elif own and get(get(at_hand, 'drops', {}), low, None) == 0:
            c.err(at + 'own_mis', 'your .mis has no drop point: no player could start')
        if campaign:
            project_check_campaign_mission(c, p, m, at, facts)
        else:
            project_check_map(c, p, m, at)
        i += 1
    if borrowed is not None:
        c.note(borrowed, 'the .mis names the ground of the game with its folder. Multiplayer maps do so, but no campaign mission that uses it '
               'so has been tried')
    if not campaign:
        kind = get(get(missions[0], 'script', {}), 'kind', 'map_script')
        if not is_str(kind) or not (kind in PROJECT_MAP_KINDS):
            return out                             # refused above: there is no check for such a script
    spec = project_spec(p, facts)
    sub = check(spec, facts)
    if not campaign:
        # a name without its beginning is refused above, in the words of this format
        sub['warnings'] = folder_without(sub['warnings'], 'mission_name')
        if spec['kind'] == 'map_script' and 'teams' in spec and not ('teams' in get(missions[0], 'script', {})):
            sub['errors'] = folder_without(sub['errors'], 'teams')         # the teams are those with drop points: told above
    project_take(c, sub, p, planets)
    i = 0
    while campaign and i < len(missions):
        m = missions[i]
        at = 'missions[' + str(i) + '].'
        if get(m, 'own_code', False) and at_hand is None:
            c.note(at + 'own_code', 'your file ' + get(m, 'name', '') + '_code.cs was not looked at. It must lie beside the script, with a function '
                   'init() in it')
        elif get(m, 'own_code', False):
            made = ''
            if len(c.errors) == 0:
                made = folder_build_part(spec, 'campaign_mission', folder_mission_spec(spec, i), facts)
            project_check_code(c, m, at, get(at_hand['code'], lower_ascii(get(m, 'name', '')), None), made)
        i += 1
    return out


def project_files(p, facts):
    """The scripts of a project: a list of [path, text] as build_files() gives it, or GenError with the refusals. Pure."""
    res = check_project(p, facts)
    if len(res['opening']) > 0:
        raise GenError(res['opening'])
    if len(res['errors']) > 0:
        raise GenError(res['errors'])
    spec = project_spec(p, facts)
    if p['type'] == 'campaign':
        return build_files(spec, facts)
    return [['multiplayer/' + p['missions'][0]['name'] + '.cs', build(spec, facts)]]


def project_folder(p):
    """The folder of the project's files, relative to the game's folder."""
    return 'campaign/' + p['folder'] if p['type'] == 'campaign' else 'multiplayer'


def project_still_to_make(p):
    """The files the scripts need and this tool does not write: a list of [path, who makes it: "tool" or "you", a sentence]."""
    out = []
    base = project_folder(p) + '/'
    lands = []
    i = 0
    while i < len(p['missions']):
        m = p['missions'][i]
        if get(m, 'own_mis', False):
            out.append([base + m['name'] + '.mis', 'you', 'your own map file (own_mis)'])
        else:
            out.append([base + m['name'] + '.mis', 'tool', 'made from the same project file by mission_to_spec.py with mis_tool.py, not by this tool'])
            if 'own' in m['terrain'] and not contains(lands, lower_ascii(m['terrain']['own'])):
                lands.append(lower_ascii(m['terrain']['own']))
                out.append([base + m['terrain']['own'] + '.ted.vol', 'you', 'your own ground'])
        if get(m, 'own_code', False):
            out.append([base + m['name'] + '_code.cs', 'you', 'your own code, with a function init() in it'])
        i += 1
    return out


def project_list_read(text):
    """The lines of an ss-built.txt: [[file name, sha256], ...]. A line that is none of its own is passed over."""
    out = []
    line = ''
    i = 0
    while i <= len(text):
        if i == len(text) or text[i] == '\n' or text[i] == '\r':
            ok = len(line) > 66 and line[64:66] == '  '
            j = 0
            while ok and j < 64:
                ok = '0123456789abcdef'.find(line[j]) >= 0
                j += 1
            if ok:
                out.append([line[66:], line[0:64]])
            line = ''
        else:
            line += text[i]
        i += 1
    return out


def project_list_get(rows, name):
    i = 0
    while i < len(rows):
        if lower_ascii(rows[i][0]) == lower_ascii(name):
            return rows[i][1]
        i += 1
    return None


def project_plan(p, made, old, there):
    """What a build does with a folder. made: [[file name, sha256], ...] of the scripts just built; old: project_list_read() of the
    ss-built.txt that is there ([] for none); there: [[file name, sha256], ...] of the files of these names, and of old's, that are there.
    Returns {"write": names, "same": names, "changed": names, "left": names, "list": the text of the new ss-built.txt}. "changed": the file is
    there and is not what the last build wrote, so somebody has worked in it: nothing may then be written. "left": files of an earlier
    build that the project makes no more; they stay, and so do their lines."""
    out = {'write': [], 'same': [], 'changed': [], 'left': [], 'list': ''}
    lines = ['# What cs_gen.py wrote here, with the sha256 of each file. It replaces only files that still have it. Do not change this list.']
    i = 0
    while i < len(made):
        has = project_list_get(there, made[i][0])
        if has is None:
            out['write'].append(made[i][0])
        elif has == made[i][1]:
            out['same'].append(made[i][0])
        elif has == project_list_get(old, made[i][0]):
            out['write'].append(made[i][0])
        else:
            out['changed'].append(made[i][0])
        lines.append(made[i][1] + '  ' + made[i][0])
        i += 1
    i = 0
    while i < len(old):
        if project_list_get(made, old[i][0]) is None:
            lines.append(old[i][1] + '  ' + old[i][0])
            wanted = p['type'] == 'map'            # the other maps of that folder have their lines in it too
            j = 0
            while j < len(p['missions']):
                if lower_ascii(old[i][0]) == lower_ascii(p['missions'][j]['name']) + '.mis':
                    wanted = True
                j += 1
            if not wanted and project_list_get(there, old[i][0]) is not None:
                out['left'].append(old[i][0])
        i += 1
    out['list'] = '\n'.join(lines) + '\n'
    return out


# ======================================================================================================================
# PART 2: THE FACTS (made from the stock scripts and the tool tables they were drawn from; not ported: the page
# loads facts.json, and build, check and the tests need facts.json only)
# ======================================================================================================================

def sha_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_text(path):
    with open(path, 'rb') as f:
        return f.read().decode('latin-1').replace('\r\n', '\n')


def find_ci(folder, name):
    """A file of the folder by name, without case (WAR_Martian_Standoff.MIS)."""
    want = name.lower()
    for f in sorted(os.listdir(folder)):
        if f.lower() == want:
            return os.path.join(folder, f)
    return None


FACT_TABLES = [os.path.join('game_scripts', 'retail'), os.path.join('game_scripts', 'stock1004'),
               os.path.join('game_scripts', 'stock1004_loose'), os.path.join('corpus', 'sources.csv'),
               os.path.join('game_missions', 'retail', 'multiplayer'), os.path.join('game_missions', 'retail', 'campaign'), os.path.join('docs', 'cs_command_reference.csv'),
               os.path.join('scripts', 'cs_lint.py'), os.path.join('scripts', 'dat_lint.py'),
               os.path.join('scripts', 'mis_tree.py')]


def tables_present(root=None):
    """True where the tables facts.json is made from are at hand (the stock scripts and the tool tables, laid out
    as where the tool was written). Elsewhere facts.json is taken as shipped, checked by its sha256 in vectors.csv."""
    if root is None:
        root = ROOT
    for t in FACT_TABLES:
        if not os.path.exists(os.path.join(root, t)):
            return False
    for lib in LIBRARIES:
        if not os.path.isfile(corpus_file(root, lib[1])):
            return False
    if not os.path.isfile(corpus_file(root, HORSEMEN_SERVER[1])):
        return False
    for lib in OWN_LIBRARIES:
        if not os.path.isfile(os.path.join(root, *lib[1].split('/'), lib[0])):
            return False
    return True


def ground_facts(root, sources):
    """{a stock mission: its folder and its planet} for the 24 multiplayer maps and the 35 campaign missions (not the 12 scenes): the
    grounds a project file can name. The planet is the name of the .mis's volume <Planet>.Sim.vol."""
    out = {}
    for folder in ('multiplayer', 'campaign/Human', 'campaign/Cybrid (Advanced)'):
        d = os.path.join(root, 'game_missions', 'retail', *folder.split('/'))
        for f in sorted(os.listdir(d)):
            base, ext = os.path.splitext(f)
            if ext.lower() != '.mis' or base.lower().startswith('cin_'):
                continue
            with open(os.path.join(d, f), 'rb') as h:
                worlds = {w.lower() for w in re.findall(rb'(\w+)\.Sim\.vol', h.read(), re.I)}
            if len(worlds) != 1:
                raise RuntimeError('%s: %d volumes of a planet' % (f, len(worlds)))
            out[base] = {'folder': folder.split('/')[-1], 'planet': worlds.pop().decode('ascii')}
            if folder != 'multiplayer':
                sources['1.000/%s/%s' % (folder, f)] = sha_file(os.path.join(d, f))
    if len(out) != 59:
        raise RuntimeError('%d stock grounds, not 59' % len(out))
    return out


# The stock 1.004 scripts: every .cs of a fresh 1.004 install as shipped, the members of
# scripts.vol and the loose libraries in one folder (game_scripts/stock1004). Its data files, CDAudioTracks.cs and
# missionStdLib.cs are read. Not an installed copy with mods, whose datweapon.cs (weapons 5 and
# 151-159) and other data files are a mod's.
STOCK_1004 = os.path.join('game_scripts', 'stock1004')


def stock_vol_files(root):
    """{file name, lower case: path} of the stock 1.004 scripts.vol members and loose libraries."""
    d = os.path.join(root, STOCK_1004)
    return {f.lower(): os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith('.cs')}


# The community libraries the kinds need, each the copy of the corpus a kind was built against (corpus/files/<2 hex>/
# <sha256>.cs, the corpus of the scripting project; the release ships the facts, not the files). Each entry:
# [file name as the maps exec it, sha256, where it was seen (a container path of the corpus), and three regular
# expressions whose group 1 takes the version, the authors and the date from the file's own text; None where the
# file's text names none (never a stand-in from elsewhere in the file)]. A kind adds its
# library here and its file name to KIND_LIBRARIES.
LIBRARIES = []


# ---- each kind's LIBRARIES.append([...]) between its marks ----
# ==== kind overrun_map: start ====
LIBRARIES.append(['OVStdLib.cs', 'bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4',
                  'archive/web.archive.org/angelfire.com/ak3/annieo/maps/OVStdLib35.zip :: OVStdLib.cs',
                  r'^\$OVversion = "([^"]+)";', r'^// Authors: ([^\r\n]+)$', r'^// Last updated: ([^\r\n]+)$'])
# ==== kind overrun_map: end ====

# ==== kind swarm_map: start ====
# Neither swarm library names its author, version or date: its own text holds only the banner
# "//==== SWARM standard library ======" (line 2) (the maps beside them in the zip are headed
# "AUTHORS: NTDF-Vyper[Squad Leader]"; CS_GEN.md credits them)
LIBRARIES.append(['swarmStdLib.cs', '7a3b2990e1661eeae65ee428a66188858f62e8ba64035f27e97c7494a456bc8b',
                  'swarm scripts and maps.zip :: SwarmStdLib.cs',
                  None, None, None])
LIBRARIES.append(['movingSwarmStdLib.cs', 'becee525776e68b8bd23287c8f8a95e455bad42db20c6e2a19d44662d60747a0',
                  'swarm scripts and maps.zip :: movingSwarmStdLib.cs',
                  None, None, None])
# ==== kind swarm_map: end ====

# ==== kind overrun_convoy_map: start ====
# ovcStdlib.cs 1.0.1, the only version known (the seven maps of OverRunConvoy.zip exec it). Its own text has a version
# ($libVersion = "1.0.1";, line 1) but no author line and no date: the author is taken from its credit line
# "// mods to ovstdlib by dolf" (line 742); the date is left out
LIBRARIES.append(['ovcStdlib.cs', '31b694bf5bdd22e476332bf32af6d16c40dcb6973c086cddd4a4ab4a68b00c1b',
                  '1.MAPS.zip :: 1.MAPS/MULTIPLAYER CAMPAIGNS/OverRunConvoy.zip :: ovcStdlib.cs',
                  r'^\$libVersion = "([^"]+)";', r'^// mods to ovstdlib by (dolf)[ \t]*$', None])
# ==== kind overrun_convoy_map: end ====

# ==== kind mercs_sandd_map: start ====
# Mercenaries, Inc. 0.2.2 (Orogogus): the last of the five versions in the corpus and the only one that reads the map's
# $MIminDistance/$MImaxDistance (Mercs::moveMarker). No version of the file has a head comment, a version, an author or
# a date (line 1 is exec("MercsIncMultiplayerStdLib.cs")): all three are left out of the head, whose lines under it
# name the author and the version from the mod's other files.
LIBRARIES.append(['MI_SandD_StdLib.cs', '1ccefbc382802bfce03818fe17884af54614e20e4b36df4f78a36b65aca33ddb',
                  'sspw/specialty/mercs_0_2_2.zip :: MI_SandD_StdLib.cs',
                  None, None, None])
# ==== kind mercs_sandd_map: end ====

# ==== kind paintball_map: start ====
# PBstdLib.cs has no version and no date in its text (its head: FILENAME and AUTHORS only): both are left out
LIBRARIES.append(['PBstdLib.cs', '1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504',
                  '1.2 MAPS.zip :: 1.2 MAPS/PB pyros map.zip :: PBstdLib.cs',
                  None, r'^//\s*AUTHORS:\s*(\S[^\r\n]*?)\s*$', None])
# ==== kind paintball_map: end ====

# ==== kind cnh_map: start ====
# CnHStdLib.cs v1.003 by Orogogus (line 2 "// v1.003", line 3 "// Last updated 6/3/00", line 61 "// - Orogogus"), the copy
# beside 10 of the 11 maps that exec it; v1.002 (87fa302e...) ships only beside the older CnH_Testbed.cs
LIBRARIES.append(['CnHStdLib.cs', '778d509cccf841fd9b39b68074c37dcf7040780c8fd7adad1d996b313821a3e5',
                  'sspw/multiplayer/cnhpack.zip :: CnHStdLib.cs',
                  r'^// (v[0-9.]+)[ \t]*$', r'^// - (\S+)[ \t]*$', r'^// Last updated ([0-9/]+)'])
# ==== kind cnh_map: end ====

# ==== kind nasherc_map: start ====
# NASHERCstdLib.cs, the one version known (the same bytes in every pack): its head, "// NASHERC Racing Standard Library
# (version 2.0)" and "// SCRIPTED BY: Com. Sentinal [M.I.B.]". It holds no date: left out
LIBRARIES.append(['NASHERCstdLib.cs', 'a94b613f78ddd1fa3097a6652abb7ac4134b2053dec352ae1c00b2f904624cdd',
                  'legacy.the-junkyard.net/files/starsiege/NASHERC_Fanpack.zip :: NASHERCstdLib.cs',
                  r'^// NASHERC Racing Standard Library \(version ([0-9.]+)\)',
                  r'^// SCRIPTED BY: ([^\r\n]*[^\s])', None])
# ==== kind nasherc_map: end ====

# ==== kind hunter_map: start ====
# HunterStdLib.cs has no version line (left out); its date is "Last modified".
LIBRARIES.append(['HunterStdLib.cs', 'da56ce2d85a61dd716d8aade46b73ebf64092300521089b6d30536816ab2625a',
                  'sspw/multiplayer/hunter.zip :: HunterStdLib.cs',
                  None, r'^//Code by ([^ \t\r\n]+)', r'^//Last modified ([0-9/]+)'])
# HunterStdLib.cs:30 runs exec("trigonometryStdLib.cs"), which hunter.zip does not ship. Version 2.1 is the copy of the
# M.I.B. Map Pack v6 and of TrigonometryStdLib.zip (b9ad906a... in cmd276's tool kits is the same text with LF line
# ends; 3968f9f7... of MIB_MapPack5 has no version). The file holds no date (left out).
LIBRARIES.append(['TrigonometryStdLib.cs', '0d7311fdaef8881431694099133cdd29d031b9fd581e26c811bdbb526dd329b2',
                  'legacy.the-junkyard.net/files/starsiege/TrigonometryStdLib.zip :: TrigonometryStdLib.cs',
                  r'^// Trigonometry Standard Library \((version [0-9.]+)\)', r'^// by ([^\r\n]*[^ \t\r\n])', None])
# ==== kind hunter_map: end ====

# ==== kind campaign_definition: start ====
# ==== kind campaign_definition: end ====

# ==== shared by the campaign kinds: start ====
# The folders of a fresh 1.004 install whose .cs files a campaign mission's exec() can meet: the main folder, multiplayer\,
# scripts\ and the two campaigns (stock1004_loose; the members of scripts.vol are in stock1004). Not training\ and
# keyMaps\, whose files the game runs by their path only
STOCK_SCRIPT_FOLDERS = [('stock1004',), ('stock1004_loose',), ('stock1004_loose', 'multiplayer'),
                        ('stock1004_loose', 'scripts'), ('stock1004_loose', 'campaign', 'Human'),
                        ('stock1004_loose', 'campaign', 'Cybrid_(Advanced)')]
# The community's campaigns, each by the place of its folder in the corpus (corpus/sources.csv)
COMMUNITY_CAMPAIGNS = [['Post-Prometheus', 'PPcampaignAB122.zip :: campaign/post-prometheus/'],
                       ['Haunts', 'GhostSSExp.zip :: Campaign/Haunts/'],
                       ['Traces', 'GhostSSExp.zip :: Campaign/Traces/']]


def stock_script_names(root, sources):
    """The names, lower case and without .cs, of every script of those folders."""
    names = set()
    for parts in STOCK_SCRIPT_FOLDERS:
        for f in os.listdir(os.path.join(root, 'game_scripts', *parts)):
            if f.lower().endswith('.cs'):
                names.add(f.lower()[:-3])
    out = sorted(names)
    sources['1.004/ (the script names of a fresh install)'] = hashlib.sha256('\n'.join(out).encode('ascii')).hexdigest()
    return out


def community_mission_names(root, sources):
    """{a mission's name, lower case: [the campaigns that have it]}: the .cs files of the three campaigns' folders that
    hold a MissionBriefInfo block."""
    out = {}
    used = []
    with open(os.path.join(root, 'corpus', 'sources.csv'), encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    for campaign, place in COMMUNITY_CAMPAIGNS:
        found = {}
        for r in rows:
            name = r['path'].split(place, 1)[1].lower() if place in r['path'] else ''
            if name.endswith('.cs') and '/' not in name:
                found.setdefault(name[:-3], r['sha256'])
        n = 0
        for name in sorted(found):
            if re.search(r'^[ \t]*MissionBriefInfo\b', read_text(corpus_file(root, found[name])), re.M | re.I):
                out.setdefault(name, []).append(campaign)
                used.append([campaign, name, found[name]])
                n += 1
        if n == 0:
            raise RuntimeError('%s: no mission of it is in the corpus' % campaign)
    sources['corpus/ (the missions of Post-Prometheus, Haunts and Traces)'] = (
        hashlib.sha256(json.dumps(used).encode('ascii')).hexdigest())
    return out
# ==== shared by the campaign kinds: end ====

# ==== kind campaign_mission: start ====
def squad_pilot_ids(vol, sources):
    """{stock pilot file: [the ids of its Pilot blocks]}: the pilots a squad can hold. Not the reserve
    (isGenericReservoir = true;, id 100): DatPilot_hu.cs says "They cannot be explicitly added to the missions"."""
    out = {}
    for name in ('DatPilot_cy.cs', 'DatPilot_hu.cs'):
        path = vol[name.lower()]
        sources['1.004/' + name.lower()] = sha_file(path)
        text = re.sub(r'//[^\n]*', '', read_text(path))
        ids = set()
        for m in re.finditer(r'^[ \t]*Pilot[ \t]+\w+\s*\{(.*?)^[ \t]*\}', text, re.M | re.S | re.I):
            if re.search(r'GenericReservoir\s*=\s*true', m.group(1), re.I):
                continue
            ids.add(int(re.search(r'^[ \t]*id[ \t]*=[ \t]*(\d+)', m.group(1), re.M).group(1)))
        out[name] = sorted(ids)
    return out
# ==== kind campaign_mission: end ====

# ==== kind campaign_folder: start ====
def inventory_planets(vol, sources):
    """{stock inventory file, lower case: [the planets whose stores it puts something into]}."""
    out = {}
    for name in ('cy_planet_init.cs', 'hu_planet_init.cs'):
        sources['1.004/' + name] = sha_file(vol[name])
        got = set()
        for m in re.finditer(r'^[ \t]*Inventory(?:Weapon|Component|Vehicle)Set\s*\(\s*([a-z]+)\s*,\s*-?\d+\s*,\s*(-?\d+)\s*\)',
                             read_text(vol[name]), re.M | re.I):
            if int(m.group(2)) != 0:
                got.add(m.group(1).lower())
        out[name] = sorted(got)
    return out
# ==== kind campaign_folder: end ====

# ==== kind four_horsemen: start ====
LIBRARIES.append(['RocksHorsemen.cs', '3af5bf434388ad01a2e6142dea13abbff0600aaddaafe03d358848a3e936d497',
                  'RocksFourHorsemen.zip :: RocksHorsemen.cs', r'^\$Rocks4HVersion\s*=\s*"([^"]+)";', None, None])
# Rock's server file of the same zip: [file name, sha256]. Its list of maps is a fact of four_horsemen
HORSEMEN_SERVER = ['Rocks4HServer.cs', '633ff31ca97a2d6f8b7713db1348260e094d2b0f9fb3df2128e6e29f50cf0e57']


def horsemen_server_facts(root, sources):
    """facts.json's "horsemen_server": Rock's server file by its name and sha256, and the maps of its list, in order."""
    name, sha = HORSEMEN_SERVER
    path = corpus_file(root, sha)
    if sha_file(path) != sha:
        raise RuntimeError('%s: the corpus copy does not have its sha256' % name)
    rows = re.findall(r'^\$MissionCycling::Stage(\d+)\s*=\s*"([^"]*)";', read_text(path), re.M)
    maps = [m for n, m in rows][:-1]
    if [int(n) for n, m in rows] != list(range(len(rows))) or rows[-1][1] != '' or not maps or '' in maps:
        raise RuntimeError('%s: its list of maps does not read as expected' % name)
    sources['corpus/' + name] = sha
    return {'file': name, 'sha256': sha, 'maps': maps}


def base_navs(rows, bases):
    """Which of the groups named in bases hold a nav marker, for a mission's objects as mis_tree.tree() gives them. As Rock's
    RocksGetBaseNav() looks: in the first group of that name in MissionGroup, an object right in it named nav... or Nav..."""
    out = []
    for base in bases:
        group = 'missiongroup/' + base.lower()
        paths = [path for path, tag in rows]
        at = next((i for i, path in enumerate(paths) if path.lower() == group), len(paths)) + 1
        while at < len(paths) and paths[at].lower().startswith(group + '/'):
            name = paths[at][len(group) + 1:]
            if '/' not in name and name[:3] in ('nav', 'Nav'):
                out.append(base)
                break
            at += 1
    return out
# ==== kind four_horsemen: end ====

# ==== kind mode_on_stock_map: start ====
# KOTHstdLib.cs names its author ("// AUTHORS: RedPhoenix") and no version or date; the mod's readme says 1.6
LIBRARIES.append(['KOTHstdLib.cs', '63a0501fc4fba51e7450e22d786f9c6e61feec73550d4783c0605f7e9d2bc8a0',
                  'sspw/multiplayer/king_of_the_hill.zip :: KOTH_02/multiplayer/KOTHstdLib.cs',
                  None, r'^// AUTHORS: (\S[^\r\n]*?)[ \t]*$', None])


def stock_pad_facts(vol, sources):
    """facts.json's "stock_pads": {script class: {"trigger::onEnter": [its lines], ...}}, the functions multiplayerStdLib.cs has
    for the pads and their generators. Without comments and blank lines, each line without its indent."""
    path = vol['multiplayerstdlib.cs']
    sources['1.004/multiplayerstdlib.cs'] = sha_file(path)
    out = {}
    for m in re.finditer(r'^function (\w+)::((?:trigger|structure)::\w+)\((%this, %\w+)\)\s*\{\n(.*?)^\}', read_text(path), re.M | re.S):
        lines = [l.strip() for l in m.group(4).split('\n')]
        lines = [l for l in lines if l and not l.startswith('//')]
        if m.group(3) != ('%this, %object' if m.group(2).startswith('trigger') else '%this, %vehicleId'):
            raise RuntimeError('multiplayerStdLib.cs: %s::%s has other parameters' % (m.group(1), m.group(2)))
        out.setdefault(m.group(1), {})[m.group(2)] = lines
    out = {k: v for k, v in out.items() if 'trigger::onContact' in v}
    if len(out) != 15:
        raise RuntimeError('multiplayerStdLib.cs: %d kinds of pad, not 15' % len(out))
    return out


def pad_height(rows, at):
    """The height of the pad at a trigger's place, as text ("554.5"): of the repair, ammo or zen interior that stands there (its
    middle is not 5 m away), else the trigger's own."""
    import mis_tree
    best = None
    for path, tag, info in rows:
        if mis_tree.class_name(tag) == 'StaticInterior' and re.search('heal|ammo|zen', info.get('interior', ''), re.I):
            far = math.hypot(info['pos'][0] - at[0], info['pos'][1] - at[1])
            if far < 5 and (best is None or far < best[0]):
                best = [far, info['pos'][2]]
    z = round(at[2] if best is None else best[1], 2) + 0.0
    return str(int(z)) if z == int(z) else str(z)


def stock_map_facts(rows, script, pads, planets, weathers):
    """What mode_on_stock_map needs of a stock map. rows: mis_tree.details() of its .mis; script: its .cs; pads: the script
    classes of the stock pads. A path finds the first object that has it: "reached" says whether that is the pad."""
    import mis_tree
    classes = {k.lower() for k in pads}
    seen = set()
    first = []
    for path, tag, info in rows:
        first.append(path.lower() not in seen and '(unnamed)' not in path)
        seen.add(path.lower())
    out = {'pads': [], 'spoils': [], 'turrets': False, 'vehicles': False, 'overrun': None}
    drops = {}
    answers = []                                    # [path, script class or name] a trigger can answer by
    known = {'all'}
    nav, targets = None, []
    for (path, tag, info), reached in zip(rows, first):
        kind = mis_tree.class_name(tag)
        name = path.split('/')[-1]
        cls = info.get('class', '')
        known.update((name.lower(), cls.lower()))
        if kind == 'SimTrigger':
            answers += [[len(answers), path, w.lower()] for w in {name.lower(), cls.lower()} if w in classes]
            if cls.lower() in classes:
                out['pads'].append({'name': name, 'class': cls, 'path': path, 'x': round(info['pos'][0]), 'y': round(info['pos'][1]),
                                    'z': pad_height(rows, info['pos']), 'reached': reached})
        elif kind in ('Turret', 'ESNavMarker') and reached:
            out['spoils'].append(path)
        elif kind == 'SimDropPoint':
            drops.setdefault(path.split('/')[1].lower(), []).append(info['pos'])
        elif kind == 'StaticShape' and cls.lower() in classes and cls.lower().startswith('purple') and info.get('team') == 8:
            if cls not in targets:
                targets.append(cls)
        if kind == 'Turret' and info.get('team'):
            out['turrets'] = True                   # one without a team is nobody's enemy
        if kind in ('Herc', 'Tank', 'Flyer'):
            out['vehicles'] = True
        if kind == 'ESNavMarker' and path.lower() == 'missiongroup/purplebase/navpurple' and reached:
            nav = [round(info['pos'][0]), round(info['pos'][1])]
    for pad in out['pads']:
        # a function named after a pad's class or name must be that pad's alone: else a mode would take two pads
        mine = {w for w in (pad['name'].lower(), pad['class'].lower()) if w in classes}
        others = {w for n, path, w in answers if w in mine and path != pad['path']}
        if others:
            raise RuntimeError('%s: another trigger answers by the same name' % pad['path'])
    if nav is not None:
        out['overrun'] = {'nav': nav, 'targets': targets}
    team_group = {'yellow': 'droppointgroup1', 'blue': 'droppointgroup2', 'red': 'droppointgroup3', 'purple': 'droppointgroup4'}
    out['drop_teams'] = [t for t in TEAMS if drops.get(team_group[t])]
    at = [p for t in out['drop_teams'] for p in drops[team_group[t]]]
    out['middle'] = [round(sum(p[i] for p in at) / len(at)) for i in (0, 1)]        # of the teams' drop points
    text = re.sub(r'//[^\n]*', '', script)
    called = re.findall(r'\b(\w+)Sounds\(\)', text)
    out['planet_sound'] = next((w for w in called if w in planets), None)
    out['weather_sounds'] = [w for w in called if w in weathers]
    out['music'] = re.findall(r'"([^"]+)"', re.search(r'cdAudioCycle\(([^)]*)\)', text).group(1))
    own = []
    without_effect = []
    neutral = re.compile(r'^function turret::onAdd\(%this\)\s*\{\s*if\(\$server::TeamPlay == false\)\s*\{\s*'
                         r'setTeam\(%this, \*IDSTR_TEAM_NEUTRAL\);\s*\}\s*\}', re.M)
    if neutral.search(text) and all(not i.get('team') for p, t, i in rows if mis_tree.class_name(t) == 'Turret'):
        without_effect.append('every turret')       # it makes the turrets neutral in a deathmatch, as they are in the .mis
    for m in re.finditer(r'^function (?:(\w+)::)?(trigger|structure|turret|vehicle|player)::\w+\(', text, re.M | re.I):
        word = m.group(1) or 'every ' + m.group(2).lower()
        if (m.group(1) is None or (word.lower() in known and word.lower() not in classes)) and word.lower() not in [w.lower() for w in own]:
            own.append(word)
    # a pad of the map whose function in the map's script does something else than the stock library's (CTF_Circular_Logic.cs:
    # who holds a zen pad gets its turrets)
    here = {w for n, path, w in answers}
    stock = {(k + '::' + e).lower(): ''.join(''.join(b).split()).lower() for k in pads for e, b in pads[k].items()}
    for m in re.finditer(r'^function (\w+)::((?:trigger|structure)::\w+)\([^)]*\)\s*\{(.*?)^\}', text, re.M | re.S):
        if (m.group(1).lower() in here and m.group(1) not in own and
                ''.join(m.group(3).split()).lower() != stock.get((m.group(1) + '::' + m.group(2)).lower())):
            own.append(m.group(1))
    out['own_handlers'] = own
    out['own_without_effect'] = without_effect
    return out


def overrun_range(root):
    """How far from its nav marker OVStdLib.cs lets a player go: $OVchickenRange = $OVmaxRange+$OVdropRadius."""
    text = read_text(corpus_file(root, next(lib[1] for lib in LIBRARIES if lib[0] == 'OVStdLib.cs')))
    if '\n$OVchickenRange = $OVmaxRange+$OVdropRadius;' not in text:
        raise RuntimeError('OVStdLib.cs: $OVchickenRange does not read as expected')
    return sum(int(re.search(r'^\$%s = (\d+);' % v, text, re.M).group(1)) for v in ('OVmaxRange', 'OVdropRadius'))
# ==== kind mode_on_stock_map: end ====


# The libraries given with this tool (not yet run in the game): [file name, its folder, the line its settings start at, the
# line they end at (the start of each)]
OWN_LIBRARIES = [['respawnLib.cs', 'libraries/respawns', '// ---- settings: change them AFTER the exec',
                  '// ---- numbers of the library itself'],
                 ['horsemenNavs.cs', 'libraries/horsemen', '$hmn_base[0]', '// ---- the list of maps']]


def corpus_file(root, sha):
    return os.path.join(root, 'corpus', 'files', sha[:2], sha + '.cs')


def functions_in(root, path):
    """[name, number of parameters] of each function a script defines, from cs_lint.py --list-functions, sorted."""
    r = subprocess.run([sys.executable, '-I', os.path.join(root, 'scripts', 'cs_lint.py'), '--list-functions', path],
                       capture_output=True, check=True)
    return sorted([row['name'], int(row['params'])] for row in csv.DictReader(r.stdout.decode('utf-8').splitlines()))


def own_library_facts(root, sources):
    """facts.json's "own_libraries": per library given with this tool its sha256, its folder, the functions it defines and its
    settings with their defaults, all read from the file. Never its text."""
    out = {}
    for name, folder, first, last in OWN_LIBRARIES:
        path = os.path.join(root, *folder.split('/'), name)
        text = read_text(path)
        a = text.index('\n' + first) + 1
        settings = {}
        for m in re.finditer(r'^(\$\w+(?:\[\d+\])?)[ \t]*=[ \t]*("[^"\n]*"|true|false|-?\d+(?:\.\d+)?);', text[a:text.index('\n' + last, a)], re.M):
            if m.group(1) in settings:
                raise RuntimeError('%s: %s is set twice' % (name, m.group(1)))
            settings[m.group(1)] = json.loads(m.group(2))
        if not settings:
            raise RuntimeError('%s: no settings found' % name)
        out[name] = {'sha256': sha_file(path), 'folder': folder, 'functions': functions_in(root, path), 'settings': settings}
        sources[folder + '/' + name] = out[name]['sha256']
        if name == 'respawnLib.cs':
            # the ships it takes, and the most one carries: its functions rwn_shipId() and rwn_shipMax()
            body = text[text.index('\nfunction rwn_shipId('):]
            out[name]['ships'] = sorted(int(n) for n in re.findall(r'%id == (\d+)', body[:body.index('\n}')]))
            body = text[text.index('\nfunction rwn_shipMax('):]
            out[name]['squad_most'] = int(re.search(r'^\$rwn_squadMost = (\d+);', text, re.M).group(1))
            out[name]['ship_load_max'] = int(re.search(r'%max > (\d+)', body[:body.index('\n}')]).group(1))
        if name == 'horsemenNavs.cs':
            # the maps of its own list with their places, and the shortest way between two bases of one map, whole metres
            body = text[text.index('\n// ---- the list of maps'):text.index('\n// ---- the places of this map')]
            places = {}
            for m in re.finditer(r'^hmn_place\("([^"]+)", "(\w+)", (-?\d+), (-?\d+)\);$', body, re.M):
                places.setdefault(m.group(1), {})[m.group(2)] = [int(m.group(3)), int(m.group(4))]
            if sum(len(v) for v in places.values()) != body.count('\nhmn_place('):
                raise RuntimeError('%s: its list of maps does not read as expected' % name)
            out[name]['places'] = places
            out[name]['nearest'] = min(math.isqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)
                                       for v in places.values() for a, b in itertools.combinations(v.values(), 2))
    return out


# The stock callbacks a map script copies when it adds a line of its own to one
STOCK_CALLBACKS = [['DMstdLib.cs', ['vehicle::onAdd', 'vehicle::onDestroyed']],
                   ['CTFstdLib.cs', ['vehicle::onAdd', 'vehicle::onDestroyed']]]


def stock_callback_facts(vol, sources):
    """{library: {function: its lines, from the line "function ..." to its last "}"}}. A tab is written as spaces up to the
    next multiple of three (the libraries' own step), and the blanks at the end of a line are left out."""
    out = {}
    for lib, names in STOCK_CALLBACKS:
        path = vol[lib.lower()]
        sources['1.004/' + lib.lower()] = sha_file(path)
        lines = [l.expandtabs(3).rstrip() for l in read_text(path).split('\n')]
        out[lib] = {}
        for name in names:
            at = [i for i, l in enumerate(lines) if l.startswith('function ' + name + '(')]
            if len(at) != 1 or lines[at[0] + 1] != '{':
                raise RuntimeError('%s: %s is not found once' % (lib, name))
            got = lines[at[0]:lines.index('}', at[0]) + 1]
            if not all(32 <= ord(ch) <= 126 for l in got for ch in l):
                raise RuntimeError('%s: %s is not plain text' % (lib, name))
            out[lib][name] = got
    return out


def formation_facts(vol, sources):
    """facts.json's "formations": {name: how many places it has}, from the lines newFormation(name, x, y, z, ...); of datFormation.cs."""
    path = vol['datformation.cs']
    sources['1.004/datformation.cs'] = sha_file(path)
    out = {}
    for m in re.finditer(r'^[ \t]*newFormation\(\s*(\w+)\s*,([^)]*)\)', read_text(path), re.M | re.I):
        n = len(m.group(2).split(','))
        if n % 3 or m.group(1) in out:
            raise RuntimeError('datFormation.cs: %s does not read as expected' % m.group(1))
        out[m.group(1)] = n // 3
    return out


def library_trigger_facts(vol, sources):
    """facts.json's "library_triggers": the script classes, lower case, for which a stock library of the multiplayer maps has a function
    of a trigger: the pads and the flags."""
    out = set()
    for name in ('missionStdLib.cs', 'multiplayerStdLib.cs', 'DMstdLib.cs', 'CTFstdLib.cs'):
        path = vol[name.lower()]
        sources['1.004/' + name.lower()] = sha_file(path)
        for m in re.finditer(r'^[ \t]*function[ \t]+(\w+)::trigger::\w+', read_text(path), re.M | re.I):
            out.add(m.group(1).lower())
    return sorted(out)


def library_facts(root, sources):
    """facts.json's "libraries": per library its sha256, where it was seen, version, authors, date (from its own
    text) and the functions it defines ([name, number of parameters], from cs_lint.py --list-functions), which the
    check gives cs_lint.py so that a call into the library is known."""
    out = {}
    for name, sha, seen, rx_version, rx_authors, rx_date in LIBRARIES:
        path = corpus_file(root, sha)
        if sha_file(path) != sha:
            raise RuntimeError('%s: the corpus copy %s does not have its sha256' % (name, sha))
        text = read_text(path)
        got = {}
        for key, rx in (('version', rx_version), ('authors', rx_authors), ('date', rx_date)):
            if rx is None:          # the file's own text names none: null in facts.json, left out of the head
                got[key] = None
                continue
            m = re.search(rx, text, re.M)
            if not m:
                raise RuntimeError('%s: its %s is not found by %r' % (name, key, rx))
            got[key] = ' '.join(m.group(1).split())
            if not all(32 <= ord(ch) <= 126 for ch in got[key]) or '"' in got[key] or '\\' in got[key]:
                raise RuntimeError('%s: its %s is not plain text' % (name, key))
        funcs = functions_in(root, path)
        sources['corpus/' + name + ('' if got['version'] is None else ' ' + got['version'])] = sha
        out[name] = {'sha256': sha, 'seen': seen, 'version': got['version'], 'authors': got['authors'],
                     'date': got['date'], 'functions': funcs}
    return out


def make_facts(root=None):
    if root is None:
        root = ROOT
    sys.path.insert(0, os.path.join(root, 'scripts'))
    import cs_lint, mis_tree
    sources = {}
    own = own_library_facts(root, sources)
    base_names = [own['horsemenNavs.cs']['settings']['$hmn_base[%d]' % i] for i in range(4)]
    gs = os.path.join(root, 'game_scripts')
    lint_path = os.path.join(root, 'scripts', 'cs_lint.py')
    dat_path = os.path.join(root, 'scripts', 'dat_lint.py')
    cmd_path = os.path.join(root, 'docs', 'cs_command_reference.csv')
    sources['tools/cs_command_reference.csv'] = sha_file(cmd_path)

    lint = {
        'version': cs_lint.VERSION,
        'orders': {k: cs_lint.ORDERS[k] for k in cs_lint.ORDERS},
        'order_bool_true': sorted(cs_lint.BOOL_TRUE), 'order_bool_false': sorted(cs_lint.BOOL_FALSE),
        'speeds': sorted(cs_lint.SPEEDS),
        'events': {k: sorted(v) for k, v in cs_lint.EVENTS.items()},
        'veh_ids': {k: sorted(v) for k, v in cs_lint.VEH_IDS.items()},
        'team_tags': sorted(cs_lint.TEAM_TAGS),
        'bind_events': sorted(cs_lint.BIND_EVENTS), 'bind_mods': sorted(cs_lint.BIND_MODS),
        'bind_opts': sorted(cs_lint.BIND_OPTS),
        'bind_device_regex': cs_lint.BIND_DEV.pattern, 'bind_object_regex': cs_lint.BIND_OBJ.pattern,
        'gated_libs': dict(cs_lint.GATED_LIBS),
        'keywords': sorted(cs_lint.KEYWORDS),
        'rules': {k: [v[0], v[1]] for k, v in cs_lint.RULES.items()},
        'strict_rules': sorted(cs_lint.STRICT_RULES),
        # the commands only retail 1.000 has (the 1.003 patch renamed or dropped them): lower case -> [as written,
        # the later name or null]; the rows of `commands` are 1.004's
        'only_1000': {k: [v[0], v[1]] for k, v in cs_lint.ONLY_1000.items()},
    }
    # the checker's tables, not the whole file: a change to cs_lint.py's code alone leaves the facts as they are
    sources['tools/cs_lint.py (its tables)'] = hashlib.sha256(json.dumps(lint, sort_keys=True).encode('utf-8')).hexdigest()

    commands = {}
    with open(cmd_path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            def n(x):
                return int(x) if x not in (None, '') else None
            commands[r['name'].lower()] = {'name': r['name'], 'min_args': n(r['min_args']), 'max_args': n(r['max_args']),
                                           'side': r['side'], 'retail_1000': r['retail_1000'] == 'yes',
                                           'usage': r['usage_text_in_exe']}

    vol = stock_vol_files(root)
    tmp = tempfile.mkdtemp(prefix='cs_gen_vol_')
    try:
        for n in sorted(vol):
            if n.startswith('dat'):
                shutil.copyfile(vol[n], os.path.join(tmp, n))
        dump = subprocess.run([sys.executable, '-I', dat_path, '--dump-facts', tmp], capture_output=True, check=True).stdout
    finally:
        shutil.rmtree(tmp)
    sources['tools/dat_lint.py --dump-facts (the data files of the 1.004 scripts.vol)'] = hashlib.sha256(dump).hexdigest()
    ids = json.loads(dump.decode('utf-8'))['ids']
    data = {'vehicle': sorted(ids['vehicle']), 'weapon': sorted(ids['weapon']), 'component': sorted(ids['component'])}

    names = {'vehicle': {}, 'weapon': {}, 'component': {}}
    # [ \t]* and [^\r\n]*, not \s*: a line with no comment must not take the next line's comment (Server_TDM.cs:
    # "allowVehicle( 150, TRUE );" is followed by "//weapons")
    rx = re.compile(r'^[ \t]*allow(Vehicle|Weapon|Component)[ \t]*\([ \t]*(\d+)[ \t]*,[ \t]*\w+[ \t]*\)[ \t]*;[ \t]*//[ \t]*([^\r\n]*?)[ \t]*$',
                    re.I | re.M)
    retail = os.path.join(gs, 'retail')
    for f in sorted(os.listdir(retail)):
        if not (f.lower().startswith('server_') and f.lower().endswith('.cs')):
            continue
        p = os.path.join(retail, f)
        sources['1.000/' + f] = sha_file(p)
        for m in rx.finditer(read_text(p)):
            kind = m.group(1).lower()
            nm = m.group(3)
            if nm and all(32 <= ord(ch) <= 126 for ch in nm) and m.group(2) not in names[kind]:
                names[kind][m.group(2)] = nm

    stock_maps = {}
    map_files = {}
    mis_dir = os.path.join(root, 'game_missions', 'retail', 'multiplayer')
    mp_dir = os.path.join(retail, 'multiplayer')
    for f in sorted(os.listdir(mis_dir)):
        base, ext = os.path.splitext(f)
        if ext.lower() != '.mis':
            continue
        sources['1.000/multiplayer/' + f] = sha_file(os.path.join(mis_dir, f))
        cs = find_ci(mp_dir, base + '.cs')
        tp = False
        allow = {}
        if cs:
            sources['1.000/multiplayer/' + os.path.basename(cs)] = sha_file(cs)
            text = read_text(cs)
            m = re.search(r'\$server::TeamPlay\s*=\s*(\w+)', text, re.I)
            tp = bool(m) and m.group(1).lower() == 'true'
            # the colours its setDefaultMissionOptions() allows, as written (DM_Impact.cs sets none)
            for m in re.finditer(r'\$server::AllowTeam(Red|Blue|Yellow|Purple)\s*=\s*(\w+)', text, re.I):
                t = m.group(1).lower()
                if t not in allow:
                    allow[t] = m.group(2).lower() == 'true'
        map_files[base] = [os.path.join(mis_dir, f), read_text(cs)]
        stock_maps[base] = {'team_play': tp, 'allow_teams': allow,
                            'base_navs': base_navs(mis_tree.tree(os.path.join(mis_dir, f)), base_names)}

    tracks_path = vol['cdaudiotracks.cs']
    sources['1.004/cdaudiotracks.cs'] = sha_file(tracks_path)
    # the lines that run only: stock 1.004's file has a commented-out list of 16 above the 12 it registers
    tracks = [m.group(2) for m in sorted(re.finditer(r'^[ \t]*registerCdAudioTrack\s*\(\s*(\d+)\s*,\s*"([^"]+)"', read_text(tracks_path), re.M),
                                         key=lambda m: int(m.group(1)))]

    lib_path = vol['missionstdlib.cs']
    sources['1.004/missionstdlib.cs'] = sha_file(lib_path)
    planet, weather = {}, {}
    for m in re.finditer(r'^function\s+(\w+)Sounds\s*\(\s*\)\s*(?://\s*for\s+(\w+))?', read_text(lib_path), re.M):
        if m.group(2):
            weather[m.group(1)] = m.group(2)
        else:
            body = re.search(r'\{(.*?)^\}', read_text(lib_path)[m.end():], re.M | re.S).group(1)
            planet[m.group(1)] = bool(re.search(r'^[ \t]*addToAmbientSoundSource', body, re.M))      # false: it plays nothing

    stock_pads = stock_pad_facts(vol, sources)
    for base in stock_maps:
        mis, script = map_files[base]
        stock_maps[base].update(stock_map_facts(mis_tree.details(mis), script, stock_pads, planet, weather))

    libraries = library_facts(root, sources)

    # what the checker suggests for a planet whose function plays nothing: [the sound's name, its text]
    silent = {}
    for low, (name, words) in cs_lint.SILENT_SOUNDS.items():
        silent[name[:-len('Sounds')]] = [re.search(r'(\w+)Sounds\(\); \(', words).group(1), words]
    if sorted(silent) != sorted(p for p in planet if not planet[p]) or any(s not in planet and s not in weather for s, _ in silent.values()):
        raise RuntimeError('cs_lint.py: SILENT_SOUNDS does not name the planets whose function plays nothing')

    return {'facts_format': 2, 'terms': TERMS, 'sources': sources, 'cs_lint': lint, 'commands': commands,
            'data': data, 'names': names, 'stock_maps': stock_maps, 'cd_tracks': tracks,
            'planet_sounds': planet, 'silent_planets': silent, 'weather_sounds': weather, 'libraries': libraries,
            'stock_scripts': stock_script_names(root, sources),
            'community_missions': community_mission_names(root, sources),
            'squad_pilots': squad_pilot_ids(vol, sources),
            'inventory_planets': inventory_planets(vol, sources),
            'own_libraries': own,
            'horsemen_server': horsemen_server_facts(root, sources),
            'stock_pads': stock_pads,
            'formations': formation_facts(vol, sources),
            'library_triggers': library_trigger_facts(vol, sources),
            'overrun_range': overrun_range(root),
            'grounds': ground_facts(root, sources),
            'flyers': [int(n) for n in re.findall(r'^buildFlyer\(\s*(\d+)', read_text(vol['datvehicle.cs']), re.M)],
            'stock_callbacks': stock_callback_facts(vol, sources)}


def facts_bytes(facts):
    return (json.dumps(facts, sort_keys=True, indent=1, ensure_ascii=True) + '\n').encode('ascii')


class FactsMissing(Exception):
    pass


def vectors_dir():
    """The test vectors' folder: cs_gen_vectors beside cs_gen.py (the release's tools folder), else ../examples/cs_gen
    (the source tree)."""
    p = os.path.join(HERE, 'cs_gen_vectors')
    return p if os.path.isdir(p) else os.path.join(ROOT, 'examples', 'cs_gen')


def load_facts(path=None):
    """--facts FILE; else the facts.json shipped with the test vectors (vectors_dir()), else one beside cs_gen.py;
    else made from the tables, where they are at hand."""
    if path is None:
        for p in (os.path.join(vectors_dir(), 'facts.json'), os.path.join(HERE, 'facts.json')):
            if os.path.isfile(p):
                path = p
                break
    if path is None:
        if not tables_present():
            raise FactsMissing('no facts file: give --facts FILE (facts.json is shipped with the test vectors, '
                               'in the folder cs_gen_vectors beside cs_gen.py)')
        return make_facts()
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def strict_json_loads(text):
    """JSON as a browser's JSON.parse reads it: NaN, Infinity and -Infinity are refused (Python's json accepts them)."""
    def no_constant(name):
        raise ValueError('%s is not JSON' % name)
    return json.loads(text, parse_constant=no_constant)


def read_spec(path):
    """A spec file: UTF-8, with or without the byte order mark Notepad writes (a browser's text reader drops it)."""
    with open(path, encoding='utf-8-sig') as f:
        return strict_json_loads(f.read())


# ======================================================================================================================
# THE LIST OF THE KEYS (keys.json), for a page that draws a form for each kind. make_keys() is pure: it takes the facts and
# gives a plain object. A page needs no port of it: it loads keys.json as it is. The short functions after it, which read
# the list, are written to be ported line for line. The limits are the constants the checks use; test_cs_gen.py tries every
# limit, letter, list and default of the list against check(), so that the two cannot drift apart. The manual, section 29,
# says what each part means.
# ======================================================================================================================

KEYS_FORMAT = 1


def key(name, label, kind_of_value, help_text, **more):
    """One key of the list. Not required, and shown among the first ("basic"), unless more says otherwise."""
    out = {'name': name, 'label': label, 'type': kind_of_value, 'help': help_text, 'required': False, 'level': 'basic'}
    out.update(more)
    return out


def when(name, *values):
    """The key name (its place from the top of the spec, with points between) has one of these values."""
    return {'key': name, 'is': list(values)}


def given(name):
    """The key name is in the spec."""
    return {'key': name, 'given': True}


def among(name, *values):
    """For a key of a row: the key name of the same row, or of a row around it, has one of these values ("row_shown_when")."""
    return {'key': name, 'is': list(values)}


def key_chars():
    """The sets of letters a text may have: [every letter of the set, in words]."""
    plain_set = ''.join(chr(n) for n in range(32, 127))
    names = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz'
    minus = lambda chars, out: ''.join(c for c in chars if c not in out)
    rows = {'plain': [plain_set, 'the letters, digits and signs of an English keyboard, on one line; no accented letters'],
            'lines': [plain_set + '\n', 'the letters, digits and signs of an English keyboard, and line breaks; no accented letters'],
            'no_quotes': [minus(plain_set, '"\\'), 'the letters, digits and signs of an English keyboard but " and \\; no accented letters'],
            'name': [names, 'letters, digits and _'],
            'file': [names + '-.', 'letters, digits and _ - .'],
            'block': [names + '#-.', 'letters, digits and _ - . #'],
            'files': [names + ' ()-.\\', 'letters, digits, spaces and _ - . ( ), with \\ between folders'],
            'folder': [names + ' ()-', 'letters, digits, spaces and _ - ( )'],
            'map': [minus(plain_set, '"\\/:*?<>|'), 'what a file name may have: no " \\ / : * ? < > |'],
            'path': [minus(plain_set, '"'), 'names with / or \\ between them; no "'],
            'path_back': [minus(plain_set, '"/'), 'names with \\ between them; no " and no /'],
            'decimal': ['-.0123456789', 'a number with a point: a - in front if it is below 0, digits, a point and more digits']}
    out = {}
    for k in rows:
        out[k] = {'allowed': rows[k][0], 'words': rows[k][1]}
    return out


def key_lists(facts):
    """The lists a value is chosen from: each value with a label for people, and "for", the values another key must have."""
    def row(value, label, **only):
        out = {'value': value, 'label': label}
        if only:
            out['for'] = only
        return out

    def ids(kind, word):
        return [row(n, facts['names'][kind].get(str(n), '%s %d, no name known' % (word, n))) for n in facts['data'][kind]]

    def words(names):
        return [row(n, n[0].upper() + n[1:].replace('_', ' ')) for n in names]
    planets = sorted_keys(facts['planet_sounds'])
    weathers = sorted_keys(facts['weather_sounds'])
    ps = [row(p, p.capitalize() + ('' if facts['planet_sounds'][p] else ' (plays no sound)')) for p in planets]
    ws = [row(w, w.capitalize()) for w in weathers]
    overrun = mos_overrun_maps(facts)
    kinds_of_map = [['dm_', 'deathmatch'], ['ctf_', 'capture the flag'], ['', 'team map']]
    maps, free_maps, pads, start_pads, spoils = [], [], [], [], []
    for name in sorted_keys(facts['stock_maps']):
        m = facts['stock_maps'][name]
        prefix, word = next(k for k in kinds_of_map if name.lower().startswith(k[0]))
        label = '%s (%s)' % (name[len(prefix):].replace('_', ' '), word)
        maps.append(row(name, label))
        modes = (['capture_and_hold', 'king_of_the_hill'] if mos_pads(m) else []) + (['overrun'] if name in overrun else [])
        if modes:
            free_maps.append(row(name, label, mode=modes))
        for p in mos_pads(m):
            what = 'ammunition' if p['class'].endswith('Ammo') else 'repair' if p['class'].endswith('Heal') else 'repair and ammunition'
            one = row(p['name'], '%s (%s)' % (p['name'], what), stock_map=[name])
            one['x'], one['y'] = p['x'], p['y']
            pads.append(one)
            if name in overrun and math.hypot(p['x'] - m['overrun']['nav'][0], p['y'] - m['overrun']['nav'][1]) < facts['overrun_range']:
                start_pads.append(one)
        for s in m['spoils']:
            spoils.append(row(s, s.split('/', 1)[1].replace('/', ', '), stock_map=[name]))
    ship_names = {92: 'Cybrid Dropship', 111: "Knight's Dropship", 130: 'Terran Dropship', 132: 'Conveyor'}
    colours = ['normal green', 'pale yellow', 'bright yellow', 'bright green', 'gray', 'red', 'italic']   # Dynamix's esf.strings.cs
    news = {'news_net': 'News Net', 'mars_rebel': 'the rebels of Mars', 'cybrid': 'the Cybrids', 'alliance': 'the Alliance',
            'inquisitor': 'the Inquisitor sect', 'machinator': 'the Machinator sect', 'melanie': 'Melanie',
            'imperial_navy': 'the Imperial Navy', 'orbital_guard': 'the Orbital Guard', 'venus_rebel': 'the rebels of Venus',
            'police': 'the Imperial Police', 'provocateur': 'the Provocateur sect', 'dystopian': 'the Dystopian Sno-Men',
            'cardinal_spear': 'Cardinal Spear', 'caanon': 'Caanon (Icehawk)', 'harabec': 'Harabec (Phoenix)'}
    tech = [row(1, 'Cybrid'), row(2, 'Human'), row(3, 'Mixed')]
    return {
        'exes': [row('1004', '1.004, the last patch'), row('1000', '1.000, as it came on the disc')],
        'line_ends': [row('lf', 'LF (short)'), row('crlf', 'CR LF (as Notepad writes them)')],
        'game_types': [row('dm', 'Deathmatch'), row('tdm', 'Team deathmatch'), row('ctf', 'Capture the flag')],
        'teams': words(TEAMS),
        'tracks': [row(t, t) for t in facts['cd_tracks']],
        'planet_sounds': ps,
        'weather_sounds': ws,
        'sounds': sorted(ps + ws, key=lambda r: r['value']),
        'planets': words(MISSION_PLANETS),
        'stores': [row('stash', "The player's own stores")] + words(MISSION_PLANETS),
        'vehicles': ids('vehicle', 'vehicle'),
        'weapons': ids('weapon', 'weapon'),
        'components': ids('component', 'component'),
        'vehicles_all': [row(True, 'Everything'), row(False, 'Nothing'),
                         row('default', "The game's own list, defaultVehicles.cs", items_form=['set_allowed_items'])],
        'items_forms': [row('top_level', 'Once, for the whole server'), row('set_allowed_items', 'Again for each map')],
        'stock_maps': maps,
        'mode_maps': free_maps,
        'pads': pads,
        'start_pads': start_pads,
        'spoils': spoils,
        'player_pods': [row('meteor', 'A fireball')],
        'ways': [row('normal', 'On the spot'), row('pod', 'By drop pod'), row('ship', 'By dropship', game_type=['tdm', 'ctf'])],
        'squad_forms': [row(True, 'A wedge, as the library has it'), row(False, 'No squad: each for himself')] +
                       [row(n, n + ' (%d places)' % facts['formations'][n]) for n in SQUAD_FORMS],
        'ship_lost': [row('for_good', 'Gone for good'), row('next_ship', 'They come with the next ship')],
        'ships': [row(n, ship_names[n]) for n in facts['own_libraries'][RESPAWN_LIB]['ships']],
        'tech': tech,
        'swarm_libraries': [row(SWARM_LIBS[0], 'The centre stays where it is'), row(SWARM_LIBS[1], 'The centre moves')],
        'paintball_forms': [row('minimal', "Short: the library's own settings"), row('full', 'Full: your own settings and texts')],
        'series': [row(s[0], s[0]) for s in NA_SERIES],
        'player_teams': words(CAMPAIGN_TEAMS),
        'races': [row('human_imperial', 'Human, Imperial'), row('human_rebel', 'Human, rebel'), row('cybrid', 'Cybrid')],
        'news_sources': [row(s, news[s][0].upper() + news[s][1:]) for s in NEWS_SOURCES],
        'objective_starts': [row('active', 'Shown from the start'), row('ignore', 'Comes up later, when your code says so')],
        'voices': [row('human', "The human pilot's computer"), row('cybrid', 'The Nexus, for a Cybrid')],
        'modes': [row(m, MOS_TITLE[m]) for m in MOS_MODES],
        'scene_places': [row('own_mission', 'A map of its own, for the scene alone'), row('in_mission', 'Inside a mission of yours')],
        'cameras': [row('path', 'Flies along a camera path'), row('flyby', 'Stands beside an object and turns after it'),
                    row('tower', 'Stands at a place on the map and turns after an object'), row('orbit', 'Looks at an object from outside'),
                    row('dominant', 'Looks over the shoulder of one object at another')],
        'colours': [row('black', 'Black'), row('white', 'White'), row('green', 'Green'), row('own', 'A colour of your own')],
        'actions': [row('guard', 'Drives along a path, or guards an object'), row('attack', 'Attacks'), row('speed', 'Changes its speed'),
                    row('damage', 'Takes damage'), row('animation', 'Starts the movement of a shape'), row('drop_pod', 'Comes down in a drop pod')],
        'speeds': words(CIN_SPEEDS),
        'formations': [row('line', 'In a line, 30 m apart'), row('places', 'At places of your own')],
        'scene_ends': [row('black', 'It ends in black', where=['own_mission']), row('back', 'The cockpit comes back'),
                       row('debrief', 'The mission ends with its debriefing', where=['in_mission'])],
        'colour_codes': [row('<f%d>' % n, colours[n]) for n in range(len(colours))]}


def key_music(**more):
    out = key('music', 'Music', 'list', 'The tracks of the game\'s CD that play in turn.', min_items=1, sample=['Gnash', 'CloudBurst', 'Cyberntx'],
              item={'type': 'choice', 'list': 'tracks', 'any_case': True, 'other_values': True, 'chars': 'no_quotes', 'not_blank': True},
              rule='A track that is not in the list is taken with a warning: it plays only where a changed cdAudioTracks.cs names it.')
    out.update(more)
    return out


def key_planet_sound(**more):
    out = key('planet_sound', 'Sound of the planet', 'choice', 'The sound in the background, by the planet the map is on.',
              list='planet_sounds', sample='mars')
    out.update(more)
    return out


def key_map_name(prefix, **more):
    """A map's name, which is a file name too."""
    out = key('mission_name', 'Name of the map', 'file_name', 'The name of the map, which is also the name of its two files.',
              required=True, chars='name', min_length=1, no_ending=True, sample=prefix + 'My_Map', starts_with=prefix,
              rule='Write it without .cs and .mis, and start it with ' + prefix + '.')
    out.update(more)
    return out


def key_teams(**more):
    out = key('teams', 'Teams', 'list', 'The teams that players can choose.', min_items=2, no_doubles=True, sample=['red', 'blue'],
              item={'type': 'choice', 'list': 'teams'})
    out.update(more)
    return out


def key_path(name, label, help_text, classes, sample, **more):
    """An object of the .mis. classes: the classes it can have, as the editor and the .mis file name them; [] for any."""
    out = {'chars': 'path', 'class': classes, 'starts_with': 'MissionGroup', 'separators': ['/', '\\'], 'sample': sample}
    out.update(more)
    return key(name, label, 'path', help_text, **out)


def key_number(name, label, help_text, low, high, sample, **more):
    out = {'min': low, 'max': high, 'sample': sample}
    out.update(more)
    return key(name, label, 'number', help_text, **out)


def key_date(name, label, help_text, **more):
    out = {'required': True, 'min': 0, 'max': CAMPAIGN_DATE_MAX, 'warn_below': 1000000, 'sample': 28281002,
           'rule': 'The year and four digits more, without a point: 28281002 is shown as 2828.1002. A Cybrid campaign has 7 digits.'}
    out.update(more)
    return key(name, label, 'date', help_text, **out)


def key_file(name, label, help_text, endings, sample, **more):
    """A file, by its name; "" for none."""
    out = {'chars': 'file', 'endings': endings, 'folders': False, 'default': '', 'sample': sample, 'level': 'more'}
    out.update(more)
    if out['default'] is None:                   # "" writes a line of the script, and the key left out writes none
        del out['default']
    return key(name, label, 'file_name', help_text, **out)


def key_pads(shown):
    text = 'All four numbers are given together, or none.'
    out = key('pads', 'Repair and ammunition pads', 'row', 'How much a pad repairs and loads, and how long it rests afterwards.', level='more',
              default_text='the pads work as the game made them', rule=text, keys=[
                  key_number('heal_rate', 'Repair', 'How much a pad repairs at each touch.', 0, BIG, 100, required=True, unit='points'),
                  key_number('ammo_rate', 'Ammunition', 'How much of its ammunition a vehicle gets at each touch.', 0, BIG, 3,
                             required=True, unit='percent'),
                  key_number('pad_wait_time', 'Rest of a pad', 'How long a pad rests after use.', 0, BIG, 45, required=True, unit='seconds'),
                  key_number('zen_wait_time', 'Rest of a zen pad', 'How long a zen pad, which repairs and loads, rests after use.', 0, BIG, 90,
                             required=True, unit='seconds')])
    if shown is not None:
        out['shown_when'] = shown
    return out


def key_overrun():
    """attacker_tech and drop_zones, of overrun_map and of mode_on_stock_map."""
    return [key('attacker_tech', 'Attackers', 'choice', 'Which vehicles attack the base.', list='tech', default=1, sample=1),
            key('drop_zones', 'Where the attackers come from', 'list', 'How often attackers come from each direction, 0 for never.',
                level='more', min_items=8, max_items=8, item={'type': 'number', 'min': 0, 'max': OV_DZ_MAX},
                item_labels=['North', 'North-east', 'East', 'South-east', 'South', 'South-west', 'West', 'North-west'],
                default=[1, 1, 1, 1, 1, 1, 1, 1], sample=[3, 1, 1, 0, 0, 0, 1, 1],
                rule='They count against each other: 3 comes three times as often as 1. With eight zeros the library turns all directions on.')]


def key_base_rows(first):
    """The keys of a base of Capture and Hold after the first, which names its trigger or its pad."""
    return [first,
            key('name', 'Name', 'colour_text', 'The name of the base in the messages to the players.', required=True, chars='no_quotes',
                not_blank=True, sample='Alpha Base'),
            key_number('points', 'Points', 'What the team that holds the base gets each time.', 0, BIG, 10, default=10, unit='points'),
            key_number('seconds_to_hold', 'Time to hold', 'How long the base must be held for each payment.', 1, BIG, 60, default=60,
                       unit='seconds')]


def key_items(name, label, word, default_choice):
    """vehicles, weapons and components of server_config."""
    if default_choice:
        first = key('all', 'At first', 'choice', 'What is allowed before the two lists count.', list='vehicles_all', default=True, sample=True)
    else:
        first = key('all', 'Allow all at first', 'yes_no', 'Whether all are allowed before the two lists count.', default=True, sample=True)
    item = {'type': 'choice', 'list': name}
    return key(name, label, 'row', 'Which ' + word + ' the players may use.', level='more', default_text='all are allowed', keys=[
        first,
        key('on', 'Allow these', 'list', 'The ' + word + ' to allow, when nothing is allowed at first.', item=item, no_doubles=True, default=[],
            sample=[]),
        key('off', 'Forbid these', 'list', 'The ' + word + ' to forbid.', item=item, no_doubles=True, default=[],
            sample=[facts_first_off[name]])], rule='A number stands in one of the two lists only.')


facts_first_off = {'vehicles': 29, 'weapons': 112, 'components': 840}     # samples: Prometheus, and two that stock configs name


def keys_server():
    private_rule = ('When it is off, a 1.004 server looks for the list servers of 1999, and its players freeze for about 30 seconds each '
                    'time, unless master.cs names servers that exist.')
    limit = lambda name, label, text: key_number(name, label, text, 0, BIG, 0, default=0, level='more', rule='0 is no limit.')
    return [
        key('hostname', 'Name of the server', 'text', 'The name players see in the list of servers.', required=True, chars='no_quotes',
            min_length=1, max_length=21, not_blank=True, sample='My Server'),
        key('custom_maps_ok', 'Maps of my own', 'yes_no', 'Allows maps in the list that did not come with the game.', default=False, sample=True),
        key('missions', 'Maps', 'list', 'The maps, in the order they are played, and then again from the first.', required=True, min_items=1,
            sample=['DM_Avalanche', 'DM_Twin_Siege'],
            item={'type': 'choice', 'list': 'stock_maps', 'any_case': True, 'other_values': False, 'chars': 'map',
                  'changes': [{'when': [when('custom_maps_ok', True)], 'other_values': True}]},
            rule='The six CTF maps, WAR_Martian_Standoff and Starsiege_Football need team play.'),
        key('team_play', 'Team play', 'yes_no', 'Whether players fight in teams.', default=False, sample=True),
        key_teams(required=True, shown_when=[when('team_play', True)]),
        key('private', 'Private', 'yes_no', 'Keeps the server off the public lists, for friends or a test.', default=False, sample=True,
            rule=private_rule),
        key('password', 'Password', 'text', 'Players must type it to join.', chars='no_quotes', default='', sample='secret'),
        key_number('max_players', 'Players', 'How many players can be on the server.', 1, BIG, 12, default=16, warn_above=16),
        key_number('time_limit', 'Time for a map', 'How long a map lasts, from the moment the first player drops in.', 0, 1440, 30, default=20,
                   unit='minutes', rule='0 does not mean no limit: the map then lasts a whole day.'),
        key_number('frag_limit', 'Kills that end a map', 'The map ends when one player has this many kills.', 0, BIG, 25, default=0,
                   rule='0 is no limit.'),
        key('drop_in_progress', 'Join during a game', 'yes_no', 'Whether players can join while a game is under way.', default=True, sample=True,
            level='more'),
        key('allow_mixed_tech', 'Mixed technology', 'yes_no', 'Whether human vehicles may carry Cybrid parts, and the other way round.',
            default=True, sample=True, level='more'),
        key('factory_veh_only', 'Factory vehicles only', 'yes_no', 'Whether players may only use the vehicles as the game made them.',
            default=False, sample=False, level='more'),
        key('team_damage', 'Damage to team-mates', 'yes_no', 'Whether shots at a team-mate do full damage.', level='more', sample=False,
            shown_when=[when('exe', '1004')], default_text='nothing is written; a 1.004 server then does nearly no damage to team-mates'),
        limit('mass_limit', 'Heaviest vehicle', 'The most a vehicle may weigh.'),
        limit('combat_value_limit', 'Most combat value', 'The highest combat value a vehicle may have.'),
        limit('team_mass_limit', 'Heaviest team', 'The most the vehicles of a team may weigh together, with team play.'),
        limit('team_combat_value_limit', 'Most combat value of a team',
              'The highest combat value the vehicles of a team may have together, with team play.'),
        key_number('tech_level_limit', 'Highest tech level', 'The highest tech level that is allowed.', 0, 128, 0, default=0, level='more',
                   rule='0 is no limit.'),
        key_number('start_stage', 'First map', 'The map of the list the server starts with, counted from 0.', 0, None, 0, default=0,
                   level='more', max_is_last_of='missions'),
        key('log_file', 'Log', 'file_name', 'A file into which the game writes kills and scores.', level='more', chars='file',
            max_length=LOG_FILE_MAX, endings=['.txt', '.log'], folders=False, default='', sample='my_server_log.txt',
            rule='It holds the names and network addresses of your players: do not pass it on as it is.'),
        key('items_form', 'When the three lists below count', 'choice', 'Whether what is allowed is said once, or again for each map.',
            list='items_forms', default='top_level', sample='set_allowed_items', level='more'),
        key_items('vehicles', 'Vehicles', 'vehicles', True),
        key_items('weapons', 'Weapons', 'weapons', False),
        key_items('components', 'Components', 'components', False)]


def keys_map(facts):
    lib = facts['own_libraries'][RESPAWN_LIB]
    own = lib['settings']
    dm, tdm, ctf = when('game_type', 'dm'), when('game_type', 'tdm'), when('game_type', 'ctf')
    ctf_words = {'max_flag_count': ['Flags to win', 'The flags a team must capture to win.'],
                 'flag_value': ['Points for a flag', 'The points for a captured flag.'],
                 'carrier_value': ['Points for a carrier', 'The points for killing a player who carries a flag.'],
                 'kill_points': ['Points for a kill', 'The points for killing an enemy.'],
                 'death_points': ['Points lost by a death', 'The points a player loses when he is killed.'],
                 'flag_time': ['Time to carry a flag', 'How long a player may carry a flag before it goes home.']}
    ctf_keys = []
    for k in ['max_flag_count', 'flag_value', 'carrier_value', 'kill_points', 'death_points', 'flag_time']:
        one = key_number(k, ctf_words[k][0], ctf_words[k][1], CTF_MIN[k], BIG, CTF_DEFAULTS[k], default=CTF_DEFAULTS[k])
        if k == 'flag_time':
            one['unit'] = 'seconds'
        ctf_keys.append(one)
    setting = lambda name, label, text, low, high, var, **more: key_number(name, label, text, low, high, own[var], default=own[var],
                                                                           level='more', **more)
    ship = 'It counts for groups that come by ship.'
    return [
        key('game_type', 'Game', 'choice', 'What is played on the map.', required=True, list='game_types', sample='dm'),
        key_map_name('DM_', starts_with_only_warned=True,
                     rule='Write it without .cs and .mis. Another beginning is taken with a warning. The name of a map of the game is refused.',
                     changes=[{'when': [tdm], 'starts_with': 'TDM_', 'sample': 'TDM_My_Map'},
                              {'when': [ctf], 'starts_with': 'CTF_', 'sample': 'CTF_My_Map'}]),
        key_teams(min_items=1, default=TEAMS, sample=['blue', 'purple'], changes=[{'when': [when('game_type', 'tdm', 'ctf')], 'min_items': 2}]),
        key_music(default_text='no music'),
        key_planet_sound(default_text='no sound'),
        key('weather_sound', 'Sound of the weather', 'choice', 'A sound of the weather, which plays besides that of the planet.', level='more',
            list='weather_sounds', default_text='no sound', sample='wind'),
        key('ctf', 'Flags and points', 'row', 'The rules of capture the flag.', shown_when=[ctf], keys=ctf_keys,
            default_text='the usual number for each'),
        key_pads([when('game_type', 'dm', 'tdm')]),
        key('ai_respawns', 'Computer vehicles that come back', 'row', 'Brings computer vehicles of the map back after they are destroyed.',
            level='more', default_text='they do not come back',
            rule='The script then needs respawnLib.cs beside it, which comes with this tool. It has not been run in the game yet.', keys=[
                key('groups', 'Groups', 'rows', 'One line for each group of vehicles that comes back.', required=True, min_items=1, keys=[
                    key_path('group', 'Group', 'The group of the map in which the vehicles stand.', ['SimGroup'], 'MissionGroup/AI/red',
                             required=True, unique=True),
                    key('way', 'How they come back', 'choice', 'On the spot, by drop pod or by dropship.', required=True, list='ways',
                        sample='pod', rule='A ship needs a landing place, and there is none in a deathmatch.'),
                    key_path('place', 'Where they come back', 'A marker, or a group of markers of which one is taken by chance.',
                             ['ESNavMarker', 'SimMarker', 'SimDropPoint', 'SimGroup'], 'MissionGroup/AI/landing',
                             may_be_empty=True, words=[RESPAWN_REDROP], default_text='where each stood at the start',
                             rule='In the place of a path you can write the word redrop: they come back at the drop points of their team, as '
                                  'players do. Not for a ship.'),
                    key_path('orders', 'What they guard', 'An object they guard, or a group of markers between which they patrol.', [],
                             'MissionGroup/AI/path', may_be_empty=True, default_text='the place where each stood at the start'),
                    key('squad', 'A squad', 'choice', 'Whether the group is one squad: one leads, the others follow in formation.', level='more',
                        list='squad_forms', other_values=True, chars='name', max_length=CAMPAIGN_NAME_MAX, default=False, sample=True,
                        rule='At most 9 vehicles. In a deathmatch the members are enemies. Give a squad no line in the list of first orders. '
                             'A formation of your own needs a line newFormation() in the script.')]),
                setting('wait', 'Wait', 'How long it takes until a vehicle comes back.', 1, BIG, '$rwn_wait', unit='seconds',
                        rule='It counts for groups that come back on the spot or by pod.'),
                setting('pod_height', 'Height of a pod', 'How high above the ground a pod starts to fall.', RESPAWN_HEIGHT_MIN, RESPAWN_HEIGHT_MAX,
                        '$rwn_podHeight', unit='metres', rule='It counts for groups that come by pod.'),
                key('pod_sound', 'Sound of a pod', 'yes_no', 'Whether everybody hears a meteor at each pod.', default=own['$rwn_podSound'],
                    sample=own['$rwn_podSound'], level='more', rule='It counts for groups that come by pod.'),
                setting('ship_load', 'Vehicles in a ship', 'How many vehicles a ship carries.', 1, lib['ship_load_max'], '$rwn_shipLoad', rule=ship),
                setting('ship_longest', 'Longest wait for a ship', 'After this time a ship comes even if it is not full.', 0, BIG,
                        '$rwn_shipLongest', unit='seconds', rule=ship + ' With 0 it always waits until it is full.'),
                setting('ship_hover', 'Time over the ground', 'How long a ship stays over its place before the vehicles are out.', 1, BIG,
                        '$rwn_shipHover', unit='seconds', rule=ship),
                key('ship_lost', 'A ship that is shot down', 'choice', 'What becomes of the vehicles in a ship that is shot down.',
                    list='ship_lost', default=own['$rwn_shipLost'], sample=own['$rwn_shipLost'], level='more', rule=ship),
                key('ship_jumper', 'One gets out', 'yes_no', 'Whether one of those aboard jumps out of a ship that is shot down high in the air.',
                    default=own['$rwn_shipJumper'] != 0, sample=own['$rwn_shipJumper'] != 0, level='more', rule=ship),
                key('human_ship', 'Ship for humans', 'choice', 'The ship that brings human vehicles.', list='ships', default=own['$rwn_human'],
                    sample=own['$rwn_human'], level='more', rule=ship),
                key('cybrid_ship', 'Ship for Cybrids', 'choice', 'The ship that brings Cybrid vehicles.', list='ships', default=own['$rwn_cybrid'],
                    sample=own['$rwn_cybrid'], level='more', rule=ship)]),
        key('orders', 'First orders', 'rows', 'Where computer vehicles go when the game begins.', level='more', min_items=1,
            default_text='they stand where the map has them', keys=[
                key_path('who', 'Who', 'A computer vehicle, or a group of them.', ['Herc', 'Tank', 'Flyer', 'SimGroup'], 'MissionGroup/AI/guards',
                         required=True, unique=True),
                key_path('to', 'Where to', 'An object they guard, or a group of markers between which they patrol.', [], 'MissionGroup/AI/path',
                         required=True)]),
        key('triggers', 'Texts at triggers', 'rows', 'What everybody reads when a vehicle enters a trigger of the map.', level='more', min_items=1,
            default_text='nothing is said', keys=[
                key('class', 'Script Class', 'text', 'The Script Class that the trigger has in the .mis.', required=True, unique=True, chars='name',
                    min_length=1, max_length=CAMPAIGN_NAME_MAX, sample='myGate',
                    rule='It does not start with a digit or with ID, and is none of the classes of the pads and flags of the game.'),
                key('say', 'Text', 'colour_text', 'The text.', required=True, chars='no_quotes', not_blank=True, sample='Somebody is at the gate.')]),
        key_number('hud_map_offset_x', 'Middle of the overhead map, east', 'The X of the middle of the map view.', -BIG, BIG, 0, default_text='the middle of the ground',
                   unit='metres', together='hud_map_offset_y', level='more', rule='Give both numbers, or none.'),
        key_number('hud_map_offset_y', 'Middle of the overhead map, north', 'The Y of the middle of the map view.', -BIG, BIG, 0, default_text='the middle of the ground',
                   unit='metres', together='hud_map_offset_x', level='more', rule='Give both numbers, or none.'),
        key('player_pods', 'Where a player drops in', 'choice', 'Shows a falling fireball where a player drops in.', level='more',
            list='player_pods', default_text='nothing is shown', sample='meteor',
            rule='The script then needs respawnLib.cs beside it, which comes with this tool. It has not been run in the game yet.'),
        key('allow_deathmatch', 'Also as a deathmatch', 'yes_no', 'Whether a host may start the map as a deathmatch too.', default=False,
            sample=False, level='more', shown_when=[tdm], rule='The map then needs the group DropPointGroup as well.'),
        key('allow_team_play', 'Also with teams', 'yes_no', 'Whether a host may start the map as a team deathmatch too.', default=True,
            sample=True, level='more', shown_when=[dm]),
        key('disable_teams', 'Teams that stay closed', 'list', 'The teams a host cannot open on the screen where he starts a game.',
            level='more', min_items=0, no_doubles=True, item={'type': 'choice', 'list': 'teams'}, sample=['red', 'yellow'],
            default_text='the teams that are not in the list of teams'),
        key('mission_log', 'Start of the map in the log', 'yes_no', 'Writes the start of the map into the log of a server that keeps one.',
            default=False, sample=True, level='more', shown_when=[given('music')])]


def keys_swarm():
    moving = when('library', SWARM_LIBS[1])
    middle = 'CenterPoint is the marker in the middle of the map, right in MissionGroup.'
    return [
        key_map_name('SWARM_', rule='Write it without .cs and .mis, and start it with SWARM_. The name of a map of the game is refused.'),
        key('library', 'Form of the game', 'choice', 'Whether the middle of the game stays or moves.', list='swarm_libraries',
            default=SWARM_LIBS[0], sample=SWARM_LIBS[0], rule='Where it moves, the marker CenterPoint must stand at Y = 0.'),
        key_number('win_score', 'Points to win', 'The points that win the game.', 1, BIG, SWARM_DEFAULTS['win_score'],
                   default=SWARM_DEFAULTS['win_score']),
        key_number('drop_radius', 'Where players drop in', 'How far from CenterPoint players drop in.', 1, BIG, SWARM_DROP_RADIUS[SWARM_LIBS[0]],
                   default=SWARM_DROP_RADIUS[SWARM_LIBS[0]], unit='metres', rule=middle,
                   changes=[{'when': [moving], 'default': SWARM_DROP_RADIUS[SWARM_LIBS[1]], 'sample': SWARM_DROP_RADIUS[SWARM_LIBS[1]]}]),
        key_number('warning_distance', 'Warning', 'How far from CenterPoint the hunted player hears a warning.', 1, BIG,
                   SWARM_DEFAULTS['warning_distance'], default=SWARM_DEFAULTS['warning_distance'], unit='metres',
                   rule='Together with the next number it must be more than the distance at which players drop in.'),
        key_number('warning_buffer', 'From the warning to the end', 'How far past the warning the hunted player is destroyed.', 0, BIG,
                   SWARM_DEFAULTS['warning_buffer'], default=SWARM_DEFAULTS['warning_buffer'], unit='metres'),
        key_number('hud_map_offset_x', 'Middle of the overhead map, east', 'The X of the middle of the map.', -BIG, BIG, 0, default=0,
                   unit='metres', together='hud_map_offset_y', rule='Give both numbers, or none. They are the X and Y of CenterPoint.'),
        key_number('hud_map_offset_y', 'Middle of the overhead map, north', 'The Y of the middle of the map.', -BIG, BIG, 0, default=0,
                   unit='metres', together='hud_map_offset_x', rule='Give both numbers, or none. They are the X and Y of CenterPoint.'),
        key_number('moving_sphere_speed', 'Speed of the middle', 'The most the middle moves along X each time a player drops in.', 0, BIG,
                   SWARM_DEFAULTS['moving_sphere_speed'], default=SWARM_DEFAULTS['moving_sphere_speed'], unit='metres', level='more',
                   shown_when=[moving])]


def keys_mission(in_folder):
    """The keys of campaign_mission; in_folder: as a line of campaign_folder's list, where the tool works out what follows."""
    line = lambda name, label, text, sample, **more: key(name, label, 'text', text, required=True, chars='plain', not_blank=True,
                                                         warn_length=CAMPAIGN_PIECE, sample=sample, **more)
    story = lambda name, label, text, sample: key(name, label, 'long_text', text, required=True, chars='lines', sample=sample,
                                                  warn_length=MISSION_TEXT_USUAL, count_twice='<')
    end = key_date('end_date', 'Date afterwards', 'The date of the campaign after this mission.', sample=28281105)
    if in_folder:
        end['optional_in_last_row'] = True
        end['changes'] = key_date_changes(3583870)
        end['rule'] = 'As the date at the start, and not before the date of the mission before it. The last mission may go without.'
    after = [] if in_folder else [
        key('next_mission', 'Next mission', 'file_name', 'The mission that follows, by its name.', chars='name', max_length=CAMPAIGN_NAME_MAX,
            no_ending=True, default='', sample='mc2', rule='Leave it empty for the last mission. It must not be this mission itself.')]
    rewards = lambda name, label, word: key(name, label, 'rows', 'The ' + word + ' the player gets.', default=[], keys=[
        key('id', label, 'choice', 'Which one it is.', required=True, list=name, sample={'vehicles': 1, 'weapons': 101, 'components': 200}[name]),
        key('planet', 'Where', 'choice', 'The stores that get it.', required=True, list='stores', sample='mars'),
        key_number('count', 'How many', 'How many of it.', 1, MISSION_COUNT_MAX, 2, required=True)])
    return [
        key('name', 'File name', 'file_name', 'The name of the mission\'s files.', required=True, chars='name', min_length=1,
            max_length=CAMPAIGN_NAME_MAX, no_ending=True, unique=True, sample='mc1',
            rule='Write it without .cs and .mis. A name the game itself uses, such as HA1, is refused.'),
        line('title', 'Title', 'The name of the mission on the screen.', 'First Light'),
        line('operation', 'Chapter', 'The part of the campaign, which several missions can share.', 'Operation Dust Road'),
        key('planet', 'Planet', 'choice', 'Where the mission takes place.', required=True, list='planets', sample='mars'),
        line('location', 'Place', 'The place on that planet.', 'Olympus Mons'),
        end,
        line('short_brief', 'In one line', 'What is to be done, in one line.', 'Find the convoy.', may_be_empty=True),
        story('long_brief', 'Briefing', 'What the player reads before the mission.', 'A convoy is late.\nFind it.'),
        story('won_text', 'When it is won', 'What the player reads after a won mission.', 'The convoy is safe.'),
        story('lost_text', 'When it is lost', 'What the player reads after a lost mission.', 'The convoy is gone.'),
        key('objectives', 'Objectives', 'rows', 'What the player must do.', required=True, min_items=1, max_items=MISSION_OBJECTIVES_MAX,
            rule='At least one must be primary: those decide whether the mission is won.', keys=[
                line('short', 'In one line', 'The line in the list of objectives.', 'Reach the convoy'),
                key('long', 'Explanation', 'long_text', 'More about it.', chars='lines', default='', sample='It was last seen in the north.'),
                key('primary', 'Primary', 'yes_no', 'Whether the mission can only be won with it.', default=True, sample=True),
                key('start', 'At the start', 'choice', 'Whether it is in the list from the start.', list='objective_starts', default='active',
                    sample='active', level='more'),
                key_file('picture', 'Picture', 'A picture that is shown with it.', ['.bmp'], 'mc1_obj1.bmp'),
                key('destroy', 'Destroy a group', 'row', 'Completes the objective when every vehicle of a group is destroyed.', level='more',
                    default_text='your own code completes it', rule='Give each objective a group and a Script Class of its own.', keys=[
                        key_path('group', 'Group', 'The group of the vehicles in the map.', ['SimGroup'], 'MissionGroup/Raiders', required=True,
                                 unique=True),
                        key('class', 'Script Class', 'text', 'The Script Class that each vehicle of the group has in the map.', required=True, chars='name', unique=True,
                            min_length=1, max_length=CAMPAIGN_NAME_MAX, sample='Raiders', rule='It must not start with a digit or with ID.')])]),
        key_path('first_nav', 'First nav marker', 'The marker the player is shown the way to at the start.', ['ESNavMarker'],
                 'MissionGroup/NavPoints/NavAlpha', level='more', default_text='none', max_length=MISSION_NAV_MAX),
        key('patrols', 'Patrols', 'rows', 'Groups of vehicles that are sent along a path at the start.', level='more', min_items=1, default_text='none', keys=[
            key_path('group', 'Group', 'The group of the vehicles in the map.', ['SimGroup'], 'MissionGroup/Raiders', required=True, unique=True),
            key_path('path', 'Path', 'The marker, or the group of markers, they go along.', ['SimGroup', 'SimMarker'], 'MissionGroup/RaiderPath',
                     required=True)]),
        key('own_code', 'Your code in a file of its own', 'yes_no', 'Whether the script loads a second file with your own code.', level='more', sample=True,
            default_text='the script has a marked place for your code at its end',
            rule='Yes: the file has the name of the mission with _code.cs behind it, and a function init(). No: there is no place for your code.'),
        key('mis_made', 'The map is made by a tool', 'yes_no', 'Whether another tool makes the map from the same project file.', level='more', default=False,
            sample=False, rule='It changes only the readme.txt of a whole campaign.'),
        key_music(required=True)] + after + [
        key('straight_on', 'Go straight on', 'yes_no', 'Whether the next mission follows at once after the debriefing.', default=False,
            sample=False, level='more'),
        key('drop_points', 'Drop points', 'rows', 'The places among which the player can choose where to begin.', level='more', min_items=0,
            max_items=MISSION_DROPS_MAX, default_text='the player has no choice', keys=[
                key_path('name', 'Drop point', 'The drop point in the map.', ['SimDropPoint'], 'MissionGroup/DropPointGroup1/north', required=True),
                line('desc', 'Text', 'What the player reads when he chooses.', 'North of the ridge')]),
        key('border', 'Edge of the area', 'row', 'Warns a player who goes too far, and then ends the mission.', level='more',
            default_text='no edge', keys=[
                key_path('center', 'Middle', 'The object of the map from which the distance is measured.', [], 'MissionGroup/NavPoints/NavAlpha',
                         required=True),
                key_number('warn_at', 'Warning', 'The distance at which the player is warned.', MISSION_WARN_MIN, MISSION_WARN_MAX, 3800,
                           required=True, unit='metres'),
                key_number('lost_at', 'End', 'The distance at which the mission is lost.', MISSION_LOST_MIN, MISSION_LOST_MAX, 4200, required=True,
                           unit='metres', rule='It must be more than the distance of the warning.'),
                key('voice', 'Voice', 'choice', 'Who speaks the warning.', list='voices', default='human', sample='human')]),
        key('rewards', 'Rewards', 'row', 'What a won mission brings.', level='more', default_text='nothing', rule='Give at least one.', keys=[
            key_number('tech_level', 'Tech level', 'The new tech level of the campaign.', 1, 10, 4, default_text='it stays as it is'),
            rewards('vehicles', 'Vehicles', 'vehicles'), rewards('weapons', 'Weapons', 'weapons'),
            rewards('components', 'Components', 'components'),
            key('pilots', 'Pilots', 'rows', 'The pilots the player can take along afterwards.', default=[], keys=[
                key_number('id', 'Pilot', 'The number of the pilot in the campaign\'s pilot file.', 1, BIG, 1, required=True),
                key('planet', 'Where', 'choice', 'The planet on which he can be chosen.', required=True, list='planets', sample='mars')])]),
        key_file('media', 'Picture or film', 'What is shown beside the briefing.', ['.bmp', '.smk'], 'mc1_brief.bmp',
                 rule='A picture lies beside the mission; the ones that shipped are 235 x 212 pixels with 256 colours.'),
        key_file('sound_vol', 'Sounds', 'A volume with the sounds of this mission.', ['.vol'], 'mc1.vol'),
        key_file('success_wav', 'Sound of a win', 'A sound that plays after a won mission.', ['.wav'], 'mc1_won.wav',
                 rule='It must be in the volume named above.'),
        key_file('end_cinematic_rec', 'Scene of the next chapter', 'A recorded scene that opens the next chapter.', ['.rec'], 'cinMC.rec',
                 default=None, default_text='no scene'),
        key_file('end_cinematic_smk', 'Film of the next chapter', 'A film that opens the next chapter.', ['.smk'], 'cinMC.smk', default=None,
                 default_text='no film')]


def key_date_changes(cybrid_sample):
    """In campaign_folder a date has 7 digits when the player is a Cybrid, else 8."""
    return [{'when': [when('campaign.player_race', 'human_imperial', 'human_rebel')], 'min': 10000000, 'warn_below': 0},
            {'when': [when('campaign.player_race', 'cybrid')], 'min': 1000000, 'max': 9999999, 'warn_below': 0, 'sample': cybrid_sample}]


def key_item_date(text, sample):
    """The date of a news item or an event in campaign_folder. A shorter one is taken with a warning: the oldest of a Cybrid
    campaign are such."""
    return key_date('date', 'Date', text, sample=sample, rule='8 digits, or 7 when the player is a Cybrid.', changes=[
        {'when': [when('campaign.player_race', 'human_imperial', 'human_rebel')], 'not_between': [1000000, 9999999]},
        {'when': [when('campaign.player_race', 'cybrid')], 'max': 9999999, 'sample': 3583858}])


def key_folder():
    return key('folder', 'Folder', 'file_name', 'The folder of the campaign, which the list of campaigns shows as its name.', required=True,
               chars='folder', min_length=1, max_length=CAMPAIGN_NAME_MAX, warn_length=CAMPAIGN_FOLDER_SHIPPED, no_ending=True, sample='My Campaign',
               rule='The name of a campaign that came with the game is refused.')


def key_news(date, **more):
    return key('news', 'News', 'rows', 'The news of the campaign, one line for each.', min_items=1, keys=[
        date,
        key('source', 'From', 'choice', 'Who sends the news.', required=True, list='news_sources', sample='news_net'),
        key('ticker', 'Headline', 'text', 'The line that runs across the screen.', required=True, chars='plain', not_blank=True,
            max_length=NEWS_TICKER_MAX, warn_length=NEWS_TICKER_USUAL, sample='Convoy missing on Mars'),
        key('text', 'Text', 'long_text', 'The news itself.', required=True, chars='lines', not_blank=True, max_length=NEWS_TEXT_MAX,
            warn_length=NEWS_TEXT_USUAL, count_with='signed', sample='A convoy did not arrive.\nNobody knows why.',
            rule='The first line, with who sends it, is written by the tool and counts for the length.'),
        key('signed', 'First line', 'text', 'The first line of the news, empty for none.', chars='plain', level='more', sample='NEWS NET (Mars):',
            default_text='the usual line of the sender')], **more)


def key_events(date, **more):
    return key('events', 'War Timeline', 'rows', 'The events of the past, one line for each.', min_items=1, keys=[
        date,
        key('title', 'Title', 'text', 'The line in the list of events.', required=True, chars='plain', not_blank=True,
            max_length=TIMELINE_TITLE_MAX, warn_length=TIMELINE_TITLE_USUAL, sample='The first convoy'),
        key('text', 'Text', 'long_text', 'The event itself.', required=True, chars='lines', not_blank=True, max_length=TIMELINE_TEXT_MAX,
            warn_length=TIMELINE_TEXT_USUAL, count_twice='<', sample='The first convoy reached Mars.')], **more)


def keys_campaign(in_folder):
    """The keys of campaign_definition; in_folder: those of campaign_folder's "campaign"."""
    scene = key_file('cinematic_rec', 'Opening scene', 'A recorded scene that plays at the start.', ['.rec'], 'cinHA.rec')
    end = key_file('campaign_end_smk', 'Film at the end', 'A film that plays when the campaign is won.', ['.smk'], 'human_finale.smk')
    race = key('player_race', 'The player is', 'choice', 'The side of the player.', list='races', default='human_rebel', sample='human_rebel')
    team = key('player_team', 'Team', 'choice', 'The team of the player.', list='player_teams', default='yellow', sample='yellow', level='more',
               rule='Every known campaign has yellow, and its missions count on it.')
    level = key_number('tech_level', 'Tech level', 'The tech level at the start.', 1, 10, 3, default=3, level='more')
    stores = key('use_planet_inv', 'Stores run out', 'yes_no', 'Whether each planet has its own stores, or endless ones.', default=True,
                 sample=True, level='more')
    pilots = key_file('pilot_file', 'File of the pilots', 'The script with the pilots of the campaign.', ['.cs'], 'DatPilot_hu.cs',
                      chars='files', folders=True, min_length=1, default='DatPilot_hu.cs')
    planets = key_file('inventory_file', 'File of the stores', 'The script with the stores of each planet.', ['.cs'], 'hu_planet_init.cs',
                       chars='files', folders=True, min_length=1, default='hu_planet_init.cs')
    if in_folder:
        cybrid = [when('campaign.player_race', 'cybrid')]
        pilots['changes'] = [{'when': cybrid, 'default': 'DatPilot_cy.cs', 'sample': 'DatPilot_cy.cs'}]
        planets['changes'] = [{'when': cybrid, 'default': 'cy_planet_init.cs', 'sample': 'cy_planet_init.cs'}]
        start = key_date('start_date', 'Date at the start', 'The date of the campaign before the first mission.', changes=key_date_changes(3583860),
                         rule='The year and four digits more, without a point: 8 digits, or 7 when the player is a Cybrid.')
        name = key('name', 'Name', 'text', 'The name of the campaign.', chars='no_quotes', sample='My Campaign', level='more',
                   default_text='the name of the folder')
        return [race, start, name, team, level, stores, pilots, planets, scene, end]
    film = key_file('cinematic_smk', 'Opening film', 'A film that plays at the start.', ['.smk'], 'mission1.smk', default=None,
                    default_text='no film')
    news = lambda name, label, text, file: key_file(name, label, text, ['.ddb'], file, chars='files', folders=True, default=file)
    return [
        key('name', 'Name', 'text', 'The name of the campaign.', required=True, chars='no_quotes', sample='My Campaign'),
        key('cur_mission', 'First mission', 'file_name', 'The mission the campaign starts with.', required=True, chars='name', min_length=1,
            no_ending=True, sample='mc1', rule='Write it without .cs and .mis.'),
        race,
        key_date('cur_date', 'Date at the start', 'The date of the campaign before the first mission.'),
        team, level, stores, pilots, planets,
        news('scan_x', 'File of the news', 'The finished file with the news.', 'scanX.ddb'),
        news('encyclopedia', 'File of the War Timeline', 'The finished file with the timeline.', 'encyclopedia.ddb'),
        key('flush_old_news', 'Forget old news', 'yes_no', 'Takes the news of a campaign played before out of the memory.', default=False,
            sample=True, level='more'),
        scene,
        film,
        end]


def key_seconds(name, label, help_text, low, high, sample, **more):
    """A number that may have a point: seconds with two digits after it."""
    return key_number(name, label, help_text, low, high, sample, **dict({'decimals': 2, 'unit': 'seconds'}, **more))


def key_three(name, label, help_text, low, high, decimals, labels, sample, **more):
    """A list of three numbers."""
    return key(name, label, 'list', help_text, min_items=3, max_items=3, item={'type': 'number', 'min': low, 'max': high, 'decimals': decimals},
               item_labels=labels, sample=sample, **more)


def keys_cinematic():
    at = lambda: key_seconds('at', 'When', 'How long after the start of the shot it happens.', 0, CIN_SECONDS_MAX, 2, default=0,
                             rule='It must not come after the end of the shot. With a camera point the seconds are counted from there.')
    point = lambda: key_number('waypoint', 'From a camera point', 'Counts the seconds from the moment the camera is at this point.', 2, CIN_WAYPOINT_MAX, 2,
                               level='more', default_text='counted from the start of the shot', row_shown_when=[among('camera', 'path')],
                               rule='The points are counted from 1.')
    far = -CIN_FAR, CIN_FAR
    sides = ['To the side', 'Ahead', 'Up']
    only = lambda *cameras: {'row_shown_when': [among('camera', *cameras)]}
    does = lambda *actions: {'required': True, 'row_shown_when': [among('action', *actions)]}
    long_path = lambda *a, **more: key_path(*a, **dict({'max_length': CIN_PATH_MAX}, **more))
    vehicles = ['Herc', 'Tank', 'Flyer', 'SimGroup']
    sound = lambda name, label, text, sample, **more: key_file(name, label, text, ['.wav'], sample, max_length=CIN_FILE_MAX, level='basic', **more)
    return [
        key('where', 'Where it plays', 'choice', 'Whether the scene has a map of its own or is a part of a mission.', required=True,
            list='scene_places', sample='own_mission'),
        key('name', 'Name of the scene', 'file_name', 'The name of the scene, with which the functions of the script begin.', required=True,
            chars='name', min_length=1, max_length=CAMPAIGN_NAME_MAX, no_ending=True, sample='cin_mine',
            rule='Write it without .cs and .mis, with a letter in front. A map of its own has this name for its two files.'),
        key('shots', 'Shots', 'rows', 'The shots, in the order they are shown.', required=True, min_items=1, max_items=CIN_SHOTS_MAX, keys=[
            key('camera', 'Camera', 'choice', 'What the camera does.', required=True, list='cameras', sample='path'),
            key('path', 'Camera path', 'text', 'The name of the Camera Path Rep in the map.', required=True, unique=True, chars='name', min_length=1,
                max_length=CAMPAIGN_NAME_MAX, sample='path1', rule='A letter comes first. Each path can be used once.', **only('path')),
            long_path('object', 'Object', 'The object the camera looks at, or over whose shoulder it looks.', [], 'MissionGroup/scene/herc1', required=True,
                      **only('flyby', 'tower', 'orbit', 'dominant')),
            long_path('other', 'Second object', 'The object it looks at over the shoulder of the first.', [],
                      'MissionGroup/scene/herc2', required=True, **only('dominant')),
            key_three('place', 'Place of the camera', 'Where on the map the camera stands.', far[0], far[1], 3, ['X', 'Y', 'Z'],
                      [-285, 1640, 57.5], required=True, unit='metres', **only('tower')),
            key_three('offset', 'Place beside the object', 'Where the camera stands, measured from the object.', far[0], far[1], 3, sides,
                      [-8, 60, 0], unit='metres', default_text="the game's own place for this camera", **only('flyby', 'dominant')),
            key_number('distance', 'Distance', 'How far from the object the camera is.', 1, 10000, 100, default=20, unit='metres', decimals=3,
                       **only('orbit')),
            key_number('azimuth', 'Side', 'From which side the camera looks, 0 from behind.', -360, 360, 45, default=180, unit='degrees', decimals=3,
                       **only('orbit')),
            key_number('incidence', 'Height', 'How steeply the camera looks down.', -90, 90, 30, default=20, unit='degrees', decimals=3,
                       **only('orbit')),
            key_seconds('seconds', 'Length', 'How long this camera is on.', 1, CIN_SECONDS_MAX, 20, required=True,
                        rule='The fades and the pause of the shot are a part of it.'),
            key_seconds('in', 'Fade in', 'How long the picture takes to come.', 0, CIN_FADE_MAX, 1, default_text='1 second, or a cut after a cut',
                        level='more', rule='0 is a cut. It then needs a cut at the end of the shot before it. The first shot of a map of its own has none.'),
            key_seconds('out', 'Fade out', 'How long the picture takes to go.', 0, CIN_FADE_MAX, 1, default=1, level='more',
                        rule='0 is a cut. The last shot has the fade of the end in its place.'),
            key_seconds('black', 'Pause', 'How long the screen stays dark before the next camera.', 0.1, 3, 0.5, default=0.5, level='more'),
            key('colour', 'Colour of the fade', 'choice', 'The colour into which the shot fades out and the next one fades in.', list='colours',
                default='black', sample='black', level='more'),
            key_three('own_colour', 'Your own colour', 'Red, green and blue, each from 0 to 1.', 0, 1, 2, ['Red', 'Green', 'Blue'], [0.76, 0.59, 0.3],
                      required=True, row_shown_when=[among('colour', 'own')]),
            key('say', 'Sounds', 'rows', 'The voices and sounds of the shot.', default=[], keys=[
                sound('file', 'Sound file', 'The sound file.', 'voice1.wav', required=True, default=None),
                at(), point(),
                key_number('channel', 'Channel', 'The speaker: 2 for the first, 3 for the second.', 2, 3, 2, default=2,
                           rule='A second sound on the same channel waits until the first has ended.')]),
            key('do', 'Actions', 'rows', 'What vehicles and things do in the shot.', default=[], keys=[
                key('action', 'Action', 'choice', 'What happens.', required=True, list='actions', sample='guard'),
                long_path('who', 'Who', 'The vehicle, the group or the thing that does it.', [], 'MissionGroup/tanks', required=True),
                long_path('path', 'Along or beside', 'The group of path markers it drives along, or an object it guards.', [], 'MissionGroup/road2',
                          **does('guard')),
                long_path('target', 'Target', 'The vehicle, group or building it attacks.', [], 'MissionGroup/enemy', **does('attack')),
                key('speed', 'Speed', 'choice', 'How fast it drives from now on.', list='speeds', sample='high', **does('speed')),
                key_number('amount', 'Damage', 'How much damage it takes.', 1, BIG, 5000, rule='The stock cinematics take 4500 to 25000 for a Herc.',
                           **does('damage')),
                long_path('marker', 'Landing place', 'The marker on which the pod comes down.', ['ESNavMarker', 'SimMarker', 'SimDropPoint'],
                          'MissionGroup/landing/spot1', **does('drop_pod')),
                at(), point()]),
            key('points', 'Points of the camera path', 'rows', 'The camera points as they stand in the map, from which the tool reckons the time of the path.',
                level='more', min_items=2, max_items=CIN_POINTS_MAX, default_text='the tool cannot say whether the path is long enough',
                sample=[{'x': 0, 'y': 0, 'z': 90, 'speed': 10}, {'x': 0, 'y': 150, 'z': 95, 'speed': 10}, {'x': 50, 'y': 300, 'z': 95.5, 'speed': 7.5},
                        {'x': 120, 'y': 380, 'z': 92, 'speed': 0.000001}],
                rule='No point may stand on the spot of the one before it.', keys=[
                    key_number('x', 'X', 'How far to the east.', far[0], far[1], 0, required=True, unit='metres', decimals=3),
                    key_number('y', 'Y', 'How far to the north.', far[0], far[1], 0, required=True, unit='metres', decimals=3),
                    key_number('z', 'Z', 'How high.', far[0], far[1], 90, required=True, unit='metres', decimals=3),
                    key_number('speed', 'Speed', 'How fast the camera flies on from here.', 0.000001, 1000, 10, required=True,
                               unit='metres a second', decimals=6, rule='0.000001 holds the camera still.')], **only('path')),
            key('code', 'Lines of your own', 'long_text', 'Lines of script that run when the shot begins.', level='more', chars='lines', not_blank=True,
                default_text='none', sample='setSkyMaterialListTag( 0 );', rule='Each ( and { needs its partner, and each text its closing mark.')]),
        key('groups', 'Groups of vehicles', 'rows', 'Vehicles that drive together.', default=[], keys=[
            long_path('group', 'Group', 'The group of the map in which the vehicles stand.', ['SimGroup'], 'MissionGroup/convoy', required=True, unique=True),
            long_path('leader', 'Leader', 'The vehicle that drives in front.', vehicles[:3], 'MissionGroup/convoy/lead',
                      default_text='each vehicle drives for itself'),
            key('speed', 'Speed', 'choice', 'How fast the group drives.', list='speeds', default='low', sample='low'),
            key('formation', 'Formation', 'choice', 'How the vehicles stand behind the leader.', list='formations', sample='line',
                default_text='no formation', row_shown_when=[{'key': 'leader', 'given': True}]),
            key('places', 'Places', 'rows', 'One place for each vehicle behind the leader.', required=True, min_items=1, max_items=8,
                row_shown_when=[among('formation', 'places')], keys=[
                    key_number('x', 'To the side', 'How far to the side of the leader.', -1000, 1000, 20, required=True, unit='metres'),
                    key_number('y', 'Ahead', 'How far ahead of the leader, below 0 for behind.', -1000, 1000, -20, required=True, unit='metres')]),
            long_path('path', 'Path', 'The group of path markers along which it drives.', ['SimGroup'], 'MissionGroup/road', default_text='it stays where it is'),
            key_number('shot', 'Sets off in shot', 'The shot in which the group sets off.', 1, CIN_SHOTS_MAX, 1, default_text='it is on its way from the start',
                       row_shown_when=[{'key': 'path', 'given': True}]),
            key_seconds('at', 'Sets off after', 'How long after the start of that shot it sets off.', 0, CIN_SECONDS_MAX, 3, default=0,
                        row_shown_when=[{'key': 'shot', 'given': True}])]),
        sound('music', 'Music', 'The sound file that plays from the start of the scene.', 'scene1.wav'),
        key('widescreen', 'Black bars', 'yes_no', 'Whether there are black bars above and below the picture.', default=True, sample=True),
        key('end', 'End', 'row', 'How the scene ends.', keys=[
            key_seconds('fade', 'Last fade', 'How long the last picture takes to go.', 0.25, CIN_FADE_MAX, 2, default=1),
            key('then', 'Afterwards', 'choice', 'What comes after the scene.', list='scene_ends', default='black', sample='back',
                changes=[{'when': [when('where', 'in_mission')], 'default': 'back',
                          'rule': 'With the debriefing, the primary objectives decide whether the mission is won.'}])]),
        key('stars', 'Stars', 'yes_no', 'Whether the stars are seen.', level='more', default_text='as the map has them', sample=False,
            shown_when=[when('where', 'own_mission')]),
        key('preload', 'Ground to load first', 'list', 'Blocks of the ground that are loaded before the scene starts.', level='more', min_items=1,
            default_text='nothing is loaded first', item={'type': 'file_name', 'chars': 'block', 'endings': ['.dtb'], 'folders': False,
                                                         'max_length': CIN_FILE_MAX},
            sample=['cin_ha.ted#2.dtb'], shown_when=[when('where', 'own_mission')])]


def make_keys(facts):
    """keys.json: every key of every kind, for a page that draws a form."""
    king = [when('mode', 'king_of_the_hill')]
    cnh = [when('mode', 'capture_and_hold')]
    ovr = [when('mode', 'overrun')]
    on_map = lambda name, label, text, which, sample, **more: key(name, label, 'choice', text, list=which, any_case=True, sample=sample, **more)
    title = key('mission_name', 'Title of the map', 'colour_text', 'The title players read above the rules.', required=True, chars='no_quotes',
                not_blank=True, sample='My Overrun Map')
    base = 'MissionGroup\\Bases\\Alpha'
    tests = [{'x': -1200, 'y': 800}, {'x': 1400, 'y': 900}, {'x': 1300, 'y': -1100}, {'x': -1250, 'y': -1000}]
    point = lambda name, label, text: key(name, label, 'row', text, required=True, keys=[
        key(k, w, 'number', t, required=True, as_text=True, chars='decimal', unit=u, sample=s) for k, w, t, u, s in
        [['x', 'X', 'How far to the east.', 'metres', '-191.844'], ['y', 'Y', 'How far to the north.', 'metres', '968.682'],
         ['z', 'Z', 'How high.', 'metres', '76'], ['rot', 'Turned by', 'Which way the vehicle looks.', 'degrees', '90']]])
    no_track_twice = key_music(default_text='no music', no_doubles=True)
    town = lambda name, label, text, sample: key(name, label, 'file_name', text, required=True, chars='name', min_length=1, no_ending=True,
                                                 sample=sample, rule='Write it without .cs and .mis. The name of a map of the game is refused.')
    tries = ' It has not been run in the game yet.'
    kinds = [
        ['server_config', 'server', 'Dedicated server', 'The settings of a server of your own: its name, its maps and its rules.', keys_server()],
        ['map_script', 'map', 'Multiplayer map', 'The script of a map for deathmatch, team deathmatch or capture the flag.', keys_map(facts)],
        ['mode_on_stock_map', 'mode', 'A game mode on a map of the game',
         'Capture and Hold, King of the Hill or Overrun on a map that came with the game.' + tries, [
             key('mode', 'Game', 'choice', 'What is played.', required=True, list='modes', sample='capture_and_hold'),
             on_map('stock_map', 'Map', 'The map of the game that is used.', 'mode_maps', 'DM_Avalanche', required=True),
             key_map_name('CnH_', rule='Write it without .cs and .mis. It is the name under which you save the copy of the map.',
                          changes=[{'when': king, 'starts_with': 'KOTH_', 'sample': 'KOTH_My_Map'},
                                   {'when': ovr, 'starts_with': 'OV_', 'sample': 'OV_My_Map'}]),
             key('bases', 'Bases', 'rows', 'The pads of the map that become bases.', required=True, min_items=1, shown_when=cnh,
                 keys=key_base_rows(on_map('pad', 'Pad', 'The pad that becomes the base.', 'pads', 'YellowZen', required=True, unique=True)) + [
                     key('spoils', 'What goes with it', 'list', 'Turrets and nav markers that go to the team that holds the base.', level='more',
                         item={'type': 'choice', 'list': 'spoils', 'any_case': True}, default=[],
                         sample=['MissionGroup/yellowBase/NavYellow'])]),
             key('team_play', 'Team play', 'yes_no', 'Whether players fight in teams.', default=False, sample=True, shown_when=king),
             key_teams(shown_when=[when('mode', 'capture_and_hold', 'king_of_the_hill')],
                       default_text='the usual two of the game, or the two the map has drop points for'),
             on_map('throne', 'Throne', 'The pad on which a player becomes King.', 'pads', 'YellowZen', shown_when=king,
                    default_text='the pad nearest the middle of the map'),
             key_number('king_range', 'Reach of the throne', 'How far from the throne the King loses his crown.', MOS_WARN_LEAST, BIG,
                        MOS_KING_RANGE, default=MOS_KING_RANGE, unit='metres', shown_when=king, level='more'),
             key_number('warn_range', 'Warning', 'How far from the throne the King is warned.', MOS_WARN_LEAST, BIG, MOS_WARN_RANGE,
                        default=MOS_WARN_RANGE, unit='metres', shown_when=king, level='more', rule='It must be less than the reach of the throne.'),
             on_map('start_pad', 'Pad that starts the game', 'The pad a player drives onto to start the attack.', 'start_pads', 'PurpleZen',
                    shown_when=ovr, default_text='the pad nearest the purple base')] + [
             dict(k, shown_when=ovr) for k in key_overrun()] + [
             key_music(default_text='the music of the map', level='more'),
             key_planet_sound(default_text='the sound of the map', level='more')]],
        ['cnh_map', 'mode', 'Capture and Hold map', 'The script of a map on which teams hold bases for points.', [
            key_map_name('CnH_'),
            key('bases', 'Bases', 'rows', 'One line for each trigger of the map that is a base.', required=True, min_items=1,
                keys=key_base_rows(key_path('trigger', 'Trigger', 'The trigger of the base.', ['SimTrigger'], base + '\\trigger', required=True,
                                            unique=True, chars='path_back', separators=['\\'], script_class='Capture')) + [
                    key('spoils', 'What goes with it', 'list', 'Objects that go to the team that holds the base.', level='more', default=[],
                        sample=[base + '\\nav'], item={'type': 'path', 'chars': 'path_back', 'class': ['Turret', 'ESNavMarker'],
                                                       'starts_with': 'MissionGroup', 'separators': ['\\']})]),
            key_teams(default=CNH_TEAMS),
            key_music(default_text='no music'),
            key_planet_sound(default_text='no sound'),
            key('weather_sounds', 'Sounds of the weather', 'list', 'Sounds that play besides that of the planet.', level='more', min_items=1,
                no_doubles=True, item={'type': 'choice', 'list': 'weather_sounds'}, sample=['storm'], default_text='no sound'),
            key('allow_deathmatch', 'Also as a deathmatch', 'yes_no', 'Whether a host may start the map as a deathmatch too.', default=True,
                sample=True, level='more')]],
        ['overrun_map', 'mode', 'Overrun map', 'The script of a map on which the players defend a base against computer vehicles.',
         [title] + key_overrun() + [
             key_music(default_text='no music'), key_planet_sound(default_text='no sound'),
             key('weather_sound', 'Sound of the weather', 'choice', 'A sound of the weather, which plays besides that of the planet.',
                 level='more', list='weather_sounds', default_text='no sound', sample='wind')]],
        ['overrun_convoy_map', 'mode', 'Overrun Convoy map', 'The script of a map on which the players guard a convoy on its way.', [
            dict(title, sample='My Convoy'),
            key('attacker_tech', 'Attackers', 'choice', 'Which vehicles attack the convoy.', list='tech', default=1, sample=1),
            key('convoy_tech', 'Convoy', 'choice', 'Which vehicles the convoy has.', list='tech', default=2, sample=2),
            key_music(required=True), key_planet_sound(default_text='no sound'),
            key_number('ai_to_human_ratio', 'Attackers for each player', 'How many attackers there are for each player.', 0, BIG, 2, default=2,
                       level='more'),
            key_number('extra_ai', 'More attackers', 'How many attackers come on top of that.', 0, BIG, 3, default=3, level='more',
                       rule='The two numbers must not both be 0.'),
            key('rocks', 'Rocks', 'list', 'The shapes of rocks that are set down at random round the start.', level='more', default=[],
                sample=['xMarsrock1.dts'], item={'type': 'file_name', 'chars': 'name', 'endings': ['.dts'], 'folders': False})]],
        ['swarm_map', 'mode', 'Swarm map', 'The script of a map on which everybody hunts one player.', keys_swarm()],
        ['hunter_map', 'mode', 'Hunter map', 'The script of a map on which players gather flags and carry them to the middle.', [
            key_map_name('HUNT_'),
            key_planet_sound(required=True), key_music(required=True),
            key_teams(default=TEAMS),
            key('greed_enabled', 'Greed', 'yes_no', 'Whether a player can only score with several flags at once.', default=False, sample=True),
            key('hoard_enabled', 'Hoard', 'yes_no', 'Whether there is a time near the end when nobody can score.', default=False, sample=True),
            key_pads(None)]],
        ['paintball_map', 'mode', 'Paintball map', 'The script of a map on which the first hit destroys a vehicle.', [
            key_map_name('PB_'),
            key('form', 'Form', 'choice', 'Whether the script has settings and texts of its own.', list='paintball_forms', default='minimal',
                sample='full'),
            key_music(required=True, shown_when=[when('form', 'full')]),
            key('team_play', 'Team play', 'yes_no', 'Whether players fight in teams.', default=False, sample=False, shown_when=[when('form', 'full')]),
            key('game_info', 'Text about the map', 'yes_no', 'Whether the screen Game Info shows a text of this map.', default=True, sample=True,
                shown_when=[when('form', 'full')])] + [
            key(name, label, 'colour_text', text, chars='no_quotes', not_blank=True, sample=sample, default_text=usual,
                shown_when=[when('form', 'full'), when('game_info', True)]) for name, label, text, sample, usual in [
                    ['mission_title', 'Title in that text', 'The name of the map in that text.', 'My Map', 'the name after PB_'],
                    ['mission_creator', 'Maker in that text', 'Who made the map.', 'My Name', 'the author'],
                    ['download_info', 'Where to get it', 'Where players can get the map.', 'Ask me for it.', 'nothing']]]],
        ['nasherc_map', 'mode', 'NASHERC race track', 'The script of a race track for the game of NASHERC.', [
            key('series', 'Series', 'choice', 'The series, which decides which vehicles may race.', list='series', default='Winston Cup',
                sample='Winston Cup'),
            key_map_name('RACE_WC_', name='file_name', sample='RACE_WC_My_Track', rule='Write it without .cs and .mis. Its beginning follows the series.',
                         changes=[{'when': [when('series', s[0])], 'starts_with': 'RACE_' + s[1] + '_', 'sample': 'RACE_' + s[1] + '_My_Track'}
                                  for s in NA_SERIES[1:]]),
            key('track_name', 'Name of the track', 'colour_text', 'The name of the track as players read it.', required=True, chars='no_quotes',
                not_blank=True, sample='My Speedway'),
            point('checkpoint1', 'First checkpoint', 'Where a racer who is destroyed comes back after the first checkpoint.'),
            point('checkpoint2', 'Second checkpoint', 'Where a racer who is destroyed comes back after the second checkpoint.'),
            key('sounds', 'Sounds', 'list', 'The sound of the planet, of the weather, or both.', min_items=1, max_items=2, no_doubles=True,
                item={'type': 'choice', 'list': 'sounds'}, sample=['desert', 'wind'], default_text='no sound',
                rule='Two sounds are one of a planet and one of the weather.'),
            no_track_twice,
            key('mission_creator', 'Maker', 'colour_text', 'Who made the track, as players read it.', chars='no_quotes', min_length=1,
                sample='My Name', default_text='the author', level='more'),
            key('download_message', 'A word more', 'colour_text', 'A text after the one that says where the tracks can be found.', chars='no_quotes',
                not_blank=True, sample='Ask me for more tracks.', default_text='nothing', level='more')]],
        ['mercs_sandd_map', 'mode', 'Seek and Destroy map (Mercenaries, Inc.)', 'The script of a map for the mod Mercenaries, Inc.', [
            town('map_name', 'Name of the map', 'The name of the map, which is also the name of its two files.', 'MI_My_Map'),
            town('lobby', 'Lobby', 'The map of the mod to which the server goes back afterwards.', 'MercsIncMarsA'),
            key('location', 'Place', 'text', 'The place, as players read it.', required=True, chars='no_quotes', not_blank=True, sample='Mars, Gamma Sector'),
            key('location_comment', 'Note', 'text', 'A note in the script, for you alone.', chars='plain', sample='DM_Fear_in_Isolation, night',
                default_text='no note', level='more'),
            key_number('min_distance', 'Nearest enemy', 'How near to the first player the enemies may stand.', 1, BIG, MERCS_MIN_DEFAULT,
                       default=MERCS_MIN_DEFAULT, unit='metres', rule='It must be less than the next number, or the server hangs.'),
            key_number('max_distance', 'Farthest enemy', 'How far from the first player the enemies may stand.', 1, BIG, MERCS_MAX_DEFAULT,
                       default=MERCS_MAX_DEFAULT, unit='metres'),
            key_planet_sound(default_text='no sound')]],
        ['four_horsemen', 'server', "More maps for Rock's Four Horsemen",
         "The places of the bases on more maps, for the server files of Rock's Four Horsemen." + tries, [
             key('maps', 'Maps', 'rows', 'One line for each map.', required=True, min_items=1, keys=[
                 key('mission', 'Map', 'file_name', 'The map, by its name.', required=True, chars='map', min_length=1, no_ending=True,
                     unique=True, sample='DM_My_Map', rule='Write it without .mis, as in the list of the server.'),
                 key('bases', 'Bases', 'rows', 'The places of the bases, far apart.', required=True, min_items=2, max_items=4, sample=tests,
                     rule='Four are best. No two may be the same.', keys=[
                         key_number('x', 'X', 'How far to the east.', -FH_FAR, FH_FAR, -1200, required=True, unit='metres'),
                         key_number('y', 'Y', 'How far to the north.', -FH_FAR, FH_FAR, 800, required=True, unit='metres')])])]],
        ['campaign_folder', 'campaign', 'A whole campaign', 'All the scripts of a campaign for one player, with its missions, news and timeline.', [
            key_folder(),
            key('campaign', 'The campaign', 'row', 'What counts for the whole campaign.', required=True, keys=keys_campaign(True)),
            key('missions', 'Missions', 'rows', 'The missions, in the order they are played.', required=True, min_items=1, keys=keys_mission(True)),
            key_news(key_item_date('The day of the news.', 28281001),
                     default_text='no news', rule='At least one must not be later than the date at the start.'),
            key_events(key_item_date('The day of the event.', 28271001),
                       default_text='no timeline', rule='At least one must not be later than the date at the start.')]],
        ['campaign_mission', 'campaign', 'A mission of a campaign', 'The script of a mission with its briefing and objectives, for you to finish.',
         keys_mission(False)],
        ['campaign_news', 'campaign', 'News of a campaign', 'The file scanX.cs with the news of a campaign.',
         [key_folder(), key_news(key_date('date', 'Date', 'The day of the news.'), required=True)]],
        ['campaign_timeline', 'campaign', 'War Timeline of a campaign', 'The file encyclopedia.cs with the events of a campaign.',
         [key_folder(), key_events(key_date('date', 'Date', 'The day of the event.'), required=True)]],
        ['campaign_definition', 'campaign', 'Definition of a campaign', 'The file campaign.cs, with which a campaign begins.', keys_campaign(False)],
        [CIN_KIND, 'campaign', 'Cinematic', 'A scene the game plays by itself, made from a list of shots.' + tries, keys_cinematic()]]
    out = {'keys_format': KEYS_FORMAT, 'terms': TERMS, 'chars': key_chars(), 'lists': key_lists(facts), 'kinds': []}
    for name, group, label, makes, keys in kinds:
        out['kinds'].append({'kind': name, 'group': group, 'title': label, 'makes': makes, 'keys': keys})
    out['lists']['kinds'] = [{'value': k['kind'], 'label': k['title']} for k in out['kinds']]
    out['common'] = [
        key('kind', 'What to make', 'choice', 'What the tool makes.', required=True, list='kinds', sample='map_script'),
        key('author', 'Your name', 'text', 'Your name or handle, which stands at the top of the script.', required=True, chars='plain',
            min_length=1, sample='My Name'),
        key('exe', 'Version of the game', 'choice', 'The version of the game the script is for.', list='exes', default='1004', sample='1004',
            level='more'),
        key('line_end', 'Line ends', 'choice', 'How the lines of the file end.', list='line_ends', default='lf', sample='lf', level='more')]
    return out


def keys_bytes(keys):
    return (json.dumps(keys, sort_keys=True, indent=1, ensure_ascii=True) + '\n').encode('ascii')


# ---- reading the list (pure; port these line for line) ----

def keys_of(doc, kind):
    """The keys of a spec of that kind, in the order of a form: those every kind has, then the kind's own."""
    out = []
    i = 0
    while i < len(doc['common']):
        out.append(doc['common'][i])
        i += 1
    i = 0
    while i < len(doc['kinds']):
        if doc['kinds'][i]['kind'] == kind:
            j = 0
            while j < len(doc['kinds'][i]['keys']):
                out.append(doc['kinds'][i]['keys'][j])
                j += 1
        i += 1
    return out


def key_value(fields, spec, place):
    """The value at a place of the spec ("campaign.player_race"), or the default of its key when it is not given, else None."""
    parts = place.split('.')
    i = 0
    while i < len(parts):
        field = None
        j = 0
        while j < len(fields):
            if fields[j]['name'] == parts[i]:
                field = fields[j]
            j += 1
        if is_obj(spec) and parts[i] in spec:
            spec = spec[parts[i]]
        elif i == len(parts) - 1 and field is not None:
            return get(field, 'default', None)
        else:
            spec = None
        if field is not None:
            fields = get(field, 'keys', [])
        i += 1
    return spec


def key_holds(fields, spec, conditions):
    """True when all the conditions hold ("shown_when", or a change's "when"). fields: keys_of() of the spec's kind."""
    i = 0
    while i < len(conditions):
        v = key_value(fields, spec, conditions[i]['key'])
        if 'given' in conditions[i]:
            if not (conditions[i]['key'] in spec):
                return False
        elif not contains(conditions[i]['is'], v):
            return False
        i += 1
    return True


def key_now(fields, spec, field):
    """The key as it is for this spec: a copy of field with the changes that hold laid over it, or None when it is not shown."""
    if not key_holds(fields, spec, get(field, 'shown_when', [])):
        return None
    out = {}
    for k in field:
        out[k] = field[k]
    changes = get(field, 'changes', [])
    i = 0
    while i < len(changes):
        if key_holds(fields, spec, changes[i]['when']):
            for k in changes[i]:
                if k != 'when':
                    out[k] = changes[i][k]
        i += 1
    return out


def key_rows(doc, spec, name):
    """The rows of a list that can be chosen for this spec: those without "for", and those whose "for" holds."""
    out = []
    rows = doc['lists'][name]
    i = 0
    while i < len(rows):
        ok = True
        if 'for' in rows[i]:
            for k in rows[i]['for']:
                if not contains(rows[i]['for'][k], key_value(keys_of(doc, spec['kind']), spec, k)):
                    ok = False
        if ok:
            out.append(rows[i])
        i += 1
    return out


def key_offered(rows, v):
    """The value is one of the rows', written the same."""
    i = 0
    while i < len(rows):
        if rows[i]['value'] == v and is_bool(rows[i]['value']) == is_bool(v):
            return True
        i += 1
    return False


def key_in_row(rows, field):
    """For a key of a row: False when its "row_shown_when" does not hold. rows: [the keys of a row, the row] from the outermost to the
    row the key stands in. A condition names a key of that row or of a row around it; the nearest counts."""
    conditions = get(field, 'row_shown_when', [])
    i = 0
    while i < len(conditions):
        k = len(rows) - 1
        while k >= 0:
            j = 0
            while j < len(rows[k][0]):
                if rows[k][0][j]['name'] == conditions[i]['key']:
                    if not key_holds(rows[k][0], rows[k][1], [conditions[i]]):
                        return False
                    k = 0
                j += 1
            k -= 1
        i += 1
    return True


def key_row(doc, spec, rows, field, start, all_keys):
    """An example of one row of field, for a button "Add a row". start: the keys already chosen, which stay as they are. rows: as in
    key_in_row(), without this row."""
    fields = keys_of(doc, spec['kind'])
    row = {}
    for k in start:
        row[k] = start[k]
    here = rows + [[field['keys'], row]]
    i = 0
    while i < len(field['keys']):
        now = key_now(fields, spec, field['keys'][i])
        if now is not None and not (now['name'] in row) and key_in_row(here, now) and (all_keys or now['required']):
            row[now['name']] = key_sample(doc, spec, here, now, all_keys)
        i += 1
    return row


def key_sample(doc, spec, rows, field, all_keys):
    """An example value for a key, for a form's button "Example". field: from key_now(). rows: as in key_in_row(); [] at the top of a
    spec. all_keys: give the keys that may be left out too. A row, and a list of rows, without a sample of its own is made of the
    samples of its keys."""
    if 'keys' in field and not ('sample' in field):
        row = key_row(doc, spec, rows, field, {}, all_keys)
        return [row] if field['type'] == 'rows' else row
    v = field['sample']
    one = field
    if 'item' in field:
        one = field['item']
    if not ('list' in one) or get(one, 'other_values', False):
        return v
    # a sample that does not fit the rest of the spec (a pad of another map) gives way to the first values that do
    rows = key_rows(doc, spec, one['list'])
    if 'item' in field:
        out = []
        i = 0
        while i < len(v):
            if key_offered(rows, v[i]):
                out.append(v[i])
            i += 1
        i = 0
        while len(out) == 0 and len(v) > 0 and i < len(rows):
            out.append(rows[i]['value'])
            i += 1
        return out
    # no row fits yet, as long as the key the list hangs on is not chosen (the pads, before there is a map): the sample stays
    if len(rows) == 0 or key_offered(rows, v):
        return v
    return rows[0]['value']


def sample_spec(doc, start, all_keys):
    """A whole example. start: a spec with "kind" and any keys already chosen, which stay as they are."""
    spec = {}
    for k in start:
        spec[k] = start[k]
    fields = keys_of(doc, spec['kind'])
    i = 0
    while i < len(fields):
        if not (fields[i]['name'] in spec):
            now = key_now(fields, spec, fields[i])
            if now is not None and (all_keys or now['required']):
                spec[now['name']] = key_sample(doc, spec, [], now, all_keys)
        i += 1
    return spec


# ======================================================================================================================
# PART 3: THE VECTORS AND THE GATE
# ======================================================================================================================

A = 'cs_gen vectors'
VECTORS = [
    # ---- server configs that build ----
    ('s01_minimal', {'kind': 'server_config', 'author': A, 'hostname': 'My Server', 'missions': ['DM_Avalanche']},
     'server config, every default; one stage'),
    ('s02_all_keys_tdm', {'kind': 'server_config', 'author': A, 'exe': '1004', 'line_end': 'lf', 'hostname': 'TDM Night',
                          'password': 'pw', 'max_players': 12, 'frag_limit': 25, 'time_limit': 30, 'mass_limit': 100,
                          'combat_value_limit': 3000, 'team_mass_limit': 400, 'team_combat_value_limit': 9000,
                          'tech_level_limit': 128, 'team_play': True, 'teams': ['red', 'blue'], 'drop_in_progress': False,
                          'allow_mixed_tech': False, 'factory_veh_only': True, 'team_damage': False, 'private': True,
                          'missions': ['DM_Avalanche', 'DM_Terran_conquest', 'DM_Lunacy'], 'start_stage': 2,
                          'items_form': 'top_level',
                          'vehicles': {'all': False, 'on': [20, 30, 2], 'off': []},
                          'weapons': {'all': True, 'on': [], 'off': [112, 113]},
                          'components': {'all': True, 'off': [840, 914]}},
     'server config, most keys, team play, private, stock case variant of a map name, top-level item lists with names'),
    ('s03_set_allowed_items', {'kind': 'server_config', 'author': A, 'hostname': 'Per-map lists', 'missions': ['DM_Impact', 'DM_Moonstrike'],
                               'items_form': 'set_allowed_items', 'vehicles': {'all': 'default', 'off': [29]},
                               'components': {'all': True, 'off': [875]}, 'weapons': {'all': True, 'on': [3]}},
     'server config, the community setAllowedItems() form with exec("defaultVehicles.cs") and per-id lines'),
    ('s04_ctf_crlf', {'kind': 'server_config', 'author': A, 'line_end': 'crlf', 'hostname': 'CTF', 'team_play': True,
                      'teams': ['blue', 'purple'], 'missions': ['CTF_Balance_of_Power', 'CTF_Winter_Wasteland'],
                      'team_damage': True},
     'server config for the stock CTF maps, CR LF line ends, team damage on'),
    ('s05_custom_maps', {'kind': 'server_config', 'author': A, 'hostname': 'Custom', 'missions': ['DM_Avalanche', 'DM_My_Map'],
                         'custom_maps_ok': True},
     'server config with a map that is not stock: builds, with a warning'),
    ('s06_exe1000_vehicles_off', {'kind': 'server_config', 'author': A, 'exe': '1000', 'hostname': 'Old',
                                  'missions': ['DM_Lunacy'], 'vehicles': {'all': False, 'on': [30]}},
     'server config for retail 1.000 with allowVehicle(all, FALSE): builds, with a warning'),
    ('s07_warnings', {'kind': 'server_config', 'author': A, 'exe': '1000', 'hostname': 'Warnings', 'max_players': 20,
                      'time_limit': 0, 'team_play': True, 'teams': ['red', 'yellow'],
                      'missions': ['CTF_Balance_of_Power', 'WAR_Martian_Standoff'], 'items_form': 'set_allowed_items',
                      'vehicles': {'all': 'default', 'on': [150, 20]}, 'components': {'all': False, 'on': [840, 875]}},
     'server config: more than 16 players and a CTF map whose fixed teams the config does not allow (warnings), '
     'time limit 0 (none, stock Server_WAR.cs), setAllowedItems() and "default" vehicles on retail 1.000 (warnings), vehicle 150 (no name '
     'in the stock configs), components switched on by id'),
    ('s08_log_file', {'kind': 'server_config', 'author': A, 'hostname': 'League Night', 'private': True, 'log_file': 'my_server_log.txt',
                      'missions': ['DM_Avalanche']},
     'server config with the game\'s mission log on: $missionLogFile, and what the log holds in the head'),
    ('s09_team_maps_without_team_play', {'kind': 'server_config', 'author': A, 'hostname': 'My Maps', 'custom_maps_ok': True,
                                         'log_file': '', 'missions': ['CTF_Friends', 'tdm_Yard', 'My_Arena'],
                                         'weapons': {'all': True, 'on': [101]}},
     'maps of one\'s own that are team maps by their names, on a server without team play (warnings); an empty log_file: no log; '
     'an "on" that changes nothing (warning)'),
    ('s10_custom_ctf_teams', {'kind': 'server_config', 'author': A, 'exe': '1000', 'hostname': 'My Flags', 'custom_maps_ok': True,
                              'log_file': 'League-2.LOG', 'team_play': True, 'teams': ['red', 'blue'],
                              'missions': ['CTF_Friends', 'TDM_Yard'], 'vehicles': {'all': False},
                              'weapons': {'all': False, 'on': []}, 'components': {'all': False, 'on': [840]}},
     'a capture the flag map of one\'s own on a server for red and blue (warning; none for the TDM_ map); nothing allowed at all '
     '(warnings); a log, on retail 1.000, where the server does not stand still (no such warning)'),
    # ---- map scripts that build ----
    ('m01_dm_minimal', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_My_Map'},
     'deathmatch map, every default: no music, no sounds (no onMissionLoad, no onMissionStart)'),
    ('m02_dm_full', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Ice_Pads',
                     'teams': ['red', 'yellow'], 'music': ['Gnash', 'Cloudburst', 'Cyberntx'], 'planet_sound': 'ice',
                     'weather_sound': 'avalanche',
                     'pads': {'heal_rate': 100, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 90}},
     'deathmatch map with music, weather and planet sounds and the stock pads'),
    ('m03_tdm', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_Two_Sides', 'teams': ['red', 'blue'],
                 'music': ['Purge', 'Newtech', 'SS4', 'SS3'], 'planet_sound': 'mars'},
     'team deathmatch map, four tracks'),
    ('m04_ctf_defaults', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'CTF_My_Flags',
                          'teams': ['blue', 'purple'], 'music': ['SS3', 'Gnash'], 'planet_sound': 'ice', 'weather_sound': 'wind',
                          'mission_log': True},
     'capture the flag map, the template\'s flag values, disable lines the opposite of AllowTeam (the stock maps\' form), '
     'the mission log kept'),
    ('m05_ctf_values_crlf', {'kind': 'map_script', 'author': A, 'line_end': 'crlf', 'exe': '1000', 'game_type': 'ctf',
                             'mission_name': 'CTF_Four_Teams', 'disable_teams': ['red', 'blue', 'yellow', 'purple'],
                             'ctf': {'max_flag_count': 8, 'flag_value': 5, 'carrier_value': 2, 'kill_points': 1,
                                     'death_points': 0, 'flag_time': 120}},
     'capture the flag map, CTF_Template.cs\'s team lines unedited (four AllowTeam and four disableTeam true: a '
     'dedicated server allows the four teams, the Create Game screen closes all four; a warning), own flag values, CR LF'),
    ('m06_whole_numbers', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Float_Form',
                           'pads': {'heal_rate': 100.0, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 9e1}},
     'whole numbers given as 100.0 and 90.0 (in the spec 9e1): written 100 and 90'),
    ('m07_tdm_disable', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_Five_Tracks',
                         'teams': ['red', 'blue'], 'disable_teams': ['yellow', 'purple'],
                         'music': ['Cyberntx', 'SS1', 'Newtech', 'Yougot', 'Mechsoul']},
     'team deathmatch map (TeamPlay true; AllowDeathmatch false, the default: no deathmatch in the Create Game '
     'menu) with disable lines and five tracks (community TDM_Buzzbum.cs names these five)'),
    ('m08_dm_city_form', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Two_Colours',
                          'teams': ['red', 'blue'], 'disable_teams': ['yellow', 'purple'], 'music': ['Gnash']},
     'deathmatch map with the disable lines of stock DM_City_on_the_Edge.cs and one track'),
    ('m09_tdm_allow_dm', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'DM_Either_Way',
                          'allow_deathmatch': True},
     'team deathmatch map that may also be started as a deathmatch (AllowDeathmatch true, as DM_Template.cs keeps '
     'it), all four teams; the head says the .mis then needs MissionGroup\\DropPointGroup'),
    ('m10_tdm_no_dm', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_Team_Only',
                       'teams': ['red', 'blue'], 'allow_deathmatch': False},
     'team deathmatch map, allow_deathmatch false given (the default: no deathmatch drop points, as community '
     'TDM_Balance_of_Power.cs)'),
    ('m11_dm_only', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Only_Here',
                     'allow_team_play': False},
     'deathmatch-only map (AllowTeamPlay false, as community Night_Time.cs: "DeathMatch only for this map")'),
    ('m12_dm_team_play_on', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Both_Ways',
                             'allow_team_play': True},
     'deathmatch map, allow_team_play true given (the default, DM_Template.cs\'s "Do not edit" line)'),
    ('m13_tdm_respawns', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_They_Return',
                          'teams': ['yellow', 'purple'], 'planet_sound': 'titan', 'player_pods': 'meteor',
                          'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/walkers', 'way': 'normal'},
                                                     {'group': 'MissionGroup/AI/droppers', 'way': 'pod',
                                                      'place': 'MissionGroup/AI/podMarkers', 'orders': 'MissionGroup/AI/path 1'},
                                                     {'group': 'MissionGroup/AI/riders', 'way': 'ship',
                                                      'place': 'MissionGroup/AI/landing', 'orders': ''}],
                                          'wait': 90, 'pod_height': 2000, 'pod_sound': True, 'ship_load': 6, 'ship_longest': 0,
                                          'ship_hover': 30, 'ship_lost': 'next_ship', 'ship_jumper': False, 'human_ship': 132, 'cybrid_ship': 111}},
     'team deathmatch map whose computer vehicles come back in the three ways, every setting of respawnLib.cs changed, and the '
     'fireball where a player drops in'),
    ('m14_ctf_respawns_crlf', {'kind': 'map_script', 'author': A, 'line_end': 'crlf', 'game_type': 'ctf',
                               'mission_name': 'CTF_They_Return', 'teams': ['red', 'blue'], 'ctf': {'max_flag_count': 4},
                               'player_pods': 'meteor',
                               'ai_respawns': {'groups': [{'group': 'MissionGroup\\AI\\red', 'way': 'ship',
                                                           'place': 'MissionGroup\\AI\\redLanding',
                                                           'orders': 'MissionGroup\\redBase'},
                                                          {'group': 'MissionGroup/AI/blue', 'way': 'pod', 'place': ''}],
                                               'wait': 60, 'pod_sound': False, 'ship_load': 4, 'ship_lost': 'for_good',
                                               'ship_jumper': True, 'human_ship': 130.0}},
     'capture the flag map with computer vehicles that come back: the line that keeps CTFstdLib.cs\'s count of a team right, '
     'CTFstdLib.cs\'s two callbacks copied, settings given as the library has them (not written), paths with \\, the flag limit '
     '4 of CTF_Template.cs, CR LF'),
    ('m15_dm_player_pods', {'kind': 'map_script', 'author': A, 'exe': '1000', 'game_type': 'dm', 'mission_name': 'DM_Fireballs',
                            'player_pods': 'meteor'},
     'deathmatch map for retail 1.000 with the fireball where a player drops in, and nothing else of respawnLib.cs'),
    ('m16_ship_warnings', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_Either_Way',
                           'allow_deathmatch': True,
                           'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'ship',
                                                       'orders': 'missiongroup\\ai\\red\\path'}], 'wait': 45,
                                           'pod_height': 100}},
     'a ship with no landing place, in a map that may also be started as a deathmatch, where pods take its place; orders that '
     'name something inside the group of vehicles (warnings)'),
    ('m17_ship_only_warnings', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_Ships_Only',
                                'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'ship',
                                                            'place': 'MissionGroup/AI/landing'}], 'wait': 45, 'pod_sound': True}},
     'ships only: wait and pod_sound change nothing (warnings)'),
    ('m18_dm_respawns_warnings', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Same_Spot',
                                  'music': ['SS3'],
                                  'pads': {'heal_rate': 100, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 90},
                                  'ai_respawns': {'groups': [{'group': 'MissionGroup/AI', 'way': 'normal'}], 'ship_load': 8,
                                                  'pod_height': 10000}},
     'deathmatch map with stock pads and computer vehicles that simply stand there again: settings for ships and pods change '
     'nothing (warnings)'),
    ('m19_ship_carries_one', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_One_By_One',
                              'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'ship',
                                                          'place': 'MissionGroup/AI/landing'}], 'ship_load': 1.0}},
     'a ship that carries one vehicle: no warning about the size of the group, and a line of its own in the head'),
    ('m20_name_of_another_type', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'DM_Old_Arena',
                                  'planet_sound': 'titan'},
     'a capture the flag map with the name of a deathmatch map (warning); a planet whose function plays no sound (warning)'),
    ('m21_name_without_prefix', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'Night_Arena',
                                 'planet_sound': 'temperate', 'weather_sound': 'storm'},
     'a deathmatch map whose name names no game type, as the community\'s Night_Time (warning); an empty planet function (warning)'),
    ('m22_tdm_without_prefix', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'CTF_Yard'},
     'a team deathmatch map with the name of a capture the flag map: TDM_ or DM_ is meant (warning)'),
    ('m23_silent_planet_ice', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Under_Jupiter',
                               'planet_sound': 'europa'},
     'a planet whose function is empty and for which the game has no other sound: the ice sounds are suggested (warning)'),
    # ---- refusals ----
    ('m24_tdm_redrop_squads', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_They_Follow', 'allow_deathmatch': True,
                               'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'normal', 'place': 'redrop', 'squad': True,
                                                           'orders': 'MissionGroup/AI/path'},
                                                          {'group': 'MissionGroup\\AI\\blue', 'way': 'pod', 'place': 'redrop', 'squad': 'Pickup'},
                                                          {'group': 'MissionGroup/AI/riders', 'way': 'ship', 'place': 'MissionGroup/AI/landing',
                                                           'squad': 'myWedge'},
                                                          {'group': 'MissionGroup/AI/guards', 'way': 'pod', 'place': '', 'squad': False}]}},
     'computer vehicles that come back at the drop points of their team, and three squads: the library\'s formation, one with seven places, one '
     'the author must make'),
    ('m25_dm_redrop_squad', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Enemies_All', 'allow_team_play': False,
                             'ai_respawns': {'groups': [{'group': 'MissionGroup/AI', 'way': 'normal', 'place': 'redrop', 'squad': 'SingleFile'}]}},
     'a deathmatch with a squad, whose members are enemies (a warning)'),
    ('m26_orders_triggers_map', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_On_Patrol', 'teams': ['red', 'blue'],
                                 'planet_sound': 'mars', 'hud_map_offset_x': -1400, 'hud_map_offset_y': 2400.0,
                                 'orders': [{'who': 'MissionGroup/AI/walkers', 'to': 'MissionGroup/AI/path'},
                                            {'who': 'MissionGroup\\AI\\guards\\one', 'to': 'MissionGroup\\RedBase'}],
                                 'triggers': [{'class': 'northGate', 'say': '<F2>Somebody is at the north gate.'}, {'class': 'cave', 'say': 'It\'s dark.'}],
                                 'ai_respawns': {'groups': [{'group': 'missiongroup\\ai\\walkers', 'way': 'pod', 'orders': 'MissionGroup/AI/path'},
                                                            {'group': 'MissionGroup/AI/guards', 'way': 'normal'}]}},
     'first orders, texts at two triggers and the middle of the map view, beside computer vehicles that come back'),
    ('m27_ctf_orders_only_crlf', {'kind': 'map_script', 'author': A, 'line_end': 'crlf', 'game_type': 'ctf', 'mission_name': 'CTF_Watched',
                                  'teams': ['blue', 'purple'], 'orders': [{'who': 'MissionGroup/BlueBase/guard', 'to': 'MissionGroup/BlueBase/blueFlag'}]},
     'capture the flag with one order: initGlobalVars() stays the first line; CR LF line ends'),
    ('m28_dm_triggers_only', {'kind': 'map_script', 'author': A, 'exe': '1000', 'game_type': 'dm', 'mission_name': 'DM_Whispers',
                              'triggers': [{'class': '_pit', 'say': 'A step too far.'}]}, 'a text at a trigger and nothing else: no onMissionStart()'),
    ('r01_not_object', ['kind', 'map_script'], 'refused: the spec is not an object'),
    ('r02_no_kind', {'author': A}, 'refused: no kind'),
    ('r03_kind_case', {'kind': 'Map_Script', 'author': A}, 'refused: kind in the wrong case'),
    ('r04_unknown_key', {'kind': 'server_config', 'author': A, 'hostname': 'X', 'missions': ['DM_Lunacy'], 'hostName': 'Y',
                         'mission_name': 'DM_X'},
     'refused: an unknown key, and a key of the other kind'),
    ('r05_hostname_22', {'kind': 'server_config', 'author': A, 'hostname': '1234567890123456789012', 'missions': ['DM_Lunacy']},
     'refused: a host name of 22 characters'),
    ('r06_text_forms', {'kind': 'server_config', 'author': 'two\nlines', 'hostname': 'say "hi"', 'password': 'a\\b',
                        'missions': ['DM_Lunacy'], 'line_end': 'CRLF', 'exe': 1004},
     'refused: author not on one line, " and \\ in quoted text, line_end case, exe as a number'),
    ('r07_numbers', {'kind': 'server_config', 'author': A, 'hostname': 'N', 'missions': ['DM_Lunacy'], 'max_players': 0,
                     'time_limit': 1441, 'frag_limit': -1, 'tech_level_limit': 129, 'mass_limit': 1000000, 'start_stage': 1,
                     'team_mass_limit': 2.5, 'combat_value_limit': True, 'team_play': 'yes'},
     'refused: numbers out of range, a fraction, a bool for a number, text for a bool, a start stage past the list'),
    ('r08_missions', {'kind': 'server_config', 'author': A, 'hostname': 'M',
                      'missions': ['DM_Nowhere', 'CTF_Winter_Wasteland', '', 'DM_Lunacy.mis', 'a"b', 'multiplayer/DM_Lunacy',
                                   3]},
     'refused: an unknown map without custom_maps_ok, a team map on a deathmatch server, an empty name, a name with '
     '.mis, a name with a quote, a name with a folder, a number'),
    ('r09_teams', {'kind': 'server_config', 'author': A, 'hostname': 'T', 'team_play': True, 'teams': ['Red', 'green', 'blue', 'blue'],
                   'missions': ['DM_Lunacy']},
     'refused: team case, an unknown team, a team twice'),
    ('r10_teams_needed', {'kind': 'server_config', 'author': A, 'hostname': 'T', 'team_play': True, 'missions': ['DM_Lunacy']},
     'refused: team play without teams'),
    ('r11_team_damage_1000', {'kind': 'server_config', 'author': A, 'exe': '1000', 'hostname': 'T', 'missions': ['DM_Lunacy'],
                              'team_damage': False},
     'refused: TeamDamage on retail 1.000'),
    ('r12_items', {'kind': 'server_config', 'author': A, 'hostname': 'I', 'missions': ['DM_Lunacy'],
                   'vehicles': {'all': 'default', 'on': [999, 30, 30], 'some': 1}, 'weapons': {'all': 'yes', 'off': [101.5]},
                   'components': {'on': [840], 'off': [840]}},
     'refused: "default" outside setAllowedItems, an id the data do not define, an id twice, a fraction, an unknown key'),
    ('r13_teams_without_play', {'kind': 'server_config', 'author': A, 'hostname': 'T', 'missions': ['DM_Lunacy'], 'teams': ['red', 'blue']},
     'refused: teams on a deathmatch server'),
    ('r14_map_names', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'ctf_'},
     'refused: a name that is only the prefix'),
    ('r15_stock_name', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'dm_avalanche'},
     'refused: the name of a stock map (any case)'),
    ('r16_name_chars', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM My Map'},
     'refused: a space in the mission name'),
    ('r17_map_options', {'kind': 'map_script', 'author': A, 'game_type': 'DM', 'mission_name': 'DM_X', 'teams': [],
                         'music': ['gnash', 'Nope'], 'planet_sound': 'Ice', 'weather_sound': 'rain'},
     'refused: game type case, track case, unknown track, sound case, unknown weather'),
    ('r18_tdm_ctf_teams', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_One', 'teams': ['red'],
                           'disable_teams': ['blue'], 'ctf': {'max_flag_count': 4}},
     'refused: one team for a team map, ctf outside CTF (disable_teams is accepted for tdm)'),
    ('r19_pads', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_Pads',
                  'pads': {'heal_rate': 100, 'ammo_rate': -3, 'pad_wait_time': 45, 'extra': 1}},
     'refused: a pad value missing, a negative value, an unknown pad key'),
    ('r20_ctf_values', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'CTF_V', 'pads': {},
                        'music': ['SS1'], 'ctf': {'max_flag_count': 0, 'flag_time': 0, 'flag_value': 1000000}},
     'refused: pads on CTF, flag counts and times out of range (one track is accepted)'),
    ('r21_no_author', {'kind': 'map_script', 'author': '', 'game_type': 'dm', 'mission_name': 'DM_A'},
     'refused: an empty author'),
    ('r22_mission_log', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_A', 'mission_log': True},
     'refused: mission_log without music'),
    ('r23_null_team_play', {'kind': 'server_config', 'author': A, 'hostname': 'Null', 'team_play': 'yes',
                            'teams': ['red', 'blue'], 'missions': ['CTF_Winter_Wasteland']},
     'refused: team_play neither true nor false; teams are then checked as given and the team map is not refused '
     '(a port compares with === true / === false)'),
    ('r24_big_ids', {'kind': 'server_config', 'author': A, 'hostname': 'Big', 'missions': ['DM_Lunacy'],
                     'vehicles': {'on': [1e21, 9007199254740993, 12345678901234567890, 30, 30.0]}},
     'refused: ids JavaScript reads or prints differently (1e21, past 2^53): the messages name the place, not the number'),
    ('r25_server_types', {'kind': 'server_config', 'hostname': 5, 'exe': 'caf\u00e9', 'items_form': 5, 'team_play': True,
                          'teams': 'red', 'vehicles': {'all': 'x', 'on': 3}, 'weapons': [101], 'components': {'all': 0},
                          '\u00e9': 1},
     'refused: no author, no missions, a number for text, a choice that is not plain text, a number for a choice, '
     'teams not a list, an item list not an object, wrong "all" values, ids not a list, a key that is not plain text'),
    ('r26_server_empty', {'kind': 'server_config', 'author': A, 'hostname': '', 'missions': [], 'max_players': 20,
                          'line_end': 'cr'},
     'refused: an empty host name, an empty mission list, an unknown line end (and the warning for more than 16 players)'),
    ('r27_map_types', {'kind': 'map_script', 'author': A, 'mission_name': 5, 'teams': 'red', 'music': [],
                       'pads': 5, 'ctf': [], 'disable_teams': ['red', 'red']},
     'refused: no game type, a number for the name, teams not a list, no tracks, pads and ctf not objects, a colour twice'),
    ('r28_dm_prefix', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_'},
     'refused: a deathmatch map named by the prefix alone'),
    ('r29_tdm_prefix', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_'},
     'refused: a team deathmatch map named by the prefix alone'),
    ('r30_allow_deathmatch_outside_tdm', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_A',
                                          'allow_deathmatch': True},
     'refused: allow_deathmatch on a deathmatch map (only tdm takes it)'),
    ('r31_allow_team_play_outside_dm', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'CTF_A',
                                        'allow_team_play': False},
     'refused: allow_team_play on a capture the flag map (only dm takes it)'),
    ('r32_allow_not_bool', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A',
                            'allow_deathmatch': 'yes'},
     'refused: allow_deathmatch neither true nor false'),
    ('r33_respawns_types', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A',
                            'player_pods': 'inside', 'ai_respawns': ['MissionGroup/AI/red']},
     'refused: a player inside the pod; ai_respawns not an object'),
    ('r34_respawns_values', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A',
                             'player_pods': 'Meteor',
                             'ai_respawns': {'wait': 0, 'pod_height': 99, 'pod_sound': 'yes', 'ship_load': 9, 'ship_longest': -1,
                                             'ship_hover': 2.5, 'ship_lost': 'for good', 'ship_jumper': 1, 'human_ship': 18, 'cybrid_ship': '92',
                                             'group': 'MissionGroup/AI/red'}},
     'refused: player_pods in the wrong case, no groups, every setting out of its range or of the wrong type, an unknown key'),
    ('r35_respawns_groups', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'CTF_A',
                             'ai_respawns': {'groups': ['MissionGroup/AI/red', {},
                                                        {'group': 'MissionGroup/AI/red', 'way': 'Pod', 'place': 5, 'leader': 'x'},
                                                        {'group': 'missiongroup\\ai\\RED', 'way': 'pod', 'orders': 'AI/path'},
                                                        {'group': 'MissionGroup//AI', 'way': 'fly',
                                                         'place': 'MissionGroup\\AI\\red'},
                                                        {'group': 'MissionGroup/AI/blue', 'way': 'pod',
                                                         'orders': 'MissionGroup/AI/blue'}]}},
     'refused: an item not an object, no group and no way, a way in the wrong case and an unknown one, a place not text, an '
     'unknown key, a group named twice (any case, / or \\), a path not from MissionGroup, an empty name in a path, a place and '
     'orders that are a group of vehicles of the list'),
    ('r36_ship_in_deathmatch', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_A',
                                'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'ship',
                                                            'place': 'MissionGroup/AI/landing'}]}},
     'refused: a ship in a deathmatch'),
    ('r37_no_respawn_group', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A', 'player_pods': True,
                              'ai_respawns': {'groups': []}},
     'refused: an empty list of groups, player_pods not text'),
    ('r38_no_file_name', {'kind': 'server_config', 'author': A, 'hostname': 'M', 'custom_maps_ok': True,
                          'missions': ['DM_Lunacy', 'DM:A*?']},
     'refused: a map name with characters no file name can have'),
    ('r39_log_file_folder', {'kind': 'server_config', 'author': A, 'hostname': 'L', 'missions': ['DM_Lunacy'], 'log_file': 'logs/a.txt'},
     'refused: a log in a folder'),
    ('r40_log_file_device', {'kind': 'server_config', 'author': A, 'hostname': 'L', 'missions': ['DM_Lunacy'], 'log_file': 'Con.txt'},
     'refused: a log with a name Windows keeps for a device'),
    ('r41_log_file_of_the_game', {'kind': 'server_config', 'author': A, 'hostname': 'L', 'missions': ['DM_Lunacy'],
                                  'log_file': 'Console.log'},
     'refused: a log with the name of the game\'s own'),
    ('r42_blank_and_bare', {'kind': 'server_config', 'author': A, 'hostname': '   ', 'missions': ['CTF_', 'dm_'], 'custom_maps_ok': True,
                            'log_file': 5},
     'refused: a host name of spaces only, stages that are only a prefix, a log that is no text'),
    ('r43_bad_characters', {'kind': 'server_config', 'author': '\u201cMe\u201d', 'hostname': 'J\u00f6rg\u2019s', 'password': 'a\tb',
                            'log_file': 'log\x07.txt', 'custom_maps_ok': True,
                            'missions': ['DM_\u00c9t\u00e9', 'The seventh map with a smile \U0001f600', 'DM_\u0416']},
     'refused: characters that are not plain ASCII, each named with its place: a curly quotation mark, a letter with two dots, a tab, a '
     'control character, an accented letter, one that takes two places of a JavaScript string, one of another alphabet'),
    ('r44_empty_name', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': ''}, 'refused: an empty map name'),
    ('r45_name_of_a_library', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'dmSTDlib'},
     'refused: the name of a script that maps load'),
    ('r47_redrop_and_squad', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A',
                              'ai_respawns': {'groups': [{'group': 'MissionGroup/a', 'way': 'ship', 'place': 'redrop', 'squad': 'delta'},
                                                         {'group': 'MissionGroup/b', 'way': 'pod', 'place': 'reDrop', 'squad': ''},
                                                         {'group': 'MissionGroup/c', 'way': 'pod', 'orders': 'redrop', 'squad': 'my wedge'},
                                                         {'group': 'MissionGroup/d', 'way': 'pod', 'squad': 1}]}},
     'refused: a ship at a drop point, redrop in another case or in the place of the orders, squads that are no formation\'s name'),
    ('r48_squad_with_an_order', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A',
                                 'orders': [{'who': 'missiongroup\\AI\\red', 'to': 'MissionGroup/p'}, {'who': 'MissionGroup/AI/red/one', 'to': 'MissionGroup/p'},
                                            {'who': 'MissionGroup/AI/reds', 'to': 'MissionGroup/p'}, {'who': 'MissionGroup/AI', 'to': 'MissionGroup/p'}],
                                 'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'pod', 'squad': True}]}},
     'refused: a first order for a squad, for one of its vehicles and for the group round it; the group with the longer name may have one'),
    ('r49_orders_triggers', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'CTF_A', 'hud_map_offset_x': 1.5,
                             'orders': ['MissionGroup/a', {}, {'who': 'a', 'to': '@b', 'x': 1}, {'who': 'MissionGroup/a', 'to': 'MissionGroup/b'},
                                        {'who': 'missiongroup\\A', 'to': 'MissionGroup/c'}],
                             'triggers': [5, {}, {'class': 'BlueFlagTrigger', 'say': 'a "b"'}, {'class': 'zenheal', 'say': ''},
                                          {'class': '1st', 'say': 'caf\u00e9'}, {'class': 'gate', 'say': 'a'}, {'class': 'GATE', 'say': 5, 'who': 'a'}]},
     'refused: orders without a path or twice for one, triggers with a class of the game or twice with one, texts a script cannot hold, half a place'),
    ('r50_empty_lists', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_A', 'orders': [], 'triggers': {},
                         'hud_map_offset_y': 0}, 'refused: no order in the list, triggers that are no list, half a place'),
    ('r46_name_of_a_device', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'NUL'},
     'refused: a name Windows keeps for a device'),
]


# ---- each kind's VECTORS += [...] between its marks ----
# ==== kind overrun_map: start ====
VECTORS += [
    ('ov01_minimal', {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_My_Map', 'music': ['Purge']},
     'Overrun map, every default but one track: Cybrid attackers, all eight drop zones 1, no sound'),
    ('ov02_full', {'kind': 'overrun_map', 'author': A, 'exe': '1000', 'line_end': 'lf', 'mission_name': 'OV_Every_Key',
                   'attacker_tech': 2, 'drop_zones': [0, 0, 1, 3, 6, 3, 1, 0], 'music': ['Mechsoul', 'Purge', 'Terror'],
                   'planet_sound': 'temperate', 'weather_sound': 'storm'},
     'Overrun map, every key: human attackers, the drop zones and music of OV_EaglesNest.cs, a weather sound before '
     'the planet\'s'),
    ('ov03_crlf', {'kind': 'overrun_map', 'author': A, 'line_end': 'crlf', 'mission_name': 'Venus, the last stand',
                   'attacker_tech': 3, 'music': ['Watching', 'Cyberntx', 'Cloudburst'], 'planet_sound': 'venus'},
     'Overrun map, CR LF line ends, mixed attackers, a title that is free text, OV_Venus.cs\'s music'),
    ('ov04_wind_alone', {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_Hideout', 'weather_sound': 'wind',
                         'music': ['Purge', 'NewTech', 'YouGot'], 'drop_zones': [0, 3, 0, 0, 0, 3, 0, 0]},
     'Overrun map with a weather sound alone (OV_Rebel_Hideaway.cs), track names in another case, two drop zones '
     '(OV_Becks_Last_Stand.cs)'),
    ('ov07_ss2', {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_Anvil_Form', 'music': ['SS2', 'Purge']},
     'Overrun map naming "SS2" as OV_Anvil.cs does: builds, with the warning that stock 1.004 does not register it'),
    ('ov06_no_music', {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_Quiet'},
     'Overrun map with no music: onMissionLoad() without cdAudioCycle, the form of OV_DullWR.cs'),
    ('ov05_no_drop_zone', {'kind': 'overrun_map', 'author': A, 'mission_name': 'OV_Nowhere', 'music': ['SS3'],
                           'drop_zones': [0, 0, 0, 0, 0, 0, 0, 0]},
     'Overrun map with all eight drop zones 0: builds, with a warning (the library turns them all back on)'),
    ('ovr01_no_name', {'kind': 'overrun_map', 'author': A},
     'refused: an Overrun map without mission_name'),
    ('ovr02_values', {'kind': 'overrun_map', 'author': A, 'mission_name': 'say "hi"', 'attacker_tech': 4,
                      'drop_zones': [1, 1, 1], 'music': [], 'planet_sound': 'Venus', 'weather_sound': 'rain'},
     'refused: a quote in the title, an attacker tech past 3, three drop zones, no tracks, a sound in the wrong case, '
     'an unknown weather sound'),
    ('ovr03_items', {'kind': 'overrun_map', 'author': A, 'mission_name': '', 'attacker_tech': 0,
                     'drop_zones': [1, -1, 2.5, True, 100000, '1', 1, 1], 'music': ['SS2', 'NewTech', 3]},
     'refused: an empty title, attacker tech 0, drop zones negative, a fraction, a bool, too big and text, a track the '
     'stock 1.004 cdAudioTracks.cs does not register (OV_Anvil.cs\'s "SS2") and a number for a track'),
    ('ovr04_types', {'kind': 'overrun_map', 'author': A, 'mission_name': 5, 'game_type': 'dm', 'drop_zones': 'all',
                     'music': 'Gnash', 'attacker_tech': '1'},
     'refused: a number for the title, a key of map_script, drop zones and music not lists, text for the tech'),
    ('ovr05_plain', {'kind': 'overrun_map', 'author': A, 'mission_name': 'caf\u00e9'},
     'refused: a title that is not plain ASCII'),
    ('ovr06_blank_title', {'kind': 'overrun_map', 'author': A, 'mission_name': '   ', 'music': ['Purge']},
     'refused: a title of spaces only (setRules() would show a blank map name)'),
]
# ==== kind overrun_map: end ====

# ==== kind swarm_map: start ====
VECTORS += [
    ('sw01_minimal', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_My_Tag'},
     'swarm map, every default: swarmStdLib.cs and its own values; the map offset 0 and 0, with a warning'),
    ('sw02_full_moving', {'kind': 'swarm_map', 'author': A, 'exe': '1000', 'line_end': 'lf', 'mission_name': 'SWARM_Rolling',
                          'library': 'movingSwarmStdLib.cs', 'win_score': 100, 'drop_radius': 450,
                          'warning_distance': 800, 'warning_buffer': 0, 'moving_sphere_speed': 0,
                          'hud_map_offset_x': -2576, 'hud_map_offset_y': 2111},
     'swarm map, every key: movingSwarmStdLib.cs with the values it writes only when given, a buffer of 0 and a '
     'speed of 0, for retail 1.000; warned that the library\'s "800m" message is fixed text and that it sets the '
     'centre\'s Y to 0'),
    ('sw03_kick_the_can_crlf', {'kind': 'swarm_map', 'author': A, 'line_end': 'crlf', 'mission_name': 'SWARM_Kick_Can',
                                'library': 'swarmStdLib.cs', 'win_score': 150, 'drop_radius': 400, 'warning_distance': 550,
                                'warning_buffer': 250, 'hud_map_offset_x': -1203, 'hud_map_offset_y': 5493},
     'swarm map with the values of SWARM Kick the Can.cs (its offsets rounded), CR LF'),
    ('sw04_titan_run', {'kind': 'swarm_map', 'author': A, 'mission_name': 'swarm_titan_run2',
                        'library': 'movingSwarmStdLib.cs', 'win_score': 150, 'moving_sphere_speed': 100,
                        'hud_map_offset_x': 0, 'hud_map_offset_y': 0},
     'swarm map in the form of SWARM Titan Run.cs: movingSwarmStdLib.cs, $winScore and $movingSphereSpeed only; '
     'the prefix in lower case; warned that the library sets the centre\'s Y to 0'),
    ('swr01_prefix', {'kind': 'swarm_map', 'author': A, 'mission_name': 'DM_Tag', 'hud_map_offset_x': 0,
                      'hud_map_offset_y': 0},
     'refused: a swarm map whose name does not start SWARM_'),
    ('swr02_spaces', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM Kick the Can',
                      'hud_map_offset_x': 0, 'hud_map_offset_y': 0},
     'refused: spaces in the name (the community maps\' file names have them; this tool takes letters, digits and _)'),
    ('swr03_stock_name', {'kind': 'swarm_map', 'author': A, 'mission_name': 'dm_impact', 'game_type': 'dm',
                          'hud_map_offset_x': 0, 'hud_map_offset_y': 0},
     'refused: the name of a stock map, and a key of another kind'),
    ('swr04_numbers', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_N', 'library': 'SwarmStdLib.cs',
                       'win_score': 0, 'drop_radius': 0, 'warning_distance': 0, 'warning_buffer': -1,
                       'hud_map_offset_x': 161.497, 'hud_map_offset_y': 1000000},
     'refused: library case, numbers out of range, a fraction for an offset'),
    ('swr05_speed_without_moving', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_S', 'moving_sphere_speed': 50,
                                    'hud_map_offset_x': 0, 'hud_map_offset_y': 0},
     'refused: moving_sphere_speed with swarmStdLib.cs'),
    ('swr06_offset_x_alone', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_X', 'hud_map_offset_x': 100},
     'refused: hud_map_offset_x without hud_map_offset_y'),
    ('swr07_offset_y_alone', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_Y', 'hud_map_offset_y': 100},
     'refused: hud_map_offset_y without hud_map_offset_x'),
    ('swr08_types', {'kind': 'swarm_map', 'author': A, 'library': 'tagStdlib.cs', 'moving_sphere_speed': -1,
                     'win_score': '150', 'hud_map_offset_x': True, 'hud_map_offset_y': 0},
     'refused: no mission name, an unknown library (speed then checked as a number only), text and a bool for numbers'),
    ('sw05_warning_inside_drop', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_Ring', 'drop_radius': 400,
                                  'warning_distance': 350, 'warning_buffer': 250, 'hud_map_offset_x': 0,
                                  'hud_map_offset_y': 0},
     'swarm map whose warning distance lies inside the drop radius: built, with a warning (boundryCheck())'),
    ('sw06_small_drop_radius', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_Small', 'drop_radius': 150,
                                'warning_distance': 300, 'warning_buffer': 150, 'hud_map_offset_x': 0,
                                'hud_map_offset_y': 0},
     'swarm map with a drop radius below the library\'s own: built, with a warning (CheckForObjects())'),
    ('swr09_boundary_inside_drop', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_Ice', 'drop_radius': 500,
                                    'warning_distance': 100, 'warning_buffer': 0, 'hud_map_offset_x': 0,
                                    'hud_map_offset_y': 0},
     'refused: warning_distance + warning_buffer not past drop_radius (IT could drop where it is destroyed)'),
    ('swr10_prefix_only', {'kind': 'swarm_map', 'author': A, 'mission_name': 'SWARM_', 'hud_map_offset_x': 0,
                           'hud_map_offset_y': 0},
     'refused: the prefix SWARM_ with no name after it'),
]
# ==== kind swarm_map: end ====

# ==== kind overrun_convoy_map: start ====
OC = 'overrun_convoy_map'
VECTORS += [
    ('oc01_minimal', {'kind': OC, 'author': A, 'mission_name': 'Convoy Run', 'music': ['Purge', 'Terror', 'Watching']},
     'Overrun Convoy map, every default: no rocks ($numRocks = 0), attackers Cybrid, convoy Human, no planet sound '
     '(the form of ovconvoy.cs)'),
    ('oc02_full', {'kind': OC, 'author': A, 'exe': '1004', 'line_end': 'lf', 'mission_name': 'OVC_Snow_Pass',
                   'rocks': ['xSnowRock1.dts', 'xSnowRock2.dts', 'xSnowRock3.dts'],
                   'music': ['Gnash', 'Cloudburst', 'Cyberntx'], 'planet_sound': 'ice', 'attacker_tech': 2,
                   'convoy_tech': 1, 'ai_to_human_ratio': 3, 'extra_ai': 0},
     'Overrun Convoy map, every key: three rocks (OVC_siberia.cs), human attackers and a Cybrid convoy, the '
     'library\'s two AI counts set after the exec'),
    ('oc03_crlf_1000', {'kind': OC, 'author': A, 'exe': '1000', 'line_end': 'crlf', 'mission_name': 'Cybrid Setback',
                        'rocks': ['xMarsrock1.DTS'], 'music': ['SS3'], 'planet_sound': 'titan', 'attacker_tech': 3,
                        'convoy_tech': 3, 'extra_ai': 5},
     'Overrun Convoy map for retail 1.000, CR LF, one rock (.DTS in capitals, as stock RegisterObjects.cs writes some '
     'shapes), mixed attackers and convoy, extra_ai alone'),
    ('oc04_ratio_only', {'kind': OC, 'author': A, 'mission_name': 'OCV_Fog', 'music': ['Purge', 'Watching', 'Mechsoul'],
                         'planet_sound': 'temperate', 'ai_to_human_ratio': 0, 'rocks': []},
     'Overrun Convoy map, ai_to_human_ratio 0 alone (the library\'s $extraAI 3 stands), rocks an empty list'),
    ('ocr01_required', {'kind': OC, 'author': A},
     'refused: Overrun Convoy map without mission_name and music'),
    ('ocr02_types', {'kind': OC, 'author': A, 'mission_name': 5, 'music': 'Gnash', 'rocks': 'xSnowRock1.dts',
                     'attacker_tech': '1', 'convoy_tech': 2.5, 'ai_to_human_ratio': -1, 'extra_ai': True,
                     'planet_sound': 'Ice', 'game_type': 'dm'},
     'refused: a number for the name, music and rocks not lists, tech as text and as a fraction, a negative ratio, '
     'a bool for extra_ai, sound case, a key of map_script'),
    ('ocr03_values', {'kind': OC, 'author': A, 'mission_name': '', 'music': [],
                      'attacker_tech': 0, 'convoy_tech': 4},
     'refused: an empty name, an empty music list, tech values outside 1 to 3'),
    ('ocr04_rocks_music', {'kind': OC, 'author': A, 'mission_name': 'say "hi"',
                           'rocks': ['xSnowRock1', 'x Rock.dts', '.dts', 'a"b.dts', 3, 'caf\u00e9.dts', 'ok_1.dts'],
                           'music': ['gnash', 'Nope', 7]},
     'refused: a quote in the name, rock names without .dts, with a space, empty before .dts, with a quote, a '
     'number, not ASCII (the last is accepted); an unknown track and a number among the tracks (a track in any case is '
     'accepted)'),
    ('ocr05_no_attackers', {'kind': OC, 'author': A, 'mission_name': 'Empty', 'music': ['SS1'], 'ai_to_human_ratio': 0,
                            'extra_ai': 0},
     'refused: ai_to_human_ratio and extra_ai both 0 (checkAICount() never drops an attacker)'),
    ('ocr06_blank_name', {'kind': OC, 'author': A, 'mission_name': '   ', 'music': ['SS1']},
     'refused: a mission_name of only spaces (the same refusal as an empty one)'),
]
# ==== kind overrun_convoy_map: end ====

# ==== kind mercs_sandd_map: start ====
MI = {'kind': 'mercs_sandd_map', 'author': A, 'map_name': 'MI_Titan_1a_SandD', 'lobby': 'MercsIncPlutoA',
      'location': 'Titan, Delta Sector'}
VECTORS += [
    ('mi01_minimal', MI, 'Mercenaries, Inc. Seek and Destroy map, every default: the library\'s distances 1000 and 1500, '
     'no planet sound (no onMissionStart)'),
    ('mi02_full', {'kind': 'mercs_sandd_map', 'author': A, 'exe': '1000', 'line_end': 'lf', 'map_name': 'MI_Pluto_2a_SandD',
                   'lobby': 'MercsIncPlutoA', 'location': 'Pluto, Omega Sector',
                   'location_comment': 'DM_Fear_In_Isolation, Nighttime', 'min_distance': 2000, 'max_distance': 2500,
                   'planet_sound': 'pluto'},
     'Mercenaries, Inc. Seek and Destroy map, every key: the form of MI_Pluto_1a_SandD.cs (its distances, its comment)'),
    ('mi03_crlf', {'kind': 'mercs_sandd_map', 'author': A, 'line_end': 'crlf', 'map_name': 'MI_Mars_4_SandD',
                   'lobby': 'MercsIncMarsA', 'location': 'Mars, Gamma Sector', 'planet_sound': 'mars',
                   'min_distance': 1000.0, 'max_distance': 1.5e3},
     'Mercenaries, Inc. Seek and Destroy map, CR LF line ends (as the mod\'s maps), distances given as 1000.0 and 1.5e3'),
    ('mi04_equal_distances', {'kind': 'mercs_sandd_map', 'author': A, 'map_name': 'MI_Earth_3a_SandD',
                              'lobby': 'MercsIncEarthA', 'location': 'Terra, Beta Sector', 'planet_sound': 'temperate',
                              'min_distance': 1200, 'max_distance': 1200},
     'Mercenaries, Inc. Seek and Destroy map, min_distance equal to max_distance: builds, with a warning'),
    ('mir01_required', {'kind': 'mercs_sandd_map', 'author': A},
     'refused: no map_name, no lobby, no location'),
    ('mir02_min_over_max', dict(MI, min_distance=2000, max_distance=1500),
     'refused: min_distance more than max_distance (Mercs::moveMarker would loop without end)'),
    ('mir03_names', dict(MI, map_name='MI Titan', lobby='DM_Avalanche', location=''),
     'refused: a space in the map name, a stock map as the lobby, an empty location'),
    ('mir08_blank_location', dict(MI, location='   '),
     'refused: a location of spaces only'),
    ('mir04_empty_and_stock', dict(MI, map_name='dm_lunacy', lobby=''),
     'refused: a stock map\'s name for the map (any case), an empty lobby'),
    ('mir05_lobby_is_map', dict(MI, lobby='mi_titan_1a_sandd'),
     'refused: the lobby is the map itself (any case)'),
    ('mir06_values', dict(MI, min_distance=0, max_distance=2.5, planet_sound='Pluto', location='a "b"',
                          location_comment='two\nlines', music=['Gnash'], mission_name='MI_X'),
     'refused: a distance of 0, a fraction, a sound in the wrong case, a quote in the location, a comment of two '
     'lines, keys of the map_script kind'),
    ('mir07_types', dict(MI, map_name=5, lobby=['MercsIncPlutoA'], min_distance='1000', max_distance=True,
                         planet_sound='rain'),
     'refused: a number for the map name, a list for the lobby, text and a bool for distances, an unknown sound'),
]
# ==== kind mercs_sandd_map: end ====

# ==== kind paintball_map: start ====
VECTORS += [
    # ---- paintball maps that build ----
    ('pb01_minimal', {'kind': 'paintball_map', 'author': A, 'mission_name': 'PB_My_Arena'},
     'paintball map, the minimal form of PB Readme.txt: $missionName and the three exec() lines; '
     'warned that the info screen is then the library\'s (:e: PyRo as creator, the word $missionname)'),
    ('pb02_full', {'kind': 'paintball_map', 'author': A, 'exe': '1004', 'line_end': 'lf', 'form': 'full',
                   'mission_name': 'PB_Two_Towers', 'team_play': True, 'music': ['NewTech', 'Terror'], 'game_info': True,
                   'mission_title': 'Two Towers', 'mission_creator': 'Some Mapper',
                   'download_info': 'You can download this and other missions at example.org'},
     'paintball map, every key: the full form of PB_Indoor_Arena.cs, TeamPlay true (PB_MaNiaK_City.cs), the '
     'setGameInfo() text with its own title, creator and download line'),
    ('pb03_full_crlf', {'kind': 'paintball_map', 'author': A, 'line_end': 'crlf', 'form': 'full',
                        'mission_name': 'PB_Indoor_Court', 'music': ['Purge', 'Terror', 'Watching']},
     'paintball map, the full form with its defaults (title from the name, creator the author, no download line), CR LF'),
    ('pb04_exe1000', {'kind': 'paintball_map', 'author': A, 'exe': '1000', 'mission_name': 'PB_Old_Arena'},
     'paintball map for retail 1.000: builds, with a warning (its loadMission() never calls setAllowedItems()) '
     'beside the minimal form\'s'),
    ('pb05_no_game_info', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_Hot_Yard',
                           'music': ['Newtech', 'SS3', 'Terror'], 'game_info': False},
     'paintball map, the full form without setGameInfo() (the form of PB_Hot_Stuff.cs\'s onMissionLoad())'),
    # ---- refusals ----
    ('pbr01_name_prefix', {'kind': 'paintball_map', 'author': A, 'mission_name': 'DM_Paint'},
     'refused: a paintball map whose name does not start PB_'),
    ('pbr02_name_chars', {'kind': 'paintball_map', 'author': A, 'mission_name': 'PB_My Map'},
     'refused: a space in the mission name'),
    ('pbr03_name_bare', {'kind': 'paintball_map', 'author': A, 'mission_name': 'pb_'},
     'refused: no name after the prefix'),
    ('pbr04_minimal_keys', {'kind': 'paintball_map', 'author': A, 'form': 'minimal', 'mission_name': 'PB_A',
                            'music': ['Purge'], 'team_play': False},
     'refused: keys of the full form in the minimal form'),
    ('pbr05_full_no_music', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A'},
     'refused: the full form without music'),
    ('pbr06_music_names', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A',
                           'music': ['purge', 'Nope', 3]},
     'refused: track names not in cdAudioTracks.cs (a name in another case is accepted)'),
    ('pbr07_music_empty', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A', 'music': []},
     'refused: an empty track list'),
    ('pbr08_info_off', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A', 'music': ['SS1'],
                        'game_info': False, 'mission_title': 'A', 'download_info': 'x'},
     'refused: setGameInfo() values with "game_info": false'),
    ('pbr09_creator_needed', {'kind': 'paintball_map', 'author': 'say "hi"', 'form': 'full', 'mission_name': 'PB_A',
                              'music': ['SS1']},
     'refused: an author with a quote and no mission_creator (the creator is written inside "...")'),
    ('pbr10_types', {'kind': 'paintball_map', 'author': A, 'form': 'Full', 'mission_name': 5, 'team_play': 'yes'},
     'refused: form in the wrong case (the keys of the full form are then not checked), a number for the name'),
    ('pbr11_texts', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A', 'music': 'Purge',
                     'team_play': 1, 'game_info': 'yes', 'mission_title': ''},
     'refused: music not a list, team_play and game_info neither true nor false (the setGameInfo() values are then '
     'not checked)'),
    ('pbr12_text_values', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A', 'music': ['SS1'],
                           'mission_title': '', 'mission_creator': 'a\\b', 'download_info': 'say "hi"'},
     'refused: an empty title, \\ and " in the setGameInfo() values'),
    ('pbr13_text_spaces', {'kind': 'paintball_map', 'author': A, 'form': 'full', 'mission_name': 'PB_A',
                           'music': ['SS1'], 'mission_creator': '   '},
     'refused: a setGameInfo() value of spaces only'),
    ('pb06_pb_map_name', {'kind': 'paintball_map', 'author': A, 'mission_name': 'PB_Indoor_Arena'},
     'paintball map under the name of one of the six PB maps: builds, with a warning (its script would replace that '
     'map\'s own) beside the minimal form\'s'),
]
# ==== kind paintball_map: end ====

# ==== kind cnh_map: start ====
CH_BASE = {'trigger': 'MissionGroup\\B1\\trigger', 'name': 'Alpha Base'}
VECTORS += [
    ('ch01_minimal', {'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH_One_Base', 'bases': [CH_BASE]},
     'Capture and Hold map, every default: yellow and purple, one base with no spoils, no sounds, no music'),
    ('ch02_full', {'kind': 'cnh_map', 'author': A, 'exe': '1004', 'line_end': 'lf', 'mission_name': 'CnH_Five_Bases',
                   'teams': ['red', 'blue', 'yellow', 'purple'], 'allow_deathmatch': False,
                   'music': ['CloudBurst', 'Newtech', 'Mechsoul'], 'planet_sound': 'temperate',
                   'weather_sounds': ['storm', 'wind'],
                   'bases': [{'trigger': 'MissionGroup\\Bases\\Alpha\\trigger', 'name': 'Alpha Base', 'points': 20,
                              'seconds_to_hold': 30,
                              'spoils': ['MissionGroup\\Bases\\Alpha\\T1', 'MissionGroup\\Bases\\Alpha\\T2',
                                         'MissionGroup\\Bases\\Alpha\\nav']},
                             {'trigger': 'MissionGroup\\B2\\trigger', 'name': 'Bravo Base', 'points': 15,
                              'spoils': ['MissionGroup\\B2\\T1', 'MissionGroup\\B2\\T2', 'MissionGroup\\B2\\T3',
                                         'MissionGroup\\B2\\T4', 'MissionGroup\\B2\\nav']},
                             {'trigger': 'MissionGroup\\Bases\\OmegaTrigger', 'name': 'Omega Base', 'points': 0,
                              'seconds_to_hold': 1, 'spoils': []}]},
     'Capture and Hold map, every key: four teams (no disable lines), no deathmatch, three tracks, a planet and two '
     'weather sounds (CnH_Battlefield_Earth_2.cs), three bases with their own points, hold times and spoils'),
    ('ch03_crlf', {'kind': 'cnh_map', 'author': A, 'line_end': 'crlf', 'exe': '1000', 'mission_name': 'CnH_Two_Sides',
                   'teams': ['red', 'blue'], 'planet_sound': 'mars', 'music': ['Purge', 'Mechsoul', 'SS3'],
                   'bases': [{'trigger': 'MissionGroup\\B1\\trigger', 'name': 'Alpha Base',
                              'spoils': ['MissionGroup\\B1\\T1', 'MissionGroup\\B1\\nav']},
                             {'trigger': 'MissionGroup\\B2\\trigger', 'name': 'Bravo Base',
                              'spoils': ['MissionGroup\\B2\\T1', 'MissionGroup\\B2\\nav']}]},
     'Capture and Hold map for retail 1.000, red and blue (CnH_Stonehenge.cs\'s teams), CR LF'),
    ('ch04_silent_planet', {'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH_Moon_Base', 'bases': [CH_BASE], 'planet_sound': 'moon'},
     'a planet whose function plays nothing, with no sound of the weather (a warning that suggests one)'),
    ('chr01_required', {'kind': 'cnh_map', 'author': A},
     'refused: no mission name, no bases'),
    ('chr02_names_and_teams', {'kind': 'cnh_map', 'author': A, 'mission_name': 'DM_Not_CnH', 'teams': ['yellow'],
                               'allow_deathmatch': 'yes', 'music': ['Nope'], 'planet_sound': 'Mars',
                               'weather_sounds': ['Wind', 'rain', 'storm', 'storm', 5], 'bases': []},
     'refused: a name without CnH_, one team, allow_deathmatch not a bool, an unknown track, a sound in the wrong '
     'case, weather sounds in the wrong case, unknown, twice and not text, an empty list of bases'),
    ('chr03_name_chars', {'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH My Map', 'weather_sounds': [],
                          'bases': 'MissionGroup\\B1\\trigger'},
     'refused: a space in the mission name, an empty list of weather sounds, bases not a list'),
    ('chr05_bare_name', {'kind': 'cnh_map', 'author': A, 'mission_name': 'cnh_', 'bases': [CH_BASE]},
     'refused: a name that is only the prefix'),
    ('chr04_bases', {'kind': 'cnh_map', 'author': A, 'mission_name': 'CnH_Bad_Bases',
                     'bases': [5,
                               {'name': '', 'points': -1, 'seconds_to_hold': 0, 'spoils': 'MissionGroup\\B1\\T1',
                                'owner': 'YELLOW'},
                               {'trigger': 5, 'name': 'say "hi"'},
                               {'trigger': 'MissionGroup/B1/trigger', 'name': 'B', 'seconds_to_hold': 2.5},
                               {'trigger': 'Bases\\B1\\trigger'},
                               {'trigger': 'MissionGroup\\\\B1\\trigger', 'name': 'C',
                                'spoils': ['MissionGroup\\B1\\', 'MissionGroup\\B1\\T1', 'MissionGroup\\b1\\t1', 7,
                                           'MissionGroup\\B1\\"T2"']},
                               {'trigger': 'MissionGroup\\B6\\trigger', 'name': 'D'},
                               {'trigger': 'missiongroup\\b6\\TRIGGER', 'name': 'E'}]},
     'refused: a base not an object, no trigger, an empty name, points and hold time out of range, spoils not a '
     'list, an unknown key (owner: the library gives a preset owner no points), a trigger not text, a quote in the '
     'name, / in a path, a fraction, a path not from MissionGroup, no name, an empty name in a path, a spoil not text, a " in a path, '
     'a trigger of an earlier base (any case); a spoil named twice is not refused'),
]
# ==== kind cnh_map: end ====

# ==== kind nasherc_map: start ====
NA_CP1 = {'x': '968.682', 'y': '142.599', 'z': '96.2706', 'rot': '0'}
NA_CP2 = {'x': '-1153.12', 'y': '1989.74', 'z': '102.711', 'rot': '-114.6'}
VECTORS += [
    # ---- NASHERC racing maps that build ----
    ('na01_minimal', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_My_Track', 'track_name': 'My Speedway',
                      'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2},
     'NASHERC racing map, every default: Winston Cup, the author as $missionCreator, the maps\' download message, '
     'the sound and music hooks blank'),
    ('na02_full', {'kind': 'nasherc_map', 'author': A, 'exe': '1000', 'line_end': 'lf', 'series': 'Busch',
                   'file_name': 'RACE_BSH_Ridge_Loop', 'track_name': 'Ridge Loop Raceway', 'mission_creator': 'Track Maker',
                   'download_message': 'Ask the track maker for this map.',
                   'checkpoint1': {'x': '-310.241', 'y': '-2130.62', 'z': '703', 'rot': '90'},
                   'checkpoint2': {'x': '64.5988', 'y': '287.575', 'z': '230.064', 'rot': '193.84'},
                   'sounds': ['temperate', 'storm'], 'music': ['CloudBurst', 'Terror', 'NewTech', 'Mechsoul']},
     'NASHERC racing map, every key: the Busch series, a creator of its own, a text added to the maps\' download '
     'message (RACE_WC_FartWay.cs\'s form), two sounds '
     '(RACE_WC_Martinsville.cs\'s pair), four tracks, a rotation above 180 (RACE_BSH_FartWay.cs writes 193.84)'),
    ('na03_tank_crlf', {'kind': 'nasherc_map', 'author': A, 'line_end': 'crlf', 'series': 'Craftsman Tank',
                        'file_name': 'RACE_TK_Dust_Bowl', 'track_name': 'Dust Bowl Speedway',
                        'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2, 'sounds': ['titan'],
                        'music': ['CloudBurst', 'NewTech', 'Mechsoul']},
     'NASHERC racing map, the Craftsman Tank series, one sound (RACE_WC_Texas.cs: titanSounds();), the three tracks '
     'of 86 maps, CR LF'),
    ('na04_goad_talon', {'kind': 'nasherc_map', 'author': A, 'series': 'Goad/Talon', 'file_name': 'race_gt_Short_Oval',
                         'track_name': 'Short Oval', 'checkpoint1': {'x': '-0', 'y': '0.5', 'z': '21', 'rot': '-180'},
                         'checkpoint2': NA_CP2, 'sounds': ['earthquake', 'titan'], 'music': ['gnash']},
     'NASHERC racing map, the Goad/Talon series (a / in $Series), the RACE_GT_ prefix in lower case, a weather sound '
     'before the planet\'s (RACE_WC_Sewer.cs), a track name in another case written as given'),
    ('na05_silent_planet_ice', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_Cold_Ring', 'track_name': 'Cold Ring',
                                'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2, 'sounds': ['europa']},
     'NASHERC racing map with a planet whose function is empty: another planet\'s sound is suggested (warning)'),
    # ---- NASHERC racing maps refused ----
    ('nar01_checkpoints', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_A', 'track_name': 'A',
                           'checkpoint2': {'x': 968.682, 'y': '1.', 'z': '-', 'w': '1'}},
     'refused: a checkpoint missing; a coordinate given as a JSON number, "1." and "-" (not decimals), rot missing, '
     'an unknown key'),
    ('nar02_checkpoint_forms', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_A', 'track_name': 'A',
                                'checkpoint1': ['968.682', '142.599', '96.2706', '0'],
                                'checkpoint2': {'x': '1e3', 'y': '.5', 'z': '+1', 'rot': '1,5'}},
     'refused: a checkpoint as a list; an exponent, no digit before the point, a + sign, a comma'),
    ('nar03_file_name_chars', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE WC Track', 'track_name': 'A',
                               'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2},
     'refused: a space in the file name'),
    ('nar04_prefix', {'kind': 'nasherc_map', 'author': A, 'series': 'Seeker', 'file_name': 'RACE_WC_Track',
                      'track_name': 'A', 'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2},
     'refused: a file name whose second prefix is not its series\' abbreviation (Seeker: RACE_SK_)'),
    ('nar05_prefix_alone', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_', 'track_name': 'A',
                            'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2},
     'refused: a file name that is the prefix alone'),
    ('nar06_texts', {'kind': 'nasherc_map', 'author': A, 'series': 'winston cup', 'file_name': 'RACE_WC_A',
                     'track_name': '', 'mission_creator': '', 'download_message': 'say "hi"',
                     'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2},
     'refused: the series in the wrong case, an empty track name and creator, a quote in the download message'),
    ('nar07_author_quote', {'kind': 'nasherc_map', 'author': 'Gen. "Q"', 'file_name': 'RACE_WC_A', 'track_name': 'A',
                            'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2},
     'refused: no mission_creator while the author, which would be written as $missionCreator, holds a quote'),
    ('nar08_sounds_case_music_empty', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_A', 'track_name': 'A',
                                       'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2, 'sounds': ['Ice', 'rain'],
                                       'music': []},
     'refused: a sound in the wrong case, an unknown sound, an empty music list'),
    ('nar09_sounds_twice_music_names', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_A', 'track_name': 'A',
                                        'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2, 'sounds': ['ice', 'ice'],
                                        'music': ['NewTech', 'Nope', 5]},
     'refused: a sound twice, an unknown track, a number for a track'),
    ('nar12_blank_texts_pairs', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_A', 'track_name': '   ',
                                 'download_message': '  ', 'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2,
                                 'sounds': ['mars', 'ice'], 'music': ['Gnash', 'gnash']},
     'refused: a track name and a download message of spaces only, two planet sounds, a track named twice'),
    ('nar13_two_weather_sounds', {'kind': 'nasherc_map', 'author': A, 'file_name': 'RACE_WC_A', 'track_name': 'A',
                                  'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2, 'sounds': ['storm', 'wind']},
     'refused: two weather sounds'),
    ('nar10_lists', {'kind': 'nasherc_map', 'author': A, 'series': 'Daytona', 'file_name': 'RACE_WC_A', 'track_name': 'A',
                     'checkpoint1': NA_CP1, 'checkpoint2': NA_CP2, 'sounds': ['mars', 'wind', 'ice'],
                     'music': 'CloudBurst'},
     'refused: an unknown series (no prefix check then), three sounds, music not a list'),
    ('nar11_missing', {'kind': 'nasherc_map', 'author': A, 'sounds': [], 'lap_count': 5},
     'refused: no file name, no track name, no checkpoints, an empty sound list, a key the kind does not have (the '
     'library fixes the laps at 5)'),
]
# ==== kind nasherc_map: end ====

# ==== kind hunter_map: start ====
VECTORS += [
    ('hu01_minimal', {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT_My_Map', 'planet_sound': 'pluto',
                      'music': ['Purge', 'Newtech', 'SS4', 'SS3']},
     'Hunter map, the required keys only: both switches false, all four teams (the form of HUNT_Fear_in_Isolation.cs)'),
    ('hu02_full', {'kind': 'hunter_map', 'author': A, 'exe': '1000', 'line_end': 'lf', 'mission_name': 'HUNT_Two_Sides',
                   'greed_enabled': True, 'hoard_enabled': True, 'teams': ['red', 'blue'], 'planet_sound': 'temperate',
                   'music': ['Cyberntx', 'Terror', 'Mechsoul', 'NewTech'],
                   'pads': {'heal_rate': 100, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 90}},
     'Hunter map, every key: greed and hoard on, two teams with the disable lines (HUNT_Broadside.cs), the pads of '
     'HUNT_Heavens_Peak.cs after the exec() lines, retail 1.000'),
    ('hu03_crlf', {'kind': 'hunter_map', 'author': A, 'line_end': 'crlf', 'mission_name': 'HUNT_Blue_Purple',
                   'greed_enabled': False, 'hoard_enabled': False, 'teams': ['purple', 'blue'], 'planet_sound': 'titan',
                   'music': ['Purge', 'Cyberntx', 'Yougot']},
     'Hunter map, CR LF, blue and purple only (HUNT_Circular_Logic.cs\'s teams; the order of the list does not matter)'),
    ('hu04_pads', {'kind': 'hunter_map', 'author': A, 'mission_name': 'hunt_Peak_Pads', 'planet_sound': 'temperate',
                   'music': ['Purge', 'Newtech', 'Cyberntx'],
                   'pads': {'heal_rate': 100.0, 'ammo_rate': 3, 'pad_wait_time': 45, 'zen_wait_time': 9e1}},
     'Hunter map with the pads, all four teams (HUNT_Heavens_Peak.cs); the prefix in any case; 100.0 and 9e1 written 100 '
     'and 90'),
    ('hur01_required', {'kind': 'hunter_map', 'author': A},
     'refused: no mission name, no planet sound, no music'),
    ('hur02_prefix', {'kind': 'hunter_map', 'author': A, 'mission_name': 'DM_Not_Hunter', 'planet_sound': 'ice',
                      'music': ['SS1']},
     'refused: a Hunter map whose name does not start HUNT_ (a bare HUNT_ is refused too)'),
    ('hur03_name_chars', {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT My Map', 'planet_sound': 'ice',
                          'music': ['SS1']},
     'refused: a space in the mission name'),
    ('hur04_values', {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT_V', 'greed_enabled': 'yes',
                      'hoard_enabled': 1, 'teams': ['red'], 'planet_sound': 'Pluto', 'music': ['gnash', 'Nope']},
     'refused: switches neither true nor false, one team, a sound in the wrong case, an unknown track (a track in any '
     'case is accepted)'),
    ('hur05_types', {'kind': 'hunter_map', 'author': A, 'mission_name': 5, 'planet_sound': 'rain', 'music': [],
                     'pads': 5, 'teams': 'red'},
     'refused: a number for the name, an unknown sound, no tracks, pads not an object, teams not a list'),
    ('hur06_pads', {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT_P', 'planet_sound': 'ice', 'music': ['SS1'],
                    'pads': {'heal_rate': 100, 'ammo_rate': -3, 'pad_wait_time': 45, 'extra': 1}},
     'refused: a pad value missing, a negative value, an unknown pad key'),
    ('hur07_other_keys', {'kind': 'hunter_map', 'author': A, 'mission_name': 'HUNT_K', 'planet_sound': 'ice',
                          'music': ['SS1'], 'game_type': 'dm', 'weather_sound': 'wind'},
     'refused: keys of map_script (game_type, weather_sound) that a Hunter map does not take'),
]
# ==== kind hunter_map: end ====

# ==== kind campaign_definition: start ====
CAMPAIGN_VEC_BASE = {'kind': 'campaign_definition', 'author': A}


def campaign_vec(**kw):
    s = dict(CAMPAIGN_VEC_BASE)
    for k in kw:
        s[k] = kw[k]
    return s


VECTORS += [
    ('cp01_minimal', campaign_vec(name='My Campaign', cur_mission='mc1', cur_date=28300101),
     'campaign definition, every default: the stock Human campaign\'s values, no cinematics, the stock pilot and '
     'planet inventory files'),
    ('cp02_full', campaign_vec(exe='1000', line_end='lf', name='Post-Prometheus (Alliance)', use_planet_inv=False,
                          scan_x='campaign\\Post-Prometheus\\scanX.ddb', encyclopedia='campaign\\Post-Prometheus\\encyclopedia.ddb',
                          cur_mission='aa1', cur_date=28324784, player_team='purple', player_race='human_imperial',
                          tech_level=10, cinematic_rec='cin_AA1.rec', cinematic_smk='mission1.smk',
                          campaign_end_smk='haunts_finale.smk', pilot_file='campaign\\Post-Prometheus\\DatPilot_pp.cs',
                          inventory_file='campaign\\Post-Prometheus\\pp_planet_init.cs'),
     'campaign definition, every key: folder paths (Post-Prometheus\'s form, each \\ written \\\\), usePlanetInv false '
     '(training\\campaign.cs), cinematicSmk (Dynamix\'s 1998 campaign.cs), tech level 10, Haunts\' end cinematic'),
    ('cp03_crlf', campaign_vec(line_end='crlf', name='Traces', cur_mission='TA0', cur_date=27975015, tech_level=5,
                          campaign_end_smk='human_finale.smk', inventory_file='QSS_Traces_inventory.cs'),
     'campaign definition with CR LF line ends: the values of Traces (Mercurial, ShatteredStar), stock pilot file, '
     'its own inventory file'),
    ('cp04_seven_digit_date', campaign_vec(name='Cybrid Too', cur_mission='CA0', cur_date=3583860, player_race='cybrid',
                                      pilot_file='DatPilot_cy.cs', inventory_file='cy_planet_init.cs',
                                      cinematic_rec='cinCA.rec', campaign_end_smk='cybrid_finale.smk'),
     'campaign definition with stock Cybrid (Advanced)\'s values: a date of seven digits, as its scanX.cs says (no '
     'warning)'),
    ('cp05_training_blanks', campaign_vec(name='', scan_x='', encyclopedia='', cur_mission='tr1', cur_date=0,
                                     player_team='red', player_race='cybrid', use_planet_inv=False),
     'campaign definition with training\\campaign.cs\'s empty name, scanX and encyclopedia, date 0, a red team and '
     'a Cybrid player with the Human pilot and inventory files: builds, with a warning for each'),
    ('cp06_flush_old_news', campaign_vec(name='My Campaign', cur_mission='mc1', cur_date=28300101, flush_old_news=True),
     'campaign definition with the two lines that clear the news and the timeline of a campaign played before'),
    ('cpr01_required', {'kind': 'campaign_definition', 'author': A},
     'refused: no name, no cur_mission, no cur_date'),
    ('cpr02_types', campaign_vec(name=5, use_planet_inv='yes', scan_x=3, cur_mission='', cur_date=2.5, player_team='Yellow',
                            player_race='ghost', tech_level=0, cinematic_rec='caf\u00e9.rec', nextMission='ha1'),
     'refused: a number for text, text for a bool, an empty mission, a fraction, a choice in the wrong case, an '
     'unknown choice, tech level 0, text not plain, a key the Campaign block does not have'),
    ('cpr03_mission_ext', campaign_vec(name='X', cur_mission='ha0.cs', cur_date=100000000, tech_level=11,
                                  scan_x='scanX.txt', pilot_file='', cinematic_rec='intro.smk'),
     'refused: a mission name with .cs, a date of 9 digits, tech level 11, a scanX that is not .ddb, an empty '
     'pilot file, a .smk for cinematicRec'),
    ('cpr04_mission_chars', campaign_vec(name='say "hi"', cur_mission='campaign\\x', cur_date=28300101,
                                    pilot_file='campaign/pp/DatPilot_pp.cs', inventory_file='campaign\\\\pp\\\\init.cs',
                                    scan_x='\\scanX.ddb', cinematic_smk='a b.smk', campaign_end_smk='end.rec'),
     'refused: a quote in the name, a folder in the mission name, / between folders, \\\\ between folders, a path '
     'that starts with \\, a space in a bare file name, a .rec for campaignEndSmk'),
    ('cpr05_mission_space', campaign_vec(name='X', cur_mission='my mission', cur_date=28300101, pilot_file='DatPilot_pp.txt',
                                    encyclopedia='campaign\\'),
     'refused: a space in the mission name, a pilot file that is not .cs, a path that ends with \\'),
    ('cpr06_path_parts', campaign_vec(name='X', cur_mission='x1', cur_date=28300101, scan_x=' scanX.ddb',
                                 encyclopedia='campaign\\ x\\encyclopedia.ddb', pilot_file='..\\..\\Windows\\x.cs',
                                 inventory_file='campaign\\x\\.cs', cinematic_rec='.rec'),
     'refused: a leading space, a space at the start of a folder name, the folder above (..), a file name that is '
     'only its suffix (in a folder, and alone)'),
]
# ==== kind campaign_definition: end ====

# ==== shared by the campaign kinds: start ====
# The folder names both kinds refuse, each a spec of its own (a spec has one folder)
CAMPAIGN_BAD_FOLDERS = [
    ('folder_missing', None, 'no folder'),
    ('folder_type', 5, 'a number for the folder'),
    ('folder_plain', 'Campa\u00f1a', 'a letter outside ASCII in the folder'),
    ('folder_length', 'The Long Campaign of the Rebels2', 'a folder name of 32 characters'),
    ('folder_empty', '', 'an empty folder name'),
    ('folder_path', 'campaign\\Mine', 'a path for the folder\'s name'),
    ('folder_space', 'My Campaign ', 'a space at the end of the folder name'),
    ('folder_stock', 'HUMAN', 'the folder of the stock Human campaign, in another case'),
    ('folder_stock_cybrid', 'Cybrid (Advanced)', 'the folder of the stock Cybrid campaign'),
    ('folder_device', 'Com1', 'a name Windows keeps for a device'),
]


def campaign_folder_vectors(letters, first, spec):
    """One refused vector for each bad folder: letters 'cnr' and first 5 give cnr05_folder_missing and so on."""
    out = []
    i = 0
    while i < len(CAMPAIGN_BAD_FOLDERS):
        name, value, note = CAMPAIGN_BAD_FOLDERS[i]
        s = dict(spec)
        if value is not None:
            s['folder'] = value
        out.append(('%s%02d_%s' % (letters, first + i, name), s, 'refused: ' + note))
        i += 1
    return out
# ==== shared by the campaign kinds: end ====

# ==== kind campaign_news: start ====
CN_TEXT = 'A freighter reached Nova Alexandria this morning.'
CN_ITEM = {'date': 28300105, 'source': 'news_net', 'ticker': 'Freighter reaches Earth.', 'text': CN_TEXT}


def cn_vec(news, **kw):
    s = {'kind': 'campaign_news', 'author': A, 'folder': 'My Campaign', 'news': news}
    s.update(kw)
    return s


def cn_item(**kw):
    s = dict(CN_ITEM)
    s.update(kw)
    return s


def cn_text(n):
    """n characters of words, no space at the end."""
    return ('Every word of this text is counted. ' * 60)[:n - 1] + '.'


VECTORS += [
    ('cn01_minimal', cn_vec([cn_item()]),
     'campaign news, one item: its first line is the source\'s own (NEWS NET:)'),
    ('cn02_full', cn_vec([
        cn_item(date=28299988, signed='NEWS NET (Mars):', ticker='"Phoenix" seen again. ',
                text='Witnesses say: "It was him."\nThe Police say \\nothing\\.\n\nMore at the hour. '),
        cn_item(date=28300106.0, source='cybrid', signed='', ticker='<PRIME> speaks',
                text='  ACKNOWLEDGE//SUBMIT! Unit loss unacceptable//hindrance to insertion progress. Conclusion: '
                     'human\\animal dissectors ' + 'x' * 95 + ' end.'),
        cn_item(date=99999999, source='mars_rebel', ticker='T' * 40 + ' ' + 'U' * 34,
                text=cn_text(524 - len('VOICE OF FREE MARS:') - 1)),
     ], folder='Dawn_2-A (Mars)', exe='1000', line_end='lf'),
     'campaign news, every key: a first line of its own, none ("signed" empty), quotes, \\ and line breaks escaped, a '
     'word longer than one piece cut, a ticker of 75 and a text of 524 characters (the last without a warning), a '
     'folder with - _ ( ), a whole number written with .0'),
    ('cn03_crlf', cn_vec([cn_item(text=cn_text(200)), cn_item(date=28300107, source='caanon', text='Harabec, wait.')],
                         line_end='crlf'),
     'campaign news with CR LF line ends'),
    ('cn04_every_source', cn_vec([cn_item(date=28300200 + i, source=s, ticker='From ' + s, text='Text ' + str(i + 1) + '.')
                                  for i, s in enumerate(NEWS_SOURCES)]),
     'campaign news, each of the 16 sources once, with its own first line'),
    ('cn05_seven_digit_dates', cn_vec([
        cn_item(date=3583858, source='machinator', text='  Surrender//submit. Alert >>Platinum Guard<<.'),
        cn_item(date=3583878, source='inquisitor', text='  <units> are ready.')], folder='Cybrid Too'),
     'campaign news of a Cybrid campaign: dates of seven digits, each text two spaces in, as the stock Cybrid news; < '
     'stays as it is'),
    ('cn06_warnings', cn_vec([
        cn_item(date=8870, ticker='A headline of more than ninety characters goes on and on until it needs a second '
                                  'line in the script.'),
        cn_item(text=cn_text(525 - len('NEWS NET:') - 1)),
        cn_item(date=28300105, ticker='z' * 215, text=cn_text(1481), signed=''),
        cn_item(date=0), cn_item(date=28300105)], folder='A Long Campaign Name'),
     'campaign news with every warning but the count: a long folder name, a date of few digits, tickers above 75 (one '
     'of 215, the most) and texts above 524 characters (one of 1481, the most), three equal dates'),
    ('cn07_many', cn_vec([cn_item(date=28300000 + i, ticker='Item ' + str(i + 1), text='More.') for i in range(179)]),
     'campaign news of 179 items: one more than the largest file that shipped, a warning'),
    ('cn08_twice_signed_mixed_dates', cn_vec([
        cn_item(text='NEWS NET:\nA freighter.'), cn_item(date=2830106, text='NEWS NET: a freighter.', signed=''),
        cn_item(date=28300107, text='NEWS NETWORK news.'), cn_item(date=2830108)]),
     'campaign news with two more warnings: a text that starts with the line the tool writes before it (item 1), and '
     'dates of 7 digits beside dates of 8'),
    ('cnr15_bad_character', cn_vec([cn_item(text='A freighter came in.\nThe crew\'s first words \u2013 at the dock.', ticker='\u201eHello')]),
     'refused: a long dash in the second line of a text, named with its place, and a low quotation mark'),
    ('cnr01_required', {'kind': 'campaign_news', 'author': A, 'mission_name': 'x'},
     'refused: no folder, no news, another kind\'s key'),
    ('cnr02_no_items', cn_vec([]), 'refused: an empty list of news'),
    ('cnr03_items', cn_vec([
        'news', {}, cn_item(date=2830.0105, source='News_Net', ticker='', text='  \n ', type='x'),
        cn_item(date=100000000, source='ghost', ticker='two\nlines', text='a\ttab', signed='two\nlines'),
        cn_item(date='28300105', source=3, ticker=4, text=['a'], signed=5),
        cn_item(date=-1, ticker='t' * 216, text=cn_text(1482), signed=''),
        cn_item(date=None, ticker='caf\u00e9', text=cn_text(1472), signed='   ')]),
     'refused: an item that is not an object, one with no keys, a point in the date, a source in the wrong case, empty '
     'and blank texts, an unknown key, a date of 9 digits, an unknown source, a line break in a ticker and in "signed", '
     'a tab, wrong types, a negative date, a ticker of 216 and a text of 1482 characters, an accented letter, a blank '
     '"signed"'),
    ('cnr04_text_with_signature', cn_vec([cn_item(text=cn_text(1472)), cn_item(text=cn_text(1471))]),
     'refused: a text that passes 1481 characters only with its first line NEWS NET: (item 1; item 2 is exactly 1481, a '
     'warning)'),
] + campaign_folder_vectors('cnr', 5, {'kind': 'campaign_news', 'author': A, 'news': [CN_ITEM]})
# ==== kind campaign_news: end ====

# ==== kind campaign_timeline: start ====
CT_ITEM = {'date': 28290412, 'title': 'The first ship lands on Mars', 'text': 'It came down near Tharsis at dawn.'}


def ct_vec(events, **kw):
    s = {'kind': 'campaign_timeline', 'author': A, 'folder': 'My Campaign', 'events': events}
    s.update(kw)
    return s


def ct_item(**kw):
    s = dict(CT_ITEM)
    s.update(kw)
    return s


VECTORS += [
    ('ct01_minimal', ct_vec([ct_item()]), 'War Timeline, one event'),
    ('ct02_full', ct_vec([
        ct_item(date=27050000, title='MARS:  "Free Mars" is founded ',
                text='The Knights call it a \\rabble\\.\n\nSOURCE: Omniweb historical archives. '),
        ct_item(date=27100000.0, title='<NAP> falls: the last of the old prefectures of the North gives up its fleet and '
                                       'its cities',
                text='The Construct <NAP> kept its fleet at Luna. ' + '<' * 91 + ' and so on.'),
        ct_item(date=99999999, title='x' * 108, text=cn_text(857))], exe='1000', line_end='lf', folder='Cybrid Advanced 2'),
     'War Timeline, every key: quotes, \\ and line breaks escaped, < doubled in the text and not in the title, a title '
     'in two pieces, a title of 108 and a text of 857 characters (no warning), a folder name of 17 characters'),
    ('ct03_crlf', ct_vec([ct_item(), ct_item(date=28290413)], line_end='crlf'), 'War Timeline with CR LF line ends'),
    ('ct04_seven_digit_dates', ct_vec([ct_item(date=1340000), ct_item(date=3583800)], folder='Cybrid Too'),
     'War Timeline of a Cybrid campaign: dates of seven digits'),
    ('ct05_warnings', ct_vec([
        ct_item(date=8870, title='y' * 109), ct_item(text=cn_text(858)), ct_item(title='z' * 142, text=cn_text(1069)),
        ct_item(date=28290414, text='<' * 429)],
        folder='The Long Campaign of the Rebels'),
     'War Timeline with every warning but the count: a long folder name, a date of few digits, titles above 108 (one of '
     '142, the most), texts above 857 characters (one of 1069, the most; one only because each < counts as two), two '
     'equal dates'),
    ('ct06_many', ct_vec([ct_item(date=28200000 + i, title='Event ' + str(i + 1), text='More.') for i in range(238)]),
     'War Timeline of 238 events: one more than the largest file that shipped, a warning'),
    ('ctr01_required', {'kind': 'campaign_timeline', 'author': A, 'news': [CN_ITEM]},
     'refused: no folder, no events, another kind\'s key'),
    ('ctr02_no_items', ct_vec({'date': 28290412}), 'refused: an object for the list of events'),
    ('ctr03_items', ct_vec([
        ['x'], {}, ct_item(date=True, title=' ', text='', source='news_net'),
        ct_item(date=100000000, title='two\nlines', text='a\rb'),
        ct_item(date=28290412.5, title=7, text=None),
        ct_item(title='t' * 143, text=cn_text(1070)), ct_item(date=28290413, text='<' * 535)]),
     'refused: an item that is not an object, one with no keys, true for a date, blank and empty texts, an unknown key, a '
     'date of 9 digits, a line break in a title, a carriage return, a fraction, wrong types, a title of 143 and a text of '
     '1070 characters, a text too long only because each < counts as two'),
] + campaign_folder_vectors('ctr', 4, {'kind': 'campaign_timeline', 'author': A, 'events': [CT_ITEM]})
# ==== kind campaign_timeline: end ====

# ==== kind campaign_mission: start ====
CM_BASE = {'kind': 'campaign_mission', 'author': A, 'name': 'mc1', 'title': 'First Light', 'operation': 'Dawn Patrol',
           'planet': 'mars', 'location': 'Tharsis', 'end_date': 28300110, 'short_brief': 'Clear the road.',
           'long_brief': 'Go to Nav Alpha and clear the road.', 'won_text': 'The road is open.',
           'lost_text': 'The road stays closed.', 'music': ['SS3', 'Cyberntx'],
           'objectives': [{'short': 'Clear the road'}]}


def cm_vec(**kw):
    """The minimal spec with these keys changed; None takes a key out."""
    s = dict(CM_BASE)
    for k in kw:
        if kw[k] is None:
            del s[k]
        else:
            s[k] = kw[k]
    return s


VECTORS += [
    ('cm01_minimal', cm_vec(), 'campaign mission, the required keys only: the last mission of a campaign, on Mars'),
    ('cm02_full', cm_vec(
        exe='1000', line_end='lf', name='First_Mission_1', planet='temperate', next_mission='mc2', straight_on=True,
        media='mc1_brief.bmp', sound_vol='mc1.vol', success_wav='mc1_won.wav', end_cinematic_rec='cin_mc2.rec',
        end_cinematic_smk='cin-2.smk', end_date=28300110.0,
        objectives=[{'primary': True, 'start': 'active', 'short': 'Clear the road', 'long': 'Destroy the four Talons.',
                     'picture': 'mc1_obj1.bmp'},
                    {'primary': False, 'start': 'ignore', 'short': 'Save the convoy'}],
        drop_points=[{'name': 'MissionGroup\\DropPointGroup1\\north', 'desc': 'North End'}],
        border={'center': 'MissionGroup/NavPoints/NavAlpha', 'warn_at': 3800, 'lost_at': 4200, 'voice': 'human'},
        rewards={'tech_level': 10, 'vehicles': [{'planet': 'temperate', 'id': 1, 'count': 1}],
                 'weapons': [{'planet': 'stash', 'id': 150, 'count': 1}, {'planet': 'temperate', 'id': 117.0, 'count': 4}],
                 'components': [{'planet': 'temperate', 'id': 202, 'count': 99}],
                 'pilots': [{'planet': 'temperate', 'id': 6}]}),
     'campaign mission, every key, with the warnings of the files it names'),
    ('cm03_crlf_cybrid', cm_vec(
        line_end='crlf', planet='mercury', end_date=3584600, next_mission='mc2',
        long_brief='<You> must hold the relay. ' * 5,
        border={'center': 'MissionGroup\\Nav 1\\Alpha', 'warn_at': 1000, 'lost_at': 2000, 'voice': 'cybrid'}),
     'campaign mission of a Cybrid campaign with CR LF line ends: a date of seven digits, the Nexus\'s voice at the '
     'border, the nearest border allowed'),
    ('cm04_three_drops', cm_vec(planet='ice', drop_points=[
        {'name': 'MissionGroup/dropPointGroup/close', 'desc': 'Base perimeter (close)'},
        {'name': 'MissionGroup\\dropPointGroup\\medium', 'desc': 'The "outskirts" of the base'},
        {'name': 'missiongroup/dropPointGroup/far', 'desc': 'Near <listening> depot'}]),
     'campaign mission with three drop points, paths with / and with \\'),
    ('cm05_border', cm_vec(planet='moon', drop_points=[], border={
        'center': 'MissionGroup/Base', 'warn_at': 8500, 'lost_at': 9000}),
     'campaign mission with the farthest border allowed, the voice left out (human), an empty list of drop points'),
    ('cm06_rewards', cm_vec(planet='pluto', rewards={
        'vehicles': [{'planet': 'desert', 'id': 30, 'count': 1}, {'planet': 'stash', 'id': 60, 'count': 1}],
        'weapons': [{'planet': 'europa', 'id': 101, 'count': 2}, {'planet': 'ice', 'id': 102, 'count': 2},
                    {'planet': 'mars', 'id': 142, 'count': 1}],
        'components': [{'planet': 'mercury', 'id': 105, 'count': 1}, {'planet': 'moon', 'id': 204, 'count': 1},
                       {'planet': 'venus', 'id': 912, 'count': 1}],
        'pilots': [{'planet': 'pluto', 'id': 15}, {'planet': 'titan', 'id': 7}]}),
     'campaign mission with rewards of each sort, to every planet and to the player\'s own stores, with no tech level; an '
     'id with a name in the stock configs has it as its comment; a vehicle that no known campaign gives (id 60), a warning'),
    ('cm07_texts', cm_vec(
        planet='venus', title='The "Long" Road', operation='Dawn\\Dusk <1>', location='Beta (Regio) & more',
        short_brief='Hold <Alpha> and do not let anybody pass, whatever they tell you, until the last of the trucks is '
                    'through the gate.',
        long_brief=cn_text(1334), won_text='"Well done." \\\\ <You> are\n\nfree to go. ' + 'x' * 95,
        lost_text='<' * 91, rewards={'tech_level': 1},
        objectives=[{'short': 'Hold "Alpha" <now>', 'long': 'Stay close.\nThe trucks come at noon, and it takes them a '
                                                           'long time to go through the gate at Alpha.'}]),
     'campaign mission with quotes, \\, < and line breaks: < is doubled in the three long texts only; texts in pieces, one of '
     '1334 characters (no warning), a word longer than a piece; a tech level as the only reward; a short briefing over 90 '
     'characters, a warning'),
    ('cm08_nine_objectives', cm_vec(
        planet='desert', end_date=99999999, next_mission='', media='', sound_vol='', success_wav='', end_cinematic_rec='',
        end_cinematic_smk='', straight_on=False,
        objectives=[{'short': 'Objective ' + str(i + 1), 'primary': i != 3, 'start': 'ignore' if i > 0 else 'active',
                     'long': '', 'picture': ''} for i in range(9)]),
     'campaign mission with nine objectives and every text that may be empty given as empty'),
    ('cm09_warnings', cm_vec(
        name='aa3', planet='europa', end_date=8870, short_brief='', long_brief='', won_text=' \n', lost_text='<' * 668,
        next_mission='TA1', media='mc1.SMK', sound_vol='mc1.vol', music=['SS2'],
        objectives=[{'short': 'Wait', 'start': 'ignore'}, {'short': 'Look', 'picture': 'a.bmp', 'primary': False},
                    {'short': 'See', 'picture': 'b.bmp', 'primary': False}],
        rewards={'pilots': [{'planet': 'mars', 'id': 1}, {'planet': 'mars', 'id': 16}, {'planet': 'mars', 'id': 100}]}),
     'campaign mission with warnings: the names of community missions, europa, a date of few digits, empty texts, one too long '
     'only because each < counts as two, a film, a sound volume, pictures, an unknown track, no primary objective active, '
     'a pilot no stock file has'),
    ('cm10_more_warnings', cm_vec(planet='titan', straight_on=True, success_wav='won.wav', won_text=cn_text(1335)),
     'campaign mission with the other warnings: straight on to no mission, a sound without its volume, a text of 1335 '
     'characters'),
    ('cm11_destroy_and_patrol', cm_vec(
        objectives=[{'short': 'Destroy the raiders', 'destroy': {'class': 'Raiders', 'group': 'MissionGroup/Raiders'}},
                    {'short': 'Destroy the scouts', 'primary': False, 'destroy': {'class': 'Scout_1', 'group': 'MissionGroup\\Imps\\Scouts'}},
                    {'short': 'Come home'}],
        first_nav='MissionGroup\\Nav\\Alpha', patrols=[{'group': 'MissionGroup/Raiders', 'path': 'MissionGroup/RaiderPath'},
                                                      {'group': 'MissionGroup\\Imps\\Scouts', 'path': 'MissionGroup/marker1'}],
        rewards={'tech_level': 4}), 'campaign mission with two groups to destroy, one of them for a primary objective, which can win the mission; two groups '
     'on their way along a path; a first nav marker; rewards; the marked place for the author\'s code as ever'),
    ('cm12_own_code_file', cm_vec(own_code=True, mis_made=True, objectives=[
        {'short': 'Destroy the raiders', 'start': 'ignore', 'destroy': {'class': 'Raiders', 'group': 'MissionGroup/Raiders'}}, {'short': 'Come home'}]),
     'campaign mission that loads the author\'s code from a file of its own; an objective that code makes active, a warning'),
    ('cm13_no_own_code', cm_vec(own_code=False, objectives=[
        {'short': 'Destroy the raiders', 'destroy': {'class': 'Raiders', 'group': 'MissionGroup/Raiders'}}]),
     'campaign mission without a place for the author\'s code'),
    ('cmr14_orders', cm_vec(own_code=False, mis_made='yes', first_nav='MissionGroup/' + 'x' * 188, patrols=[
        5, {}, {'group': 'MissionGroup/a', 'path': 'x', 'speed': 1}, {'group': 'missiongroup\\A', 'path': 'MissionGroup/b'}],
        objectives=[{'short': 'a', 'destroy': 'MissionGroup/a'}, {'short': 'b', 'destroy': {}},
                    {'short': 'c', 'destroy': {'group': 'MissionGroup/a', 'class': 'One', 'x': 1}},
                    {'short': 'd', 'destroy': {'group': 'MissionGroup\\A', 'class': 'ONE'}, 'start': 'ignore'},
                    {'short': 'e', 'destroy': {'group': 'a', 'class': '1st'}}, {'short': 'f', 'destroy': {'group': 'MissionGroup/c', 'class': 'a b'}}]),
     'refused: wrong values for the groups to destroy and to send, a group and a class named twice, a path of 201 characters, an objective that '
     'nothing can make active'),
    ('cmr15_orders', cm_vec(patrols=[], first_nav=5, own_code=1), 'refused: no patrol in the list, wrong types'),
    ('cmr01_required', {'kind': 'campaign_mission', 'author': A, 'mission_name': 'x', 'border': {}, 'rewards': {},
                        'drop_points': [{}], 'objectives': [{}]},
     'refused: every required key missing, in the objects too; another kind\'s key; rewards that give nothing'),
    ('cmr02_types', {'kind': 'campaign_mission', 'author': A, 'name': 1, 'title': 2, 'operation': None, 'planet': 'Mars',
                     'location': ['x'], 'end_date': '28300110', 'short_brief': 3, 'long_brief': {}, 'won_text': 4,
                     'lost_text': True, 'next_mission': 5, 'media': 6, 'sound_vol': 7, 'success_wav': 8,
                     'end_cinematic_rec': 9, 'end_cinematic_smk': 10, 'straight_on': 'yes', 'objectives': {},
                     'drop_points': 'x', 'music': 'SS3', 'border': 5000, 'rewards': [1]},
     'refused: a wrong type for every key'),
    ('cmr03_names', cm_vec(name='x' * 32, next_mission='mc2.cs'), 'refused: a name of 32 characters, a next mission with .cs'),
    ('cmr04_names', cm_vec(name='mc 1', next_mission='AUX'), 'refused: a space in the name, a name Windows keeps'),
    ('cmr05_names', cm_vec(name='Campaign', next_mission='ha1'),
     'refused: the name of another file of the folder, the next mission a stock one'),
    ('cmr06_itself', cm_vec(next_mission='MC1'), 'refused: a mission that names itself as the next one, in another case'),
    ('cmr07_texts', cm_vec(title='', operation='  ', location='two\nlines', short_brief='two\nlines', long_brief='a\ttab',
                           won_text='caf\u00e9', lost_text='a\rb', end_date=100000000),
     'refused: an empty and a blank name, line breaks where one line is wanted, a tab, an accented letter, a carriage '
     'return, a date of 9 digits'),
    ('cmr08_files', cm_vec(media='brief.avi', sound_vol='sounds\\mc1.vol', success_wav='.wav', end_cinematic_rec='a b.rec',
                           end_cinematic_smk='x.rec', music=[], objectives=[{'short': 'x', 'picture': 'x.png'}] * 10),
     'refused: file names with another end, a folder, a space, nothing before the end; no track; ten objectives'),
    ('cmr09_objectives', cm_vec(objectives=[
        'x', {'short': '', 'primary': 'yes', 'start': 'Active', 'long': 5, 'picture': 'x.png', 'status': 'x'},
        {'short': 'two\nlines', 'long': 'a\ttab', 'picture': 7}]),
     'refused: an objective that is no object, wrong values in the others, an unknown key'),
    ('cmr10_no_primary', cm_vec(objectives=[{'short': 'Look', 'primary': False}],
                                drop_points=[{'name': 'MissionGroup/a', 'desc': 'a'}] * 4),
     'refused: no primary objective, four drop points'),
    ('cmr11_paths', cm_vec(
        drop_points=[5, {'name': 5, 'desc': ''}, {'name': 'NavPoints/NavAlpha', 'desc': 'a', 'x': 1}],
        border={'center': 'MissionGroup\\\\NavAlpha', 'warn_at': 999, 'lost_at': 9001, 'voice': 'nexus', 'y': 2}),
     'refused: a drop point that is no object, a number for a path, a path without MissionGroup, a doubled \\, distances '
     'out of range, an unknown voice, unknown keys'),
    ('cmr12_border', cm_vec(objectives=None, border={'center': 'MissionGroup/a"b', 'warn_at': 3000, 'lost_at': 3000},
                            drop_points=[{'name': 'MissionGroup/a /b', 'desc': 'a'}, {'name': 'MissionGroup/', 'desc': 'a'}]),
     'refused: no objectives, a quote in a path, equal distances, a space at the end of a name, a path that ends with /'),
    ('cmr13_rewards', cm_vec(rewards={
        'tech_level': 11, 'gold': 5, 'vehicles': 'all',
        'weapons': [101, {}, {'planet': 'Mars', 'id': 5, 'count': 0}, {'planet': 'mars', 'id': 1e21, 'count': 100}],
        'components': [{'planet': -1, 'id': 101.5, 'count': 1.5, 'name': 'x'}],
        'pilots': [{}, {'planet': 'stash', 'id': 0, 'count': 1}]}),
     'refused: rewards with a tech level of 11, an unknown key, no list, items with keys missing, ids no stock file defines, '
     'counts out of range, the player\'s own stores for a pilot'),
]
# ==== kind campaign_mission: end ====

# ==== kind campaign_folder: start ====
def cf_mission(name, **kw):
    """The minimal mission of the vectors above as an item of the list, with these keys changed; None takes a key out."""
    s = cm_vec(name=name, kind=None, author=None)
    for k in kw:
        if kw[k] is None:
            del s[k]
        else:
            s[k] = kw[k]
    return s


def cf_vec(missions, **kw):
    s = {'kind': 'campaign_folder', 'author': A, 'folder': 'My Campaign', 'campaign': {'start_date': 28300101},
         'missions': missions}
    s.update(kw)
    return s


# the example of the manual's section 25
CF_DUST_ROAD = {
    'kind': 'campaign_folder', 'author': 'me', 'folder': 'Dust Road',
    'campaign': {'start_date': 28300101},
    'missions': [
        {'name': 'dr1', 'title': 'First Light', 'operation': 'Dust Road', 'planet': 'mars', 'location': 'Tharsis',
         'end_date': 28300110, 'short_brief': 'Clear the road.',
         'long_brief': 'Go to Nav Alpha and clear the road.', 'won_text': 'The road is open.',
         'lost_text': 'The road stays closed.', 'music': ['SS3'],
         'objectives': [{'short': 'Clear the road'}]},
        {'name': 'dr2', 'title': 'The Convoy', 'operation': 'Dust Road', 'planet': 'mars', 'location': 'Tharsis',
         'end_date': 28300205, 'short_brief': 'Bring the convoy through.',
         'long_brief': 'Three trucks must reach Nav Bravo.', 'won_text': 'The trucks are through.',
         'lost_text': 'The trucks are lost.', 'music': ['SS4'],
         'objectives': [{'short': 'Protect the trucks'},
                        {'short': 'Lose no truck at all', 'primary': False}],
         'border': {'center': 'MissionGroup/NavPoints/NavBravo', 'warn_at': 3800, 'lost_at': 4200}},
        {'name': 'dr3', 'title': 'Road\'s End', 'operation': 'Dust Road', 'planet': 'venus', 'location': 'Beta Regio',
         'short_brief': 'Take the gate.', 'long_brief': 'The road ends at the gate. Take it.',
         'won_text': 'The gate is ours.', 'lost_text': 'The gate holds.', 'music': ['Cyberntx'],
         'objectives': [{'short': 'Take the gate', 'picture': 'dr3_obj1.bmp'}]}],
    'news': [
        {'date': 28291230, 'source': 'news_net', 'ticker': 'Road to Tharsis closed.',
         'text': 'Nobody has passed the road for a week.'},
        {'date': 28300108, 'source': 'mars_rebel', 'ticker': 'The road is open again.',
         'text': 'A lone pilot cleared the road to Tharsis.'},
        {'date': 28300203, 'source': 'police', 'ticker': 'Convoy reaches the city.',
         'text': 'Three trucks came in last night.'}],
    'events': [
        {'date': 28290412, 'title': 'The road is built', 'text': 'It joins Tharsis and the mines.'}]}

VECTORS += [
    ('cf01_minimal', cf_vec([cf_mission('mc1', end_date=None)]),
     'campaign folder of one mission, the required keys only: the campaign takes the folder\'s name, the last mission has the '
     'date 99999999; warnings that there is no news and no timeline'),
    ('cf02_three_missions', CF_DUST_ROAD,
     'campaign folder of three missions with news and events, the example of the manual; one mission names a picture, a '
     'warning'),
    ('cf03_full', cf_vec([
        cf_mission('mc1', planet='temperate', media='mc1_brief.bmp', sound_vol='mc1.vol', success_wav='mc1_won.wav',
                   end_cinematic_rec='cin_mc2.rec', end_cinematic_smk='cin_mc2.smk', straight_on=True,
                   objectives=[{'short': 'Clear the road', 'picture': 'mc1_obj1.bmp'},
                               {'short': 'Look around', 'picture': 'MC1_OBJ1.BMP', 'primary': False}],
                   drop_points=[{'name': 'MissionGroup\\DropPointGroup1\\north', 'desc': 'North End'},
                                {'name': 'MissionGroup/NavPoints/NavAlpha', 'desc': 'Nav Alpha'}],
                   border={'center': 'MissionGroup/NavPoints/NavAlpha', 'warn_at': 3800, 'lost_at': 4200},
                   rewards={'tech_level': 10, 'vehicles': [{'planet': 'temperate', 'id': 1, 'count': 1}]}),
        cf_mission('a_mission_with_31_letters_as_na', title='The "Long" Road', planet='europa', end_date=28300120.0)],
        exe='1000', line_end='lf', folder='Dawn_2-A (Mars)',
        campaign={'name': 'Dawn (Alliance)', 'start_date': 28300101.0, 'player_race': 'human_imperial',
                  'player_team': 'yellow', 'tech_level': 9, 'use_planet_inv': False,
                  'pilot_file': 'campaign\\Dawn_2-A (Mars)\\datPilot_dawn.cs', 'inventory_file': 'HU_planet_init.cs',
                  'cinematic_rec': 'cin_mc1.rec', 'campaign_end_smk': 'human_finale.smk'},
        events=[CT_ITEM, ct_item(date=28300115)]),
     'campaign folder, every key of the campaign, a timeline and no news; the files the spec names are listed in readme.txt, '
     'each once; with use_planet_inv false no warning for a planet the stock file does not fill'),
    ('cf04_crlf_cybrid', cf_vec([
        cf_mission('mc1', planet='mercury', end_date=3584500), cf_mission('mc2', planet='desert', end_date=None)],
        line_end='crlf', folder='Cybrid Too', campaign={'start_date': 3583860, 'player_race': 'cybrid'},
        news=[cn_item(date=3583858, source='machinator')], events=[ct_item(date=3583800)]),
     'campaign folder of a Cybrid campaign with CR LF line ends: the stock Cybrid pilot and inventory files, dates of seven '
     'digits, the last mission has the date 9999999'),
    ('cf05_warnings', cf_vec([
        cf_mission('aa3', planet='ice', end_date=28300101), cf_mission('mc2', planet='moon', end_date=28300101),
        cf_mission('mc3', end_date=28300120), cf_mission('mc4', planet='titan', straight_on=True, end_date=28300120)],
        folder='A Long Campaign Name', campaign={'start_date': 28300101, 'player_team': 'red'},
        news=[cn_item(date=28300101), cn_item(date=28300120, ticker='t' * 76), cn_item(date=28300121),
              cn_item(date=28300122)],
        events=[ct_item(date=8870), ct_item(date=28300121)]),
     'campaign folder with warnings: equal dates of missions, news on the day the campaign starts, news and an event after the '
     'start of the last mission, planets the stock inventory file does not fill, straight on after the last mission, and the warnings of the '
     'other four kinds with their place'),
    ('cf06_one_mission_late_news', cf_vec([cf_mission('mc1')], campaign={'start_date': 28300101, 'pilot_file': 'mypilots.cs'},
        news=[cn_item(date=28291231), cn_item(date=28300105)]),
     'campaign folder of one mission with news dated after the start: nobody reads it, a warning; news and no timeline'),
    ('cf07_news_on_a_mission_s_day', cf_vec([
        cf_mission('mc1', end_date=28300110), cf_mission('mc2', end_date=28300120), cf_mission('mc3', end_date=28300130)],
        news=[cn_item(date=28300100), cn_item(date=28300110, ticker='Twice.'), cn_item(date=28300120, ticker='Once.')],
        events=[ct_item(date=28300101)]),
     'campaign folder with news on the day a mission ends: the ticker has it twice, a warning (item 2), but not on the day the '
     'last mission but one ends (item 3); an event on the start date is early enough'),
    ('cfr01_required', {'kind': 'campaign_folder', 'author': A, 'name': 'x'},
     'refused: no folder, no campaign, no missions, a key of another kind'),
    ('cfr02_empty', cf_vec([], campaign={}, news=[], events=[]),
     'refused: a campaign without a start date, empty lists'),
    ('cfr03_types', cf_vec({'name': 'mc1'}, folder='Human', campaign=[28300101], news='none', events=[5]),
     'refused: a wrong type for the campaign and each list, the folder of a stock campaign'),
    ('cfr04_missions', cf_vec([
        'mc1', {}, cf_mission('mc3', next_mission='mc4', mission_name='x', title=''), cf_mission('MC3'),
        cf_mission('mc5.cs', objectives=[{'short': 5}], end_date=28300111), cf_mission('ha1', end_date=28300112),
        cf_mission('Ha1', end_date=28300113, planet=['mars'])]),
     'refused: missions that are no object, have no keys, name the next mission themselves, have a name twice (in another '
     'case), a stock name or a name with .cs; each fault has its place in front and is told once'),
    ('cfr05_dates', cf_vec([
        cf_mission('mc1', end_date=28291231), cf_mission('mc2', end_date=28300110), cf_mission('mc3', end_date=28300109),
        cf_mission('mc4', end_date='28300110'), cf_mission('mc5', end_date=None), cf_mission('mc6', end_date=28300108)]),
     'refused: an end date before the start, one before that of the mission before it (across refused ones too), text for a '
     'date, a missing date that is not the last'),
    ('cfr06_human_digits', cf_vec([cf_mission('mc1', end_date=2830011), cf_mission('mc2', end_date=100000000)],
                                  campaign={'start_date': 2830010, 'player_race': 'human_rebel'}),
     'refused: dates of seven and of nine digits in a campaign with a human player'),
    ('cfr07_cybrid_digits', cf_vec([cf_mission('mc1', end_date=358450), cf_mission('mc2', end_date=99999999)],
                                   campaign={'start_date': 28300101, 'player_race': 'cybrid'}),
     'refused: dates of six and of eight digits in a campaign with a Cybrid player'),
    ('cfr08_campaign', cf_vec([cf_mission('mc1')], campaign={
        'start_date': -1, 'cur_date': 28300101, 'cur_mission': 'mc1', 'name': 'a "b"', 'player_race': 'human',
        'inventory_file': 5, 'pilot_file': 'pilots', 'tech_level': 11, 'use_planet_inv': 'no'}),
     'refused: keys the tool fills in itself, and wrong values of the others, each with its place in front'),
    ('cfr09_nothing_old', cf_vec([cf_mission('mc1', end_date=28300110), cf_mission('mc2')],
                                 news=[cn_item(date=28300102)], events=[ct_item(date=28300105), ct_item(date=28300103)]),
     'refused: news and events that all begin after the campaign\'s start'),
    ('cf09_made_maps', cf_vec([
        cf_mission('mc1', end_date=28300110, mis_made=True, own_code=True, first_nav='MissionGroup/NavAlpha'),
        cf_mission('mc2', end_date=28300205, own_code=False, patrols=[{'group': 'MissionGroup/Raiders', 'path': 'MissionGroup/RaiderPath'}],
                   first_nav='MissionGroup/NavAlpha', border={'center': 'MissionGroup/NavAlpha', 'warn_at': 3000, 'lost_at': 3500},
                   objectives=[{'short': 'a', 'destroy': {'class': 'Raiders', 'group': 'MissionGroup/Raiders'}}]),
        cf_mission('mc3', end_date=None)], news=[CN_ITEM, dict(CN_ITEM, date=28300101)]),
     'campaign folder with one map that another tool makes, one mission with the author\'s code in a file of its own, one without a place for it, '
     'one with the marked place'),
    ('cf10_all_made', cf_vec([cf_mission('mc1', mis_made=True, own_code=False)]),
     'campaign folder of one mission whose map another tool makes, without code of the author\'s own'),
    ('cf08_europa_own_stores', cf_vec([
        cf_mission('mc1', planet='europa', end_date=28300110), cf_mission('mc2', planet='ice', end_date=None)],
        campaign={'start_date': 28300101, 'inventory_file': 'campaign\\My Campaign\\my_stores.cs'},
        news=[cn_item(date=28291231)], events=[ct_item(date=28291231)]),
     'campaign folder with an inventory file of its own: no warning for a planet, europa and one the stock file leaves empty'),
    ('cfr10_seven_digits_human', cf_vec([cf_mission('mc1', end_date=28300110), cf_mission('mc2')],
                                        news=[cn_item(date=28291231), cn_item(date=2829123), cn_item(date=2830010)],
                                        events=[ct_item(date=8870), ct_item(date=2829123)]),
     'refused: news and events with dates of seven digits in a campaign with a human player, told once for each list; a short '
     'date has its warning'),
    ('cfr11_eight_digits_cybrid', cf_vec(
        [cf_mission('mc1', planet='moon', end_date=3584500), cf_mission('mc2', planet='moon', end_date=None)],
        campaign={'start_date': 3583860, 'player_race': 'cybrid'},
        news=[cn_item(date=28291231)], events=[ct_item(date=8870), ct_item(date=28290412)]),
     'refused: news and events with dates of eight digits in a campaign with a Cybrid player; no second message that nothing '
     'is old enough'),
    ('cfr13_own_code_file', cf_vec([cf_mission('mc1', end_date=28300110, own_code=True), cf_mission('MC1_code')]),
     'refused: a mission with the name of the file for another mission\'s code'),
    ('cfr12_own_files', cf_vec([cf_mission('mc1', end_date=28300110), cf_mission('mc2')],
                               campaign={'start_date': 28300101, 'pilot_file': 'campaign\\My Campaign\\Campaign.cs',
                                         'inventory_file': 'MC2.cs'}),
     'refused: a pilot file and an inventory file with the names of files the tool writes, campaign.cs and a mission\'s '
     'script, in another case'),
]
# ==== kind campaign_folder: end ====

# ==== kind four_horsemen: start ====
FH_FOUR = [{'x': -1200, 'y': 800}, {'x': 1300, 'y': 750}, {'x': 1100, 'y': -900}, {'x': -1000, 'y': -1100}]


def fh_vec(*maps, **kw):
    s = {'kind': 'four_horsemen', 'author': A, 'maps': [{'mission': m, 'bases': b} for m, b in maps]}
    s.update(kw)
    return s


VECTORS += [
    ('fh01_minimal', fh_vec(('DM_My_Map', FH_FOUR)),
     'one map for Rock\'s Four Horsemen with four bases'),
    ('fh02_several_crlf', fh_vec(('DM_My_Map', FH_FOUR), ('Old Quarry', FH_FOUR[::-1]),
                                 ('DM_Edge', [{'x': -12288, 'y': 12288}, {'x': 12288, 'y': -12288.0}, {'x': 0, 'y': 0}, {'x': -0.0, 'y': 896}]),
                                 exe='1000', line_end='crlf'),
     'three maps, a name with a space, bases on the edge of the terrain, whole numbers written 12288.0 and -0.0, two bases as far '
     'apart as the nearest of the library\'s list, retail 1.000, CR LF'),
    ('fh03_fewer_and_near', fh_vec(('DM_Two', FH_FOUR[:2]),
                                   ('DM_Close', [{'x': 0, 'y': 0}, {'x': 895, 'y': 0}, {'x': 0, 'y': 895}, {'x': 2000, 'y': 2000}])),
     'a map with two bases; a map with bases near each other, told once (warnings)'),
    ('fh04_stock_maps', fh_vec(('dm_impact', FH_FOUR), ('DM_Sacrifice_to_Bast', FH_FOUR[:3]), ('DM_Terran_conquest', FH_FOUR),
                               ('DM_Lunacy', FH_FOUR), ('DM_City_on_the_Edge', FH_FOUR[:3]), ('CTF_Titanic_Assault', FH_FOUR[:2])),
     'stock maps: two of the library\'s own list, one of Rock\'s list, one with four bases of its own, one with two, a team map '
     '(warnings)'),
    ('fh05_rocks_own_maps', fh_vec(('DM_Moonstrike', FH_FOUR)),
     'only a map of Rock\'s own list: the head has no lines for the server\'s list (warning)'),
    ('fh06_near_a_library_place', fh_vec(('DM_Impact', [{'x': 143, 'y': 944}, {'x': -239, 'y': -526}])),
     'two bases for a map of the library\'s own list, the first on a place that the library keeps for a base left out (warnings)'),
    ('fhr01_no_maps', {'kind': 'four_horsemen', 'author': A, 'mission_name': 'DM_X'},
     'refused: no maps, a key of another kind'),
    ('fhr02_items', {'kind': 'four_horsemen', 'author': A, 'maps': [
        'DM_X', {}, {'mission': 5, 'bases': {'x': 1, 'y': 2}}, {'mission': 'a"b', 'bases': FH_FOUR[:1]},
        {'mission': 'DM_X ', 'bases': FH_FOUR + [{'x': 1, 'y': 1}]}, {'mission': 'DM_X.mis', 'bases': FH_FOUR},
        {'mission': 'DM_X', 'bases': FH_FOUR, 'planet': 'mars'}, {'mission': 'dm_x', 'bases': FH_FOUR}]},
     'refused: an item not an object, no name and no bases, a name not text, with a quote, with a space at its end, with .mis; '
     'bases not a list, one base, five bases; an unknown key; a map twice (any case)'),
    ('fhr03_bases', {'kind': 'four_horsemen', 'author': A, 'maps': [
        {'mission': 'DM_X', 'bases': [5, {}, {'x': 12289, 'y': -12289, 'z': 1}, {'x': 1.5, 'y': '2'}]},
        {'mission': 'DM_Y', 'bases': [{'x': 100, 'y': 200}, {'x': 3000, 'y': 200}, {'x': 100.0, 'y': 200}]}]},
     'refused: a base not an object, no x and no y, a place off the terrain, an unknown key, a fraction, text for a number, two '
     'bases on one place'),
    ('fhr04_no_file_name', fh_vec(('DM_A|B', FH_FOUR)), 'refused: a map name with a character no file name can have'),
]
# ==== kind four_horsemen: end ====

# ==== kind mode_on_stock_map: start ====
def mo_vec(mode, stock_map, mission_name, **kw):
    s = {'kind': 'mode_on_stock_map', 'author': A, 'mode': mode, 'stock_map': stock_map, 'mission_name': mission_name}
    s.update(kw)
    return s


VECTORS += [
    ('mo01_cnh_minimal', mo_vec('capture_and_hold', 'DM_Avalanche', 'CnH_Avalanche', bases=[
        {'pad': 'YellowZen', 'name': 'the Middle'}, {'pad': 'PurpleZen', 'name': 'the Purple Pad'}]),
     'Capture and Hold on DM_Avalanche: the usual teams, the stock map\'s own music and sounds; the second pad answers by its name '
     'and by another script class'),
    ('mo02_cnh_full_crlf', mo_vec('capture_and_hold', 'dm_the_guardian', 'cnh_Guardian', line_end='crlf', exe='1000',
                                  teams=['red', 'blue', 'purple'], music=['Purge'], planet_sound='mars', bases=[
        {'pad': 'MissionGroup/Triggers/RedHeal', 'name': 'the Red Base', 'points': 15, 'seconds_to_hold': 30.0,
         'spoils': ['MissionGroup/RedBase/Turrets/T1', 'missiongroup\\redbase\\turrets\\t2']},
        {'pad': 'missiongroup\\triggers\\blueammo', 'name': 'the Blue Base', 'spoils': []}]),
     'Capture and Hold with every key: pads by their paths, with / and with \\, in any case, turrets that go to the team; the map '
     'has functions of its own that are missing (warning); retail 1.000, CR LF'),
    ('mo03_cnh_ctf_map', mo_vec('capture_and_hold', 'CTF_Winter_Wasteland', 'CnH_Winter', bases=[
        {'pad': 'BlueHeal', 'name': 'the Blue Pad'}, {'pad': 'PurpleHeal', 'name': 'the Purple Pad'}]),
     'Capture and Hold on a capture the flag map: the teams it has drop points for, its weather sound too (warning)'),
    ('mo04_cnh_teams_warning', mo_vec('capture_and_hold', 'DM_City_on_the_Edge', 'CnH_City', teams=['yellow', 'red', 'purple'],
                                      bases=[{'pad': 'RedZen', 'name': 'the Red Pad'}]),
     'teams the map has no drop points for (warnings)'),
    ('mo05_king_minimal', mo_vec('king_of_the_hill', 'DM_Avalanche', 'KOTH_Avalanche'),
     'King of the Hill, a deathmatch: the throne is the pad nearest the middle of the teams\' drop points'),
    ('mo06_king_full', mo_vec('king_of_the_hill', 'DM_Bloody_Brunch', 'KOTH_Brunch', team_play=True, teams=['yellow', 'purple'],
                              throne='YellowAmmo', king_range=300, warn_range=250, music=['SS3', 'Gnash'], planet_sound='venus'),
     'King of the Hill in teams, every key; the throne answers by its name YellowAmmo and by its script class ZenAmmo'),
    ('mo07_king_war_map', mo_vec('king_of_the_hill', 'WAR_Martian_Standoff', 'KOTH_Standoff'),
     'a map with weather, turrets, computer vehicles and functions of its own (warnings); the usual teams are not both there'),
    ('mo08_overrun_minimal', mo_vec('overrun', 'DM_Avalanche', 'OV_Avalanche'),
     'Overrun: the pad nearest the purple marker starts the game, one generator is the target'),
    ('mo09_overrun_full', mo_vec('overrun', 'DM_State_of_Confusion', 'OV_Confusion', attacker_tech=3, music=['SS1'],
                                 planet_sound='mars', drop_zones=[0, 0, 1, 3, 6, 3, 1, 0], start_pad='PurpleAmmo'),
     'Overrun with every key; two kinds of generator (warning: a function of the stock map is missing)'),
    ('mo10_overrun_leave', mo_vec('overrun', 'DM_Avalanche', 'OV_Far_Start', start_pad='YellowAmmo'),
     'a start pad whose stock functions have an onLeave of their own, which is kept'),
    ('mo11_king_circular_logic', mo_vec('king_of_the_hill', 'CTF_Circular_Logic', 'KOTH_Circles'),
     'a throne whose trigger is 5.5 m above its pad: the flag stands on the pad; the map\'s own zen pads did more (warnings)'),
    ('mo12_cnh_war_map', mo_vec('capture_and_hold', 'WAR_Martian_Standoff', 'CnH_Standoff', bases=[
        {'pad': 'YellowAmmo', 'name': 'the Yellow Depot'}, {'pad': 'RedAmmo', 'name': 'the Red Depot'}]),
     'Capture and Hold on a map with computer vehicles, which the library does not tell from players (warnings)'),
    ('mo13_silent_planet', mo_vec('king_of_the_hill', 'DM_Mercury_Rising', 'KOTH_Mercury', planet_sound='mercury'),
     'a planet whose function plays nothing, in a kind without a key for the weather (warning)'),
    ('mo14_silent_planet_windy', mo_vec('king_of_the_hill', 'CTF_Winter_Wasteland', 'KOTH_Waste', planet_sound='temperate'),
     'the same on a map that brings its own wind: nothing is suggested (warnings)'),
    ('mor01_nothing', {'kind': 'mode_on_stock_map', 'author': A}, 'refused: no mode, no map, no name'),
    ('mor02_types', mo_vec('Overrun', 5, 'OV X', music=[], trigger='x'),
     'refused: a mode in the wrong case, a map not text, a name with a space, no tracks, an unknown key'),
    ('mor03_cnh_bases', mo_vec('capture_and_hold', 'DM_Avalanche', 'DM_Avalanche_2', teams=['red'], throne='YellowZen', bases=[
        5, {}, {'pad': 'YellowPad', 'name': ' '}, {'pad': 5, 'name': 'a"b', 'points': -1, 'trigger': 'x'},
        {'pad': 'YellowZen', 'name': 'A', 'spoils': 'x'},
        {'pad': 'missiongroup/triggers/yellowzen', 'name': 'B', 'seconds_to_hold': 0, 'spoils': ['MissionGroup/T1', 5]}]),
     'refused: another mode\'s key, the name of a deathmatch map, one team; a base not an object, one with nothing, an unknown pad, a '
     'pad not text, a pad twice, wrong names and numbers, an unknown key, spoils not a list and not of this map'),
    ('mor04_cnh_no_bases', mo_vec('capture_and_hold', 'DM_Lunacy', 'CnH_Lunacy', bases=[]), 'refused: an empty list of bases'),
    ('mor05_king_values', mo_vec('king_of_the_hill', 'DM_Avalanche', 'KOTH_X', throne='Red', king_range=49, team_play='yes',
                                 bases=[], warn_range=2.5),
     'refused: another mode\'s key, an unknown pad, a distance too small, a fraction, text for true or false'),
    ('mor06_king_ranges', mo_vec('king_of_the_hill', 'DM_Avalanche', 'KOTH_X', warn_range=200),
     'refused: the King is warned no sooner than he loses the crown'),
    ('mor07_no_pads', mo_vec('king_of_the_hill', 'Starsiege_Football', 'KOTH_X'), 'refused: a map with no pad'),
    ('mor08_not_stock', mo_vec('capture_and_hold', 'DM_My_Map', 'CnH_X', bases=[]), 'refused: a map that did not come with the game'),
    ('mor09_overrun_no_base', mo_vec('overrun', 'DM_Lunacy', 'OV_X'), 'refused: a map with no purple nav marker where Overrun looks'),
    ('mor10_overrun_no_target', mo_vec('overrun', 'DM_Moonstrike', 'OV_X'), 'refused: a purple base whose generator has no script class'),
    ('mor11_overrun_values', mo_vec('overrun', 'DM_The_Guardian', 'OV_X', start_pad='YellowHeal', attacker_tech=4, drop_zones=[1]),
     'refused: a start pad out of the players\' reach, and the refusals of overrun_map'),
    ('mor12_circular_logic', mo_vec('capture_and_hold', 'CTF_Circular_Logic', 'CnH_X', bases=[
        {'pad': 'RedZen', 'name': 'the East Pad'}, {'pad': 'trigger1', 'name': 'the Middle'}]),
     'refused: a pad that no path reaches, as another object has its path'),
    ('mor13_king_range_alone', mo_vec('king_of_the_hill', 'DM_Avalanche', 'KOTH_X', king_range=120),
     'refused: a king_range below the usual warn_range, which counts as none was given'),
    ('mor14_king_ranges_both', mo_vec('king_of_the_hill', 'DM_Avalanche', 'KOTH_X', king_range=300, warn_range=300),
     'refused: both distances given, and equal'),
    ('mor15_bare_name', mo_vec('overrun', 'DM_Avalanche', 'ov_'), 'refused: a name that is only the mode\'s prefix'),
]
# ==== kind mode_on_stock_map: end ====

# ==== kind cinematic: start ====
def ci_vec(where, shots, **kw):
    s = {'kind': CIN_KIND, 'author': A, 'name': 'cin_scene', 'where': where, 'shots': shots}
    s.update(kw)
    return s


def ci_line(speeds, distances):
    """Camera points in a line to the north, at 90 m; a distance below 0 leads back."""
    out, y = [], 0
    for v, d in zip(speeds, [0] + distances):
        y += d
        out.append({'x': 0, 'y': y, 'z': 90, 'speed': v})
    return out


CI_ONE = {'camera': 'path', 'path': 'path1', 'seconds': 10}
CI_HERC = 'MissionGroup/scene/herc1'
CI_GROUP = 'MissionGroup/rebelGroup'
VECTORS += [
    # the four outlines of the guide to cinematics (docs/CINEMATICS.md), their seconds and names
    ('ci01_intro', ci_vec('own_mission', [
        {'camera': 'path', 'path': 'path1', 'seconds': 33, 'points': ci_line([50, 75, 100, 100, 100, 50], [400, 900, 1000, 1000, -3500]),
         'say': [{'waypoint': 2, 'file': 'cin_ha_01.wav'}, {'waypoint': 4, 'file': 'cin_ha_02.wav'}],
         'do': [{'waypoint': 2, 'action': 'guard', 'who': CI_GROUP + '2', 'path': 'MissionGroup/rebelPath2'}]},
        {'camera': 'path', 'path': 'path2', 'seconds': 8, 'colour': 'green', 'points': ci_line([100, 100, 100, 100], [600, 600, -1500]),
         'say': [{'at': 6.5, 'file': 'cin_ha_03.wav'}]},
        {'camera': 'path', 'path': 'path3', 'seconds': 19, 'points': ci_line([2.5, 3.5, 5, 0.000001, 2.5], [20, 40, 40, -110]),
         'do': [{'waypoint': 2, 'action': 'speed', 'who': CI_GROUP + '3', 'speed': 'low'},
                {'waypoint': 2, 'at': 1, 'action': 'guard', 'who': CI_GROUP + '3/rebel1', 'path': 'MissionGroup/rebelPath3'},
                {'waypoint': 2, 'at': 2, 'action': 'guard', 'who': CI_GROUP + '3/rebel2', 'path': 'MissionGroup/rebelPath4'},
                {'waypoint': 2, 'at': 3, 'action': 'guard', 'who': CI_GROUP + '3/tank1', 'path': 'MissionGroup/rebelPath5'}]}],
        name='cin_intro', music='scene1.wav', end={'fade': 2},
        groups=[{'group': CI_GROUP + '1', 'leader': CI_GROUP + '1/rebel1', 'formation': 'line', 'speed': 'high', 'path': 'MissionGroup/rebelPath1'}]),
     'outline 1 of the guide: a campaign intro, three camera paths with their points'),
    ('ci02_convoy', ci_vec('own_mission', [
        {'camera': 'path', 'path': 'path1', 'seconds': 11.75, 'out': 0.5, 'black': 0.25, 'say': [{'at': 4, 'file': 'cin_ha_02.wav'}]},
        {'camera': 'tower', 'object': 'MissionGroup/convoy/lead', 'place': [-285, 1640, 57.5], 'seconds': 13.35, 'in': 0.5, 'black': 0.1,
         'say': [{'at': 2.25, 'file': 'cin_ha_03.wav'}]},
        {'camera': 'path', 'path': 'path2', 'seconds': 20, 'say': [{'at': 3, 'file': 'cin_hc_02.wav'}]}],
        name='cin_convoy', music='scene1.wav', end={'fade': 2},
        groups=[{'group': 'MissionGroup/convoy', 'leader': 'MissionGroup/convoy/lead', 'formation': 'line', 'speed': 'low',
                 'path': 'MissionGroup/roadPath', 'shot': 1, 'at': 3}]),
     'outline 2 of the guide: a convoy on the road, a tower camera between two paths'),
    ('ci03_arrival', ci_vec('own_mission', [
        {'camera': 'path', 'path': 'path1', 'seconds': 12.1, 'out': 0.5, 'black': 0.1, 'say': [{'at': 2, 'file': 'cin_hc_01.wav'}],
         'do': [{'at': n - 0.5, 'action': 'drop_pod', 'who': 'MissionGroup/lander/herc%d' % n, 'marker': 'MissionGroup/landing/spot%d' % n}
                for n in (1, 2, 3)]},
        {'camera': 'path', 'path': 'path2', 'seconds': 13.25, 'in': 0.5, 'black': 0.25, 'say': [{'at': 3, 'file': 'cin_hc_02.wav'}],
         'do': [{'at': 2.5, 'action': 'guard', 'who': 'MissionGroup/lander/herc1', 'path': 'MissionGroup/walkPath1'},
                {'at': 5, 'action': 'guard', 'who': 'MissionGroup/lander/herc2', 'path': 'MissionGroup/walkPath2'}]},
        {'camera': 'flyby', 'object': 'MissionGroup/lander/herc1', 'offset': [-8, 60, 0], 'seconds': 10.75, 'in': 0.5}],
        name='cin_arrival', music='scene3.wav', groups=[{'group': 'MissionGroup/lander'}], end={'fade': 2}),
     'outline 3 of the guide: an arrival by drop pod, a fly-by camera last'),
    ('ci04_inside_a_mission', ci_vec('in_mission', [
        {'camera': 'path', 'path': 'path1', 'seconds': 10.25, 'points': ci_line([5, 4, 3, 3, 0.000001, 3], [25, 25, 25, 25, -112.5]),
         'say': [{'at': 3.75, 'file': 'GEN_OC01.wav'}]}], name='gate', end={'fade': 0.5}),
     'outline 4 of the guide: a scene inside a mission, with the way back to the cockpit'),
    ('ci05_everything', ci_vec('own_mission', [
        {'camera': 'orbit', 'object': 'MissionGroup\\scene\\herc1', 'seconds': 8.0, 'out': 0},
        {'camera': 'orbit', 'object': CI_HERC, 'distance': 45.5, 'azimuth': -90, 'incidence': 12.125, 'seconds': 6, 'colour': 'own',
         'own_colour': [0.76, 0.5, 1], 'say': [{'file': 'one.wav'}, {'at': 0.5, 'file': 'two.WAV', 'channel': 3}]},
        {'camera': 'dominant', 'object': CI_HERC, 'other': 'MissionGroup/scene/herc2', 'seconds': 9, 'colour': 'white', 'in': 2.0, 'black': 3,
         'code': '// a line of the author\'s own\nif( $x == 1 )\n{\n   echo( "a \\" ( quote", \'{\' ); # and {\n}\n\nsetSkyMaterialListTag( 0 );'},
        {'camera': 'dominant', 'object': CI_HERC, 'other': 'MissionGroup/scene/herc2', 'offset': [-0.5, -100, 25.001], 'seconds': 7, 'colour': 'black', 'out': 0,
         'do': [{'action': 'attack', 'who': 'MissionGroup/red', 'target': 'MissionGroup/blue'},
                {'at': 1, 'action': 'speed', 'who': 'MissionGroup/red', 'speed': 'high'},
                {'at': 1.25, 'action': 'speed', 'who': 'MissionGroup/blue', 'speed': 'medium'},
                {'at': 2, 'action': 'damage', 'who': 'MissionGroup/blue/herc1', 'amount': 25000.0},
                {'at': 3, 'action': 'animation', 'who': 'MissionGroup/ships/ship1'}]},
        {'camera': 'path', 'path': 'path_2', 'seconds': 4, 'out': 0},
        {'camera': 'flyby', 'object': CI_HERC, 'seconds': 5.55, 'colour': 'green'}],
        name='cin_everything', line_end='crlf', exe='1000', widescreen=True, stars=True, preload=['cin_ha.ted#2.dtb', 'cin_ha.ted#5.dtb'],
        end={'fade': 1.5, 'then': 'back'},
        groups=[{'group': 'MissionGroup/red', 'leader': 'MissionGroup/red/herc1', 'formation': 'places',
                 'places': [{'x': 20, 'y': -20}, {'x': -20, 'y': -20}, {'x': -40, 'y': -40}], 'path': 'MissionGroup/redPath'},
                {'group': 'MissionGroup/blue', 'speed': 'medium', 'path': 'MissionGroup/bluePath', 'shot': 2}]),
     'every camera, every action, own lines, cuts, a colour of its own, the way back, CR LF, exe 1000'),
    ('ci06_to_the_debriefing', ci_vec('in_mission', [
        {'camera': 'flyby', 'object': CI_HERC, 'offset': [-20, 80, 30], 'seconds': 7, 'in': 0.5},
        {'camera': 'path', 'path': 'path1', 'seconds': 12, 'colour': 'white', 'say': [{'file': 'won.wav'}]}],
        widescreen=False, music='', end={'then': 'debrief'}),
     'inside a mission: ends in the debriefing, an object camera first, no black bars'),
    ('ci07_warnings', ci_vec('own_mission', [
        {'camera': 'path', 'path': 'path1', 'seconds': 30, 'in': 1, 'out': 0, 'colour': 'white', 'black': 0.5, 'points': ci_line([10, 10, 5], [50, 50]),
         'say': [{'file': 'one.wav'}, {'at': 1.99, 'file': 'two.wav'}, {'at': 3, 'file': 'three.wav', 'channel': 3},
                 {'waypoint': 3, 'at': 25, 'file': 'late.wav'}]},
        {'camera': 'path', 'path': 'path2', 'seconds': 12, 'out': 2, 'black': 1,
         'points': [{'x': 0, 'y': 0, 'z': 90, 'speed': 0.5}, {'x': 40, 'y': 0.5, 'z': 90, 'speed': 0.001}, {'x': 50, 'y': -30.125, 'z': 101, 'speed': 1000}],
         'do': [{'waypoint': 3, 'action': 'animation', 'who': 'MissionGroup/door'}]}]),
     'every warning: a path too short, points not reached, voices too near, keys that change nothing, a last path that does not stop'),
    ('ci08_minimal', ci_vec('own_mission', [CI_ONE]), 'one shot along a camera path; nothing is known of its last point'),
    ('cir01_required', {'kind': CIN_KIND, 'author': A}, 'refused: where, name and shots are required'),
    ('cir02_empty', ci_vec('own', [], name='cin_HA'), 'refused: no shots; the name of a script of the game; no such place'),
    ('cir03_wrong_types', ci_vec('own_mission', ['path1', {'camera': 'path', 'path': 'path1', 'seconds': '5', 'say': {}, 'do': 'x', 'points': 'x', 'code': ' '},
                                                 {'camera': 'path', 'path': 'path9', 'seconds': 1e21, 'say': ['x'], 'do': ['x'], 'points': [7, {}], 'code': 5}],
                                 name='1cin', end=2, groups={}, widescreen=1, stars='yes', preload='x', music=5),
     'refused: other types than the keys take, a name with a digit in front'),
    ('cir04_shot_keys', ci_vec('own_mission', [{}, {'camera': 'path', 'seconds': 5, 'object': CI_HERC, 'offset': [1, 2, 3]},
                                               {'camera': 'flyby', 'path': 'path1', 'seconds': 0.5}, {'camera': 'tower', 'object': 'herc1', 'seconds': 700},
                                               {'camera': 'orbit', 'object': CI_HERC, 'distance': 0, 'seconds': 5.005, 'place': [1, 2]},
                                               {'camera': 'dominant', 'object': CI_HERC, 'offset': [1, 2, 'x'], 'seconds': 5, 'zoom': 2}]),
     'refused: required keys of a shot, keys of another camera, numbers out of range'),
    ('cir05_a_path_twice', ci_vec('own_mission', [dict(CI_ONE), dict(CI_ONE, path='PATH1'), dict(CI_ONE, path='for'), dict(CI_ONE, path='IDpath')]),
     'refused: one camera path in two shots, a word of the language as a name'),
    ('cir06_fades', ci_vec('own_mission', [dict(CI_ONE, out=0), {'camera': 'flyby', 'object': CI_HERC, 'seconds': 10, 'in': 1},
                                           dict(CI_ONE, path='path2', **{'in': 0}), dict(CI_ONE, path='path3', seconds=2),
                                           dict(CI_ONE, path='path4', black=0, colour='own'), dict(CI_ONE, path='path5', own_colour=[0, 0, 0]),
                                           dict(CI_ONE, path='path6', colour='own', own_colour=[0, 0, 2]), dict(CI_ONE, path='path7', colour='Black')]),
     'refused: a fade and a cut that do not fit, a shot shorter than its fades, colours'),
    ('cir07_sounds', ci_vec('own_mission', [dict(CI_ONE, say=[{}, {'file': ''}, {'file': 'a.mp3'}, {'file': 'a' * 97 + '.wav'}, {'file': 'a.wav', 'channel': 1},
                                                              {'file': 'a.wav', 'at': 10.5}, {'file': 'a.wav', 'at': -1}, {'file': 'a.wav', 'waypoint': 1},
                                                              {'file': 'a.wav', 'waypoint': 4, 'time': 3}], points=ci_line([5, 5, 5], [20, 20])),
                                            {'camera': 'flyby', 'object': CI_HERC, 'seconds': 8, 'say': [{'file': 'a.wav', 'waypoint': 2}]}]),
     'refused: sounds with a wrong file, channel, second or camera point'),
    ('cir08_actions', ci_vec('own_mission', [dict(CI_ONE, do=[{}, {'action': 'jump', 'who': CI_HERC}, {'action': 'guard', 'who': CI_HERC, 'target': 'MissionGroup/a'},
                                                              {'action': 'speed', 'who': CI_HERC}, {'action': 'damage', 'who': CI_HERC},
                                                              {'action': 'damage', 'who': CI_HERC, 'amount': 0.5},
                                                              {'action': 'drop_pod', 'who': 'MissionGroup/' + 'a' * 200, 'marker': 'MissionGroup//a'}])]),
     'refused: actions without what they need, a path that is too long'),
    ('cir09_points', ci_vec('own_mission', [dict(CI_ONE, points=ci_line([5], [])), dict(CI_ONE, path='path2', points=ci_line([5, 0, 5], [20, 20])),
                                            dict(CI_ONE, path='path3', points=ci_line([5, 5, 5], [20, 0])),
                                            dict(CI_ONE, path='path4', points=ci_line([5, 5, 5], [20, -20])),
                                            dict(CI_ONE, path='path5', points=ci_line([5, 5], [0.0005]))]),
     'refused: too few camera points, the speed 0, two points on one spot'),
    ('cir10_groups', ci_vec('own_mission', [CI_ONE], groups=[
        'MissionGroup/a', {'group': 'MissionGroup/a', 'formation': 'line'}, {'group': 'missiongroup\\A', 'leader': CI_HERC, 'formation': 'places'},
        {'group': 'MissionGroup/b', 'leader': CI_HERC, 'formation': 'places', 'places': []}, {'group': 'MissionGroup/c', 'places': [], 'shot': 1},
        {'group': 'MissionGroup/d', 'leader': CI_HERC, 'formation': 'places', 'places': [3, {'x': 1.5}]},
        {'group': 'MissionGroup/e', 'path': 'MissionGroup/p', 'at': 3}, {'group': 'MissionGroup/f', 'path': 'MissionGroup/p', 'shot': 2},
        {'group': 'MissionGroup/g', 'path': 'MissionGroup/p', 'shot': 1, 'at': 11}]),
     'refused: a group named twice, a formation without a leader or places, a shot that is not there'),
    ('cir11_in_mission', ci_vec('in_mission', [dict(CI_ONE, **{'in': 0})], stars=False, preload=['a.dtb'], end={'then': 'black'}, name='campaign'),
     'refused: keys of a map of its own inside a mission, a scene that would leave the player in the dark'),
    ('cir12_end', ci_vec('own_mission', [CI_ONE], end={'then': 'debrief', 'fade': 0.1}, preload=['ground.dtb', 'my ground.dtb']),
     'refused: a debriefing on a map of its own, a last fade that is too short, a file name with a space'),
    ('cir13_own_lines', ci_vec('own_mission', [dict(CI_ONE, path='path%d' % n, code=t) for n, t in enumerate(
        ['say( 0, 1, "never closed );', 'if( $x )\n{\n   go();', 'go();\n}', 'go( 1 };', "say( 0, 1, 'x\n');"], 1)]),
     'refused: own lines that would break the script'),
]
# ==== kind cinematic: end ====


# ==== project files: start ====
# [name, project, note, at_hand]: for check_project() and project_files(). They are no specs, so they have a list of their own
PJ_FIRST_LIGHT = {          # two missions on ground of the game: the example of the manual's section 31
    'format': 'ss-project 1', 'type': 'campaign', 'author': 'me', 'line_end': 'crlf', 'folder': 'First Light',
    'campaign': {'start_date': 28300101, 'player_race': 'human_rebel', 'tech_level': 3},
    'missions': [
        {'name': 'fl1', 'terrain': {'map': 'HA0'},
         'script': {
             'title': 'First Light', 'operation': 'Dawn Patrol', 'location': 'Tharsis', 'end_date': 28300210,
             'short_brief': 'Destroy the Imperial patrol.',
             'long_brief': 'Two Talons walk the old mine road. Find them at Nav Alpha and destroy both.',
             'won_text': 'The road is open.', 'lost_text': 'The patrol still holds the road.', 'music': ['SS3', 'Cyberntx', 'SS4'],
             'objectives': [{'short': 'Destroy the patrol', 'destroy': '@raiders'}], 'first_nav': '@alpha',
             'border': {'center': '@alpha', 'warn_at': 3000, 'lost_at': 3500}},
         'groups': [{'id': 'raiders', 'name': 'Raiders', 'patrol': '@road'}],
         'objects': [
             {'id': 'start', 'kind': 'drop', 'name': 'dropPoint1', 'x': -9, 'y': 606},
             {'id': 'alpha', 'kind': 'nav', 'name': 'NavAlpha', 'label': 'alpha', 'x': 135, 'y': 1777},
             {'id': 'talon1', 'kind': 'vehicle', 'group': '@raiders', 'vehicle': 4, 'team': 'red', 'x': 137, 'y': 1749, 'heading': 180},
             {'id': 'talon2', 'kind': 'vehicle', 'group': '@raiders', 'vehicle': 4, 'team': 'red', 'x': -8, 'y': 1871, 'heading': 180},
             {'id': 'road', 'kind': 'path', 'name': 'RaiderPath', 'points': [[137, 1749], [-8, 1871], [146, 2021], [307, 1899]]}]},
        {'name': 'fl2', 'terrain': {'map': 'HA2'}, 'own_code': True,
         'script': {
             'title': 'The Depot', 'operation': 'Dawn Patrol', 'location': 'Tharsis',
             'short_brief': 'Reach the depot.', 'long_brief': 'Go to Nav Alpha and hold it until the trucks come.',
             'won_text': 'The depot is ours.', 'lost_text': 'The trucks never came.', 'music': ['SS3'],
             'objectives': [{'short': 'Hold Nav Alpha'}], 'first_nav': '@alpha'},
         'objects': [
             {'id': 'start', 'kind': 'drop', 'name': 'dropPoint1', 'x': -402, 'y': -1226},
             {'id': 'alpha', 'kind': 'nav', 'name': 'NavAlpha', 'label': 'alpha', 'x': 1204, 'y': 1499}]}],
    'news': [{'date': 28291230, 'source': 'news_net', 'ticker': 'Patrols on the mine road.',
              'text': 'Imperial patrols were seen on the old mine road.'},
             {'date': 28300105, 'source': 'news_net', 'ticker': 'Mine road closed!', 'text': 'Imperial patrols have closed the old mine road.'}],
    'events': [{'date': 28290412, 'title': 'The mine road is built', 'text': 'It joins the mines and the depot.'},
               {'date': 28300103, 'title': 'The mine road is closed', 'text': 'Imperial Hercs take the road between the mines and the depot.'}]}
PJ_NEWS = [{'date': 28291230, 'source': 'news_net', 'ticker': 'a', 'text': 'b'}]
PJ_EVENTS = [{'date': 28290412, 'title': 'a', 'text': 'b'}]
PJ_DROP = {'id': 'start', 'kind': 'drop', 'x': 0, 'y': 0}


def pj_script(**kw):
    """The script of a campaign's mission in a project, with these keys changed; None takes a key out."""
    s = cm_vec(kind=None, author=None, name=None, planet=None)
    for k in kw:
        if kw[k] is None:
            del s[k]
        else:
            s[k] = kw[k]
    return s


def pj_mission(name, objects, script=None, **kw):
    m = {'name': name, 'terrain': {'map': 'HA0'}, 'script': script or pj_script(), 'objects': objects}
    for k in kw:
        if kw[k] is None:
            del m[k]
        else:
            m[k] = kw[k]
    return m


def pj_campaign(*missions, **kw):
    p = {'format': 'ss-project 1', 'type': 'campaign', 'author': A, 'folder': 'My Campaign', 'campaign': {'start_date': 28300101},
         'missions': list(missions), 'news': PJ_NEWS, 'events': PJ_EVENTS}
    p.update(kw)
    return p


def pj_map(name, script, objects, **kw):
    m = {'name': name, 'terrain': {'map': 'DM_Avalanche'}, 'script': script, 'objects': objects}
    if objects is None:
        del m['objects']
    for k in kw:
        if kw[k] is None:
            del m[k]
        else:
            m[k] = kw[k]
    return {'format': 'ss-project 1', 'type': 'map', 'author': A, 'missions': [m]}


def pj_drop(n, team, x, y, **kw):
    o = {'id': 'd' + str(n), 'kind': 'drop', 'team': team, 'x': x, 'y': y}
    o.update(kw)
    return o


PJ_CTF = [{'id': 'f1', 'kind': 'flag', 'team': 'blue', 'x': -2.7, 'y': -260.1}, {'id': 'f2', 'kind': 'flag', 'team': 'purple', 'x': 1.3, 'y': 250.9},
          pj_drop(1, 'blue', 30, -230), pj_drop(2, 'purple', -20, 230, heading=12.25)]
PJ_HERC = {'id': 'h1', 'kind': 'vehicle', 'vehicle': 4, 'team': 'red', 'x': 10, 'y': 10, 'group': '@g1'}
PJ_G1 = {'id': 'g1', 'name': 'Raiders'}

PROJECT_VECTORS = [
    ('pj01_first_light', PJ_FIRST_LIGHT, 'a campaign of two missions on ground of the game: a group to destroy that walks along a path, a first nav '
     'marker, a border round it; the second mission with code of the author\'s own; CR LF line ends', None),
    ('pj02_dm', {'format': 'ss-project 1', 'type': 'map', 'author': 'me', 'missions': [
        {'name': 'DM_My_First', 'terrain': {'map': 'DM_Avalanche'}, 'script': {'game_type': 'dm'},
         'objects': [{'id': 'o1', 'kind': 'drop', 'team': 'none', 'x': 120, 'y': -340}]}]}, 'the smallest map: a deathmatch with one drop point', None),
    ('pj03_ctf_own_ground', pj_map('CTF_My_Land', {'game_type': 'ctf', 'ctf': {'max_flag_count': 8}}, PJ_CTF + [
        {'id': 'p1', 'kind': 'zen', 'team': 'purple', 'x': -90.1, 'y': 201.7}, {'id': 'p2', 'kind': 'heal', 'team': 'blue', 'x': 60, 'y': -190},
        {'id': 'p3', 'kind': 'ammo', 'team': 'yellow', 'x': 95.5, 'y': -170.5},
        {'id': 't1', 'kind': 'turret', 'team': 'blue', 'x': 10, 'y': -200, 'indestructible': True}], terrain={'own': 'My Land (2)', 'world': 'Ice'}),
     'capture the flag on ground of the author\'s own: the teams come from the drop points', None),
    ('pj04_tdm_campaign_ground', pj_map('TDM_Ridge', {'game_type': 'tdm', 'planet_sound': 'mars'},
        [pj_drop(1, 'yellow', -500, 0), pj_drop(2, 'red', 500, 0), pj_drop(3, 'none', 0, 0), pj_drop(4, 'yellow', -520, 0, name='d2')],
        terrain={'map': 'he2'}), 'team deathmatch on the ground of a campaign mission, with two drop points of one name in the groups of two teams', None),
    ('pj05_own_mis', pj_campaign(
        {'name': 'om1', 'own_mis': True, 'planet': 'mars', 'script': pj_script(first_nav='MissionGroup\\Nav\\A', border={
            'center': 'MissionGroup/Nav/B', 'warn_at': 3000, 'lost_at': 3500}, drop_points=[{'name': 'MissionGroup/north', 'desc': 'North'}])},
        {'name': 'om2', 'own_mis': True, 'own_code': True, 'planet': 'venus', 'script': pj_script(end_date=28300210)}),
     'a campaign with the author\'s own .mis files, which nobody looked at', None),
    ('pj06_own_mis_there', pj_campaign(
        {'name': 'om1', 'own_mis': True, 'own_code': True, 'planet': 'mars', 'script': pj_script(first_nav='MissionGroup\\Nav\\A')}),
     'the same with the .mis and the author\'s code at hand, both in order',
     {'mis': {'om1': ['missiongroup', 'missiongroup/nav', 'missiongroup/nav/a']}, 'drops': {'om1': 1},
      'code': {'om1': '// mine\r\n  Function init ()\r\n{\r\n   order("MissionGroup/a", HoldFire, true);\r\n}\r\n'}}),
    ('pj07_other_kinds', pj_map('CnH_Mine', {'kind': 'cnh_map', 'mission_name': 'CnH_Mine', 'bases': [
        {'trigger': 'MissionGroup\\B1\\trigger', 'name': 'Alpha Base', 'points': 1, 'seconds_to_hold': 10}]}, None, terrain=None, own_mis=True),
     'a map of one of the community\'s modes: the script is another kind of this tool, and the .mis the author\'s', None),
    ('pj08_own_mis_map', pj_map('TDM_Mine', {'game_type': 'tdm', 'teams': ['red', 'blue'], 'ai_respawns': {'groups': [
        {'group': 'MissionGroup\\AI\\red', 'way': 'pod', 'place': 'MissionGroup/AI/mark', 'orders': ''}]}}, None, terrain=None, own_mis=True),
     'a team deathmatch map whose .mis is the author\'s and at hand, with computer vehicles that come back',
     {'mis': {'tdm_mine': ['missiongroup', 'missiongroup/ai', 'missiongroup/ai/red', 'missiongroup/ai/mark']}, 'code': {}}),
    ('pj12_edited_map', pj_map('TDM_Edited', {'game_type': 'tdm', 'teams': ['red', 'blue'], 'hud_map_offset_x': 120, 'hud_map_offset_y': -340,
        'orders': [{'who': 'MissionGroup/AI/red', 'to': 'MissionGroup/AI/path'}], 'triggers': [{'class': 'myGate', 'say': 'Somebody is here.'}],
        'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/blue', 'way': 'pod', 'place': 'redrop', 'squad': True}]}}, None, terrain=None, own_mis=True),
     'a map changed by hand: first orders, a text at a trigger, the middle of the map view, a squad that comes back at drop points',
     {'mis': {'tdm_edited': ['missiongroup', 'missiongroup/ai', 'missiongroup/ai/red', 'missiongroup/ai/path', 'missiongroup/ai/blue']}, 'code': {}}),
    ('pj13_map_view', pj_map('DM_Off_Centre', {'game_type': 'dm', 'hud_map_offset_x': 3000, 'hud_map_offset_y': 0}, [pj_drop(1, 'none', 3000, 10)]),
     'a map made from the project with the middle of the map view', None),
    ('pjr27_orders_and_triggers', pj_map('DM_Nobody', {'game_type': 'dm', 'orders': [{'who': 'MissionGroup/a', 'to': 'MissionGroup/b'}],
        'triggers': [{'class': 'myGate', 'say': 'a'}], 'ai_respawns': {'groups': [{'group': 'MissionGroup/c', 'way': 'pod'}]}}, [pj_drop(1, 'none', 0, 0)]),
     'refused, all at once: orders, vehicles that come back and texts at triggers on a map that will have neither computer vehicles nor triggers of the author\'s', None),
    ('pjr28_orders_paths', pj_map('DM_Paths', {'game_type': 'dm', 'orders': [5, {'who': '@red', 'to': 'MissionGroup/b'}, {'who': 'MissionGroup/a', 'to': 'MissionGroup/gone'}]},
        None, terrain=None, own_mis=True), 'refused: orders with paths that the author\'s own .mis does not have',
     {'mis': {'dm_paths': ['missiongroup', 'missiongroup/a', 'missiongroup/b']}, 'code': {}}),
    ('pjr29_orders_in_another_kind', pj_map('SWARM_Mine', {'kind': 'swarm_map', 'mission_name': 'SWARM_Mine', 'hud_map_offset_x': 0, 'hud_map_offset_y': 0,
        'orders': [], 'triggers': []}, None, terrain=None, own_mis=True),
     'refused: orders and triggers in a kind of script that has no such keys; the middle of the map view is one of its own', None),
    ('pj09_all_objects', pj_campaign(
        pj_mission('all1', [
            PJ_DROP, dict(PJ_HERC, pilot=16, above=0.5, name='Lead'), dict(PJ_HERC, id='h2', group='@g2', vehicle=130, above=17.6),
            {'id': 'lone', 'kind': 'vehicle', 'vehicle': 60.0, 'team': 'none', 'x': 1, 'y': 2, 'pilot': 0},
            {'id': 'air', 'kind': 'path', 'points': [[0, 0], [12288, -12288.0]], 'above': 40}, {'id': 'n1', 'kind': 'nav', 'label': 'one', 'x': 5, 'y': 5},
            {'id': 'n2', 'kind': 'nav', 'label': 'two', 'x': 5, 'y': 9, 'hidden': True},
            {'id': 't1', 'kind': 'turret', 'team': 'red', 'x': 0, 'y': 90, 'name': 'Lead'}],
            pj_script(first_nav='@n1', objectives=[
                {'short': 'a', 'destroy': '@g1'}, {'short': 'b', 'destroy': '@g2', 'primary': False}, {'short': 'c', 'primary': False}],
                rewards={'tech_level': 4}, drop_points=[{'name': '@start', 'desc': 'Here'}], border={'center': 'MissionGroup/air/marker2', 'warn_at': 3000, 'lost_at': 3500}),
            groups=[PJ_G1, {'id': 'g2', 'name': '2nd', 'class': 'Second', 'patrol': '@air'}, {'id': 'g3', 'name': 'Rest', 'class': 'Raiders'}],
            terrain={'own': 'Land', 'world': 'Mars'}, planet='mars')),
     'every kind of object a campaign has; one objective that wins the mission and one beside it; a group whose class is not its name; rewards', None),
    ('pj10_warnings', pj_campaign(
        pj_mission('wa1', [PJ_DROP, dict(PJ_HERC, vehicle=9, above=2.9), {'id': 'p', 'kind': 'path', 'points': [[0, 0]]},
                           {'id': 'n1', 'kind': 'nav', 'label': 'one', 'x': 5, 'y': 5}, {'id': 'n2', 'kind': 'nav', 'label': 'two', 'x': 5, 'y': 9}],
                   groups=[dict(PJ_G1, patrol='@p')], planet='venus'),
        pj_mission('wa2', [PJ_DROP, PJ_HERC], pj_script(end_date=28300110, objectives=[{'short': 'a', 'destroy': '@g1', 'start': 'ignore'}]),
                   groups=[PJ_G1], own_code=True),
        news=PJ_NEWS + [{'date': 28300101, 'source': 'news_net', 'ticker': 'a', 'text': 'b'}, {'date': 28300111, 'source': 'news_net', 'ticker': 'a', 'text': 'b'}]),
     'the warnings and the notes of a campaign: a flyer in the ground and on a path without a height, no first nav marker, a primary objective nothing '
     'completes, the planet of another ground, one made active by the author\'s code, news on a mission\'s day and after everything', None),
    ('pj11_own_code_faults', pj_campaign(
        pj_mission('oc1', [PJ_DROP, PJ_HERC, {'id': 'n1', 'kind': 'nav', 'label': 'one', 'x': 5, 'y': 5}],
                   pj_script(first_nav='@n1', objectives=[{'short': 'a', 'destroy': '@g1'}]), groups=[PJ_G1], own_code=True),
        pj_mission('oc2', [PJ_DROP], pj_script(end_date=28300210), own_code=True)),
     'the author\'s code at hand: no init(), functions that take the place of the tool\'s, one for a class nobody has; the other file is not there',
     {'mis': {}, 'code': {'oc1': 'function raiders::vehicle::onDestroyed(%this, %who)\n{\n}\nfunction onSPClientInit()\n{\n}\nfunction h1::vehicle::onAttacked(%a, %b)\n'
                                 '{\n}\nfunction Nobody::vehicle::onAdd(%this)\n{\n}\n\tfunction\twin() {}\nfunctional();\nfunction caf\u00e9::vehicle::onAdd()\n{\n}'}}),
    ('pjr01_no_object', ['ss-project 1'], 'refused at opening: no JSON object', None),
    ('pjr02_newer', {'format': 'ss-project 2', 'type': 'map', 'x': 1}, 'refused at opening: another format, and nothing else is looked at', None),
    ('pjr03_opening', {'format': 'ss-project 1', 'author': 5, 'colour': 'red', 'caf\u00e9': 1, 'missions': [
        7, {'name': 1, 'terrain': {'map': 1, 'world': 'mars', 'sky': 'x'}, 'script': [], 'groups': [{'id': 'a', 'nav': 'b'}, 'x'], 'own_mis': 1, 'objects': [
            {'id': 'a', 'kind': 'building', 'team': 'green', 'x': '1', 'y': True, 'speed': 3},
            {'id': 'b', 'kind': 'nav', 'label': 'Alpha', 'points': [[1]]}, {'points': 5}, {'points': [['1', 2]]}]}], 'news': {}, 'campaign': []},
     'refused at opening: unknown keys and words, values of a wrong type, no type', None),
    ('pjr04_opening_type', {'format': 'ss-project 1', 'type': 'server', 'missions': []}, 'refused at opening: an unknown type', None),
    ('pjr05_empty', {'format': 'ss-project 1', 'type': 'campaign', 'missions': [{}, {'terrain': {}, 'script': {}, 'groups': [{}], 'objects': [
        {}, {'kind': 'drop'}, {'kind': 'vehicle'}, {'kind': 'path', 'points': []}, {'kind': 'nav'}, {'kind': 'turret'}]}]},
     'refused at the build: a project that is only begun, and opens', None),
    ('pjr06_map_with_a_campaign_s_keys', dict(pj_map('MY_Mission', {'game_type': 'dm'}, [PJ_DROP], own_code=True, planet='ice', groups=[]),
                                              folder='x', campaign={}, news=[], events=[]), 'refused: a campaign\'s keys in a map, a name without DM_', None),
    ('pjr07_two_maps', dict(pj_map('DM_A', {'game_type': 'dm'}, []), missions=[]), 'refused: a map project without a map', None),
    ('pjr08_references', pj_campaign(pj_mission('re1', [
        PJ_DROP, dict(PJ_HERC, group='@nobody'), dict(PJ_HERC, id='h2', group='g1'), dict(PJ_HERC, id='h3', group='@road'),
        {'id': 'road', 'kind': 'path', 'points': [[0, 0]]}, {'id': 'n1', 'kind': 'nav', 'label': 'one', 'x': 5, 'y': 5, 'hidden': True}],
        pj_script(objectives=[{'short': 'a', 'destroy': '@road'}, {'short': 'b', 'destroy': '@raiders'}, {'short': 'c', 'destroy': '@g1'}, {'short': 'd', 'destroy': 5},
                              {'short': 'e', 'destroy': '@caf\u00e9'}],
                  first_nav='@n1', border={'center': '@road', 'warn_at': 3000, 'lost_at': 3500},
                  drop_points=[{'name': '@n1', 'desc': 'a'}, {'name': '@start', 'desc': 'b'}]),
        groups=[dict(PJ_G1, patrol='@h1')])),
     'refused: names in the script and in the groups that no object has, or one of another sort; a group with no vehicle to destroy; a hidden first marker', None),
    ('pjr09_paths_the_mis_will_not_have', pj_campaign(pj_mission('pa1', [PJ_DROP, {'id': 'n1', 'kind': 'nav', 'label': 'one', 'x': 5, 'y': 5}], pj_script(
        first_nav='MissionGroup/NavPoints/n1', border={'center': 'MissionGroup/caf\u00e9', 'warn_at': 3000, 'lost_at': 3500},
        drop_points=[{'name': 'MissionGroup/DropPointGroup1/start', 'desc': 'a'}, {'name': 'MissionGroup/start', 'desc': 'b'}]))),
     'refused: typed paths that no object of the mission has', None),
    ('pjr10_map_paths', pj_map('DM_Bots', {'game_type': 'dm', 'ai_respawns': {'groups': [{'group': 'MissionGroup/AI/red', 'way': 'pod'}]}},
                               [pj_drop(1, 'none', 0, 0)]), 'refused: computer vehicles in a map\'s script that its .mis will not have', None),
    ('pjr11_names', pj_campaign(pj_mission('na1', [
        PJ_DROP, dict(PJ_DROP, id='start'), dict(PJ_DROP, id='b c'), dict(PJ_DROP, id='d4', name=''), dict(PJ_DROP, id='World'), dict(PJ_DROP, id='d6', name='DropPointGroup7'),
        dict(PJ_HERC, id='h1', name='Lead'), dict(PJ_HERC, id='h2', name='LEAD'), dict(PJ_DROP, id='d7', name='raiders'), dict(PJ_HERC, id='g1')],
        pj_script(objectives=[{'short': 'a', 'destroy': '@g3'}, {'short': 'b', 'destroy': '@g4'}]),
        groups=[PJ_G1, {'id': 'g2', 'name': 'Turrets'}, {'id': 'g3', 'name': '1st'}, {'id': 'g4', 'name': 'Good', 'class': 'IDgood'}, {'id': 'g5', 'name': 'a-b'},
                {'id': 'g6', 'name': 'RAIDERS'}])),
     'refused: names the .mis has already, two things with one path or one id, names that no function of a script can begin with', None),
    ('pjr12_objects', pj_campaign(pj_mission('ob1', [
        dict(PJ_DROP, team='blue', x=12288.5), {'id': 'f', 'kind': 'flag', 'team': 'blue', 'x': 0, 'y': 0},
        dict(PJ_HERC, vehicle=999, pilot=3, above=-1), dict(PJ_HERC, id='h2', vehicle=9, pilot=16.5), dict(PJ_HERC, id='h3', hidden=True),
        {'id': 'p', 'kind': 'path', 'x': 1, 'points': [[0, 0], [0, -13000]], 'above': -0.5}], groups=[PJ_G1])),
     'refused: keys that do not belong to an object, places outside the ground, an unknown vehicle, a flyer without a height, a pilot of the campaign\'s own', None),
    ('pjr13_map_objects', pj_map('CTF_Bad', {'game_type': 'ctf', 'teams': ['blue', 'yellow']}, [
        {'id': 'f1', 'kind': 'flag', 'team': 'blue', 'x': 0, 'y': 0, 'name': 'myFlag'}, {'id': 'f2', 'kind': 'flag', 'team': 'blue', 'x': 9, 'y': 0},
        {'id': 'f3', 'kind': 'flag', 'team': 'red', 'x': 9, 'y': 0}, {'id': 'z', 'kind': 'zen', 'team': 'none', 'x': 9, 'y': 0},
        {'id': 'h', 'kind': 'vehicle', 'vehicle': 4, 'team': 'red', 'x': 0, 'y': 0}, pj_drop(1, 'blue', 0, 0)]),
     'refused: a flag with a name, two of one team, one of another; a pad of nobody; a vehicle on a map; no purple base; a team without a drop point', None),
    ('pjr14_dm', pj_map('DM_Bad', {'game_type': 'dm', 'orders': [], 'mission_name': 'DM_Other'}, [
        pj_drop(1, 'blue', 0, 0), {'id': 'f1', 'kind': 'flag', 'team': 'blue', 'x': 0, 'y': 0}], terrain={'map': 'DM_My_Land'}),
     'refused: a deathmatch without a drop point for everybody, a flag in it, ground that is not the game\'s, orders where no computer vehicle can be', None),
    ('pjr15_tdm', pj_map('TDM_Bad', {'game_type': 'tdm'}, [pj_drop(1, 'blue', 0, 0)], terrain={'map': 'DM_Impact', 'world': 'Mars'}),
     'refused: a team deathmatch with one team, ground of both sorts', None),
    ('pjr16_derived', pj_campaign(
        pj_mission('de1', [PJ_DROP], pj_script(next_mission='de3', kind='map_script', name='x', planet='mars', patrols=[]), terrain={'own': 'a.ted.vol', 'world': 'Mars'}),
        pj_mission('de2', [PJ_DROP], pj_script(next_mission='DE1', end_date=28300210), terrain={'own': 'a'})),
     'refused: keys in a script that follow from the project, among them a next mission that does not exist; a terrain file with its ending', None),
    ('pjr17_own_mis', pj_campaign(
        {'name': 'om1', 'own_mis': True, 'terrain': {'map': 'HA0'}, 'groups': [], 'objects': [],
         'script': pj_script(first_nav='@a', objectives=[{'short': 'a', 'destroy': '@g'}], drop_points=[{'name': 'MissionGroup/gone', 'desc': 'a'}, {'name': 'MissionGroup/caf\u00e9', 'desc': 'a'}])}),
     'refused: with the author\'s own .mis no ground, no objects and no "@"; a path that .mis does not have', {'mis': {'om1': ['missiongroup']}, 'code': {}}),
    ('pjr24_own_mis_no_start', pj_campaign({'name': 'om1', 'own_mis': True, 'planet': 'mars', 'script': pj_script()}),
     'refused: the author\'s own .mis is at hand and has no drop point', {'mis': {'om1': ['missiongroup']}, 'drops': {'om1': 0}, 'code': {}}),
    ('pjr25_other_kind_paths', pj_map('CnH_Mine', {'kind': 'cnh_map', 'mission_name': 'CnH_Mine', 'bases': [
        {'trigger': 'MissionGroup\\B1\\trigger', 'name': 'Alpha Base', 'points': 1, 'seconds_to_hold': 10},
        {'trigger': 'MissionGroup\\B2\\trigger', 'name': 'Beta Base', 'points': 1, 'seconds_to_hold': 10}]}, None, terrain=None, own_mis=True),
     'refused: a base of another kind of script that the author\'s own .mis does not have',
     {'mis': {'cnh_mine': ['missiongroup', 'missiongroup/b1', 'missiongroup/b1/trigger']}, 'code': {}}),
    ('pjr26_group_twice', pj_campaign(pj_mission('tw1', [PJ_DROP, PJ_HERC, {'id': 'p', 'kind': 'path', 'points': [[0, 0]]}],
        pj_script(title='missions[', location='missions[9]', music=['SS3', 'My Song', '']), groups=[dict(PJ_G1, patrol='@p'), dict(PJ_G1, patrol='@p')])),
     'refused: one group typed twice, told at the group and nowhere else; an item of a list, by its place; "missions[" in somebody\'s own text', None),
    ('pjr18_own_mis_map', pj_map('CTF_Mine', {'game_type': 'ctf'}, None, terrain=None, own_mis=True),
     'refused: capture the flag with the author\'s own .mis, and nobody says which teams', None),
    ('pjr22_own_mis_map_paths', pj_map('DM_Bots', {'game_type': 'dm', 'ai_respawns': {'groups': [5, {'group': '@red', 'way': 'pod'},
                                                                                                 {'group': 'MissionGroup/AI/blue', 'way': 'pod'}]}},
                                       None, terrain=None, own_mis=True), 'refused: groups of vehicles that the author\'s .mis does not have',
     {'mis': {'dm_bots': ['missiongroup']}, 'code': {}}),
    ('pjr23_kinds', pj_map('HUNT_A', {'kind': 'hunter_map', 'mission_name': 'HUNT_B', 'planet_sound': 'mars', 'music': ['SS3']}, None, terrain=None, own_mis=True),
     'refused: another kind of script that names another map', None),
    ('pjr19_kinds', pj_map('DM_Kind', {'kind': 'server_config'}, [pj_drop(1, 'none', 0, 0)]), 'refused: a script that is none for a map', None),
    ('pjr20_kinds', pj_map('HUNT_A', {'kind': 'hunter_map', 'mission_name': 'HUNT_B', 'planet_sound': 'mars', 'music': ['SS3']}, [pj_drop(1, 'none', 0, 0)]),
     'refused: another kind without own_mis, and with another name', None),
    ('pjr21_parts', pj_campaign(
        pj_mission('mc1', [PJ_DROP], pj_script(title='', objectives=[{'short': ''}], end_date=28300210)),
        pj_mission('mc1', [PJ_DROP, PJ_HERC], pj_script(end_date=28300110, objectives=[{'short': 'a', 'destroy': '@g1'}, {'short': 'b', 'destroy': '@g1', 'start': 'ignore'}]),
                   groups=[PJ_G1]),
        pj_mission('mc3', [PJ_DROP], own_code=True), pj_mission('MC3_code', [PJ_DROP]),
        news=[{'date': 28300102, 'source': 'x', 'ticker': 'a', 'text': 'b'}], campaign={'start_date': 28300101, 'tech_level': 11}),
     'refused: what the check of the scripts finds, with its place in the project: dates that go back, one name twice, the name of the author\'s code '
     'file, one group in two objectives, news without anything older', None),
]
# ==== project files: end ====


def vectors_readme(n, n_built, n_refused, n_projects, n_projects_refused):
    """The README.md that cs_gen.py vectors writes into the vectors folder (listed in vectors.csv like the rest)."""
    return """# cs_gen_vectors: the test vectors of cs_gen.py

Version %s. Free to use and share; not to be sold.

These are test cases for the script generator `cs_gen.py` (one folder up), not scripts to put into the game. Each
vector is a small JSON spec and what `cs_gen.py` must make of it, byte for byte. The manual is `docs/CS_GEN.md`
(section 9: the vectors and the check; section 10: the gate for a port of `build()` to JavaScript).

%d vectors: %d build, %d are refused. And %d project files: %d build, %d are refused.

## The files

| file | what |
|---|---|
| `NAME.json` | a spec, as given to `cs_gen.py build` |
| `NAME.json`, its name with `pj` | a project file for `cs_gen.py project` (section 31 of the manual) |
| `NAME.at_hand.json` | what `check_project()` is told of the folder it builds into, for some of the projects |
| `NAME.cs` | the script that spec must give, exactly |
| `NAME.files.txt` | for a spec that makes several files (`campaign_folder`), and for a project: their paths, one per line, in order |
| `NAME/campaign/...`, `NAME/multiplayer/...` | each of those files, exactly |
| `NAME.notes.txt` | for a project: what is good to know, one per line, in order |
| `NAME.refused.txt` | for a spec that must be refused: its messages, one per line, in order |
| `NAME.warnings.txt` | for a spec that builds with warnings: the warnings, one per line, in order |
| `keys.json` | the list of the keys of every kind, for a page that draws a form (section 29 of the manual); no spec |
| `facts.json` | the facts every vector was built with (made by `cs_gen.py facts` from the stock scripts, the checker's tables and the community libraries) |
| `vectors.csv` | `file, sha256, note` for every other file here, this README included |
| `README.md` | this file |

## The names

`NAME` starts with the kind it tests: `s` server_config, `m` map_script, `r` a refusal of either (or of a spec with
no kind); `ov` overrun_map, `sw` swarm_map, `oc` overrun_convoy_map, `mi` mercs_sandd_map, `pb` paintball_map, `ch`
cnh_map, `na` nasherc_map, `hu` hunter_map, `cp` campaign_definition, `cn` campaign_news, `ct`
campaign_timeline, `cm` campaign_mission, `cf` campaign_folder, `fh` four_horsemen, `mo` mode_on_stock_map, `ci` cinematic; `pj` a project file. For those, an `r`
after the letters marks a refusal (`ovr03_...`). The number and the words after it say what the case tests.

## Running them

    python3 -I tools/cs_gen.py check tools/cs_gen_vectors
    python3 -I tools/test_cs_gen.py

`check` rebuilds every vector from its spec and `facts.json`, compares the bytes and each file's sha256 with
`vectors.csv`, and runs `cs_lint.py` on every script; `--no-lint` skips the checker. Nothing here changes: a spec of
your own goes in a folder of your own, `python3 -I tools/cs_gen.py build myspec.json My_Map.cs`.
""" % (VERSION, n, n_built, n_refused, n_projects, n_projects - n_projects_refused, n_projects_refused)


def write_vectors(folder):
    facts = make_facts()
    os.makedirs(folder, exist_ok=True)
    rows = []

    def put(name, data, note):
        p = os.path.join(folder, *name.split('/'))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data)
        rows.append([name, hashlib.sha256(data).hexdigest(), note])

    put('facts.json', facts_bytes(facts), 'the facts every vector was built with')
    put('keys.json', keys_bytes(make_keys(facts)), 'the list of the keys of every kind, for a page that draws a form')
    n_built = n_refused = 0
    for name, spec, note in VECTORS:
        put(name + '.json', (json.dumps(spec, sort_keys=True, indent=1) + '\n').encode('ascii'), 'spec: ' + note)
        files = vector_outputs(name, spec, facts)
        for fname, data in files:
            put(fname, data, note)
        if files[0][0] == name + '.refused.txt':
            n_refused += 1
        else:
            n_built += 1
    n_projects_refused = 0
    for name, project, note, at_hand in PROJECT_VECTORS:
        put(name + '.json', (json.dumps(project, sort_keys=True, indent=1) + '\n').encode('ascii'), 'project: ' + note)
        if at_hand is not None:
            put(name + '.at_hand.json', (json.dumps(at_hand, sort_keys=True, indent=1) + '\n').encode('ascii'), 'what is there: ' + note)
        files = project_outputs(name, project, facts, at_hand)
        for fname, data in files:
            put(fname, data, note)
        n_projects_refused += files[0][0] == name + '.refused.txt'
    put('README.md', vectors_readme(len(VECTORS), n_built, n_refused, len(PROJECT_VECTORS), n_projects_refused).encode('ascii'), 'what this folder is')
    with open(os.path.join(folder, 'vectors.csv'), 'w', encoding='ascii', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['file', 'sha256', 'note'])
        w.writerows(rows)
    return rows


def vector_outputs(name, spec, facts):
    """The files a vector's spec gives: NAME.cs or NAME.refused.txt, and NAME.warnings.txt when there are warnings. A
    campaign_folder spec that builds gives NAME.files.txt, the paths of build_files() in order, and each file as NAME/<path>.
    The text files hold one message per line (LF), UTF-8; a refusal lists every error in the order check() finds them."""
    res = check(spec, facts)
    files = []
    if res['errors']:
        files.append((name + '.refused.txt', ('\n'.join(res['errors']) + '\n').encode('utf-8')))
    elif spec['kind'] == 'campaign_folder':
        made = build_files(spec, facts)
        files.append((name + '.files.txt', ('\n'.join(path for path, text in made) + '\n').encode('ascii')))
        for path, text in made:
            files.append((name + '/' + path, text.encode('ascii')))
    else:
        files.append((name + '.cs', build(spec, facts).encode('ascii')))
    if res['warnings']:
        files.append((name + '.warnings.txt', ('\n'.join(res['warnings']) + '\n').encode('utf-8')))
    return files


def project_outputs(name, project, facts, at_hand):
    """The files a project of the vectors gives, as vector_outputs() does for a spec: NAME.refused.txt, or NAME.files.txt with each
    script and the ss-built.txt of a first build as NAME/<path>; NAME.warnings.txt and NAME.notes.txt."""
    res = check_project(project, facts, at_hand)
    files = []
    if res['opening'] or res['errors']:
        files.append((name + '.refused.txt', ('\n'.join(res['opening'] + res['errors']) + '\n').encode('utf-8')))
    else:
        made = [(path, text.encode('ascii')) for path, text in project_files(project, facts)]
        rows = [[path.split('/')[-1], hashlib.sha256(data).hexdigest()] for path, data in made]
        made.append((project_folder(project) + '/' + PROJECT_LIST, project_plan(project, rows, [], [])['list'].encode('ascii')))
        files.append((name + '.files.txt', ('\n'.join(path for path, data in made) + '\n').encode('ascii')))
        for path, data in made:
            files.append((name + '/' + path, data))
    for key in ('warnings', 'notes'):
        if res[key]:
            files.append((name + '.' + key + '.txt', ('\n'.join(res[key]) + '\n').encode('utf-8')))
    return files


# cs_lint findings a vector may have, each with the condition under which it is expected. Without --strict none is
# expected: any finding fails the check. With --strict only these rules, and only where the spec meets the condition.
EXPLAINED_STRICT = {
    'mission-log': 'a map with music writes its own onMissionLoad(), which leaves out missionStdLib.cs\'s '
                   'logStandardMissionStart() unless "mission_log" is true: the form of Dynamix\'s templates and of 23 '
                   'of the 24 stock maps with an onMissionLoad() of their own; an Overrun map always writes its '
                   'onMissionLoad(), which calls OVMissionLoad(), and no Overrun map keeps the log call; a map of '
                   'mode_on_stock_map always has the stock map\'s music or its own',
}


def explained(rule, spec):
    """True when a --strict finding of this rule is expected for this spec."""
    if rule == 'mission-log':
        if isinstance(spec, dict) and spec.get('kind') in ('overrun_map', MOS_KIND):
            return True     # every Overrun map writes onMissionLoad() (for OVMissionLoad()), music or not (OV_DullWR.cs)
        return isinstance(spec, dict) and 'music' in spec and spec.get('mission_log') is not True
    return False


LINT_EXES = ['1000', '1004']     # every built vector is linted for both builds the checker knows


def default_lint():
    """cs_lint.py beside cs_gen.py (both are in the same tools folder), or None."""
    p = os.path.join(HERE, 'cs_lint.py')
    return p if os.path.isfile(p) else None


def lint_file(path, exe, strict=False, lint=None, libs=None):
    """libs: a list of --lib CSV files (the functions of the community libraries the script execs)."""
    if lint is None:
        lint = default_lint()
    cmd = [sys.executable, '-I', lint, '--json', '--exe', exe]
    if strict:
        cmd.append('--strict')
    for lib in (libs or []):
        cmd += ['--lib', lib]
    r = subprocess.run(cmd + [path], capture_output=True)
    data = json.loads(r.stdout.decode('utf-8'))
    rep = data[next(iter(data))]
    return rep.get('error'), rep.get('messages', [])


def run_check(folder, out=None, lint='beside', root=None):
    """Rebuilds every vector from its spec and the folder's facts.json and compares the bytes; lints each .cs.
    lint: 'beside' (cs_lint.py beside cs_gen.py; a failure when it is not there), a path to cs_lint.py, or None
    (not linted, said in the summary). facts.json is checked by its sha256 in vectors.csv; where the tables it is made
    from are at hand (tables_present()), it is also made again and compared. Returns the number of failures."""
    if out is None:
        out = sys.stdout
    if root is None:
        root = ROOT
    fails = 0
    with open(os.path.join(folder, 'vectors.csv'), encoding='ascii', newline='') as f:
        rows = list(csv.DictReader(f))
    listed = {r['file']: r['sha256'] for r in rows}
    for r in rows:
        p = os.path.join(folder, *r['file'].split('/'))
        if not os.path.isfile(p) or sha_file(p) != r['sha256']:
            print('FAIL %s: missing, or its sha256 is not the one in vectors.csv' % r['file'], file=out); fails += 1
    if 'facts.json' not in listed:
        print('FAIL facts.json: not listed in vectors.csv', file=out); fails += 1
    with open(os.path.join(folder, 'facts.json'), 'rb') as f:
        shipped = f.read()
    if tables_present(root):
        facts_how = 'made again from the tables and compared'
        if shipped != facts_bytes(make_facts(root)):
            print('FAIL facts.json: the tables it is made from changed since the vectors were written '
                  '(run: cs_gen.py vectors DIR, and review the difference)', file=out); fails += 1
    else:
        facts_how = 'checked by its sha256 in vectors.csv (the tables it is made from are not here)'
    facts = json.loads(shipped.decode('ascii'))
    keys_path = os.path.join(folder, 'keys.json')
    if 'keys.json' not in listed or not os.path.isfile(keys_path):
        print('FAIL keys.json: not there, or not listed in vectors.csv', file=out); fails += 1
    else:
        with open(keys_path, 'rb') as f:
            if f.read() != keys_bytes(make_keys(facts)):
                print('FAIL keys.json: it is not the list this cs_gen.py makes from the folder\'s facts.json', file=out); fails += 1
    # each library's functions, the community's and the tool's own, as a cs_lint.py --lib CSV (name,params,file,calls), from
    # facts.json
    libdir = tempfile.mkdtemp(prefix='cs_gen_libs_')
    lib_csv = {}
    known = dict(facts.get('libraries', {}))
    known.update(facts.get('own_libraries', {}))
    for lname in sorted(known):
        lp = os.path.join(libdir, lname + '.csv')
        with open(lp, 'w', encoding='ascii', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['name', 'params', 'file', 'calls'])
            for fn, n in known[lname]['functions']:
                w.writerow([fn, n, lname, ''])
        lib_csv[lname] = lp
    # the author's own file, which a mission with "own_code" loads, has a function init()
    lib_csv['own code'] = os.path.join(libdir, 'own code.csv')
    with open(lib_csv['own code'], 'w', encoding='ascii', newline='') as f:
        f.write('name,params,file,calls\ninit,0,own code,\n')
    try:
        return check_vectors(folder, out, lint, rows, listed, facts, facts_how, fails, lib_csv)
    finally:
        shutil.rmtree(libdir)


def check_vectors(folder, out, lint, rows, listed, facts, facts_how, fails, lib_csv):
    if lint == 'beside':
        lint = default_lint()
        if lint is None:
            print('FAIL lint: cs_lint.py is not beside cs_gen.py (give --lint FILE, or --no-lint to compare the bytes '
                  'only)', file=out); fails += 1
    n_built = n_refused = n_lint = n_explained = 0
    for r in rows:
        name = r['file']
        if not name.endswith('.json') or name in ('facts.json', 'keys.json') or name.endswith('.at_hand.json'):
            continue
        base = name[:-5]
        spec = read_spec(os.path.join(folder, name))
        if base.startswith('pj'):
            beside = base + '.at_hand.json'
            want = project_outputs(base, spec, facts, read_spec(os.path.join(folder, beside)) if beside in listed else None)
            if any(f.endswith('.cs') for f, _ in want):
                spec = project_spec(spec, facts)               # its script's libraries, and what is explained
        else:
            want = vector_outputs(base, spec, facts)
        for fname, data in want:
            p = os.path.join(folder, *fname.split('/'))
            got = None
            if os.path.isfile(p):
                with open(p, 'rb') as f:
                    got = f.read()
            if got != data:
                print('FAIL %s: the rebuilt bytes differ' % fname, file=out); fails += 1
            if fname not in listed:
                print('FAIL %s: not listed in vectors.csv' % fname, file=out); fails += 1
            if fname.endswith('.cs'):
                n_built += 1
                bad = [k for k in (data.endswith(b'\n\n'), data.endswith(b'\r\n\r\n'), not data.endswith(b'\n')) if k]
                if bad:
                    print('FAIL %s: does not end with exactly one line end' % fname, file=out); fails += 1
                if lint is None:
                    continue
                libs = []
                if isinstance(spec, dict) and spec.get('kind') in KIND_LIBRARIES:
                    wanted = KIND_LIBRARIES[spec['kind']]
                    if spec['kind'] == MOS_KIND:
                        wanted = [MOS_LIBRARY[spec['mode']]]        # its other modes' libraries are not loaded
                    for lname in wanted + own_libraries(spec):
                        if lname not in lib_csv:
                            print('FAIL %s: facts.json has no library %s' % (fname, lname), file=out); fails += 1
                        else:
                            libs.append(lib_csv[lname])
                if b'\nexec("' in data and b'_code.cs");' in data:
                    libs.append(lib_csv['own code'])
                for exe in LINT_EXES:
                    for strict in (False, True):
                        err, msgs = lint_file(p, exe, strict, lint, libs)
                        n_lint += 1
                        if err:
                            print('FAIL %s: cs_lint --exe %s: syntax error: %s' % (fname, exe, err), file=out); fails += 1
                        for m in msgs:
                            rule = m.get('rule') if isinstance(m, dict) else None
                            if strict and explained(rule, spec):
                                n_explained += 1
                                continue
                            print('FAIL %s: cs_lint --exe %s%s: %s' % (fname, exe, ' --strict' if strict else '',
                                                                       json.dumps(m)), file=out)
                            fails += 1
            elif fname.endswith('.refused.txt'):
                n_refused += 1
        if base + '.files.txt' in [f for f, _ in want]:
            # a file of an older writing beside the ones build_files() gives
            here = os.path.join(folder, base)
            made = set(f for f, _ in want)
            for d, _, names in os.walk(here):
                for f in names:
                    rel = os.path.relpath(os.path.join(d, f), folder).replace(os.sep, '/')
                    if rel not in made:
                        print('FAIL %s: the spec does not make this file' % rel, file=out); fails += 1
        if not any(f.endswith('.cs') or f.endswith('.refused.txt') for f, _ in want):
            print('FAIL %s: gives neither a script nor a refusal' % name, file=out); fails += 1
    if lint is None:
        lint_text = 'NOT linted'
    else:
        lint_text = ('linted (%d cs_lint.py runs: --exe %s, with and without --strict; %d --strict findings of the '
                     'explained rules: %s)' % (n_lint, ' and '.join(LINT_EXES), n_explained,
                                               ', '.join(sorted(EXPLAINED_STRICT))))
    print('check: %d scripts rebuilt and %s, %d refusals rebuilt, %d files listed; facts.json %s; keys.json made again; %s'
          % (n_built, lint_text, n_refused, len(rows), facts_how, 'OK' if fails == 0 else '%d FAILED' % fails),
          file=out)
    return fails


# ======================================================================================================================
# PART 4: THE COMMAND LINE
# ======================================================================================================================

def write_files(files, folder):
    """Writes the files of build_files() below folder. Nothing is written when one of them is there with other bytes: a
    mission's script may hold its author's own code by then."""
    if folder.lower().endswith('.cs'):
        print('cs_gen.py: a campaign_folder spec makes several files: give a folder, not ' + folder, file=sys.stderr)
        return 2
    todo = []
    differ = []
    try:
        for path, text in files:
            p = os.path.join(folder, *path.split('/'))
            data = text.encode('ascii')
            if os.path.lexists(p):
                with open(p, 'rb') as f:
                    if f.read() == data:
                        continue
                differ.append(p)
            else:
                todo.append([p, data])
        if differ:
            for p in differ:
                print('STOPPED: this file is already there and is different: ' + p, file=sys.stderr)
            print('Nothing was written: such a file may hold your own code. Build into an empty folder, and copy from there '
                  'what you need, but never over a script with your own code.', file=sys.stderr)
            return 1
        for p, data in todo:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'xb') as f:
                f.write(data)
            print('wrote %s (%d bytes, sha256 %s)' % (p, len(data), hashlib.sha256(data).hexdigest()))
    except OSError as e:
        print('STOPPED: %s' % e, file=sys.stderr)
        return 1
    print('%d files written, %d already there and the same. Read %s first.'
          % (len(todo), len(files) - len(todo), os.path.join(folder, *files[len(files) - 1][0].split('/'))))
    return 0


def project_at_hand(p, folder):
    """What lies in the folder a project is built into: at_hand of check_project(). A .mis is read where mis_tree.py is beside this file."""
    out = {'mis': {}, 'drops': {}, 'code': {}}
    here = os.path.join(folder, *project_folder(p).split('/'))
    try:
        sys.path.insert(0, HERE)
        import mis_tree
    except ImportError:
        mis_tree = None
    finally:
        sys.path.remove(HERE)
    for m in p.get('missions', []):
        name = m.get('name', '')
        if not name or not name_chars_ok(name, ''):
            continue
        code = find_ci(here, name + '_code.cs') if os.path.isdir(here) else None
        if m.get('own_code') and code:
            with open(code, 'rb') as f:
                out['code'][name.lower()] = f.read().decode('latin-1')
        mis = find_ci(here, name + '.mis') if os.path.isdir(here) else None
        if m.get('own_mis') and mis and mis_tree:
            try:
                tree = mis_tree.tree(mis)
                out['mis'][name.lower()] = [path.lower().replace('\\', '/') for path, tag in tree]
                out['drops'][name.lower()] = len([tag for path, tag in tree if tag == 'DPNT'])
            except (ValueError, IndexError, struct.error) as e:
                print('warning: %s could not be read: %s' % (mis, e), file=sys.stderr)
    return out


def run_project(path, folder, facts):
    """The command "project": prints what is wrong, and with a folder writes the scripts and ss-built.txt."""
    if folder is not None and folder.lower().endswith(('.cs', '.json', '.mis')):
        print('cs_gen.py: a project makes several files: give a folder, not ' + folder, file=sys.stderr)
        return 2
    try:
        p = read_spec(path)
    except (OSError, ValueError, RecursionError) as e:
        print('REFUSED: the project is not a readable JSON file: %s' % e, file=sys.stderr)
        return 1
    at_hand = None
    if folder is not None and not project_open(p) and (p['type'] == 'map' or (p.get('folder') and name_chars_ok(p['folder'], ' -()'))):
        try:
            at_hand = project_at_hand(p, folder)
        except OSError as e:
            print('STOPPED: %s' % e, file=sys.stderr)
            return 1
    res = check_project(p, facts, at_hand)
    for n in res['notes']:
        print('note: ' + n)
    for w in res['warnings']:
        print('warning: ' + w, file=sys.stderr)
    for e in res['opening'] + res['errors']:
        print('REFUSED: ' + e, file=sys.stderr)
    n_bad = len(res['opening']) + len(res['errors'])
    if n_bad or res['warnings'] or res['notes']:
        print('(Places are counted from 0: missions[0] is the first mission.)')
    if n_bad:
        print('%d refused, %d warnings, %d notes. Nothing was written.' % (n_bad, len(res['warnings']), len(res['notes'])))
        return 1
    files = project_files(p, facts)
    if folder is None:
        print('Nothing refused, %d warnings, %d notes. The scripts it would make: %s. Give a folder to write them.'
              % (len(res['warnings']), len(res['notes']), ', '.join(f.split('/')[-1] for f, text in files)))
        return 0
    code = write_project(p, files, folder)
    if code:
        return code
    print('')
    print('Not made here:')
    for f, who, what in project_still_to_make(p):
        print('  %s%s: %s' % (f, ' (is there)' if os.path.isfile(os.path.join(folder, *f.split('/'))) else '', what))
    if p['type'] == 'map':
        say_own_libraries(project_spec(p, facts), facts)
    print('Nothing of this has been run in the game.')
    return 0


def write_project(p, files, folder):
    here = os.path.join(folder, *project_folder(p).split('/'))
    list_path = os.path.join(here, PROJECT_LIST)
    data = {f.split('/')[-1]: text.encode('ascii') for f, text in files}
    made = [[name, hashlib.sha256(data[name]).hexdigest()] for name in data]
    try:
        old = []
        if os.path.lexists(list_path):
            with open(list_path, 'rb') as f:
                old = project_list_read(f.read().decode('latin-1'))
        there = []
        for name in [row[0] for row in made] + [row[0] for row in old]:
            q = os.path.join(here, name)
            # a line of the list is a file name alone; one that leads elsewhere is not looked at
            if os.path.basename(name.replace('\\', '/')) == name and name not in ('.', '..') and os.path.lexists(q):
                there.append([name, sha_file(q)])
        plan = project_plan(p, made, old, there)
        if plan['changed']:
            for name in plan['changed']:
                print('STOPPED: this file was not written by the last build, or it was changed since: ' + os.path.join(here, name), file=sys.stderr)
            print('Nothing was written. If the change is yours, move it: code of your own goes into <mission>_code.cs ("own_code": true in the '
                  'project), everything else into the project file. Then delete the changed file, or give it another name, and build again.', file=sys.stderr)
            return 1
        os.makedirs(here, exist_ok=True)
        # the list comes last: a build that breaks off leaves files that the next one takes as its own, since their bytes are the new ones
        for name, content in [[name, data[name]] for name in plan['write']] + [[PROJECT_LIST, plan['list'].encode('latin-1')]]:
            fd, tmp = tempfile.mkstemp(prefix='.cs_gen_', dir=here)
            try:
                with os.fdopen(fd, 'wb') as f:
                    f.write(content)
                os.chmod(tmp, 0o644)
                os.replace(tmp, os.path.join(here, name))
            except BaseException:
                os.unlink(tmp)
                raise
            if name != PROJECT_LIST:
                print('wrote %s (%d bytes, sha256 %s)' % (os.path.join(here, name), len(content), hashlib.sha256(content).hexdigest()))
    except OSError as e:
        print('STOPPED: %s' % e, file=sys.stderr)
        return 1
    for name in plan['left']:
        print('left: %s is from an earlier build, and the project makes it no more. It stays: %s.' % (os.path.join(here, name),
              'delete it yourself' if project_list_get(there, name) == project_list_get(old, name) else
              'it was changed since, so look for code of your own in it before you delete it'))
        code = name[:-3] + '_code.cs'
        if name.lower().endswith('.cs') and find_ci(here, code):
            print('      Your own %s is there too. If the mission has a new name now, rename that file yourself.' % code)
    print('%d files written, %d already there and the same. The list of them: %s' % (len(plan['write']), len(plan['same']), list_path))
    return 0


def say_own_libraries(spec, facts):
    """Says on the screen which library given with this tool must stand beside the script, and where it is."""
    for name in own_libraries(spec):
        lib = facts['own_libraries'][name]
        for p in (os.path.join(ROOT, *lib['folder'].split('/'), name), os.path.join(HERE, name)):
            if os.path.isfile(p):
                print('The script needs %s beside it (not yet run in the game). Copy it from %s' % (name, p))
                if sha_file(p) != lib['sha256']:
                    print('warning: that copy of %s is not the one this script was made for (its sha256 is another)' % name,
                          file=sys.stderr)
                break
        else:
            print('The script needs %s beside it (not yet run in the game). It is given with this tool, in the folder %s'
                  % (name, lib['folder']))


def main(argv):
    if argv[:1] == ['--version']:
        print('cs_gen.py ' + VERSION)
        return 0
    if len(argv) < 2 or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if argv and argv[0] in ('-h', '--help') else 2
    cmd = argv[0]
    if cmd in ('facts', 'vectors') and not tables_present():
        print('cs_gen.py %s: the stock scripts and tool tables the facts are made from are not here; build and check '
              'need only the shipped facts.json' % cmd, file=sys.stderr)
        return 2
    if cmd == 'facts':
        data = facts_bytes(make_facts())
        with open(argv[1], 'wb') as f:
            f.write(data)
        print('facts: %s (%d bytes, sha256 %s)' % (argv[1], len(data), hashlib.sha256(data).hexdigest()))
        return 0
    if cmd == 'keys':
        try:
            facts = load_facts(argv[argv.index('--facts') + 1] if '--facts' in argv else None)
        except FactsMissing as e:
            print('cs_gen.py: %s' % e, file=sys.stderr)
            return 2
        data = keys_bytes(make_keys(facts))
        with open(argv[1], 'wb') as f:
            f.write(data)
        print('keys: %s (%d bytes, sha256 %s)' % (argv[1], len(data), hashlib.sha256(data).hexdigest()))
        return 0
    if cmd == 'project':
        rest = argv[1:]
        fpath = None
        if '--facts' in rest:
            i = rest.index('--facts')
            fpath = rest[i + 1] if i + 1 < len(rest) else None
            del rest[i:i + 2]
        if len(rest) not in (1, 2):
            print('usage: cs_gen.py project FILE [OUTFOLDER] [--facts FILE]', file=sys.stderr)
            return 2
        try:
            facts = load_facts(fpath)
        except FactsMissing as e:
            print('cs_gen.py: %s' % e, file=sys.stderr)
            return 2
        return run_project(rest[0], rest[1] if len(rest) == 2 else None, facts)
    if cmd == 'build':
        if len(argv) < 3:
            print('usage: cs_gen.py build SPEC.json OUT.cs [--facts FILE]\n'
                  '       cs_gen.py build SPEC.json OUTFOLDER [--facts FILE]   (kind campaign_folder)', file=sys.stderr)
            return 2
        fpath = argv[argv.index('--facts') + 1] if '--facts' in argv else None
        try:
            facts = load_facts(fpath)
        except FactsMissing as e:
            print('cs_gen.py: %s' % e, file=sys.stderr)
            return 2
        try:
            spec = read_spec(argv[1])
        except (OSError, ValueError) as e:
            print('REFUSED: the spec is not a readable JSON file: %s' % e, file=sys.stderr)
            return 1
        res = check(spec, facts)
        for w in res['warnings']:
            print('warning: ' + w, file=sys.stderr)
        if res['errors']:
            for e in res['errors']:
                print('REFUSED: ' + e, file=sys.stderr)
            return 1
        if spec['kind'] == 'campaign_folder':
            return write_files(build_files(spec, facts), argv[2])
        text = build(spec, facts)
        with open(argv[2], 'wb') as f:
            f.write(text.encode('ascii'))
        # every kind whose file is found by its name says so in its head ("Save it as NAME.cs ..."; the Overrun kinds,
        # whose mission name is free text, say "under the same name" as the .mis and name none)
        m = re.search(r'^// .*Save it as ([^ ]+\.cs)\b', text, re.M)
        if m and os.path.basename(argv[2]).lower() != m.group(1).lower():
            print('warning: the game finds this script by its name: save it as ' + m.group(1), file=sys.stderr)
        print('wrote %s (%d bytes, sha256 %s)' % (argv[2], len(text), hashlib.sha256(text.encode('ascii')).hexdigest()))
        say_own_libraries(spec, facts)
        return 0
    if cmd == 'vectors':
        rows = write_vectors(argv[1])
        print('vectors: %d files written to %s, listed in vectors.csv' % (len(rows), argv[1]))
        return 0
    if cmd == 'check':
        lint = 'beside'
        if '--no-lint' in argv:
            lint = None
        elif '--lint' in argv:
            lint = argv[argv.index('--lint') + 1]
        return 1 if run_check(argv[1], lint=lint) else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
