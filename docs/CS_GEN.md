# cs_gen.py: a script generator for Starsiege

Version 1.3. Free to use and share; not to be sold.

`cs_gen.py` writes fifteen kinds of Starsiege `.cs` script from a small JSON file (the *spec*):

- **`server_config`**: a dedicated server config (`Server_*.cs`), started with `Starsiege.exe -s <file name>`;
- **`map_script`**: the script of a multiplayer map (`<Map>.cs` beside `<Map>.mis`) for deathmatch, team deathmatch or
  capture the flag;
- the script of a map for one of the community's game modes, each run by its own community library (sections 13-20):
  **`overrun_map`** (Overrun), **`swarm_map`** (Swarm), **`overrun_convoy_map`** (Overrun Convoy),
  **`mercs_sandd_map`** (Mercenaries, Inc. Seek and Destroy), **`paintball_map`** (Paintball), **`cnh_map`** (Capture
  and Hold), **`nasherc_map`** (NASHERC racing), **`hunter_map`** (Hunter and Team Hunter);
- **`campaign_definition`**: the `campaign.cs` of a single-player campaign's folder (section 21);
- **`campaign_news`** and **`campaign_timeline`**: the news and the War Timeline of a campaign, `scanX.cs` and
  `encyclopedia.cs` (sections 22 and 23);
- **`campaign_mission`**: the script of a campaign's mission, with its briefing, its objectives and a marked place for your
  own code (section 24). It is no finished mission;
- **`campaign_folder`**: all of these campaign files at once, from one spec, with a `readme.txt` (section 25).

The last four kinds are new in version 1.3. **If you used version 1.2, you have nothing to change:** every spec of 1.2 still
works (section 26).

A game-mode map script needs its library on the server, which is not included: the script's head names the library,
its authors and the sha256 of the copy the kind was built against. Each mode was offered only where every map of it
that the corpus of community scripts holds is fixed forms plus values; section 11 lists the modes that are not, and why.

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

Sections 1-7, 11 and 13-26 are for users; 8-10 are for maintainers and for porting the generator.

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
13. `overrun_map`: Overrun
14. `swarm_map`: Swarm
15. `overrun_convoy_map`: Overrun Convoy
16. `mercs_sandd_map`: Mercenaries, Inc. Seek and Destroy
17. `paintball_map`: Paintball
18. `cnh_map`: Capture and Hold
19. `nasherc_map`: NASHERC racing
20. `hunter_map`: Hunter and Team Hunter
21. `campaign_definition`: a campaign's definition file
22. `campaign_news`: a campaign's news
23. `campaign_timeline`: a campaign's War Timeline
24. `campaign_mission`: a mission of a campaign, for you to finish
25. `campaign_folder`: a whole campaign from one spec
26. Versions

## 1. Use

```
python3 -I tools/cs_gen.py build SPEC.json OUT.cs [--facts facts.json]
python3 -I tools/cs_gen.py build SPEC.json OUTFOLDER [--facts facts.json]
python3 -I tools/cs_gen.py check tools/cs_gen_vectors [--lint cs_lint.py | --no-lint]
python3 -I tools/cs_gen.py facts OUT.json
python3 -I tools/cs_gen.py vectors DIR
```

- **`build`** checks the spec and writes the script only when nothing is refused (exit code 0; 1 when refused). It
  prints each warning (`warning: ...`) and each refusal (`REFUSED: ...`).
  - The facts come from `--facts FILE`, else from the `facts.json` of the test vectors (`cs_gen_vectors/` beside
    `cs_gen.py`), else from a `facts.json` beside `cs_gen.py`. With none of them it stops and says so.
  - Save a script under the name its head gives (`Save it as DM_My_Map.cs ...` for `"mission_name": "DM_My_Map"`;
    `campaign.cs`, `scanX.cs`, `encyclopedia.cs` and `<mission name>.cs` for a campaign): the game finds it by that name,
    and `build` warns when `OUT.cs` has another.
  - A `campaign_folder` spec makes several files. Give a folder in the place of `OUT.cs`: the files go into
    `OUTFOLDER/campaign/<Folder>/`. **A file that is there already and is different is never replaced:** it may hold your own
    code. `build` then names it and writes nothing at all.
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
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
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

**The bytes.** Plain ASCII only (every value the spec gives must be printable ASCII, so nothing else can get in; the
texts of a campaign may have line breaks, written `\n`; a timeline has the tabs of the stock file, and a mission has three tabs
before each further piece of a long text). Line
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

**A game-mode map script** (sections 13-20) holds the forms the maps of that mode share, in their order, with the
spec's values: its head names the library it needs and quotes the library author's own lines on what a map must hold
(a quoted form, not a checklist of this tool's: what the mode needs of the `.mis` is the library author's word, and
the mission is not made here). **A campaign definition** (section 21) holds the three forms of every campaign's
`campaign.cs`.

**A campaign's news or War Timeline** (sections 22 and 23) holds one block for each item of the spec, and one last line
that makes the file the game reads.

**A campaign mission** (section 24) holds the briefing, the objectives, the drop points, the functions that are the same in
every mission, and a marked place for your own code. It does nothing by itself: the enemies, their orders and the moment of
victory are yours to write.

**A campaign folder** (section 25) is those four kinds of file, made from one spec and joined: each mission names the next one,
and `campaign.cs` names the first. A `readme.txt` says what is left to do by hand.

## 3. The spec: common keys

A spec is one JSON object. A key the kind does not know is refused (keys are case-sensitive: `hostName` is not
`hostname`).

| key | value | default | notes |
|---|---|---|---|
| `kind` | the name of one of the fifteen kinds, as listed at the top of this page | required | |
| `author` | text | required | your name or handle, written into the head; printable ASCII, one line, not empty |
| `exe` | `"1000"` or `"1004"` | `"1004"` | the game build the script is for (a string). With `"1000"` (retail 1.000) a spec is refused what 1.000 does not have (`team_damage`) |
| `line_end` | `"lf"` or `"crlf"` | `"lf"` | |

Values that are a fixed choice (`kind`, `exe`, `line_end`, `game_type`, `items_form`, team colours, track and sound
names) must be written exactly as listed: `"DM"` for `"dm"` is refused with the right spelling in the message.

Numbers must be whole numbers (`16`; `16.0` is read as 16). Text that is written inside `"..."` in the script
(host name, password, map names) may not hold `"` or `\`. The texts of a campaign's news, timeline and missions may: the
tool writes them as the script needs them (section 22).

## 4. The spec: `server_config`

Defaults are those of the stock `Server_DM_ALL.cs`.

| key | value | default | source and notes |
|---|---|---|---|
| `hostname` | text, 1 to 21 characters | required | the server's name in the server list. Stock configs: "Must be less then 22 characters" |
| `password` | text | `""` | "Leave blank for none" (stock) |
| `max_players` | 1-999999 | 16 | more than 16 is written, with a warning: stock "16 is highest recommended" (`Server_WAR.cs`: "12 is highest recommended for this game"). Dynamix's press kit: "Player limit is determined by available bandwidth, with no hard coded limit in the game"; community configs set 17, 20 and 64. No script or document gives an upper limit, so none is set beyond the tool's whole-number limit |
| `frag_limit` | 0-999999 | 0 | kills by one player that end the mission; 0 = no limit (stock: "If zero, kills are never reset") |
| `time_limit` | 0-1440 | 20 | minutes for each map, counted from the first drop-in, not from the load. **0 is not "no limit": the map then lasts 1440 minutes, a whole day**, the longest the game allows. See below |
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

**The time limit.** `"time_limit": 30` ends each map 30 minutes after the first drop-in. With 0 or a blank limit the
game uses 1440 minutes [E, 1.004; not run]. Other texts say it in other words. The Pilot Guide: "Leave blank to indicate
no time limit", but no multiplayer game lasts longer than 1440 minutes. The game's own message: "a positive number less
then or equal to 1440 ... or leave it blank". Stock `Server_WAR.cs` writes 0, under the comment "Must be a positive
integer" [S].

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
| `music` | list of track names, one or more | not written | `onMissionLoad()` with `cdAudioCycle(...)`. The 12 names the stock 1.004 `cdAudioTracks.cs` registers, in track order: `Yougot`, `Newtech`, `CloudBurst`, `SS4`, `Purge`, `Mechsoul`, `SS3`, `Watching`, `Terror`, `Gnash`, `Cyberntx`, `SS1` (tracks 2 to 10 and 12 to 14; a commented-out list of 16 above them registers nothing). The stock multiplayer maps name 3 or 4, Dynamix's scripts of other kinds 1 to 4, community maps 1 to 7 (`cdAudioCycle("Gnash");`; `TDM_Buzzbum.cs` names five); no script or document gives a maximum. A name is taken in any case and written as given: stock maps write `"Cloudburst"` and `ss4` [S]. A name of plain text that the stock file does not register is written with a warning, in every kind: it plays only on a server whose `cdAudioTracks.cs` registers it (the community release `nightfall_v1.1`'s registers `"SS2"`, which `OV_Anvil.cs` names, `"SS5"`, `"Impact"`, `"Teaser"` and `"March"`) |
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
`zen_wait_time` is read by the library's team-coloured zen pads. Neither time reaches the rules text: the library writes
it at its `exec`, before `onMissionStart()`, so it shows the library's 40 and 70, as on the four stock maps [S, read from
the order; not run]. Each 0-999999. The pads act only on triggers of those script classes in the mission. `ctf` maps
are refused `pads`: no stock CTF map sets them.

## 6. Refusals and warnings

A refused spec writes nothing. All refusals are listed at once, each as `key: message`, in the order the checks run.

| refusal | why |
|---|---|
| the spec is not an object; `kind` missing or not one of the fifteen | |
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
| an empty `music` list; a track name that is not plain text, is empty or spaces only, or holds `"` or `\`; an unknown sound | |
| `mission_log` true without `music` | it would change nothing |

Warnings do not stop the build: `max_players` above 16; a stage that is not a stock map (with `custom_maps_ok`); a
stock team map in the mission list whose fixed colours `teams` names fewer than two of; on retail 1.000,
`"items_form": "set_allowed_items"` (its `loadMission()` never calls `setAllowedItems()`), and `"all": false` or
`"all": "default"` for vehicles; in a map script a team named in both `teams` and `disable_teams`; and in every kind with music, a track name the stock
1.004 `cdAudioTracks.cs` does not register (section 5, `music`).

A message never repeats a number the spec gave (it names the place: `vehicles.on: item 2 ...`), and repeats text only
after it has passed the plain-text test, so a port prints the same bytes.

## 7. Every form it writes, with its source

For `server_config` and `map_script`; each other kind has its own table in its section (13-25).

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
| `libraries` | per community library a kind needs (its file name as the maps `exec` it): `sha256` of the copy the kind was built against, `seen` (an archive or pack it was found in), `version`, `authors` and `date` as the file's own text gives them (`null` where the text names none: the script's head leaves it out and says so), and `functions` (`[name, number of parameters]` of every function it defines, which `check` gives `cs_lint.py`) | the library files of the scripts corpus, each found by its sha256; the functions by `cs_lint.py --list-functions` |
| `stock_scripts` | the name of every script a campaign's mission could be mixed up with, lower case, without `.cs`; for the kinds that name a mission file | the 1.004 `scripts.vol`, main folder, `multiplayer`, `scripts` and the two campaign folders |
| `community_missions` | the missions of Post-Prometheus, Haunts and Traces: name to a list of campaigns; for the same kinds | the campaigns' folders in the scripts corpus |
| `squad_pilots` | the ids of the pilots a squad can have, for each of the two stock pilot files; for the pilots a mission gives as a reward | `DatPilot_hu.cs` and `DatPilot_cy.cs` of the stock 1.004 `scripts.vol` |
| `inventory_planets` | the planets whose stores each of the two stock inventory files puts something into; for the warning of `campaign_folder` | `hu_planet_init.cs` and `cy_planet_init.cs` of the stock 1.004 `scripts.vol` |
| `terms` | "Free to use and share; not to be sold." | |

`facts_format` is 2 since version 1.2 (which added `libraries`). `commands` and `cs_lint` are not used by the kinds; they are there so that a page built on the facts and
the checker read the same truth. The regular expressions among them (`cs_lint.bind_device_regex`,
`cs_lint.bind_object_regex`) are in Python's syntax as the checker has them: `(?i)` at the start means "ignore case",
which JavaScript writes as the `i` flag. When a source table changes, `facts.json` changes, and `check` fails until the vectors
are written again and the difference reviewed.

## 9. The test vectors and the check

`cs_gen.py vectors DIR` writes, for every vector: its spec (`NAME.json`), and either the script it gives (`NAME.cs`)
or its refusal (`NAME.refused.txt`: one message per line, in order, LF, UTF-8), plus `NAME.warnings.txt` when it warns;
for a `campaign_folder` spec, in the place of `NAME.cs`, the list of its files (`NAME.files.txt`: one path per line, in order)
and each file below a folder of the vector's name (`NAME/campaign/<Folder>/campaign.cs`);
and `facts.json`, a `README.md` that says what the folder holds, and `vectors.csv` (`file, sha256, note` for every
other file). There are 252 vectors, 95 that build and 157
refused (version 1.2 had 167): for `server_config` 7 and 14, for `map_script` 12 and 15 (`s01`-`s07`, `m01`-`m12`, `r01`-`r32`, three of the
refusals for no kind or a spec that is not an object), and for the game-mode kinds, named `<prefix>NN_...` and
`<prefix>rNN_...`: `ov` Overrun 7 and 6, `sw` Swarm 6 and 10, `oc` Overrun Convoy 4 and 6, `mi` Mercenaries, Inc. 4
and 8, `pb` Paintball 6 and 13, `ch` Capture and Hold 3 and 4, `na` NASHERC 4 and 13, `hu` Hunter 4 and 7, `cp` campaign
definition 6 and 6, `cn` campaign news 8 and 14, `ct` campaign timeline 6 and 13, `cm` campaign mission 10 and 13, `cf`
campaign folder 8 and 12. A game-mode script is linted with its library's functions known (from `facts.json`'s
`libraries`, given to `cs_lint.py` as `--lib`). Every key is used by a vector that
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
folder. It skips, saying so, the lint tests without `cs_lint.py`, and without the tables the rewrite of the vectors and the tests
that read the stock scripts and the libraries. It also builds the example specs of this manual and compares what the manual
quotes of their output.

## 10. Porting `build()` to JavaScript, and the gate

