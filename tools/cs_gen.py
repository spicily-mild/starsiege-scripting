#!/usr/bin/env python3
"""cs_gen.py: makes Starsiege .cs scripts from a JSON spec. Standard library only.
Free to use and share; not to be sold.

Two kinds in version 1.1:
  server_config   a dedicated server config (Server_*.cs), in the form of the stock Server_*.cs files
  map_script      a multiplayer map script for deathmatch, team deathmatch or capture the flag, in the
                  form of Dynamix's DM_Template.cs and CTF_Template.cs

usage:
  cs_gen.py build SPEC.json OUT.cs [--facts FILE]
                                           check the spec and write the script; a refused spec writes nothing
  cs_gen.py check DIR [--lint FILE | --no-lint]
                                           rebuild every vector from DIR's specs and DIR's facts.json, compare the
                                           bytes, run cs_lint.py (beside cs_gen.py, or FILE) on each output
  cs_gen.py facts OUT.json                 make the facts from the stock scripts and tool tables (where they are)
  cs_gen.py vectors DIR                    write the test vectors: specs, outputs, refusals, facts.json, vectors.csv
                                           (also needs the tables)

The manual is CS_GEN.md. Every line the generator can write is a form that a stock or a community script
uses, with one exception: "private" writes $Server::HostPublicGame = false;, which no known stock or community
script sets. The 1.004 executable sends heartbeats to the master servers only while $Server::HostPublicGame and
$ServerHeartBeat are both true [E, 1.004]; with neither set, a stock 1.004 server stalls about 30 seconds, more than
once, in a host name lookup [R, 1.004]. The comment next to each form below names the file it is taken from.
build() and check() are pure: they take the spec and the facts (plain dicts, lists, strings and numbers) and touch
no file, so that they can be ported line for line to JavaScript and gated byte for byte against the vectors.
"""
import sys, os, json, hashlib, re, subprocess, csv, tempfile, shutil

VERSION = '1.1'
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
               'factory_veh_only', 'frag_limit', 'hostname', 'items_form', 'mass_limit', 'max_players', 'missions',
               'password', 'private', 'start_stage', 'team_combat_value_limit', 'team_damage', 'team_mass_limit',
               'team_play', 'teams', 'tech_level_limit', 'time_limit', 'vehicles', 'weapons']
MAP_KEYS = ['allow_deathmatch', 'allow_team_play', 'ctf', 'disable_teams', 'game_type', 'mission_log', 'mission_name', 'music', 'pads', 'planet_sound',
            'teams', 'weather_sound']
ITEM_KEYS = ['all', 'off', 'on']
PAD_KEYS = ['ammo_rate', 'heal_rate', 'pad_wait_time', 'zen_wait_time']
CTF_KEYS = ['carrier_value', 'death_points', 'flag_time', 'flag_value', 'kill_points', 'max_flag_count']
# Dynamix's CTF_Template.cs values, and the variable each key sets
CTF_DEFAULTS = {'max_flag_count': 4, 'flag_value': 5, 'carrier_value': 2, 'kill_points': 1, 'death_points': 1,
                'flag_time': 240}
CTF_VARS = [['max_flag_count', '$maxFlagCount'], ['flag_value', '$flagValue'], ['carrier_value', '$carrierValue'],
            ['kill_points', '$killPoints'], ['death_points', '$deathPoints'], ['flag_time', '$flagTime']]
CTF_MIN = {'max_flag_count': 1, 'flag_value': 0, 'carrier_value': 0, 'kill_points': 0, 'death_points': 0,
           'flag_time': 1}
PAD_VARS = [['heal_rate', '$healRate'], ['ammo_rate', '$ammoRate'], ['pad_wait_time', '$padWaitTime'],
            ['zen_wait_time', '$zenWaitTime']]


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

    def err(self, key, text):
        self.errors.append(key + ': ' + text)

    def warn(self, key, text):
        self.warnings.append(key + ': ' + text)


