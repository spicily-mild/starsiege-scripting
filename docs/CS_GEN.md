# cs_gen.py: a script generator for Starsiege

Version 1.1. Free to use and share; not to be sold.

`cs_gen.py` writes two kinds of Starsiege `.cs` script from a small JSON file (the *spec*):

- **`server_config`**: a dedicated server config (`Server_*.cs`), started with `Starsiege.exe -s <file name>`;
- **`map_script`**: the script of a multiplayer map (`<Map>.cs` beside `<Map>.mis`) for deathmatch, team deathmatch or
  capture the flag.

Every line it can write is a form that a stock script (shipped with the game) or a community script uses, with one
exception, `$Server::HostPublicGame = false;` (the `"private"` switch; section 7 says what it rests on); the
generator invents no script logic and writes no function of its own. A spec that would make a broken script, or one
that stops a server, is **refused** with a plain message, and nothing is written. Each generated file is untested
until it is loaded in the game, and says so in its head.

It needs Python 3 and nothing else (standard library only). Run it with `python3 -I`. In the release it is
`tools/cs_gen.py`; its test vectors and the facts it builds from are in `tools/cs_gen_vectors/`.

A statement marked `[S]` is what the stock scripts do, `[C]` what community scripts do, `[R, exe]` what a game run on
that build showed, and `[E, exe]` a reading of that build's executable, not run.

## Contents

Sections 1-7 and 11 are for users; 8-10 are for maintainers and for porting the generator.

1. Use
2. What it writes
3. The spec: common keys
4. The spec: `server_config`
5. The spec: `map_script`
6. Refusals and warnings
7. Every form it writes, with its source
8. The facts file
9. The test vectors and the check
10. Porting `build()` to JavaScript, and the gate
11. Not offered, and why
12. Proposals (not built)

## 1. Use

```
python3 -I tools/cs_gen.py build SPEC.json OUT.cs [--facts facts.json]
python3 -I tools/cs_gen.py check tools/cs_gen_vectors [--lint cs_lint.py | --no-lint]
python3 -I tools/cs_gen.py facts OUT.json
python3 -I tools/cs_gen.py vectors DIR
```

- **`build`** checks the spec and writes the script only when nothing is refused (exit code 0; 1 when refused). It
  prints each warning (`warning: ...`) and each refusal (`REFUSED: ...`).
  - The facts come from `--facts FILE`, else from the `facts.json` of the test vectors (`cs_gen_vectors/` beside
    `cs_gen.py`), else from a `facts.json` beside `cs_gen.py`. With none of them it stops and says so.
  - Save a map script under its map's name (`DM_My_Map.cs` for `"mission_name": "DM_My_Map"`): `build` warns when
    `OUT.cs` has another name.
  - The spec is read as a browser reads JSON: a UTF-8 byte order mark (Notepad writes one) is dropped; `NaN` and
    `Infinity` are not JSON and refuse the file.
- **`check`** rebuilds the test vectors of a folder and runs the checker `cs_lint.py` on every script (section 9). It
  needs `cs_lint.py` beside `cs_gen.py`, or `--lint FILE`; with `--no-lint` it compares the bytes only and says so.
- **`facts`** and **`vectors`** make the facts file and the vectors from the stock scripts and the tool tables
  (section 8). They run only where those tables are at hand, which the release is not; `build`, `check` and the tests
  need the shipped `facts.json` only.

An example spec and what it gives:

```json
{"kind": "map_script", "author": "YourHandle", "game_type": "dm", "mission_name": "DM_My_Map",
 "music": ["Gnash", "Cloudburst", "Cyberntx"], "planet_sound": "ice"}
```

```
// Author: YourHandle
// Made with cs_gen.py 1.1 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Deathmatch map script. Save it as DM_My_Map.cs beside DM_My_Map.mis.
// All DM's must include DropPointGroup.

$missionName = "DM_My_Map";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionLoad()
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
}

function onMissionStart()
{
   iceSounds();
}
```

## 2. What it writes

**The head.** Four comment lines, always:

```
// Author: <author>
// Made with cs_gen.py <version> (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
```

The `// Author:` line keeps the maker's name with the file when it is shared or catalogued.

**The bytes.** Plain ASCII only (every value the spec gives must be printable ASCII, so nothing else can get in). Line
ends are LF unless the spec says `"line_end": "crlf"`; the game loads both (the stock scripts, retail 1.000's and the
1.004 patch's alike, are CR LF). The file ends with exactly one line end, never with stray bytes after it. The same spec
always gives the same bytes, whatever the order of its keys.

**A server config** holds, in the order of the stock `Server_DM_ALL.cs` and `Server_TDM_ALL.cs`: the server's name,
password and limits, team play and its teams, team damage (when asked), the two switches that keep a server off the
public lists (when asked), the mission list, the starting stage, and the lists of allowed vehicles, components and
weapons, either at the file's top level (retail 1.000's stock form) or inside `function setAllowedItems()` (stock
1.004's form, and the community's).

**A map script** holds, in the form of Dynamix's `DM_Template.cs` and `CTF_Template.cs`: `$missionName`, for capture
the flag the six flag and score values, the two `exec()` lines of its game-type library,
`setDefaultMissionOptions()`, and when asked `onMissionLoad()` with the music and `onMissionStart()` with the pad
values and the ambient sounds (for capture the flag it always has `onMissionStart()`, which calls `initGlobalVars()`).
With `"pads"` it also has the stock maps' own heal, ammo and all-in-one pad triggers.

