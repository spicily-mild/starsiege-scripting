#!/usr/bin/env python3
"""cs_gen.py: makes Starsiege .cs scripts from a JSON spec. Standard library only.
Free to use and share; not to be sold.

The fifteen kinds (campaign_news, campaign_timeline, campaign_mission and campaign_folder are new in version 1.3):
  server_config   a dedicated server config (Server_*.cs), in the form of the stock Server_*.cs files
  map_script      a multiplayer map script for deathmatch, team deathmatch or capture the flag, in the
                  form of Dynamix's DM_Template.cs and CTF_Template.cs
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

usage:
  cs_gen.py build SPEC.json OUT.cs [--facts FILE]
                                           check the spec and write the script; a refused spec writes nothing
  cs_gen.py build SPEC.json OUTFOLDER [--facts FILE]
                                           the same for a campaign_folder spec: writes campaign/<Folder>/... into
                                           OUTFOLDER. A file that is there and different is kept: nothing is written
  cs_gen.py check DIR [--lint FILE | --no-lint]
                                           rebuild every vector from DIR's specs and DIR's facts.json, compare the
                                           bytes, run cs_lint.py (beside cs_gen.py, or FILE) on each output
  cs_gen.py facts OUT.json                 make the facts from the stock scripts, the tool tables and the community
                                           libraries of the scripts corpus (where they are)
  cs_gen.py vectors DIR                    write the test vectors: specs, outputs, refusals, facts.json, vectors.csv
                                           (also needs the tables)

The manual is CS_GEN.md. Every line the generator can write is a form that a stock or a community script
uses, with one exception: "private" writes $Server::HostPublicGame = false;, which no known stock or community
script sets. The 1.004 executable sends heartbeats to the master servers only while $Server::HostPublicGame and
$ServerHeartBeat are both true [E, 1.004]; with neither set, a stock 1.004 server stalls about 30 seconds, more than
once, in a host name lookup [R, 1.004]. The comment next to each form below names the file it is taken from.
build(), build_files() and check() are pure: they take the spec and the facts (plain dicts, lists, strings and numbers)
and touch no file, so that they can be ported line for line to JavaScript and gated byte for byte against the vectors.
"""
import sys, os, json, hashlib, re, subprocess, csv, tempfile, shutil

VERSION = '1.3'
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
        c.err(key, 'item ' + str(i + 1) + ' must be a track name: plain text, not empty, without " or \\')
        return
    c.warn(key, 'item ' + str(i + 1) + ', "' + t + '", is not a track name of the stock 1.004 cdAudioTracks.cs (' +
           ', '.join(facts['cd_tracks']) + '): it plays only on a server whose cdAudioTracks.cs registers it (the '
           'community release nightfall_v1.1\'s registers "SS2", "SS5", "Impact", "Teaser" and "March")')


def check_map(c, spec, facts, exe):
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
                    music_unknown(c, 'music', i, t, facts)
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


# ---- the kinds: their keys, their check and their build, looked up by the spec's "kind" (JavaScript: plain objects
# holding the functions). KINDS is in the order the refusal names them. A kind that needs a community library names it
# in KIND_LIBRARIES (the file name as facts.json's "libraries" holds it): the check lints its scripts with that
# library's functions known ----
KIND_KEYS = {'map_script': MAP_KEYS, 'server_config': SERVER_KEYS}
KIND_CHECK = {'map_script': check_map, 'server_config': check_server}
KIND_BUILD = {'map_script': build_map, 'server_config': build_server}
KIND_LIBRARIES = {'map_script': [], 'server_config': []}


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
    check_enum(c, spec, 'planet_sound', sorted_keys(facts['planet_sounds']), None)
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
    # before the exec: OVStdLib.cs runs setRules() while it loads, which reads $missionName (every Overrun map)
    out.append('$missionName = "' + spec['mission_name'] + '";')
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                                          # OV_Venus.cs
    out.append('exec("' + OV_LIBRARY + '");')
    out.append('')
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
    check_enum(c, spec, 'planet_sound', sorted_keys(facts['planet_sounds']), None)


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
    check_enum(c, spec, 'planet_sound', sorted_keys(facts['planet_sounds']), None)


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
              'between them, such as MissionGroup\\B1\\trigger')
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