def check_enum(c, spec, key, choices, default):
    """A string from choices, exactly as written there. Returns the value, or None when refused."""
    if not (key in spec):
        return default
    v = spec[key]
    if not is_str(v):
        c.err(key, 'must be one of: ' + ', '.join(choices))
        return None
    if contains(choices, v):
        return v
    i = 0
    while i < len(choices):
        if plain(v) and lower_ascii(v) == lower_ascii(choices[i]):
            c.err(key, '"' + v + '" must be written "' + choices[i] + '" (the case matters)')
            return None
        i += 1
    if plain(v):
        c.err(key, '"' + v + '" is not one of: ' + ', '.join(choices))
    else:
        c.err(key, 'must be one of: ' + ', '.join(choices))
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
        c.err(key, 'must be plain text: printable ASCII characters only, on one line')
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
        if len(hostname) == 0:
            c.err('hostname', 'must not be empty')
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
    check_whole(c, spec, 'time_limit', 20, 0, 1440, ' minutes (0 = no limit, as stock Server_WAR.cs; the game\'s '
                'own message: "a positive number less then or equal to 1440 ... or leave it blank")')
    for k in ['mass_limit', 'combat_value_limit', 'team_mass_limit', 'team_combat_value_limit']:
        check_whole(c, spec, k, 0, 0, BIG, ' (0 = no limit)')
    check_whole(c, spec, 'tech_level_limit', 0, 0, 128, ' (0 = no limit; the stock configs: "less then or equal to 128")')
    team_play = check_bool(c, spec, 'team_play', False)
    check_bool(c, spec, 'drop_in_progress', True)          # the defaults of build_server()
    check_bool(c, spec, 'allow_mixed_tech', True)
    check_bool(c, spec, 'factory_veh_only', False)
    check_bool(c, spec, 'private', False)
    check_bool(c, spec, 'custom_maps_ok', False)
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
                c.err(label, 'must be plain text without " or \\')
            elif ends_with_ci(m, '.mis') or ends_with_ci(m, '.cs') or m.find('/') >= 0:
                # stock stdlib.cs loadMission(): $server::MissionFileName = %mission @ ".mis";
                c.err(label, 'must be the map\'s name alone, with no folder and no .mis or .cs (the game adds '
                      '".mis" and ".cs" to it)')
            else:
                stock = find_stock_map(facts, m)
                if stock is None:
                    if custom:
                        c.warn(label, '"' + m + '" is not a stock map: ' + m + '.mis and ' + m + '.cs must be in the '
                               'server\'s multiplayer folder, or the cycle stops at this stage with no mission')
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


def check_map(c, spec, facts):
    gt = None
    if not ('game_type' in spec):
        c.err('game_type', 'is required: dm, tdm or ctf')
    else:
        gt = check_enum(c, spec, 'game_type', ['dm', 'tdm', 'ctf'], None)
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        if not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif find_stock_map(facts, name) is not None:
            c.err('mission_name', '"' + name + '" is a stock map: a loose ' + name + '.cs would replace the stock '
                  'map\'s script. Give the new map a name of its own')
        elif gt is not None:
            pre = lower_ascii(name)
            # the prefix names the game type: the stock maps' and most community maps' convention, which this
            # tool keeps (some community maps go without one)
            if gt == 'dm' and pre.find('dm_') != 0:
                c.err('mission_name', 'this tool names a deathmatch map DM_... (the stock maps\' prefix)')
            elif gt == 'tdm' and pre.find('dm_') != 0 and pre.find('tdm_') != 0:
                c.err('mission_name', 'this tool names a team deathmatch map DM_... (the stock maps\' prefix) or '
                      'TDM_... (the community\'s)')
            elif gt == 'ctf' and pre.find('ctf_') != 0:
                c.err('mission_name', 'this tool names a capture the flag map CTF_... (the stock maps\' prefix)')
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
                    c.err('music', 'item ' + str(i + 1) + ' is not a track name of cdAudioTracks.cs: ' +
                          ', '.join(facts['cd_tracks']))
                i += 1
    if 'mission_log' in spec:
        ml = check_bool(c, spec, 'mission_log', None)
        if ml is True and not ('music' in spec):
            c.err('mission_log', 'is written only with "music": without music the map writes no onMissionLoad(), and '
                  'missionStdLib.cs\'s own, which writes the log, stays in effect')
    # missionStdLib.cs marks each weather sound "for" a planet (windSounds() "for Mars"), but stock
    # CTF_Winter_Wasteland.cs pairs windSounds() with iceSounds(): any pair is a stock form, so none is refused
    check_enum(c, spec, 'planet_sound', sorted_keys(facts['planet_sounds']), None)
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
    for k in (SERVER_KEYS if kind == 'server_config' else MAP_KEYS):
        allowed.append(k)
    check_keys(c, spec, allowed, '')
    check_text(c, spec, 'author', None, True, False)
    if 'author' in spec and is_str(spec['author']) and len(spec['author']) == 0:
        c.err('author', 'must not be empty')
    exe = check_enum(c, spec, 'exe', ['1000', '1004'], '1004')
    check_enum(c, spec, 'line_end', ['lf', 'crlf'], 'lf')
    if kind == 'server_config':
        check_server(c, spec, facts, exe)
    else:
        check_map(c, spec, facts)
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