The map itself (`.mis`) is not made here: the script's companion is a mission whose drop point groups match the game
type ("All DM's must include DropPointGroup", "All TDM's must include at least 2 teams": `DM_Template.cs`), and for
capture the flag one base per team with its flag and flag trigger, as the stock CTF missions have.

## 3. The spec: common keys

A spec is one JSON object. A key the kind does not know is refused (keys are case-sensitive: `hostName` is not
`hostname`).

| key | value | default | notes |
|---|---|---|---|
| `kind` | `"server_config"` or `"map_script"` | required | |
| `author` | text | required | your name or handle, written into the head; printable ASCII, one line, not empty |
| `exe` | `"1000"` or `"1004"` | `"1004"` | the game build the script is for (a string). With `"1000"` (retail 1.000) a spec is refused what 1.000 does not have (`team_damage`) |
| `line_end` | `"lf"` or `"crlf"` | `"lf"` | |

Values that are a fixed choice (`kind`, `exe`, `line_end`, `game_type`, `items_form`, team colours, track and sound
names) must be written exactly as listed: `"DM"` for `"dm"` is refused with the right spelling in the message.

Numbers must be whole numbers (`16`; `16.0` is read as 16). Text that is written inside `"..."` in the script
(host name, password, map names) may not hold `"` or `\`.

## 4. The spec: `server_config`

Defaults are those of the stock `Server_DM_ALL.cs`.

| key | value | default | source and notes |
|---|---|---|---|
| `hostname` | text, 1 to 21 characters | required | the server's name in the server list. Stock configs: "Must be less then 22 characters" |
| `password` | text | `""` | "Leave blank for none" (stock) |
| `max_players` | 1-999999 | 16 | more than 16 is written, with a warning: stock "16 is highest recommended" (`Server_WAR.cs`: "12 is highest recommended for this game"). Dynamix's press kit: "Player limit is determined by available bandwidth, with no hard coded limit in the game"; community configs set 17, 20 and 64. No script or document gives an upper limit, so none is set beyond the tool's whole-number limit |
| `frag_limit` | 0-999999 | 0 | kills by one player that end the mission; 0 = no limit (stock: "If zero, kills are never reset") |
| `time_limit` | 0-1440 | 20 | minutes; 0 = no time limit (stock `Server_WAR.cs` writes 0 under the comment "Must be a positive integer"; the Pilot Guide: "Leave blank to indicate no time limit"). The game's own message caps it: "a positive number less then or equal to 1440 ... or leave it blank". It counts from the first drop-in, not from the load |
| `mass_limit`, `combat_value_limit` | 0-999999 | 0 | per vehicle; 0 = no limit (stock) |
| `team_mass_limit`, `team_combat_value_limit` | 0-999999 | 0 | per team, used only with team play; 0 = no limit (stock) |
| `tech_level_limit` | 0-128 | 0 | stock: "less then or equal to 128 or zero for no limit" |
| `team_play` | true/false | false | `$server::TeamPlay`. **A team map needs `true` here**: on a dedicated server the config's value stands for every map of the cycle, whatever the map script says. The engine reads `TeamPlay` and the team list once, when the server starts, and a dedicated server never runs a map's `setDefaultMissionOptions()` [E, retail 1.000 and 1.004]. The stock libraries read `$server::TeamPlay` again at each mission, so a `TeamPlay` line a map runs later changes the script rules and the scoreboard [S], not the engine's teams [E, retail 1.000 and 1.004] |
| `teams` | list of `red`, `blue`, `yellow`, `purple` | | required with `team_play` true, at least two (the manual: at least two teams); refused without team play. Writes the four `$server::AllowTeam...` lines, those named `TRUE`, the others `FALSE`. On a dedicated server this list holds for every map of the cycle: the engine reads it once, when the server starts, and the maps' own `AllowTeam` lines are not run there [E, retail 1.000 and 1.004]. Each stock team map allows fixed colours (the `CTF_` maps Blue and Purple, `WAR_Martian_Standoff` Red and Yellow, `Starsiege_Football` Red and Blue); every stock config that runs one allows the same. `build` warns when `teams` names fewer than two of a listed stock team map's colours |
| `drop_in_progress` | true/false | true | `false` refuses a join while a game is under way |
| `allow_mixed_tech` | true/false | true | `true` lets human vehicles use Cybrid components and the reverse |
| `factory_veh_only` | true/false | false | only the preset vehicles |
| `team_damage` | true/false | not written | `$server::TeamDamage`, from the 1.003 patch. `false` (and, on 1.004, not set): damage between team-mates in multiplayer is cut to 1 percent; `true`: full damage [E, 1.003 and 1.004]. Not set, 1.003 gives full damage (its readme: on by default in 1.003, off in 1.004). Refused with `"exe": "1000"`: retail 1.000 has no such variable |
| `private` | true/false | false | `true` writes `$serverHeartBeat = false;` and `$Server::HostPublicGame = false;`, to keep the server off the public server lists. Set it for a test server or one on a local network. The first is a stock line (`console.cs`); the second is set by no known stock or community script (section 7). With neither set, a stock 1.004 server stalls about 30 seconds, about 2 and again about 4 minutes in, and its players freeze each time [R, 1.004] |
| `missions` | list of map names, at least one | required | `$MissionCycling::Stage0`, `Stage1`, ... The game steps through them by itself when a mission ends and starts again at `Stage0` after the last. Each name must be one of the 24 stock maps (any case: the stock `Server_DM_ALL.cs` writes `DM_Terran_conquest`), unless `custom_maps_ok` is true. A name is the map's name alone: no folder, no `.mis` or `.cs` (the stock `loadMission()` adds `".mis"` and `".cs"` to it). A stock team map (its script sets `$server::TeamPlay` true: the six `CTF_` maps, `WAR_Martian_Standoff`, `Starsiege_Football`) is refused without `team_play` |
| `custom_maps_ok` | true/false | false | `true` accepts map names that are not stock, each with a warning: a stage naming a map the server does not have stops the cycle there and leaves the server with no mission, with no fall-back to `Stage0` |
| `start_stage` | 0 to the last stage | 0 | `$server::Mission = $MissionCycling::StageN;`, the stage the server starts on |
| `items_form` | `"top_level"` or `"set_allowed_items"` | `"top_level"` | where the allow lists go: see below |
| `vehicles`, `components`, `weapons` | `{"all": ..., "on": [ids], "off": [ids]}` | `{"all": true}` | see below |

**The allow lists.** Each of `vehicles`, `components`, `weapons` is written as the stock configs write it: first the
keyword line, `allowVehicle(all, TRUE);` or `allowVehicle(all, FALSE);` (from `"all": true` / `false`), then one line
per id: `"on"` ids `TRUE`, then `"off"` ids `FALSE`, each with the item's name as a comment where a stock config gives
one (`allowWeapon(101, TRUE); //Laser`). An id must be one the stock data files define (vehicles: the ids of
`datVehicle.cs`; weapons: `datWeapon.cs`; components: the component files); an id may be named once. So "only
Emancipators" is `"vehicles": {"all": false, "on": [30]}`, and "everything but the Shield Modulator" is
`"components": {"all": true, "off": [840]}`.