def check_cnh(c, spec, facts, exe):
    name = check_text(c, spec, 'mission_name', None, True, True)
    if name is not None:
        if not name_chars_ok(name, ''):
            c.err('mission_name', 'must be letters, digits and _ only (it is the file name of the .mis and the .cs)')
        elif lower_ascii(name).find('cnh_') != 0:
            c.err('mission_name', 'this tool names a Capture and Hold map CnH_... (the prefix of every map that execs '
                  'CnHStdLib.cs)')
    # 2 to 4 teams: the library scores the four team ids (getTeamScore(1), (2), (4), (8); vehicle::onAdd names the
    # four colours); the maps allow two. A team mode: a single team would have nobody to take a base from
    check_teams(c, spec, 'teams', CNH_TEAMS, 2, ' (Capture and Hold is played by teams)')
    check_bool(c, spec, 'allow_deathmatch', True)
    # music and planet_sound: the checks of map_script, run on those keys alone, so that the messages are the same
    sub = {'game_type': 'tdm', 'mission_name': 'TDM_Parts'}
    if 'music' in spec:
        sub['music'] = spec['music']
    if 'planet_sound' in spec:
        sub['planet_sound'] = spec['planet_sound']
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
                c.err(at + '.name', 'must be plain text without " or \\ (it is written inside "..." in the script)')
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
    tdm = []
    build_map({'game_type': 'tdm', 'mission_name': name, 'teams': teams,
               'allow_deathmatch': get(spec, 'allow_deathmatch', True)}, facts, tdm)
    server_line = ''
    options = []
    inside = False
    i = 0
    while i < len(tdm):
        if tdm[i].find('// A dedicated server') == 0:
            server_line = tdm[i]
        if tdm[i] == 'function setDefaultMissionOptions()':
            inside = True
        if inside:
            options.append(tdm[i])
            if tdm[i] == '}':
                inside = False
        i += 1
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
    out.append(server_line)
    out.append('')
    out.append('$missionName = "' + name + '";')               # CnH_Mercury.cs: before the exec, which builds the rules text
    out.append('')
    out.append('exec("multiplayerStdLib.cs");')                # CnH_Mercury.cs, every CnH map: this order
    out.append('exec("CnHStdLib.cs");')
    out.append('')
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
        # the fields in the order of CnH_Mercury.cs and CnH_Battlefield_Earth_2.cs; timeToCapture 5, zen 1 and the four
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
        out.append(v + '.zen = 1;')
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
        check_enum(c, spec, 'planet_sound', sorted_keys(facts['planet_sounds']), None)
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
        c.err(key, 'must be plain text: printable ASCII characters only, on one line')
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
                  'no tab and no accented letter')
        else:
            c.err(prefix + key, 'must be plain text on one line: printable ASCII characters only, no line break, no '
                  'tab and no accented letter')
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
                      'writes the line break after it)')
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
# author's own code. Actors, orders, triggers and the end of the mission are not made: in the 63 campaign missions read
# (35 stock, 12 of Post-Prometheus, 16 of the Ghost SS Expansion) each is the mission's own. No community library.
MISSION_KEYS = ['border', 'drop_points', 'end_cinematic_rec', 'end_cinematic_smk', 'end_date', 'location', 'long_brief',
                'lost_text', 'media', 'music', 'name', 'next_mission', 'objectives', 'operation', 'planet', 'rewards',
                'short_brief', 'sound_vol', 'straight_on', 'success_wav', 'title', 'won_text']
MISSION_OBJECTIVE_KEYS = ['long', 'picture', 'primary', 'short', 'start']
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
                  'no tab and no accented letter')
        else:
            c.err(prefix + key, 'must be plain text on one line: printable ASCII characters only, no line break, no '
                  'tab and no accented letter')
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
              'MissionGroup/NavPoints/NavAlpha')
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