The Python form is the oracle for a port to plain JavaScript, for a web page that makes scripts in the visitor's
browser. Part 1 of `cs_gen.py` (from `KINDS` to `build()`, the game-mode kinds' sections included) is written to port line for line: plain objects, arrays,
strings and numbers, explicit loops, no regular expressions, no locale, no number formatting beyond whole numbers. The
page loads `facts.json` as it is and calls `build(spec, facts)` (and `check(spec, facts)` for the messages).

What a port must get right:

- **The kinds.** `check()` and `build()` find a kind's keys, check and build in three tables, `KIND_KEYS`,
  `KIND_CHECK` and `KIND_BUILD` (plain objects holding the functions); each game-mode kind's section adds itself
  with `KINDS.append(...)` (JavaScript: `push`) and three table entries, so the order of `KINDS` (which a refusal
  names) is the order of the sections. `KIND_LIBRARIES` serves the check only.
- **A library's head.** `library_head()` reads `facts.libraries[name]`; its `version`, `authors` and `date` may be
  `null` (`=== null`), and the line leaves each such part out.

- **Types.** JSON object: `v !== null && typeof v === 'object' && !Array.isArray(v)`; array: `Array.isArray(v)`;
  `true`/`false`: `typeof v === 'boolean'` (test it before numbers: Python's `bool` is also an `int`); whole number:
  `typeof v === 'number' && Number.isInteger(v)`; text: `typeof v === 'string'`.
- **Numbers** are written with `String(v)`; the ranges keep them whole and at most 99,999,999 (the dates
  of the campaign kinds; every other number stays below 1,000,000). A refusal never repeats a
  number the spec gave (`r24` holds `1e21`, which JavaScript prints `1e+21`, and `9007199254740993`, which it reads as
  `9007199254740992`), so no number formatting can differ.
- **`null` is not `false`.** A refused value comes back as `None` in Python, `null` in JavaScript, and later checks
  compare it only with `is True` / `is False` / `is None`: write `=== true`, `=== false`, `=== null`, never `!v` or
  `if (v)`. An objective's refused `primary` (`cmr09`) counts as primary, so no second message is given. With `"team_play": "yes"` (`r23`) team play is neither on nor off: `teams` is checked as given and a
  stock team map in the list is not refused, so the only refusal is `team_play: must be true or false`.
- **JSON.** The page parses a spec with `JSON.parse`, which refuses `NaN` and `Infinity` (so does `cs_gen.py build`);
  a file read as text through the browser's UTF-8 decoder loses its byte order mark (so does `build`).
- **`key in spec`** is `Object.prototype.hasOwnProperty.call(spec, key)`; the unknown-key check walks
  `Object.keys(spec).sort()` (the same order as Python's for ASCII keys).
- **Several files: `build_files(spec, facts)`.** `build()` gives one text. `campaign_folder` makes several files, so it has
  `build_files()` in the place of `build()`:
  - It returns a list of `[path, text]`, in order. Each path is relative to the game's folder, with `/`:
    `campaign/<Folder>/campaign.cs`.
  - It cuts the spec into the specs of the four other campaign kinds, adds what it works out itself (the next mission, the
    paths of the two `.ddb` files), and calls `build()` for each. The last file, `readme.txt`, is text of its own.
  - It writes nothing. To save the files, or to pack them into a `.zip`, is the page's work.
  - `build()` refuses this kind, and `build_files()` refuses every other. In `KIND_BUILD` this kind's entry is `None` (`null`).
  - The kind's check runs the check of each part with a `Checker` of its own. `folder_take()` then puts the place in front of
    each message, and `folder_without()` leaves one message out.
- **`s.find(x)`** is `s.indexOf(x)`, and `s[a:b]` is `s.slice(a, b)`; the tool gives neither a negative number.
- **Long texts** (`campaign_field()`, sections 22 to 24) are cut first and escaped afterwards, piece by piece. Cut the
  spec's text, not the escaped one: a piece is 90 characters of the former.
- **Text** is checked as printable ASCII (char codes 32-126) before its length is taken, so `length` counts the same in
  both. The texts of the campaign kinds may also hold line breaks (char code 10). `lower_ascii()` lowers A-Z only.
- **Joining:** lines are joined with `"\n"` or `"\r\n"` and one more line end is added at the end.
- **Errors:** `build()` throws with the messages; `check()` returns `{errors, warnings}` in the order the Python form
  gives them.

**The gate.** The port passes when, for every row of `vectors.csv`:

1. each `NAME.json` spec, given with `facts.json` to the port's `build()`, gives bytes whose SHA-256
   (`crypto.subtle.digest('SHA-256', ...)` of the ASCII bytes) equals the row of `NAME.cs`. When the vector has a
   `NAME.files.txt`, `build_files()` gives those paths in that order, and each text equals the row of `NAME/<path>`;
2. each spec whose vector is `NAME.refused.txt` is refused, and the port's `check()` errors, joined with `"\n"` and
   one more `"\n"`, equal that file byte for byte (and `NAME.warnings.txt` likewise for the warnings);
3. `facts.json` is the file the port loaded (its SHA-256 equals its row).

Run the vectors in a headless browser the way the page will run them, compare every row, and report the count that
pass; all 252 specs must.

**Running the gate from the release.** The gate needs the released files only: the vectors folder
(`tools/cs_gen_vectors/`: the specs, outputs, refusals, warnings, `facts.json`, `vectors.csv`, and the folder's
`README.md`, which the gate checks by its sha256 only) for the port, and
`cs_gen.py`, `test_cs_gen.py` and `cs_lint.py` in the `tools/` folder above it for the Python side:

```
python3 -I tools/cs_gen.py check tools/cs_gen_vectors
python3 -I tools/test_cs_gen.py
```

`check` then says `facts.json checked by its sha256 in vectors.csv (the tables it is made from are not here)` and ends
with `OK`; the tests end with `OK (skipped=11)` (the rewrite of the vectors and ten tests that read the stock scripts and the
libraries). Neither needs the stock scripts. Each takes about a minute. When `cs_gen.py` changes, the vectors are written again (`vectors`, where the tables are) and checked,
and the port is gated again on the new vectors. The Python checker `cs_lint.py` stays the offline check of what the
port makes; it is not ported.

## 11. Not offered, and why

- **The location file** (`exec(serverLocation);`): see the end of section 7.
- **An empty last stage** (`$MissionCycling::Stage6 = "";`, the end of the list in Dynamix's beta server files and some
  community configs): stock 1.004's configs leave it out, and what the engine does with an empty stage has not been
  run.
- **The other allow keywords** (`all_hercs`, `all_tanks`, `all_human`, `all_cybrid`, `all_common`, `all_alien`,
  `all_ammo`, `all_energy`, `all_locking`): a handful of community maps use them, no stock or community config.
- **`$server::AllowDeathmatch`, `$server::AllowTeamPlay`, `$server::disableTeam...` in a server config**: a dedicated
  server never reads them [E, retail 1.000 and 1.004]; the lines in the community's `Server_ODM_ALL.cs` (odm.zip) and
  `Server_HercRace.cs` (hercrace.zip) do nothing there. The tool writes them in map scripts only.
- **Packet settings** (`$pref::PacketRate`, `$pref::PacketSize`): not written. Typed by hand, they belong in the server
  config: the stock `console.cs` sets `$pref::PacketRate = 10`, then runs `defaultPrefs.cs`, then the server file last
  [S, 1.004].
- **Other game types**, read in the corpus of community and Dynamix scripts for version 1.2, each with the reason:
  - **WAR, Football:** each has its own library and needs more than options (not surveyed for 1.2).
  - **The community's C&D (Command & Destroy):** no library; all 28 scripts load only `multiplayerStdLib.cs` and
    `DMstdLib.cs` and hold the whole mode themselves ([`mods/COMMAND_AND_DESTROY.md`](mods/COMMAND_AND_DESTROY.md)).
  - **A finished campaign mission:** every stock mission (35) and every community campaign's mission read is its own
    code: its `onSPClientInit()`, its triggers and the code that decides the win or the loss, 317 to 1,385 lines, with
    paths into its own `.mis`. What they do share, the briefing, the objectives and a few functions, is `campaign_mission`
    (section 24).
  - **King of the Hill:** two separate libraries share the file name `KOTHstdLib.cs`. Dynamix's is known in an older and
    a newer version (the Players Council disc of December 1998, the beta disc of January 1999); RedPhoenix's 1.6 (the
    community's `KOTH_02`) is a script of its own. Each has one map at most, and Dynamix's own `KOTH_Death_Valley` maps
    hold the game in the map itself. No shape shared by two maps ([`mods/KING_OF_THE_HILL.md`](mods/KING_OF_THE_HILL.md)).
  - **Find and Retrieve** (`FnRStdLib.cs`, Orogogus): two maps, one of which (`Lumberjack.cs`) is custom code.
  - **Multi-Team Campaign** (`multiCampaignStdlib.cs`, Dungat): the library calls functions every map must write
    (`setIndividualSettings`, `initVehicles`, `vehicleOnAddSpecial`, ...); each map holds 40 or more functions of
    mission logic.
  - **The M.I.B. modes** ION, EXP, SPYDER, EF, RPM and their CTF forms (Gen. Raven and Com. Sentinal [M.I.B.]): there
    is no mode library; each map is a stock DM or CTF map with the whole mode inlined, 330 to 1,167 lines.
  - **The maps of an offered mode that add code of their own** (a teleport, an elevator, a welcome text, a vote):
    each kind's section names them; the kind writes the shared form only.
  - **Dynamix's beta Swarm** (`SWARMstdlib.cs` of the January 1999 beta disc): another design, with code in the map.
- **For a campaign:** the `.mis` files, the two `.ddb` files, a pilot file, an inventory file, a campaign that branches. Sections
  21 to 25 each have a list with the reasons.
- **Server variables no stock config sets** (`$TelnetPort`, `$TelnetPassword`: the game's own, for reaching the console
  over telnet; `$server::NoneDedicatedPlayerLimit`: seen in community configs).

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

<!-- ==== kind overrun_map: start ==== -->
## 13. `overrun_map`: an Overrun map script

**What it is.** The script of an Overrun map (`<Map>.cs` beside `<Map>.mis`): a few human players on the purple team
hold a base against waves of AI attackers. The game mode is the community library `OVStdLib.cs`; the map script only
names the map, loads the library and sets four kinds of value. The mode itself: [`mods/OVERRUN.md`](mods/OVERRUN.md).

**What the script needs.** `OVStdLib.cs` version 3.5 (by Orogogus, [OF] Pincushion and SDS Dolf Kooz, Mar 17, 2000) in
the server's `multiplayer` folder (the maps' own head: "It requires multiplayer/OVStdLib.cs"). It is **not included**
with the generated file; it ships in the Overrun map packs (`overrun_map.zip`, `overrun35.zip`, `OVStdLib35.zip`,
...). The script's head names the version, the authors and the sha256 of the copy it was made for
(`bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4`). 3.5 is the version every Overrun map ships
with; 3.2, 3.3 and 3.4 ship alone and take the same map lines, and a later 3.51 ships with no map. The library does
everything else: teams and the `$server::` team lines (at its top level, so the map writes no
`setDefaultMissionOptions()`), the rules text, the scoreboard and every callback. A dedicated server runs the maps
with the library's own server config, `Server_OV.cs` (team play on, only Purple allowed).

The `.mis` must hold the objects the library asks for. The head of the script quotes the library's own list (its lines
10-30, word for word, under `// OVStdLib.cs says:`): the nav point `MissionGroup/purpleBase/NavPurple`, at least three
targets of script class `target`, one of them named `radar`, the trigger `MissionGroup/Triggers/Starter` on the Zen pad
`MissionGroup/StarterPad`, and optionally the direction posts `MissionGroup/DirPosts/nSpawn` (and `s`, `e`, `w`).

**The shape.** Of the 19 Overrun map scripts known (17 names), 14 have one shape, line for line; the generator
writes it: Orogogus and [OF] Pincushion's `OV_Venus.cs` (and `OV_01011101.cs`, `OV_Anvil.cs`, `OV_EaglesNest.cs`,
`OV_FortApache.cs`, `OV_Oasis.cs`, `OV_TitanDusk.cs`; `OV_SnowValley.cs` of {RR}_Gen. Spawne32 and [OF] Pincushion), and Killin is fun's
`OV_Becks_Last_Stand.cs`, `OV_Circular_Logic.cs`, `OV_Escape_From_Titan.cs`, `OV_Final_Battle.cs`,
`OV_Rebel_Hideaway.cs`. The maps indent with a tab; the generator writes three spaces.

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | text, not empty, not spaces only | required | `$missionName`, the map's title: the library's `setRules()` shows it on the rules screen, and its log writes it. Any plain text (printable ASCII, no `"` or `\`); every Overrun map writes its file name (`"OV_Venus"`), and `OV_Final_Battle.cs` carries another map's. It is written **before** `exec("OVStdLib.cs")`: the library runs `setRules()` while it loads, which reads it (`OVStdLib.cs` lines 267 and 277) |
| `attacker_tech` | 1, 2 or 3 | 1 | `$OVattackerTech`, the attackers' side: the maps' comment, "1 = Cybrid, 2 = Human, 3 = mixed". 15 of the 19 maps write 1, four write 2, none 3 (the library and the comment allow it). Any other value makes `OVMissionLoad()` print "invalid tech" and count no attacker type, so it is refused. A server's `$OVforceAttackerTech` (in `Server_OV.cs`; 0 = "map defaults") overrides it |
| `drop_zones` | a list of eight whole numbers, 0-99999 | eight 1s | `$OVdz[0]` to `$OVdz[7]`, the relative frequency of drops from N, NE, E, SE, S, SW, W, NW (the maps' comment: "Set an entry to 0 to disable drops from that direction. Non-zero integer values indicate relative frequency"). 16 of the 19 maps write eight 1s; `OV_EaglesNest.cs` 0,0,1,3,6,3,1,0, `OV_TitanDusk.cs` 2,2,2,2,1,0,1,2, `OV_Becks_Last_Stand.cs` 0,3,0,0,0,3,0,0. Always all eight: the library never resets them, so an entry a map leaves out keeps the last map's value. With direction posts in the `.mis`, a player who scans one before the game starts (the library deletes them when the countdown ends) sets that direction's entry to 0, or back to 1, and the diagonals beside it to 0 or 1 by their other neighbour, so the map's weights then no longer hold (`eSpawn::structure::onScan` and the other three). The library adds the eight up; 99999 keeps the sum below 1,000,000 (see section 6) |
| `music` | list of track names, one or more | not written | `cdAudioCycle(...)` first in `onMissionLoad()`. Every Overrun map of the shape names three. The names and their check are those of `map_script` (section 5): the 12 the stock 1.004 `cdAudioTracks.cs` registers, in any case, written as given (`"NewTech"`, `"YouGot"`) |
| `planet_sound` | as `map_script` | not written | `venusSounds();` etc. first in `onMissionStart()`, as the maps write it (titan 5 maps, pluto 3, venus 3, ice 2, temperate, mercury, desert, mars one each) |
| `weather_sound` | as `map_script` | not written | `windSounds();` (`OV_Rebel_Hideaway.cs` writes it alone); with a planet sound it comes first, as stock `CTF_Winter_Wasteland.cs` |

`exe` and `line_end` are the common keys (section 3); the script is the same for both builds.

**Example.** The spec

```json
{"kind": "overrun_map", "author": "me", "mission_name": "OV_Hideout", "weather_sound": "wind",
 "music": ["Purge", "NewTech", "YouGot"], "drop_zones": [0, 3, 0, 0, 0, 3, 0, 0]}
```

gives the four head lines, the library lines and the quoted requirements, then:

```
//------------------------------------------------------------------------------

$missionName = "OV_Hideout";

exec("multiplayerStdLib.cs");
exec("OVStdLib.cs");

function onMissionStart()
{
   windSounds();
   OVMissionStart();
}

function onMissionLoad()
{
   cdAudioCycle("Purge", "NewTech", "YouGot");

   // AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.
   $OVattackerTech = 1;

   // Drop zones. Set an entry to 0 to disable drops from that direction.
   // Non-zero integer values indicate relative frequency.
   // Eg. setting $OVdz[0]=3 $OVdz[4]=1 and all the rest to 0 will cause
   // 3 out of 4 drops to be north of the base.
   // 0=N, 1=NE, 2=E, 3=SE, 4=S, 5=SW, 6=W, 7=NW
   $OVdz[0]=0; $OVdz[1]=3; $OVdz[2]=0; $OVdz[3]=0;
   $OVdz[4]=0; $OVdz[5]=3; $OVdz[6]=0; $OVdz[7]=0;

   OVMissionLoad();
}
```

**Refusals.** `mission_name` missing, empty or spaces only, not plain text or holding `"` or `\`; `attacker_tech` other than 1, 2
or 3; `drop_zones` not a list of eight, or an entry that is not a whole number from 0 to 99999; an empty `music` list
or a track name that is not plain text; an unknown sound or one in the wrong case; a key
of another kind (`game_type`, `teams`, ...). The tracks are checked as `map_script` checks them, one rule for every
kind: `OV_Anvil.cs` names `"SS2"`, which stock 1.004's file has only in its commented-out list
(`// registerCdAudioTrack(10, "SS2");`). Another `cdAudioTracks.cs`, the one in the `scripts.vol` of the community
release `nightfall_v1.1`, registers 18 tracks, `"SS2"` among them (`registerCdAudioTrack(15, "SS2");`, with
`"Impact"`, `"Teaser"`, `"March"` and `"SS5"`); a server with that file plays it. So such a name is written, with a
warning (vector `ov07_ss2`); what `cdAudioCycle` does on a server whose file does not register it no script and no run
shows.

**Warning.** All eight `drop_zones` 0: the library's `OVdzSum()` then turns every direction back on ("No drop zones?
Reactivating all drop zones.").

**Forms and their sources.**

| form | source |
|---|---|
| `// Needs OVStdLib.cs 3.5 (...)` and the sha256 | this tool's lines, from the library's own head (`$OVversion = "3.5";`, `// Authors:`, `// Last updated:`) |
| `// This is an Overrun mission.  It requires multiplayer/OVStdLib.cs.` | the head of `OV_Venus.cs` and the other maps of Orogogus and [OF] Pincushion |
| `// Save it in the multiplayer folder beside its .mis, under the same name.` | this tool's line, like `map_script`'s "Save it as ... beside ...": the game finds a map's script by the `.mis` name, not by `mission_name` |
| `// OVStdLib.cs says:` and the 21 lines under it | `OVStdLib.cs` 3.5, lines 10-30, word for word |
| the dashed line | `OV_Venus.cs` |
| `$missionName = "...";` before `exec("multiplayerStdLib.cs");` `exec("OVStdLib.cs");` | every Overrun map |
| `function onMissionStart() { <sound>Sounds(); OVMissionStart(); }` | `OV_Venus.cs` (`venusSounds();`); `OV_Rebel_Hideaway.cs` (`windSounds();`); weather before planet: stock `CTF_Winter_Wasteland.cs` |
| `function onMissionLoad() { cdAudioCycle(...); ... OVMissionLoad(); }` | `OV_Venus.cs`; without music, `OV_DullWR.cs` |
| `// AI Attackers: ...` and `$OVattackerTech = N;` | `OV_Venus.cs` and the 18 other maps |
| the five drop-zone comment lines and `$OVdz[0]=1; $OVdz[1]=1; ...` in two rows of four | `OV_Venus.cs` and the 18 other maps |

**Not offered.**

- **The five maps that add code of their own**: `OV_Cauldron.cs` (a teleport trigger), `OV_DullWR.cs` (an elevator
  trigger), `OV_Permafrost.cs` (beams stopped by a `target::structure::onAttacked`), `OV_City_on_the_Edge.cs` (four
  placed guards with `Pilot` blocks and orders), and one copy of `OV_Venus.cs` that replaces the library's
  `player::onAdd` with greetings of its own, so players who join are not entered in the library's player list
  (`$OVplayers`, with `OVstate` and `OVscore`) and the library's `vehicle::onAdd()` destroys their vehicle after 3 s. Each is custom to its map.
- **The library's other values** (`$OVmaxAttackers`, `$OVsecToStart`, `$OVmaxRange`, `$OVdropRadius`, ...): no map
  sets them. Most are set by the library at every load, so a map could change them only after the `exec`, and
  `$OVchickenRange` is worked out from `$OVmaxRange` and `$OVdropRadius` at that moment. `$OVmaxAttackers` and
  `$OVforceAttackerTech` belong to the server config (`Server_OV.cs`).
- **`mission_log`**: no Overrun map keeps `logStandardMissionStart();`.
- **Other versions of the library** in the head: 3.5 is the one the maps ship with.
- **The mission (`.mis`)**: not made here; the head quotes what the library needs in it.
<!-- ==== kind overrun_map: end ==== -->

<!-- ==== kind swarm_map: start ==== -->
## 14. `swarm_map`: Swarm

**The mode.** Swarm is a game of tag for Hercs: every player hunts the one who is "IT" (shown purple), and IT scores
more for its own kills; the first to `$winScore` points wins. The kind writes the map script of a community Swarm map,
in the one shape of the seven maps by NTDF-Vyper[Squad Leader] in `swarm scripts and maps.zip`: 23-27 lines, values
only, no function. The mode itself, and what its `.mis` must hold: [`mods/SWARM.md`](mods/SWARM.md).

**What the script needs.** One of the two community libraries of that zip, on the server, where the maps' own files go
(the zip ships it beside them). It is **not included** with the generated file; the script's head names it and the
sha256 of the copy the kind was built against:

| `library` | sha256 | used by | what it adds |
|---|---|---|---|
| `swarmStdLib.cs` (the default) | `7a3b2990e1661eeae65ee428a66188858f62e8ba64035f27e97c7494a456bc8b` | six maps (`SWARM arena.cs`, `SWARM Frozen Spires.cs`, `SWARM Kick the Can.cs`, `SWARM Mai Lay Dan.cs`, `SWARM Red Cauldron.cs`, `SWARM Titan Monument.cs`) | the game: IT, the kill values by player count, the scoreboard, a random drop near the centre, the boundary that destroys an IT who runs, heal and reload triggers |
| `movingSwarmStdLib.cs` | `becee525776e68b8bd23287c8f8a95e455bad42db20c6e2a19d44662d60747a0` | `SWARM Titan Run.cs` | the same file with a centre that moves along X at every drop (`movingSphere()`; its Y becomes 0), a `healammo` trigger (repair and reload in one) beside the heal and reload ones, `$dropRadius` 400. Its one map uses `healammo` alone |

Neither file names an author, a version or a date: each opens with the banner `//==== SWARM standard library ======`,
and the head says that the file names none. The maps beside them are headed `AUTHORS: NTDF-Vyper[Squad Leader]`. The library's code is
Dynamix's: the Swarm maps on Dynamix's 1998 Players Council and ATR 2 discs (`SWARM_Mai_Lay_Dan.cs`, which opens
`// tagStdlib.cs`) hold the same functions inside the map, `setKillValues()` line for line; the community file is that
code in a library of its own, changed (`$winScore` 150, the random drop, the boundary check). Dynamix's maps have a
`boundryCheck()` too, at a fixed 2000 metres, which takes a runaway's snuffs, sacks and the IT part; the community's adds
the two settable distances and the warnings, and destroys the vehicle.

The library defines every callback a Swarm map has (`setDefaultMissionOptions()`, `onMissionStart()`,
`player::onAdd`, `vehicle::onAdd`, `vehicle::onDestroyed`, `initScoreBoard()`, the trigger handlers), so the map only
sets values, and must not define those: a map's `onMissionStart()` would replace the library's, which sets the kill
values, resets the players' scores and starts the boundary check.

**Where each line goes, and why** (from the library's code):

- `$missionName` **before** the library's `exec`: the library calls `setRules()` at its top level when it is exec'd
  ("this has to be called after the definition of setRules"), and `setRules()` builds the rules text from
  `$missionName`. Five of the seven maps write it there; two write it after the `exec`, where the rules show the
  previous map's name or none.
- `$winScore`, `$dropRadius`, `$warningDistance`, `$warningBuffer`, `$movingSphereSpeed` **after** the `exec`, at the
  top level, as all seven maps: the library sets each at its own top level, which would overwrite a value set before
  it; all are read later, while the mission runs.
- `$server::HudMapViewOffsetX/Y` at the top level: the stock `loadMission()` sets both to 0 before it execs the map
  and passes them to `setHudMapViewOffset()` after it, so a later change does nothing there.

**`exec("remotefunctions.cs")` is not written.** All seven maps exec it before the library, but no copy of
`remotefunctions.cs` is known (it is not in the zip). Neither library calls a function it does not define itself,
except `missionLog()` of the stock `missionStdLib.cs` and the engine's commands, and the maps call none, so the maps'
game does not depend on it; what the file held is unknown. Left out, nothing is exec'd that a server does not have.

### The spec

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `SWARM_` (any case) with at least one character after it | required | `$missionName`, and the file name of the `.cs` and `.mis`. `SWARM_` is the prefix of Dynamix's Swarm maps (`SWARM_Mai_Lay_Dan`); the community maps are named with spaces (`SWARM Kick the Can`), which this tool does not take. A stock map's name is refused |
| `library` | `"swarmStdLib.cs"` or `"movingSwarmStdLib.cs"` | `"swarmStdLib.cs"` | the library exec'd, as the maps write its name |
| `win_score` | 1-999999 | 150 | `$winScore`: the points that win (`playerWonGame()`: the score `>= $winScore`). 150 is the library's value and every map's |
| `drop_radius` | 1-999999 | 300 (`movingSwarmStdLib.cs`: 400) | `$dropRadius`: a player drops at a random point within this many metres of `MissionGroup\CenterPoint`; a point that fails a test is drawn again every 0.05 seconds, among them `CheckForObjects()`: any mission object with an id from 8195 to 8249 within 120 metres of the point (`getDistance(%i, $marker)/3 <= 40`). Below the library's own value, a warning: a small radius may leave no point to find. Whether `getDistance()` counts height (the point is drawn 100 metres above the terrain) is not recorded, so the smallest radius that works is not known; no map uses less than 300. Maps: 300 (four), 400 (two) |
| `warning_distance` | 1-999999 | 750 | `$warningDistance`: from this distance from the centre IT hears a warning (checked every 10 seconds; at the sixth check there it is destroyed). With `warning_buffer` it must reach past `drop_radius` (refused otherwise); not past `drop_radius` alone, a warning. Maps: 750, 550 (four), 600: always at least `drop_radius` + 150 |
| `warning_buffer` | 0-999999 | 250 | `$warningBuffer`: at `warning_distance` + this, IT is destroyed and loses its snuffs and sacks. Maps: 150, 200 (two), 250 (three) |
| `moving_sphere_speed` | 0-999999 | 100 | `movingSwarmStdLib.cs` only: `$movingSphereSpeed`, the most metres the centre moves along X at a drop (0: it does not move along X). `SWARM Titan Run.cs`: 100. **Put the `.mis`'s `CenterPoint` at Y = 0:** the library sets the centre's Y to 0 at the first drop, whatever this value is (see the end of this section) |
| `hud_map_offset_x`, `hud_map_offset_y` | -999999 to 999999, both or neither | 0 and 0, with a warning | `$server::HudMapViewOffsetX/Y`, the centre of the overhead map: the X and Y of the map's centre. Whole numbers, as the stock maps write them (`DM_Mercury_Rising.cs`: 500 and 4000); the Swarm maps write decimals (`161.497`), which are refused here: round them |

With `swarmStdLib.cs` the script writes all four values (`$winScore`, `$dropRadius`, `$warningDistance`,
`$warningBuffer`), as the six maps do; with `movingSwarmStdLib.cs` it writes `$winScore` and `$movingSphereSpeed`, as
`SWARM Titan Run.cs` does, and the other three only when the spec gives them.

`win_score`, `drop_radius`, `warning_distance`, `warning_buffer` and `moving_sphere_speed` default to the libraries' own
top-level values (`swarmStdLib.cs` lines 17 and 32-34, `movingSwarmStdLib.cs` the same lines and 49). The tool holds
them as written in those copies; its tests compare them with the files where these are at hand.

### Example

```json
{"kind": "swarm_map", "author": "Me", "mission_name": "SWARM_Kick_Can", "drop_radius": 400,
 "warning_distance": 550, "warning_buffer": 250, "hud_map_offset_x": -1203, "hud_map_offset_y": 5493}
```

gives (after the four head lines):

```
// Needs swarmStdLib.cs,
// not included with this file. The copy this script was made for has the sha256
// 7a3b2990e1661eeae65ee428a66188858f62e8ba64035f27e97c7494a456bc8b
// (swarmStdLib.cs names no version, author or date in its own text.)
//
// Swarm map script. Save it as SWARM_Kick_Can.cs beside SWARM_Kick_Can.mis.
// swarmStdLib.cs's setDefaultMissionOptions() sets TeamPlay true with Blue and Purple; a
// dedicated server does not run it: set TeamPlay TRUE and those teams in its config.
// swarmStdLib.cs says:
// Don't forget to move the overhead map.  This should be defined in
// the map script where centerX and CenterY are the values

// before the exec: the library's rules text is made from it when the library is exec'd
$missionName = "SWARM_Kick_Can";

exec("swarmStdLib.cs");

//----------------------------------
//--- Default variable settings ----
//==================================
// after the exec: the library sets each of these at its top level
$winScore = 150;
$dropRadius = 400;
$warningDistance = 550;
$warningBuffer = 250;

//============================
//--------MOVE THE MAP--------
//============================
$server::HudMapViewOffsetX = -1203;
$server::HudMapViewOffsetY = 5493;
```

### Refusals and warnings

| refusal | why |
|---|---|
| `mission_name` missing, not letters, digits and `_`, a stock map's name, not starting `SWARM_`, or nothing after it | the name is the file name; the prefix names the game type |
| `library` not one of the two (in the wrong case: the message gives the spelling) | |
| `win_score` below 1 | the game would end at the first kill |
| `drop_radius` below 1 | no drop point is ever within it: the library draws again every 0.05 seconds, for ever |
| `warning_distance` + `warning_buffer` not past `drop_radius` (the library's own `drop_radius` when none is given) | the library drops players up to `drop_radius` from the centre (`checkCenter()`) and destroys IT from `warning_distance` + `warning_buffer`, taking its snuffs and sacks (`boundryCheck()`): IT could drop where it is destroyed |
| `warning_distance` below 1 | IT would be warned, then destroyed, wherever it stands |
| `warning_buffer` below 0; any number not whole, above 999999, or a `true`/`false` or text | |
| `moving_sphere_speed` with `swarmStdLib.cs` | that library has no `$movingSphereSpeed` |
| one of `hud_map_offset_x`, `hud_map_offset_y` without the other | the maps set both |

Warnings:

- neither map offset given (0 and 0 are written): the library's own comment, "Don't forget to move the overhead map";
- `drop_radius` below the library's own value: `CheckForObjects()` draws again near any mission object, see the spec;
- `warning_distance` not past `drop_radius` (the boundary is): IT can drop where the library warns it every 10 seconds
  and destroys it after five warnings (`boundryCheck()`);
- every spec with `"library": "movingSwarmStdLib.cs"`: the library sets the Y of the centre to 0 at the first drop and
  then moves it along X only, so `MissionGroup\CenterPoint` must stand at Y = 0 in the `.mis` (the evidence is at the
  end of this section);
- `warning_distance` or `warning_buffer` given with `movingSwarmStdLib.cs`: that library tells every player who drops
  "Mission boundary is 800m from the beam, and it moves with each respawn!" (`vehicle::onAdd`), fixed text, whatever
  the two values are.

### Every form it writes, with its source

| form | source |
|---|---|
| the three lines naming the library and its sha256 | this tool's; the banner quoted from the library's line 2 |
| `// Swarm map script. Save it as ...` and the TeamPlay note | this tool's comments; `swarmStdLib.cs`'s `setDefaultMissionOptions()` (TeamPlay true, Blue and Purple); only the Create Game screen calls it [E, retail 1.000 and 1.004]; Dynamix's Swarm server config `server_SWARM.cs` sets `$server::TeamPlay = true;` |
| `// swarmStdLib.cs says:` and the two lines after it | quoted from `swarmStdLib.cs` (and `movingSwarmStdLib.cs`), over its commented-out `$server::HudMapViewOffsetX/Y` lines |
| `$missionName = "...";` before `exec("swarmStdLib.cs");` | `SWARM Kick the Can.cs` (and four more maps) |
| `exec("movingSwarmStdLib.cs");` | `SWARM Titan Run.cs` |
| the `Default variable settings` and `MOVE THE MAP` comment blocks | all seven maps, copied there from the library's own block heads |
| `$winScore = 150; $dropRadius = 400; $warningDistance = 550; $warningBuffer = 250;` | the six `swarmStdLib.cs` maps (`SWARM Kick the Can.cs`); the maps align them with tabs, the tool with one space |
| `$winScore = 150; $movingSphereSpeed = 100;` | `SWARM Titan Run.cs` |
| `$server::HudMapViewOffsetX = ...; $server::HudMapViewOffsetY = ...;` | all seven maps; whole numbers as the stock maps (`DM_Mercury_Rising.cs`) |
| the two `// before the exec` / `// after the exec` lines | this tool's comments |

### Not offered, and why

- **`exec("remotefunctions.cs");`**: see above.
- **Functions of the map's own** (an `onMissionStart()`, trigger handlers): no community Swarm map has one, and an
  `onMissionStart()` would replace the library's.
- **`$sackValue`, `$snuffValue`, `$chokeValue`**: the library's `setKillValues()` sets them by the number of players at
  every join, leave and mission start; a map's value is overwritten.
- **The object names** (`$CenterPoint`, `$NewDropPoint`, `$marker`, the moving library's `$beam`, `$fx1`-`$fx4`,
  `$healammo`): no map changes them, and the boundary check reads `"MissionGroup/CenterPoint"` written out, not the
  variable.
- **Music and planet sounds**: no Swarm map or library has them.
- **Dynamix's January 1999 beta Swarm** (`SWARMstdlib.cs`, sha256 `8c322291...`, and its map
  `SWARM_A_Flaming_Tradition.cs`): another design. Its values (`$snuffPoints`, `$chokePoints`, `$sackPoints`,
  `$itDistance`, `$gameEnd`) are set before the `exec`, its map defines trigger handlers with fixed coordinates, and its
  rules text uses `IDMULT_SWARM_` tags that only the beta's string files define.
- **Dynamix's own Swarm map** (`SWARM_Mai_Lay_Dan.cs` of the Players Council and ATR 2 discs): the whole game is inside
  the map, about 600 lines of functions; not a map on a library.
- **Map names with spaces and decimal map offsets**, as the community maps write them: see the spec.

### What the map inherits from the library and cannot change

Read in the code, not run; more on each in [`mods/SWARM.md`](mods/SWARM.md), "Known problems".

In both libraries:

- The library prints `checkCenter()` and `checkSpawn()` to every player at each drop it tries (a leftover debug line).
- On a host that is not a dedicated server, each mission starts another 10-second boundary check beside the earlier ones.
- The count of boundary warnings (`$warnCount`) is not cleared when IT comes back or changes: the sixth check in the
  warning zone destroys IT, however long ago the first five were.
- After a player leaves, the kill values are those for one player too many, until the next join or mission: the leaving
  player is still counted when `player::onRemove()` sets them [R, 1.003r].
- The rules text gives a choke as -4 points with 7 or more players; `setKillValues()` sets 2.

In `movingSwarmStdLib.cs` only:

- **The centre goes to Y = 0 at the first drop, and then moves along X only.** `movingSphere()` writes `moveY` without
  its `$` in all seven `setPosition()` calls (lines 1003-1009), and such a text counts as 0. `SWARM Titan Run` has its
  centre at Y = 0, so it does not show there.
- The `healammo` pad is made ready again only when the player who used it is still IT as the wait ends
  (`resetHealAmmoTrigger()`). Otherwise it serves only vehicles that are shut down, until the mission is loaded again.
- Each player who drops is told that the boundary is 800 metres from the beam, fixed text, though the library's own
  values put it at 750 + 250.
<!-- ==== kind swarm_map: end ==== -->

<!-- ==== kind overrun_convoy_map: start ==== -->
## 15. `overrun_convoy_map`: Overrun Convoy

A map script for Overrun Convoy: the human players, all on Yellow, guard an AI convoy from a start nav point to an end
nav point, while AI attackers on Red try to destroy it. The mode itself, and what its `.mis` must hold:
[`mods/OVERRUN_CONVOY.md`](mods/OVERRUN_CONVOY.md).

**What the script needs.** The community library `ovcStdlib.cs` version 1.0.1 (its `$libVersion`; the only version
known), written by dolf (Dolf Kooz: "mods to ovstdlib by dolf"), with code taken from the Overrun library `OVStdLib.cs`
(Orogogus, [OF] Pincushion, SDS Dolf Kooz: "from pinchsions ovstdlib, shamelessly stolen"). It came in
`OverRunConvoy.zip` with seven maps and a server config, `Server_overrun_Convoy.cs`. It is **not** included with the
script: put `ovcStdlib.cs` beside the map's files, as the zip ships it with its maps. The script's head names the copy it
was made for by its sha256 (`31b694bf...`). The library has no author line and no date of its own: the head names dolf from its
credit line ("mods to ovstdlib by dolf") and says that the file names no date.

The library does the whole game: it puts every player on Yellow and the attackers on Red, makes the `Convoy` and `AI`
groups itself, starts the convoy when a player stands on the starting pad, drops attackers around it, and ends the
mission when the convoy reaches the end nav point ("You Won") or is destroyed ("You Lost"). It also sets
`$server::TeamPlay` true and the teams Yellow and Blue at its top level, so the map has no `setDefaultMissionOptions()`.
A dedicated server keeps its own config's values: set `$server::TeamPlay = TRUE;` with Yellow and Blue allowed and Red
and Purple not, as `Server_overrun_Convoy.cs` does. The `.mis` must hold the objects the library looks for; the script's
head quotes the library's own instructions for them (below).

**The form.** Each of the seven maps is a stock deathmatch map script with its `setDefaultMissionOptions()` taken out
and these added: `$numRocks` (and `$rock1`, `$rock2`, ...) before the `exec()` lines, `exec("ovcStdlib.cs");` as the
last `exec()`, `OCVonMissionStart();` in `onMissionStart()`, and `$OVattackerTech`, `$OVconvoyTech` and
`OVConMissionLoad();` in `onMissionLoad()` (the library's own words: "hook these into the corresponding function that
doesn't have the OVC ion front of it"). Five of the seven are only that.

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | text, not empty or only spaces, no `"` or `\` | required | `$missionName`, before the `exec()` lines. `OVConMissionLoad()` writes it at the start of the rules text. The maps write a title, not their file name (`"Cybrid Setback"`, `"OV_Convoy"`, `"DM_Avalanche"`), so any text is taken; the file name is yours to choose |
| `music` | list of track names, one or more | required | `cdAudioCycle(...)` in `onMissionLoad()`, as in every one of the seven maps. The 12 names of the stock `cdAudioTracks.cs`, in any case (as `map_script`'s `music`) |
| `planet_sound` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus` | not written | `iceSounds();` etc. in `onMissionStart()` before `OCVonMissionStart();` (six of the seven maps; `ovconvoy.cs` has none). The functions of the stock `missionStdLib.cs` |
| `attacker_tech` | 1, 2 or 3 | 1 | `$OVattackerTech` in `onMissionLoad()`: the attackers' side. The maps' comment, written above it: "AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed." Four maps write 1, two write 2, one writes 3 |
| `convoy_tech` | 1, 2 or 3 | 2 | `$OVconvoyTech`: the convoy's side, by the same comment. Behind its Omni Crawler lead the library makes a Utility Truck and a Starfield for 2, a Jammer and a Protector for 1, a Starfield and a Jammer for 3, then two guards of that side. Five maps write 2, two write 1 |
| `rocks` | list of shape file names (may be empty) | `[]` | `$rock1 = "...";` and on, then `$numRocks = N;` (always written, 0 without rocks: the library never sets it, and a global keeps its value from the previous mission). The library places nine rocks within 300 m east-west and north-south of the start nav point (a square, so up to about 424 m away), each a random one of the list (`makeRocks()`, `placeRocks()`: `newObject("Rock", StaticShape, $rockN)`). A name is letters, digits and `_` then `.dts`, as the stock `RegisterObjects.cs` names its shapes (`xSnowRock1.dts`, `xMarsrock1.dts`: the maps use these two sets of three). The tool cannot check that the shape is in the game |
| `ai_to_human_ratio` | whole number, 0-999999 | not written (the library's 2) | `$AItoHumanRatio`, written after the `exec()` with the library's own comment ("e.g.; a setting of 2 would give 2 AI for each human player"). The library: "library Variables - can be modified for each mission", "move to the main CS script if they need to be modified". Set before the `exec()`, the library's own line would set it back. No map of the seven sets it |
| `extra_ai` | whole number, 0-999999 | not written (the library's 3) | `$extraAI` ("extra AI, more than the ratio"), the same way. The library aims at (players x `$AItoHumanRatio`) + `$extraAI` attackers in play (`checkAICount()`, which drops the missing ones one every 5 seconds); after the first losses the number is off, see "The library's own flaws" below. The library caps neither count, and each attacker is a whole AI vehicle: keep them to what a server holds (the AI pilots skill, "how many AI a server holds"). No map of the seven sets it |

Example spec (`oc01_minimal`):

```json
{"kind": "overrun_convoy_map", "author": "cs_gen vectors", "mission_name": "Convoy Run",
 "music": ["Purge", "Terror", "Watching"]}
```

What it writes, after the four head lines:

```
// Needs ovcStdlib.cs 1.0.1 (dolf),
// not included with this file. The copy this script was made for has the sha256
// 31b694bf5bdd22e476332bf32af6d16c40dcb6973c086cddd4a4ab4a68b00c1b
// (ovcStdlib.cs names no date in its own text.)
//
// Overrun Convoy map script. Save it beside the map's .mis, under the same name.
// A dedicated server keeps its config's TeamPlay and teams: set TeamPlay TRUE with Yellow and Blue there.
// ovcStdlib.cs says:
// create the drop group DropPointGroup2 near the pad and start nav
// (This tool: the players are yellow, whose group is DropPointGroup1. Use that name, not DropPointGroup2.)
// create a zen pad and trigger, name them:
// trigger ->  $OVCtriggerText = "MissionGroup/Starter";
// zenpad ->   $OVCzenPadText  = "MissionGroup/StarterPad";
// Create a nav point for the start and the end
//  start nav point -> $StartNavText = "MissionGroup/startNavPoint";
//  end nav Point   -> $endNav = "MissionGroup/endNavPoint";
// Create the 4 paths the convoy would take
//   $transportPath1  = "MissionGroup/TankPath1" ;
//   $transportPath2  = "MissionGroup/TankPath2" ;
//   $transportPath3  = "MissionGroup/TankPath3" ;
//   $transportPath4  = "MissionGroup/TankPath4" ;

$missionName = "Convoy Run";

$numRocks = 0;

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("ovcStdlib.cs");

function onMissionStart()
{
   OCVonMissionStart();
}

function onMissionLoad()
{
   cdAudioCycle("Purge", "Terror", "Watching");

// AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.
   $OVattackerTech = 1;
   $OVconvoyTech = 2;

   OVConMissionLoad();
}
```

The lines under "ovcStdlib.cs says:" are the library's own instructions, quoted as it writes them, except the second,
in parentheses, which is this tool's. The library makes
the `Convoy` and `AI` groups itself (`OVConMissionLoad()` deletes and makes them again), so the `.mis` needs neither.

**Name the drop point group `DropPointGroup1`, not `DropPointGroup2` as the quoted line says.** Group 2 is the blue
team's, and the players of this mode are yellow. The library's code reads no drop group by name: "DropPointGroup2"
stands only in that comment. In the script's head, a line of this tool's under the quoted one gives the right name. A
map without group 1 works as long as all its drop points lie near the pad, since the game then uses any of them [E,
1.004]; `OVC_Avalanche` and `ovc_City_on_the_Edge` are made so, with group 2 only.

**Refusals** (besides those of section 6 for the common keys and a key of another kind):

| refusal | why |
|---|---|
| `mission_name` missing, empty or only spaces, not text, or holding `"` or `\` | it is written inside `"..."` and opens the rules text |
| `music` missing, not a list, empty, or a track name that is not plain text (a name the stock `cdAudioTracks.cs` does not register is warned, section 5) | every map of the seven sets its music |
| `attacker_tech` or `convoy_tech` not a whole number from 1 to 3 | the maps' comment; the library makes the convoy's middle vehicles only for 1, 2 or 3 (`dropConvoy()`), and its pick of an attacker for another value gives up after eleven tries and takes any vehicle (`getRandomAI()`) |
| `ai_to_human_ratio` or `extra_ai` not a whole number from 0 to 999999 | |
| `ai_to_human_ratio` and `extra_ai` both 0 | `checkAICount()` would never drop an attacker |
| `rocks` not a list; a name that is not letters, digits and `_` then `.dts` | each is a shape for `newObject("Rock", StaticShape, ...)` |
| `planet_sound` not one of the list (in its case) | |

Its only warning is `map_script`'s for a track the stock `cdAudioTracks.cs` does not register (section 5).

**Every form it writes, with its source:**

| form | source |
|---|---|
| the library lines of the head | this tool's own lines (from the facts: the library's version, credit line and sha256) |
| the lines under "ovcStdlib.cs says:" | `ovcStdlib.cs`'s "Instructions", lines 18-36, the empty comment lines left out |
| `// (This tool: the players are yellow, ...)` under the first of them | this tool's: yellow drops at `DropPointGroup1`, blue at `DropPointGroup2` [E, 1.004]. The library puts every player on yellow |
| the comment on the server's teams | `ovcStdlib.cs` (`$server::TeamPlay = true;`, `AllowTeamYellow`, `AllowTeamBlue` at its top level) and `Server_overrun_Convoy.cs` (`$server::TeamPlay = TRUE;` with Yellow and Blue) |
| `$missionName = "...";` | every map of the seven |
| `$rock1 = "xSnowRock1.dts";` ... `$numRocks = 3;` before the `exec()` lines | `OVC_Avalanche.cs`, `OVC_siberia.cs`, `ovc_City_on_the_Edge.cs`; `$numRocks = 0;` in `OVC_Fog.cs`, `OVC_Cybrid_Setback.cs`, `ovconvoy.cs` |
| `exec("multiplayerStdLib.cs"); exec("DMstdLib.cs"); exec("ovcStdlib.cs");` | six of the seven maps (`ovconvoy.cs` leaves out `DMstdLib.cs`, which adds only its rules and score functions here) |
| `// e.g.; a setting of 2 ...` `$AItoHumanRatio = N;` and `// extra AI, more than the ratio` `$extraAI = N;` after the `exec()` | `ovcStdlib.cs` lines 53-54 and 93-94, moved into the map as its lines 60-61 say |
| `function onMissionStart() { iceSounds(); OCVonMissionStart(); }` | `OVC_Avalanche.cs`, `OVC_siberia.cs` (and the others with their planet); `ovconvoy.cs` without the sound |
| `function onMissionLoad() { cdAudioCycle(...); // AI Attackers: ... $OVattackerTech = N; $OVconvoyTech = N; OVConMissionLoad(); }` | every map of the seven (`OVC_Cybrid_Setback.cs`, `OVC_Fog.cs`) |

**Not offered, and why:**

- **The stock terrain handlers** two maps keep: the water towers' `structure::onDestroyed` of `ovc_City_on_the_Edge.cs`
  and `Buddha::structure::onAttacked` and `Door1::trigger::onEnter`/`onLeave` of `OVC_Terran_Conquest.cs` (each copied
  from the stock deathmatch map of the same terrain): each belongs to one `.mis`.
- **`setDefaultMissionItems()`** (`ovc_City_on_the_Edge.cs` keeps the stock map's; `ovconvoy.cs` writes
  `allowWeapon(150,FALSE);//SMARTGun`): no item list is offered in this kind.
- **The library's other variables.** The object paths (`$StartNavText`, `$endNav`, `$OVCtriggerText`, `$OVCzenPadText`,
  `$transportPath1`-`4`, `$maxConvoyPaths`: "probably don't need to modify") are the names the `.mis` is made with;
  the timings and ranges taken from `OVStdLib.cs` (`$OVsecToStart`, `$OVminRange`, `$OVmaxRange`, `$PlayermaxRange`
  and others) are set by no map. `$OVendPointRadius` does nothing: the library reads a fixed 200 m in its place
  (`checkConvoyArrive()`), and `$OVdropRadius` is read nowhere.
- **`$server::HudMapViewOffsetX/Y`** (one map, `OVC_siberia.cs`), **`$gameType = "Multiplayer";`** (`ovconvoy.cs`; no
  part of this mode reads it), weather sounds (no map of the seven) and the mission log call.
- **The library's own flaws** are not mended by the map. Read in the code, not run; more on each, and a mended loop for
  the first, in [`mods/OVERRUN_CONVOY.md`](mods/OVERRUN_CONVOY.md), "Known problems":
  - `reportConvoyDistance()` (lines 1239-1250) can loop without end and hang the server: when the first convoy vehicle it
    finds is a wreck, it never goes on to the next.
  - The number of attackers is off. `checkAICount()` does not count attackers still on their way, so a loss in that time
    orders the missing ones a second time. `countAI()` starts at 1, so later the library keeps one fewer than the
    settings say.
  - The scoreboard columns "Convoy Destroyed" and "Convoy Remaining" read `$convoyVehiclesDestroyed` and
    `$NUMBER_OF_CONVOY`, which nothing sets, so they do not count the convoy.
  - Yellow's "Total Kills" stays at 0: `$yellowKills` is raised only for a destroyed blue vehicle, and the attackers are
    red.
  - `$OVstarters`, the count of vehicles on the starting pad, is never set back to 0: on a second convoy map, leaving the
    pad may not stop the countdown.
  - Its `getKills()` and `getTeamKills()` stay defined on later maps and hide the game's own commands of those names, so
    keep other modes out of the same map cycle.
<!-- ==== kind overrun_convoy_map: end ==== -->

<!-- ==== kind mercs_sandd_map: start ==== -->
## 16. `mercs_sandd_map`: Mercenaries, Inc. Seek and Destroy

**What it is.** The script of one Seek and Destroy mission of the community mod Mercenaries, Inc. (by Orogogus, 2001):
players log in from the mod's lobby, are sent to the mission, hunt groups of AI enemies, and are sent back to the lobby.
The mod itself: [`mods/MERCENARIES_INC.md`](mods/MERCENARIES_INC.md).

**What the script needs.** The mod's library `MI_SandD_StdLib.cs`, on the server, beside the mod's other files (it
execs `MercsIncMultiplayerStdLib.cs`, `MIConfigCosts.cs`, `MercsIncAIList.cs` and `MercsIncUnitList.cs`); it is not
included with the generated file. The kind is built against the copy of Mercenaries, Inc. 0.2.2 (sha256
`1ccefbc382802bfce03818fe17884af54614e20e4b36df4f78a36b65aca33ddb`), the last of the five versions known, and the only
one that reads the map's two distances: the copies of 0.0.9 to 0.2.1 set `$MIminDistance`/`$MImaxDistance` and place the
markers of the enemy groups 1000 to 1500 from the first player whatever the map says (their `Mercs::moveMarker`
loops `while(%distance < 1000 || %distance > 1500)`) (the mod's `MercsInc_WhatsNew.txt`, 7/12/01: "$MIminDistance and
$MImaxDistance weren't really working before"). The library has no head: its text holds no version, author or date (its first line is an
`exec`). The head's line `Needs MI_SandD_StdLib.cs,` is followed by one that says the file names
none of the three, and by lines that quote the author and the version from the mod's other files: the lobby scripts' `AUTHORS:    Orogogus` (`MercsIncPlutoA.cs`) and
`MercsInc_WhatsNew.txt`'s `7/11/01 v0.2.2`.

**The map alone is not a mission.** The mod sends the server to a Seek and Destroy map only from a lobby. The new map
must be listed by its file name in the mission template that the lobby's script execs (the mod's
`MercsIncMissionTemplatePlutoA.cs` lists `MI_Pluto_1a_SandD` with `%MImisTemplate[0]`, its location, its type
`"Seek and Destroy"`, three parameter ranges and its pay), and the lobby must be in `MercsIncLobbyList.cs` ("lists all
available lobbies", `MercsInc_WhatsNew.txt`). Those are the mod's own data files; this tool does not write them. The
script's head says so. Its `.mis` is a mission of its own (the mod's maps use stock terrains, e.g. `MI_Pluto_1a_SandD`
on `DM_Fear_In_Isolation`'s); it is not made here.

**Keys** (with the common keys of section 3; `"kind": "mercs_sandd_map"`):

| key | value | default | source and notes |
|---|---|---|---|
| `map_name` | letters, digits and `_` | required | the map's file name (`<map_name>.cs` beside `<map_name>.mis`), the name the lobby's template lists. Not a stock map's name (a loose `.cs` would replace the stock map's script). The mod's own map names are not known to the tool: a new map named like one of them (`MI_Pluto_1a_SandD`, ...) replaces it, unrefused. The mod's maps are named `MI_<planet>_<n><x>_SandD`; the tool does not require it |
| `lobby` | letters, digits and `_` | required | `$MissionCycling::Stage0 = "<lobby>";`: where the server goes when the mission ends, as every map of the mod writes it. The mod 0.2.2's lobbies are `MercsIncMarsA`, `MercsIncEarthA` and `MercsIncPlutoA` (`MercsIncLobbyList.cs`); 0.0.9's was `MercsInc`. The tool checks the lobby as a file name only: it does not know the mod's list, so a name that is no lobby (a misspelling, a map of the mod) is not caught; check it against `MercsIncLobbyList.cs`. Refused: a stock map's name, the map's own name |
| `location` | text | required | `$missionName = "<location>";`. The mod's maps write the location their template gives (`"Pluto, Omega Sector"`, `"Mars, Gamma Sector"`, `"Terra, Beta Sector"`). Not empty, not only spaces; no `"` or `\` |
| `location_comment` | text | not written | a comment after `$missionName`; the mod's maps name the stock terrain and the time of day there (`// DM_Fear_In_Isolation, Nighttime`) |
| `min_distance`, `max_distance` | whole numbers, 1 to 999999 | 1000, 1500 | `$MIminDistance`, `$MImaxDistance`: `Mercs::moveMarker` (`MI_SandD_StdLib.cs`) places the marker of each enemy battle group at a random point between these distances from player 0's vehicle; `Mercs::spawnBattleGroup` then puts each vehicle of the group 50 to 150 from the marker. The mod gives no unit. 1000 and 1500 are the library's own defaults and nine of the ten maps' values; `MI_Pluto_1a_SandD.cs` writes 2000 and 2500. Always written: the library fills them only when they are unset, and nothing clears them when a mission ends, so a map without them would keep the last map's values. 0 is refused: `Mercs::moveMarker` starts with `%distance = 0;` and loops `while(%distance < $MIminDistance \|\| ...)`, so with a min of 0 the loop never runs and `setPosition($marker, %x2, %y2, %z2)` gets no place (and `onMissionLoad()` takes a value that equals `""` as unset). 999999 is this tool's general bound, not the mod's: the mod's maps use 1000 to 2500, and the library draws points up to `$MImaxDistance` away in x and y whether the terrain reaches there or not |
| `planet_sound` | as in section 5 | not written | `function onMissionStart() { marsSounds(); }`, the one call every map of the mod has there (`MarsSounds()` in six maps, `temperateSounds()` in three, `PlutoSounds()` in one); the functions are stock `missionStdLib.cs`'s. Without it the stock `onMissionStart()` stays |

**Example.** The spec

```json
{"kind": "mercs_sandd_map", "author": "Me", "map_name": "MI_Pluto_2a_SandD", "lobby": "MercsIncPlutoA",
 "location": "Pluto, Omega Sector", "location_comment": "DM_Fear_In_Isolation, Nighttime",
 "min_distance": 2000, "max_distance": 2500, "planet_sound": "pluto"}
```

gives, after the four head lines and the library's three:

```
// (MI_SandD_StdLib.cs names no version, author or date in its own text.)
// The mod, Mercenaries, Inc., is by Orogogus
// (its lobby scripts, e.g. MercsIncPlutoA.cs: "AUTHORS:    Orogogus"); the copy is the one of
// mercs_0_2_2.zip (MercsInc_WhatsNew.txt: "7/11/01 v0.2.2"). That copy reads $MIminDistance and
// $MImaxDistance; the copies before it set them and never read them (MercsInc_WhatsNew.txt,
// 7/12/01: "weren't really working before").
//
// Mercenaries, Inc. Seek and Destroy map script. Save it as MI_Pluto_2a_SandD.cs beside MI_Pluto_2a_SandD.mis.
// The mod runs it only from a lobby: list "MI_Pluto_2a_SandD" in the mission template the lobby's script
// execs, as MercsIncMissionTemplatePlutoA.cs lists MI_Pluto_1a_SandD (%MImisTemplate[n], its
// Location, %MImisTemplateType[n] = "Seek and Destroy", parameters and pay), and the lobby
// MercsIncPlutoA in MercsIncLobbyList.cs, the file that "lists all available lobbies" (MercsInc_WhatsNew.txt).

$missionName = "Pluto, Omega Sector";  // DM_Fear_In_Isolation, Nighttime
$MissionCycling::Stage0 = "MercsIncPlutoA";

// Mercs::moveMarker places each enemy battle group's marker between these distances from player 0's
// vehicle; each vehicle of the group then goes 50 to 150 from the marker (MI_SandD_StdLib.cs)
$MIminDistance = 2000;
$MImaxDistance = 2500;

function onMissionStart()
{
  plutoSounds();
}

exec("MI_SandD_StdLib.cs");
```

**Refusals and warnings.**

| refused | why |
|---|---|
| `map_name`, `lobby` or `location` missing or empty (`location`: or only spaces); `map_name` or `lobby` with other characters than letters, digits and `_` | they are file names (the map's, the lobby's mission) and the text of `$missionName` |
| `map_name` a stock map's name (any case) | a loose `.cs` of that name would replace the stock map's script |
| `lobby` a stock map's name (any case) | a stock map is no lobby of the mod (`MercsIncLobbyList.cs` lists the lobbies) |
| `lobby` the map's own name (any case) | the map sends the server back to its lobby when the mission ends; naming itself, it never goes back |
| `min_distance` or `max_distance` not a whole number from 1 to 999999 | with 0 the loop in `Mercs::moveMarker` never runs (`%distance = 0;` is not below a min of 0) and the enemies get no place |
| `min_distance` more than `max_distance` | `Mercs::moveMarker` draws points `while(%distance < $MIminDistance \|\| %distance > $MImaxDistance)`: with min above max no point is ever between them, and the server hangs |
| a key of another kind (`music`, `game_type`, ...) | |

Warning: `min_distance` equal to `max_distance`. The loop then ends only on a point at exactly that distance from the
first player, which its random draws almost never give: the server can hang.

**Forms, with their sources.**

| form | source |
|---|---|
| `$missionName = "...";` with a comment after it | every map of the mod (`MI_Pluto_1a_SandD.cs`: `// DM_Fear_In_Isolation, Nighttime`) |
| `$MissionCycling::Stage0 = "<lobby>";` | every map of the mod (`MI_Pluto_1a_SandD.cs`: `"MercsIncPlutoA"`) |
| `$MIminDistance = N;` `$MImaxDistance = M;` at the top level, before the `exec` | every map of the mod (`MI_Pluto_1a_SandD.cs`: 2000, 2500); read by `MI_SandD_StdLib.cs` 0.2.2, `Mercs::moveMarker` |
| `function onMissionStart() { marsSounds(); }` before the `exec` | every map of the mod (`MI_Mars_3_SandD.cs`: `MarsSounds();`); the sound functions are stock `missionStdLib.cs`'s |
| `exec("MI_SandD_StdLib.cs");` as the last line | every map of the mod |
| the comment lines of the head and the line over the distances | this tool's own, quoting the mod's `MercsInc_WhatsNew.txt` and `MercsIncPlutoA.cs` and naming the library's functions |

**Not offered, and why.**

- **Music, `onMissionLoad()`, `setDefaultMissionOptions()`, `player::` and `vehicle::` callbacks.** The library
  defines them (`setDefaultMissionOptions`: team play, red only; `onMissionLoad`: the mission's set-up). A map's own
  written before the `exec` is replaced by the library's and never runs; written after it, it replaces the library's
  and drops its set-up. No map of the mod has one.
- **`$MItransportPercent`, `$MIbountyPercent`, `$MItotalPay`, `$MImissionParameter[]`.** The lobby sets them when it
  sends the server to the mission (`MercsInc_LobbyStdLib.cs`, `Mercs::selectNextMission`), from the template; a map
  value would override the lobby's draw.
- **`$server::TeamDamage`.** The library sets it `true` when it is exec'd; no map sets it.
- **The lobby's template entry and the lobby list.** Data files of the mod, with the mod's own functions in them
  (`Mercs::statRoll`, `randomFloat`); the map's entry there is added by hand.
- **The library itself.** It is the mod's; get it with the mod.
<!-- ==== kind mercs_sandd_map: end ==== -->

<!-- ==== kind paintball_map: start ==== -->
## 17. `paintball_map`: Paintball (PB)

**What it is.** The script of a Paintball map: a deathmatch in which every hit takes 50000 points of health from the
vehicle hit (one hit, one kill), with the vehicles, weapons and components limited by the library's `setAllowedItems()`.
There are no teams unless the host or the server's config chooses team play; the library then offers red and blue.
The mode itself: [`mods/PAINTBALL.md`](mods/PAINTBALL.md).

**What it needs.** The community library `PBstdLib.cs` by :e: PyRo (Paintball itself "was created by MaNiaK", its
readme says), in the server's `multiplayer` folder beside the map, as it is shipped in `PB pyros map.zip` with six PB
maps, their `.mis` files, a server config `Server_PB.cs` and `PB Readme.txt`. It is not included with the script. Its
head gives no version and no date; the copy the kind was made for has the sha256
`1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504` (the only copy known), and the script's head names
it. The library itself execs the stock `multiplayerStdLib.cs` and `DMstdLib.cs` and then defines:

- `setDefaultMissionOptions()`: deathmatch (`TeamPlay` false), both modes offered in the Create Game menu, teams red
  and blue allowed, yellow and purple disabled;
- `onMissionStart()`: `marsSounds();`
- `onMissionLoad()`: `cdAudioCycle("Purge", "Terror", "Watching");` and a `setGameInfo(...)` text with the Paintball
  rules ("1. No seeking weapons of any kind this includes mines. 2. Try to keep it fair. 3. Try to keep from doing
  Kamakazi kills"); the text writes `$missionname` inside its quotes where the mission's name would go;
- `vehicle::onAttacked(%attacked, %attacker)`: `healObject(%attacked, -50000);` at every attack, the one-hit rule;
- `setAllowedItems()`: the bans, by id: `allowVehicle( all, false );` then the vehicles allowed, `allowWeapon( all,
  FALSE );` then the weapons allowed, and components (the shields among them) one by one (its comment: "It is very useful in banning waeapons and components that cause
  lag ... you dont have to set it in the Server Setup part"). The stock 1.004 `stdlib.cs` calls `setAllowedItems()`
  just before it execs a map's script, so on a dedicated server the library's list is not the one in force for the first
  PB map: it applies from the next mission on, and stays (a function survives a mission change) until another file
  defines `setAllowedItems()` again [S]. In a hosted game the Create Game screen execs the map's script when the map
  is picked [E, 1.000 and 1.004], so the list should be in force from the first map on; not run. Retail 1.000's
  `loadMission()` never calls `setAllowedItems()`, so on 1.000 the bans do not run.

Each of these is in effect in a map that execs the library unless the map defines the same function after its
`exec()` lines. The stock `loadMission()` deletes every `vehicle::` callback before each map [S], and the library
defines `vehicle::onAttacked` again each time it is exec'd: the one-hit rule is the library's in every PB map, and
the generator does not copy it into the map.

**The two forms.** `"form": "minimal"` (the default) is what the readme asks for: "PB Maps are pretty simple to make
expecially with the PBstdLib.cs file. All you do under exec("DMstdLib.cs"); is add exec("PBstdLib.cs); and you are set."
(The readme's own line lacks the quote after `.cs`, a syntax error if you copy it by hand. The head of the script
quotes it as it stands, in a comment, and says so in the line below it; the script's own `exec()` line is whole.)
It writes `$missionName` and the three `exec()` lines; everything else is the library's. That includes the info text: it
names :e: PyRo as the mission's creator and shows the word `$missionname` for its name, and the tool warns of it. For
your own name there, use the full form.

`"form": "full"` is the form of `PB_Indoor_Arena.cs`: the same lines, then the library's `setDefaultMissionOptions()`
copied with `TeamPlay` as a value (`PB_MaNiaK_City.cs` writes `true`), `onMissionStart()` with `marsSounds();` (all
six PB maps), and `onMissionLoad()` with the map's tracks and, unless `"game_info": false`, the library's
`setGameInfo()` text with the mission's name written in, as `PB_Indoor_Arena.cs` does. A map's own `onMissionLoad()`
replaces the library's whole: without `setGameInfo()` (the form of the other five PB maps) the info screen keeps the
text `DMstdLib.cs` set when it was exec'd, not the Paintball rules.

The `.mis` is not made here: a PB map is a deathmatch map, and the six PB maps use the terrain of the stock
`DM_City_on_the_Edge`.

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `PB_` (any case) | required | `$missionName`, and the file name of the `.cs` and the `.mis`. The six PB maps are all named `PB_...` (`PB_Land_Down_under.cs` in mixed case). The name of one of the six gives a warning |
| `form` | `"minimal"` or `"full"` | `"minimal"` | see above. Every key below is `full` only |
| `team_play` | true/false | false | `$server::TeamPlay` in `setDefaultMissionOptions()`: five PB maps write `false`, `PB_MaNiaK_City.cs` `true`. The other lines are the library's, fixed. On a dedicated server the config's `TeamPlay` and teams stand (`setDefaultMissionOptions()` is run only by the Create Game screen); with `true` the head says so |
| `music` | list of track names, one or more | required with `full` | `cdAudioCycle(...)`. The 12 names of the stock `cdAudioTracks.cs`, in any case (`"Newtech"` in `PB_Hot_Stuff.cs`, `"NewTech"` in `PB_MaNiaK_City.cs`). Required because the map's `onMissionLoad()` replaces the library's, which plays `"Purge", "Terror", "Watching"` (four PB maps name these three) |
| `game_info` | true/false | true | `true` writes the library's `setGameInfo()` text in `onMissionLoad()` (`PB_Indoor_Arena.cs`); `false` leaves it out (the other five) |
| `mission_title` | text, not empty, not spaces only | the name after `PB_`, `_` as spaces (`PB_Indoor_Arena`: `Indoor Arena`) | the text after `MISSION:`, where the library writes `$missionname` |
| `mission_creator` | text, not empty, not spaces only | `author` | the text after `MISSION CREATOR:` (`:e: PyRo` in the library and in the PB maps). Required when `author` holds `"` or `\` |
| `download_info` | text, not empty, not spaces only | not written | the text of a `DOWNLOAD INFO:` part at the end, as the library's ("You can download this and other missions by :e: PyRo at www.pyromaniak.com"). Without it the part is left out |

The three texts are written inside `"..."` and may not hold `"` or `\`. `mission_title`, `mission_creator` and
`download_info` are refused with `"game_info": false`.

An example spec and the lines it gives after the head:

```json
{"kind": "paintball_map", "author": "YourHandle", "form": "full", "mission_name": "PB_Indoor_Court",
 "music": ["Purge", "Terror", "Watching"]}
```

```
$missionName = "PB_Indoor_Court";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("PBstdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   // what can the client choose for a team
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;

   // what can the server admin choose for available teams
   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
   marsSounds();
}

function onMissionLoad()
{
   cdAudioCycle("Purge", "Terror", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  Paintball\n\n<F2>MISSION:<F0>  Indoor Court\n\n<F2>MISSION CREATOR:<F0> YourHandle \n\n<F2>RULES:<F0>\n\n 1. No seeking weapons of any kind this includes mines.\n 2. Try to keep it fair.\n 3. Try to keep from doing Kamakazi kills \n <F0>");
}
```

The head (after the four standard lines) names the library (`// Needs PBstdLib.cs (:e: PyRo),`; the library names no version or
date, and a line of the head says so), its sha256, where to save the script, the readme's three lines quoted, a
line on the quote its `exec` line lacks, the library's comment over its `setAllowedItems()` quoted, when the bans start
(on 1.004: on a dedicated server and in a hosted game) or that they do not run (on 1.000), and that the library's
`vehicle::onAttacked()` is in effect.

The readme asks, of :e: PyRo's own maps: "You can distribute them all you want but please dont remove the Creator or
Webaddy thanks." A map made here is your own; its creator line is `mission_creator`. Without `download_info` the
`setGameInfo()` text ends after the rules: that shortening is this tool's cut of the library's text (the library and
`PB_Indoor_Arena.cs` both end with a `DOWNLOAD INFO:` part).

**Refusals:** `mission_name` missing, not text, with characters other than letters, digits and `_`, not starting
`PB_`, or `PB_` alone; `form` not one of the two (case matters); a `full` key in the minimal form; `full` without
`music`; an empty track list or one that is not a list, or a track name that is not plain text (one the stock `cdAudioTracks.cs` does not register is warned, section 5); `team_play` or `game_info` neither true nor false; a `setGameInfo()` value with `"game_info": false`; an
empty title, creator or download text, one of spaces only, or one holding `"` or `\`; no `mission_creator` while
`author` holds `"` or `\`. **Warnings:** the minimal form (`form` not given, or `"minimal"`): the info screen names :e:
PyRo as the creator and shows the word `$missionname`; `"exe": "1000"`: retail 1.000's `loadMission()` never calls
`setAllowedItems()`, so the library's vehicle, weapon and component bans do not run; a `mission_name` that is one of
the six PB maps' names (any case): the script would replace that map's own `.cs` in the `multiplayer` folder.

| form | source |
|---|---|
| the head's explanation lines (where to save the script, the TeamPlay line for a dedicated server, what the library's version and date slots hold, the `vehicle::onAttacked()` line) | this tool's, as the `map_script` head's |
| `// (The readme's second exec lacks the quote after .cs. ...)` | this tool's; `PB Readme.txt` has `exec("PBstdLib.cs);` |
| the head's library lines | this tool's (the file's name, its `AUTHORS:` line, the game type and web address of its `setGameInfo()` text, its sha256) |
| `// PB Readme.txt says:` and its three lines | `PB Readme.txt` (:e: PyRo), in `PB pyros map.zip` |
| `// PBstdLib.cs says ...` and its two lines | `PBstdLib.cs`, the comment over `setAllowedItems()` |
| the lines on when the bans start | stock 1.004 `stdlib.cs` (`setAllowedItems();` then `exec( strcat( %mission, ".cs" ) );`); for a hosted game, the Create Game screen execs the map's script when the map is picked [E, 1.000 and 1.004], not run |
| `$missionName = "PB_...";` and `exec("multiplayerStdLib.cs"); exec("DMstdLib.cs"); exec("PBstdLib.cs");` | all six PB maps (`PB_Indoor_Arena.cs`, `PB_City_on_the_Edge.cs`, `PB_Guardian_Walkway.cs`, `PB_Hot_Stuff.cs`, `PB_Land_Down_under.cs`, `PB_MaNiaK_City.cs`, by :e: PyRo); `PB Readme.txt` |
| `setDefaultMissionOptions()` with its two comments | `PBstdLib.cs`, copied in all six PB maps; `TeamPlay = true` in `PB_MaNiaK_City.cs` (indented with spaces here, tabs there) |
| `function onMissionStart() { marsSounds(); }` | all six PB maps; `PBstdLib.cs` |
| `function onMissionLoad() { cdAudioCycle(...); }` | all six PB maps |
| `setGameInfo("<F2>GAME TYPE:<F0>  Paintball ...");` with the mission written in | `PBstdLib.cs`'s text, as `PB_Indoor_Arena.cs` writes it with `Indoor Arena` and its own creator and download line |

**Not offered, and why.**

- **`vehicle::onAttacked` copied into the map** (`PB_Indoor_Arena.cs` has a copy): the library's own definition is in
  effect in every map that execs it; a copy changes nothing.
- **The welcome** (`function player::onAdd(%this) { say(%this, 0, "Welcome to PB (PaintBall) ..."); }`, in five PB
  maps, a different text in each): it replaces `DMstdLib.cs`'s `player::onAdd()`, and with it the stock welcome and the
  join's log line; it is a function of each map's own.
- **The water tower** (`structure::onDestroyed` showing a splash when `MissionGroup\BlueBase\WaterTower1`-`3` is
  destroyed, in five PB maps): stock code of `DM_City_on_the_Edge.cs`, bound to that map's objects; of the PB maps only
  `PB_City_on_the_Edge.mis` holds both the towers and the splashes.
- **Other teams, other sounds, `$killPoints` and `$deathPoints`**: no PB map changes them. The library execs
  `DMstdLib.cs` again, which sets `$killPoints = 3;` and `$deathPoints = 2;` and its rules text each time, so a value set
  before `exec("PBstdLib.cs");` is reset.
- **A `setAllowedItems()` of the map's own**: the library's is the PB bans; a server config's own list
  (`Server_PB.cs` has one) is replaced by the library's once a PB map has loaded.
<!-- ==== kind paintball_map: end ==== -->

<!-- ==== kind cnh_map: start ==== -->
## 18. `cnh_map`: Capture and Hold

A map script for Capture and Hold: teams seize bases by powering down on a base's pad, and score while they hold it.
The mode itself, and what its `.mis` must hold: [`mods/CAPTURE_AND_HOLD.md`](mods/CAPTURE_AND_HOLD.md).

**What the script needs.** The community library `CnHStdLib.cs` v1.003 by Orogogus (C&H itself is credited to
Orogogus, Kore and Buckaroo Banzai in the maps' heads), in the server's `multiplayer` folder beside the map. It is not
included with the script; the script's head names its version, author, date ("Last updated 6/3/00") and the sha256 of
the copy it was made for (the one shipped in `cnhpack.zip` beside ten of the eleven Capture and Hold maps). The library
holds the whole mode: the pads (`Capture::trigger::onEnter`), the seizing (`giveSpoils`), the scoring every
`secondsToHold` seconds (`captureScore`), the scoreboard, the rules text and the win at the server's point limit. A map
only names its bases. The library asks this of the mission: each base's trigger "must have a script class of
Capture" (its header); the script's `onMissionStart()` names those triggers and the objects each base gives to the team
that seizes it (its turrets, nav points: the spoils, which change team and are switched on).

The point limit is a server setting, not the map's: `CnHStdLib.cs` turns a `$server::PointLimit` below 1 into 9999,
and its changelog says "see the Server_CH.cs file", the mode's own server config (500).

**What it writes**, in the form of the maps of `cnhpack.zip` (`CnH_Mercury.cs`, by Killin is fun): the head and the
library's lines, `$missionName` before the two `exec()` lines (the library builds its rules text from it when it is
run), `exec("multiplayerStdLib.cs");` then `exec("CnHStdLib.cs");` (in that order: the library's
`vehicle::onDestroyed` must replace the stock one), `setDefaultMissionOptions()` (the same lines `map_script` writes
for a team deathmatch), `onMissionStart()` with one block of fields per base and the ambient sounds, and with `music`
an `onMissionLoad()` with `cdAudioCycle(...)`.

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `CnH_` (any case) | required | `$missionName`, and the file name of the `.cs` and the `.mis`. Every map that execs the library is named `CnH_...` |
| `teams` | list of 2 to 4 of `red`, `blue`, `yellow`, `purple` | `yellow`, `purple` | the `AllowTeam...` lines, and the `disableTeam...` lines the opposite when fewer than four (as `map_script`). Ten maps allow yellow and purple, `CnH_Stonehenge.cs` (Ditto) red and blue. The library scores all four team ids, so three or four are accepted |
| `allow_deathmatch` | true/false | true | `$server::AllowDeathmatch`, whether the Create Game menu offers the map as a deathmatch too. 8 of the 11 maps write `true`, 3 `false` |
| `bases` | list of at least one base (below) | required | one block in `onMissionStart()` for each, `%capture1`, `%capture2`, ... in the list's order. One base for each trigger of script class `Capture` in the mission: the maps have 1 to 5 |
| `music` | list of track names | not written | as `map_script`'s `music`. The maps name three (`"CloudBurst", "Newtech", "Mechsoul"` in six of them) |
| `planet_sound` | as `map_script` | not written | `temperateSounds();` etc., first in the sound calls |
| `weather_sounds` | list of `avalanche`, `earthquake`, `meteor`, `storm`, `wind`, each once | not written | after the planet's, in the list's order: `CnH_Battlefield_Earth_2.cs` calls `temperateSounds(); stormSounds(); windSounds();`. Two is the most any Capture and Hold map calls; more are accepted (each is a stock function) but no map writes them |

A base is an object:

| key | value | default | source and notes |
|---|---|---|---|
| `trigger` | a path | required | the base's trigger: `getObjectId("...")`. A path starts at `MissionGroup` and has one `\` between the names of the groups and the object, as the mission editor shows them: `MissionGroup\B1\trigger` (in a JSON file `"MissionGroup\\B1\\trigger"`). The script writes each `\` doubled, as the maps do. `getObjectId()` also takes `/` (`"MissionGroup/navMarkers/navAlpha"` in the stock campaign scripts, e.g. `HA1.cs`), but this tool writes the one form of the Capture and Hold maps and the library's header, `\`: a path with `/` is refused, with a message to write `\` in its place. A trigger is named by one base only (a second block on the same trigger would replace the first's values) |
| `name` | text, not empty, not only spaces | required | `.name`: the library says "<player> seizes <name> for <team>!" and "<team> Team receives <points> points for holding <name>!". The maps: `"Alpha Base"` ... `"Echo Base"`, `"Omega Base"`, `"the West Base"` |
| `points` | 0-999999 | 10 | `.points`, what the holding team scores every `seconds_to_hold` seconds ("How many points you get from the pad every .secondsToHold sec", the library's header). The maps: 10 (37 blocks), 15, 20 |
| `seconds_to_hold` | 1-999999 | 60 | `.secondsToHold` ("How long you have to hold the pad to score"). The library counts the seconds a base is held by 1 and scores when the count equals it, so it is a whole number of 1 or more. The maps: 60 (40 blocks), 30 |
| `spoils` | list of paths | none | `.spoil[0]`, `.spoil[1]`, ... and `.spoils`, their number ("How many associated objects there are for the pad"), written from the list's length. When a team seizes the base, the library sets each spoil to that team and switches it on. The maps give 2 to 6, the base's turrets and nav point (`MissionGroup\B1\T1`, `MissionGroup\B1\nav`). An empty list writes `.spoils = 0;`. A spoil named twice, or under two bases, is accepted: the library gives it to the seizing team again, which breaks nothing |

The other six fields of a block are written with the value every one of the 41 blocks of the 11 maps has:
`.timeToCapture = 5` (seconds powered down on the pad to seize it), `.zen = 1` (the pad also repairs and reloads), and
`.timeCounted`, `.lastVehicle`, `.owner`, `.heldFor` `= 0` (the library's header: "The following should all be set to
0").

Example spec and its output (the head lines left out):

```json
{"kind": "cnh_map", "author": "Me", "mission_name": "CnH_Two_Bases", "teams": ["red", "blue"],
 "planet_sound": "mars", "music": ["Purge", "Mechsoul", "SS3"],
 "bases": [{"trigger": "MissionGroup\\B1\\trigger", "name": "Alpha Base",
            "spoils": ["MissionGroup\\B1\\T1", "MissionGroup\\B1\\nav"]},
           {"trigger": "MissionGroup\\B2\\trigger", "name": "Bravo Base", "points": 15}]}
```

```
$missionName = "CnH_Two_Bases";

exec("multiplayerStdLib.cs");
exec("CnHStdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;

   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
  %capture1 = getObjectId("MissionGroup\\B1\\trigger");
  %capture1.timeToCapture = 5;
  %capture1.timeCounted = 0;
  %capture1.lastVehicle = 0;
  %capture1.owner = 0;
  %capture1.secondsToHold = 60;
  %capture1.heldFor = 0;
  %capture1.name = "Alpha Base";
  %capture1.points = 10;
  %capture1.zen = 1;
  %capture1.spoils = 2;
  %capture1.spoil[0] = "MissionGroup\\B1\\T1";
  %capture1.spoil[1] = "MissionGroup\\B1\\nav";

  %capture2 = getObjectId("MissionGroup\\B2\\trigger");
  ...
  %capture2.points = 15;
  %capture2.zen = 1;
  %capture2.spoils = 0;

  marsSounds();
}

function onMissionLoad()
{
   cdAudioCycle("Purge", "Mechsoul", "SS3");
}
```

**Refusals** (besides the common ones): no `mission_name`, a name with characters other than letters, digits and `_`,
or not starting `CnH_`; fewer than two teams, a colour twice or unknown; `allow_deathmatch` not true/false; the
`music` and `planet_sound` refusals of `map_script`; `weather_sounds` not a list, empty, a name unknown, in the wrong
case or twice; no `bases`, an empty list, a base that is not an object or has a key other than the five; a base
without `trigger` or `name`, a name empty, of spaces only, or with `"` or `\`; `points` or `seconds_to_hold` not a whole number in
its range; `spoils` not a list; a path that is not text, holds `"` or `/`, does not start with `MissionGroup\`, or has
an empty name in it (`\\`, or `\` at the end); a trigger named by an earlier base (without case). Its only warning is `map_script`'s for a track the stock `cdAudioTracks.cs` does not register (section 5).

| form | source |
|---|---|
| the library's lines in the head, then its instructions to mapmakers quoted whole after `// CnHStdLib.cs says:` (the sentence that ends "this format:"), then, after a `//` line, one line of this tool's: `// That format is the onMissionStart() below: one block for each such trigger.` | `CnHStdLib.cs` v1.003 (Orogogus), lines 30-36 (line 30's trailing space left out) |
| `$missionName = "...";` before `exec("multiplayerStdLib.cs");` `exec("CnHStdLib.cs");` | every map of `cnhpack.zip` (`CnH_Mercury.cs`, Killin is fun; `CnH_Battlefield_Earth_2.cs`, Orogogus, Kore and Buckaroo Banzai) |
| `function setDefaultMissionOptions()` with `TeamPlay = true`, `AllowDeathmatch`, `AllowTeamPlay = true`, the `AllowTeam...` and opposite `disableTeam...` lines | every map of `cnhpack.zip` (`CnH_Mercury.cs`; red and blue: `CnH_Stonehenge.cs`, Ditto; `AllowDeathmatch = false`: `CnH_Grassy_Canyon.cs`); written by `map_script`'s team deathmatch form |
| the block: `%captureN = getObjectId("...");` and the eleven fields, in that order | `CnH_Mercury.cs`, `CnH_Battlefield_Earth_2.cs`; the fields and their meaning: the library's header ("Instructions for mapmakers") |
| `.spoils` the number of the `.spoil[...]` lines | `CnH_Mercury.cs` (each block). Not so in every map: the count is higher than the lines in blocks of `CnH_Battlefield_Earth_2.cs`, `CnH_City_on_the_Edge_2.cs`, `CnH_Circular_Logic.cs` and `CnH_Grassy_Canyon.cs`, and `CnH_Icy_Front.cs` writes a spoil of its second base as `%capture1.spoil[2]`. The tool counts the list itself |
| `temperateSounds(); stormSounds(); windSounds();` at the end of `onMissionStart()` | `CnH_Battlefield_Earth_2.cs`; the functions are the stock `missionStdLib.cs`'s |
| `function onMissionLoad() { cdAudioCycle("...", ...); }` | every map of `cnhpack.zip` |

**Not offered.**
- **The maps with code of their own**: `CnH_City_on_the_Edge_2.cs` (a restart vote on `BailOut` triggers),
  `CnH_Stonehenge.cs` (its own `player::onAdd` and `vehicle::onAdd`, which replace the library's, and teleport pads)
  and `CnH_Testbed.cs` (a teleporter network and chat commands): each is a script of its own, not options. A map's own
  `vehicle::onAdd`, `player::onAdd` or `vehicle::onDestroyed` replaces the library's, which the scoring needs:
  `CnH_Stonehenge.cs`'s `vehicle::onAdd` never sets `%player.color`, so by the code no team there is paid for a base or
  for a player's kill (unless a colour is left over from an earlier Capture and Hold map on the same server).
- **A base owned by a team at the start** (`.owner`): the library's header allows it, but its `giveSpoils()` returns
  before it starts the scoring when the seizing team already owns the pad, so a preset pad never scores for its owner
  until another team has taken it. No map presets one; `.owner` is always 0.
- **`.timeToCapture` and `.zen` other than 5 and 1**: every block of every map writes 5 and 1.
- **The library's values** (`$killPoints`, `$deathPoints`, `$basePoints`, `$ZenWaitTime`, `$ZenHealRate`,
  `$ZenAmmoRate`): one map (`CnH_Point_of_Contention_2.cs`, Buckaroo Banzai) sets them after the `exec()`; scoring then
  follows them, but the rules text, built when the library is run, keeps the library's values.
- **The older C&H maps** (`CnH_Battlefield_Earth.cs`, `CnH_City_on_the_Edge.cs`), which carry the whole mode in each
  map and exec only `multiplayerStdLib.cs`; and `$nameOfTheGame = "Capture";` (three maps), which no script reads.
- **The block in `onMissionLoad()`** (`CnH_Point_of_Contention_2.cs`) and `$server::HudMapViewOffsetX/Y`: the
  library's header names `onMissionStart()`.
- **`CnHStdLib.cs` v1.002**, shipped only beside the older `CnH_Testbed.cs`: the same base block, without the point
  limit, with the players' score columns; the script names v1.003.
<!-- ==== kind cnh_map: end ==== -->

<!-- ==== kind nasherc_map: start ==== -->
## 19. `nasherc_map`: NASHERC racing

A race track's script for NASHERC Racing: the players race 5 laps round a closed track with a pit road; the first to
finish wins. The mode itself: [`mods/NASHERC_RACING.md`](mods/NASHERC_RACING.md).

**What it needs.** The race is the community library `NASHERCstdLib.cs`, version 2.0, scripted by Com. Sentinal
[M.I.B.] (its head: "NASHERC Racing Standard Library (version 2.0)"; it gives no date, and the script's head says so). It is shipped with the M.I.B. Map Packs (6 and 6.1) and the NASHERC Racing Fan
Pack, the same bytes in every pack (sha256 `a94b613f78ddd1fa3097a6652abb7ac4134b2053dec352ae1c00b2f904624cdd`); it is
not made or included here. Its place, in the Fan Pack readme's words: "move all of the remaining .cs and .mis files
into your Starsiege\multiplayer folder. (These are the maps and scripts)". The library holds the whole race: the
countdown, the start gates, the laps, the checkpoints, the pits, the respawn at the last checkpoint, the scoreboard and
the five series' limits. A map script sets the track's values and may fill the library's hooks.

The script is written in the form of the 55 race maps of those packs that carry no code of their own (11 tracks in
5 series each: Atlanta, Bristol, Charlotte, Crater, Daytona, LA, Martinsville, New York, Sears Point, Talladega,
Texas; `RACE_WC_Atlanta.cs` by Gen. Deathrow [M.I.B.] is one): the maps' head, the three `exec()` lines, the values,
the library's track-building instructions copied as comments, and the hooks. The `.mis` is not made here; what the
track needs (the triggers `finishline`, `checkpoint1`, `checkpoint2`, `pitroad`, `exitpitroad` with "Is Sphere"
off, the `StartGates` folder with `StartGate` and `BackWall`, 10 deathmatch drop points between them, `ZenAll` pads
in the pits) is in the instructions the script carries, in the library author's words.

**The values go after the `exec()` lines.** The library sets every one of them at its own top level when it runs
(`$missionName = "Daytona International Speedway";`, Daytona's checkpoints), so a value written before
`exec("NASHERCstdLib.cs");` is overwritten. `$downloadMessage` is built from `$missionCreator` when the library runs
(`"You can download this & other missions made by " @ $missionCreator @ " ..."`), so every map writes it again after
its own `$missionCreator`, and so does the tool. `NASHERCstdLib.cs` is executed last, so that its `player::onAdd`,
`vehicle::onAdd` and scoreboard replace `DMstdLib.cs`'s.

**`$Series` on a dedicated server.** The library reads `$Series` in `setDefaultMissionOptions()` (mixed tech, mass
limit, 10 players, no time limit) and `setDefaultMissionItems()` (the series' vehicles, weapons and components). Only
the Create Game screen calls those two; a dedicated server never does [E, retail 1.000 and 1.004]. There `$Series` and
`$SeriesAbbreviation` are only text (the game info and the welcome message), and the server's config sets the limits
and the allowed items: the packs ship a `Server_NASHERC_<abbreviation>.cs` per series for it, with its own
`setAllowedItems()` (which stock 1.004's `loadMission()` calls before each map; on retail 1.000 the allow lines stand
at the config's top level: see `items_form` in section 4). The script says so in its head.

| key | value | default | source and notes |
|---|---|---|---|
| `file_name` | letters, digits and `_` | required | the name of the `.cs` and the `.mis`, written into the maps' head (`// FILENAME: ....cs`). This tool names a map `RACE_<abbreviation>_<track>` with its series' abbreviation (any case), as all 116 maps that run on the library are named: the M.I.B. Map Pack readme, "The series is designated on the maps by a secondary prefix after "RACE"" (`RACE_WC_Daytona`) |
| `track_name` | text, not spaces only | required | `$missionName`, the track's name as players read it (`"Atlanta Motor Speedway"`; library: `//Track Name`). Not the file name: the library shows it in the game info and the welcome |
| `series` | `"Winston Cup"`, `"Busch"`, `"Seeker"`, `"Craftsman Tank"`, `"Goad/Talon"` | `"Winston Cup"` (the library's) | `$Series`, and `$SeriesAbbreviation` with it: `WC`, `BSH`, `SK`, `TK`, `GT` (the library's list: "1.  "Winston Cup" & "WC" //Allows Emans, Goads, Talons, & Seekers" ... "5.  "Goad/Talon" & "GT" //Allows Goads & Talons"). Exactly as written: the library compares `$Series == "Winston Cup"` and so on, and any other name falls to its "Custom Series Restrictions" (one map of the packs writes `"Tank"`) |
| `mission_creator` | text, not empty | the `author` | `$missionCreator` and the head's `// TRACK CREATOR:`. Required when `author` holds `"` or `\` |
| `download_message` | text, not spaces only | none | `$downloadMessage`, shown in the game info and to each player who joins ("The download message is used if you have any custom message you would like to add when a player joins the game"). The tool always writes the line of 101 of the 116 maps and of the library, which names `$missionCreator` and the M.I.B. Map Packs; a text given is added after its last sentence, inside the same string, as `RACE_BSH_FartWay.cs` adds its remark. Every map's line reads `$missionCreator` |
| `checkpoint1`, `checkpoint2` | `{"x", "y", "z", "rot"}`, each a decimal number **as text** | required | where a racer who dies is put back: at checkpoint 1 once past it, at checkpoint 2 once past both ("You always start at the last checkpoint you crossed"; the library's `vehicle::onAdd()` calls `setPosition(%vehicleId, $checkpoint1x, $checkpoint1y, $checkpoint1z, $checkpoint1rot)`). Copy the numbers from the mission editor, as the instructions say: `x`, `y`, `z`, and `rot`, the rotation in degrees (the maps write -180 to 193.84). Each is text (`"968.682"`, `"-114.6"`, `"76"`): an optional `-`, digits, an optional `.` and digits; it is written exactly as given. No exponent, no `+`, no comma |
| `sounds` | one, or one planet sound and one weather sound, of `avalanche`, `desert`, `earthquake`, `europa`, `ice`, `mars`, `mercury`, `meteor`, `moon`, `pluto`, `storm`, `temperate`, `titan`, `venus`, `wind` | the hook left blank | `NashercOnMissionStart()` with `marsSounds();` etc., in the order given: the planet and weather sounds of the stock `missionStdLib.cs` (section 5, `planet_sound` and `weather_sound`). The maps call one (`RACE_WC_Atlanta.cs`: `temperateSounds();`) or two, always one planet sound and one weather sound, in either order (`RACE_WC_Martinsville.cs`: `temperateSounds(); stormSounds();`; `RACE_WC_Sewer.cs`: `earthquakeSounds(); titanSounds();`) |
| `music` | track names, one or more, none twice | the hook left blank | `NashercOnMissionLoad()` with `cdAudioCycle(...)`: names as for `map_script` (section 5), in any case, written as given. The maps: `"CloudBurst", "NewTech", "Mechsoul"` (86 maps), `"CloudBurst", "Terror", "NewTech", "Mechsoul"` (20), `"Terror", "CloudBurst", "NewTech", "Mechsoul"` (10) |

**Example.** The spec

```json
{"kind": "nasherc_map", "author": "Track Maker", "series": "Busch", "file_name": "RACE_BSH_Ridge_Loop",
 "track_name": "Ridge Loop Raceway",
 "checkpoint1": {"x": "-310.241", "y": "-2130.62", "z": "703", "rot": "90"},
 "checkpoint2": {"x": "64.5988", "y": "287.575", "z": "230.064", "rot": "193.84"},
 "sounds": ["temperate", "storm"], "music": ["CloudBurst", "Terror", "NewTech", "Mechsoul"]}
```

gives a script of about 205 lines (the vector `na02_full` is this spec with a download message and a creator of its
own). Its head names the library; then, in the maps' form:

```
// FILENAME: RACE_BSH_Ridge_Loop.cs
//
// TRACK CREATOR: Track Maker
//
// Original NASHERC Racing script created by Com. Sentinal [M.I.B.].
//------------------------------------------------------------------------------

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("NASHERCstdLib.cs");
...
$missionName = "Ridge Loop Raceway"; //Track Name
...
$Series = "Busch";  //Series name
$SeriesAbbreviation = "BSH";  //Series Abbreviation
...
$missionCreator = "Track Maker";
$downloadMessage = "You can download this & other missions made by " @ $missionCreator @ " in the \"MIB Map Packs\" on the MIB Website at www.starsiegemeninblack.cjb.net.";
...
//Checkpoint #1 coordinates
$checkpoint1x = -310.241; //Checkpoint #1 x coordinate
$checkpoint1y = -2130.62;  //Checkpoint #1 y coordinate
$checkpoint1z = 703;  //Checkpoint #1 z coordinate
$checkpoint1rot = 90;  //Checkpoint #1 rotation coordinate (degrees)
...
function NashercOnMissionStart()
{
   temperateSounds();
   stormSounds();
}

function NashercOnMissionLoad()
{
   cdAudioCycle("CloudBurst", "Terror", "NewTech", "Mechsoul");
}

function NashercPlayerOnAdd(%player)
{
   //Blank function
}
...
```

**Refusals** (besides those of section 6): `file_name` missing, with characters other than letters, digits and `_`,
or not `RACE_<abbreviation>_` of its series followed by a track name; `track_name` missing, empty or spaces only; a `series` not one
of the five (the case matters); `mission_creator` empty, or missing while `author` holds `"` or `\`; `"` or `\` in
`track_name`, `mission_creator` or `download_message`; `download_message` empty or spaces only; a checkpoint missing or not an object, a coordinate missing,
given as a JSON number, or not a decimal number written as text (the message names the place, never the value); a
key other than `x`, `y`, `z`, `rot` in a checkpoint; `sounds` not a list of one or two, a sound unknown, in the wrong
case or named twice, two planet sounds or two weather sounds (no map pairs them: every planet sound of
`missionStdLib.cs` sets up its sound on the terrain, every weather sound on `terrainPal`); `music` empty, a track
not plain text or named twice; any other key (there is no lap count: the library fixes 5).
Its only warning is `map_script`'s for a track the stock `cdAudioTracks.cs` does not register (section 5).

| form | source |
|---|---|
| `// FILENAME:`, `// TRACK CREATOR:`, `// Original NASHERC Racing script created by Com. Sentinal [M.I.B.].` | the head of every map (`RACE_WC_Atlanta.cs`) |
| `exec("multiplayerStdLib.cs"); exec("DMstdLib.cs"); exec("NASHERCstdLib.cs");` in that order | all 116 maps on the library |
| `$missionName = "..."; //Track Name`, `$Series = "...";  //Series name`, `$SeriesAbbreviation = "...";  //Series Abbreviation`, `$missionCreator = "...";` after the `exec()` lines, with the comments above them | `NASHERCstdLib.cs`'s own top-level lines, copied into every map (`RACE_WC_Atlanta.cs`) |
| `$downloadMessage = "You can download this & other missions made by " @ $missionCreator @ " ...";` | `NASHERCstdLib.cs`; 101 of the 116 maps |
| the same line with a text of the map's own after `cjb.net.` (`... cjb.net. <text>";`) | the 10 `FartWay` maps (`RACE_BSH_FartWay.cs`: `... cjb.net. And wuts with the sensors? I dunno you tell me =P";`); the library's comment ("if you have any custom message"). A literal `$downloadMessage = "...";` that leaves `$missionCreator` unread is in no map and not offered |
| the two checkpoint blocks, four lines each with their comments | `NASHERCstdLib.cs`; every map (negative and decimal values: `RACE_WC_California.cs`, `-114.6`) |
| the track-building instructions (#1 to #5) and the section heads | `NASHERCstdLib.cs`, as every map copies them (`RACE_WC_Atlanta.cs`'s wording) |
| `function NashercOnMissionStart() { temperateSounds(); }` | every map; the sound functions are stock `missionStdLib.cs`'s |
| `function NashercOnMissionLoad() { cdAudioCycle(...); }` | every map |
| the 13 other hooks, `NashercPlayerOnAdd(%player)` ... `NashercPitRoadOnLeave(%trigger, %vehicleId)`, each with `//Blank function`, and the head "Extra optional functions (for advanced scripters)" | every map; the library defines each the same way, blank, and calls it at its event, so a blank copy changes nothing |
| a hook left blank (`//Blank function`) where no `sounds` or `music` is given | `NASHERCstdLib.cs`'s own `NashercOnMissionStart()` and `NashercOnMissionLoad()` |
| the head's lines on where to save the file and on `$Series` on a dedicated server | this tool's; the place from the NASHERC Racing Fan Pack readme |

**Not offered, and why.**

- **The per-track extras** of the other 61 maps (teleport, kill and fall triggers, a turning gate, a comet,
  `NashercSetExtraAllowedItems()` with a sensor ban): code each map wrote for itself, under the authors' own head
  "Extra Scripting for this track only / This is not needed to make a custom NASHERC RaceTrack". The hooks are in the
  script, blank, for a scripter to fill.
- **Phoenix** (`RACE_<abbreviation>_Phoenix.cs`, 5 maps of about 2,900 lines): a race of its own built on the
  library, with five checkpoints placed at random at each mission, its own `vehicle::onAdd()` and checkpoint and finish
  triggers. Not a set of values.
- **A third checkpoint, or a lap count other than 5**: the library has the trigger classes `checkpoint1` and
  `checkpoint2` only and counts 5 laps in its `finishline` trigger; neither is a value a map sets.
- **`$healRate`, `$ammoRate`, `$padWaitTime`, `$zenWaitTime`**: the library sets them, but the `ZenAll` pads the
  instructions ask for use `multiplayerStdLib.cs`'s fixed values and read none of them; no map sets them.
- **The race state** (`$racing`, `$countdown`, `$winner`, `$leader1` ...) and the start gates' ids: the library's
  own, set and changed as the race runs.
- **The older NASHERC maps** (about 60 `RACE_*.cs` of the earlier packs, each with the whole race in the map and only
  `exec("multiplayerStdLib.cs");`): one copy of the race code per map, not a set of values.
- **A server config of its own**: the packs' `Server_NASHERC_<abbreviation>.cs` are ordinary configs (10 players, no
  time limit, the `RACE_` maps as stages, the series' allow lists in `setAllowedItems()`); a `server_config`
  (section 4) with `"max_players": 10`, `"time_limit": 0`, `"custom_maps_ok": true`, `"items_form":
  "set_allowed_items"` and the series' ids writes settings of the same kind.
<!-- ==== kind nasherc_map: end ==== -->

<!-- ==== kind hunter_map: start ==== -->
## 20. `hunter_map`: Hunter and Team Hunter

**What it is.** The map script of a Hunter map: every vehicle that dies drops a flag, and players score by carrying
flags through the Nexus in the middle of the map; the more flags carried, the more each is worth. Team Hunter is the
same with teams. The mode is dun_Starscaper's port of the Tribes 2 game type ("Game type imported from Tribes 2").
The mode itself, and what its `.mis` must hold: [`mods/HUNTER.md`](mods/HUNTER.md).

**What the script needs.** The community library `HunterStdLib.cs` by dun_Starscaper ("Code by dun_Starscaper",
"Last modified 08/13/2005"; it has no version line, so the script's head names it by its first header line, "Hunter &
Team Hunter"), shipped in `hunter.zip` with six maps, their missions, two server configs (`Server_Hunt_FFA.cs`,
`Server_Hunt_Team_Hoard.cs`) and `Hunter_Readme.txt`. It goes in the game's `multiplayer` folder beside the maps; the
zip has no folders, so you sort its files yourself ([`mods/HUNTER.md`](mods/HUNTER.md), "The files"). The library itself runs
`exec("trigonometryStdLib.cs");` (its line 30), which `hunter.zip` does not ship: that is `TrigonometryStdLib.cs`
"(version 2.1)" by Com. Sentinal [M.I.B.] (the M.I.B. Map Pack v6 and `TrigonometryStdLib.zip`; the same text with LF
line ends is in cmd276's mapping tool kits; a copy without a version is in MIB_MapPack5). Neither file is included
with the generated script; its head names both, with the sha256 of the copy the kind was built against. The whole game
is in the library, `onMissionStart()` included: the map gives values and the stock callbacks only.

**Do not build on `HUNT_Broadside.mis`.** It has neither the `Nexus` nor the `Templates` group, so there are no flags to
drop and no place to score. This section cites `HUNT_Broadside.cs` for the form of its script only, which is sound. Take
the `.mis` of one of the other five maps as your model.

**The spec** (besides the common keys of section 3; `"kind": "hunter_map"`):

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `HUNT_` (any case) with a name after it | required | `$missionName`, and the file name of the `.cs` and the `.mis`. Every map of `hunter.zip` and both its configs use the prefix, and the tool keeps it. The library shows the name in the rules text of the Game Info tab |
| `greed_enabled` | true/false | false | `$GreedEnabled`: greed mode, in which a player cannot score with fewer than `$GreedAmt` (5) flags. Always written, before the `exec()` lines, as all six maps do: the library sets it only when it is empty (`if($GreedEnabled == "")`), and a server keeps its globals from one mission to the next, so a map that left it out would play in the previous map's mode. A server config's `$server::GreedMode` overrides it (the library's own comment, quoted in the head) |
| `hoard_enabled` | true/false | false | `$HoardEnabled`: hoard mode, a period near the end of a timed match "when nobody can score" (the library's rules text; from `$HoardStart` = 600 to `$HoardEnd` = 240 seconds before the end). Always written, as above; `$server::HoardMode` overrides it (`Server_Hunt_Team_Hoard.cs`: "Force all maps to be played in hoard mode, ignoring their settings") |
| `teams` | list of `red`, `blue`, `yellow`, `purple`, two or more (three are accepted; no Hunter map has three) | all four | the `$server::AllowTeam...` lines. Every Hunter map lets the Create Game menu offer team play (`AllowTeamPlay = true`), and the maps allow four teams (four maps) or two (`HUNT_Broadside.cs`: red and blue; `HUNT_Circular_Logic.cs`: blue and purple). With fewer than four the `$server::disableTeam...` lines are written too, each the opposite of its `AllowTeam`, with `HUNT_Broadside.cs`'s two comments |
| `planet_sound` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus` | required | `temperateSounds();` etc., the stock `missionStdLib.cs` functions, in `onMissionLoad()`: every Hunter map calls one there (temperate 2, titan 2, pluto 1, ice 1), since the library has its own `onMissionStart()` (the stock maps call them in `onMissionStart()`) |
| `music` | list of track names, one or more | required | `cdAudioCycle(...)` in `onMissionLoad()`; the Hunter maps name 3 or 4. The names of the stock `cdAudioTracks.cs`, in any case, as `map_script` |
| `pads` | `{"heal_rate", "ammo_rate", "pad_wait_time", "zen_wait_time"}`, all four, each 0-999999 | not written | the four values of `HUNT_Heavens_Peak.cs` (100, 3, 45, 90 there) with its comments, and the six pad functions it copies from stock `DM_Heavens_Peak.cs` (heal, ammo and all-in-one pads: triggers of script class `ZenHeal`, `ZenAmmo`, `ZenAll`). **Your `.mis` needs triggers of those classes**, or the six functions are never called; with `pads` the script's head says so. `HUNT_Heavens_Peak.mis` itself has none: its pads are the coloured ones (`RedZen`, `YellowZen`, `BlueHeal`, `BlueAmmo`, `PurpleHeal`, `PurpleAmmo`). All three pads heal and reload by `heal_rate` and `ammo_rate` and recharge after `pad_wait_time`, as those functions are written (`ZenAll` too). None of them reads `zen_wait_time`: `$zenWaitTime` is the recharge time the library's rules text shows on the Game Info tab, and the one the coloured team Zen pads of the stock `multiplayerStdLib.cs` use (`YellowZen`, `BlueZen`, `RedZen`, `PurpleZen`). The values are written after the two `exec()` lines: the stock `multiplayerStdLib.cs` sets `$padWaitTime = 40;` and `$zenWaitTime = 70;` when it is run (1.004 lines 701-702), so `HUNT_Heavens_Peak.cs` and `HUNT_Cold_Titan_Night.cs`, which set 45 and 90 above the `exec()` lines, run with 40 and 70. The library's rules text, made when it is run, shows `$zenWaitTime`'s value from before; it is made again when a player joins an empty server |

Fixed, as in all six maps: `setDefaultMissionOptions()` with `$server::TeamPlay = false;`,
`$server::AllowDeathmatch = true;`, `$server::AllowTeamPlay = true;`; the order `exec("multiplayerStdLib.cs");` then
`exec("HunterStdLib.cs");` (the stock library defines `vehicle::onDestroyed` and `player::onRemove`, which would
replace the Hunter library's if it were run second). On a dedicated server the config's `$server::TeamPlay` picks
Hunter or Team Hunter (section 5: a dedicated server does not run `setDefaultMissionOptions()`); the head says so.

**Example.** The spec

```json
{"kind": "hunter_map", "author": "me", "mission_name": "HUNT_My_Map", "planet_sound": "pluto",
 "music": ["Purge", "Newtech", "SS4", "SS3"]}
```

gives, after the head (the four standard lines; where to save it; the two libraries with their sha256; the dedicated
server note; with `pads`, that the `.mis` needs their triggers; and the library's own lines 14-16 and 18-27, each block
under `// HunterStdLib.cs says:`, which tell what the switches do and what the `.mis` must hold):

```
$missionName = "HUNT_My_Map";

$GreedEnabled = false;      //Whether game run under greed mode
$HoardEnabled = false;      //Whether game run under hoard mode

exec("multiplayerStdLib.cs");
exec("HunterStdLib.cs");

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
   plutoSounds();
   cdAudioCycle("Purge", "Newtech", "SS4", "SS3");
}
```

which is `HUNT_Fear_in_Isolation.cs` with another name. The test vectors are `hu01`-`hu04` (builds: the required keys
only, every key on retail 1.000, CR LF with two teams, the pads) and `hur01`-`hur07` (refusals).

**Refusals.** `mission_name`, `planet_sound` or `music` missing; a name with characters other than letters, digits and
`_`, not starting `HUNT_`, or `HUNT_` with nothing after it; `greed_enabled` or `hoard_enabled` neither true nor false; fewer than two teams, a colour
twice or unknown (DM_Template.cs: "All TDM's must include at least 2 teams", since every Hunter map may be played as
Team Hunter); an unknown sound, a track that is not plain text, an empty `music`; `pads` not an object, a pad value missing, not whole or out
of range, an unknown pad key; a key of another kind (`game_type`, `weather_sound`, `disable_teams`, ...). Its only
warning is `map_script`'s for a track the stock `cdAudioTracks.cs` does not register (section 5).

**Forms and their sources.**

| form | source |
|---|---|
| `$missionName = "HUNT_...";` | all six Hunter maps (dun_Starscaper) |
| `$GreedEnabled = false;      //Whether game run under greed mode` and the `$HoardEnabled` line, before the `exec()` lines | all six Hunter maps (`HUNT_Broadside.cs`) |
| `exec("multiplayerStdLib.cs");` `exec("HunterStdLib.cs");` | all six Hunter maps |
| `setDefaultMissionOptions()` with `TeamPlay = false`, `AllowDeathmatch = true`, `AllowTeamPlay = true` and the four `AllowTeam...` lines | all six Hunter maps |
| `// what can the client choose for a team` and `// what can the server admin choose for available teams` with the `disableTeam...` lines | `HUNT_Broadside.cs` (red and blue), `HUNT_Circular_Logic.cs` (blue and purple) |
| `function onMissionLoad() { <planet>Sounds(); cdAudioCycle(...); }` | five of the six Hunter maps in this order (`HUNT_Broadside.cs`, `HUNT_Fear_in_Isolation.cs`); `HUNT_Heavens_Peak.cs` puts the music first |
| `$healRate = 100;            //Amount of healing per pad tick` and the three other pad lines | `HUNT_Heavens_Peak.cs` lines 8-11 (also `HUNT_Cold_Titan_Night.cs`), written after the `exec()` lines instead of before them, where the stock library overwrote two of them |
| the six `ZenHeal`/`ZenAmmo`/`ZenAll` `::trigger::onEnter` and `onContact` functions | `HUNT_Heavens_Peak.cs`, copied from stock `DM_Heavens_Peak.cs` (Chupie Doll & Youth in Asia) |
| the lines under `// HunterStdLib.cs says:` | `HunterStdLib.cs` lines 14-16 and 18-27, quoted whole |
| the other head lines (what to save, the libraries, the dedicated server note, with `pads` the line on the triggers) | this tool's |

**Not offered, and why.**

- **The library's own values** (`$HoardAmt`, `$YardSize`, `$YardTime`, `$GreedAmt`, `$HoardStart`, `$HoardEnd`,
  `$KillPts`, the `$Camp...` values, the sound names): no Hunter map sets them, and `Hunter_Readme.txt` says they are
  "located at the top of HunterStdLib.cs ... feel free to fiddle", i.e. in the library. Set before the library's
  `exec()` they would be overwritten by it in any case (it sets each one when it is run).
- **`$stealthDetect`**: the library's switch for M.I.B. stealth detection has no effect as written (its two tests read
  `%player`, which those functions never set: lines 59 and 84).
- **A weather sound** and **`$server::HudMapViewOffsetX/Y`**: no Hunter map has a weather sound;
  `HUNT_Heavens_Peak.cs`'s map offset is that of its stock terrain (`DM_Heavens_Peak.cs`), a value per terrain.
- **The code of the other three maps**: `HUNT_Cold_Titan_Night.cs` (its own `setNexus()`, and the stock map's turret
  code), `HUNT_Circular_Logic.cs` (pads that capture turrets) and `HUNT_Requiem_for_Gen_Lanz.cs` (its own rules text,
  the stock map's transporters and balls) carry code for their terrains or changes to the game: custom per map.
- **An `onMissionStart()`** or any other callback the library defines (`player::onAdd`, `vehicle::onAdd`,
  `vehicle::onDestroyed`, `onMissionEnd`, `initScoreBoard`, `setRules`, `setNexus`, ...): a map's would replace the
  library's.
- **The `.mis`**: not made here; what it must hold is the library's own list, quoted in the head.
<!-- ==== kind hunter_map: end ==== -->

<!-- ==== kind campaign_definition: start ==== -->
## 21. `campaign_definition`: a single-player campaign's definition file

**What it is.** `campaign.cs`, the file that defines a single-player campaign: its name, the mission it starts on, its
date, the player's team, race and tech level, its cinematics, and the pilot and planet inventory scripts it runs. It is
not a mission: each mission is a file of its own, whose frame `campaign_mission` writes (section 24).

**What it needs.** No community library. The file goes into the campaign's own folder, `campaign\<Folder>\` in the
game's folder (the stock campaigns are `campaign\Human\` and `campaign\Cybrid (Advanced)\`; dun_Starscaper's
Post-Prometheus installs as `campaign\Post-Prometheus\`); the NEW GAME screen's campaign list names a campaign by that
folder, not by the block's `name` [R, retail 1.000]. The game wants exactly one `Campaign` object in it (with none, the
exe makes `Campaign campaignInfo { usePlanetInv = true; };`); the tool writes one. Beside it go the missions, each
`<name>.cs` with `<name>.mis`, as in the stock folders: the first one named by `curMission`, each next one by the
`nextMission` field of the previous mission's `MissionBriefInfo` block. The pilot and inventory scripts the file runs
by default, `DatPilot_hu.cs` and `hu_planet_init.cs`, are the stock Human campaign's and are in every install's
`scripts.vol`.

**The form.** The five campaigns known (the stock Human and Cybrid (Advanced) campaigns; Post-Prometheus by
dun_Starscaper; Haunts and Traces of the Ghost SS Expansion by Mercurial and ShatteredStar), and the community's edited
copies of the stock files, are the same three forms with values (the mod loaders' copies add logic; see "Not offered"),
and the tool writes them in the stock layout:

```
Campaign campaignInfo
{
   name = "...";
   ...
};

exec("<pilot data file>");

function campaignInitInventories()
{
exec("<planet init file>");
}
```

Above it the script has the four head lines, a note on where the file goes, and Dynamix's own comment block that both
stock files carry over the block (each field with Dynamix's description of it).

**The spec keys** (besides `kind`, `author`, `exe`, `line_end`; the two builds take the same file):

| key | value | default | writes, and the source |
|---|---|---|---|
| `name` | text, printable ASCII, no `"` or `\` | required (the key; its text may be empty, with a warning) | `name = "...";`, the campaign's name ("string: name of the campaign", the stock head). Empty is the stock training folder's form (`name = "";`): written, with a warning. Written as plain text, as Post-Prometheus does (`name = "Post-Prometheus (Alliance)";`); the stock campaigns name a string tag (`*IDCMP_NAME_HUMAN`), which needs a strings file (see "Not offered") |
| `use_planet_inv` | true/false | true | `usePlanetInv = true;` ("bool: otherwise, infinite amounts of all components"). All five campaigns write `true`; the stock training folder's `campaign.cs` writes `false` |
| `scan_x` | a file name ending `.ddb` (any case), with `\` between folders, or empty | `"scanX.ddb"` | `scanX = "...";` ("string: scanX file to use"), the compiled news file. Stock, Post-Prometheus and Traces write `"scanX.ddb"`; Haunts writes a path, `"campaign\\haunts\\scanX.ddb"`; the NOVA client pack's copy of the stock Human file (PlagueDog) writes `".\\campaign\\Human\\scanX.ddb"`. Give one `\` between folders: the tool writes `\\` inside the quotes. Empty is the stock training folder's form (`scanX = "";`): written, with a warning, since every campaign names its file |
| `flush_old_news` | true/false | false | the two lines `scanXFlush();` and `encyclopediaFlush();` above the block (new in version 1.3). They take the news and the timeline of a campaign played before out of the game's memory: see "The news of another campaign" below |
| `encyclopedia` | as `scan_x` | `"encyclopedia.ddb"` | `encyclopedia = "...";` ("string: encyclopedia to use"); Haunts: `"campaign\\haunts\\encyclopedia.ddb"`. Empty as for `scan_x` (training: `encyclopedia = "";`), with a warning |
| `cur_mission` | letters, digits and `_` | required | `curMission = "...";` ("string: mission to start on the campaign"): the first mission's file name without `.cs` or `.mis` (stock `"ha0"`, `"CA0"`; Post-Prometheus `"aa1"`; Haunts `"GL0"`; Traces `"TA0"`) |
| `cur_date` | whole number, 0 to 99999999 | required | `curDate = ...;`, the campaign's date at its start. Stock Human writes 8 digits, `28281002` (Dynamix's December 1998 Players Council copy wrote it `2828.1002`), stock Cybrid (Advanced) 7, `3583860`. Dynamix's two `scanX.cs` files say of the news dates: Human, "use 8-digt number for the date. A decimal will be automatically placed into the date after the 4th digit"; Cybrid (Advanced), "use 7-digit number for the date. A decimal will be automatically placed into the date after the 3rd digit". Fewer than 7 digits is written with a warning. The upper bound is 8 digits; the lower bound 0 and whole numbers only (training writes `9999.0`) are the tool's own choice |
| `player_team` | `yellow`, `blue`, `red`, `purple` | `yellow` | `playerTeam = *IDSTR_TEAM_YELLOW;` ("string: team of the player", the four tags the stock head lists). All five campaigns write yellow, and their missions are written for it (stock missions: `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED);`; Post-Prometheus's library: "Thumper functions assume Yellow Team is friendly"). Another team is written, with a warning |
| `player_race` | `human_imperial`, `human_rebel`, `cybrid` | `human_rebel` | `playerRace = *IDSTR_RACE_HUMAN_REBEL;` ("string: race of player", the three tags the stock head lists). Stock Human writes `HUMAN_REBEL`, Cybrid (Advanced) `CYBRID`, Post-Prometheus and Traces `HUMAN_IMPERIAL`. `cybrid` with `pilot_file` or `inventory_file` left at the Human default is written with a warning: the stock Cybrid (Advanced) campaign runs `DatPilot_cy.cs` and `cy_planet_init.cs` |
| `tech_level` | whole number, 1 to 10 | 3 | `techLevel = 3;` ("int: current tech level access for the player"). Both stock campaigns start at 3, and stock `missionStdLib.cs`'s rewards raise it step by step to 10 (`campaignInfo.techlevel=10;`); the stock components' tech levels go up to 10. Post-Prometheus starts at 9, Haunts at 10, Traces at 5. The lower bound 1 is the tool's own choice |
| `cinematic_rec` | a file name alone ending `.rec`, or empty | `""` | `cinematicRec = "...";` ("string: in game <*.rec> cinematic to be played"): stock `"cinHA.rec"`, `"cinCA.rec"`. Empty is Traces' form (`cinematicRec = "";`) |
| `cinematic_smk` | a file name alone ending `.smk`, or empty | not written | `cinematicSmk = "...";` ("string: in game <*.smk> cinematic to be played"). No shipped campaign writes it; Dynamix's 1998 Players Council copies of the Human `campaign.cs` do (`cinematicSmk = "mission1.smk";`, later `"mission.smk"`), and the stock training folder's writes `cinematicSmk = "";` |
| `campaign_end_smk` | a file name alone ending `.smk`, or empty | `""` | `campaignEndSmk = "...";` ("string: in game <*.smk> cinematic to be played at campaign end"): stock `"human_finale.smk"`, `"cybrid_finale.smk"`. Empty is Post-Prometheus's form |
| `pilot_file` | a file name ending `.cs`, with `\` between folders | `"DatPilot_hu.cs"` | `exec("...");` after the block: the campaign's pilot data. Stock `DatPilot_hu.cs` (Human; Traces too), `DatPilot_cy.cs` (Cybrid); Post-Prometheus `exec("campaign\\Post-Prometheus\\DatPilot_pp.cs");` |
| `inventory_file` | as `pilot_file` | `"hu_planet_init.cs"` | `exec("...");` inside `function campaignInitInventories()`: the planet inventories. Stock `hu_planet_init.cs`, `cy_planet_init.cs`; Post-Prometheus `campaign\\Post-Prometheus\\pp_planet_init.cs`; Traces `QSS_Traces_inventory.cs` |

Every default but the cinematics is the stock Human campaign's value, whatever the race (a Cybrid player gets a
warning, above). The stock pilot and inventory files are written
for the stock missions: a campaign of its own that names them gets the stock pilots and the stock planets' inventories
(Traces keeps the stock pilot file and runs its own inventory file). A file name with folders is written as the
corpus writes it, relative to the game's folder (a leading `.\` too, as the NOVA copy above); no campaign of the
corpus names the folder above (`..`), and the tool refuses it. A bare name is looked up as the stock names are.

**Example.** The spec

```
{"kind": "campaign_definition", "author": "me", "name": "My Campaign", "cur_mission": "mc1", "cur_date": 28300101}
```

gives, after the head, the note and Dynamix's comment block:

```
Campaign campaignInfo
{
   name = "My Campaign";
   usePlanetInv = true;
   scanX = "scanX.ddb";
   encyclopedia = "encyclopedia.ddb";
   curMission = "mc1";
   curDate = 28300101;
   playerTeam = *IDSTR_TEAM_YELLOW;
   playerRace = *IDSTR_RACE_HUMAN_REBEL;
   techLevel = 3;
   cinematicRec = "";
   campaignEndSmk = "";
};

//------------------------------------------------------------------------------

exec("DatPilot_hu.cs");

function campaignInitInventories()
{
exec("hu_planet_init.cs");
}
```

**The news of another campaign.** (By reading, not by a test.) A campaign's news can stay in the game's memory. It does when the
campaign ends without a film (`campaign_end_smk` empty), or when the player goes to the main menu from the debriefing. A campaign
started after it in the same session then shows that news instead of its own.

With `"flush_old_news": true` the script first clears it. This is a proposal: no known `campaign.cs` has the two lines. They do
not help a saved game, since loading one does not run `campaign.cs`.

**Refusals.** `name`, `cur_mission` or `cur_date` missing; a key the block does not have (`nextMission`: the `Campaign`
block has no such field, the next mission is named in each mission's `MissionBriefInfo` block); text that is not
printable ASCII on one line, or holds `"` (and `\` outside the file keys); an empty `cur_mission`, one ending in `.cs`
or `.mis`, or with characters other than letters, digits and `_`; `cur_date` not a whole number from 0 to 99999999;
`tech_level` not from 1 to 10; a team or race not in the lists (or in the wrong case); `use_planet_inv` or `flush_old_news` not true or
false; an empty `pilot_file` or `inventory_file` (`exec()` runs the file it names; `scan_x`, `encyclopedia` and the
cinematics may be empty); a file key that does not end with its suffix (`.ddb`, `.rec`, `.smk`, `.cs`), or is only
the suffix (`.ddb`), holds `/` or another character than letters, digits, space and `_ . - ( )`, has two `\` in a row
(the tool doubles each one itself), starts or ends with `\` or a space, has a name between `\` that is empty, starts
or ends with a space, or is `..` (or `.` past the first); a cinematic with a folder or a space in it.

**Warnings** (the script is still written): an empty or all-space `name`, an empty `scan_x` or `encyclopedia` (only the
training folder's `campaign.cs` writes them so); `cur_date` of fewer than 7 digits (both stock `scanX.cs` comments
above); a `player_team` other than yellow; `player_race` `cybrid` with the Human pilot or inventory file.

**The forms, with their sources:**

| form | source |
|---|---|
| the comment lines saying where the file goes | this tool's own, from the stock campaign folders |
| the comment block over the block (each field's description) | stock `campaign\Human\campaign.cs` and `campaign\Cybrid (Advanced)\campaign.cs`, as they have it (their trailing spaces left out) |
| `scanXFlush();`, `encyclopediaFlush();` | `Mods\German.cs` of the community's SSPDEV pack (Dynamix, Jenetrix, PlagueDog), which loads other news after them; to write them into a `campaign.cs` is this tool's proposal |
| `Campaign campaignInfo { ... };`, the fields in that order | stock `campaign\Human\campaign.cs` (Cybrid (Advanced) the same) |
| `name = "...";` as plain text | Post-Prometheus's `campaign.cs` (dun_Starscaper) |
| `usePlanetInv = false;` | stock `training\campaign.cs` |
| `scanX` and `encyclopedia` with folders, `"campaign\\haunts\\scanX.ddb"` | Haunts' `campaign.cs` (Mercurial, ShatteredStar) |
| a path with a leading `.\`, `".\\campaign\\Human\\scanX.ddb"` | the NOVA client pack's copy of stock `campaign\Human\campaign.cs` (PlagueDog's Memstar repository) |
| `name = "";`, `scanX = "";`, `encyclopedia = "";` (with a warning) | stock `training\campaign.cs` |
| `playerTeam`, `playerRace` tags | the stock head's lists; stock Human, Cybrid (Advanced), Post-Prometheus |
| `cinematicRec = "";` | Traces' `campaign.cs` (Mercurial, ShatteredStar) |
| `cinematicSmk = "...";` between `cinematicRec` and `campaignEndSmk` | Dynamix's Players Council copies of `campaign\Human\campaign.cs` (1998); stock `training\campaign.cs` |
| `campaignEndSmk = "";` | Post-Prometheus's `campaign.cs` |
| `exec("DatPilot_hu.cs");` after the block | stock `campaign\Human\campaign.cs` |
| `exec("campaign\\Post-Prometheus\\DatPilot_pp.cs");` (folders) | Post-Prometheus's `campaign.cs` |
| `function campaignInitInventories() { exec("hu_planet_init.cs"); }`, its line not indented | stock `campaign\Human\campaign.cs` |

**Not offered, and why.**
- **Finished missions.** `campaign_mission` (section 24) writes a mission's briefing, objectives and fixed functions; the rest
  of every stock and community campaign mission is code of its own. Each of
  the 35 stock missions sets its actors up in its own `onSPClientInit()` (14 to 75 more functions, 317 to 1385 lines,
  paths into its own `.mis`) and ends through a function of its own (stock `win()` is called by none of them but
  `HE2.cs`); Post-Prometheus's missions start in their own `onMissionStart()` on top of its library; the Ghost SS
  Expansion's missions give their own sequence functions and replace the library's callbacks. That expansion's library does turn
  "destroy N of these" into a value (`$Sim::count1goal = 4;` and `.DFlag = "count1"` on each target). But it needs the whole
  expansion around it, so it is of no use to a campaign on a stock install.
- **A name by string tag** (`name = *IDCMP_NAME_HUMAN;`): a tag shows as blank text unless a strings file the game
  loads defines it, and this tool writes no strings file. Plain text works, as Post-Prometheus shows.
- **Other races** (Haunts' `*IDSTR_RACE_HUMAN_GHOST`): defined by that expansion's strings, not by the game.
- **The training folder's `campaign.cs`**: a `Campaign` block with empty values and one `TrainingMission` block per
  lesson, for the game's own `training\` folder only.
- **The mod loaders' `campaign.cs`**: community packs pick a `Campaign` block per language in a loop over the loaded
  mods, or call a mod loader's function after the pilot file; that is logic of their own, not values.
- **The news and encyclopedia files themselves**: they are kinds of their own, `campaign_news` (section 22) and
  `campaign_timeline` (section 23). `scanX` and `encyclopedia` name compiled `.ddb` files, which those two scripts make in
  the game. Post-Prometheus ships only the `.ddb`.
- **The pilot and inventory scripts**: a campaign of its own may ship its own (`DatPilot_pp.cs`, `pp_planet_init.cs`);
  their forms are data blocks and the inventory commands, not made here.
<!-- ==== kind campaign_definition: end ==== -->

<!-- ==== kind campaign_news: start ==== -->
## 22. `campaign_news`: a campaign's news

**What it is.** The file `scanX.cs` of a single-player campaign. It holds the news the player reads between the
missions. The game has a file like it for each of its own two campaigns.

This kind is new in version 1.3. What it writes was not run in the game.

### Words used here

| word | what it means |
|---|---|
| campaign folder | the folder of one campaign, `campaign\<Folder>\` in the game's folder. The game's own are `campaign\Human\` and `campaign\Cybrid (Advanced)\` |
| ticker | the line of headlines on the campaign screen |
| OmniWeb | the campaign's screen with the news in full (its Scannex button) and the War Timeline (its button of that name) |
| Scannex | the game's name for the news. The file is called `scanX` after it |
| `.ddb` file | the finished news file the game reads. Your script makes it |
| block | one entry of the script, from its first line to `};` |

### Example

The spec:

```json
{"kind": "campaign_news", "author": "me", "folder": "My Campaign",
 "news": [{"date": 28300105, "source": "news_net", "ticker": "Freighter reaches Earth.",
           "text": "A freighter reached Nova Alexandria this morning."}]}
```

gives, after the head:

```
ScanXEntry aa1
{
   shortTxt = "Freighter reaches Earth.";
   longTxt = "NEWS NET:\nA freighter reached Nova Alexandria this morning.";
   date = 28300105;
   type = IDSTR_SCANX_NEWSNET;
};

 scanxWrite("campaign\\My Campaign\\ScanX.ddb");
```

Each item of `news` becomes one block, in the order of your list. The last line makes the `.ddb` file.

### From the script to the game

**The game does not read `scanX.cs`.** It reads `ScanX.ddb`, and the script makes that file when it is run once. **These
steps are a proposal.** They follow from the forms of the scripts, and nobody has tried them in the game for this manual.

1. Build the script with the name `scanX.cs` and put it into the campaign folder.
2. Start the game. It finds new files only when it starts.
3. At the main menu, before you open any campaign, turn the console on: click the small white mark under the version
   number. Press `~` to open it.
4. Type `exec("campaign\\My Campaign\\scanX.cs");` with your folder's name, and press Enter. The script's head has the
   line ready to copy.
5. Look for `ScanX.ddb` in the campaign folder, and close the game.

If the campaign has a timeline too (section 23), start the game again before you make its `.ddb`.

**Make one `.ddb` file in each start of the game, never two.** By reading, not by a test: after the first one the game still looks for entries it has already
thrown away, so a second one may come out wrong or stop the game. The same goes for the files of another campaign.

The campaign's `campaign.cs` names the `.ddb` file. In `campaign_definition` (section 21) that is the key `scan_x`. **Write it
with the folder:**

`"scan_x": "campaign\\My Campaign\\scanX.ddb"`

Do not leave it at the default, the name alone. Where an install's search path lists the game's own campaign folders, the
name alone may open the news of the Human campaign. (By reading, not by a test. Haunts writes its folder too.)

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). `exe` changes nothing here.

| key | value | default |
|---|---|---|
| `folder` | the campaign folder's name alone: letters, digits, spaces and `_ - ( )`, 1 to 31 characters | required |
| `news` | a list of at least one item | required |

Each item:

| key | value | default |
|---|---|---|
| `date` | a whole number, 0 to 99999999 | required |
| `source` | who the news is from: one of the 16 names below | required |
| `ticker` | the headline: one line, 1 to 215 characters | required |
| `text` | the news itself; `\n` in the JSON is a line break | required |
| `signed` | the first line of the news, such as `"NEWS NET (Mars):"`; `""` for none | the source's own line |

**Texts** are plain ASCII: no tab and no accented letter. Quotes and `\` are allowed; the tool writes them as the
script needs them. A long text is cut into pieces of at most 90 characters, joined with `@`, as Dynamix's files are.

**Do not repeat the sender's line in `text`.** The tool writes it: see `signed`. A text copied from one of Dynamix's files has
it already, so take it out, or write `"signed": ""`.

### The date

Write the year and four digits more, without the point. Campaigns with a human player use 8 digits: `28300105` is shown
as `2830.0105`. Campaigns with a Cybrid player use 7: `3583858` is shown as `358.3858`.

**Which news a player sees** (by reading, not by a test):

- **The OmniWeb's list** holds everything dated up to the campaign's present date. It opens at the last date the player saw;
  the older news stands above.
- **The ticker** shows only what is new: from the last date up to the present one.

The present date is the campaign's start date (`cur_date`, section 21) before the first mission. After each mission it is the
date that mission ended on (`dateOnMissionEnd` in its script).

**So date the news for mission 3 between the end of mission 1 and the end of mission 2.** Both ends count: an item dated on the
very day mission 1 ends is in the ticker before mission 2, and once more before mission 3.

**Date at least one item at or before the campaign's start.** With none, the game looks for an entry in front of the list (by
reading, not by a test). Every known campaign has some. This kind does not know the start date and cannot check it;
`campaign_folder` (section 25) does, and it checks the digits of the dates too.

### The 16 sources

The source says who sends the news. The game has a name and a pair of pictures for each; how it picks the picture is not
known. The last column is the first line the tool writes when
`signed` is left out: the one Dynamix's two news files write most for that source.

| `source` | the name the game has for it | first line |
|---|---|---|
| `news_net` | News Net | `NEWS NET:` |
| `mars_rebel` | Mars Rebel | `VOICE OF FREE MARS:` |
| `cybrid` | Cybrid | `<EXEMPLAR SECT>:` |
| `alliance` | Alliance | `VOICE OF THE ALLIANCE:` |
| `inquisitor` | Inquisitor Sect | `<INQUISITOR SECT>:` |
| `machinator` | Machinator Sect | `<MACHINATOR SECT>:` |
| `melanie` | Melanie | `MELANIE:` |
| `imperial_navy` | Imperial Navy | `IMPERIAL NAVY:` |
| `orbital_guard` | Orbital Guard | `ORBITAL GUARD:` |
| `venus_rebel` | Venus Rebel | `UMBRAL THORN:` |
| `police` | Police | `IMPERIAL POLICE (Mars):` |
| `provocateur` | Provocateur Sect | `<PROVOCATEUR SECT>:` |
| `dystopian` | Dystopian Sno-men | `DYSTOPIAN SNO-MEN:` |
| `cardinal_spear` | Cardinal Spear | `CARDINAL SPEAR:` |
| `caanon` | Caanon | `ICEHAWK:` |
| `harabec` | Harabec | `PHOENIX:` |

- **`police` names Mars.** For another place write your own, such as `"signed": "IMPERIAL POLICE (Titan):"`.
- In the Human campaign Cybrid news often opens with `<cybrid transmission>:` instead.
- The stock Cybrid campaign starts each text with two spaces after that first line. Put them into `text` if you want them.

### Refusals

| refused | why |
|---|---|
| no `folder`, no `news`, an empty list, an item without `date`, `source`, `ticker` or `text` | each is needed |
| a key that is not listed above | a misspelt key would be ignored without a word |
| a folder name with other characters, with a path, over 31 characters, or with a space at either end | the set and the limit are this tool's own |
| the folders `Human` and `Cybrid (Advanced)`, in any case | your file would replace the game's own |
| a name Windows keeps for devices (`con`, `nul`, `com1`, ...) | no folder can have it |
| a date that is not a whole number from 0 to 99999999 | the game stores a whole number; write no point |
| an empty text, or one of spaces only | no news of the known campaigns is empty |
| a line break in `ticker` or `signed` | each is one line; the tool writes the break after `signed` |
| a ticker over 215 characters, a text over 1481 with its first line | the longest that ever shipped; the game's own limit is not known |

### Warnings

The script is still written.

- The folder's name is over 17 characters. No longer one ever shipped.
- A ticker over 75 characters. No English headline that shipped is longer.
- A text over 524 characters with its first line. No news of the stock campaigns is longer.
- A text that begins with the very line the tool puts before it. The news would have it twice.
- A date of fewer than 7 digits. It is given once, for the first such item.
- Dates of 7 and of 8 digits in one list. A digit may be missing, and the item would come before all others.
- Two items with the same date. The game sorts by date, and which of the two comes first is not sure.
- More than 178 items. The largest file that shipped, the stock Human one, has 178.

### Not offered

- **Accented letters and tabs.** Dynamix's French and German files have them. This tool writes ASCII only.
- **Senders of your own.** dun_Starscaper tried three for Post-Prometheus and noted "dont work yet" in his file.
- **The `.ddb` file itself.** Only the game makes it.
- **Notes between the blocks**, such as Dynamix's `//HA1 entries`. The spec does not know your missions.

<details>
<summary>Where each form comes from</summary>

Read for this kind: 12 news files with 1200 blocks. They are the two stock ones, five of Dynamix's 1998/99 copies, the French
and German sets, and Maestro's news of Traces. Every block has the same four fields in the same order.

| form | source |
|---|---|
| `ScanXEntry aa1` and its block, the fields and their order | stock `campaign\Human\scanX.cs` |
| 11 spaces and `@ "` before each further piece of `longTxt` | the same file |
| the same for a ticker over 90 characters | `longTxt`'s form; no news file cuts a ticker (the longest stands in one piece) |
| `\n`, `\"` and `\\` in a text | the same file |
| the bare constant after `type =` | all 1200 blocks; the 16 are defined in stock `Gui.Strings.cs` |
| the first line, then `\n` | 293 of the 297 news of the two stock files have such a line |
| ` scanxWrite("campaign\\<Folder>\\ScanX.ddb");`, with its leading space | the last line of stock `campaign\Human\scanX.cs` |
| `exec("campaign\\<Folder>\\scanX.cs");` in the head | the form of Post-Prometheus's `campaign.cs` for a file in its folder; for a `scanX.cs`, in no known script |

- The longest ticker of 215 characters is in the French Human file, the longest text of 1481 in Traces.
- Equal dates: in 8 of 13 shipped `.ddb` files, such a pair stands the other way round than in the script.
- Names: no name may stand twice in one file, and the game refuses a name in the timeline that the news has used. The tool counts
  them up itself, `aa1`, `aa2` and so on. The timeline's start with `cc`, as in the stock Cybrid campaign, so the two files never
  share a name.
- Which news is shown when: a reading of the engine, and the stock files are grouped the same way ("HA1 entries - after
  2828.1002, before 2828.1131"). It was not tested by a run made for it.
- News dated at or before the campaign's start: 12 in stock Human, 13 in stock Cybrid, 42 in Post-Prometheus, 24 in Traces.

</details>
<!-- ==== kind campaign_news: end ==== -->

<!-- ==== kind campaign_timeline: start ==== -->
## 23. `campaign_timeline`: a campaign's War Timeline

**What it is.** The file `encyclopedia.cs` of a single-player campaign. It holds the events of the War Timeline: the
history the player reads on the OmniWeb screen, behind the War Timeline button.

It is the twin of `campaign_news` (section 22): the same folder, the same dates, the same way into the game. This
kind is new in version 1.3. What it writes was not run in the game.

### Example

The spec:

```json
{"kind": "campaign_timeline", "author": "me", "folder": "My Campaign",
 "events": [{"date": 28290412, "title": "The first ship lands on Mars",
             "text": "It came down near Tharsis at dawn."}]}
```

gives, after the head:

```
EncyclopediaEntry cc1
{
	timelineTxt = "The first ship lands on Mars";
   eventRichTxt = "It came down near Tharsis at dawn.";
	date = 28290412;
};

encyclopediaWrite("campaign\\My Campaign\\Encyclopedia.ddb");
```

The uneven indents are Dynamix's own.

### From the script to the game

**The game does not read `encyclopedia.cs`.** It reads `Encyclopedia.ddb`, which the script makes when it is run once.
The steps are those of section 22, with this line in the console:

`exec("campaign\\My Campaign\\encyclopedia.cs");`

Like those steps, it is a proposal and was not tried. Start the game afresh for each of the two files, for the reason section 22 gives.

In `campaign_definition` (section 21) the key `encyclopedia` names the `.ddb` file. Write it with the folder, for the reason
section 22 gives:

`"encyclopedia": "campaign\\My Campaign\\Encyclopedia.ddb"`

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). `exe` changes nothing here.

| key | value | default |
|---|---|---|
| `folder` | as in section 22 | required |
| `events` | a list of at least one event | required |

Each event:

| key | value | default |
|---|---|---|
| `date` | a whole number, 0 to 99999999, written as in section 22 | required |
| `title` | the line in the list of events: one line, 1 to 142 characters | required |
| `text` | the event itself, 1 to 1069 characters; `\n` in the JSON is a line break | required |

**`<` in an event's text.** The game takes `<` in this text for the start of a layout command. To show the sign itself,
the script must have `<<`. **Write one `<` in the spec: the tool doubles it.** In the title it stays as it is.

**Which events a player sees** (by reading, not by a test): everything dated up to the campaign's present date, as in the
OmniWeb's news (section 22). An event dated later appears when the campaign has come that far.

Date at least one event at or before the campaign's start, for the reason section 22 gives. The stock Human campaign has 100 such events, the Cybrid one 44.

### Refusals

As in section 22 for the folder, the dates, unknown keys and texts that are empty or not plain. Besides:

| refused | why |
|---|---|
| no `events`, an empty list, an event without `date`, `title` or `text` | each is needed |
| a line break in `title` | a title is one line; one title of the stock files has a break, all others have none |
| a title over 142 characters, a text over 1069 (each `<` counts as two) | the longest that ever shipped; the game's own limit is not known |

### Warnings

The script is still written.

- The folder's name is over 17 characters, a date has fewer than 7 digits, dates of 7 and of 8 digits stand in one list, or
  two events have the same date: as in section 22. The oldest events of the stock Cybrid campaign do have such short dates (`0008870`).
- A title over 108 characters. No English title that shipped is longer.
- A text over 857 characters. No event of the stock campaigns is longer.
- More than 237 events. The largest file that shipped, the stock Human one, has 237.

### Not offered

- **Accented letters and tabs**, as in section 22.
- **Layout commands** in the text (fonts, colours). No known timeline uses one.

<details>
<summary>Where each form comes from</summary>

Read for this kind: 11 timeline files with 1261 blocks. They are the two stock ones, four of Dynamix's 1998 and 1999 copies,
the French and German sets, and ShatteredStar's timeline of Haunts.

| form | source |
|---|---|
| the block, its three fields and their order, a tab before `timelineTxt` and `date` | stock `campaign\Human\encyclopedia.cs` |
| the names `cc1`, `cc2`, ... | stock `campaign\Cybrid (Advanced)\encyclopedia.cs` |
| three tabs and `@ "` before each further piece, in a title too | the same two files |
| `<<` for `<` in the text | stock `campaign\Cybrid (Advanced)\encyclopedia.cs`, 37 times; its titles have one `<` |
| `encyclopediaWrite("campaign\\<Folder>\\Encyclopedia.ddb");` | the last line of stock `campaign\Human\encyclopedia.cs` |

The stock Human file has `<<` once too (`<<units>`). It also has one single `<`, in the event `bb208`, and the German Human
file has several. They look like slips.

The longest title of 142 characters is in the French Cybrid file. The longest text of 1069 is in the `.ddb`
file of dun_Starscaper's Post-Prometheus.

</details>
<!-- ==== kind campaign_timeline: end ==== -->

<!-- ==== kind campaign_mission: start ==== -->
## 24. `campaign_mission`: a mission of a campaign, for you to finish

**What it is.** The script of one mission of a single-player campaign: `<name>.cs`, beside the map file `<name>.mis`.

**It is no finished mission.** The tool writes what is the same in every mission: the briefing, the objectives and a few
fixed functions. Nothing in the file makes an enemy, gives an order or notices a victory. That is your own code, and the
file has a marked place for it.

This kind is new in version 1.3. No mission it wrote was run in the game.

### Words used here

| word | what it means |
|---|---|
| `.mis` file | the map file of a mission: the ground and every object on it. You make it in the game's mission editor |
| objective | one line of the player's list of tasks. A primary one decides the mission, a secondary one does not |
| debriefing | the screen after the mission: won or lost |
| drop point | a place of the `.mis` where the player's vehicle can start |
| path | the place of an object in the tree of the `.mis`, such as `MissionGroup/NavPoints/NavAlpha` |
| `$playerId` | the player's vehicle, as a number your code can use |

### Example

The spec:

```json
{"kind": "campaign_mission", "author": "me", "name": "mc1", "title": "First Light",
 "operation": "Dawn Patrol", "planet": "mars", "location": "Tharsis", "end_date": 28300110,
 "short_brief": "Clear the road.", "long_brief": "Go to Nav Alpha and clear the road.",
 "won_text": "The road is open.", "lost_text": "The road stays closed.",
 "music": ["SS3", "Cyberntx"], "objectives": [{"short": "Clear the road"}]}
```

gives `mc1.cs`. Its first block is the briefing:

```
MissionBriefInfo missionBriefInfo
{
   campaign             = "Dawn Patrol";
   title                = "First Light";
   planet               = *IDSTR_PLANET_MARS;
   location             = "Tharsis";
   dateOnMissionEnd     = 28300110;
   shortDesc            = "Clear the road.";
   longDescRichText     = "Go to Nav Alpha and clear the road.";
   media                = "";
   successDescRichText  = "The road is open.";
   failDescRichText     = "The road stays closed.";
   nextMission          = "";
   soundVol             = "";
   successWavFile       = "";
};
```

One block for each objective follows, then the functions. This is the last of them:

```
// Your own code calls this when the player has won. Call it once.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 3.0);
}
```

### How you finish it

1. Make the `.mis` with the same name, and put both files into the campaign's folder, `campaign\<Folder>\`.
2. Write your own functions under the line `YOUR OWN CODE STARTS HERE`.
3. Start them: add a line to `onSPClientInit()`. The game calls that function when the mission is ready.
4. Call `win();` where the player has won. **Call it once.** Each call gives the rewards again. A trigger that is entered twice, or a
   check that repeats, must not call it a second time.

**What the `.mis` needs.** Counted over Dynamix's 35 campaign missions:

- a drop point, where the player starts. Each mission has one, and 31 have exactly one;
- at least one nav marker;
- every enemy and every friend, placed in the mission editor;
- **no** vehicle for the player, and no group named `PlayerSquad`. No stock mission has either: the game makes both when the player drops
  in.

**Do not write a function again that the file already has.** The game keeps only the last one, so yours would silently
replace the tool's.

This is from a hidden duel in Dynamix's `HE2.cs`, the only stock script that calls `win()`:

```
function DrAwkward::vehicle::onDestroyed(%destroyed, %destroyer)
{
    if(%destroyer == $playerId)
        win();
}
```

The word before `::vehicle` is the vehicle's script class. It is a field of the vehicle, and you fill it in in the mission
editor. This function wins only when the player himself destroys that vehicle, not when a squad mate does.

### Won or lost

By reading, not by a test:

**The primary objectives decide.** The mission is won when each of them is completed at the end. It is lost when one is still
active, or failed. One that stands on `ignore` does not count, and neither does a secondary one.

- **Won:** `win();` completes every objective, gives the rewards and ends the mission three seconds later.
- **Lost:** your code sets a primary objective to failed, then calls `forceToDebrief();`. So do Dynamix's missions (`HB4.CS`):

```
   missionObjective1.status = *IDSTR_OBJ_FAILED;
   forceToDebrief();
```

- **The player's vehicle is destroyed:** the game ends the mission itself.

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). `exe` changes nothing here.

| key | value | default |
|---|---|---|
| `name` | the mission's file name without `.cs`: letters, digits and `_`, 1 to 31 characters | required |
| `title` | the mission's name on the screen, one line | required |
| `operation` | the name of the chapter, such as `Yoke Offensive`; the same for several missions | required |
| `planet` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan` or `venus` | required |
| `location` | the place, one line | required |
| `end_date` | the campaign's date after this mission, a whole number, 0 to 99999999 | required |
| `short_brief` | the mission in one line | required |
| `long_brief` | the briefing; `\n` in the JSON is a line break | required |
| `won_text`, `lost_text` | the debriefing of a won and of a lost mission | required |
| `music` | a list of at least one track name (section 5) | required |
| `objectives` | a list of 1 to 9 objectives, below | required |

### The keys you may leave out

| key | value | default |
|---|---|---|
| `next_mission` | the file name of the next mission, without `.cs` | `""`: the last mission |
| `straight_on` | `true`: after the debriefing the next mission follows at once | `false` |
| `drop_points` | a list of at most 3 drop points, below | none |
| `border` | the edge of the mission area, below | none |
| `rewards` | what a win brings, below | none |
| `media` | the picture (`.bmp`) or the film (`.smk`) of the briefing | `""` |
| `sound_vol` | the mission's own sound volume (`.vol`) | `""` |
| `success_wav` | the sound of the won debriefing (`.wav`), inside that volume | `""` |
| `end_cinematic_rec`, `end_cinematic_smk` | the recorded scene (`.rec`) and the film (`.smk`) that open the next chapter | not written |

### The texts and the date

- **Texts** are plain ASCII: no tab and no accented letter. Quotes and `\` are allowed; the tool writes them as the script
  needs them. Long texts are cut into pieces, as in section 22.
- **`<` in `long_brief`, `won_text` and `lost_text`:** write one `<` in the spec, and the tool doubles it. In these three
  texts a single `<` starts a layout command. Everywhere else it stays as it is.
- **`end_date`** has the form of the dates in section 22. The dates rise from mission to mission. The last missions of the
  stock campaigns have `99999999` (Human) and `9999999` (Cybrid).
- **`straight_on`** leaves out the campaign's main screen, so there is no change of vehicle and no saving between the two
  missions.
- **How long is usual?** In the campaigns known a title has up to 30 characters, a location 41, a short briefing 85 and an
  objective's short line 77.

### An objective

| key | value | default |
|---|---|---|
| `short` | the line in the list, one line | required |
| `long` | the explanation; may have line breaks | `""` |
| `primary` | `true` or `false`. At least one must be primary | `true` |
| `start` | `active`, or `ignore` for one that comes up later; your code then sets it active | `active` |
| `picture` | the picture's file name (`.bmp`) | `""` |

The first objective is `missionObjective1` in the script, the second `missionObjective2`, and so on. To complete one alone,
your code writes `missionObjective1.status = *IDSTR_OBJ_COMPLETED;`.

### A drop point

It has a `name`, its path in the `.mis`, and a `desc`, the text the player chooses by. Leave the list out when
there is only one place to start: about half of the known missions do.

### The border

`border` ends the mission when the player goes too far away. He is warned once before that.

| key | value | default |
|---|---|---|
| `center` | the path of the object in the `.mis` from which the distance is measured | required |
| `warn_at` | the distance of the warning: 1000 to 8500 metres | required |
| `lost_at` | the distance at which the mission is lost: 2000 to 9000 metres, more than `warn_at` | required |
| `voice` | who speaks: `human` (the pilot's TAC-COM) or `cybrid` (the Nexus) | `human` |

The distance is looked at every five seconds, not at every moment. The object must be in the `.mis`.

If every primary objective is completed by then, the result is not known. So call `win();` as soon as the last one is done.

### The rewards

They are given by `win()`, before the debriefing:

| key | value |
|---|---|
| `tech_level` | the campaign's new tech level, 1 to 10 |
| `vehicles`, `weapons`, `components` | lists of `{"planet": ..., "id": ..., "count": ...}` |
| `pilots` | a list of `{"planet": ..., "id": ...}`: squad pilots the player can then choose on that planet |

- `planet` is one of the ten planets: its stores get the item. With `stash` the player's own stores get it, which belong to no
  planet. A pilot cannot go to `stash`.
- `id` is the number from the game's data files, `count` is 1 to 99.
- Give a vehicle's parts too. Dynamix's missions give its weapons, engine, reactor and so on beside it, each as an item.

```json
"rewards": {"tech_level": 4, "vehicles": [{"planet": "mars", "id": 30, "count": 1}],
            "weapons": [{"planet": "stash", "id": 150, "count": 1}], "pilots": [{"planet": "mars", "id": 8}]}
```

### What the functions do

| function | what it does |
|---|---|
| `player::onAdd()` | keeps the player's number in `$playerNum` |
| `vehicle::onAdd()` | keeps his vehicle in `$playerId` |
| `onMissionStart()` | stops the repeating checks of the mission before, and starts the music |
| `onSPClientInit()` | starts the planet's sounds and the border |
| `leavingArea()`, `leftArea()` | the warning at the border, and the end (only with `border`) |
| `doInventory()` | gives the rewards (only with `rewards`) |
| `win()` | ends the mission as won |

The planet's sounds need the terrain at `MissionGroup\World\terrain` in the `.mis`, where the stock missions have it.

### Refusals

| refused | why |
|---|---|
| a required key that is missing, or a key that is not listed above | a misspelt key would be ignored without a word |
| an empty `title`, `operation` or `location` | every known mission has them; without them the screen showed filler words |
| a `name` or `next_mission` with `.cs`, `.mis`, a path or another character | it is a file name alone |
| the name of a script that comes with the game (`HA1`), of another file of the folder (`campaign`), or of a device (`con`) | the game may run the wrong file |
| `next_mission` that is the mission itself | it would be played again and again |
| no primary objective, or more than 9 objectives | the primary ones decide the mission; no known mission has more than 9 |
| a path that does not start with `MissionGroup`, or has an empty name in it | the game would not find the object |
| a border whose `lost_at` is not above `warn_at`, or a distance outside the ranges | the ranges are this tool's own |
| an `id` that no stock data file has | a mistyped number |
| `rewards` that give nothing | leave the key out |
| a file name with a folder, or with another ending | the game looks for the name alone |

### Warnings

The script is still written.

- An empty briefing or debriefing, or one of more than 1334 characters. No known text is longer.
- A one-line text of more than 90 characters (a title, a location, a short briefing, an objective's `short`, a drop point's `desc`). No
  known mission has one so long, and how much of it the screen shows is not known.
- A mission name that Post-Prometheus, Haunts or Traces has too.
- `planet` is `europa`. No stock campaign goes there, and no stock file fills its stores.
- `end_date` has fewer than 7 digits.
- A picture, a film or a sound volume is named. The file must be there. The shipped pictures are 235 x 212 pixels, 8 bit.
- `success_wav` without `sound_vol`, or `straight_on` without `next_mission`. No known mission does this.
- No primary objective starts active.
- A track the stock game does not have.
- A vehicle as a reward that no known campaign gives. Its number may be meant for a weapon: 150 is the SMART gun as a weapon, and
  something else as a vehicle.
- A pilot the two stock pilot files do not have. The campaign's own pilot file must have him.

### Not offered

- **Enemies, orders, triggers, talk and `Pilot` blocks.** In every mission read they are the mission's own.
- **"Won when this group is destroyed".** The lines for it exist in several missions, but no two missions have the same
  function, and the vehicles need a script class in the `.mis`. It needs a test in the game first.
- **The stock rewards**, `updatePlanetInventory()`. It knows the names of the stock missions only.
- **The `.mis` file.**

<details>
<summary>Where each form comes from</summary>

Read for this kind: 63 campaign missions. They are the 35 stock ones, the 12 of dun_Starscaper's Post-Prometheus, and the 16 of
Haunts and Traces (the Ghost SS Expansion by Mercurial, ShatteredStar and SoMeOnE).

| form | source |
|---|---|
| the block `MissionBriefInfo missionBriefInfo`, its order and its plain texts | Post-Prometheus, `aa6.cs` |
| three tabs and `@"` before each further piece | the same file, `failDescRichText` |
| the same for a one-line text over 90 characters | the same form; no known mission cuts one |
| `<<` in the three long texts | the same file |
| `scrambleNextMission  = true;` | Post-Prometheus, `aa1.cs`; stock `HE1.cs`, `HE2.cs` |
| `endCinematicRec`, then `endCinematicSmk` | Post-Prometheus, `ab5.cs`; stock `ha6.cs` |
| the objective's block, with `""` for no text and no picture | Post-Prometheus, `ab4.cs` |
| the `DropPoint` block with real paths | stock `CB1.cs`; Post-Prometheus, `ab6.cs` |
| `player::onAdd()` | stock `HA2.cs` |
| `vehicle::onAdd()` | stock `HE2.cs` |
| `flushConsoleScheduler();` as the first line of `onMissionStart()` | Post-Prometheus, `ab4.cs` and `ab5.cs` |
| `cdAudioCycle(...)` in `onMissionStart()` | stock `HA0.cs`; the names in quotes as in stock `DM_Avalanche.cs` |
| the planet's sounds in `onSPClientInit()` | stock `HA0.cs`, `ca3.cs`, `CC3.cs`, `CB4.cs`, `HE3.cs`, `cd3.cs`, `ce4.cs`, `hc1.cs`; Titan's in `hd2.cs`'s `onMissionStart()` |
| the two `checkBoundary()` lines, `leavingArea()`, `leftArea()` | stock `HA2.cs` |
| the Nexus's two lines | stock `CB1.cs` |
| `doInventory()` and its lines | Post-Prometheus, `ab1.cs`, `aa4.cs`, `aa6.cs` |
| `win()` | stock `HA0.cs`, `HA2.cs`; `doInventory();` in it as in Post-Prometheus's `ab2.cs` |

- **A plain text in `longDescRichText` and `successDescRichText`** is in no campaign that shipped: they name string tags there.
  A test mission had both as plain text, and the screens showed them (retail 1.000).
- **The order of the calls.** `onMissionStart()` comes first, then the player's `vehicle::onAdd()`, then `onSPClientInit()`
  (seen on retail 1.000 and 1.003r). So the flush does not stop the border's checks, and `$playerId` is set when they start.
- **Why the flush.** `checkBoundary()` repeats for ever, and in single player the stock scripts stop nothing between two
  missions. dun_Starscaper's comment: "To prevent self-scheduling functions from ghosting over". That the old checks do run
  on in single player was not tested.
- **The missing `campaign` and `location`.** A test mission without them showed "Yoke Offensive" and "Mole Deep", the filler
  text of the game's screens (retail 1.000).
- **The planet and the stores.** That the briefing's planet picks the stores of the vehicle bay is a reading of the engine.
- **The border's ranges** are the smallest and the largest that shipped: a warning at 1000 to 8500 m, the end at 2000 to 9000 m.
- **The objectives and the result:** by what the missions rely on. A test with the only primary objective completed showed
  "Mission Successful" (retail 1.000).

</details>
<!-- ==== kind campaign_mission: end ==== -->

<!-- ==== kind campaign_folder: start ==== -->
## 25. `campaign_folder`: a whole campaign from one spec

**What it is.** Every script of a single-player campaign, made in one go: `campaign.cs`, one script for each mission, the news
and the War Timeline. A `readme.txt` comes with them and says what is left to do.

**It is no finished campaign.** The maps, the enemies and the moment of victory are yours to make, as in section 24.

This kind joins the four kinds of sections 21 to 24. Each file is the one its own kind writes; nothing is added to a script. It
is new in version 1.3, and no campaign it wrote was run in the game.

**What you gain by it.** You write no file name twice. The tool puts the missions in a chain, gives `campaign.cs` the first one,
and checks the dates against each other.

### Example: three missions, with news and events

**1. The spec.** Save it as `dustroad.json`:

```json
{"kind": "campaign_folder", "author": "me", "folder": "Dust Road",
 "campaign": {"start_date": 28300101},
 "missions": [
   {"name": "dr1", "title": "First Light", "operation": "Dust Road", "planet": "mars", "location": "Tharsis",
    "end_date": 28300110, "short_brief": "Clear the road.",
    "long_brief": "Go to Nav Alpha and clear the road.", "won_text": "The road is open.",
    "lost_text": "The road stays closed.", "music": ["SS3"], "objectives": [{"short": "Clear the road"}]},
   {"name": "dr2", "title": "The Convoy", "operation": "Dust Road", "planet": "mars", "location": "Tharsis",
    "end_date": 28300205, "short_brief": "Bring the convoy through.",
    "long_brief": "Three trucks must reach Nav Bravo.", "won_text": "The trucks are through.",
    "lost_text": "The trucks are lost.", "music": ["SS4"],
    "objectives": [{"short": "Protect the trucks"}, {"short": "Lose no truck at all", "primary": false}],
    "border": {"center": "MissionGroup/NavPoints/NavBravo", "warn_at": 3800, "lost_at": 4200}},
   {"name": "dr3", "title": "Road's End", "operation": "Dust Road", "planet": "venus",
    "location": "Beta Regio", "short_brief": "Take the gate.",
    "long_brief": "The road ends at the gate. Take it.", "won_text": "The gate is ours.",
    "lost_text": "The gate holds.", "music": ["Cyberntx"],
    "objectives": [{"short": "Take the gate", "picture": "dr3_obj1.bmp"}]}],
 "news": [
   {"date": 28291230, "source": "news_net", "ticker": "Road to Tharsis closed.",
    "text": "Nobody has passed the road for a week."},
   {"date": 28300108, "source": "mars_rebel", "ticker": "The road is open again.",
    "text": "A lone pilot cleared the road to Tharsis."},
   {"date": 28300203, "source": "police", "ticker": "Convoy reaches the city.",
    "text": "Three trucks came in last night."}],
 "events": [
   {"date": 28290412, "title": "The road is built", "text": "It joins Tharsis and the mines."}]}
```

The third mission has no `end_date`: only the last one may leave it out.

**2. The command:**

```
python3 -I tools/cs_gen.py build dustroad.json myfolder
```

It prints one warning, since the spec names a picture that you must bring yourself, and writes seven files:

```
myfolder/campaign/Dust Road/campaign.cs
myfolder/campaign/Dust Road/dr1.cs
myfolder/campaign/Dust Road/dr2.cs
myfolder/campaign/Dust Road/dr3.cs
myfolder/campaign/Dust Road/scanX.cs
myfolder/campaign/Dust Road/encyclopedia.cs
myfolder/campaign/Dust Road/readme.txt
```

**3. What the tool filled in.** `campaign.cs` starts with the first mission and knows its two files:

```
   scanX = "campaign\\Dust Road\\scanX.ddb";
   encyclopedia = "campaign\\Dust Road\\encyclopedia.ddb";
   curMission = "dr1";
   curDate = 28300101;
```

Each mission names the next one, and the last one names none:

| file | `nextMission` | `dateOnMissionEnd` |
|---|---|---|
| `dr1.cs` | `"dr2"` | 28300110 |
| `dr2.cs` | `"dr3"` | 28300205 |
| `dr3.cs` | `""` | 99999999 |

**4. Which news the ticker shows, and when** (by reading, not by a test):

| before mission | the campaign's date | the news |
|---|---|---|
| 1 | 28300101 | of 28291230: "Road to Tharsis closed." |
| 2 | 28300110 | of 28300108: "The road is open again." |
| 3 | 28300205 | of 28300203: "Convoy reaches the city." |

The OmniWeb's list keeps the older ones too.

**5. What you still do by hand.** `readme.txt` has these steps in full:

1. Make `dr1.mis`, `dr2.mis` and `dr3.mis` with their terrain, in the game's mission editor. Section 24 says what each one needs.
   `dr2.mis` must have the object `MissionGroup/NavPoints/NavBravo`, since the border in `dr2.cs` is measured from it.
2. Write your own code into each mission's script. It calls `win();` once, when the player has won.
3. Bring the picture `dr3_obj1.bmp`.
4. Put the folder `campaign\Dust Road\` into the game's folder, with all these files in it.
5. Make `ScanX.ddb` and `Encyclopedia.ddb` in the game (section 22), one in each start of the game.
6. Start the game. Choose NEW GAME, then CAMPAIGN, then Dust Road.

### You have changed the spec

**The tool never replaces a file that is different.** After you have written your own code into `dr1.cs`, the same command stops,
names that file and writes nothing. Build into a new, empty folder instead, and copy over only the files you need.

**Example: new news.** Copy `scanX.cs`. Then make `ScanX.ddb` again, as in section 22: the game reads only that file. Changed events
go the same way, with `encyclopedia.cs` and `Encyclopedia.ddb`.

**Never copy a new script over one that holds your own code.** Change the line by hand instead. These lines are in the scripts of the
missions:

| what you changed | the line to change |
|---|---|
| a mission added, renamed, moved or taken out | `nextMission` in the mission before it, and in the new or moved mission itself |
| the date a mission ends on | `dateOnMissionEnd` in that mission |

If you gave a mission another name, its `.mis` needs that name too.

`campaign.cs` has no place for code of your own, so copy the new one over the old one, unless you changed it by hand. You need it when
another mission comes first, and after every change under `campaign` in the spec.

A file you have deleted is written again, as long as the others are unchanged.

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). They count for every file. If your text editor shows `readme.txt` as one
long line, build with `"line_end": "crlf"`.

| key | value | default |
|---|---|---|
| `folder` | the campaign folder's name, as in section 22. The game's list of campaigns shows it | required |
| `campaign` | the campaign itself, below | required |
| `missions` | a list of at least one mission, in the order they are played | required |
| `news` | a list of news items, as in section 22 | no `scanX.cs` |
| `events` | a list of events, as in section 23 | no `encyclopedia.cs` |

### The keys of `campaign`

All but the first may be left out.

| key | value | default |
|---|---|---|
| `start_date` | the campaign's date before the first mission | required |
| `name` | the campaign's name | the folder's name |
| `player_race` | `human_rebel`, `human_imperial` or `cybrid` | `human_rebel` |
| `player_team` | `yellow`, `blue`, `red` or `purple` | `yellow` |
| `tech_level` | 1 to 10 | 3 |
| `use_planet_inv` | `false`: endless stores on every planet | `true` |
| `pilot_file` | the script with the pilots | the stock one of the player's race |
| `inventory_file` | the script with the planets' stores | the stock one of the player's race |
| `cinematic_rec` | the opening scene (`.rec`) | `""` |
| `campaign_end_smk` | the film at the end (`.smk`) | `""` |

They are the keys of section 21, where each is explained. `start_date` is called `cur_date` there.

**A scene of the game's own campaigns**, such as `cinHA.rec`, lies in `campaign\Human\` or `campaign\Cybrid (Advanced)\`. Copy it into
your folder: your campaign does not look there (by reading, not by a test).

**A mission** has the keys of section 24, but not `next_mission`: the order of the list says it.

**For a pilot or inventory file of your own**, name it with its folder: `"campaign\\Dust Road\\my_pilots.cs"`. So does
Post-Prometheus. It may not have the name of a file the tool writes.

### The dates

- **One length.** A human player's campaign has dates of 8 digits, a Cybrid player's of 7. That goes for the news and the events
  too. The game compares dates as whole numbers, so a date with a digit too few counts as older than all the others.
- **The exception:** a very old event may be shorter, as `0008870` in the stock Cybrid timeline. The tool warns of it.
- **They rise.** No mission ends before the one before it, and none before `start_date`.
- **The last mission** needs no `end_date`. Left out, it is 99999999 (Cybrid: 9999999), as in the stock campaigns.
- **News for mission 3** is dated after the end of mission 1 and not later than the end of mission 2.
- **Something old.** At least one news item and at least one event is dated at or before `start_date`. Section 22 says why.

### What happens after the last mission

By reading, not by a test: the empty `nextMission` ends the campaign. With `campaign_end_smk` the game plays the film, then the
credits, then goes to the main menu. Without it the main menu comes at once.

The news stays in the game's memory in that case. So this kind always writes the two lines of `flush_old_news` (section 21) into
`campaign.cs`, for a campaign started after another one.

### Refusals

**Each message says where the fault is.** `missions[2].title: ...` is the title of the second mission. What section 21, 22, 23 or 24
refuses is refused here too. Besides:

| refused | why |
|---|---|
| no `campaign`, no `missions`, or an empty list | each is needed |
| `next_mission` in a mission | the tool writes it from the order of the list |
| two missions with one name, in any case | they would be one file, and the campaign would go round in a circle |
| a mission without `end_date`, other than the last | the next briefing would have no date and no news |
| an end date before `start_date` or before the end of the mission before | the campaign's date would go back |
| a start or end date without 8 digits (Cybrid 7) | the game compares dates as whole numbers |
| a news item or an event dated with 7 digits for a human player, or with 8 for a Cybrid | the same. The message names the first one |
| a pilot or inventory file with the name of a file this tool writes, such as `campaign.cs` or `dr1.cs` | `campaign.cs` would run itself, or a mission too early |
| news, or events, that are all dated after `start_date` | the game would look in front of the list (by reading, not by a test) |

### Warnings

The files are still written. The warnings of sections 21 to 24 come with their place in front. Besides:

- No `news`, or no `events`. `campaign.cs` names the `.ddb` file all the same. What the game does when it is not there is not known; Traces
  shipped without its timeline.
- Two dates that are the same: the player gets no new news between the two.
- A news item dated on the day the campaign starts or a mission ends. The ticker shows it twice.
- News or an event dated after the start of the last mission. Nobody reads it.
- A planet that the stock inventory file does not fill. Its stores have nothing for the player. The Human file fills Mars, Pluto, Titan and
  Venus, the Cybrid one Desert, Ice, Mercury, Moon and Temperate. No warning comes, for Europa either, when the campaign names an
  inventory file of its own or has `"use_planet_inv": false`.
- `straight_on` in the last mission.

### Not offered

- **The `.mis` files, the terrain, pictures and sounds.**
- **The two `.ddb` files.** The game makes them from the scripts.
- **A pilot file and an inventory file of your own.** Section 21 says why.
- **A campaign that branches.** All known campaigns are straight lines: each mission has one that follows.

<details>
<summary>Where this comes from</summary>

Read for this kind: the five known campaigns as wholes. They are the stock Human and Cybrid (Advanced) ones, dun_Starscaper's
Post-Prometheus, and Haunts and Traces of the Ghost SS Expansion (Mercurial, ShatteredStar, SoMeOnE, Velax, Maestro).

| what | source |
|---|---|
| each script | the kind of its own section, 21 to 24 |
| the chain: `curMission`, then `nextMission` from file to file | all five campaigns |
| `scanX` and `encyclopedia` with their folder | Haunts' `campaign.cs` |
| `DatPilot_cy.cs`, `cy_planet_init.cs` for a Cybrid player | stock `campaign\Cybrid (Advanced)\campaign.cs` |
| 99999999 and 9999999 as the last date | stock `Mission.Strings.cs`: "the date after last mission is infinite" |
| the planets an inventory file fills | stock `hu_planet_init.cs`, `cy_planet_init.cs` |
| `readme.txt` | this tool's own text |

- **A campaign of this shape works.** A small one made by hand was listed under NEW GAME, started, and went from mission to
  mission (retail 1.000): a `campaign.cs`, the missions, a terrain and two `.ddb` files. It was not made by this tool.
- **A mission without an end date.** In that campaign the next briefing said `DATE: 0000.0000`, and the ticker was empty.
- **`campaign.cs` and saved games.** It runs when a new game starts, and not when a saved one is loaded (retail 1.003r).
- **START is grey until BRIEFING was opened** (retail 1.000).
- **News at or before the start:** 12 items in stock Human, 13 in stock Cybrid, 42 in Post-Prometheus, 24 in Traces. Events: 100, 44,
  188, and 32 in Haunts.

</details>
<!-- ==== kind campaign_folder: end ==== -->

## 26. Versions

- **1.3** Four more kinds for single-player campaigns, and one more key. **A user of 1.2 has nothing to change:** every spec of 1.2 is
  read as before and gives the same script lines. Only comments in the head differ, and the version in them.
  - The new kinds: `campaign_news` (section 22), `campaign_timeline` (section 23), `campaign_mission` (section 24) and
    `campaign_folder` (section 25).
  - `campaign_folder` makes several files. So `build` takes a folder in the place of `OUT.cs`, and the code has `build_files()`
    beside `build()`.
  - `campaign_definition` has the new key `flush_old_news`. Left out, the script is as before.
  - `facts.json` has four more keys: `stock_scripts`, `community_missions`, `squad_pilots` and `inventory_planets`. Its part `cs_lint`
    holds the checker's two new rules, `team-in-text` and `no-effect`.
  - There are 85 more vectors: 84 for the new kinds, and `cp06` for the new key. Every old script has the new version
    in its head. The six mends below also changed comment lines in the heads of `hu02`, `hu04`, `oc01` to `oc04` and `pb01`
    to `pb06`, the warnings of `pb04`, `pb06` and `sw02`, and the refusal `swr08`. The refusal `r02` lists all kinds.
  - Six mends in the head comments and the warnings of four kinds:
    - `overrun_convoy_map`: the head says that the players' drop group is `DropPointGroup1`, under the library's quoted line
      that names `DropPointGroup2`.
    - `swarm_map`: a warning with `movingSwarmStdLib.cs` that the centre must stand at Y = 0; the refusal of a wrong
      `moving_sphere_speed` says that the centre moves along X.
    - `paintball_map`: the head says when the bans start on a dedicated server and in a hosted game (it gave the first for
      both); a line on the quote missing in the readme's quoted `exec` line; the minimal form warns that the info screen
      names :e: PyRo and shows the word `$missionname`.
    - `hunter_map`: with `pads`, the head says which triggers the `.mis` needs.
- **1.2** Nine more kinds: eight game-mode maps and the campaign definition.