def build(spec, facts):
    """The script's text for the spec, or GenError with the refusals. Pure: no file, no OS."""
    res = check(spec, facts)
    if len(res['errors']) > 0:
        raise GenError(res['errors'])
    out = []
    head(spec, out)
    if spec['kind'] == 'server_config':
        build_server(spec, facts, out)
    else:
        build_map(spec, facts, out)
    eol = '\r\n' if get(spec, 'line_end', 'lf') == 'crlf' else '\n'
    return eol.join(out) + eol      # exactly one line end after the last line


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
               os.path.join('game_missions', 'retail', 'multiplayer'), os.path.join('docs', 'cs_command_reference.csv'),
               os.path.join('scripts', 'cs_lint.py'), os.path.join('scripts', 'dat_lint.py')]


def tables_present(root=None):
    """True where the tables facts.json is made from are at hand (the stock scripts and the tool tables, laid out
    as where the tool was written). Elsewhere facts.json is taken as shipped, checked by its sha256 in vectors.csv."""
    if root is None:
        root = ROOT
    for t in FACT_TABLES:
        if not os.path.exists(os.path.join(root, t)):
            return False
    return True


# The stock 1.004 scripts: every .cs of a fresh 1.004 install as shipped, the members of
# scripts.vol and the loose libraries in one folder (game_scripts/stock1004). Its data files, CDAudioTracks.cs and
# missionStdLib.cs are read. Not an installed copy with mods, whose datweapon.cs (weapons 5 and
# 151-159) and other data files are a mod's.
STOCK_1004 = os.path.join('game_scripts', 'stock1004')


def stock_vol_files(root):
    """{file name, lower case: path} of the stock 1.004 scripts.vol members and loose libraries."""
    d = os.path.join(root, STOCK_1004)
    return {f.lower(): os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith('.cs')}


def make_facts(root=None):
    if root is None:
        root = ROOT
    sys.path.insert(0, os.path.join(root, 'scripts'))
    import cs_lint
    sources = {}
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
        stock_maps[base] = {'team_play': tp, 'allow_teams': allow}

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
            planet[m.group(1)] = True

    return {'facts_format': 1, 'terms': TERMS, 'sources': sources, 'cs_lint': lint, 'commands': commands,
            'data': data, 'names': names, 'stock_maps': stock_maps, 'cd_tracks': tracks,
            'planet_sounds': planet, 'weather_sounds': weather}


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
    # ---- refusals ----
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
    ('r14_map_names', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'DM_Wrong_Prefix'},
     'refused: a CTF map whose name does not start CTF_'),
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
    ('r28_dm_prefix', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'TDM_Not_Dm'},
     'refused: a deathmatch map whose name does not start DM_'),
    ('r29_tdm_prefix', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'CTF_Not_Tdm'},
     'refused: a team deathmatch map whose name starts with neither DM_ nor TDM_'),
    ('r30_allow_deathmatch_outside_tdm', {'kind': 'map_script', 'author': A, 'game_type': 'dm', 'mission_name': 'DM_A',
                                          'allow_deathmatch': True},
     'refused: allow_deathmatch on a deathmatch map (only tdm takes it)'),
    ('r31_allow_team_play_outside_dm', {'kind': 'map_script', 'author': A, 'game_type': 'ctf', 'mission_name': 'CTF_A',
                                        'allow_team_play': False},
     'refused: allow_team_play on a capture the flag map (only dm takes it)'),
    ('r32_allow_not_bool', {'kind': 'map_script', 'author': A, 'game_type': 'tdm', 'mission_name': 'TDM_A',
                            'allow_deathmatch': 'yes'},
     'refused: allow_deathmatch neither true nor false'),
]


def write_vectors(folder):
    facts = make_facts()
    os.makedirs(folder, exist_ok=True)
    rows = []

    def put(name, data, note):
        with open(os.path.join(folder, name), 'wb') as f:
            f.write(data)
        rows.append([name, hashlib.sha256(data).hexdigest(), note])

    put('facts.json', facts_bytes(facts), 'the facts every vector was built with')
    for name, spec, note in VECTORS:
        put(name + '.json', (json.dumps(spec, sort_keys=True, indent=1) + '\n').encode('ascii'), 'spec: ' + note)
        for fname, data in vector_outputs(name, spec, facts):
            put(fname, data, note)
    with open(os.path.join(folder, 'vectors.csv'), 'w', encoding='ascii', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['file', 'sha256', 'note'])
        w.writerows(rows)
    return rows