- `"items_form": "top_level"` (retail 1.000's stock form, its 12 `Server_*.cs`): the calls stand at the file's top
  level and run once, when the server starts. A map's own `allowVehicle()` calls then stay in force on the next map
  unless that map sets them again.
- `"items_form": "set_allowed_items"` (the form of the 12 stock 1.004 `Server_*.cs`, and of about 100 community
  server files): the same calls inside `function setAllowedItems()`, which the stock 1.004 `loadMission()` calls
  before each map's script (`stdlib.cs`) [S]. So the server's list is set again at every mission, and a map's own
  calls, run after it, still win for that map. **Not for retail 1.000**: its `loadMission()` has no such call, and
  nothing in its stock scripts calls `setAllowedItems()` [S, 1.000], so the lines would not run. With `"exe": "1000"`
  use `"top_level"`; `build` warns.
- In the `set_allowed_items` form, `"vehicles": {"all": "default"}` writes `exec("defaultVehicles.cs");`: the stock
  list that turns every vehicle off, then on the Hercs and tanks of the Terrans, Knights, Cybrids, Metagen and Rebels,
  Harabec's Predator and the Pirate's Emancipator (the flyers, transports, artillery, drones and the other pirate,
  special, single-player and cinematic ids stay off). Four stock 1.004 configs open with this reset
  (`Server_DM_ALL.cs`, `Server_CTF_ALL.cs`, `Server_TDM_ALL.cs`, `Server_Football.cs`) [S], and 40 community configs.

**On retail 1.000 `allowVehicle(all, FALSE)` leaves the cheat vehicles allowed**; since 1.003 it acts on every
vehicle (the 1.003 readme). So with `"exe": "1000"`, `build` warns for `"all": false` for vehicles. It warns for
`"all": "default"` too: retail 1.000 ships no `defaultVehicles.cs` (the 1.004 patch adds it), and a copy of 1.004's,
which opens with `allowVehicle( all, false);   // first turn them all off`, leaves them allowed there.

A ban does not reach the AI vehicles a script makes (they keep their stock weapons), nor a vehicle already in the field
that carries the item [R, 1.000].

## 5. The spec: `map_script`

| key | value | default | source and notes |
|---|---|---|---|
| `game_type` | `"dm"`, `"tdm"` or `"ctf"` | required | deathmatch, team deathmatch, capture the flag |
| `mission_name` | letters, digits and `_` | required | `$missionName`; also the file name of the `.cs` and the `.mis`. This tool names a deathmatch map `DM_...`, a team deathmatch `DM_...` or `TDM_...`, a capture the flag map `CTF_...`: the prefix names the game type in the stock maps and most community maps (some community maps go without one), and the tool keeps that convention. The name of a stock map is refused in any case: a loose `.cs` of that name would replace the stock map's own script |
| `teams` | list of `red`, `blue`, `yellow`, `purple` | all four | the `$server::AllowTeam...` lines (`true` for those named). In the Create Game screen a team left out by `AllowTeam...` alone comes back as soon as the host picks a game type; `disableTeam...` keeps it out, so with fewer than four named the tool writes both (`disable_teams`) [E, retail 1.000 and 1.004]. At least one; at least two for `tdm` ("All TDM's must include at least 2 teams") and `ctf` ("All CTF's must include 2 or more teams"). In plain deathmatch every player is on red whatever this says ("For straight DM's, everyone is red") |
| `disable_teams` | list of team colours (may be empty) | the teams not in `teams`; with all four in `teams`, `ctf` writes four `false` lines and `dm`, `tdm` write none | the `$server::disableTeam...` lines, `true` for those named. The stock maps that allow fewer than four teams set each to the opposite of its `AllowTeam` (the default); `CTF_Template.cs` sets all four of each `true`, for the mapper to edit: left so, the Create Game screen closes every team, while a dedicated server allows all four, since it reads only `AllowTeam...` [E, retail 1.000 and 1.004]. A team named in both lists is written, with a warning. Team maps of other kinds set them too (`WAR_Martian_Standoff.cs`, `Starsiege_Football.cs`), and so does the stock deathmatch map `DM_City_on_the_Edge.cs` ("what can the server admin choose for available teams": Yellow and Purple `true` beside `AllowTeam` Red and Blue); the stock deathmatch maps that allow all four teams leave them out. Only the Create Game screen reads them: a `true` greys that team's box, so the team cannot be picked; a dedicated server never reads them [E, retail 1.000 and 1.004] |
| `ctf` | `{"max_flag_count", "flag_value", "carrier_value", "kill_points", "death_points", "flag_time"}` | 4, 5, 2, 1, 1, 240 | `ctf` only; any key may be left out (the template's value is written). `$maxFlagCount` (flags a team needs to win; 1 or more), `$flagValue` (points for a capture), `$carrierValue` (points for killing a flag carrier), `$killPoints`, `$deathPoints`, `$flagTime` (seconds a carrier may hold a flag before it goes home; 1 or more). Each 0-999999 |
| `music` | list of track names, one or more | not written | `onMissionLoad()` with `cdAudioCycle(...)`. The 12 names the stock 1.004 `cdAudioTracks.cs` registers, in track order: `Yougot`, `Newtech`, `CloudBurst`, `SS4`, `Purge`, `Mechsoul`, `SS3`, `Watching`, `Terror`, `Gnash`, `Cyberntx`, `SS1` (tracks 2 to 10 and 12 to 14; a commented-out list of 16 above them registers nothing). The stock multiplayer maps name 3 or 4, Dynamix's scripts of other kinds 1 to 4, community maps 1 to 7 (`cdAudioCycle("Gnash");`; `TDM_Buzzbum.cs` names five); no script or document gives a maximum. A name is taken in any case and written as given: stock maps write `"Cloudburst"` and `ss4` [S] |
| `mission_log` | true/false | false | with `music` only: `true` keeps `logStandardMissionStart();` in the map's `onMissionLoad()` (the mission log's "Mission Started" line, written only when the server keeps a mission log). The templates and 23 of the 24 stock maps with an `onMissionLoad()` of their own leave it out; `CTF_Balance_of_Power.cs` keeps it. Without `music` the map writes no `onMissionLoad()` and the library's own, which writes the log, stays |
| `planet_sound` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus` | not written | the ambient sound of the planet, `iceSounds();` etc. in `onMissionStart()`: the functions of the stock `missionStdLib.cs` (`DM_Template.cs` lists nine of them; `titanSounds()` is used by five stock maps). `europa`, `mercury`, `moon`, `pluto` and `temperate` are empty there (no sound). They need the mission's `World\terrain` object |
| `weather_sound` | `avalanche`, `earthquake`, `meteor`, `storm`, `wind` | not written | a weather sound before the planet's, as stock `CTF_Winter_Wasteland.cs` writes `windSounds();` then `iceSounds();`. `missionStdLib.cs` marks each "for" a planet (avalanche Ice, meteor Titan, earthquake Mercury, storm Temperate, wind Mars); stock pairs wind with ice too, so any pair is accepted. They need the mission's `World\terrainPal` object |
| `pads` | `{"heal_rate", "ammo_rate", "pad_wait_time", "zen_wait_time"}`, all four | not written | `dm` and `tdm` only: see below. The tool writes the four together, as `DM_Cold_Titan_Night.cs` and three other stock maps do (`DM_Moonstrike.cs` sets three, without `$padWaitTime`; `WAR_Martian_Standoff.cs` three, without `$zenWaitTime`) |
| `allow_deathmatch` | true/false | false | `tdm` only (refused for `dm` and `ctf`): `$server::AllowDeathmatch`, whether the Create Game menu offers the map as a deathmatch too (see below). `true` is `DM_Template.cs`'s line; a host who then starts it as a deathmatch drops every player at `MissionGroup\DropPointGroup`, so the `.mis` needs that group beside the teams' groups (the script's head says so; without it the engine drops players at any drop point of the map, the teams' included [E, 1.004]). `false` is the form of the team maps that have no deathmatch drop points |
| `allow_team_play` | true/false | true | `dm` only (refused for `tdm` and `ctf`): `$server::AllowTeamPlay`, whether the Create Game menu offers the map as a team deathmatch too (see below). `true` is `DM_Template.cs`'s "Do not edit" line; `false` makes a deathmatch-only map, as community `Night_Time.cs` (`$server::AllowDeathmatch = true; //DeathMatch only for this map` with `$server::AllowTeamPlay = false;`) |

**`TeamPlay`, `AllowDeathmatch` and `AllowTeamPlay`.** `$server::TeamPlay` is the mode the map is played in
(`false` deathmatch, `true` teams). `$server::AllowDeathmatch` and `$server::AllowTeamPlay` are the modes the
multiplayer Create Game menu offers for the map; they are not tied to `TeamPlay`. Dynamix's `DM_Template.cs` keeps
both `true` ("Do not edit this line!!!") and says to change only `TeamPlay` to `"true"` for a team deathmatch, and
Dynamix's `STDLIBIN.DOC` says the template "merely needs to be renamed and can be used for any straight DM or 4 team
TDM". `CTF_Template.cs` and the stock team maps (the six `CTF_` maps, `WAR_Martian_Standoff.cs`,
`Starsiege_Football.cs`) write `AllowDeathmatch = false`, and the community's team maps that do say why: the map has
no deathmatch drop points (`TDM_Balance_of_Power.cs`, `TDM_Stab_n_Grab.cs`, `TDM_Starsiege_Football.cs`:
`$server::AllowDeathmatch = false; // reds would be dropped on 1 base`; `SS function.doc`: `// no DM dropPoints`).
Community deathmatch-only maps write the other switch false (`Night_Time.cs`: `$server::AllowDeathmatch = true;
//DeathMatch only for this map` and `$server::AllowTeamPlay = false;`). What the tool writes:

