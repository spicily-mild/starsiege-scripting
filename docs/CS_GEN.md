# cs_gen.py: a script generator for Starsiege

Version 1.6. Free to use and share; not to be sold.

`cs_gen.py` writes eighteen kinds of Starsiege `.cs` script from a small JSON file (the *spec*):

- **`server_config`**: a dedicated server config (`Server_*.cs`), started with `Starsiege.exe -s <file name>`;
- **`map_script`**: the script of a multiplayer map (`<Map>.cs` beside `<Map>.mis`) for deathmatch, team deathmatch or
  capture the flag. If you like, computer vehicles that are destroyed come back, on the spot, by drop pod or by dropship
  (section 5);
- the script of a map for one of the community's game modes, each run by its own community library (sections 13-20):
  **`overrun_map`** (Overrun), **`swarm_map`** (Swarm), **`overrun_convoy_map`** (Overrun Convoy),
  **`mercs_sandd_map`** (Mercenaries, Inc. Seek and Destroy), **`paintball_map`** (Paintball), **`cnh_map`** (Capture
  and Hold), **`nasherc_map`** (NASHERC racing), **`hunter_map`** (Hunter and Team Hunter);
- **`campaign_definition`**: the `campaign.cs` of a single-player campaign's folder (section 21);
- **`campaign_news`** and **`campaign_timeline`**: the news and the War Timeline of a campaign, `scanX.cs` and
  `encyclopedia.cs` (sections 22 and 23);
- **`campaign_mission`**: the script of a campaign's mission, with its briefing, its objectives and a marked place for your
  own code (section 24). It is no finished mission;
- **`campaign_folder`**: all of these campaign files at once, from one spec, with a `readme.txt` (section 25);
- **`four_horsemen`**: more maps for Rock's Four Horsemen, a game for a dedicated server (section 26);
- **`mode_on_stock_map`**: Capture and Hold, King of the Hill or Overrun on a map that came with the game (section 27);
- **`cinematic`**: a scene that the game plays by itself, with cameras, fades and voices, on a map of its own or inside a mission
  (section 30).

**New in version 1.6: a project file.** One file holds a whole campaign, or one map: its missions, what stands on each map, and what
each script says. `cs_gen.py project` finds what does not fit together, such as an objective that names a group no map has, and
writes the scripts (section 31). The map files (`.mis`) are made from the same file by another tool. A mission's script can now end
the mission when a group is destroyed, send a group along a path and show the first nav marker (section 24). **None of this has been
run in the game yet.** The other scripts are as in 1.5 (section 28).

A game-mode map script needs its library on the server, which is not included: the script's head names the library,
its authors and the sha256 of the copy the kind was built against. Each mode was offered only where every map of it
that the corpus of community scripts holds is fixed forms plus values; section 11 lists the modes that are not, and why.

Every line it can write is a form that a stock script (shipped with the game) or a community script uses, with one
exception, `$Server::HostPublicGame = false;` (the `"private"` switch; section 7 says what it rests on); the
generator invents no script logic and writes no function of its own. The kind `mode_on_stock_map` puts such lines together
in a new way, **not yet run in the game**, and its scripts say so. No scene of the kind `cinematic` has been run either.

Two script libraries are **given with this tool**, new and **not yet run in the game**. A script that needs one calls it as the
library's own head says, and the script's head says all this too:

- `respawnLib.cs`, for two keys of `map_script`: `ai_respawns` and `player_pods` (section 5);
- `horsemenNavs.cs`, for the kind `four_horsemen` (section 26).

A spec that would make a broken script, or one
that stops a server, is **refused** with a plain message, and nothing is written. Each generated file is untested
until it is loaded in the game, and says so in its head.

It needs Python 3 and nothing else (standard library only). Run it with `python3 -I` (on Windows `python -I`). In the release it is
`tools/cs_gen.py`; its test vectors and the facts it builds from are in `tools/cs_gen_vectors/`.

A statement marked `[S]` is what the stock scripts do, `[C]` what community scripts do, `[R, exe]` what a game run on
that build showed, and `[E, exe]` a reading of that build's executable, not run.

## Contents

Sections 1-7, 11, 13-28, 30 and 31 are for users; 8-10 are for maintainers and for porting the generator, and 29 is for people who
make a page with forms.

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
26. `four_horsemen`: more maps for Rock's Four Horsemen
27. `mode_on_stock_map`: a game mode on a map of the game
28. Versions
29. `keys.json`: the list of the keys, for a page with forms
30. `cinematic`: a scene the game plays by itself
31. A project file: a campaign or a map from one file

## 1. Use

```
python3 -I tools/cs_gen.py build SPEC.json OUT.cs [--facts facts.json]
python3 -I tools/cs_gen.py build SPEC.json OUTFOLDER [--facts facts.json]
python3 -I tools/cs_gen.py project FILE [OUTFOLDER] [--facts facts.json]
python3 -I tools/cs_gen.py check tools/cs_gen_vectors [--lint cs_lint.py | --no-lint]
python3 -I tools/cs_gen.py facts OUT.json
python3 -I tools/cs_gen.py vectors DIR
python3 -I tools/cs_gen.py keys OUT.json [--facts facts.json]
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
  - Some scripts need a library given with this tool beside them (sections 5 and 26). `build` writes your script
    only. It then says on the screen which file to copy, and from where.
  - The spec is read as a browser reads JSON: a UTF-8 byte order mark (Notepad writes one) is dropped; `NaN` and
    `Infinity` are not JSON and refuse the file.
- **`project`** checks a project file and, when you give a folder, writes its scripts (section 31).
- **`check`** rebuilds the test vectors of a folder and runs the checker `cs_lint.py` on every script (section 9). It
  needs `cs_lint.py` beside `cs_gen.py`, or `--lint FILE`; with `--no-lint` it compares the bytes only and says so.
- **`facts`** and **`vectors`** make the facts file and the vectors from the stock scripts and the tool tables
  (section 8). They run only where those tables are at hand, which the release is not; `build`, `check` and the tests
  need the shipped `facts.json` only.
- **`keys`** writes the list of the keys of every kind, for a page that draws forms (section 29). A copy, `keys.json`, comes
  with the test vectors.

An example spec and what it gives:

```json
{"kind": "map_script", "author": "YourHandle", "game_type": "dm", "mission_name": "DM_My_Map",
 "music": ["Gnash", "Cloudburst", "Cyberntx"], "planet_sound": "ice"}
```

```
// Author: YourHandle
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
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
With `"pads"` it also has the stock maps' own heal, ammo and all-in-one pad triggers. With `"ai_respawns"` or
`"player_pods"` it also loads `respawnLib.cs`, has `onMissionEnd()`, and has a copy of the stock library's
`vehicle::onAdd()` or `vehicle::onDestroyed()` with one more call at its end (section 5).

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

**The file for Four Horsemen** (section 26) loads `horsemenNavs.cs` and then has one line for each base of each map.

**A mode on a map of the game** (section 27) is the script of that mode, as in sections 13 and 18, with a few functions more. They
let the map's own repair and ammo pads do the mode's work.

**A cinematic** (section 30) is a chain: each shot orders the fade and the camera of the next one. The camera paths are not in it: they
stand in the `.mis`.

## 3. The spec: common keys

A spec is one JSON object. A key the kind does not know is refused (keys are case-sensitive: `hostName` is not
`hostname`).

| key | value | default | notes |
|---|---|---|---|
| `kind` | the name of one of the eighteen kinds, as listed at the top of this page | required | |
| `author` | text | required | your name or handle, written into the head; printable ASCII, one line, not empty |
| `exe` | `"1000"` or `"1004"` | `"1004"` | the game build the script is for (a string). With `"1000"` (retail 1.000) a spec is refused what 1.000 does not have (`team_damage`) |
| `line_end` | `"lf"` or `"crlf"` | `"lf"` | |

Values that are a fixed choice (`kind`, `exe`, `line_end`, `game_type`, `items_form`, team colours, track and sound
names) must be written exactly as listed: `"DM"` for `"dm"` is refused with the right spelling in the message.

Numbers must be whole numbers (`16`; `16.0` is read as 16). Only `cinematic` takes numbers with a point, such as `11.75`. Text that is written inside `"..."` in the script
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
| `teams` | list of `red`, `blue`, `yellow`, `purple` | required with `team_play` true | at least two (the manual: at least two teams); refused without team play. Writes the four `$server::AllowTeam...` lines, those named `TRUE`, the others `FALSE`. On a dedicated server this list holds for every map of the cycle: the engine reads it once, when the server starts, and the maps' own `AllowTeam` lines are not run there [E, retail 1.000 and 1.004]. Each stock team map allows fixed colours (the `CTF_` maps Blue and Purple, `WAR_Martian_Standoff` Red and Yellow, `Starsiege_Football` Red and Blue); every stock config that runs one allows the same. `build` warns when `teams` names fewer than two of a listed stock team map's colours |
| `drop_in_progress` | true/false | true | `false` refuses a join while a game is under way |
| `allow_mixed_tech` | true/false | true | `true` lets human vehicles use Cybrid components and the reverse |
| `factory_veh_only` | true/false | false | only the preset vehicles |
| `team_damage` | true/false | not written | `$server::TeamDamage`, from the 1.003 patch. `false` (and, on 1.004, not set): damage between team-mates in multiplayer is cut to 1 percent; `true`: full damage [E, 1.003 and 1.004]. Not set, 1.003 gives full damage (its readme: on by default in 1.003, off in 1.004). Refused with `"exe": "1000"`: retail 1.000 has no such variable |
| `private` | true/false | false | `true` writes `$serverHeartBeat = false;` and `$Server::HostPublicGame = false;`, to keep the server off the public server lists. Set it for a test server or one on a local network. The first is a stock line (`console.cs`); the second is set by no known stock or community script (section 7). With `false`, `build` warns for 1.004: see "A public server stands still" below |
| `log_file` | a file name that ends with `.txt` or `.log`, 31 characters at most | `""`, no log | `$missionLogFile`: the game keeps a log of the kills and scores. **It holds the players' network addresses.** See "The log" below |
| `missions` | list of map names, at least one | required | `$MissionCycling::Stage0`, `Stage1`, ... The game steps through them by itself when a mission ends and starts again at `Stage0` after the last. Each name must be one of the 24 stock maps (any case: the stock `Server_DM_ALL.cs` writes `DM_Terran_conquest`), unless `custom_maps_ok` is true. `DM_`, `TDM_` or `CTF_` alone is refused. A name is the map's name alone: no folder, no `.mis` or `.cs` (the stock `loadMission()` adds `".mis"` and `".cs"` to it). A stock team map (its script sets `$server::TeamPlay` true: the six `CTF_` maps, `WAR_Martian_Standoff`, `Starsiege_Football`) is refused without `team_play` |
| `custom_maps_ok` | true/false | false | `true` accepts map names that are not stock, each with a warning: a stage naming a map the server does not have stops the cycle there and leaves the server with no mission, with no fall-back to `Stage0`. A map whose name starts with `CTF_` or `TDM_` is taken for a team map: `build` warns when `team_play` is false. For a `CTF_` map it also warns when `teams` is not exactly blue and purple, the teams of all six stock ones. If your map has bases for other teams, pay no attention to that |
| `start_stage` | 0 to the last stage | 0 | `$server::Mission = $MissionCycling::StageN;`, the stage the server starts on |
| `items_form` | `"top_level"` or `"set_allowed_items"` | `"top_level"` | where the allow lists go: see below |
| `vehicles`, `components`, `weapons` | `{"all": ..., "on": [ids], "off": [ids]}` | `{"all": true}` | see below |

**The time limit.** `"time_limit": 30` ends each map 30 minutes after the first drop-in. With 0 or a blank limit the
game uses 1440 minutes [E, 1.004; not run]. Other texts say it in other words. The Pilot Guide: "Leave blank to indicate
no time limit", but no multiplayer game lasts longer than 1440 minutes. The game's own message: "a positive number less
then or equal to 1440 ... or leave it blank". Stock `Server_WAR.cs` writes 0, under the comment "Must be a positive
integer" [S].

**A public server stands still.** A server that is not `private` looks for Dynamix's old list servers, which are gone. A stock 1.004
server then stood still for about 30 seconds, 2 minutes after its start and again at 4 minutes, and its players froze [R, 1.004].
By the program it goes on every 2 minutes [E, 1.004]. How long it takes depends on how the machine's name lookup answers. So:

- **for friends or a test,** write `"private": true`;
- **for a public server,** put list servers that exist into `master.cs`, and take the dead names out.

**The log.** With `"log_file": "my_server_log.txt"` the game's stock scripts write lines into that file. It lies in the game's main
folder, beside `Starsiege.exe`. **Nobody has tried this with a script of this tool yet;** what follows is read from the stock scripts.

| the log gets | on which stock maps |
|---|---|
| each kill: who was destroyed and by whom, with both network addresses and the time | all but `Starsiege_Football` |
| each player who joins, with the address and the time | the `DM_` maps only |
| the scores at the end of each map, with every player's address | all |
| the map's name and the server's limits at its start | `CTF_Balance_of_Power` only |
| each player who leaves | none |

- **Do not pass the log on as it is.** It holds the names and network addresses of your players. The script's head says so too.
- **You rarely see which map a score belongs to.** The scores do not name it. A map made here writes its name at the start with
  `"mission_log": true` (section 5), or when it has no `music`.
- **A map's own functions can leave lines out,** or a game mode's library can. Each line is written by one function of the stock
  scripts. When a map has a function of the same name, the line comes only if the map's own calls the log too.
- **The file only grows.** Nothing empties it. Delete it now and then, while the server is off.
- If no file appears, make an empty one of that name. One author says that the game cannot make a new file; in runs it did.

<details>
<summary>Where this comes from</summary>

- `$missionLogFile` is read each time a line is written, by `missionLog()` and `missionMsg()` of stock `missionStdLib.cs`; an empty
  value writes nothing [S, 1.004]. Both write only in a multiplayer game. Stock `autoexec.cs` holds the line switched off:
  `// $missionLogFile = "log.txt";` [S]. The server file is run after `autoexec.cs`, so its value counts [S, 1.004].
- The file is written with `fileWrite(..., append, ...)`. A bare name lands in the game's folder [R, 1.004]. That it made a new
  file: [R, 1.003r and 1.000]. The remark that it cannot: the page of the script PlayerLog [C].
- **Kills:** `vehicle::onDestroyedLog()`, called by `vehicle::onDestroyed()` of `DMstdLib.cs`, `CTFstdLib.cs` and
  `WAR_Martian_Standoff.cs`. `Starsiege_Football.cs` has one of its own without the call [S].
- **Joins:** `player::onAddLog()`, called by `player::onAdd()` of `DMstdLib.cs` alone. `CTFstdLib.cs`, `WAR_Martian_Standoff.cs` and
  `Starsiege_Football.cs` have a `player::onAdd()` without it [S].
- **Leaves:** `player::onRemove()` of `missionStdLib.cs` would write them. But `multiplayerStdLib.cs`, which every stock map loads
  after it, has a `player::onRemove()` of its own without the call [S].
- **Scores:** `onMissionEnd()` of `missionStdLib.cs`. No stock map replaces it [S]. `NASHERCstdLib.cs` does, without the call; `HunterStdLib.cs`
  keeps this call and those for kills, joins and leaves [C].
- **The start:** `onMissionLoad()` of `missionStdLib.cs`. All 24 stock maps have one of their own, and only
  `CTF_Balance_of_Power.cs` keeps the call [S].
- The address comes from `getConnection()`: `IP:` and four numbers, then the port [C].

</details>

**The allow lists.** Each of `vehicles`, `components`, `weapons` is written as the stock configs write it: first the
keyword line, `allowVehicle(all, TRUE);` or `allowVehicle(all, FALSE);` (from `"all": true` / `false`), then one line
per id: `"on"` ids `TRUE`, then `"off"` ids `FALSE`, each with the item's name as a comment where a stock config gives
one (`allowWeapon(101, TRUE); //Laser`). An id must be one the stock data files define (vehicles: the ids of
`datVehicle.cs`; weapons: `datWeapon.cs`; components: the component files); an id may be named once. So "only
Emancipators" is `"vehicles": {"all": false, "on": [30]}`, and "everything but the Shield Modulator" is
`"components": {"all": true, "off": [840]}`.