def build_campaign_mission(spec, facts, out):
    name = spec['name']
    drops = get(spec, 'drop_points', [])
    n_obj = len(spec['objectives'])
    line = '//------------------------------------------------------------------------------'
    out.append('//')
    out.append('// A mission of a campaign. Save it as ' + name + '.cs in the campaign\'s own folder, beside ' + name + '.mis.')
    out.append('//')
    out.append('// THIS IS NO FINISHED MISSION. It holds the briefing, the objectives and the fixed functions. Nothing in it')
    out.append('// makes an enemy, gives an order or notices a victory. That is your own code: its place is marked at the')
    out.append('// end of this file. When the player has won, your code calls  win();')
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
    if 'rewards' in spec:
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
    out.append('')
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
    if 'border' in m and not contains(out, m['border']['center']):
        out.append(m['border']['center'])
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
    out.append('THIS CAMPAIGN IS NOT FINISHED. The scripts hold the briefings, the objectives')
    out.append('and the order of the missions. The maps, the enemies and the moment of victory')
    out.append('are yours to make.')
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
    out.append('1. A map for each mission. Make it in the game\'s mission editor and save it in')
    out.append('   this folder, with its terrain file (.ted.vol):')
    i = 0
    while i < len(missions):
        folder_row(out, '     ', missions[i]['name'] + '.mis', 'planet: ' + missions[i]['planet'])
        paths = folder_paths(missions[i])
        j = 0
        while j < len(paths):
            out.append('       its script needs the object ' + paths[j])
            j += 1
        i += 1
    # counted over the 35 stock campaign missions: a drop point in each (31 have one), a nav marker in each, no vehicle of
    # the player's and no PlayerSquad in any
    out.append('   Put into each map: a drop point (the place where the player starts), at least one')
    out.append('   nav marker, and every enemy and friend. Leave out the vehicles of the player and')
    out.append('   his squad: the game makes them when he drops in.')
    out.append('')
    out.append('2. Your own code for each mission. Open the mission\'s .cs file and write below the')
    out.append('   line YOUR OWN CODE STARTS HERE. Without it no enemy moves, and nobody can win.')
    out.append('   When the player has won, your code calls  win();  once.')
    n = 3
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
    return out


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
    for lib in LIBRARIES:
        if not os.path.isfile(corpus_file(root, lib[1])):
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


def corpus_file(root, sha):
    return os.path.join(root, 'corpus', 'files', sha[:2], sha + '.cs')


def library_facts(root, sources):
    """facts.json's "libraries": per library its sha256, where it was seen, version, authors, date (from its own
    text) and the functions it defines ([name, number of parameters], from cs_lint.py --list-functions), which the
    check gives cs_lint.py so that a call into the library is known."""
    out = {}
    lint_path = os.path.join(root, 'scripts', 'cs_lint.py')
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
        r = subprocess.run([sys.executable, '-I', lint_path, '--list-functions', path], capture_output=True, check=True)
        funcs = []
        for row in csv.DictReader(r.stdout.decode('utf-8').splitlines()):
            funcs.append([row['name'], int(row['params'])])
        funcs.sort()
        sources['corpus/' + name + ('' if got['version'] is None else ' ' + got['version'])] = sha
        out[name] = {'sha256': sha, 'seen': seen, 'version': got['version'], 'authors': got['authors'],
                     'date': got['date'], 'functions': funcs}
    return out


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

    libraries = library_facts(root, sources)

    return {'facts_format': 2, 'terms': TERMS, 'sources': sources, 'cs_lint': lint, 'commands': commands,
            'data': data, 'names': names, 'stock_maps': stock_maps, 'cd_tracks': tracks,
            'planet_sounds': planet, 'weather_sounds': weather, 'libraries': libraries,
            'stock_scripts': stock_script_names(root, sources),
            'community_missions': community_mission_names(root, sources),
            'squad_pilots': squad_pilot_ids(vol, sources),
            'inventory_planets': inventory_planets(vol, sources)}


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
    ('cfr12_own_files', cf_vec([cf_mission('mc1', end_date=28300110), cf_mission('mc2')],
                               campaign={'start_date': 28300101, 'pilot_file': 'campaign\\My Campaign\\Campaign.cs',
                                         'inventory_file': 'MC2.cs'}),
     'refused: a pilot file and an inventory file with the names of files the tool writes, campaign.cs and a mission\'s '
     'script, in another case'),
]
# ==== kind campaign_folder: end ====