def vector_outputs(name, spec, facts):
    """The files a vector's spec gives: NAME.cs or NAME.refused.txt, and NAME.warnings.txt when there are warnings.
    The text files hold one message per line (LF), UTF-8; a refusal lists every error in the order check() finds them."""
    res = check(spec, facts)
    files = []
    if res['errors']:
        files.append((name + '.refused.txt', ('\n'.join(res['errors']) + '\n').encode('utf-8')))
    else:
        files.append((name + '.cs', build(spec, facts).encode('ascii')))
    if res['warnings']:
        files.append((name + '.warnings.txt', ('\n'.join(res['warnings']) + '\n').encode('utf-8')))
    return files


# cs_lint findings a vector may have, each with the condition under which it is expected. Without --strict none is
# expected: any finding fails the check. With --strict only these rules, and only where the spec meets the condition.
EXPLAINED_STRICT = {
    'mission-log': 'a map with music writes its own onMissionLoad(), which leaves out missionStdLib.cs\'s '
                   'logStandardMissionStart() unless "mission_log" is true: the form of Dynamix\'s templates and of 23 '
                   'of the 24 stock maps with an onMissionLoad() of their own',
}


def explained(rule, spec):
    """True when a --strict finding of this rule is expected for this spec."""
    if rule == 'mission-log':
        return isinstance(spec, dict) and 'music' in spec and spec.get('mission_log') is not True
    return False


LINT_EXES = ['1000', '1004']     # every built vector is linted for both builds the checker knows


def default_lint():
    """cs_lint.py beside cs_gen.py (both are in the same tools folder), or None."""
    p = os.path.join(HERE, 'cs_lint.py')
    return p if os.path.isfile(p) else None


def lint_file(path, exe, strict=False, lint=None):
    if lint is None:
        lint = default_lint()
    cmd = [sys.executable, '-I', lint, '--json', '--exe', exe]
    if strict:
        cmd.append('--strict')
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
        p = os.path.join(folder, r['file'])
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
    if lint == 'beside':
        lint = default_lint()
        if lint is None:
            print('FAIL lint: cs_lint.py is not beside cs_gen.py (give --lint FILE, or --no-lint to compare the bytes '
                  'only)', file=out); fails += 1
    n_built = n_refused = n_lint = n_explained = 0
    for r in rows:
        name = r['file']
        if not name.endswith('.json') or name == 'facts.json':
            continue
        base = name[:-5]
        spec = read_spec(os.path.join(folder, name))
        want = vector_outputs(base, spec, facts)
        for fname, data in want:
            p = os.path.join(folder, fname)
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
                for exe in LINT_EXES:
                    for strict in (False, True):
                        err, msgs = lint_file(p, exe, strict, lint)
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
        if not any(f.endswith('.cs') or f.endswith('.refused.txt') for f, _ in want):
            print('FAIL %s: gives neither a script nor a refusal' % name, file=out); fails += 1
    if lint is None:
        lint_text = 'NOT linted'
    else:
        lint_text = ('linted (%d cs_lint.py runs: --exe %s, with and without --strict; %d --strict findings of the '
                     'explained rules: %s)' % (n_lint, ' and '.join(LINT_EXES), n_explained,
                                               ', '.join(sorted(EXPLAINED_STRICT))))
    print('check: %d scripts rebuilt and %s, %d refusals rebuilt, %d files listed; facts.json %s; %s'
          % (n_built, lint_text, n_refused, len(rows), facts_how, 'OK' if fails == 0 else '%d FAILED' % fails),
          file=out)
    return fails


# ======================================================================================================================
# PART 4: THE COMMAND LINE
# ======================================================================================================================

def main(argv):
    if len(argv) < 2 or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0 if argv and argv[0] in ('-h', '--help') else 2
    cmd = argv[0]
    if cmd == '--version':
        print('cs_gen.py ' + VERSION)
        return 0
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
    if cmd == 'build':
        if len(argv) < 3:
            print('usage: cs_gen.py build SPEC.json OUT.cs [--facts FILE]', file=sys.stderr)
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
        text = build(spec, facts)
        with open(argv[2], 'wb') as f:
            f.write(text.encode('ascii'))
        if spec.get('kind') == 'map_script':
            want = spec['mission_name'] + '.cs'
            if os.path.basename(argv[2]).lower() != want.lower():
                print('warning: a map script is found by its name: save it as ' + want, file=sys.stderr)
        print('wrote %s (%d bytes, sha256 %s)' % (argv[2], len(text), hashlib.sha256(text.encode('ascii')).hexdigest()))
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