`build` warns of two lists that do not do what they seem to. An `"on"` while `"all"` is true, or left out, changes nothing: everything
is allowed already. And `"all": false` without an `"on"` allows nothing at all, so no player can take a vehicle.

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
| `mission_name` | letters, digits and `_` | required | `$missionName`; also the file name of the `.cs` and the `.mis`. **A good name starts with the game type:** `DM_...` for a deathmatch, `TDM_...` or `DM_...` for a team deathmatch, `CTF_...` for capture the flag. That beginning tells players and server owners what is played there, and `server_config` warns by it (section 4). Another name is written with a warning, as some community maps go without (`Night_Time`). Refused are: such a beginning alone; the name of a stock map in any case, as a loose `.cs` of that name would replace the stock map's own script; the name of a script that maps load, such as `DMstdLib`; a name Windows keeps for a device, such as `con` |
| `teams` | list of `red`, `blue`, `yellow`, `purple` | all four | the `$server::AllowTeam...` lines (`true` for those named). In the Create Game screen a team left out by `AllowTeam...` alone comes back as soon as the host picks a game type; `disableTeam...` keeps it out, so with fewer than four named the tool writes both (`disable_teams`) [E, retail 1.000 and 1.004]. At least one; at least two for `tdm` ("All TDM's must include at least 2 teams") and `ctf` ("All CTF's must include 2 or more teams"). In plain deathmatch every player is on red whatever this says ("For straight DM's, everyone is red") |
| `disable_teams` | list of team colours (may be empty) | the teams not in `teams`; with all four in `teams`, `ctf` writes four `false` lines and `dm`, `tdm` write none | the `$server::disableTeam...` lines, `true` for those named. The stock maps that allow fewer than four teams set each to the opposite of its `AllowTeam` (the default); `CTF_Template.cs` sets all four of each `true`, for the mapper to edit: left so, the Create Game screen closes every team, while a dedicated server allows all four, since it reads only `AllowTeam...` [E, retail 1.000 and 1.004]. A team named in both lists is written, with a warning. Team maps of other kinds set them too (`WAR_Martian_Standoff.cs`, `Starsiege_Football.cs`), and so does the stock deathmatch map `DM_City_on_the_Edge.cs` ("what can the server admin choose for available teams": Yellow and Purple `true` beside `AllowTeam` Red and Blue); the stock deathmatch maps that allow all four teams leave them out. Only the Create Game screen reads them: a `true` greys that team's box, so the team cannot be picked; a dedicated server never reads them [E, retail 1.000 and 1.004] |
| `ctf` | `{"max_flag_count", "flag_value", "carrier_value", "kill_points", "death_points", "flag_time"}` | 8, 5, 2, 1, 1, 240 | `ctf` only; any key may be left out (its default is written: `CTF_Template.cs`'s value, but for `max_flag_count`; see below). `$maxFlagCount` (flags a team needs to win; 1 or more), `$flagValue` (points for a capture), `$carrierValue` (points for killing a flag carrier), `$killPoints`, `$deathPoints`, `$flagTime` (seconds a carrier may hold a flag before it goes home; 1 or more). Each 0-999999 |
| `music` | list of track names, one or more | not written | `onMissionLoad()` with `cdAudioCycle(...)`. The 12 names the stock 1.004 `cdAudioTracks.cs` registers, in track order: `Yougot`, `Newtech`, `CloudBurst`, `SS4`, `Purge`, `Mechsoul`, `SS3`, `Watching`, `Terror`, `Gnash`, `Cyberntx`, `SS1` (tracks 2 to 10 and 12 to 14; a commented-out list of 16 above them registers nothing). The stock multiplayer maps name 3 or 4, Dynamix's scripts of other kinds 1 to 4, community maps 1 to 7 (`cdAudioCycle("Gnash");`; `TDM_Buzzbum.cs` names five); no script or document gives a maximum. A name is taken in any case and written as given: stock maps write `"Cloudburst"` and `ss4` [S]. A name of plain text that the stock file does not register is written with a warning, in every kind: it plays only on a server whose `cdAudioTracks.cs` registers it (the community release `nightfall_v1.1`'s registers `"SS2"`, which `OV_Anvil.cs` names, `"SS5"`, `"Impact"`, `"Teaser"` and `"March"`) |
| `mission_log` | true/false | false | with `music` only: `true` keeps `logStandardMissionStart();` in the map's `onMissionLoad()` (the mission log's "Mission Started" line, written only when the server keeps a mission log). The templates and 23 of the 24 stock maps with an `onMissionLoad()` of their own leave it out; `CTF_Balance_of_Power.cs` keeps it. Without `music` the map writes no `onMissionLoad()` and the library's own, which writes the log, stays |
| `planet_sound` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus` | not written | the ambient sound of the planet, `iceSounds();` etc. in `onMissionStart()`: the functions of the stock `missionStdLib.cs` (`DM_Template.cs` lists nine of them; `titanSounds()` is used by five stock maps). **Six of them play no sound:** `europa`, `mercury`, `moon`, `pluto` and `temperate` are empty there, and in `titanSounds()` the only sound is commented out [S]. They do no harm; every kind that takes a planet warns of them. The others need the mission's `World\terrain` object |
| `weather_sound` | `avalanche`, `earthquake`, `meteor`, `storm`, `wind` | not written | a weather sound before the planet's, as stock `CTF_Winter_Wasteland.cs` writes `windSounds();` then `iceSounds();`. `missionStdLib.cs` marks each "for" a planet (avalanche Ice, meteor Titan, earthquake Mercury, storm Temperate, wind Mars); stock pairs wind with ice too, so any pair is accepted. They need the mission's `World\terrainPal` object |
| `pads` | `{"heal_rate", "ammo_rate", "pad_wait_time", "zen_wait_time"}`, all four | not written | `dm` and `tdm` only: see below. The tool writes the four together, as `DM_Cold_Titan_Night.cs` and three other stock maps do (`DM_Moonstrike.cs` sets three, without `$padWaitTime`; `WAR_Martian_Standoff.cs` three, without `$zenWaitTime`) |
| `ai_respawns` | an object with a list `groups` | not written | computer vehicles that are destroyed come back. See "Computer vehicles that come back" below |
| `player_pods` | `"meteor"` | not written | a fireball comes down from the sky where a player drops in. See below |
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

**The flag limit.** A team wins with 8 captured flags when you give no `max_flag_count`. All six stock `CTF_` maps set 8;
Dynamix's `CTF_Template.cs` says 4. Up to version 1.3 of this tool the default was 4. **To keep 4, write it in the spec:**
`"ctf": {"max_flag_count": 4}`.

### Example: computer vehicles that come back

Without this, a computer vehicle that is destroyed is gone until the map starts again. With `ai_respawns` it comes back.
You choose the way for each group of vehicles:

- **`"normal"`**: after a while it simply stands there again.
- **`"pod"`**: after a while it falls from the sky in a drop pod, like a meteor.
- **`"ship"`**: a dropship collects four of them, flies in and sets them down. **Shoot the ship down before it has unloaded,
  and the vehicles aboard never come back.** All but one: he jumps out if the ship is still high in the air.

This spec is for a team deathmatch. The group `walkers` comes back by pod, the group `riders` by ship. The fireball also
comes down where a player drops in:

```json
{"kind": "map_script", "author": "YourHandle", "game_type": "tdm", "mission_name": "TDM_My_Map",
 "teams": ["yellow", "purple"], "player_pods": "meteor",
 "ai_respawns": {"wait": 90, "groups": [
   {"group": "MissionGroup/AI/walkers", "way": "pod"},
   {"group": "MissionGroup/AI/riders", "way": "ship", "place": "MissionGroup/AI/landing"}]}}
```

What to do:

1. In the mission editor, make the groups in your `.mis` and put the computer vehicles into them. The names are your own; a
   *path* is the names from `MissionGroup` down to the object, with `/` between them.
2. Put a marker with the name `landing` where the ship shall come down, on open ground: 100 m free all round.
3. Build the script. Copy it **and `respawnLib.cs`** into the game's `multiplayer` folder, beside your `.mis`. Players need
   nothing new as long as your map uses the terrain of a stock map. Two community readmes say so; it was not run here.
4. **On a dedicated server, set `TeamPlay` to `TRUE` and the two teams in the server config.** Without team play the library uses
   pods in place of the ships, and says so only on the console.
5. Play it and look at the console. The library tells there what went wrong: search for `respawnLib:`.

**Nothing of this has been run in the game yet.** The library was read, checked and tried in a simulation of the script
only. Its own head has a list of what is not known.

### The same example: what the script holds

The library is loaded after the stock ones. Below it stand the settings you changed:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// Settings of respawnLib.cs that this map changes
$rwn_wait = 90;
```

The groups are named when the first player drops in, and everything stops when the mission ends:

```
function onMissionStart()
{
   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI/walkers", "pod", "", "");
   rwn_add("MissionGroup/AI/riders", "ship", "MissionGroup/AI/landing", "");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map: what respawnLib.cs still had running stops
   rwn_stop();
}
```

The game calls `vehicle::onDestroyed()` at every death. The stock library has this function already, with the death messages
in it. A map that writes its own replaces it, so the script holds a copy of the whole stock function and one line more:

```
   // added by this map: the computer vehicle comes back later
   rwn_onDestroyed(%destroyed);
}
```

### The keys of `ai_respawns`

`groups` is required: one item for each group of vehicles.

| key of a group | value | default |
|---|---|---|
| `group` | the path of the vehicles' group | required |
| `way` | `"normal"`, `"pod"` or `"ship"` | required |
| `place` | the path of a marker or of a group of markers | each comes back where it stood at the start |
| `orders` | the path of what they guard when they are back | each guards the place where it stood at the start |

- **The vehicles stand in the group itself.** Those in a group inside it are not seen. Put one side only into a group.
- **`place`**: with a group of markers, one is taken at random. A group of drop points will do as well. A ship needs a place:
  `build` warns without one.
- **`orders`**: with a group of markers, they patrol from one to the next.
- **`place` and `orders` must not be one of the vehicles that come back**, nor their group. What comes back is a copy without a
  name, so after the first death nothing has that path any more.
- `build` refuses such a group. For a path inside the group it warns: only you know whether a marker stands there or a vehicle.
- **At the start the vehicles have no order from this script.** Only those that come back get one. To give the first order
  yourself, write a line of this form at the end of `onMissionStart()` (stock `cin_HA.cs`):
  `order("MissionGroup/AI/walkers", Guard, "MissionGroup/AI/path");`
- **`"ship"` is refused for `dm`.** In a deathmatch every vehicle is everybody's enemy: the vehicles a ship has brought would
  shoot at it.

### If you add lines of your own

Three things of `respawnLib.cs` matter to what you write yourself:

- **On a map with ships, do not hold computer vehicles in place** with `order(..., HoldPosition, true);`. A ship that leaves is
  deleted. If a held vehicle was aiming at it, the server can end at the vehicle's next order. This was read in the 1.004 program,
  not seen.
- **A vehicle can have an `onDestroyed()` of its own**, a function that begins with its name or its script class. Then the script's
  `vehicle::onDestroyed()` is not called for it, and it does not come back. Write `rwn_onDestroyed(%destroyed);` into that
  function.
- **Do not end the map with `isGroupDestroyed()`** of a group that comes back by ship. While all of them wait for the ship, the
  group counts as destroyed.

### The settings of `ai_respawns`

They stand beside `groups`, and all may be left out. A setting is written into the script only when it is not the library's own value:

| setting | what | default |
|---|---|---|
| `wait` | seconds from the death to the return; for `"normal"` and `"pod"` | 60 |
| `pod_height` | metres above the ground where a pod starts, 100 to 10000 | 3000 |
| `pod_sound` | `true`: everybody hears a meteor at each pod | `false` |
| `ship_load` | how many vehicles a ship carries, 1 to 8 | 4 |
| `ship_longest` | seconds after which a ship comes even if it is not full; 0: never | 180 |
| `ship_hover` | seconds a ship stays over its place before the vehicles are out | 20 |
| `ship_lost` | `"for_good"`: who was in a ship shot down never comes back; `"next_ship"`: they wait for the next one | `"for_good"` |
| `ship_jumper` | `true`: one of those aboard gets out of a ship that is shot down; `false`: nobody | `true` |
| `human_ship` | the ship for human vehicles, by its number | 130 |
| `cybrid_ship` | the ship for Cybrid vehicles, by its number | 92 |

- **When a ship sets out:** as soon as `ship_load` vehicles of the group wait for it; or when none of the group is left alive;
  or `ship_longest` seconds after the death of the one that waits longest. So give a group with `"ship"` at least four
  vehicles. `build` cannot count them in your `.mis`: it reminds you, but not with `"ship_load": 1`.
- **It takes 10 seconds at least until a ship sets out**, also when it is full. So a `ship_longest` from 1 to 9 works like 10.
- **The one who gets out** (`ship_jumper`):
  - He jumps when the ship is shot down on its way in and is more than 60 m above the ground. He starts beside it, lands and goes to
    his post. Everybody reads `One got out!`
  - He climbs out when the ship lies on the ground and cannot fly any more. It blows up a few seconds later.
  - A ship that is shot down lower, or over its landing place, takes all of them with it.
  - One who is alone aboard gets out too. So a last vehicle is not lost with its ship.
  - A ship whose engines are shot out while it still flies tells the script nothing [E, 1.004]. If it falls and breaks up, nobody gets
    out.
  - The jump is an idea of the library's: no known script has it.
- **What is lost with a ship stays lost until the map is loaded again**, also when all players have left. If you want the next player to find
  every vehicle, let the map end when the last one leaves. `TDM_Respawns.cs`, the library's example map, shows how: its
  functions `player::onRemove()` and `rwnmap_empty()`. The generator does not write them.
- **The ships:** 130 Terran Dropship, 111 Knight's Dropship, 132 Conveyor, 92 Cybrid Dropship. No other number is taken: these
  four carry vehicles in Dynamix's campaign.
- **A height of 3000 m** is a fall of 7 or 8 seconds.
- **The game folder needs its folder `Temp`.** What comes back is a copy of the wreck, and the game writes a file there to
  make the copy.
- **Do not delete the wrecks yourself.** Without its wreck a vehicle does not come back.

### Capture the flag with computer vehicles

`CTFstdLib.cs` counts the vehicles of each team, and hides a team's flag when none is left. It adds only the players'
vehicles but takes off everybody's. So the death of a computer vehicle can hide the flag of its team while players are still
there [S, read; not run].

A capture the flag script with `ai_respawns` therefore has one line more, the first in its `vehicle::onDestroyed()`. **It is
a proposal of the library's: no known script has it.** The script says so beside the line:

```
   if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);
```

### A fireball for the players: `player_pods`

`"player_pods": "meteor"` shows a falling fireball where a player drops in. The player's vehicle stands there at once, as
always, and nothing is left on the ground. It works in all three game types, with `ai_respawns` or without. The script then
has a copy of the stock library's `vehicle::onAdd()` with the call `rwn_playerPod(%this);` as its last line.

`"inside"`, the player's vehicle carried down in the pod, is refused. Com. Sentinal's scripting tutorial says that a player's
vehicle in a pod "has a tendency to crash the game". Two maps by Velax do it at every drop-in, so it may work. It is refused here
until it has been tried with this library.

## 6. Refusals and warnings

A refused spec writes nothing. All refusals are listed at once, each as `key: message`, in the order the checks run.

| refusal | why |
|---|---|
| the spec is not an object; `kind` missing or not one of the eighteen | |
| a key the kind does not know (also inside `vehicles`, `pads`, `ctf`, ...) | a misspelt key would be silently ignored |
| a required key missing (`author`, `hostname`, `missions`, `game_type`, `mission_name`; `teams` with team play; all four `pads` values) | |
| a fixed choice in the wrong case or not in the list | the message gives the right spelling |
| text that is not printable ASCII on one line; `"` or `\` in text written inside `"..."` | the game reads plain ANSI text; a quote would end the string early. The message names the first wrong character, its place and what stands before it: `Character 2, after "J", is a letter with two dots: write oe (U+00F6)`. Texts from a word processor often hold curly quotation marks and long dashes |
| `hostname` empty, of spaces only, or 22 characters or more | stock: "Must be less then 22 characters" |
| a number that is not whole, a `true`/`false` or text where a number belongs, or outside its range | the ranges in sections 4 and 5; 999999 at most, since a number of 7 digits or more turns into `1.23456e+06` once the script computes with it (1.004; retail 1.000 rounds the last digit, `1.23457e+06`) |
| `true`/`false` expected and something else given (`1`, `"yes"`) | |
| a mission that is not a stock map, without `custom_maps_ok` | a stage naming a map that does not exist stops the cycle and leaves the server with no mission |
| a mission name with a folder (`/`) or ending in `.mis` or `.cs` | the stock `loadMission()` adds `".mis"` and `".cs"` itself |
| a mission name with one of `:` `*` `?` `<` `>` `\|` | no file can have such a name |
| a stage that is only `DM_`, `TDM_` or `CTF_` | the rest of the name is missing |
| a `log_file` with a folder, with another ending than `.txt` or `.log`, or longer than 31 characters | this tool's own limits |
| a `log_file` named `console.log` or `readme.txt`, or by a word Windows keeps for a device (`con.txt`) | the first two are files of the game's own; no file can have the third |
| a stock team map in a server without team play | the config's `$server::TeamPlay` stands on a dedicated server |
| `start_stage` past the last mission | |
| `teams` without team play; fewer than two with it; a colour twice or unknown | |
| `team_damage` with `"exe": "1000"` | retail 1.000 has no `$server::TeamDamage` |
| an item id the stock data do not define, an id twice, `"default"` vehicles outside `setAllowedItems()` | |
| a map name that is empty, has characters other than letters, digits and `_`, is only a prefix (`DM_`), or is that of a stock map, of a script that maps load or of a Windows device | |
| fewer teams than the game type needs; `ctf` outside capture the flag; `pads` in capture the flag | |
| an empty `music` list; a track name that is not plain text, is empty or spaces only, or holds `"` or `\`; an unknown sound | |
| `mission_log` true without `music` | it would change nothing |
| `ai_respawns` without `groups`, or with an empty list; a group without `group` or `way` | |
| a path in `ai_respawns` that does not start with `MissionGroup`, has an empty name in it or holds `"` | no object has such a path |
| a group of vehicles named twice | a vehicle comes back in one way only |
| a `place` or `orders` that is itself one of the groups of vehicles | the vehicles are deleted when they come back, and the place with them |
| `"way": "ship"` in a `dm` | the vehicles it brings would shoot at the ship |
| a ship that is not 92, 111, 130 or 132 | the library takes no other: it would use its standard ship |
| `"player_pods": "inside"` | see section 5 |