def vectors_readme(n, n_built, n_refused):
    """The README.md that cs_gen.py vectors writes into the vectors folder (listed in vectors.csv like the rest)."""
    return """# cs_gen_vectors: the test vectors of cs_gen.py

Version %s. Free to use and share; not to be sold.

These are test cases for the script generator `cs_gen.py` (one folder up), not scripts to put into the game. Each
vector is a small JSON spec and what `cs_gen.py` must make of it, byte for byte. The manual is `docs/CS_GEN.md`
(section 9: the vectors and the check; section 10: the gate for a port of `build()` to JavaScript).

%d vectors: %d build, %d are refused.

## The files

| file | what |
|---|---|
| `NAME.json` | a spec, as given to `cs_gen.py build` |
| `NAME.cs` | the script that spec must give, exactly |
| `NAME.files.txt` | for a spec that makes several files (`campaign_folder`): their paths, one per line, in order |
| `NAME/campaign/...` | each of those files, exactly |
| `NAME.refused.txt` | for a spec that must be refused: its messages, one per line, in order |
| `NAME.warnings.txt` | for a spec that builds with warnings: the warnings, one per line, in order |
| `facts.json` | the facts every vector was built with (made by `cs_gen.py facts` from the stock scripts, the checker's tables and the community libraries) |
| `vectors.csv` | `file, sha256, note` for every other file here, this README included |
| `README.md` | this file |

## The names

`NAME` starts with the kind it tests: `s` server_config, `m` map_script, `r` a refusal of either (or of a spec with
no kind); `ov` overrun_map, `sw` swarm_map, `oc` overrun_convoy_map, `mi` mercs_sandd_map, `pb` paintball_map, `ch`
cnh_map, `na` nasherc_map, `hu` hunter_map, `cp` campaign_definition, `cn` campaign_news, `ct`
campaign_timeline, `cm` campaign_mission, `cf` campaign_folder. For those, an `r` after the letters marks a
refusal (`ovr03_...`). The number and the words after it say what the case tests.

## Running them

    python3 -I tools/cs_gen.py check tools/cs_gen_vectors
    python3 -I tools/test_cs_gen.py

`check` rebuilds every vector from its spec and `facts.json`, compares the bytes and each file's sha256 with
`vectors.csv`, and runs `cs_lint.py` on every script; `--no-lint` skips the checker. Nothing here changes: a spec of
your own goes in a folder of your own, `python3 -I tools/cs_gen.py build myspec.json My_Map.cs`.
""" % (VERSION, n, n_built, n_refused)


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
    put('README.md', vectors_readme(len(VECTORS), n_built, n_refused).encode('ascii'), 'what this folder is')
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


# cs_lint findings a vector may have, each with the condition under which it is expected. Without --strict none is
# expected: any finding fails the check. With --strict only these rules, and only where the spec meets the condition.
EXPLAINED_STRICT = {
    'mission-log': 'a map with music writes its own onMissionLoad(), which leaves out missionStdLib.cs\'s '
                   'logStandardMissionStart() unless "mission_log" is true: the form of Dynamix\'s templates and of 23 '
                   'of the 24 stock maps with an onMissionLoad() of their own; an Overrun map always writes its '
                   'onMissionLoad(), which calls OVMissionLoad(), and no Overrun map keeps the log call',
}


def explained(rule, spec):
    """True when a --strict finding of this rule is expected for this spec."""
    if rule == 'mission-log':
        if isinstance(spec, dict) and spec.get('kind') == 'overrun_map':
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
    # each community library's functions as a cs_lint.py --lib CSV (name,params,file,calls), from facts.json
    libdir = tempfile.mkdtemp(prefix='cs_gen_libs_')
    lib_csv = {}
    for lname in sorted(facts.get('libraries', {})):
        lp = os.path.join(libdir, lname + '.csv')
        with open(lp, 'w', encoding='ascii', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['name', 'params', 'file', 'calls'])
            for fn, n in facts['libraries'][lname]['functions']:
                w.writerow([fn, n, lname, ''])
        lib_csv[lname] = lp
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
        if not name.endswith('.json') or name == 'facts.json':
            continue
        base = name[:-5]
        spec = read_spec(os.path.join(folder, name))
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
                    for lname in KIND_LIBRARIES[spec['kind']]:
                        if lname not in lib_csv:
                            print('FAIL %s: facts.json has no library %s' % (fname, lname), file=out); fails += 1
                        else:
                            libs.append(lib_csv[lname])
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
    print('check: %d scripts rebuilt and %s, %d refusals rebuilt, %d files listed; facts.json %s; %s'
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