| `game_type` | `TeamPlay` | `AllowDeathmatch` | `AllowTeamPlay` |
|---|---|---|---|
| `dm` | `false` | `true` | `allow_team_play`, default `true` (`DM_Template.cs`) |
| `tdm` | `true` | `allow_deathmatch`, default `false` (a team deathmatch made here may have no plain `DropPointGroup`) | `true` |
| `ctf` | `true` | `false` (`CTF_Template.cs`) | `true` (`CTF_Template.cs`) |

**Team maps on a dedicated server.** `setDefaultMissionOptions()` is called only by the Create Game screen, when a host
picks the map; the stock `loadMission()` defines it and does not call it [S]. A dedicated server keeps its config's
`$server::TeamPlay` and its `$server::AllowTeam...`: the engine reads them once, when the server starts, for every map
of the cycle [E, retail 1.000 and 1.004]. Run a `tdm` or `ctf` map with `"team_play": true` and its teams in the
server config. The script says so in a comment.

**Pads.** The stock library `multiplayerStdLib.cs` already makes every trigger whose script class is `ZenHeal`,
`ZenAmmo` or `ZenAll` a pad, with fixed values (100 points of repair, 5 percent ammunition, no wait), and reads none of
`$healRate` or `$ammoRate`. The stock maps that set their own values (`DM_Cold_Titan_Night.cs`, `DM_Heavens_Peak.cs`,
`DM_Impact.cs`, `DM_Lunacy.cs`) set the four values in `onMissionStart()` and define their own `onEnter` and
`onContact` for the three pads, which read them. `"pads"` writes exactly that: the four assignments, and the six pad
functions copied from `DM_Cold_Titan_Night.cs`. `heal_rate` is the repair per contact, `ammo_rate` the percent of
ammunition per contact, `pad_wait_time` the seconds a pad rests after use (the stock copies use it for all three pads);
`zen_wait_time` is read by the library's rules text and by its team-coloured zen pads. Each 0-999999. The pads act only
on triggers of those script classes in the mission. `ctf` maps are refused `pads`: no stock CTF map sets them.