Warnings do not stop the build: `max_players` above 16; a stage that is not a stock map (with `custom_maps_ok`); a
stock team map in the mission list whose fixed colours `teams` names fewer than two of; on retail 1.000,
`"items_form": "set_allowed_items"` (its `loadMission()` never calls `setAllowedItems()`), and `"all": false` or
`"all": "default"` for vehicles; a server that is not `private` (1.004); a `CTF_` or `TDM_` map of your own without team play, and a `CTF_` one
with other teams than blue and purple; an `"on"` that changes nothing, and lists that allow nothing; in a map script a name that does not start with the game type, and a team named in both `teams` and `disable_teams`; with `ai_respawns` a ship
with no `place`, a `place` or `orders` inside a group of the vehicles, the size of a group that comes by ship, ships in a map that `allow_deathmatch` also offers as a deathmatch
(the library uses pods there), and a setting that changes nothing because no group uses it; and in every kind with music, a track name the stock
1.004 `cdAudioTracks.cs` does not register (section 5, `music`), and in every kind with `planet_sound` or `sounds` a planet whose function
plays nothing. That warning also says what to use instead, and which stock mission does so. It leaves this out when the script has a sound of
the weather already.

A message never repeats a number the spec gave (it names the place: `vehicles.on: item 2 ...`), and repeats text only
after it has passed the plain-text test, so a port prints the same bytes.

## 7. Every form it writes, with its source

The lines of `respawnLib.cs` are a form of a library given with this tool, not of a script that has been played; the table
says which. For `server_config` and `map_script`; each other kind has its own table in its section (13-27 and 30).

| form | source |
|---|---|
| the four head lines | this tool's own comment lines |
| `$server::Hostname = "..."; $server::Password = "...";` and each `$server::...Limit`, `TeamPlay`, `DropInProgress`, `AllowMixedTech`, `FactoryVehOnly` assignment, `TRUE`/`FALSE` | stock `Server_DM_ALL.cs`, `Server_TDM_ALL.cs` (the name written whole as in the community's `Server_OV.cs` of Overrun 3.5, by Orogogus, Pincushion and Dolf Kooz) |
| the short comments over them | stock `Server_DM_ALL.cs`'s comments, shortened |
| `$server::AllowTeamRed/Yellow/Blue/Purple = TRUE/FALSE;` | stock `Server_TDM_ALL.cs`, `Server_CTF.cs` (that order) |
| `$server::TeamDamage = TRUE/FALSE;` | the 1.003 and 1.004 patch readmes; `Server_OV.cs` (Overrun 3.5) writes `$server::TeamDamage = true;` |
| `$serverHeartBeat = false;` | stock `console.cs` (its mission editor branch) |
| `$Server::HostPublicGame = false;` | **no known stock or community script sets it.** The 1.004 executable sends heartbeats to the master servers only while `$Server::HostPublicGame` and `$ServerHeartBeat` are both true [E, 1.004]; with neither set, a stock 1.004 server stalls about 30 seconds in a host name lookup, about 2 and again about 4 minutes in [R, 1.004] |
| `$missionLogFile = "...";` | stock `autoexec.cs` has it commented out (`// $missionLogFile = "log.txt";`); `RocksServerAdmin.cs` (Rock) sets it from a server's scripts |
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
| the six CTF values before the `exec()` lines | `CTF_Template.cs`; `$maxFlagCount = 8;` the six stock `CTF_` maps |
| `$server::disableTeam... = true/false;` | `CTF_Template.cs`; the stock CTF maps (`CTF_Winter_Wasteland.cs`); for deathmatch and team deathmatch stock `DM_City_on_the_Edge.cs` |
| `function onMissionLoad() { cdAudioCycle("...", ...); }` | the templates; every stock map |
| `// left over from missionStdLib.cs` `logStandardMissionStart();` | stock `CTF_Balance_of_Power.cs` keeps the call; the comment is the form of stock `DMstdLib.cs` |
| `function onMissionStart() { initGlobalVars(); ... }` | `CTF_Template.cs`; `CTF_Winter_Wasteland.cs` ("a necessary call to CTFstdlib.cs") |
| `$healRate = 100; $ammoRate = 3; $padWaitTime = 45; $zenWaitTime = 90;` in `onMissionStart()` | stock `DM_Cold_Titan_Night.cs`, `DM_Heavens_Peak.cs`, `DM_Impact.cs`, `DM_Lunacy.cs` |
| `windSounds();` then `iceSounds();` | stock `CTF_Winter_Wasteland.cs`; the functions are stock `missionStdLib.cs`'s |
| `ZenHeal/ZenAmmo/ZenAll::trigger::onEnter` and `onContact` with `Zen::onEnter(...)` and `Zen::work(...)` | copied from stock `DM_Cold_Titan_Night.cs` (the same in the three other maps above) |
| `exec("respawnLib.cs");`, the `$rwn_...` settings, `rwn_add(...);`, `rwn_onDestroyed(%destroyed);`, `rwn_playerPod(%this);` | the head of `respawnLib.cs`, given with this tool; its example map `TDM_Respawns.cs`. Not yet run |
| `function onMissionEnd() { logStandardMissionEnd(); ... rwn_stop(); }` | the first line is stock `missionStdLib.cs`'s own; the second is `respawnLib.cs`'s |
| `function vehicle::onAdd(...)` and `function vehicle::onDestroyed(...)`, with our line last | the whole function of stock `DMstdLib.cs`, for `ctf` `CTFstdLib.cs`, copied from the file. Tabs are written as spaces |
| `if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);` (`ctf`) | **a proposal** of `respawnLib.cs`'s head: no known script has it |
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
| `stock_maps` | the 24 stock multiplayer maps, each with `team_play` (its script sets `$server::TeamPlay` true) and `allow_teams` (the `$server::AllowTeam...` values its script writes, `{}` for a map that writes none, as `DM_Impact.cs`) and `base_navs` (which of the four base groups hold a nav marker, looked for as Rock's `RocksHorsemen.cs` does). What `mode_on_stock_map` needs of each map: the list below | the retail 1.000 `multiplayer\*.mis` and their `.cs`; the objects by `mis_tree.py` |
| `cd_tracks` | the track names, in track order | the stock 1.004 `cdAudioTracks.cs` (the lines that run, not the commented-out list) |
| `planet_sounds`, `weather_sounds` | the sound functions with no arguments, the weather ones with the planet their comment names. A planet is `true`, or `false` when its function plays no sound (all were `true` before version 1.5) | `missionStdLib.cs` of the stock 1.004 `scripts.vol` |
| `silent_planets` | what is suggested for each planet that is `false` there: `[the sound's name, the text]` | `cs_lint.py`'s own table, for its note `planet-sounds` |
| `commands` | the 763 engine commands of 1.004: name, argument counts, side, whether retail 1.000 has it, usage text; the eight that only retail 1.000 has are in `cs_lint.only_1000` | `cs_command_reference.csv` |
| `cs_lint` | what the checker knows: order keywords and values, speeds, callback names per object kind, vehicle ids per class, team tags, key-bind words, the libraries a map must `exec` itself, the language's keywords, every rule with its severity and text, the commands only retail 1.000 has (`only_1000`: lower case name to `[as written, the 1.003 name or null]`) | `cs_lint.py`'s own tables |
| `sources` | the sha256 of each stock script and table above; the 1.004 data files are represented by the sha256 of `dat_lint.py --dump-facts`'s output over them, not file by file, and `cs_lint.py` by the sha256 of its tables as `cs_lint` holds them, not of the whole file | |
| `libraries` | per community library a kind needs (its file name as the maps `exec` it): `sha256` of the copy the kind was built against, `seen` (an archive or pack it was found in), `version`, `authors` and `date` as the file's own text gives them (`null` where the text names none: the script's head leaves it out and says so), and `functions` (`[name, number of parameters]` of every function it defines, which `check` gives `cs_lint.py`) | the library files of the scripts corpus, each found by its sha256; the functions by `cs_lint.py --list-functions` |
| `own_libraries` | per library given with this tool (`respawnLib.cs`, `horsemenNavs.cs`): `sha256`, `folder` (where it is in the release), `functions` as in `libraries`, and `settings`, each setting with its default. For `respawnLib.cs` also `ships` (the numbers it takes) and `ship_load_max`; for `horsemenNavs.cs` also `places` (its own list of maps) and `nearest` (the shortest way between two bases in it, in whole metres). Never the library's text | the library files |
| `stock_pads` | the functions the stock library has for the 15 kinds of pad and their generators: script class to event to its lines, without comments and indent | `multiplayerStdLib.cs` of stock 1.004 |
| `overrun_range` | how far from its nav marker Overrun lets a player go, in metres | `OVStdLib.cs` 3.5 |
| `horsemen_server` | Rock's server file: `file`, `sha256`, and `maps`, the maps of its list in order | `Rocks4HServer.cs` |
| `stock_callbacks` | the lines of `vehicle::onAdd()` and `vehicle::onDestroyed()` of two stock libraries, which a map script copies. A tab is written as spaces, up to the next multiple of three; blanks at a line's end are left out | `DMstdLib.cs` and `CTFstdLib.cs` of stock 1.004 |
| `stock_scripts` | the name of every script a campaign's mission could be mixed up with, lower case, without `.cs`; for the kinds that name a mission file | the 1.004 `scripts.vol`, main folder, `multiplayer`, `scripts` and the two campaign folders |
| `community_missions` | the missions of Post-Prometheus, Haunts and Traces: name to a list of campaigns; for the same kinds | the campaigns' folders in the scripts corpus |
| `squad_pilots` | the ids of the pilots a squad can have, for each of the two stock pilot files; for the pilots a mission gives as a reward | `DatPilot_hu.cs` and `DatPilot_cy.cs` of the stock 1.004 `scripts.vol` |
| `inventory_planets` | the planets whose stores each of the two stock inventory files puts something into; for the warning of `campaign_folder` | `hu_planet_init.cs` and `cy_planet_init.cs` of the stock 1.004 `scripts.vol` |
| `grounds` | the 24 multiplayer maps and the 35 campaign missions whose ground a project can use: `folder` and `planet` | the `.mis` files of retail 1.000: the volume `<Planet>.Sim.vol` each names |
| `flyers` | the numbers of the vehicles that fly | `datVehicle.cs` of stock 1.004 |
| `terms` | "Free to use and share; not to be sold." | |

For `mode_on_stock_map`, each map in `stock_maps` also has:

- `pads`: each repair or ammo pad with its `name`, script `class`, `path`, place (`x`, `y`) in whole metres, height (`z`) and `reached`. `z` is a text, such
  as `"554.5"`, and goes into the script as it stands. It is the height of the pad's own building; the trigger's, where none
  stands there. `reached` is false when
  another object has the same path, or a name on the path is missing: then no script can name the pad;
- `spoils`: the paths of its turrets and nav markers;
- `drop_teams`, the teams that have drop points of their own, and `middle`, the middle of those drop points;
- `overrun`: the place of the purple nav marker (`nav`) and the script classes of the purple generators (`targets`), or `null`;
- `turrets`: whether the map has a turret with a team; `vehicles`: whether it has computer vehicles;
- `music`, `planet_sound` and `weather_sounds`, as its own script has them;
- `own_handlers`: what its own script has functions for, beside the stock pads. A stock pad is in the list when the map's own
  function for it does something else.

`facts_format` is 2 since version 1.2 (which added `libraries`). Version 1.4 only adds keys: `own_libraries`, `stock_pads`,
`overrun_range`, `horsemen_server`, `stock_callbacks`, and more for each map in `stock_maps`. `commands` and `cs_lint` are not used by the kinds; they are there so that a page built on the facts and
the checker read the same truth. The regular expressions among them (`cs_lint.bind_device_regex`,
`cs_lint.bind_object_regex`) are in Python's syntax as the checker has them: `(?i)` at the start means "ignore case",
which JavaScript writes as the `i` flag. When a source table changes, `facts.json` changes, and `check` fails until the vectors
are written again and the difference reviewed.

## 9. The test vectors and the check

`cs_gen.py vectors DIR` writes, for every vector: its spec (`NAME.json`), and either the script it gives (`NAME.cs`)
or its refusal (`NAME.refused.txt`: one message per line, in order, LF, UTF-8), plus `NAME.warnings.txt` when it warns;
for a `campaign_folder` spec, in the place of `NAME.cs`, the list of its files (`NAME.files.txt`: one path per line, in order)
and each file below a folder of the vector's name (`NAME/campaign/<Folder>/campaign.cs`);
and `facts.json`, `keys.json` (section 29), a `README.md` that says what the folder holds, and `vectors.csv` (`file, sha256, note` for every
other file). There are 352 vectors, 144 that build and 208
refused (version 1.5 had 344): for `server_config` 10 and 20, for `map_script` 23 and 23 (`s01`-`s10`, `m01`-`m23`, `r01`-`r46`, three of the
refusals for no kind or a spec that is not an object), and for the game-mode kinds, named `<prefix>NN_...` and
`<prefix>rNN_...`: `ov` Overrun 7 and 6, `sw` Swarm 6 and 10, `oc` Overrun Convoy 4 and 6, `mi` Mercenaries, Inc. 4
and 8, `pb` Paintball 6 and 13, `ch` Capture and Hold 4 and 5, `na` NASHERC 5 and 13, `hu` Hunter 4 and 7, `cp` campaign
definition 6 and 6, `cn` campaign news 8 and 15, `ct` campaign timeline 6 and 13, `cm` campaign mission 13 and 15, `cf`
campaign folder 10 and 13, `fh` Four Horsemen 6 and 4, `mo` a mode on a map of the game 14 and 15, `ci`
cinematic 8 and 13. Beside them there are 37 project files, 11 that build and 26 refused (`pj01`, `pjr01` and so on; section 31). `NAME.json` is then the
project, `NAME.files.txt` lists its files with `ss-built.txt`, and `NAME.notes.txt` holds the notes. Where `NAME.at_hand.json` is there, it is the third argument
of `check_project()`. A script that needs a library is linted with that library's functions known (from `facts.json`'s
`libraries` and `own_libraries`, given to `cs_lint.py` as `--lib`). Every key is used by a vector that
builds, so every form written is gated byte for byte; every refusal and every warning the code can give is given by
at least one vector (`test_cs_gen.py` checks both: it finds each `c.err(...)` and `c.warn(...)` of the core and fails
when no vector reaches one). They also cover both line ends, both item forms, whole numbers written `100.0` and `90.0`
(`9e1` in the spec), ids that JavaScript reads or prints differently (`1e21`, numbers past 2^53), and a refused
`team_play` (`r23`: neither true nor false, see section 10).

`cs_gen.py check DIR` rebuilds every vector from its spec and `DIR/facts.json` and compares the bytes; checks each
file's sha256 against `vectors.csv`, `facts.json` included; where the stock scripts and tool tables `facts.json` is
made from are at hand, makes it again and compares (elsewhere it says that `facts.json` was checked by its sha256
only); makes `keys.json` again and compares; and runs `cs_lint.py --json` on every script for both builds (`--exe 1000` and `--exe 1004`), with and without
`--strict`. It passes when every byte matches, the checker finds no syntax error and no finding, and with `--strict`
only the explained finding `mission-log`, and that only on an Overrun map, on a map of `mode_on_stock_map`, or on a map with `music` and without `"mission_log": true` (such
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
- **`mode_on_stock_map`** (section 27) writes no second copy of the other kinds' lines. It makes a spec of `cnh_map` or
  `overrun_map` and calls `cnh_script()`, `overrun_script()` and `mode_options()`. One value goes in that no spec key gives: a base's
  `zen`, 0. The height of a pad, `z` in the facts, is a text: write it as it is, and make no number of it.
- **`cinematic`** (section 30) is the one kind whose numbers may have a point. `cin_units()` turns each into whole units at once
  (hundredths of a second, thousandths of a metre, millionths for a speed): `Math.floor(v * scale + 0.5)`. All sums are made with those,
  and `cin_text()` writes them with a loop, so no decimal number is ever added or printed. `a // b` is `Math.floor(a / b)`; neither is
  below 0. Only `cin_leg()` and `cin_reach()` compute with fractions, with `+ - * /` and `Math.sqrt()`, whose results are the same in both
  languages if the operations keep their order.
- **The libraries given with the tool.** `own_libraries(spec)` gives the names of those the script needs, from the table
  `KIND_OWN_LIBRARIES`. A page that builds such a script offers the library for download beside it.
- **A library's head.** `library_head()` reads `facts.libraries[name]`; its `version`, `authors` and `date` may be
  `null` (`=== null`), and the line leaves each such part out.

- **Types.** JSON object: `v !== null && typeof v === 'object' && !Array.isArray(v)`; array: `Array.isArray(v)`;
  `true`/`false`: `typeof v === 'boolean'` (test it before numbers: Python's `bool` is also an `int`); whole number:
  `typeof v === 'number' && Number.isInteger(v)`; text: `typeof v === 'string'`.
- **Numbers** of all kinds but `cinematic` are written with `String(v)`; the ranges keep them whole and at most 99,999,999 (the dates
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
- **The wrong character** (`bad_char()`, at the end of a plain-text refusal). `ord(s[i])` is `s.codePointAt(i)`: a character such as
  U+1F600 takes two places of a JavaScript string, and Python counts it as one. All before the first wrong character is ASCII, so
  its place is the same in both (`r43`). Line breaks count as one place each. `hex4()` writes the code with a loop.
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

`facts.json`, `keys.json` and each `NAME.at_hand.json` end with `.json` too, but they are no specs: leave them out of steps 1 and 2.

**A vector whose name begins with `pj` is a project file,** not a spec. A page that reads projects takes them the same way, with
`check_project()` and `project_files()` in the place of `check()` and `build()` (section 31). A page that does not leaves them out.

Run the vectors in a headless browser the way the page will run them, compare every row, and report the count that
pass; all 352 specs must.

**Running the gate from the release.** The gate needs the released files only: the vectors folder
(`tools/cs_gen_vectors/`: the specs, outputs, refusals, warnings, `facts.json`, `vectors.csv`, and the folder's
`README.md`, which the gate checks by its sha256 only) for the port, and
`cs_gen.py`, `test_cs_gen.py` and `cs_lint.py` in the `tools/` folder above it for the Python side:

```
python3 -I tools/cs_gen.py check tools/cs_gen_vectors
python3 -I tools/test_cs_gen.py
```

`check` then says `facts.json checked by its sha256 in vectors.csv (the tables it is made from are not here)` and ends
with `OK`; the tests end with `OK (skipped=22)` (the rewrite of the vectors, and tests that read the stock scripts, the
libraries or the description of the project file's format). Neither needs the stock scripts. Each takes some minutes. When `cs_gen.py` changes, the vectors are written again (`vectors`, where the tables are) and checked,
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
    hold the game in the map itself. No shape shared by two maps ([`mods/KING_OF_THE_HILL.md`](mods/KING_OF_THE_HILL.md)), so there is no kind for a map of
    your own. RedPhoenix's mode can be put on a map that came with the game: section 27.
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

1. **Map script that makes its AI.** (Vehicles that stand in the `.mis` and come back: `ai_respawns`, section 5.) A `Pilot` block (an id of 28 or more), vehicles made in `onMissionStart()` with `newObject`,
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
(The sixth of this list, the `.mis` and its script from one file, is in version 1.6: section 31.)

<!-- ==== kind overrun_map: start ==== -->
## 13. `overrun_map`: an Overrun map script

**What it is.** The script of an Overrun map (`<Map>.cs` beside `<Map>.mis`): a few human players on the purple team
hold a base against waves of AI attackers. The game mode is the community library `OVStdLib.cs`; the map script only
names the map, loads the library and sets four kinds of value. The mode itself: [`mods/OVERRUN.md`](mods/OVERRUN.md).

This kind is for a map made for the mode. To play the mode on a map that came with the game, see section 27.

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

This kind is for a map made for the mode. To play the mode on a map that came with the game, see section 27.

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
fixed functions. Three things more it writes when you ask: a group that has to be destroyed (`destroy`), a group that goes along a
path (`patrols`), and the first nav marker (`first_nav`). Everything else is your own code, and the file has a marked place for it.

No mission it wrote was run in the game.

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
| `first_nav` | the path of a nav marker, 200 characters at most: two seconds after the start the player is shown the way to it. Without it he sees no label until he presses N (retail 1.003) | none |
| `patrols` | a list of groups that go along a path, below | none |
| `own_code` | where your own code stands, below | the marked place at the end of the script |
| `mis_made` | `true`: another tool makes the `.mis` from the same project file. It changes only the `readme.txt` of `campaign_folder` | `false` |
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
| `destroy` | the group whose destruction completes it, below | your own code completes it |

The first objective is `missionObjective1` in the script, the second `missionObjective2`, and so on. To complete one alone,
your code writes `missionObjective1.status = *IDSTR_OBJ_COMPLETED;`.

### A group that has to be destroyed

`destroy` completes the objective when every vehicle of a group is destroyed:

| key | value | default |
|---|---|---|
| `group` | the path of the group in the `.mis` | required |
| `class` | the Script Class of its vehicles: letters, digits and `_`, 1 to 31 characters, not beginning with a digit or `ID` | required |

```json
"objectives": [{"short": "Destroy the raiders",
                "destroy": {"group": "MissionGroup/Raiders", "class": "Raiders"}}]
```

**Every vehicle of the group must have that Script Class.** It is a field of the vehicle, and you fill it in in the mission editor. The game
finds the function by it, not by the group's name. The script then holds:

```
function Raiders::vehicle::onDestroyed(%this, %who)
{
   if(isGroupDestroyed("MissionGroup/Raiders") && missionObjective1.status == *IDSTR_OBJ_ACTIVE)
   {
      missionObjective1.status = *IDSTR_OBJ_COMPLETED;
      if(missionObjStatus() == ALL_COMPLETED)
         schedule("forceToDebrief();", 3.0);
   }
}
```

- **It can win the mission.** When this was the last primary objective, the mission ends as won after three seconds, with its rewards. You do not
  have to call `win();`.
- **For an objective that is not primary** it only completes the objective.
- **Two objectives** need two groups and two classes.
- **With `"start": "ignore"`** your own code has to make the objective active first. A group destroyed before that completes nothing.

### Groups on their way

Each item of `patrols` sends one group along a path at the start:

| key | value | default |
|---|---|---|
| `group` | the path of the group of vehicles | required |
| `path` | the path of a marker, or of a group of markers | required |

Each vehicle goes to the nearest marker first and then from one to the next, round and round. They do not keep a formation.

### A file of its own for your code

Without `own_code` you write into the script, at its marked place. The tool can then not write that script again without losing your code.

- **`"own_code": true`**: your code goes into a second file, `mc1_code.cs` for the mission `mc1`. The script loads it with its last line and calls
  your function `init()` when the mission is ready. The tool never writes that file. A function in it replaces one of the same name in the script.
- **`"own_code": false`**: the script has no place for code. This is for a mission that the keys above say completely.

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
| `onSPClientInit()` | starts the planet's sounds, the border, the first nav marker and the patrols, and your `init()` |
| `<class>::vehicle::onDestroyed()` | completes the objective of a group (only with `destroy`) |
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
| a group or a class in two objectives; a class that begins with a digit or `ID`, or is a word of the script language | the script would hold two functions of one name, or one the game cannot read |
| `destroy` with `"start": "ignore"` and `"own_code": false` | nothing could make the objective active |
| a group in two items of `patrols` | it can follow one path only |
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
- `destroy` with `"start": "ignore"`.
- A track the stock game does not have.
- A vehicle as a reward that no known campaign gives. Its number may be meant for a weapon: 150 is the SMART gun as a weapon, and
  something else as a vehicle.
- A pilot the two stock pilot files do not have. The campaign's own pilot file must have him.

### Not offered

- **Enemies, other orders, triggers, talk and `Pilot` blocks.** In every mission read they are the mission's own.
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
| the function of `destroy` | stock `CE2.cs`, `Convoy::vehicle::onDestroyed()`, with one group in the place of three. **As a whole it is in no script** |
| the line of `first_nav` | stock `HA0.cs`, `initPlayer()` |
| the line of a patrol | stock `HA0.cs`, `initGuard()`; a path in the place of a number as in `CE2.cs` |
| `init();` in `onSPClientInit()` | stock `HC2.cs`, `CA4.cs` |
| `exec("mc1_code.cs");` | Post-Prometheus loads its library so, `exec("PPcampaignStdLib.cs");` in `aa1.cs`. That each mission has such a file of its own is a proposal of this tool |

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

**A mission** has the keys of section 24, but not `next_mission`: the order of the list says it. **To build again after you have
written code,** give every mission `own_code`, or work with a project file (section 31): your code then stands in files the tool never writes.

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
| a mission named like the file for another one's code: `dr1_code` beside `dr1` with `own_code` | its script would be written over your code |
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

<!-- ==== kind four_horsemen: start ==== -->

## 26. `four_horsemen`: more maps for Rock's Four Horsemen

**What it is.** Four Horsemen is a game by Rock for a dedicated server. Four strong Hercs, driven by the computer, patrol a
deathmatch map, and the players hunt them together. This kind lets the game run on maps that Rock did not choose: your own, or
one from another player.

**Why a map needs it.** The Horsemen drive from base to base. On a map with no bases Rock's script searches for the next one
for ever, and the server hangs. That was read in his script, not tried.

**You may not need it.** On a map that is in no list, `horsemenNavs.cs` takes up to four drop points of the map as bases by itself.
Use this kind when you want to choose the places.

**What it writes.** One small file, `horsemenMaps.cs`, with the places of the bases for each map. No map is changed, and players
download nothing for it.

**Nothing of this has been run in the game yet.** Try it on a server of your own first.

### Words used here

- **Dedicated server:** a server started on its own, for others to join.
- **Server file:** the script a dedicated server is started with. Rock's is `Rocks4HServer.cs`.
- **Base:** here only a hidden marker the Horsemen steer by. Nothing is built, and players see nothing.

### What you need

1. **Rock's game**, version 1.1: `RocksFourHorsemen.zip`, from rockshq.com (2002). Set it up as the `RocksGameScripts.doc` in it
   says. It is not included here. How the game is played: [`mods/ROCKS_GAME_SCRIPTS.md`](mods/ROCKS_GAME_SCRIPTS.md).
2. **`horsemenNavs.cs`**, a library given with this tool. It makes the bases. `build` says where the file is.

### Example: two maps

**1. The spec.** Two maps with four bases each. `x` counts the metres to the east, `y` those to the north; a negative number
means west or south:

```json
{"kind": "four_horsemen", "author": "me", "maps": [
  {"mission": "DM_My_Map", "bases": [{"x": -1200, "y": 800}, {"x": 1300, "y": 750},
                                     {"x": 1100, "y": -900}, {"x": -1000, "y": -1100}]},
  {"mission": "DM_Old_Quarry", "bases": [{"x": 0, "y": 1500}, {"x": 1400, "y": 0}, {"x": 0, "y": -1500}, {"x": -1400, "y": 0}]}]}
```

**2. Build it:** `python3 -I tools/cs_gen.py build myspec.json horsemenMaps.cs`. This is what the file does:

```
exec("RocksStuff\\horsemenNavs.cs");

// The bases of each map: map, base, metres to the east, metres to the north
hmn_place("DM_My_Map", "YellowBase", -1200, 800);
hmn_place("DM_My_Map", "RedBase", 1300, 750);
hmn_place("DM_My_Map", "BlueBase", 1100, -900);
hmn_place("DM_My_Map", "PurpleBase", -1000, -1100);

hmn_place("DM_Old_Quarry", "YellowBase", 0, 1500);
```

The other three lines of the second map follow. The colours are only names: your first base gets the first one, and so on.

If you check the file with `cs_lint.py`, give it both files, `horsemenMaps.cs` and `horsemenNavs.cs`. Else it does not know
`hmn_place()`.

**3. Copy** `horsemenMaps.cs` and `horsemenNavs.cs` into the folder `RocksStuff` in your Starsiege folder, beside
`RocksHorsemen.cs`.

**4. Load it.** Make a copy of `Rocks4HServer.cs`, so that you can go back. Then open `Rocks4HServer.cs` itself in Notepad and write
this as the very last line. If a line that loads `horsemenNavs.cs` is there, put this one in its place:

```
exec("RocksStuff\\horsemenMaps.cs");
```

**5. Put the maps on the server's list.** It is in the same file. Rock's own list ends with an empty line, `Stage5`. Write these
in its place:

```cs
$MissionCycling::Stage5 = "DM_My_Map";
$MissionCycling::Stage6 = "DM_Old_Quarry";
$MissionCycling::Stage7 = "";
```

The head of your file has these lines too. There each has two slashes in front, `//`: take them away when you copy. A line that
starts with `//` is only a comment, and the server passes over it.

- Leave no number out, and keep the empty line at the end. Without it the longer list of a stock file would go on below yours.
- For a first try, put your map at `Stage0`: the server starts with that one.

**6. Start the server, join it and look at its console.** For the first map it should say:

```
horsemenNavs: DM_My_Map: 0 bases found, 4 made
```

If it says something else, the page `README.md` beside `horsemenNavs.cs` has a list of what each line means.

### The spec keys

`maps` is required: a list with one item for each map. An item has two keys, both required:

| key | value |
|---|---|
| `mission` | the map's file name without `.mis` |
| `bases` | a list of two to four places, each with `x` and `y` in whole metres, -12288 to 12288 |

- **Capitals do not matter** in the map's name.
- **Your map may have a base already,** a nav marker in a group `YellowBase`, `RedBase`, `BlueBase` or `PurpleBase`. Then the map's own
  stays, and yours for that colour is not made. The console says for example `1 bases found, 3 made`. This tool does not see your
  `.mis`, so it cannot warn you.
- **The limits of `x` and `y`** are the edges of the terrain in the stock maps.
- **`line_end` and `exe`** (section 3) work here too. `exe` changes nothing in this file.

### Choosing the places

- **Give four, far apart.** Rock chose his maps "because they have four well spread-out bases".
- **Look at the ground between them too.** The Horsemen come down in the middle of the four and drive a little over half the way
  to each. Steep hills and buildings on that way are bad.
- **Leave out** cities, mazes and small arenas. Rock warns that computer drivers get lost or stuck there.
- **Leave out maps with computer vehicles of their own.** The game counts each one destroyed as a Horseman.
- **To read a place:** the mission editor's tree shows a number beside each object. In the console,
  `echo(getPosition(8282, x));` prints how far east the object 8282 stands, and `y` in the place of `x` how far north.
- **A map from another player** may have functions that replace Rock's. Then nothing happens, or only a part.
  [`mods/ROCKS_GAME_SCRIPTS.md`](mods/ROCKS_GAME_SCRIPTS.md) says how to mend such a map.

### Which stock maps need it

| stock maps | what happens |
|---|---|
| `DM_Impact`, `DM_Mercury_Rising`, `DM_Sacrifice_to_Bast` | no bases that Rock's script finds. `horsemenNavs.cs` has places for them already; yours count if you give some |
| `DM_City_on_the_Edge` | two bases of its own, red and blue. They stay. Of yours only the first (yellow) and the fourth (purple) are made |
| the other twelve `DM_` maps, Rock's five among them | four bases of their own. An item for one changes nothing |

`build` warns for each of these.

### Refusals

- no `maps`, an empty list, or an item that is not an object;
- a map's name that is missing or empty, has one of `"` `\` `/` `:` `*` `?` `<` `>` `|` in it, a space at its start or end, or ends in
  `.mis` or `.cs`;
- the same map twice: write all its bases into one item;
- fewer than two bases, or more than four. Rock's script knows four names;
- a base without `x` or `y`, a number that is not whole, or a place off the terrain;
- two bases of a map on the same place.

### Warnings

- fewer than four bases;
- a base near one that `horsemenNavs.cs` keeps, because you left that colour out;
- two bases less than 896 m apart. That is the shortest way between two bases in the list of `horsemenNavs.cs`;
- a stock map that has bases, or that is in the list of `horsemenNavs.cs`: the table above;
- a stock team map. Rock's game is for deathmatch.

### Not offered

- **Rock's files.** They are his. His settings, such as the number of rounds, are lines at the top of his script.
- **The server's list of maps in the generated file.** It could set the list, as it is loaded last. But it would replace, without
  a word, a list you have changed. So the head gives you the lines.
- **Places chosen by the tool.** It does not see your map.

<details>
<summary>Where this comes from</summary>

| what | source |
|---|---|
| `exec("RocksStuff\\...");` as the last line of the server file | Rock's `Rocks4HServer.cs`, which loads his script so [C]; the head of `horsemenNavs.cs` |
| `hmn_place(map, base, x, y);` | `horsemenNavs.cs`: its head, "ADDING A MAP", and its own list. Not yet run |
| the four names and their order | Rock's `RocksMakeAreaNavs()` in `RocksHorsemen.cs` [C] |
| `$MissionCycling::StageN = "...";`, the empty last one too | `Rocks4HServer.cs` [C] |
| 0.6 of the way to each base | `RocksMakeAreaNavs()` [C] |
| which stock maps have bases | the 24 stock multiplayer `.mis`, looked at as Rock's `RocksGetBaseNav()` looks: an object named `nav...` or `Nav...` right in the group [S] |
| 12288 | the terrain of all 75 stock missions [S] |

- **A place given twice:** the later `hmn_place()` replaces the earlier (read in the library). So your places replace those of
  `horsemenNavs.cs` for the same map and colour, and a colour you leave out keeps the library's.
- **The list in the server file:** Rock's first line loads the stock `Server_DM_ALL.cs`, whose list has more stages than his. His
  empty `Stage5` stands before the rest of them.

</details>
<!-- ==== kind four_horsemen: end ==== -->

<!-- ==== kind mode_on_stock_map: start ==== -->
## 27. `mode_on_stock_map`: a game mode on a map of the game

**What it is.** A script that lets you play a community game mode on a multiplayer map that came with the game. There are three
modes:

- **`capture_and_hold`**: teams take bases by powering down on them, and score for as long as they hold them;
- **`king_of_the_hill`**: one player takes the throne and is King, and the others hunt the King;
- **`overrun`**: all players together defend a base against waves of computer vehicles.

**How it works.** The map is copied and not changed. Its repair and ammo pads get a second job: they become the bases, the throne
or the start button. Each pad goes on working as a pad.

**Nothing of this has been run in the game yet.** Each line comes from a script that is known, but no known script puts them
together like this. Try it with a friend before you tell others about it.

### Words used here

- **Stock map:** a map that came with the game.
- **`.mis` and `.cs`:** a map is two files of the same name. The `.mis` holds the objects, the `.cs` is the script.
- **Pad:** the place where a powered-down vehicle is repaired or reloaded. In the names below, `Heal` repairs, `Ammo` reloads,
  and `Zen` does both.
- **Library:** a script that the maps of a mode share. It holds the rules of the mode.
- **Server file:** the script a dedicated server is started with.

### What you need

The library of the mode, which is not included here. The head of your script names it, with its sha256.

| mode | files | found in | how it is played |
|---|---|---|---|
| `capture_and_hold` | `CnHStdLib.cs` v1.003 by Orogogus | `cnhpack.zip` | [`mods/CAPTURE_AND_HOLD.md`](mods/CAPTURE_AND_HOLD.md) |
| `king_of_the_hill` | `KOTHstdLib.cs` and `multiplayer.strings.cs` by RedPhoenix | `king_of_the_hill.zip` | [`mods/KING_OF_THE_HILL.md`](mods/KING_OF_THE_HILL.md) |
| `overrun` | `OVStdLib.cs` 3.5 by Orogogus, [OF] Pincushion and SDS Dolf Kooz | `overrun35.zip` | [`mods/OVERRUN.md`](mods/OVERRUN.md) |

### Example: Capture and Hold on The Guardian

**1. The spec.** Two bases. Each has a pad of the map and a name of your own. The map also has two turrets in each
base, 140 to 360 m from the pad. They are *spoils*: they go to the team that takes the base.

```json
{"kind": "mode_on_stock_map", "author": "YourHandle", "mode": "capture_and_hold",
 "stock_map": "DM_The_Guardian", "mission_name": "CnH_Guardian",
 "bases": [
   {"pad": "RedHeal", "name": "the Red Base",
    "spoils": ["MissionGroup/RedBase/Turrets/T1", "MissionGroup/RedBase/Turrets/T2"]},
   {"pad": "BlueHeal", "name": "the Blue Base", "points": 15,
    "spoils": ["MissionGroup/BlueBase/Turrets/T1", "MissionGroup/BlueBase/Turrets/T2"]}]}
```

**2. Build it:** `python3 -I tools/cs_gen.py build myspec.json CnH_Guardian.cs`. This part of the script is what is new. The first
line is the game's own, the second calls the library:

```
function RedHeal::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_HEALPAD, true, true);
   Capture::trigger::onEnter(%this, %object);
}
```

**3. Copy the map.** Open the folder `multiplayer` in your Starsiege folder. Copy `DM_The_Guardian.mis`, and name the copy
`CnH_Guardian.mis`. Do not change it, and do not touch `DM_The_Guardian.ted.vol`: that is the ground, and your map uses it too.

**4. Put `CnH_Guardian.cs` and `CnHStdLib.cs`** into the same folder.

**5. Try it.** Start the game, choose Multiplayer, create a game with the map `CnH_Guardian` and **choose team play**. Take the yellow
or the purple team. Drive onto the repair pad of the red base and power down. After 5 seconds everybody should read:

```
<your name> seizes the Red Base for Yellow Team!
```

The two turrets there should now be yours. After a minute your team gets 10 points.

**6. On a dedicated server** the game reads team play and the teams from the server file, once, at its start. This spec makes one:

```json
{"kind": "server_config", "author": "YourHandle", "hostname": "Guardian Hold", "missions": ["CnH_Guardian"],
 "custom_maps_ok": true, "team_play": true, "teams": ["yellow", "purple"]}
```

Add one line to that file by hand. It is the number of points that wins:

```cs
$server::PointLimit = 500;
```

Put the file into your Starsiege folder and start the server with `Starsiege.exe -s <the name of the file>`.

**What players need:** nothing new. The ground of the map came with their game. Two readmes of other community maps say that this
is enough; it was not tried here.

### The spec keys

For every mode:

| key | value | when you leave it out |
|---|---|---|
| `mode` | `capture_and_hold`, `king_of_the_hill` or `overrun` | required |
| `stock_map` | the stock map's name without `.mis`, in any case | required |
| `mission_name` | the new name: letters, digits and `_`. It starts with `CnH_`, `KOTH_` or `OV_`. Choose a name that no file in the folder has yet | required |
| `music` | a list of tracks (section 5) | the stock map's own music |
| `planet_sound` | a planet (section 5) | the stock map's own sound |

A pad is given by its name, such as `"YellowZen"`, or by its path, such as `"MissionGroup/triggers/YellowZen"`. Capitals do not matter,
and `/` and `\` are both right (in a JSON file a `\` is written twice). The list is under "The pads of the stock maps".

#### `capture_and_hold`

| key | value | when you leave it out |
|---|---|---|
| `bases` | a list with one item for each base | required |
| `teams` | two to four of `red`, `blue`, `yellow`, `purple` | yellow and purple. On a map without their drop points, the two teams it has |

A base has these keys:

| key | value | when you leave it out |
|---|---|---|
| `pad` | a pad of the map | required |
| `name` | text, for the messages | required |
| `points` | what the base pays its team each time | 10 |
| `seconds_to_hold` | the seconds between two payments | 60 |
| `spoils` | a list of paths of turrets and nav markers that go to the team | none |

**To see the paths** of a map's turrets and nav markers, write a wrong one: the message lists them all.

#### `king_of_the_hill`

| key | value | when you leave it out |
|---|---|---|
| `throne` | a pad of the map | the pad nearest the middle: see "The pads of the stock maps" |
| `team_play` | `true` or `false` | `false`, a deathmatch |
| `teams` | two to four colours | red and blue. On a map without their drop points, the two teams it has |
| `king_range` | metres from the throne at which the King loses the crown | 200 |
| `warn_range` | metres at which the King is warned, smaller than `king_range` | 150 |

- **The script puts a flag on the throne,** so that players find it.
- **The mode's texts** are in `multiplayer.strings.cs` from the same zip. Put it into the main Starsiege folder. Only one file of that
  name can be there: it takes the place of another mod's.
- **What players need:** no `.mis` and no `.cs`. But a player without the mode's `multiplayer.strings.cs` may not see the text of
  the rules.
- **Only a player can take the throne.** The script lets no computer vehicle do it. Without that test, one that drives onto the pad
  would close the throne: nobody could become King until a computer vehicle is destroyed.
- **The library has some faults.** [`mods/KING_OF_THE_HILL.md`](mods/KING_OF_THE_HILL.md) lists them, with the repairs.
- **If you check the script** with `cs_lint.py --mis`, it warns that `MissionGroup\xKingFlag` is not in the `.mis`. That is right: the
  script makes the flag.

#### `overrun`

| key | value | when you leave it out |
|---|---|---|
| `start_pad` | the pad that starts the game | the pad nearest the purple base: see "The maps for Overrun" |
| `attacker_tech` | 1 Cybrid, 2 human, 3 mixed | 1 |
| `drop_zones` | eight numbers, how often attackers come from N, NE, E, SE, S, SW, W, NW (section 13) | all 1 |

- **To start,** drive onto the start pad and stay there for 15 seconds. The library's welcome text speaks of a "gray Zen pad". Tell your
  players which pad it is.
- **The purple generators are what you defend.** A map has one or two of them, and no radar, so nobody reports the drops.
- **A generator that falls explodes,** as on the stock map. It hurts every player within 200 m.
- **Nobody may leave.** The library destroys a player who is more than 2,000 m from the purple base.

### The pads of the stock maps

The last column is the throne when you choose none.

| map | its pads | nearest the middle |
|---|---|---|
| `CTF_Balance_of_Power` | `PurpleZen`, `BlueZen` | `PurpleZen` |
| `CTF_Circular_Logic` | `trigger1`, `PurpleHeal`, `PurpleAmmo`, `BlueAmmo`, `BlueHeal` | `trigger1` |
| `CTF_City_on_the_Edge` | `BlueAmmo`, `BlueHeal`, `PurpleHeal`, `PurpleAmmo`, `BlueZen`, `PurpleZen` | `PurpleAmmo` |
| `CTF_Stab_n_Grab` | `BlueHeal`, `BlueAmmo`, `PurpleAmmo`, `PurpleHeal` | `PurpleHeal` |
| `CTF_Titanic_Assault` | `PurpleAmmo`, `PurpleHeal`, `BlueAmmo`, `BlueHeal` | `PurpleHeal` |
| `CTF_Winter_Wasteland` | `PurpleHeal`, `PurpleAmmo`, `BlueHeal`, `BlueAmmo` | `PurpleAmmo` |
| `DM_Avalanche` | `YellowZen`, `YellowAmmo`, `BlueHeal`, `RedHeal`, `RedAmmo`, `PurpleZen`, `YellowHeal` | `YellowZen` |
| `DM_Bloody_Brunch` | `YellowAmmo`, `YellowHeal`, `BlueAmmo`, `BlueHeal`, `RedAmmo`, `RedHeal`, `PurpleAmmo`, `PurpleHeal` | `BlueAmmo` |
| `DM_City_on_the_Edge` | `RedAmmo`, `BlueHeal`, `BlueAmmo`, `RedHeal`, `BlueZen`, `RedZen` | `RedAmmo` |
| `DM_Cold_Titan_Night` | `RedHeal`, `RedAmmo`, `BlueAmmo`, `BlueHeal`, `YellowHeal`, `YellowAmmo`, `PurpleHeal`, `PurpleAmmo` | `BlueAmmo` |
| `DM_Fear_in_Isolation` | `BlueHeal`, `BlueAmmo`, `RedZen`, `YellowHeal`, `YellowAmmo`, `PurpleAmmo`, `PurpleHeal` | `RedZen` |
| `DM_Heavens_Peak` | `RedZen`, `PurpleHeal`, `PurpleAmmo`, `BlueHeal`, `BlueAmmo`, `YellowZen` | `YellowZen` |
| `DM_Impact` | `YellowZen`, `YellowAmmo`, `YellowHeal` | `YellowHeal` |
| `DM_Lunacy` | `PurpleHeal`, `PurpleAmmo`, `YellowZen`, `RedHeal`, `RedAmmo`, `BlueZen`, `BlueHeal`, `BlueAmmo`, `RedZen` | `BlueZen` |
| `DM_Mercury_Rising` | `YellowHeal`, `YellowAmmo`, `RedAmmo`, `RedHeal`, `BlueAmmo`, `BlueHeal`, `PurpleAmmo`, `PurpleHeal` | `BlueHeal` |
| `DM_Moonstrike` | `YellowHeal`, `YellowAmmo`, `BlueAmmo`, `RedHeal`, `PurpleZen` | `PurpleZen` |
| `DM_Requiem_for_Gen_Lanz` | `YellowHeal`, `YellowAmmo`, `BlueHeal`, `BlueAmmo`, `RedHeal`, `RedAmmo`, `PurpleHeal`, `PurpleAmmo` | `BlueAmmo` |
| `DM_Sacrifice_to_Bast` | `RedAmmo`, `RedHeal`, `BlueZen`, `RedZen` | `RedHeal` |
| `DM_State_of_Confusion` | `RedHeal`, `RedAmmo`, `YellowHeal`, `YellowAmmo`, `BlueZen`, `PurpleZen`, `PurpleAmmo` | `RedHeal` |
| `DM_Terran_Conquest` | `YellowTrigger1`, `YellowTrigger2`, `BlueTrigger1`, `BlueTrigger2`, `PurpleTrigger1`, `PurpleTrigger2`, `RedTrigger1`, `RedTrigger2` | `YellowTrigger1` |
| `DM_The_Guardian` | `YellowAmmo`, `YellowHeal`, `BlueHeal`, `BlueAmmo`, `RedHeal`, `RedAmmo`, `PurpleAmmo`, `PurpleHeal` | `RedHeal` |
| `DM_Twin_Siege` | `RedAmmo`, `RedHeal`, `PurpleHeal`, `YellowZen`, `BlueAmmo`, `BlueHEal`, `PurpleAmmo` | `RedHeal` |
| `WAR_Martian_Standoff` | `YellowAmmo`, `YellowHeal`, `RedAmmo` | `YellowAmmo` |

- **Not in the table:** `Starsiege_Football`, which has no pad.
- **Three pads cannot be named.** `CTF_Circular_Logic` has three pads with one name, `trigger1`, and a script finds only the first,
  the one in the middle. In `WAR_Martian_Standoff` the red repair pad has no name.

### The maps for Overrun

Overrun can use six maps. It needs a purple nav marker, and a purple generator with a script class:

| map | start pad when you choose none |
|---|---|
| `DM_Avalanche` | `PurpleZen` |
| `DM_Fear_in_Isolation` | `PurpleHeal` |
| `DM_Heavens_Peak` | `PurpleHeal` |
| `DM_State_of_Confusion` | `PurpleAmmo` |
| `DM_The_Guardian` | `PurpleAmmo` |
| `DM_Twin_Siege` | `PurpleHeal` |

### Refusals

- no `mode`, `stock_map` or `mission_name`, or a key of another mode;
- a map that did not come with the game. For a map of your own there are `cnh_map` (section 18) and `overrun_map` (section 13);
- a map with no pad; for `overrun` a map without the purple nav marker, or without a purple generator this tool can use. It knows
  a generator by its script class, and the one of `DM_Moonstrike` has none;
- a name that is not a pad of the map, or a pad used for two bases. The message lists the pads;
- a spoil that is no turret and no nav marker of the map. The message lists them;
- fewer than two teams;
- `warn_range` that is not smaller than `king_range`, or either below 50. A pad's area alone reaches 20 m. A distance you leave out
  counts with its usual value: with `"king_range": 120` alone, the usual `warn_range` of 150 is too large, so give both;
- a `start_pad` that is 2,000 m or more from the purple base;
- what the kinds of sections 13 and 18 refuse for the same keys.

### Warnings

- a team that has no drop points of its own on the map;
- a map whose own script did more than the usual, such as open doors or teleport. The new script does not have those functions. On
  `CTF_Circular_Logic`, for example, whoever held a zen pad got its turrets. In the new script nobody gets them;
- a capture the flag map: its flags stand there, but nobody can take them;
- Capture and Hold on a map with computer vehicles, `WAR_Martian_Standoff`. The library does not tell them from players: a team gets
  the points of a kill for each one its players destroy, one of its own side too. A player whom they destroy costs his team nothing;
- King of the Hill on a map with computer vehicles, or with turrets that belong to a team. The library takes whatever destroys a
  player for a player, and every vehicle that is destroyed too. So its messages and points can be wrong.

### Not offered

- **Other modes.** Capture the flag on any map needs flags that a script makes. It is not known whether a vehicle can drive
  through such a flag.
- **New pads, bases or buildings.** The script uses what the map has; only the King's flag is new.
- **A radar for Overrun,** and posts to choose the directions. No stock map has them.
- **A deathmatch in Capture and Hold.** The library gives points to teams only, so the script switches it off.

<details>
<summary>Where this comes from</summary>

| what | source |
|---|---|
| a map's own function in the place of a stock pad's, below the `exec` lines | stock `CTF_Circular_Logic.cs`, for the script classes `RedZen` and `BlueZen`; `DM_Cold_Titan_Night.cs` and five more, for `ZenHeal` and the like [S] |
| a function that calls the function of another script class | `Harvest_StdLib.cs`, ][)ull and Orogogus; `Imp Valley.cs` of Slade's campaigns [C] |
| the first line in each pad's function | stock `multiplayerStdLib.cs`, the function that is replaced [S] |
| `.zen = 0` in a base's block | the head of `CnHStdLib.cs`: "so that trigger pads don't have to act as zen pads" [C]. Every known map has 1 |
| the rest of the Capture and Hold script | section 18 |
| `$objPerimeter`, `$dist1`, `$dist2`, `KingMe::trigger::onEnter()` | `KOTH_Tundra.cs`, RedPhoenix; the function is copied whole [C] |
| the flag `xMarsFlag_Rebel.dts` | `KOTH_Tundra.mis` [C] |
| `newObject()`, `addToSet()` | community scripts [C] |
| `setPosition(%flag, x, y, z);` | stock `multiplayerStdLib.cs`, in its function `warp()` [S] |
| `if(playerManager::vehicleIdToPlayerNum(%object) != 0)` | `Nova_NetLib.cs` of Starsiege Nova [C]. To put it before the crowning is this tool's own |
| `$server::PointLimit = 500;` | `Server_CH.cs` [C] |
| purple alone in Overrun's server lines | `Server_OV.cs` [C] |

- **Two functions for one pad.** A trigger answers by its own name first, then by its script class [R, 1.004 and 1.000]. On
  `DM_Avalanche` the pad named `PurpleZen` has the class `PurpleAmmo`, and both have stock functions. So the script writes both.
- **No function takes a second pad with it:** on every stock map each pad has a script class of its own. The tool checks this when it
  makes its facts.
- **The pads are handed over before the map's objects are loaded.** Stock `loadMission()` runs the map's script first [S].
- **Overrun's start pad is not deleted** when the game begins, as `OVStdLib.cs` does with its own at `MissionGroup\Triggers\Starter`. In
  three community maps the trigger stands elsewhere, and there it stays too [C].
- **The generators can be a target:** in the `.mis` they are visible, can be sensed and can be targeted, as the generators of
  `WAR_Martian_Standoff` are [E, the file's format]. A computer vehicle ordered onto one of those destroyed it [R, 1.000].
- **The flag's height** is that of the pad, not of its trigger. On `CTF_Circular_Logic` the middle trigger is 5.5 m above its pad, on
  `DM_Heavens_Peak` the blue ammo pad's is 8 m below it. Four pads of `DM_Lunacy` have no building of their own; there it is the
  trigger's height [S].
- **Turrets without a team** give no warning. Nothing in the new script gives them one, and a computer vehicle made neutral attacks
  nothing [E, retail 1.000]. Whether a neutral turret shoots was not tried.
- **The middle** is the middle of the drop points of all teams, `DropPointGroup1` to `DropPointGroup4`.
- **How far a pad reaches:** most stock pads' triggers end 20 m from their middle, the rest at 15 or 17 m [S; R, 1.004 and 1.000: one
  of the size that most have].

</details>
<!-- ==== kind mode_on_stock_map: end ==== -->

## 28. Versions

- **1.6** A project file for a whole campaign or a map. **A user of 1.5 has nothing to change:** every spec that 1.5 took gives the same script,
  but for the version in its head.
  - **The new command `project`** (section 31), with `check_project()`, `project_files()` and `project_plan()` for a page. None of it has been run in the game.
  - **New keys of `campaign_mission`** and of a mission in `campaign_folder` (section 24): `destroy` of an objective, `patrols`, `first_nav`, `own_code`,
    `mis_made`.
  - `facts.json` has two new keys, `grounds` and `flyers`; `keys.json` has the new keys above.
  - There are 8 more vectors for the two campaign kinds, and 37 project files, whose names begin with `pj`. A port that does not read projects leaves those out.
    Of the old vectors only the refusal `cmr09` has another text, since it lists the keys of an objective.
- **1.5** Better messages, any map name, and the game's log. **A user of 1.4 has nothing to change:** every spec that 1.4 took
  gives the same script, but for the version in its head. Only a map or a stage named `DM_`, `TDM_`, `CTF_` or the like with nothing
  after it, and a host name of spaces, are now refused.
  - **The new key `log_file`** of `server_config` (section 4). Left out, the script is as before.
  - **A map of another name.** `map_script` no longer refuses a name that does not start with the game type. It warns, and says what
    that beginning is good for. A beginning alone (`DM_`) is refused now, in `cnh_map` and `mode_on_stock_map` too, and so are an
    empty name, the name of a script that maps load, and a name Windows keeps for a device.
  - **New warnings for a server:** it is public and will stand still (1.004); a `CTF_` or `TDM_` map of your own without team play, or a
    `CTF_` one with other teams than blue and purple; an `"on"` while everything is allowed; nothing allowed at all.
  - **New warnings for a map:** a planet whose function plays no sound, in every kind that takes one; Capture and Hold on a stock map
    with computer vehicles.
  - **Refusals that say more:** which character of a text is wrong, and where; that the usual `warn_range` or `king_range` counts when
    you gave only the other. A host name of spaces only is refused.
  - **The new kind `cinematic`** (section 30): a scene from a list of shots. It has not been run in the game yet.
  - `facts.json`: a planet in `planet_sounds` is `false` when its function plays nothing.
  - **The new command `keys`** and the file `keys.json` beside the vectors: every key of every kind, for a page with forms
    (section 29). It is no spec, so a port's gate leaves it out.
  - There are 41 more vectors, 21 of them for `cinematic`. Of the old ones, `r14`, `r28` and `r29` have a new spec, as a name without the right beginning is no
    refusal any more. In others only messages changed: the texts of refusals, and `NAME.warnings.txt`, which some have for the first time.
    The refusal `r02` lists all kinds.
  - **Added later, still 1.5: one jumps out of the dropship.** `respawnLib.cs` is a new one, and `ai_respawns` has the new key `ship_jumper`, which
    is on when you leave it out. **If your map uses `ai_respawns` or `player_pods`, build the script again and copy both files.** Any older script works
    with the new library too, and then one gets out. To have it as before, write `"ship_jumper": false`.
  - Also added: the warning about a silent planet says what to use instead. `facts.json` has the new key `silent_planets`, and its part
    `cs_lint` is that of checker 1.8. `key_sample()` no longer stops when a list has no rows yet. There are 5 more vectors (`m23`, `ch04`, `na05`,
    `mo13`, `mo14`), and `m13`, `m14` and `r34` have the new key in their specs.
- **1.4** Two more kinds, two more keys, and one changed default. **A user of 1.3 has one thing to look at: the flag limit.**
  - **The flag limit.** A capture the flag map without `max_flag_count` now writes `$maxFlagCount = 8;`, where 1.3 wrote 4. All six
    stock `CTF_` maps set 8. **To keep 4, write `"ctf": {"max_flag_count": 4}` into the spec.** Every other spec of 1.3 gives the same
    script as before, but for the version in its head.
  - The new kinds: `four_horsemen` (section 26) and `mode_on_stock_map` (section 27).
  - The new keys of `map_script`: `ai_respawns` and `player_pods` (section 5). Left out, the script is as before.
  - Two libraries come with the tool: `respawnLib.cs` and `horsemenNavs.cs`. `build` says when a script needs one, and where it is.
  - **Nothing new has been run in the game yet.** The scripts say so in their heads.
  - A new refusal: a map name in `missions` of a `server_config` with one of `:` `*` `?` `<` `>` `|` in it. No file can have such a name.
  - `facts.json` has five more keys: `own_libraries`, `stock_pads`, `overrun_range`, `horsemen_server` and `stock_callbacks`. Each map
    in `stock_maps` has more in it. Two community libraries are new, `RocksHorsemen.cs` and `KOTHstdLib.cs`. Its part `cs_lint` is
    that of checker 1.6, with six new rules.
  - There are 46 more vectors: 10 for `four_horsemen`, 23 for `mode_on_stock_map`, and 13 for the new keys and refusals. Of the old
    ones, every script has the new version in its head. Beyond that only two changed: `m04`, which has the new flag limit, and the
    refusal `r02`, which lists all kinds.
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

## 29. `keys.json`: the list of the keys, for a page with forms

This section is for people who make a web page or a program with a form for each kind, in the place of a box in which one types
JSON. A user of the tool does not need it.

```
python3 -I tools/cs_gen.py keys keys.json
```

A copy comes with the test vectors. **The page loads that file as it is.** Make a new one with each new version of the tool.

**The list does not replace `check()`.** It lets a form show the right field, and catch a wrong number at once. Rules that join two
keys are told in words only. So give the finished spec to `check()` all the same, and show its refusals and warnings.

### Example: one key

```json
{"default": 20, "help": "How long a map lasts, from the moment the first player drops in.", "label": "Time for a map", "level": "basic", "max": 1440, "min": 0, "name": "time_limit", "required": false, "rule": "0 does not mean no limit: the map then lasts a whole day.", "sample": 30, "type": "number", "unit": "minutes"}
```

A form shows "Time for a map", a field for a number with 20 in it, and "minutes" after it. The help and the rule stand below.
If the user changes nothing, leave the key out of the spec.

### What the file holds

| part | what |
|---|---|
| `kinds` | one item for each kind: `kind`, `title`, `makes` (one sentence), `group`, and `keys` in the order of a form |
| `common` | the four keys every kind has; put them before the kind's own |
| `lists` | the values to choose from, by the name of the list |
| `chars` | the letters a text may have, by the name of the set: `allowed` is one long text with each of them, `words` says it |
| `keys_format` | 1. It changes when a page must read the file in another way |
| `terms` | the terms of use, in one sentence |

`group` is `server`, `map`, `mode` or `campaign`, to sort the kinds on the page.

### The parts of every key

| part | what |
|---|---|
| `name` | the key in the spec |
| `label` | its name for people |
| `help` | one sentence |
| `type` | what field to show: see the next table |
| `required` | `true`: the spec is refused without it |
| `level` | `basic`: show it at once. `more`: put it behind a button such as "More settings" |
| `sample` | an example value. A row without one is made of the samples of its keys |
| `default` | the value that counts when the key is left out |
| `default_text` | in the place of `default`: what happens without the key, in words |
| `rule` | what else to know, such as a rule that joins two keys |

### The types

| type | the value in the spec |
|---|---|
| `text` | a text on one line |
| `long_text` | a text that may have line breaks |
| `colour_text` | a text on one line in which the game reads colour codes, such as `<f2>` |
| `number` | a whole number. With `decimals`, a number that may have a point. With `as_text`, a number written as a text, which may have a point |
| `date` | a whole number: the year and four digits more, `28281002` for 2828.1002 |
| `yes_no` | `true` or `false` |
| `choice` | one value of the list named in `list` |
| `list` | a list; `item` says what each item is |
| `row` | an object with the `keys` given there |
| `rows` | a list of such objects |
| `file_name` | the name of a file or of a map |
| `path` | the path of an object of the map, such as `MissionGroup/AI/red` |

The colour codes and their colours are in the list `colour_codes`. A `<` that is no code can swallow the rest of the text.

### Limits

| part | for | what |
|---|---|---|
| `min`, `max` | numbers and dates | the smallest and the largest value |
| `max_is_last_of` | numbers | the largest is the place of the last item of the list named here, counted from 0; `max` is then `null` |
| `decimals` | numbers, and the items of a list | the most digits after the point; without it the number is whole |
| `not_between` | dates | two values; from the first to the second, both included, a value is refused |
| `warn_above`, `warn_below` | numbers and dates | beyond it the value is taken with a warning |
| `unit` | numbers | the word to write after the field |
| `chars` | texts | the set of letters |
| `min_length`, `max_length` | texts | the fewest and the most characters |
| `warn_length` | texts | a longer text is taken with a warning |
| `count_with` | texts | the text of this other key, and one more, counts for the length |
| `count_twice` | texts | this character counts as two |
| `not_blank` | texts | `true`: spaces alone are refused, and so is an empty text |
| `may_be_empty` | texts | `true`: an empty text is taken all the same |
| `min_items`, `max_items` | lists and rows | the fewest and the most items |
| `item_labels` | lists | a name for each item, by its place |
| `no_doubles` | lists | `true`: no value may stand there twice |
| `unique` | a key of a row | `true`: no two rows may have the same value. In a row inside a row (`destroy` of an objective), no two of the outer rows |
| `optional_in_last_row` | a key of a row | `true`: the last row may go without this required key |
| `together` | any | the other key that must be given when this one is |

**The sets of letters:** `plain` one line of plain text; `lines` the same with line breaks; `no_quotes` without `"` and `\`; `name`
letters, digits and `_`; `file` a file name; `block` the same with `#`; `files` a file name with folders; `folder` the name of a folder; `map` the name of a
map; `path` and `path_back` paths; `decimal` a number with a point.

### Choices

Each item of a list has a `value` and a `label`. Some have more:

- **`for`** says when the item can be chosen. `{"stock_map": ["DM_Avalanche"]}`: only when the key `stock_map` has that value.
- **`x` and `y`** of a pad are its place on the map, in metres to the east and to the north.

And a key with a `list` can have:

- **`any_case`**, `true`: capitals do not matter;
- **`other_values`**, `true`: a value that is not in the list is taken too, with a warning. Let the user type one.

### Files and paths

| part | what |
|---|---|
| `endings` | what the file name must end with, in any case |
| `no_ending` | `true`: write the name without `.cs` and `.mis` |
| `folders` | `true`: folders may stand before the name |
| `starts_with` | how the name or the path must begin, in any case |
| `starts_with_only_warned` | `true`: another beginning is taken, with a warning |
| `class` | the kinds of object the path can lead to; an empty list: any |
| `script_class` | the Script Class the object must have |
| `separators` | the signs that may stand between two names of a path |

**`class` is advice.** The tool does not see the `.mis` and cannot check it. The names are those of the objects in a `.mis` file:

| name | what it is |
|---|---|
| `SimGroup` | a group (a folder of the map) |
| `SimTrigger` | a trigger |
| `ESNavMarker`, `SimMarker` | a nav marker, a plain marker |
| `SimDropPoint` | a drop point |
| `Turret` | a turret |
| `Herc`, `Tank`, `Flyer` | a vehicle |

A page that can read a `.mis` can list the objects of these kinds, and the user picks one.

### Keys that depend on other keys

- **`shown_when`** is a list of conditions. When one of them does not hold, do not show the key. The spec is refused if it is given
  all the same, so take it out of the spec too.
- **`changes`** is a list of changes. Each has its conditions in `when`. If they hold, the other parts of the change take the place of
  the key's own. So the name of a map starts with `DM_` for a deathmatch and with `CTF_` for capture the flag.

A condition names a key by its place from the top of the spec, `game_type` or `campaign.player_race`, never from the row it stands
in. If the spec does not have that key, its default counts.

| condition | holds |
|---|---|
| `{"key": "game_type", "is": ["dm", "tdm"]}` | when the key has one of these values |
| `{"key": "music", "given": true}` | when the key is in the spec |

**In a row, a key can hang on another key of the row.** Each shot of a `cinematic` has its own `camera`, and with it other keys. Such a key
has **`row_shown_when`**, a list of conditions written like those above, but each names a key of the same row. If that row has no such key,
the row around it counts: a sound's `waypoint` hangs on the `camera` of its shot. `key_in_row()` finds out.

### Functions to port

`cs_gen.py` has short functions that read the list. They are written like `check()`, to be ported line for line (section 10):

| function | gives |
|---|---|
| `keys_of(doc, kind)` | the keys of a kind, the common ones first |
| `key_now(fields, spec, field)` | the key with its changes for this spec, or `None` when it is not shown |
| `key_rows(doc, spec, name)` | the items of a list that can be chosen for this spec |
| `key_in_row(rows, field)` | whether a key of a row is shown there (`row_shown_when`) |
| `sample_spec(doc, start, all_keys)` | a whole example spec, for a button "Example" |
| `key_row(doc, spec, rows, field, start, all_keys)` | an example of one row, for a button "Add a shot" |
| `key_sample(doc, spec, rows, field, all_keys)` | an example value for one key |

**A list can be empty for a while.** The pads hang on `stock_map`: before a map is chosen, `key_rows()` gives none. `key_sample()` then gives
the key's own `sample`, which may be a pad of another map; for `spoils`, a list, it gives an empty list. Ask again once the map is chosen.

`doc` is the loaded file. `fields` is what `keys_of()` gave. `start` holds at least the `kind`; for `key_row()` it holds the
keys of the row that are chosen already. `rows` is a list of the rows around the place, from the outermost to the nearest, each as `[its
keys, the row]`; for a list at the top of the spec it is empty. After each change of a value, ask
`key_now()` again for every key.

`make_keys()` makes the file. It needs no port.

### Why the list can be trusted

The limits in the list are the numbers the checks use. `test_cs_gen.py` tries the list against `check()`, for every kind and every
form of a kind:

- a value at each limit is taken, and one past it is refused with that key named;
- each letter of a set is taken, and each other one is refused;
- each value of a list is taken, and another one is refused or warned of, as the list says;
- a key written with its default gives the same script as the key left out;
- a key that is not shown is refused, and so is a spec without a required key;
- a spec of samples only builds, with the required keys alone and with all;
- each key has an example also in a spec that holds nothing but its `kind`;
- the key tables of this manual name the same keys, limits and defaults.

**Five keys write a line only when they are given**, their default too: `ai_to_human_ratio` and `extra_ai` of
`overrun_convoy_map`; `drop_radius`, `warning_distance` and `warning_buffer` of `swarm_map` with the moving library. The line sets the value that the library has already.

<!-- ==== kind cinematic: start ==== -->
## 30. `cinematic`: a scene the game plays by itself

**What it is.** The camera leaves the cockpit, vehicles drive, a voice speaks, and the picture fades from one view to the next. You
write a list of *shots*, each with its length in seconds. The tool writes the script: every fade, every change of the camera, and
every delay between them.

There are two forms:

- **`own_mission`**: a map that is nothing but the scene. It starts when you drop in. You can host it and watch it;
- **`in_mission`**: a scene in the middle of a mission of yours. The view goes to the scene and comes back.

**Not yet run in the game.** The commands are those of Dynamix's cinematics and missions, and the script passes the checker. Watch your
scene, and change what does not look right.

The guide [`docs/CINEMATICS.md`](CINEMATICS.md) explains cinematics from the beginning. This section is about letting the tool write the script.

### Words used here

- **Shot:** what one camera shows, from one change of picture to the next.
- **Cut:** the picture changes at once. **Fade:** it goes dark and comes back.
- **Camera path:** a line of points in the air along which a camera flies. It is made in the mission editor. Its *Camera Path Rep* is
  the object with the name that the script uses.
- **Object camera:** a camera that looks at a thing by itself. It needs no path. `flyby`, `tower`, `orbit` and `dominant` are such cameras.
- **Path marker:** a point on the ground. Vehicles drive from one to the next.

### Example: one Herc, two shots

A Herc walks along a line of markers. The camera flies along a path for 12 seconds, then stands before the Herc for 9 seconds. Then
your cockpit comes back.

**1. Make the map.** Copy a stock map, such as `multiplayer\DM_Avalanche.mis`, and name the copy `cin_first.mis`. Leave the file
`DM_Avalanche.ted.vol` alone: it is the ground, and your map uses it too. **Keep a copy of it in a safe place:** the editor can write
that file anew when it saves, and then you cannot join other players on that map. After you have saved, put your copy back.

**2. Place the things.** Beside `cin_first.mis` make a file `cin_first.cs` with one comment line only, so that no scene starts while you
work. Start the game with `Starsiege.exe -me`, host the map, and place:

| what | its name |
|---|---|
| a group with one Herc in it | group `scene`, Herc `herc1` |
| a group with three or four Path Markers in a line, about 100 m apart, the first in front of the Herc | `scenePath` |
| a camera path of two points, 100 m apart, each with the speed 5 | `path1` (see "The camera path" below) |
| one drop point, far away, where the camera never looks | any. Delete the groups `DropPointGroup1` to `DropPointGroup4` and the other drop points |

Both groups stand in `MissionGroup`. Save with Ctrl+S and leave the game.

**3. Write the spec.** The two sounds come with the game.

```json
{"kind": "cinematic", "author": "YourHandle", "where": "own_mission", "name": "cin_first", "music": "scene1.wav",
 "groups": [{"group": "MissionGroup/scene", "leader": "MissionGroup/scene/herc1", "path": "MissionGroup/scenePath"}],
 "shots": [
   {"camera": "path", "path": "path1", "seconds": 12, "say": [{"at": 4, "file": "cin_ha_02.wav"}]},
   {"camera": "flyby", "object": "MissionGroup/scene/herc1", "offset": [-20, 80, 30], "seconds": 9}],
 "end": {"fade": 2, "then": "back"}}
```

**4. Build it:** `python3 -I tools/cs_gen.py build myspec.json cin_first.cs`. The end of the first function, and the second shot:

```
   // shot 1
   focusCamera( splineCamera, path1 );
   schedule( "say( 0, 2, \"cin_ha_02.wav\" );", 4.0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 10.5 );
   schedule( "cin_first_shot2();", 12.0 );

   // the way back. It does not wait for the camera: it comes even if the player has left the scene by the map view
   schedule( "cin_first_end();", 19.0 );
}

// shot 2, from 12.0 to 21.0 seconds
function cin_first_shot2()
{
   setFlybyCamera( "MissionGroup/scene/herc1", -20, 80, 30 );
```

`schedule( "...", 10.5 );` runs the command in the quotes 10.5 seconds later. The head of the script holds your shots as a table, and a
list of everything the map must hold.

**5. Watch it.** Put `cin_first.cs` beside `cin_first.mis`, in the place of the file with the comment line. Start the game without `-me`,
choose Multiplayer, Create Game, and pick the map. The scene should start when you drop in. If nothing happens, open the console with
`~` and look for `SYNTAX ERROR` or for a name that was not found.

**6. Change it.** Change a number in the spec, build again, watch again.

### The camera path

The path stands in the `.mis`. This tool does not make it. In the mission editor:

1. Click `MissionGroup` and press F3. Under "Mission Logic" add a Camera Path Group. Click it, then add a Camera Path Rep.
2. **Give the rep its name now, before you add a point.** The editor has no field for it. Type this into the console, with the number the
   editor shows beside the rep:

   ```cs
   focusServer(); renameObject(8349, "path1"); focusClient();
   ```

3. Press O for the options and choose "Drop with Rotate at Camera". A new object then takes your place and direction.
4. Fly to where the camera should begin, and look where it should look. Click the Camera Path Group and add a Camera Waypoint. Do the
   same for each point.
5. Press F2 on each point and set its speed ("Velocity") in metres a second.

These steps are a player's, from a tutorial of the community. They were not tried for this page.

**How long a path lasts:** metres divided by speed, leg by leg, and 0.65 seconds more. The speed of a point counts for the way *after*
it. 100 m at 5 m/s last about 20.7 seconds.

**The path must last longer than its shot.** After the last point the camera turns back towards the first. To let it stand still at a
point, give the point the speed 0.000001. The last camera path of a scene that ends in black needs such a point.

**Let the tool reckon.** Write the points into `points` of the shot, as they stand in the editor. The tool then warns when the path is too
short. The script itself does not need them.

### The spec keys

| key | value | default |
|---|---|---|
| `where` | `own_mission` or `in_mission` | required |
| `name` | the name of the scene: letters, digits and `_`, a letter in front, at most 31 characters. A map of its own has this name for its `.mis` and `.cs`. The functions of the script start with it | required |
| `shots` | a list of 1 to 20 shots, in the order they are shown | required |
| `groups` | a list of groups of vehicles that drive together | none |
| `music` | a `.wav` file that plays from the start, on channel 1 | none |
| `widescreen` | `true` or `false`: black bars above and below the picture | `true` |
| `end` | how the scene ends: an object with `fade` and `then` | a fade of 1 second |
| `stars` | `true` or `false`: whether the stars are seen. Only for `own_mission` | as the map has them |
| `preload` | a list of blocks of the ground to load before the scene, such as `cin_ha.ted#2.dtb`. Only for `own_mission` | none |

**A shot:**

| key | value | default |
|---|---|---|
| `camera` | `path`, `flyby`, `tower`, `orbit` or `dominant` | required |
| `seconds` | how long this camera is on, 1 to 600. The fades and `black` are a part of it | required |
| `in` | seconds of the fade in, 0 to 10. 0 is a cut | 1; a cut when the shot before ends with a cut |
| `out` | seconds of the fade out, 0 to 10. 0 is a cut | 1 |
| `black` | seconds of darkness before the next camera, 0.1 to 3 | 0.5 |
| `colour` | the colour of the fade out, and of the next fade in: `black`, `white`, `green` or `own` | `black` |
| `own_colour` | with `"colour": "own"`: red, green and blue, each from 0 to 1, such as `[0.76, 0.59, 0.3]` | required with `own` |
| `say` | a list of sounds | none |
| `do` | a list of actions | none |
| `code` | lines of script of your own, which run when the shot begins | none |

**What each camera needs.** `object`, `other` and every other object are written as a path from `MissionGroup` down, such as
`MissionGroup/scene/herc1`.

| key | cameras | value | default |
|---|---|---|---|
| `path` | `path` | the name of the Camera Path Rep, without a folder: letters, digits and `_`, at most 31 characters. Each path can be used in one shot only | required |
| `points` | `path` | a list of the camera points (see below) | not checked |
| `object` | the four others | what the camera looks at | required |
| `offset` | `flyby`, `dominant` | three numbers: metres to the side, ahead and up from the object | `[-6, 40, 2]` for `flyby`, `[0, -25, 12]` for `dominant` |
| `place` | `tower` | three numbers: where on the map the camera stands. To find them, put a path marker there and read its position | required |
| `distance` | `orbit` | metres from the object, 1 to 10000 | 20 |
| `azimuth` | `orbit` | from which side, in degrees, -360 to 360. 0 is behind, 180 most likely in front | 180 |
| `incidence` | `orbit` | how steeply it looks down, in degrees, -90 to 90 | 20 |
| `other` | `dominant` | the second object: the camera looks over the shoulder of `object` towards it | required |

**A sound** of `say`:

| key | value | default |
|---|---|---|
| `file` | a `.wav` file, by its name alone. Your own files lie in the main Starsiege folder | required |
| `at` | seconds after the start of the shot, 0 to 600 | 0 |
| `waypoint` | counts `at` from the moment the camera is at this point of its path, 2 to 99 | from the start of the shot |
| `channel` | 2 for the first speaker, 3 for the second (2 to 3). On one channel the second sound waits for the end of the first | 2 |

**An action** of `do`:

| key | value | default |
|---|---|---|
| `action` | `guard`, `attack`, `speed`, `damage`, `animation` or `drop_pod` | required |
| `who` | the vehicle, the group or the thing | required |
| `path` | for `guard`: a group of path markers it drives along, or an object it guards | required |
| `target` | for `attack`: what it attacks | required |
| `speed` | for `speed`: `low`, `medium` or `high` | required |
| `amount` | for `damage`: 1 to 999999. Dynamix's cinematics take 4500 to 25000 for a Herc | required |
| `marker` | for `drop_pod`: the marker on which the pod comes down. `who` is the vehicle in it | required |
| `at` | seconds after the start of the shot, 0 to 600 | 0 |
| `waypoint` | as for a sound, 2 to 99 | from the start of the shot |

`animation` starts the movement that a shape has built in, such as a door or a landing ship.

**A camera point** of `points`:

| key | value | default |
|---|---|---|
| `x`, `y`, `z` | its position in the editor, -99999 to 99999 | required |
| `speed` | its speed in metres a second, 0.000001 to 1000 | required |

**A group** of `groups`:

| key | value | default |
|---|---|---|
| `group` | the group of the map in which the vehicles stand | required |
| `leader` | the vehicle that drives in front | none |
| `speed` | `low`, `medium` or `high` | `low` |
| `formation` | `line` (30 m between two) or `places`. It needs a `leader` | none |
| `places` | with `"formation": "places"`: 1 to 8 places behind the leader, each such as `{"x": 20, "y": -20}`: metres to the side and ahead, -1000 to 1000 | required with `places` |
| `path` | the group of path markers it drives along | it stays where it is |
| `shot` | the shot in which it sets off, 1 to 20 | from the start of the scene |
| `at` | with `shot`: seconds after the start of that shot, 0 to 600 | 0 |

**The end:**

| key | value | default |
|---|---|---|
| `fade` | seconds of the last fade out, 0.25 to 10 | 1 |
| `then` | `black`: it stays dark, as a recording should (`own_mission` only); `back`: the cockpit comes back; `debrief`: the mission ends and its debriefing comes (`in_mission` only; see "A scene inside a mission") | `black` for `own_mission`, `back` for `in_mission` |

### How one shot follows another

A shot of 12 seconds with the usual numbers, and the next one:

| second | what happens |
|---|---|
| 0 | the camera of the shot |
| 10.5 | fade out, 1 second long |
| 11.5 | the screen is dark for half a second |
| 12 | the next camera, and its fade in |

If the next shot has an object camera, its fade in waits a quarter of a second more, because such a camera can come up to a third of a second late.

### A scene inside a mission

With `"where": "in_mission"` the script is a part of your mission, not a file of its own.

1. Copy the lines below the head into your mission's script, at the end.
2. Write `my_scene_play();` where the scene shall begin, with your own `name` in the place of `my_scene`. That can be a trigger's
   function or `vehicle::onDestroyed()`. It plays once in a mission.

What to know:

- **The player's vehicle stands on the map all the time,** and enemies can shoot at it. Keep the scene short.
- The keys stay live. To lock them, write `lockUserInput(true);` before `my_scene_play();`, and give them back with
  `schedule( "lockUserInput(false);", 14 );`. Take the second at which the cockpit comes back: the head of the script says it.
- **The way back does not wait for the camera.** If the player leaves the scene by opening the map, the lines still run.
- **A scene at the end of the mission:** `"then": "debrief"` ends the mission after the scene. The scene does not win it: the
  *primary objectives* decide that. So set them first, as `win()` of a `campaign_mission` does (section 24). In that function, write
  `my_scene_play();` in the place of `schedule("forceToDebrief();", 3.0);`, or the debriefing cuts the scene off after 3 seconds.
- **With several players** the camera takes the view of all of them. Whether a player who joined sees a camera path is not known. So take
  object cameras there.

### Specs to start from

The four outlines of the guide are specs too. They are in the folder `tools/cs_gen_vectors`. Copy one and change the names and the
seconds:

| spec | what |
|---|---|
| `ci01_intro.json` | the opening of a campaign: three camera paths, 60 seconds |
| `ci02_convoy.json` | a convoy on the road, with a tower camera at the roadside |
| `ci03_arrival.json` | three drop pods come down, and the Hercs walk off |
| `ci04_inside_a_mission.json` | one shot inside a mission, and back to the cockpit |

The first three end in black, for a recording. To watch one on a hosted map, add `"then": "back"` to its `end`.

### Refusals

- `where`, `name` or `shots` missing; a name of a script of the game, or one with a digit in front;
- no shot, or more than 20;
- a key that belongs to another camera or another action;
- **one camera path in two shots.** The game finds a path's functions by its name, so the lines of both shots would run each time;
- a shot that is shorter than its fades and the dark pause after them;
- a fade out with a cut after it, or a cut with a fade in after it;
- a sound or an action after the end of its shot, or from a camera point that the path does not have;
- `waypoint` 1. That is the start of the shot: leave `waypoint` out;
- two camera points after each other on the same spot. A community cinematic with such a path froze the game;
- a camera point with the speed 0. Write 0.000001;
- in `code`: a text without its closing mark, or a `(` or `{` without its partner;
- `stars`, `preload` or `"then": "black"` inside a mission; `"then": "debrief"` on a map of its own.

### Warnings

- the shot is longer than its camera path, by the reckoning (only with `points`);
- the camera is not at a `waypoint` before the shot ends (only with `points`);
- the last camera path has no point with the speed 0.000001, or the tool cannot see one, and the scene ends in black;
- two sounds on one channel start less than 2 seconds apart;
- a key that changes nothing: `in` of the first shot of an `own_mission`, `out` and `black` of the last shot, `black` and `colour` with a cut.

### Not offered

- **The camera paths themselves,** and everything else in the `.mis`.
- **The length of a sound.** The tool does not see your files. Write the seconds down before you begin.
- **A change of the sky,** the combat camera and a locked keyboard. Write such lines into `code`.
- **A dedicated server.** Nothing starts an `own_mission` scene there.

<details>
<summary>Where this comes from</summary>

| what | source |
|---|---|
| the start in `onCinematicStart()`, `setWidescreen(true);`, music on channel 1, speakers on 2 and 3 | all twelve stock `cin_*.cs` [S] |
| the guard that lets it start once | `MartianNight.cs` of Hetch [C]. The game calls the function again when the map view closes [R, 1.003r] |
| `focusCamera( splineCamera, path2 );` in a `schedule()`, and the fade in in `path2::camera::waypoint1()` | `cin_HA.cs` and the others [S] |
| no function for point 1 of the first path | no stock cinematic has one there [S]. It would run too [R, a newer build made from 1.004], in a game you host only just after `onCinematicStart()` has ended [E, 1.004] |
| leader, speed, formation, `Guard` | `cin_HA.cs`, `cin_CA.cs` [S] |
| fades of 1.0; darkness of 0.5 | 1.0 in 70 of 102 stock fades. The next camera comes 0.1 s after the fade in 18 of 40 changes, 0.5 s after it in 15 [S] |
| green, white | `cin_HA.cs`; `HE1.cs` [S] |
| the fly-by, tower, orbit and dominant camera with plain numbers | `HA2.cs`, `HA4.cs`, `HA3.cs`, `hd2.cs` [S]; the usual numbers from a mail of Dave Scott of Dynamix, but for the azimuth, which he gives as 90 |
| the quarter of a second after an object camera | `cin_HB.cs` [S]; the third of a second is Dave Scott's |
| an object camera as the first shot, half a second after the start | **a proposal.** Stock's earliest comes at 6.5 seconds (`cin_HB3.cs`) |
| `damageObject()`, `playAnimSequence()`, `dropPod()` | `cin_HB.cs`; `hd2.cs` [S] |
| a scene inside a mission: its opening and its way back, with their times | `CA4.cs` [S] |
| the way back ordered by the clock and not by the camera | `ca0.cs` [S]. In `CA4.cs` and `HE1.cs` it hangs on the camera |
| `forceToDebrief();` half a second after the last fade | the command: `win()` of `HA2.cs` [S]; the moment: **a proposal**. That the primary objectives decide, not a text given to the command [E, 1.004; the stock missions fit it, S] |
| a function for each object camera, and one for your own lines | **a proposal:** the commands are stock, the division is this tool's. Your lines stand last in the file, so that a fault in them loses nothing else |

- **The reckoning.** The camera's line is taken as a closed smooth curve (Catmull-Rom) through all points. With the speed of the point at
  which a leg starts, and 0.65 s for the start from rest, it gives 28 of 29 stretches in Dynamix's own recordings within 0.15 s. The
  0.65 s is a fit; that every path starts from rest was also read in the program [E, 1.004]. A change of speed takes the camera a moment more, which the tool leaves out.
- **The speed 0.000001** stands at 26 of 283 camera points of the stock maps, and 0 at none [S].
- **The path that froze the game** is one of Post-Prometheus's `cin_ab2.mis` (dun_Starscaper) [C]. That its two equal points were the cause
  is likely, not shown.
- **The camera path in the editor:** dun_Starscaper's cinematics tutorial [C].
- **Every player's view:** Deathrow [M.I.B.] and Dolf Kooz [C].

</details>
<!-- ==== kind cinematic: end ==== -->

<!-- ==== project files: start ==== -->
## 31. A project file: a campaign or a map from one file

**What it is.** One text file, `NAME.ssproject.json`, holds a campaign with all its missions, or one multiplayer map. It says what
stands on each map and what each script is to do. You give a thing a name once. The group `Raiders` on the map is the group that the
objective "destroy" means and the group that the script sends along a path.

**What this tool makes of it:** the scripts, and a list of everything that does not fit together. **The map files (`.mis`) it does not make.**
They come from the same project file by a second tool, `tools/from_reconstruction/scripts/mission_to_spec.py` (step 3 below).

**Nothing made from a project file has been run in the game yet.**

### Words used here

| word | what it means |
|---|---|
| project file | the file you write, or that a web page saves. The game never reads it |
| `id` | a short name for a thing inside the project file |
| `"@raiders"` | the thing whose `id` is `raiders`. The tool writes its path into the script, `MissionGroup/Raiders` |
| Script Class | a field of a vehicle in the `.mis`. The game finds a function such as `Raiders::vehicle::onDestroyed` by it |
| `.ted.vol` | the file with the ground of a map |

### Example: a small map

`dm.ssproject.json`:

```json
{"format": "ss-project 1", "type": "map", "author": "me", "missions": [
  {"name": "DM_My_First", "terrain": {"map": "DM_Avalanche"}, "script": {"game_type": "dm"},
   "objects": [{"id": "o1", "kind": "drop", "team": "none", "x": 120, "y": -340}]}]}
```

1. Look whether it is in order: `python3 -I tools/cs_gen.py project dm.ssproject.json`
2. Write the script: `python3 -I tools/cs_gen.py project dm.ssproject.json my_folder`. You get `my_folder/multiplayer/DM_My_First.cs`.
3. Make the map from the same file, with your game's folder at the end. The tool only reads there:
   `python3 -I tools/from_reconstruction/scripts/mission_to_spec.py build dm.ssproject.json DM_My_First my_folder/multiplayer/DM_My_First.mis --game "C:\Dynamix\Starsiege"`
4. Put both files into the game's folder `multiplayer`. To undo it, delete them.

### Example: one mission of a campaign

This is the first mission of `pj01_first_light.json`, one of the test vectors. It is a whole project that you can start from.

```json
{"name": "fl1", "terrain": {"map": "HA0"},
 "script": {
  "title": "First Light", "operation": "Dawn Patrol", "location": "Tharsis", "end_date": 28300210,
  "short_brief": "Destroy the Imperial patrol.",
  "long_brief": "Two Talons walk the old mine road. Find them at Nav Alpha and destroy both.",
  "won_text": "The road is open.", "lost_text": "The patrol still holds the road.",
  "music": ["SS3", "Cyberntx", "SS4"],
  "objectives": [{"short": "Destroy the patrol", "destroy": "@raiders"}],
  "first_nav": "@alpha",
  "border": {"center": "@alpha", "warn_at": 3000, "lost_at": 3500}},
 "groups": [{"id": "raiders", "name": "Raiders", "patrol": "@road"}],
 "objects": [
  {"id": "start", "kind": "drop", "name": "dropPoint1", "x": -9, "y": 606},
  {"id": "alpha", "kind": "nav", "name": "NavAlpha", "label": "alpha", "x": 135, "y": 1777},
  {"id": "talon1", "kind": "vehicle", "group": "@raiders", "vehicle": 4, "team": "red", "x": 137, "y": 1749, "heading": 180},
  {"id": "talon2", "kind": "vehicle", "group": "@raiders", "vehicle": 4, "team": "red", "x": -8, "y": 1871, "heading": 180},
  {"id": "road", "kind": "path", "name": "RaiderPath", "points": [[137, 1749], [-8, 1871], [146, 2021], [307, 1899]]}]}
```

Its script gets the function `Raiders::vehicle::onDestroyed()`, the order for the patrol, the first nav marker and the border (section 24).

### The keys at the top

| what | value |
|---|---|
| `format` | `"ss-project 1"` |
| `type` | `"campaign"`, or `"map"` for one multiplayer map |
| `author`, `exe`, `line_end` | as in section 3 |
| `missions` | the missions in the order they are played. A map has exactly one |
| `folder`, `campaign`, `news`, `events` | as in section 25; for a campaign only |

### A mission

| what | value |
|---|---|
| `name` | the name of the `.cs` and the `.mis`. A map's begins with `DM_`, `TDM_` or `CTF_` |
| `terrain` | `{"map": "HA0"}`: the ground of one of the 24 multiplayer maps or the 35 campaign missions of the game. Or `{"own": "MyLand", "world": "Mars"}`: your `MyLand.ted.vol`, and the planet whose sky it gets |
| `script` | the keys of `campaign_mission` (section 24) or of `map_script` (section 5), without those that follow from the project |
| `groups` | groups of vehicles: `id`, `name`; if you like `class` (the Script Class) and `patrol` (`"@"` and the `id` of a path). For a campaign only |
| `objects` | what stands on the map, below |
| `own_code` | `true`: your own code is in `<name>_code.cs` (section 24). For a campaign only |
| `own_mis` | `true`: you bring the `.mis` yourself. Then leave out `terrain`, `groups` and `objects`, and write whole paths in the script. A campaign needs `planet` then, a team map `teams` in its script |
| `planet` | for a campaign, when it is not that of the ground |

**Leave these out of `script`:** `name`, `mission_name`, `planet`, `next_mission`, `own_code`, `mis_made`, `patrols`, `author`, `exe` and `line_end`. They stand elsewhere in
the project or follow from it. The next mission is the next one of the list. The teams of a map are those with a drop point.

**`"@"` and an `id`** can stand in `destroy`, `first_nav`, `border.center` and `drop_points[].name`, in `group` of a vehicle and in `patrol` of a group. With `destroy` the tool
takes the Script Class from the group: its `class`, or else its name.

### The objects

Each has an `id`, a `kind`, and `x` (to the east) and `y` (to the north) in metres from the middle of the map. The name in the `.mis` is `name`, or the `id` without one.
There is no height: the tool that makes the `.mis` puts each thing on the ground.

| `kind` | what it needs | what it can have | for |
|---|---|---|---|
| `drop`, a drop point | | `heading`; `team` on a map | both |
| `turret` | `team` | `indestructible` | both |
| `vehicle` | `vehicle` (its number, such as 4 for a Talon), `team` | `group`, `heading`, `pilot` (0, or 16 to 24), `above` (metres over the ground; a flyer needs it) | a campaign |
| `path` | `points`, a list of `[x, y]`, in the place of `x` and `y` | `above` | a campaign |
| `nav`, a nav marker | `label`, such as `alpha` or `convoy` | `hidden` | a campaign |
| `flag` | `team`: `blue` or `purple`; no `name` | | a map |
| `heal`, `ammo`, `zen`: pads | `team`; no `name` | | a map |

`heading` is in degrees: 0 is north, 90 west. A team is `none`, `yellow`, `blue`, `red` or `purple`.

### What the messages mean

Each message begins with the place of the key. **Places are counted from 0:** `missions[0].objects[2].group` is the key `group` of the third object of the first mission.

- **`REFUSED:`** the scripts are not written.
- **`warning:`** they are written, and something will probably not be as you want it.
- **`note:`** good to know.

**Two kinds of refusal.** A file is not even opened when it has another `format`, a key or a word that this version does not know, or a text where a number belongs. It may come from a
newer tool. Everything else is told when you build, all at once. So a project that is only half done can be saved and opened.

### Refusals

Everything the sections of the scripts refuse is refused here too. Besides:

| refused | why |
|---|---|
| an `"@"` that nothing has, or that means a thing of another sort | the script would name something that is not there |
| a path in a script that the `.mis` will not have | the same |
| `destroy` for a group without a vehicle | the objective could never be completed |
| `destroy` for a group whose name cannot begin a function, such as `1st` | give the group a `class` |
| two things with one path, or one `id` | a script reaches only the first |
| a name the `.mis` has already: `Volumes`, `world`, `Environment`, `Turrets`, `triggers`, `PowerGenerators`, `BlueBase`, `PurpleBase`, `DropPointGroup` | the game's scripts and the other tool use them |
| a mission of a campaign without a drop point | the player could not start |
| a map without the drop points and flags of its game; a team in `teams` without a drop point | players could not start, or not score |
| `next_mission` in a script, whether that mission exists or not | the order of the list says it |
| a place beyond 12288 m, `above` below 0, a flyer without `above`, a number that is no vehicle | |
| a first nav marker that is `hidden` | the player could not see it |
| a mission named like the file for another one's code | your code would be written over |
| `ai_respawns` on a map without `own_mis` | a map from a project has no computer vehicles yet |
| `hud_map_offset_x`, `hud_map_offset_y`, `orders`, `triggers` in a map's script | a web page writes these lines into the finished script. This tool cannot |

### Warnings and notes

- A primary objective that nothing completes: it has no `destroy`, and the mission no `own_code`.
- A nav marker, and no `first_nav`. More than one marker, and none hidden. No marker at all.
- A flyer less than 3 m over the ground, or on a path without `above`.
- `planet` is not that of the ground.
- News or an event that nobody can read, or that comes twice (section 25).
- Your `<name>_code.cs` is not there; it has no `init()`; it has a function that the tool writes too; it has a function for a Script Class that no vehicle has.
- Your own `.mis` was not looked at.
- A campaign mission on ground of the game. The `.mis` names it with its folder. Multiplayer maps do so, but no campaign mission that uses it so has been tried.

**Give the folder, and the tool looks into it.** Then your `<name>_code.cs` is read, and so is your own `.mis` when `mis_tree.py` lies beside `cs_gen.py`: a path that it does not have
is refused, and so is a `.mis` without a drop point.

### Building again: `ss-built.txt`

Beside the scripts lies `ss-built.txt`. It lists each script with its sha256, a number that changes when one letter of the file changes. At the next build:

| the file | what happens |
|---|---|
| is as the last build wrote it | it is replaced |
| was changed since, or was not written by this tool | **nothing at all is written.** The tool names the file |
| is not there | it is written |
| comes from an earlier build, and the project makes it no more | it stays, and the tool names it. If it was changed since, the tool says that too: look for your own code in it |

So change the project file, not the scripts, and put your own code into `<name>_code.cs`. The tool never writes that file. If you gave a mission a new name, rename its code file yourself.
`sha256sum -c ss-built.txt` compares the files too.

### Not offered

- **The `.mis`, and what only its maker can know:** heights, a thing in bad ground, whether your `.ted.vol` is there.
- **Whether the paths in your own code are right.** `cs_lint.py --mis` looks at that once you have the `.mis`.
- **Buildings, triggers, computer vehicles on a multiplayer map, camera paths.** The format has no place for them yet. Use `own_mis`.

### For a page

These functions are pure and written to be ported line for line, as in section 10:

| function | gives |
|---|---|
| `check_project(project, facts, at_hand)` | `{"opening", "errors", "warnings", "notes"}`, each a list of messages. With something in `opening` nothing else was looked at |
| `project_files(project, facts)` | the scripts, as `build_files()` gives them |
| `project_spec(project, facts)` | the spec for `campaign_folder` or `map_script` that the project means |
| `project_still_to_make(project)` | the files that are not made here: `[path, "tool" or "you", what it is]` |
| `project_plan(project, made, old, there)` | what a build does with a folder, and the new `ss-built.txt`. The caller works out the sha256 |

- `at_hand` is `None` (`null`) when nobody looked into the folder. Else it is `{"mis": {name: [paths]}, "drops": {name: number}, "code": {name: text}}`, names and paths in lower case,
  with `/` in the paths. `drops` is how many drop points (`SimDropPoint`) that `.mis` has. It may be left out.
- The scripts get `"own_code": false` when the project does not have `own_code`. So they never have the marked place for your code: it would stop the next build.
- `isinstance(v, (int, float))` in `is_number()` is `typeof v === 'number'`. A number as large as `1e999` is endless and is refused.

<details>
<summary>Where this comes from</summary>

The format is this collection's own; no script and no tool of the time has it. What it takes from the game:

| what | source |
|---|---|
| the paths of the drop points and the groups of a map | the stock maps [S]; `CTFstdLib.cs` finds a flag by its path [S] |
| a drop point in each campaign mission | all 35 [S] |
| the ground from -12288 to 12288 m | all 75 stock missions [S] |
| the 37 labels of a nav marker | stock `Mission.Strings.cs`, `IDNAV_ALPHA` and those after it [S] |
| 3 m for a flyer | the lowest of 30 stock flyers measured stands 2.2 m over the ground [S] |
| no label until N is pressed | seen, retail 1.003 [R] |
| the pilots 0 and 16 to 24 | Dynamix's own, in every install [S] |

A function for a vehicle is found by the vehicle's name too, not only by its Script Class, so a function for a vehicle's name brings no warning.

</details>
<!-- ==== project files: end ==== -->