## 6. Refusals and warnings

A refused spec writes nothing. All refusals are listed at once, each as `key: message`, in the order the checks run.

| refusal | why |
|---|---|
| the spec is not an object; `kind` missing or not one of the two | |
| a key the kind does not know (also inside `vehicles`, `pads`, `ctf`, ...) | a misspelt key would be silently ignored |
| a required key missing (`author`, `hostname`, `missions`, `game_type`, `mission_name`; `teams` with team play; all four `pads` values) | |
| a fixed choice in the wrong case or not in the list | the message gives the right spelling |
| text that is not printable ASCII on one line; `"` or `\` in text written inside `"..."` | the game reads plain ANSI text; a quote would end the string early |
| `hostname` empty or 22 characters or more | stock: "Must be less then 22 characters" |
| a number that is not whole, a `true`/`false` or text where a number belongs, or outside its range | the ranges in sections 4 and 5; 999999 at most, since a number of 7 digits or more turns into `1.23456e+06` once the script computes with it (1.004; retail 1.000 rounds the last digit, `1.23457e+06`) |
| `true`/`false` expected and something else given (`1`, `"yes"`) | |
| a mission that is not a stock map, without `custom_maps_ok` | a stage naming a map that does not exist stops the cycle and leaves the server with no mission |
| a mission name with a folder (`/`) or ending in `.mis` or `.cs` | the stock `loadMission()` adds `".mis"` and `".cs"` itself |
| a stock team map in a server without team play | the config's `$server::TeamPlay` stands on a dedicated server |
| `start_stage` past the last mission | |
| `teams` without team play; fewer than two with it; a colour twice or unknown | |
| `team_damage` with `"exe": "1000"` | retail 1.000 has no `$server::TeamDamage` |
| an item id the stock data do not define, an id twice, `"default"` vehicles outside `setAllowedItems()` | |
| a map name that is a stock map's, has characters other than letters, digits and `_`, or does not start with the tool's prefix for its game type | |
| fewer teams than the game type needs; `ctf` outside capture the flag; `pads` in capture the flag | |
| an empty `music` list; a track name not in `cdAudioTracks.cs` (in any case); an unknown sound | |
| `mission_log` true without `music` | it would change nothing |

Warnings do not stop the build: `max_players` above 16; a stage that is not a stock map (with `custom_maps_ok`); a
stock team map in the mission list whose fixed colours `teams` names fewer than two of; on retail 1.000,
`"items_form": "set_allowed_items"` (its `loadMission()` never calls `setAllowedItems()`), and `"all": false` or
`"all": "default"` for vehicles; and in a map script a team named in both `teams` and `disable_teams`.

A message never repeats a number the spec gave (it names the place: `vehicles.on: item 2 ...`), and repeats text only
after it has passed the plain-text test, so a port prints the same bytes.

## 7. Every form it writes, with its source

| form | source |
|---|---|
| the four head lines | this tool's own comment lines |
| `$server::Hostname = "..."; $server::Password = "...";` and each `$server::...Limit`, `TeamPlay`, `DropInProgress`, `AllowMixedTech`, `FactoryVehOnly` assignment, `TRUE`/`FALSE` | stock `Server_DM_ALL.cs`, `Server_TDM_ALL.cs` (the name written whole as in the community's `Server_OV.cs` of Overrun 3.5, by Orogogus, Pincushion and Dolf Kooz) |
| the short comments over them | stock `Server_DM_ALL.cs`'s comments, shortened |
| `$server::AllowTeamRed/Yellow/Blue/Purple = TRUE/FALSE;` | stock `Server_TDM_ALL.cs`, `Server_CTF.cs` (that order) |
| `$server::TeamDamage = TRUE/FALSE;` | the 1.003 and 1.004 patch readmes; `Server_OV.cs` (Overrun 3.5) writes `$server::TeamDamage = true;` |
| `$serverHeartBeat = false;` | stock `console.cs` (its mission editor branch) |
| `$Server::HostPublicGame = false;` | **no known stock or community script sets it.** The 1.004 executable sends heartbeats to the master servers only while `$Server::HostPublicGame` and `$ServerHeartBeat` are both true [E, 1.004]; with neither set, a stock 1.004 server stalls about 30 seconds in a host name lookup, about 2 and again about 4 minutes in [R, 1.004] |
| `$MissionCycling::StageN = "...";` and `$server::Mission = $MissionCycling::StageN;` | every stock `Server_*.cs` |
| `allowVehicle(all, TRUE);` and the same for components and weapons | retail 1.000's stock `Server_DM_ALL.cs` (at its top level) |
| `allowWeapon(all, FALSE);` then `allowWeapon(101, TRUE); //Laser` | stock `Server_TDM.cs` |
| `allowVehicle(29, FALSE); //Prometheus` | stock `Server_CTF.cs`; the names in the comments are those of the 12 stock configs |
| `function setAllowedItems() { exec("defaultVehicles.cs"); allowComponent(all, TRUE); allowWeapon(all, TRUE); }` and its two comment lines | stock 1.004 `Server_DM_ALL.cs` (`Server_CTF_ALL.cs` and `Server_TDM_ALL.cs` alike); 40 community configs of one form (the SSP server templates' `server_ctf_all.cs` and others; `Server_OV.cs` of Overrun 3.5) |
| per-id lines inside `setAllowedItems()` | community `Server_ODM_ALL.cs` (odm.zip): `allowComponent(875, FALSE); //Field Stabilizer` after the reset; the M.I.B. Map Pack's NASHERC configs |
| `$missionName = "...";`, the two `exec()` lines, `function setDefaultMissionOptions()` with the `TeamPlay`, `AllowDeathmatch`, `AllowTeamPlay` and `AllowTeam...` lines, `true`/`false` | Dynamix's `DM_Template.cs` and `CTF_Template.cs` (Youth in Asia), the stock maps (Chupie Doll & Youth in Asia) |
| a team deathmatch's `TeamPlay = true;` with `AllowDeathmatch = false;` (the default) | every stock team map (`CTF_Winter_Wasteland.cs`, `WAR_Martian_Standoff.cs`, `Starsiege_Football.cs`); community `TDM_Balance_of_Power.cs` ("reds would be dropped on 1 base") |
| a team deathmatch's `TeamPlay = true;` with `AllowDeathmatch = true;` (`allow_deathmatch`) | Dynamix's `DM_Template.cs` with `TeamPlay` changed to `true`, as its comment says |
| a deathmatch's `AllowTeamPlay = false;` (`allow_team_play`) | community `Night_Time.cs` ("DeathMatch only for this map") |
| the six CTF values before the `exec()` lines | `CTF_Template.cs` |
| `$server::disableTeam... = true/false;` | `CTF_Template.cs`; the stock CTF maps (`CTF_Winter_Wasteland.cs`); for deathmatch and team deathmatch stock `DM_City_on_the_Edge.cs` |
| `function onMissionLoad() { cdAudioCycle("...", ...); }` | the templates; every stock map |
| `// left over from missionStdLib.cs` `logStandardMissionStart();` | stock `CTF_Balance_of_Power.cs` keeps the call; the comment is the form of stock `DMstdLib.cs` |
| `function onMissionStart() { initGlobalVars(); ... }` | `CTF_Template.cs`; `CTF_Winter_Wasteland.cs` ("a necessary call to CTFstdlib.cs") |
| `$healRate = 100; $ammoRate = 3; $padWaitTime = 45; $zenWaitTime = 90;` in `onMissionStart()` | stock `DM_Cold_Titan_Night.cs`, `DM_Heavens_Peak.cs`, `DM_Impact.cs`, `DM_Lunacy.cs` |
| `windSounds();` then `iceSounds();` | stock `CTF_Winter_Wasteland.cs`; the functions are stock `missionStdLib.cs`'s |
| `ZenHeal/ZenAmmo/ZenAll::trigger::onEnter` and `onContact` with `Zen::onEnter(...)` and `Zen::work(...)` | copied from stock `DM_Cold_Titan_Night.cs` (the same in the three other maps above) |
| the comment lines saying where to save the file and what the mission needs | `DM_Template.cs` and `CTF_Template.cs`'s notes, and this tool's |

Stock forms that are **not** written: the stock configs open with `exec(serverLocation);` and name the server
`strcat($Location, ": DM All")`. `serverLocation.cs` is a one-line Dynamix file that sets `$location` to a short place
name (`"US"`; the file asks the host to change it); the 1.004 patch adds it as `scripts\serverLocation.cs`, the retail
1.000 install has none (it is also on some discs: the French release, the 1998-99 Players Council and beta discs), so
it is not in every install, and the generator names the server whole instead.

## 8. The facts file

`build()` takes its choices from one JSON file, `facts.json` (`cs_gen.py facts OUT.json`; a copy is shipped with the
vectors). It is written with sorted keys, one-space indent and ASCII only, so the same tables give the same bytes. It
holds:

| key | what | made from |
|---|---|---|
| `data` | the vehicle, weapon and component ids the data files define | `dat_lint.py --dump-facts` over the data files of the stock 1.004 `scripts.vol` |
| `names` | each id's name, as the stock configs' comments give it | the 12 stock `Server_*.cs` |
| `stock_maps` | the 24 stock multiplayer maps, each with `team_play` (its script sets `$server::TeamPlay` true) and `allow_teams` (the `$server::AllowTeam...` values its script writes, `{}` for a map that writes none, as `DM_Impact.cs`) | the retail 1.000 `multiplayer\*.mis` and their `.cs` |
| `cd_tracks` | the track names, in track order | the stock 1.004 `cdAudioTracks.cs` (the lines that run, not the commented-out list) |
| `planet_sounds`, `weather_sounds` | the sound functions with no arguments, the weather ones with the planet their comment names | `missionStdLib.cs` of the stock 1.004 `scripts.vol` |
| `commands` | the 763 engine commands of 1.004: name, argument counts, side, whether retail 1.000 has it, usage text; the eight that only retail 1.000 has are in `cs_lint.only_1000` | `cs_command_reference.csv` |
| `cs_lint` | what the checker knows: order keywords and values, speeds, callback names per object kind, vehicle ids per class, team tags, key-bind words, the libraries a map must `exec` itself, the language's keywords, every rule with its severity and text, the commands only retail 1.000 has (`only_1000`: lower case name to `[as written, the 1.003 name or null]`) | `cs_lint.py`'s own tables |
| `sources` | the sha256 of each stock script and table above; the 1.004 data files are represented by the sha256 of `dat_lint.py --dump-facts`'s output over them, not file by file, and `cs_lint.py` by the sha256 of its tables as `cs_lint` holds them, not of the whole file | |
| `terms` | "Free to use and share; not to be sold." | |

`commands` and `cs_lint` are not used by version 1.1's two kinds; they are there so that a page built on the facts and
the checker read the same truth. The regular expressions among them (`cs_lint.bind_device_regex`,
`cs_lint.bind_object_regex`) are in Python's syntax as the checker has them: `(?i)` at the start means "ignore case",
which JavaScript writes as the `i` flag. When a source table changes, `facts.json` changes, and `check` fails until the vectors
are written again and the difference reviewed.

## 9. The test vectors and the check

`cs_gen.py vectors DIR` writes, for every vector: its spec (`NAME.json`), and either the script it gives (`NAME.cs`)
or its refusal (`NAME.refused.txt`: one message per line, in order, LF, UTF-8), plus `NAME.warnings.txt` when it warns;
and `facts.json` and `vectors.csv` (`file, sha256, note` for every file). Version 1.1 has 51 vectors: 7 server configs
(`s01`-`s07`), 12 map scripts (`m01`-`m12`) and 32 refused specs (`r01`-`r32`). Every key is used by a vector that
builds, so every form written is gated byte for byte; every refusal and every warning the code can give is given by
at least one vector (`test_cs_gen.py` checks both: it finds each `c.err(...)` and `c.warn(...)` of the core and fails
when no vector reaches one). They also cover both line ends, both item forms, whole numbers written `100.0` and `90.0`
(`9e1` in the spec), ids that JavaScript reads or prints differently (`1e21`, numbers past 2^53), and a refused
`team_play` (`r23`: neither true nor false, see section 10).

`cs_gen.py check DIR` rebuilds every vector from its spec and `DIR/facts.json` and compares the bytes; checks each
file's sha256 against `vectors.csv`, `facts.json` included; where the stock scripts and tool tables `facts.json` is
made from are at hand, makes it again and compares (elsewhere it says that `facts.json` was checked by its sha256
only); and runs `cs_lint.py --json` on every script for both builds (`--exe 1000` and `--exe 1004`), with and without
`--strict`. It passes when every byte matches, the checker finds no syntax error and no finding, and with `--strict`
only the explained finding `mission-log`, and that only on a map with `music` and without `"mission_log": true` (such
a map leaves out the library's mission-log call, as the templates do). Without `cs_lint.py` beside `cs_gen.py` it
fails unless given `--lint FILE` or `--no-lint`. `test_cs_gen.py` runs the check and tests every refusal and warning,
the head, the line ends and that the output does not depend on key order; it needs only `cs_gen.py` and the vectors
folder, and skips, saying so, the lint test without `cs_lint.py` and the rewrite of the vectors without the tables.

## 10. Porting `build()` to JavaScript, and the gate

The Python form is the oracle for a port to plain JavaScript, for a web page that makes scripts in the visitor's
browser. Part 1 of `cs_gen.py` (from `KINDS` to `build()`) is written to port line for line: plain objects, arrays,
strings and numbers, explicit loops, no regular expressions, no locale, no number formatting beyond whole numbers. The
page loads `facts.json` as it is and calls `build(spec, facts)` (and `check(spec, facts)` for the messages).

What a port must get right:

- **Types.** JSON object: `v !== null && typeof v === 'object' && !Array.isArray(v)`; array: `Array.isArray(v)`;
  `true`/`false`: `typeof v === 'boolean'` (test it before numbers: Python's `bool` is also an `int`); whole number:
  `typeof v === 'number' && Number.isInteger(v)`; text: `typeof v === 'string'`.
- **Numbers** are written with `String(v)`; the ranges keep them whole and below 1,000,000. A refusal never repeats a
  number the spec gave (`r24` holds `1e21`, which JavaScript prints `1e+21`, and `9007199254740993`, which it reads as
  `9007199254740992`), so no number formatting can differ.
- **`null` is not `false`.** A refused value comes back as `None` in Python, `null` in JavaScript, and later checks
  compare it only with `is True` / `is False` / `is None`: write `=== true`, `=== false`, `=== null`, never `!v` or
  `if (v)`. With `"team_play": "yes"` (`r23`) team play is neither on nor off: `teams` is checked as given and a
  stock team map in the list is not refused, so the only refusal is `team_play: must be true or false`.
- **JSON.** The page parses a spec with `JSON.parse`, which refuses `NaN` and `Infinity` (so does `cs_gen.py build`);
  a file read as text through the browser's UTF-8 decoder loses its byte order mark (so does `build`).
- **`key in spec`** is `Object.prototype.hasOwnProperty.call(spec, key)`; the unknown-key check walks
  `Object.keys(spec).sort()` (the same order as Python's for ASCII keys).
- **Text** is checked as printable ASCII (char codes 32-126) before its length is taken, so `length` counts the same in
  both. `lower_ascii()` lowers A-Z only.
- **Joining:** lines are joined with `"\n"` or `"\r\n"` and one more line end is added at the end.
- **Errors:** `build()` throws with the messages; `check()` returns `{errors, warnings}` in the order the Python form
  gives them.

**The gate.** The port passes when, for every row of `vectors.csv`:

1. each `NAME.json` spec, given with `facts.json` to the port's `build()`, gives bytes whose SHA-256
   (`crypto.subtle.digest('SHA-256', ...)` of the ASCII bytes) equals the row of `NAME.cs`;
2. each spec whose vector is `NAME.refused.txt` is refused, and the port's `check()` errors, joined with `"\n"` and
   one more `"\n"`, equal that file byte for byte (and `NAME.warnings.txt` likewise for the warnings);
3. `facts.json` is the file the port loaded (its SHA-256 equals its row).

Run the vectors in a headless browser the way the page will run them, compare every row, and report the count that
pass; all 51 specs must.

**Running the gate from the release.** The gate needs the released files only: the vectors folder
(`tools/cs_gen_vectors/`: the specs, outputs, refusals, warnings, `facts.json`, `vectors.csv`) for the port, and
`cs_gen.py`, `test_cs_gen.py` and `cs_lint.py` in the `tools/` folder above it for the Python side:

```
python3 -I tools/cs_gen.py check tools/cs_gen_vectors
python3 -I tools/test_cs_gen.py
```

`check` then says `facts.json checked by its sha256 in vectors.csv (the tables it is made from are not here)` and ends
with `OK`; the tests end with `OK (skipped=1)` (the rewrite of the vectors, which needs the tables). Neither needs the
stock scripts. When `cs_gen.py` changes, the vectors are written again (`vectors`, where the tables are) and checked,
and the port is gated again on the new vectors. The Python checker `cs_lint.py` stays the offline check of what the
port makes; it is not ported.

## 11. Not offered, and why

- **The location file** (`exec(serverLocation);`): see the end of section 7.
- **An empty last stage** (`$MissionCycling::Stage6 = "";`, written by some community configs): what the engine does
  with an empty stage has not been run.
- **The other allow keywords** (`all_hercs`, `all_tanks`, `all_human`, `all_cybrid`, `all_common`, `all_alien`,
  `all_ammo`, `all_energy`, `all_locking`): a handful of community maps use them, no stock or community config.
- **`$server::AllowDeathmatch`, `$server::AllowTeamPlay`, `$server::disableTeam...` in a server config**: a dedicated
  server never reads them [E, retail 1.000 and 1.004]; the lines in the community's `Server_ODM_ALL.cs` (odm.zip) and
  `Server_HercRace.cs` (hercrace.zip) do nothing there. The tool writes them in map scripts only.
- **Packet settings** (`$pref::PacketRate`, `$pref::PacketSize`): not written. Typed by hand, they belong in the server
  config: the stock `console.cs` sets `$pref::PacketRate = 10`, then runs `defaultPrefs.cs`, then the server file last
  [S, 1.004].
- **Other game types** (WAR, Football, the community's C&D, Overrun, racing, ...): each has its own library and needs
  more than options.
- **The community's server-only variables** (`$TelnetPort`, `$TelnetPassword`, `$server::NoneDedicatedPlayerLimit`).

## 12. Proposals (not built)

Each of these is a proposal, in no version of the tool, and each would need its own sources before it is built:

1. **Map script with AI.** A `Pilot` block (an id of 28 or more), vehicles made in `onMissionStart()` with `newObject`,
   `setTeam`, `setPilotId`, placed above the ground and moved into `MissionGroup`, with orders: the community order of
   these calls is known (907 Hercs of the community's scripts), but it is script logic, and every AI script needs a
   game run.
2. **A scoreboard column** of the map's own (`initScoreBoard()` copied from the game-type library with one more pair,
   and the function it names): a copy of a library function and a function of the map's own.
3. **Key maps and quick chat**, built from the stock key maps' words (`bindAction`, `bindCommand`; the checker's
   key-bind tables are in the facts).
4. **A round trip for server configs:** read the community's configs into specs, write them back, compare after
   whitespace and comments, and report how many pass.
5. **An "improved build" target** that may use the script extender's names, with its own command table.
6. **The mission (`.mis`) and its script made together**, the script's paths checked against the mission's object tree
   (`cs_lint.py --mis`).
