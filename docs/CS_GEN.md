# cs_gen.py: a script generator for Starsiege

Version 1.7. Free to use and share; not to be sold.

`cs_gen.py` writes eighteen kinds of Starsiege `.cs` script for you: server configs, map scripts, campaign files and
more. You write a small text file that says what you want, and the program writes the script. If your file would make
a broken script, it says what is wrong and writes nothing.

**A script it writes is untested until you load it in the game.** Its first lines say so too.

Start here:

- [Your first script](#your-first-script), in five steps;
- [What do you want to make?](#what-do-you-want-to-make), a table of the kinds;
- [All sections of this manual](#all-sections-of-this-manual).

**Words used on this page**

### Words of this tool

| Word | Meaning |
|---|---|
| spec | your small text file. It says what the script shall do, and `cs_gen.py` reads it |
| JSON | the way a spec is written: names and values between `{` and `}`, as in `{"kind": "map_script"}` |
| key | a name in the spec, such as `"hostname"`. Its value stands after the colon |
| kind | what sort of script you want. The key `kind` says it |
| list | several values between `[` and `]`, with commas between them |
| true/false | yes or no, written `true` or `false` without quotes |
| default | the value that counts when you leave a key out |
| refusal | a message that starts with `REFUSED:`. No script is written until you mend the spec |
| warning | a message that starts with `warning:`. The script is written, but look at what it says |
| head | the comment lines at the top of a script. The game does not run them |
| vector | a finished example, a spec with the script it must give. Vectors are used to test the tool |
| facts file | `facts.json`: names and numbers from the game's own scripts, which `cs_gen.py` needs |
| fold | a line such as **Evidence and details** that you click to open. You can skip folds on a first read |
| tag | letters in a fold that say how a fact is known |

### The tags

| Tag | Known from |
|---|---|
| none | experienced scripters |
| [S] | the scripts and documents that came with the game |
| [C] | community scripts and documents, credited by handle |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

In this manual the version of the game stands in the tag too, as in `[E, 1.004]`: the version it was run or read on.

### Words of the game

| Word | Meaning |
|---|---|
| map, mission | one game on one map: a `.mis` file with the objects and a `.cs` script of the same name |
| stock | made by Dynamix and shipped with the game |
| community | made by players |
| server | the copy of the game that runs the map and its script |
| dedicated server | a server started on its own, with no player at it |
| config | the script that a dedicated server is started with: its name, its limits and its maps |
| Create Game screen | where a player starts a server from inside the game. That player is the host |
| drop in | a player's vehicle arriving on the map. It arrives at a drop point |
| AI, computer vehicle | a vehicle driven by the computer |
| vehicle ID, player ID | the number the game gives each vehicle, and each player |
| trigger | an area on the map that notices a vehicle entering it |
| mission editor | the game's own tool for placing objects on a map |
| marker | an object that you place in the mission editor to mark a spot |
| path | the names from `MissionGroup`, the group that holds the map's objects, down to one object, with `/` between them |
| console | the text window where the game and its scripts write messages |
| Script Class | a name you give an object in the mission editor. Functions that begin with it belong to that object |

### Words of scripts

| Word | Meaning |
|---|---|
| function | a named piece of script that can be run, such as `iceSounds()` |
| callback | a function the game calls when something happens, such as `onMissionLoad()` |
| argument | a value given to a function, between its brackets |
| global | a variable (a named value) that starts with `$`; every script can see it |
| local | a variable that starts with `%`; only its own function sees it |
| `exec()` | the command that loads another script |
| library | a script of ready functions that other scripts load |
| chain | all the scripts a map loads, one from another |
| dot-operator variable | a value kept on an object, such as `%vehicleId.variable` |

## Your first script

This makes a server of your own, with two maps that came with the game. You need Python 3 and nothing else.

1. **Write the spec.** Open a plain text editor, such as Notepad. Type these lines, and save them as `myserver.json`
   in the folder that holds the folder `tools` of this release:

```json
{"kind": "server_config", "author": "YourHandle", "hostname": "My first server",
 "private": true, "missions": ["DM_Avalanche", "DM_Moonstrike"]}
```

2. **Run the generator.** Open a command window in that same folder and type:

```
python -I tools/cs_gen.py build myserver.json Server_My_First.cs
```

3. **Read what it says.** `wrote Server_My_First.cs` means that the script is there. `REFUSED:` names what to mend in
   the spec: mend it and run the line again.
4. **Copy `Server_My_First.cs`** into the game's main folder, where `Starsiege.exe` is.
5. **Start the server** from a command window in the game's folder:

```
Starsiege.exe -s Server_My_First.cs
```

On systems other than Windows, type `python3` in place of `python`.

In step 1, `private` keeps the server off the public server lists. [Section 4](#a-public-server-stands-still) says why
a first server should have it. In the script you will find your values again, beside the defaults for all you left
out:

```
$server::Hostname = "My first server";
```

```
$MissionCycling::Stage0 = "DM_Avalanche";
$MissionCycling::Stage1 = "DM_Moonstrike";
$server::Mission = $MissionCycling::Stage0;
```

To change something, change the spec and build again. The keys you can add are in section 4.

A script for a map of your own is [the example of section 1](#example-a-spec-and-its-script).

## What do you want to make?

| I want to make | `kind` | Section |
|---|---|---|
| the config of a dedicated server (`Server_*.cs`) | `server_config` | [4](#4-the-spec-server_config) |
| the script of a map: deathmatch, team deathmatch or capture the flag | `map_script` | [5](#5-the-spec-map_script) |
| the same, with computer vehicles that come back when destroyed | `map_script` | [5](#example-computer-vehicles-that-come-back) |
| an Overrun map | `overrun_map` | [13](#13-overrun_map-an-overrun-map-script) |
| a Swarm map | `swarm_map` | [14](#14-swarm_map-swarm) |
| an Overrun Convoy map | `overrun_convoy_map` | [15](#15-overrun_convoy_map-overrun-convoy) |
| a Seek and Destroy map of Mercenaries, Inc. | `mercs_sandd_map` | [16](#16-mercs_sandd_map-mercenaries-inc-seek-and-destroy) |
| a Paintball map | `paintball_map` | [17](#17-paintball_map-paintball-pb) |
| a Capture and Hold map | `cnh_map` | [18](#18-cnh_map-capture-and-hold) |
| a NASHERC racing map | `nasherc_map` | [19](#19-nasherc_map-nasherc-racing) |
| a Hunter or Team Hunter map | `hunter_map` | [20](#20-hunter_map-hunter-and-team-hunter) |
| the file `campaign.cs` of a single-player campaign | `campaign_definition` | [21](#21-campaign_definition-a-single-player-campaigns-definition-file) |
| the news of a campaign (`scanX.cs`) | `campaign_news` | [22](#22-campaign_news-a-campaigns-news) |
| the War Timeline of a campaign (`encyclopedia.cs`) | `campaign_timeline` | [23](#23-campaign_timeline-a-campaigns-war-timeline) |
| a mission of a campaign, for you to finish | `campaign_mission` | [24](#24-campaign_mission-a-mission-of-a-campaign-for-you-to-finish) |
| all these campaign files at once | `campaign_folder` | [25](#25-campaign_folder-a-whole-campaign-from-one-spec) |
| more maps for Rock's Four Horsemen, a game for a dedicated server | `four_horsemen` | [26](#26-four_horsemen-more-maps-for-rocks-four-horsemen) |
| Capture and Hold, King of the Hill or Overrun on a stock map | `mode_on_stock_map` | [27](#27-mode_on_stock_map-a-game-mode-on-a-map-of-the-game) |
| a scene the game plays by itself, with cameras, fades and voices | `cinematic` | [30](#30-cinematic-a-scene-the-game-plays-by-itself) |
| a whole campaign or a map from one project file | (several kinds) | [31](#31-a-project-file-a-campaign-or-a-map-from-one-file) |

## All sections of this manual

**If you only want a script,** read section 1, section 3 and the section of your kind. You can skip sections 7 to 12, 28
and 29. They are for programmers, and for people who check the tool.

**On this page**

1. [Use](#1-use)
2. [What it writes](#2-what-it-writes)
3. [The spec: common keys](#3-the-spec-common-keys)
4. [The spec: `server_config`](#4-the-spec-server_config)
5. [The spec: `map_script`](#5-the-spec-map_script)
6. [Refusals and warnings](#6-refusals-and-warnings)
7. [Every form it writes, with its source](#7-every-form-it-writes-with-its-source)
8. [The facts file](#8-the-facts-file)
9. [The test vectors and the check](#9-the-test-vectors-and-the-check)
10. [Porting `build()` to JavaScript, and the gate](#10-porting-build-to-javascript-and-the-gate)
11. [Not offered, and why](#11-not-offered-and-why)
12. [Proposals (not built)](#12-proposals-not-built)
13. [`overrun_map`: Overrun](#13-overrun_map-an-overrun-map-script)
14. [`swarm_map`: Swarm](#14-swarm_map-swarm)
15. [`overrun_convoy_map`: Overrun Convoy](#15-overrun_convoy_map-overrun-convoy)
16. [`mercs_sandd_map`: Mercenaries, Inc. Seek and Destroy](#16-mercs_sandd_map-mercenaries-inc-seek-and-destroy)
17. [`paintball_map`: Paintball](#17-paintball_map-paintball-pb)
18. [`cnh_map`: Capture and Hold](#18-cnh_map-capture-and-hold)
19. [`nasherc_map`: NASHERC racing](#19-nasherc_map-nasherc-racing)
20. [`hunter_map`: Hunter and Team Hunter](#20-hunter_map-hunter-and-team-hunter)
21. [`campaign_definition`: a campaign's definition file](#21-campaign_definition-a-single-player-campaigns-definition-file)
22. [`campaign_news`: a campaign's news](#22-campaign_news-a-campaigns-news)
23. [`campaign_timeline`: a campaign's War Timeline](#23-campaign_timeline-a-campaigns-war-timeline)
24. [`campaign_mission`: a mission of a campaign](#24-campaign_mission-a-mission-of-a-campaign-for-you-to-finish)
25. [`campaign_folder`: a whole campaign from one spec](#25-campaign_folder-a-whole-campaign-from-one-spec)
26. [`four_horsemen`: more maps for Rock's Four Horsemen](#26-four_horsemen-more-maps-for-rocks-four-horsemen)
27. [`mode_on_stock_map`: a game mode on a map of the game](#27-mode_on_stock_map-a-game-mode-on-a-map-of-the-game)
28. [Versions](#28-versions)
29. [`keys.json`: the list of the keys, for a page with forms](#29-keysjson-the-list-of-the-keys-for-a-page-with-forms)
30. [`cinematic`: a scene the game plays by itself](#30-cinematic-a-scene-the-game-plays-by-itself)
31. [A project file: a campaign or a map from one file](#31-a-project-file-a-campaign-or-a-map-from-one-file)

## What to know before you use a script

**The generator writes scripts only.** A map of your own also needs its `.mis` file, with the ground and the objects.
You make that in the mission editor.

**These parts have not been run in the game yet:**

- all that is new in versions 1.6 and 1.7 (below);
- the kind `mode_on_stock_map`. It puts known lines together in a new way, and its scripts say so;
- any scene of the kind `cinematic`;
- the two libraries that come with this tool.

**Some scripts need a library beside them.** The script's first lines say which one.

- **A map for a community game mode** (sections 13 to 20) needs the library of that mode on the server. It is not
  included. The script names the library, its authors and the sha256 (a number that tells whether two files are the
  same) of the copy that the kind was built against.
- **`respawnLib.cs`** comes with this tool. Two keys of `map_script` need it, `ai_respawns` and `player_pods` (section
  5).
- **`horsemenNavs.cs`** comes with this tool. The kind `four_horsemen` needs it (section 26).

**The kind `campaign_mission` gives you no finished mission.** It writes the briefing, the objectives and a marked
place for your own code (section 24).

<details>
<summary>Details: where the lines of a script come from</summary>

- Every line it can write is a form that a stock script or a community script uses, with one exception:
  `$Server::HostPublicGame = false;`, which the key `private` writes. Section 7 says what it rests on.
- The generator invents no script logic and writes no function of its own.
- A script that needs `respawnLib.cs` or `horsemenNavs.cs` calls it as the library's own head says, and the script's
  head says all this too. Both libraries are new.
- A community game mode was offered only where every map of it in the corpus (the collection of community scripts used
  here) is fixed forms plus values. Section 11 lists the modes that are not, and why.
- A spec that would make a broken script, or one that stops a server, is refused with a plain message.
- The program needs only Python's standard library.

</details>

### New in version 1.7

All of it is for a map script (section 5), and **none of it has been run in the game yet:**

- a group of computer vehicles can be a squad with a leader;
- computer vehicles can come back at the drop points of their team;
- first orders for computer vehicles, texts at triggers, and the middle of the overhead map.

### New in version 1.6

**A project file.** One file holds a whole campaign, or one map: its missions, what stands on each map, and what each
script says. `cs_gen.py project` finds what does not fit together, such as an objective that names a group no map has.
Then it writes the scripts (section 31).

A second tool, `tools/from_reconstruction/scripts/mission_to_spec.py`, makes the map files (`.mis`) from the same file
(section 31, step 3).

**More for a campaign's mission** (section 24). Its script can now end the mission when a group is destroyed, send a
group along a path, and show the first nav marker.

**None of this has been run in the game yet.** What changed in each version is in section 28.

## 1. Use

You run `cs_gen.py` in a command window. Most people need one command only, `build`:

```
python3 -I tools/cs_gen.py build SPEC.json OUT.cs
```

`SPEC.json` is your spec, and `OUT.cs` is the script to write. On Windows, type `python -I` in place of `python3 -I`.

- **Give the script the name its head tells you.** The game finds a script by its name. For
  `"mission_name": "DM_My_Map"` the head says `Save it as DM_My_Map.cs ...`. `build` warns when `OUT.cs` has another
  name.
- **`REFUSED: ...`** names something to mend. Nothing was written.
- **`warning: ...`** names something to look at. The script was written all the same.
- **When a library must go with it,** `build` says which file to copy, and from where. It does not copy it.

The kind `campaign_folder` makes several files. For that kind, give a folder in place of `OUT.cs`. The files go into
`OUTFOLDER/campaign/<Folder>/`. **A file that is there already and is different is never replaced,** since it may hold
your own code. `build` then names that file and writes nothing at all.

### Example: a spec and its script

This is the spec of a deathmatch map with three pieces of music and the sound of an ice planet:

```json
{"kind": "map_script", "author": "YourHandle", "game_type": "dm", "mission_name": "DM_My_Map",
 "music": ["Gnash", "Cloudburst", "Cyberntx"], "planet_sound": "ice"}
```

It gives this script. Its place is the game's `multiplayer` folder, beside your map `DM_My_Map.mis`:

```
// Author: YourHandle
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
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

### All commands

| Command | What it does | Who needs it |
|---|---|---|
| `build` | checks the spec and writes the script | everybody |
| `project` | checks a project file; with a folder given, it writes the scripts too (section 31) | who makes a whole campaign or map |
| `check` | builds the test vectors again and runs the checker `cs_lint.py` on every script (section 9) | who tests the tool |
| `keys` | writes the list of the keys of every kind (section 29) | who makes a page with forms |
| `facts`, `vectors` | make the facts file and the vectors (section 8) | who works on the tool itself |

<details>
<summary>Details: every command line, options, exit codes, how the spec is read</summary>

```
python3 -I tools/cs_gen.py build SPEC.json OUT.cs [--facts facts.json]
python3 -I tools/cs_gen.py build SPEC.json OUTFOLDER [--facts facts.json]
python3 -I tools/cs_gen.py project FILE [OUTFOLDER] [--facts facts.json]
python3 -I tools/cs_gen.py check tools/cs_gen_vectors [--lint cs_lint.py | --no-lint]
python3 -I tools/cs_gen.py facts OUT.json
python3 -I tools/cs_gen.py vectors DIR
python3 -I tools/cs_gen.py keys OUT.json [--facts facts.json]
```

What stands in `[ ]` may be left out.

- **Where the files are.** In the release the program is `tools/cs_gen.py`. Its test vectors and the facts it builds
  from are in `tools/cs_gen_vectors/`.
- **`build`** ends with exit code 0, or with 1 when the spec is refused.
- **The facts** come from `--facts FILE`, else from the `facts.json` of the test vectors (`cs_gen_vectors/` beside
  `cs_gen.py`), else from a `facts.json` beside `cs_gen.py`. With none of them `build` stops and says so.
- **File names of a campaign:** `campaign.cs`, `scanX.cs`, `encyclopedia.cs` and `<mission name>.cs`.
- **The spec is read as a browser reads JSON.** A UTF-8 byte order mark at the start (hidden bytes that Notepad
  writes) is dropped. `NaN` and `Infinity` are not JSON: with them the file is refused.
- **`check`** needs `cs_lint.py` beside `cs_gen.py`, or `--lint FILE`. With `--no-lint` it compares the bytes only and
  says so.
- **`facts` and `vectors`** read the stock scripts and the tool tables. They run only where those tables are at hand,
  and the release does not have them. `build`, `check` and the tests need the shipped `facts.json` only.
- **`keys`:** a copy of its list, `keys.json`, comes with the test vectors.

</details>

## 2. What it writes

This section says what you find in a script when you open it. You can skip it and go to the keys (section 3).

**The head.** Every script begins with four comment lines, which the game does not run:

```
// Author: <author>
// Made with cs_gen.py <version> (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
```

The line `// Author:` keeps the maker's name with the file when it is shared or catalogued.

**The text.** A script holds plain English letters, digits and signs only (ASCII). A letter such as ö in the spec is
refused. The same spec always gives the same file, whatever the order of its keys.

<details>
<summary>Details: line ends, line breaks and tabs</summary>

- Every value of the spec must be printable ASCII, so nothing else can get into the script. The texts of a campaign,
  and `code` of a cinematic, may have line breaks, written `\n`. A timeline has the tabs of the stock file. A mission
  has three tabs before each further piece of a long text.
- Line ends are LF unless the spec says `"line_end": "crlf"`. The game loads both. The stock scripts, retail 1.000's
  and the 1.004 patch's alike, are CR LF.
- The file ends with exactly one line end, never with stray bytes after it.

</details>

### In a server config

It holds these, in this order:

1. the server's name, password and limits;
2. team play and its teams, and team damage when you ask for it;
3. the two switches that keep a server off the public lists, when you ask for them;
4. the list of maps, and the map to start with;
5. the lists of allowed vehicles, components and weapons.

<details>
<summary>Details: the source of the form</summary>

- The order is that of the stock `Server_DM_ALL.cs` and `Server_TDM_ALL.cs`.
- The allow lists stand either at the file's top level (outside any function; retail 1.000's stock form) or inside
  `function setAllowedItems()` (stock 1.004's form, and the community's). Section 4 says which to take.

</details>

### In a map script

It always holds the map's name, `$missionName`; the two `exec()` lines that load the libraries of its game type; and
`setDefaultMissionOptions()`, the settings for the Create Game screen. The rest depends on the game type and on your
keys:

| With | The script also has |
|---|---|
| capture the flag | the six flag and score values, and `onMissionStart()`, which calls `initGlobalVars()` |
| `music` | `onMissionLoad()` with the music |
| `pads` | the pad values in `onMissionStart()`, and the stock maps' own triggers for heal, ammo and all-in-one pads |
| `planet_sound`, `weather_sound` | the sounds in `onMissionStart()` |
| `ai_respawns` or `player_pods` | the line that loads `respawnLib.cs`, `onMissionEnd()`, and a copy of a stock callback with one more call at its end |

**Your `.mis` must fit the game type:**

- **deathmatch:** a group of drop points named `DropPointGroup`;
- **team deathmatch:** at least two teams with drop points;
- **capture the flag:** one base for each team, with its flag and its flag trigger.

<details>
<summary>Evidence and details</summary>

- The form is that of Dynamix's `DM_Template.cs` and `CTF_Template.cs`.
- "All DM's must include DropPointGroup", "All TDM's must include at least 2 teams": `DM_Template.cs`. The bases with
  flag and flag trigger are as the stock CTF missions have them.
- The copied callback is the stock library's `vehicle::onAdd()` or `vehicle::onDestroyed()` (section 5).

</details>

### In the other kinds

- **A game-mode map script** (sections 13-20) holds the forms that the maps of that mode share, in their order, with
  your values. Its head names the library it needs. It also quotes what the library's author says a map must hold.
- **A campaign definition** (section 21) holds the three forms of every campaign's `campaign.cs`.
- **A campaign's news or War Timeline** (sections 22 and 23) holds one block for each item of the spec. One last line
  makes the file that the game reads.
- **A campaign mission** (section 24) holds the briefing, the objectives, the drop points, the functions that are the
  same in every mission, and a marked place for your own code. **It does nothing by itself:** you write the enemies,
  their orders and the moment of victory.
- **A campaign folder** (section 25) is those four kinds of file, made from one spec and joined. Each mission names
  the next one, and `campaign.cs` names the first. A `readme.txt` says what is left to do by hand.
- **The file for Four Horsemen** (section 26) loads `horsemenNavs.cs` and then has one line for each base of each map.
- **A mode on a map of the game** (section 27) is the script of that mode, as in sections 13 and 18, with a few
  functions more. They let the map's own repair and ammo pads do the mode's work.
- **A cinematic** (section 30) is a chain of shots: each shot orders the fade and the camera of the next one. The
  camera paths are not in it. They stand in the `.mis`.

The lines quoted in a game-mode script are the library author's word, not a checklist made for this tool.

## 3. The spec: common keys

Every spec has these keys, whatever its kind. Two are required, `kind` and `author`.

A spec is one JSON object: everything stands between one `{` and one `}`. Each key stands in quotes, then a colon,
then its value. Commas stand between the keys.

| key | value | default | notes |
|---|---|---|---|
| `kind` | the name of one of the eighteen kinds ([the table](#what-do-you-want-to-make)) | required | |
| `author` | text | required | your name or handle, written into the head; one line, not empty |
| `exe` | `"1000"` or `"1004"` | `"1004"` | the version of the game the script is for, in quotes |
| `line_end` | `"lf"` or `"crlf"` | `"lf"` | the line ends of the file; the game loads both |

- **Large and small letters count in a key.** `hostName` is not `hostname`. A key that the kind does not know is
  refused.
- **A fixed choice must be written exactly as listed.** `"DM"` in place of `"dm"` is refused, and the message gives
  the right spelling. This holds for every key whose values come from a fixed list: `kind`, `exe`, `line_end`,
  `game_type`, `items_form`, `way`, `where`, `camera`, team colours, sound and formation names, and the others. Names
  of music tracks and of maps may be in any case; where the case does not matter elsewhere, the section says so.
- **Numbers are whole numbers,** without quotes: `16`. Only the kind `cinematic` takes numbers with a point, such as
  `11.75`.
- **Host name, password and map names may not hold `"` or `\`.** The texts of a campaign's news, timeline and missions
  may.

<details>
<summary>Details: numbers, quotes, and what "1000" changes</summary>

- `16.0` is read as 16.
- `"` and `\` are refused in every text that is written inside `"..."` in the script. In a campaign's texts the tool
  writes them as the script needs them (section 22).
- `author` must be printable ASCII.
- With `"exe": "1000"` (retail 1.000) a spec is refused what 1.000 does not have (`team_damage`).

</details>

## 4. The spec: `server_config`

This kind writes the script that a dedicated server is started with. [Your first script](#your-first-script) is an
example. The server is started with `Starsiege.exe -s <file name>`. Only `hostname` and `missions` are required, and
`teams` when `team_play` is true. The defaults are those of the stock `Server_DM_ALL.cs`.

### The keys of a server config

| key | value | default | source and notes |
|---|---|---|---|
| `hostname` | text, 1 to 21 characters | required | |
| `password` | text | `""` | empty: none |
| `max_players` | 1-999999 | 16 | |
| `frag_limit` | 0-999999 | 0 | kills that end the mission |
| `time_limit` | 0-1440 | 20 | minutes for each map. **0 is a whole day** |
| `mass_limit`, `combat_value_limit` | 0-999999 | 0 | per vehicle |
| `team_mass_limit`, `team_combat_value_limit` | 0-999999 | 0 | per team |
| `tech_level_limit` | 0-128 | 0 | |
| `team_play` | true/false | false | **a team map needs `true`** |
| `teams` | list of `red`, `blue`, `yellow`, `purple` | required with `team_play` true | at least two |
| `drop_in_progress` | true/false | true | `false`: no late joins |
| `allow_mixed_tech` | true/false | true | |
| `factory_veh_only` | true/false | false | only the preset vehicles |
| `team_damage` | true/false | not written | |
| `private` | true/false | false | off the public lists |
| `log_file` | a `.txt` or `.log` name, 31 characters at most | `""`, no log | **holds network addresses** |
| `missions` | list of map names, at least one | required | in this order |
| `custom_maps_ok` | true/false | false | `true`: not only stock maps |
| `start_stage` | 0 to the last stage | 0 | which map comes first |
| `items_form` | `"top_level"` or `"set_allowed_items"` | `"top_level"` | |
| `vehicles`, `components`, `weapons` | `{"all": ..., "on": [ids], "off": [ids]}` | `{"all": true}` | allow lists |

### Limits and who may join

- **0 means "no limit"** for `frag_limit`, the mass limits, the combat value limits and `tech_level_limit`. It does
  not mean that for `time_limit` ([The time limit](#the-time-limit)).
- **`max_players`:** the stock config calls 16 the highest recommended. A larger number is written, with a warning. No
  highest number is known.
- **`frag_limit`** counts the kills of one player. When somebody has that many, the mission ends.
- **`team_mass_limit` and `team_combat_value_limit`** are used only with team play.
- **`drop_in_progress`:** `false` refuses a join while a game is under way.
- **`allow_mixed_tech`:** `true` lets human vehicles use Cybrid components, and the reverse.

<details>
<summary>Evidence and details</summary>

- `hostname`: stock configs say "Must be less then 22 characters". `password`: "Leave blank for none" (stock).
- `max_players`: stock says "16 is highest recommended", and `Server_WAR.cs` "12 is highest recommended for this
  game". Dynamix's press kit: "Player limit is determined by available bandwidth, with no hard coded limit in the
  game". Community configs set 17, 20 and 64. No script or document gives an upper limit, so none is set beyond the
  tool's own limit for whole numbers.
- `frag_limit`: stock says "If zero, kills are never reset".
- The four mass and combat value limits: 0 is no limit (stock).
- `tech_level_limit`: stock says "less then or equal to 128 or zero for no limit".

</details>

### The time limit

`"time_limit": 30` ends each map 30 minutes after the first player drops in. The time before that does not count.

**0 does not mean "no limit".** The map then lasts 1440 minutes, a whole day. That is the longest the game allows.
This was read in the 1.004 program, not run.

<details>
<summary>Evidence and details</summary>

- With 0 or a blank limit the game uses 1440 minutes [E, 1.004; not run].
- Other texts say it in other words. The Pilot Guide: "Leave blank to indicate no time limit", but no multiplayer game
  lasts longer than 1440 minutes. The game's own message: "a positive number less then or equal to 1440 ... or leave
  it blank". Stock `Server_WAR.cs` writes 0, under the comment "Must be a positive integer" [S].

</details>

### Team play and teams

**For a team map, write `"team_play": true` and name its teams:** `"teams": ["blue", "purple"]`. A dedicated server
takes both from its config, for every map in its list. What a map's own script says does not change the game's teams.
This was read in the programs of 1.000 and 1.004, not run.

- **Name the colours your maps are made for.** The stock `CTF_` maps are for blue and purple, `WAR_Martian_Standoff`
  for red and yellow, `Starsiege_Football` for red and blue. `build` warns when `teams` names fewer than two of a
  listed stock team map's colours.
- **At least two teams.** Without team play, `teams` is refused.

**`team_damage`** is whether team-mates hurt each other. `true` is full damage. `false` cuts it to 1 percent, and on
1.004 so does leaving it out. The effect of the key was read in the program, not run. It is refused with
`"exe": "1000"`, as retail 1.000 has no such setting.

<details>
<summary>Evidence and details</summary>

- `team_play` writes `$server::TeamPlay`. The engine reads `TeamPlay` and the team list once, when the server starts,
  and a dedicated server never runs a map's `setDefaultMissionOptions()` [E, retail 1.000 and 1.004].
- The stock libraries read `$server::TeamPlay` again at each mission. So a `TeamPlay` line that a map runs later
  changes the script rules and the scoreboard [S], not the engine's teams [E, retail 1.000 and 1.004].
- `teams` writes the four `$server::AllowTeam...` lines, those named `TRUE`, the others `FALSE`. The maps' own
  `AllowTeam` lines are not run on a dedicated server [E, retail 1.000 and 1.004].
- At least two teams: the manual says so. Each stock team map allows fixed colours, and every stock config that runs one
  allows the same.
- `team_damage` writes `$server::TeamDamage`, from the 1.003 patch. The cut to 1 percent is in multiplayer [E, 1.003
  and 1.004].
- `team_damage` not set: 1.003 gives full damage (its readme: on by default in 1.003, off in 1.004).

</details>

### The list of maps

`missions` holds the maps in the order in which they are played. The game goes to the next one by itself when a
mission ends. After the last it starts again at the first.

`start_stage` is the place of the map that the server begins with: 0 is the first of the list, 1 the
second. (The script calls the places of this list `Stage0`, `Stage1` and so on.)

- **Write the map's name alone:** no folder, and no `.mis` or `.cs` at its end.
- **A stock map** is taken as it is: there are 24. Any other name is refused, unless you write `"custom_maps_ok": true`.
- **A map the server does not have stops the round of maps.** The server then has no mission at all, and it does not
  go back to the first map. So check each name of your own maps: `build` can only warn.
- **A stock team map needs `team_play`,** or it is refused.
- **A map of your own named `CTF_...` or `TDM_...` counts as a team map.** `build` warns when `team_play` is false.
  For a `CTF_` map it also warns when `teams` is not exactly blue and purple. If your map has bases for other teams,
  pay no attention to that.

<details>
<summary>Evidence and details</summary>

- The lines are `$MissionCycling::Stage0`, `Stage1`, ... and, for `start_stage`,
  `$server::Mission = $MissionCycling::StageN;`.
- A stock name may be written in any case: the stock `Server_DM_ALL.cs` writes `DM_Terran_conquest`.
- `DM_`, `TDM_` or `CTF_` alone is refused.
- No ending, because the stock `loadMission()` adds `".mis"` and `".cs"` to the name.
- The stock team maps are those whose script sets `$server::TeamPlay` true: the six `CTF_` maps,
  `WAR_Martian_Standoff` and `Starsiege_Football`.
- Blue and purple are the teams of all six stock `CTF_` maps.

</details>

### A public server stands still

**Write `"private": true` for a test server, for a game with friends, or for a local network.**

A server that is not private looks for Dynamix's old list servers, which are gone. A stock 1.004 server then stood
still for about 30 seconds, 2 minutes after its start and again at 4 minutes, and its players froze. By the program it
goes on every 2 minutes; that was read, not run.

**For a public server,** put list servers that exist into `master.cs` (a stock script in the game's `scripts` folder
that lists the list servers, the servers that collect the public games), and take the dead names out. With `private`
false or left out, `build` warns for 1.004.

<details>
<summary>Evidence and details</summary>

- The stops at 2 and 4 minutes: [R, 1.004]. By the program it goes on every 2 minutes [E, 1.004].
- How long it stands still depends on how the machine's name lookup answers.
- `true` writes `$serverHeartBeat = false;` and `$Server::HostPublicGame = false;`. The first is a stock line
  (`console.cs`). The second is set by no known stock or community script (section 7).

</details>

### The log

With `"log_file": "my_server_log.txt"` the game writes kills and scores into that file. It lies in the game's main
folder, beside `Starsiege.exe`. **Nobody has tried this with a script of this tool yet;** what follows is read from
the stock scripts.

**Do not pass the log on as it is.** It holds the names and network addresses of your players. The script's head says so
too.

| the log gets | on which stock maps |
|---|---|
| each kill: who was destroyed and by whom, with both network addresses and the time | all but `Starsiege_Football` |
| each player who joins, with the address and the time | the `DM_` maps only |
| the scores at the end of each map, with every player's address | all |
| the map's name and the server's limits at its start | `CTF_Balance_of_Power` only |
| each player who leaves | none |

- **You rarely see which map a score belongs to.** The scores do not name it. A map made here writes its name at the
  start with `"mission_log": true` (section 5), or when it has no `music`.
- **A map's own functions can leave lines out,** or a game mode's library can. Each line is written by one function of
  the stock scripts. When a map has a function of the same name, the line comes only if the map's own calls the log
  too.
- **The file only grows.** Nothing empties it. Delete it now and then, while the server is off.
- **If no file appears,** make an empty one of that name. One author says that the game cannot make a new file; in
  runs it did.

<details>
<summary>Where this comes from</summary>

- `$missionLogFile` is read each time a line is written, by `missionLog()` and `missionMsg()` of stock
  `missionStdLib.cs`; an empty value writes nothing [S, 1.004]. Both write only in a multiplayer game. Stock
  `autoexec.cs` holds the line switched off: `// $missionLogFile = "log.txt";` [S]. The server file is run after
  `autoexec.cs`, so its value counts [S, 1.004].
- The file is written with `fileWrite(..., append, ...)`. A bare name lands in the game's folder [R, 1.004]. That it
  made a new file: [R, 1.003r and 1.000]. The remark that it cannot: the page of the script PlayerLog [C].
- **Kills:** `vehicle::onDestroyedLog()`, called by `vehicle::onDestroyed()` of `DMstdLib.cs`, `CTFstdLib.cs` and
  `WAR_Martian_Standoff.cs`. `Starsiege_Football.cs` has one of its own without the call [S].
- **Joins:** `player::onAddLog()`, called by `player::onAdd()` of `DMstdLib.cs` alone. `CTFstdLib.cs`,
  `WAR_Martian_Standoff.cs` and `Starsiege_Football.cs` have a `player::onAdd()` without it [S].
- **Leaves:** `player::onRemove()` of `missionStdLib.cs` would write them. But `multiplayerStdLib.cs`, which every
  stock map loads after it, has a `player::onRemove()` of its own without the call [S].
- **Scores:** `onMissionEnd()` of `missionStdLib.cs`. No stock map replaces it [S]. `NASHERCstdLib.cs` does, without
  the call; `HunterStdLib.cs` keeps this call and those for kills, joins and leaves [C].
- **The start:** `onMissionLoad()` of `missionStdLib.cs`. All 24 stock maps have one of their own, and only
  `CTF_Balance_of_Power.cs` keeps the call [S].
- The address comes from `getConnection()`: `IP:` and four numbers, then the port [C].

</details>

### The allow lists

`vehicles`, `components` and `weapons` say what the players may use. Leave them out, and everything is allowed.

Say first what holds for all, then name the exceptions by their numbers (ids):

| To allow | Write |
|---|---|
| only Emancipators | `"vehicles": {"all": false, "on": [30]}` |
| everything but the Shield Modulator | `"components": {"all": true, "off": [840]}` |

- **An id must be one that the stock data files define.** An id may be named once.
- **`"all": false` without an `"on"` allows nothing at all.** For `vehicles` that means no player can take one.
  `build` warns.
- **An `"on"` while `"all"` is true, or left out, changes nothing:** everything is allowed already. `build` warns of
  that too.
- **A ban does not reach everything.** AI vehicles that a script makes keep their stock weapons. A vehicle already in
  the field keeps the item it carries.

<details>
<summary>Details: the lines it writes, where the ids are, evidence</summary>

- Each list is written as the stock configs write it. First comes the keyword line, `allowVehicle(all, TRUE);` or
  `allowVehicle(all, FALSE);` (from `"all": true` / `false`). Then comes one line for each id: the `"on"` ids `TRUE`,
  then the `"off"` ids `FALSE`. Each has the item's name as a comment where a stock config gives one
  (`allowWeapon(101, TRUE); //Laser`).
- The ids: vehicles in `datVehicle.cs`, weapons in `datWeapon.cs`, components in the component files.
- What a ban does not reach: [R, 1.000].

</details>

### Where the allow lists stand: `items_form`

This matters when one of your maps bans items by itself, with `allowVehicle()` or the like in its own script.

| `items_form` | When the lists are set | A map's own ban |
|---|---|---|
| `"top_level"` | once, when the server starts | stays in force on the next maps, unless a map sets the item again |
| `"set_allowed_items"` | before each map | holds for that map only |

**For retail 1.000 take `"top_level"`.** With the other form the lines would not run there at all; `build` warns.

With `"set_allowed_items"` you can write `"vehicles": {"all": "default"}`. That allows the game's own standard list:
the Hercs and tanks of the Terrans, Knights, Cybrids, Metagen and Rebels, Harabec's Predator and the Pirate's
Emancipator.

**On retail 1.000 a ban of all vehicles leaves the cheat vehicles allowed** (the 1.003 readme's word for the vehicles
that players were not meant to have, which cheaters got into games). Since 1.003 it acts on every vehicle.
So with `"exe": "1000"`, `build` warns for `"all": false` and `"all": "default"` of the vehicles.

<details>
<summary>Evidence and details</summary>

- `"items_form": "top_level"` is retail 1.000's stock form, that of its 12 `Server_*.cs`. The calls stand at the
  file's top level, outside any function.
- `"set_allowed_items"` is the form of the 12 stock 1.004 `Server_*.cs`, and of about 100 community server files. The
  same calls stand inside `function setAllowedItems()`, which the stock 1.004 `loadMission()` calls before each map's
  script (`stdlib.cs`) [S]. A map's own calls run after it, so they still win for that map.
- Retail 1.000's `loadMission()` has no such call, and nothing in its stock scripts calls `setAllowedItems()` [S,
  1.000].
- `"all": "default"` writes `exec("defaultVehicles.cs");`. That stock list turns every vehicle off, then on those
  named above. The flyers, transports, artillery, drones and the other pirate, special, single-player and cinematic
  ids stay off.
- Four stock 1.004 configs open with this reset (`Server_DM_ALL.cs`, `Server_CTF_ALL.cs`, `Server_TDM_ALL.cs`,
  `Server_Football.cs`) [S], and 40 community configs.
- `allowVehicle(all, FALSE)` on every vehicle since 1.003: the 1.003 readme.
- Retail 1.000 ships no `defaultVehicles.cs` (the 1.004 patch adds it). A copy of 1.004's, which opens with
  `allowVehicle( all, false);   // first turn them all off`, leaves the cheat vehicles allowed there.

</details>

## 5. The spec: `map_script`

This kind writes the script of a multiplayer map for deathmatch, team deathmatch or capture the flag. The ground and
the objects are in the map's `.mis`, which you make yourself. The script `<Map>.cs` stands beside `<Map>.mis`. An
example with its script is in [section 1](#example-a-spec-and-its-script).

Only `game_type` and `mission_name` are required. Add a key when you want what it does.

**On a dedicated server, a `tdm` or `ctf` map needs `"team_play": true` and its teams in the server config** (section
4). The script says so in a comment.

### The keys of a map script

| key | value | default | source and notes |
|---|---|---|---|
| `game_type` | `"dm"`, `"tdm"` or `"ctf"` | required | deathmatch, team deathmatch, capture the flag |
| `mission_name` | letters, digits and `_` | required | also the name of the `.cs` and the `.mis` |
| `teams` | list of `red`, `blue`, `yellow`, `purple` | all four | |
| `disable_teams` | list of team colours (may be empty) | the teams not in `teams` | rarely needed |
| `ctf` | `{"max_flag_count", "flag_value", "carrier_value", "kill_points", "death_points", "flag_time"}` | 8, 5, 2, 1, 1, 240 | `ctf` only |
| `music` | list of track names, one or more | not written | |
| `mission_log` | true/false | false | with `music` only |
| `planet_sound` | a planet ([list](#sounds-of-the-planet-and-the-weather)) | not written | six are silent |
| `weather_sound` | `avalanche`, `earthquake`, `meteor`, `storm`, `wind` | not written | |
| `pads` | `{"heal_rate", "ammo_rate", "pad_wait_time", "zen_wait_time"}`, all four | not written | `dm` and `tdm` only |
| `ai_respawns` | an object with a list `groups` | not written | computer vehicles come back |
| `player_pods` | `"meteor"` | not written | a fireball at a drop-in |
| `orders` | a list of `{"who", "to"}`, both paths of the `.mis` | not written | orders at the start |
| `triggers` | a list of `{"class", "say"}`: a Script Class and a text | not written | a text at a trigger |
| `hud_map_offset_x`, `hud_map_offset_y` | whole metres, -999999 to 999999 | not written; the middle is then 0 and 0 | middle of the overhead map |
| `allow_deathmatch` | true/false | false | `tdm` only |
| `allow_team_play` | true/false | true | `dm` only |

### The name of the map

**Begin the name with the game type.** Players and server owners see by it what is played there, and `server_config`
warns by it (section 4).

| Game type | Name |
|---|---|
| deathmatch | `DM_...` |
| team deathmatch | `TDM_...` or `DM_...` |
| capture the flag | `CTF_...` |

Another beginning is written with a warning, as some community maps go without (`Night_Time`). These names are refused:

- such a beginning alone, `DM_`;
- the name of a stock map, in any case: a loose `.cs` of that name would replace the stock map's own script;
- the name of a script that maps load, such as `DMstdLib`;
- a name that Windows keeps for a device, such as `con`.

The script holds the name in `$missionName`.

### Teams

**`teams` says which teams players can join** when a player hosts the map from the Create Game screen. On a dedicated
server the teams of the server config count (section 4). A `tdm` or `ctf` map needs at least two teams. In a plain
deathmatch every player is on red, whatever this key says.

You can leave `disable_teams` out: the tool then closes the teams you did not name in the Create Game screen too. A
team named in both lists is written, with a warning.

<details>
<summary>Details: AllowTeam and disableTeam, and what stock maps do</summary>

- `teams` writes the `$server::AllowTeam...` lines, `true` for those named. `disable_teams` writes the
  `$server::disableTeam...` lines, `true` for those named.
- In the Create Game screen a team left out by `AllowTeam...` alone comes back as soon as the host picks a game type;
  `disableTeam...` keeps it out. So with fewer than four teams named the tool writes both [E, retail 1.000 and 1.004].
- With all four in `teams`, `ctf` writes four `false` lines, and `dm` and `tdm` write none.
- Only the Create Game screen reads `disableTeam...`: a `true` greys that team's box, so the team cannot be picked. A
  dedicated server never reads these lines [E, retail 1.000 and 1.004].
- The stock maps that allow fewer than four teams set each `disableTeam` to the opposite of its `AllowTeam` (the
  default here).
- `CTF_Template.cs` sets all four of each `true`, for the mapper to edit. Left so, the Create Game screen closes every
  team, while a dedicated server allows all four, since it reads only `AllowTeam...` [E, retail 1.000 and 1.004].
- Team maps of other kinds set them too (`WAR_Martian_Standoff.cs`, `Starsiege_Football.cs`). So does the stock
  deathmatch map `DM_City_on_the_Edge.cs` ("what can the server admin choose for available teams": Yellow and Purple
  `true` beside `AllowTeam` Red and Blue). The stock deathmatch maps that allow all four teams leave them out.
- "All TDM's must include at least 2 teams", "All CTF's must include 2 or more teams", "For straight DM's, everyone is
  red": the sources of the limits. At least one team must be named for `dm`.

</details>

### Capture the flag: the values of `ctf`

Any of these may be left out. Each is 0 to 999999; `max_flag_count` and `flag_time` are 1 or more.

| Name in `ctf` | What it is | Left out | In the script |
|---|---|---|---|
| `max_flag_count` | flags a team needs to win | 8 | `$maxFlagCount` |
| `flag_value` | points for a capture | 5 | `$flagValue` |
| `carrier_value` | points for killing a flag carrier | 2 | `$carrierValue` |
| `kill_points` | points for killing somebody who carries no flag | 1 | `$killPoints` |
| `death_points` | points lost for being destroyed | 1 | `$deathPoints` |
| `flag_time` | seconds a carrier may hold a flag before it goes home | 240 | `$flagTime` |

**The flag limit.** All six stock `CTF_` maps set 8, and so does this tool. Dynamix's `CTF_Template.cs` says 4, and up
to version 1.3 of this tool the default was 4. **To keep 4, write it in the spec:** `"ctf": {"max_flag_count": 4}`.
The other defaults are the values of `CTF_Template.cs`.

<details>
<summary>Evidence and details</summary>

What `kill_points` and `death_points` are: the comments at the head of stock `CTFstdLib.cs`, "how many points gained for
killing non-flag carrier" and "how many points lost for getting killed" [S].

</details>

### Music

`"music": ["Gnash", "Cloudburst"]` plays these tracks of the game's CD. The names that a stock 1.004 server knows are
`Yougot`, `Newtech`, `CloudBurst`, `SS4`, `Purge`, `Mechsoul`, `SS3`, `Watching`, `Terror`, `Gnash`, `Cyberntx` and
`SS1`.

- **Large and small letters do not matter** in a track name.
- **Any other name** is written with a warning. It plays only on a server whose `cdAudioTracks.cs` holds it.
- **`"mission_log": true`** keeps the line that writes "Mission Started" into the mission log ([The log](#the-log),
  section 4). Only a map with `music` needs it: without `music` the library writes that line by itself. It is written
  only when the server keeps a log.

<details>
<summary>Evidence and details</summary>

- The script gets `onMissionLoad()` with `cdAudioCycle(...)`.
- The 12 names are those that the stock 1.004 `cdAudioTracks.cs` registers, in track order. They are tracks 2 to 10
  and 12 to 14. A commented-out list of 16 above them registers nothing.
- How many: the stock multiplayer maps name 3 or 4, Dynamix's scripts of other kinds 1 to 4, community maps 1 to 7
  (`cdAudioCycle("Gnash");`; `TDM_Buzzbum.cs` names five). No script or document gives a maximum.
- A name is written as you give it. Stock maps write `"Cloudburst"` and `ss4` [S].
- The warning about another name comes in every kind. The community release `nightfall_v1.1` registers `"SS2"`, which
  `OV_Anvil.cs` names, `"SS5"`, `"Impact"`, `"Teaser"` and `"March"`.
- `mission_log` keeps `logStandardMissionStart();` in the map's `onMissionLoad()`. The templates and 23 of the 24
  stock maps with an `onMissionLoad()` of their own leave it out; `CTF_Balance_of_Power.cs` keeps it. Without `music`
  the map writes no `onMissionLoad()`, and the library's own, which writes the log, stays.

</details>

### Sounds of the planet and the weather

**`planet_sound`** takes one of `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`,
`venus`.

**Six of them play no sound:** `europa`, `mercury`, `moon`, `pluto`, `temperate` and `titan`. They do no harm, and
`build` warns of them. The others need the object `World\terrain` in your `.mis`.

**`weather_sound`** comes before the planet's sound. Any pair is accepted. The weather sounds need the object
`World\terrainPal`.

<details>
<summary>Evidence and details</summary>

- The sounds are the functions of the stock `missionStdLib.cs`, called in `onMissionStart()`: `iceSounds();` etc.
  `DM_Template.cs` lists nine of the planets'; `titanSounds()` is used by five stock maps.
- `europa`, `mercury`, `moon`, `pluto` and `temperate` are empty functions there. In `titanSounds()` the only sound is
  commented out [S]. Every kind that takes a planet warns of them.
- Planet and weather together: stock `CTF_Winter_Wasteland.cs` writes `windSounds();` then `iceSounds();`.
- `missionStdLib.cs` marks each weather "for" a planet: avalanche Ice, meteor Titan, earthquake Mercury, storm
  Temperate, wind Mars. Stock pairs wind with ice too, so any pair is accepted.

</details>

### Pads

A pad is a trigger that repairs a vehicle or gives it ammunition. **You need the key `pads` only to change the
values.** Without it, every trigger in your `.mis` with the Script Class `ZenHeal`, `ZenAmmo` or `ZenAll` is a pad
already, with the stock library's fixed values.

Write all four values together. Each is 0 to 999999:

| Name in `pads` | What it is | The stock library's own |
|---|---|---|
| `heal_rate` | repair for each contact | 100 points |
| `ammo_rate` | percent of ammunition for each contact | 5 percent |
| `pad_wait_time` | seconds a pad rests after use: the three pads above, and the library's pads of a team's colour that give ammunition (Script Class `YellowAmmo`, `BlueAmmo`, `RedAmmo`, `PurpleAmmo`) | the three pads: no wait; the team ammunition pads: 40 |
| `zen_wait_time` | the wait time that the library's zen pads of a team's colour read (Script Class `YellowZen`, `BlueZen`, `RedZen`, `PurpleZen`); the three pads above do not read it | 70 |

`heal_rate` and `ammo_rate` act only on triggers of those three classes. The two wait times are globals, so the
library's pads of a team's colour read them too, as the table says. In a `ctf` map `pads` is refused: no stock CTF
map sets them.

**The rules text that players read does not show your two times.** It shows the library's 40 and 70. This was
read in the scripts, not run.

<details>
<summary>Evidence and details</summary>

- The fixed pads are made by the stock library `multiplayerStdLib.cs`, which reads neither `$healRate` nor `$ammoRate`.
- The same library sets `$padWaitTime = 40;` and `$zenWaitTime = 70;` outside any function. Its team ammunition pads
  (`YellowAmmo` ...) pass `$padWaitTime` to `Zen::work()`, its team zen pads (`YellowZen` ...) pass `$zenWaitTime`, and
  its `ZenHeal`, `ZenAmmo` and `ZenAll` pass 0 [S, read; not run].
- The stock maps that set their own values (`DM_Cold_Titan_Night.cs`, `DM_Heavens_Peak.cs`, `DM_Impact.cs`,
  `DM_Lunacy.cs`) set the four values in `onMissionStart()` and define their own `onEnter` and `onContact` for the
  three pads, which read them. `"pads"` writes exactly that: the four assignments, and the six pad functions copied
  from `DM_Cold_Titan_Night.cs`.
- Two stock maps set three values: `DM_Moonstrike.cs` without `$padWaitTime`, `WAR_Martian_Standoff.cs` without
  `$zenWaitTime`.
- The rules text: the library writes it at its `exec`, before `onMissionStart()`, so it shows 40 and 70, as on the
  four stock maps [S, read from the order; not run].

</details>

### The middle of the overhead map

`hud_map_offset_x` and `hud_map_offset_y` move the middle of the overhead map, in metres. Give both or none. You need
them when your map lies far from the middle of its ground. This has not been run in the game yet.

The lines are `$server::HudMapViewOffsetX` and `...Y`. Five stock maps set them (`DM_Moonstrike.cs`: -1400 and 2400).

### Which modes the Create Game menu offers

A host who starts your map from the Create Game screen picks a mode there. Two keys say which modes the menu offers
besides the map's own:

- **`"allow_team_play": false`** in a `dm` map: the map is offered as a deathmatch only. Left out, it is offered as a
  team deathmatch too.
- **`"allow_deathmatch": true`** in a `tdm` map: the map is offered as a deathmatch too.

  **Your `.mis` then needs the group `MissionGroup\DropPointGroup`** beside the teams' groups, since every player
  drops in there. Without it players drop in at any drop point of the map, the teams' included (read in the 1.004
  program, not run). The script's head says that the group is needed.

Each of the two is refused for the other game types. This is what the tool writes:

| `game_type` | `TeamPlay` | `AllowDeathmatch` | `AllowTeamPlay` |
|---|---|---|---|
| `dm` | `false` | `true` | `allow_team_play`, default `true` |
| `tdm` | `true` | `allow_deathmatch`, default `false` | `true` |
| `ctf` | `true` | `false` | `true` |

`TeamPlay` is the mode the map is played in: `false` deathmatch, `true` teams. The other two are only what the menu
offers.

<details>
<summary>Details: templates, stock and community maps, dedicated servers</summary>

- The three settings are `$server::TeamPlay`, `$server::AllowDeathmatch` and `$server::AllowTeamPlay`. The last two
  are not tied to `TeamPlay`.
- Dynamix's `DM_Template.cs` keeps both `true` ("Do not edit this line!!!") and says to change only `TeamPlay` to
  `"true"` for a team deathmatch. Dynamix's `STDLIBIN.DOC` says the template "merely needs to be renamed and can be
  used for any straight DM or 4 team TDM".
- `CTF_Template.cs` and the stock team maps (the six `CTF_` maps, `WAR_Martian_Standoff.cs`, `Starsiege_Football.cs`)
  write `AllowDeathmatch = false`. In the table, the row `ctf` is `CTF_Template.cs`'s.
- The default `false` of `allow_deathmatch` is the form of the team maps that have no deathmatch drop points: a team
  deathmatch made here may have no plain `DropPointGroup`. The community's team maps that do say why:
  `TDM_Balance_of_Power.cs`, `TDM_Stab_n_Grab.cs`, `TDM_Starsiege_Football.cs`:
  `$server::AllowDeathmatch = false; // reds would be dropped on 1 base`; `SS function.doc`: `// no DM dropPoints`.
- Without the group the engine drops players at any drop point of the map [E, 1.004].
- Community deathmatch-only maps write the other switch false. `Night_Time.cs`:
  `$server::AllowDeathmatch = true; //DeathMatch only for this map` and `$server::AllowTeamPlay = false;`.
- `setDefaultMissionOptions()` is called only by the Create Game screen, when a host picks the map. The stock
  `loadMission()` defines it and does not call it [S]. A dedicated server keeps its config's `$server::TeamPlay` and
  `$server::AllowTeam...`: the engine reads them once, when the server starts, for every map of the cycle [E, retail
  1.000 and 1.004].

</details>

### First orders, and texts at triggers

`orders` sends your computer vehicles somewhere when the game begins. `triggers` shows a text to everybody when a
vehicle enters a trigger. **This has not been run in the game yet.**

```json
{"kind": "map_script", "author": "YourHandle", "game_type": "tdm", "mission_name": "TDM_My_Patrol",
 "orders": [{"who": "MissionGroup/AI/guards", "to": "MissionGroup/AI/path"}],
 "triggers": [{"class": "myGate", "say": "Somebody is at the gate."}]}
```

The things themselves stand in your `.mis`: you put the computer vehicles, the markers and the trigger there in the
mission editor. A *path* is the names from `MissionGroup` down to the object, with `/` between them.

| key of an order | value | default |
|---|---|---|
| `who` | the path of a computer vehicle, or of a group of them | required |
| `to` | the path of what they guard, or of a group of markers between which they patrol | required |

| key of a trigger | value | default |
|---|---|---|
| `class` | the Script Class of your trigger: letters, digits and `_`, 1 to 31 characters, not beginning with a digit or `ID` | required |
| `say` | the text, without `"` and `\`. Colour codes such as `<F2>` are allowed | required |

The Script Class is a field of the trigger that you fill in in the mission editor. The script then holds:

```
function onMissionStart()
{
   // where the computer vehicles go
   order(getObjectId("MissionGroup/AI/guards"), Guard, "MissionGroup/AI/path");
}

// a vehicle enters a trigger of the Script Class myGate: everybody reads this
function myGate::trigger::onEnter(%this, %object)
{
   say(0, 0, "Somebody is at the gate.");
}
```

#### Rules for orders and triggers

- **The text comes each time a vehicle enters**, a computer vehicle too.
- **One order for each `who`, one text for each `class`.** A second one is refused.
- **The classes of the game's own pads and flags are refused**, such as `ZenHeal` or `blueFlagTrigger`. Your function
  would take the place of the game's.
- **An order for a group goes to every vehicle in it**, also to those in a group inside it.
- **A squad of `ai_respawns` gets no line in `orders`** ([A squad](#a-squad)), and neither does a group that holds the
  squad. Its orders stand in its own key `orders`.

<details>
<summary>Evidence and details</summary>

An order for a group reaching those in a group inside it: [E, 1.004].

</details>

### Example: computer vehicles that come back

Without this, a computer vehicle that is destroyed is gone until the map starts again. With `ai_respawns` it comes
back. **Nothing of this has been run in the game yet.** You choose the way for each group of vehicles:

- **`"normal"`**: after a while it simply stands there again.
- **`"pod"`**: after a while it falls from the sky in a drop pod, like a meteor.
- **`"ship"`**: a dropship collects four of them, flies in and sets them down. **Shoot the ship down before it has
  unloaded, and the vehicles aboard never come back.** All but one: it jumps out if the ship is still high in the air.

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

1. In the mission editor, make the groups in your `.mis` and put the computer vehicles into them. The names are your
   own. How to write a path is under [First orders](#first-orders-and-texts-at-triggers).
2. Put a marker where the ship shall come down, on open ground with 100 m free all round, and write its path into
   `place`. In the example it has the name `landing` and stands in the group `AI`, beside `walkers` and `riders`, so
   its path is `MissionGroup/AI/landing`.
3. Build the script. Copy it **and `respawnLib.cs`** into the game's `multiplayer` folder, beside your `.mis`.
   If you check the script with `cs_lint.py`, give it `respawnLib.cs` too:
   `python3 -I tools/cs_lint.py TDM_My_Map.cs libraries/respawns/respawnLib.cs`. Else it does not know `rwn_add()`
   and the other functions of the library.
4. **On a dedicated server, set `TeamPlay` to `TRUE` and the two teams in the server config.** Without team play the
   library uses pods in place of the ships, and says so only on the console.
5. Play it and look at the console (the game's text window). The library tells there what went wrong: search for
   `respawnLib:`.

<details>
<summary>Details: what was tested, and what players need</summary>

- The library was read, checked and tried in a simulation of the script only. Its own head has a list of what is not
  known.
- Players need nothing new as long as your map uses the terrain of a stock map. Two community readmes say so; it was
  not run here.

</details>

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

The game calls `vehicle::onDestroyed()` at every death. The stock library has this function already, with the death
messages in it. A map that writes its own replaces it, so the script holds a copy of the whole stock function and one
line more:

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
| `place` | the path of a marker or of a group of markers; or the word `"redrop"`: the drop points of their own team | each comes back where it stood at the start |
| `orders` | the path of what they guard when they are back | each guards the place where it stood at the start |
| `squad` | `true`, or the name of a formation: the group is [one squad](#a-squad) | `false`: each has its own orders |

- **The vehicles stand in the group itself.** Those in a group inside it are not seen. Put one side only into a group.
- **At the start the vehicles have no order from this script.** Only those that come back get one. (A squad is
  different: [its leader has orders](#a-squad) from the start.) To give the first order too, use the key `orders` of
  the map as well: `"orders": [{"who": "MissionGroup/AI/walkers", "to": "MissionGroup/AI/path"}]`.
- **`"ship"` is refused for `dm`.** In a deathmatch every vehicle is everybody's enemy: the vehicles a ship has
  brought would shoot at it.

#### Where they come back, and what they do then

- **`place`**: with a group of markers, one is taken at random. A group of drop points will do as well. A ship needs a
  place: `build` warns without one.
- **`orders`**: with a group of markers, they patrol from one to the next.
- **`place` and `orders` must not be one of the vehicles that come back**, nor their group. What comes back is a copy
  without a name, so after the first death nothing has that path any more.
- **`build` refuses such a group** as `place` or `orders`. For a path inside the group it warns: only you know whether
  a marker stands there or a vehicle.

**`"redrop"` is the usual choice on a normal map.** They come back where players of their team drop in, on the spot or
by pod. **Your `.mis` must have drop points for that team:**

| Team | Its group of drop points |
|---|---|
| Yellow | `DropPointGroup1` |
| Blue | `DropPointGroup2` |
| Red | `DropPointGroup3` |
| Purple | `DropPointGroup4` |
| everybody, in a deathmatch | `DropPointGroup` |

If the team has none, the game takes any drop point of the map. The tool cannot see your `.mis`, so the head of the
script says this too. A ship cannot use `"redrop"`: `build` refuses it.

### A squad

A squad is a group in which one vehicle leads and has the orders, from the start of the game on. The others follow in
formation. When the leader is destroyed, the next one leads. Whoever comes back joins the squad again. **This has not
been run in the game yet.**

```json
{"kind": "map_script", "author": "YourHandle", "game_type": "tdm", "mission_name": "TDM_My_Squad",
 "ai_respawns": {"groups": [
   {"group": "MissionGroup/AI/red", "way": "normal", "place": "redrop", "orders": "MissionGroup/AI/path", "squad": true}]}}
```

The script has one line more for it:

```
   rwn_add("MissionGroup/AI/red", "normal", "redrop", "MissionGroup/AI/path");
   rwn_squad("MissionGroup/AI/red", "");
```

- **Nine vehicles at most**, seven with the formation `"Pickup"`. A larger group stays without a squad, and the
  console says so.
- **Give the squad no orders of your own.** A line in `orders` of the map is refused for it, for one of its vehicles
  and for a group round it.
- **Put no player's vehicle into the group.** The game would drive it for them.
- **In a deathmatch** the members are enemies and shoot at each other: `build` warns, also when `allow_deathmatch`
  lets a host start the map as one.

<details>
<summary>Details: other formations, and long patrols</summary>

- `true` is the library's own formation, `Delta`, a wedge. You can write another name of the game's `datFormation.cs`:
  `"SingleFile"`, `"Pickup"`.
- A name the game does not have is written with a warning. You must then make the formation yourself, with a line
  `newFormation()` in the script above the line `rwn_squad()`.
- On a long patrol where many are destroyed, the leader gets its order again whenever somebody joins, and starts anew
  at the nearest marker. If you do not want that, write `$rwn_squadGuard = false;` into the script, below the line
  `exec("respawnLib.cs");`. No key does it.
- That the game would drive a player's vehicle in the group: [E, 1.004].

</details>

### If you add lines of your own

Four things of `respawnLib.cs` matter to what you write yourself:

- **On a map with ships, do not hold computer vehicles in place** with `order(..., HoldPosition, true);`. **It can end
  the server.** A ship that leaves is deleted. If a held vehicle was aiming at it, the server can end at the vehicle's
  next order. This was read in the 1.004 program, not seen.
- **Do not delete the wrecks yourself.** Without its wreck a vehicle does not come back.
- **A vehicle can have an `onDestroyed()` of its own**, a function that begins with its name or its script class. Then
  the script's `vehicle::onDestroyed()` is not called for it, and it does not come back. Write
  `rwn_onDestroyed(%destroyed);` into that function.
- **Do not end the map with `isGroupDestroyed()`** of a group that comes back by ship. While all of them wait for the
  ship, the group counts as destroyed.

### The settings of `ai_respawns`

They stand beside `groups`, and all may be left out. A setting is written into the script only when it is not the
library's own value:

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

- **The game folder needs its folder `Temp`.** What comes back is a copy of the wreck, and the game writes a file
  there to make the copy.
- **A pod from 3000 m** falls for 7 or 8 seconds.

#### When a ship sets out

- as soon as `ship_load` vehicles of the group wait for it;
- or when none of the group is left alive;
- or `ship_longest` seconds after the death of the one that waits longest.

**So give a group with `"ship"` at least four vehicles.** `build` cannot count them in your `.mis`: it reminds you,
but not with `"ship_load": 1`. It takes 10 seconds at least until a ship sets out, also when it is full. So a
`ship_longest` from 1 to 9 works like 10.

**The ships are** 130 Terran Dropship, 111 Knight's Dropship, 132 Conveyor and 92 Cybrid Dropship. No other number is
taken: these four carry vehicles in Dynamix's campaign.

#### When a ship is shot down

**What is lost with a ship stays lost until the map is loaded again**, also when all players have left. If you want
the next player to find every vehicle, let the map end when the last one leaves. The generator does not write that.
`TDM_Respawns.cs`, the library's example map, shows how: its functions `player::onRemove()` and `rwnmap_empty()`.

With `ship_jumper`, one of those aboard can get out:

- **It jumps** when the ship is shot down on its way in and is more than 60 m above the ground. It starts beside the
  ship, lands and goes to its post. Everybody reads `One got out!`
- **It climbs out** when the ship lies on the ground and cannot fly any more. The ship blows up a few seconds later.
- **Nobody gets out** of a ship that is shot down lower, or over its landing place.
- **One who is alone aboard gets out too.** So a last vehicle is not lost with its ship.

<details>
<summary>Evidence and details</summary>

- A ship whose engines are shot out while it still flies tells the script nothing [E, 1.004]. If it falls and breaks
  up, nobody gets out.
- The jump is an idea of the library's: no known script has it.

</details>

### Capture the flag with computer vehicles

`CTFstdLib.cs`, the stock library of capture the flag, counts the vehicles of each team, and hides a team's flag when
none is left. It adds only the players' vehicles but takes off everybody's. So the death of a computer vehicle can
hide the flag of its team while players are still there. This was read in the script, not run.

A capture the flag script with `ai_respawns` therefore has one line more, the first in its `vehicle::onDestroyed()`.
**It is a proposal of the library's: no known script has it.** The script says so beside the line:

```
   if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);
```

<details>
<summary>Evidence and details</summary>

The count in `CTFstdLib.cs`: [S, read; not run].

</details>

### A fireball for the players: `player_pods`

`"player_pods": "meteor"` shows a falling fireball where a player drops in. The player's vehicle stands there at once,
as always, and nothing is left on the ground. It works in all three game types, with `ai_respawns` or without. **It
needs `respawnLib.cs` beside the script, and it has not been run in the game yet.**

If you check the script with `cs_lint.py`, give it `respawnLib.cs` too, such as
`python3 -I tools/cs_lint.py DM_My_Map.cs libraries/respawns/respawnLib.cs`. Else it does not know `rwn_playerPod()`
and the other functions of the library.

`"inside"`, the player's vehicle carried down in the pod, is refused. One author warns that it tends to crash the game.

<details>
<summary>Evidence and details</summary>

- The script has a copy of the stock library's `vehicle::onAdd()` with the call `rwn_playerPod(%this);` as its last
  line.
- `"inside"`: Com. Sentinal's scripting tutorial says that a player's vehicle in a pod "has a tendency to crash the
  game". Two maps by Velax do it at every drop-in, so it may work. It is refused here until it has been tried with
  this library.

</details>

## 6. Refusals and warnings

Look here when `build` says `REFUSED:` or `warning:` and the message is not enough. A refused spec writes nothing. All
refusals are listed at once, each as `key: message`: mend them, and build again.

The refusals of the other kinds are in their own sections.

### Refusals in every kind

| refusal | why |
|---|---|
| the spec is not an object; `kind` missing or not one of the eighteen | |
| a key the kind does not know (also inside `vehicles`, `pads`, `ctf`, ...) | a misspelt key would be silently ignored |
| a required key missing (`author`, `hostname`, `missions`, `game_type`, `mission_name`; `teams` with team play; all four `pads` values) | |
| a fixed choice in the wrong case or not in the list | the message gives the right spelling |
| text that is not printable ASCII, or has a line break where none is allowed | the game reads plain ANSI text (one byte for each letter) |
| `"` or `\` in text written inside `"..."` | a quote would end the string early |
| a number that is not whole, or outside its range | the ranges in sections 4 and 5; 999999 at most |
| `true`/`false` or text where a number belongs | |
| `true`/`false` expected and something else given (`1`, `"yes"`) | |

**A wrong character:** the message names the first one, its place and what stands before it. For example:
`Character 2, after "J", is a letter with two dots: write oe (U+00F6)`. Texts from a word processor often hold curly
quotation marks and long dashes.

<details>
<summary>Details: the order of the messages, and why 999999</summary>

- The refusals come in the order the checks run.
- A number of 7 digits or more turns into `1.23456e+06` once the script computes with it (1.004; retail 1.000 rounds
  the last digit, `1.23457e+06`).
- A message never repeats a number the spec gave. It names the place: `vehicles.on: item 2 ...`. It repeats text only
  after that has passed the plain-text test, so a port (the tool rewritten in another language) prints the same bytes.

</details>

### Refusals in a server config

| refusal | why |
|---|---|
| `hostname` empty, of spaces only, or 22 characters or more | stock: "Must be less then 22 characters" |
| a mission that is not a stock map, without `custom_maps_ok` | a map that does not exist leaves the server with no mission |
| a mission name with a folder (`/`) or ending in `.mis` or `.cs` | the stock `loadMission()` adds `".mis"` and `".cs"` itself |
| a mission name with one of `:` `*` `?` `<` `>` `\|` | no file can have such a name |
| a stage that is only `DM_`, `TDM_` or `CTF_` | the rest of the name is missing |
| a `log_file` with a folder, with another ending than `.txt` or `.log`, or longer than 31 characters | this tool's own limits |
| a `log_file` named `console.log` or `readme.txt` | these are files of the game's own |
| a `log_file` named by a word Windows keeps for a device (`con.txt`) | no file can have such a name |
| a stock team map in a server without team play | the config's `$server::TeamPlay` stands on a dedicated server |
| `start_stage` past the last mission | |
| `teams` without team play; fewer than two with it; a colour twice or unknown | |
| `team_damage` with `"exe": "1000"` | retail 1.000 has no `$server::TeamDamage` |
| an item id the stock data do not define, an id twice, `"default"` vehicles outside `setAllowedItems()` | |

### Refusals in a map script

| refusal | why |
|---|---|
| a map name that is empty or has characters other than letters, digits and `_` | |
| a map name that is only a prefix (`DM_`), or that of a stock map, a loaded script or a Windows device | [the name of the map](#the-name-of-the-map) |
| fewer teams than the game type needs; `ctf` outside capture the flag; `pads` in capture the flag | |
| an empty `music` list; an unknown sound | |
| a track name that is not plain text, is empty or spaces only, or holds `"` or `\` | |
| `mission_log` true without `music` | it would change nothing |
| `orders` or `triggers` that is no list or an empty one | |
| two orders for one `who`; two texts for one `class` | only the later one would count |
| an order for a squad of `ai_respawns`, for a vehicle in its group, or for a group that holds the squad | the library gives a squad its orders |
| a trigger's `class` that is one of the game's pads or flags | your function would take the place of the game's |
| only one of `hud_map_offset_x` and `hud_map_offset_y` | the stock maps set both |

### Refusals in `ai_respawns` and `player_pods`

| refusal | why |
|---|---|
| `ai_respawns` without `groups`, or with an empty list; a group without `group` or `way` | |
| a path that does not start with `MissionGroup`, has an empty name in it or holds `"` | no object has such a path |
| a group of vehicles named twice | a vehicle comes back in one way only |
| a `place` or `orders` that is itself one of the groups of vehicles | the vehicles are deleted when they come back, and the place with them |
| `"way": "ship"` in a `dm` | the vehicles it brings would shoot at the ship |
| `"place": "redrop"` with `"way": "ship"`, or the word in another case | a ship needs a landing place of its own |
| a `squad` that is neither `true` nor `false` nor a name; the name of a formation of the game in another case | one spelling for each name, the one in `datFormation.cs` |
| a ship that is not 92, 111, 130 or 132 | the library takes no other: it would use its standard ship |
| `"player_pods": "inside"` | [section 5](#a-fireball-for-the-players-player_pods) |

### Warnings for a server config

A warning does not stop the build. Read it and decide. A server config is warned about for:

- `max_players` above 16;
- a map that is not a stock map (with `custom_maps_ok`);
- a stock team map in the list, when `teams` names fewer than two of its fixed colours;
- a `CTF_` or `TDM_` map of your own without team play, and a `CTF_` one with other teams than blue and purple;
- a server that is not `private` (1.004);
- an `"on"` that changes nothing, and lists that allow nothing;
- on retail 1.000, `"items_form": "set_allowed_items"`, since its `loadMission()` never calls `setAllowedItems()`;
- on retail 1.000, `"all": false` or `"all": "default"` for vehicles.

### Warnings for a map script

- a name that does not start with the game type;
- a team named in both `teams` and `disable_teams`.

With `ai_respawns`, also:

- a ship with no `place`;
- a `place` or `orders` inside a group of the vehicles;
- the size of a group that comes by ship;
- ships in a map that `allow_deathmatch` also offers as a deathmatch: the library uses pods there;
- a squad in a deathmatch, or in a map that `allow_deathmatch` also offers as one;
- a formation that the game does not have, or that has fewer than nine places;
- a setting that changes nothing because no group uses it.

### Warnings in every kind with music or sounds

- **A track name** that the stock 1.004 `cdAudioTracks.cs` does not register ([Music](#music), section 5).
- **A planet whose function plays nothing,** in `planet_sound` or `sounds`. The warning also says what to use instead,
  and which stock mission does so. It leaves this out when the script has a sound of the weather already.

## 7. Every form it writes, with its source

This section is for people who check the tool, and for scripters who want to know where a line comes from. A beginner can
skip it.

A *form* is one line, or a few lines that belong together, as the tool writes them. The tables name the script each form
was taken from. They cover `server_config` and `map_script`. Each other kind has its own table in its section (13 to 27,
and 30).

Three things to know before you rely on a form:

- **The lines of `respawnLib.cs` have not been run in the game yet.** They come from a library given with this tool, not
  from a script that has been played.
- **`$Server::HostPublicGame = false;` is in no known stock or community script.**
- **One line for `ctf` is a proposal:** the `adjTeamCount()` line under
  [Lines for computer vehicles that come back](#lines-for-computer-vehicles-that-come-back). No known script has it.

### A server config: names and settings

| form | source |
|---|---|
| the four head lines | this tool's own comment lines |
| `$server::Hostname = "..."; $server::Password = "...";` | stock `Server_DM_ALL.cs`, `Server_TDM_ALL.cs` |
| each `$server::...Limit`, `TeamPlay`, `DropInProgress`, `AllowMixedTech` and `FactoryVehOnly` line, with `TRUE`/`FALSE` | the same two stock files |
| the short comments over them | the comments of stock `Server_DM_ALL.cs`, shortened |
| `$server::AllowTeamRed/Yellow/Blue/Purple = TRUE/FALSE;` | stock `Server_TDM_ALL.cs`, `Server_CTF.cs` (that order) |
| `$server::TeamDamage = TRUE/FALSE;` | the 1.003 and 1.004 patch readmes; community `Server_OV.cs` |
| `$serverHeartBeat = false;` | stock `console.cs` (its mission editor branch) |
| `$Server::HostPublicGame = false;` | no known script; see below |
| `$missionLogFile = "...";` | stock `autoexec.cs`, commented out; `RocksServerAdmin.cs` (Rock) |
| `$MissionCycling::StageN = "...";` and `$server::Mission = $MissionCycling::StageN;` | every stock `Server_*.cs` |

**`$serverHeartBeat` and `$Server::HostPublicGame`** decide whether a server reports to the public server lists (a
report is a *heartbeat*). With neither of the two lines, a stock 1.004 server stands still for about 30 seconds, about 2
minutes after its start and again at about 4. Section 4 says what to do about it.

<details>
<summary>Details: heartbeats, the log line, the file Server_OV.cs</summary>

- `$Server::HostPublicGame`: the 1.004 executable sends heartbeats to the master servers only while
  `$Server::HostPublicGame` and `$ServerHeartBeat` are both true [E, 1.004].
- The stop with neither line set is in a host name lookup [R, 1.004].
- `$missionLogFile`: the line in stock `autoexec.cs` is `// $missionLogFile = "log.txt";`. `RocksServerAdmin.cs` sets it
  from a server's scripts.
- `Server_OV.cs` is the server file of Overrun 3.5, by Orogogus, Pincushion and Dolf Kooz. It writes the server's
  name whole, as this tool does (the stock files put a place name in front: see the end of this section). It also writes
  `$server::TeamDamage = true;`.

</details>

### A server config: what players may use

| form | source |
|---|---|
| `allowVehicle(all, TRUE);` and the same for components and weapons | retail 1.000's stock `Server_DM_ALL.cs` (at its top level) |
| `allowWeapon(all, FALSE);` then `allowWeapon(101, TRUE); //Laser` | stock `Server_TDM.cs` |
| `allowVehicle(29, FALSE); //Prometheus` | stock `Server_CTF.cs`; the names in the comments are those of the 12 stock configs |
| `function setAllowedItems()` with its three lines and two comment lines | stock 1.004 `Server_DM_ALL.cs`; 40 community configs of one form |
| per-id lines inside `setAllowedItems()` | community `Server_ODM_ALL.cs`; the NASHERC configs of the M.I.B. Map Pack |

<details>
<summary>Details: the whole setAllowedItems(), and more files that have it</summary>

- The whole form is `function setAllowedItems() { exec("defaultVehicles.cs"); allowComponent(all, TRUE); allowWeapon(all, TRUE); }`.
- Stock 1.004 `Server_CTF_ALL.cs` and `Server_TDM_ALL.cs` have it like `Server_DM_ALL.cs`.
- Among the 40 community configs are the SSP server templates' `server_ctf_all.cs`, and `Server_OV.cs` of Overrun 3.5.
- `Server_ODM_ALL.cs` is in `odm.zip`. After the reset it has `allowComponent(875, FALSE); //Field Stabilizer`.

</details>

### A map script: its name, teams and flag values

| form | source |
|---|---|
| `$missionName = "...";` and the two `exec()` lines | Dynamix's `DM_Template.cs`, `CTF_Template.cs`; the stock maps |
| `function setDefaultMissionOptions()` with `true`/`false` lines: `TeamPlay`, `AllowDeathmatch`, `AllowTeamPlay`, `AllowTeam...` | the same |
| team deathmatch: `TeamPlay = true;` with `AllowDeathmatch = false;` (the default) | every stock team map; community `TDM_Balance_of_Power.cs` |
| team deathmatch: `TeamPlay = true;` with `AllowDeathmatch = true;` (`allow_deathmatch`) | `DM_Template.cs` with `TeamPlay` changed to `true`, as its comment says |
| deathmatch: `AllowTeamPlay = false;` (`allow_team_play`) | community `Night_Time.cs` ("DeathMatch only for this map") |
| the six CTF values before the `exec()` lines | `CTF_Template.cs`; `$maxFlagCount = 8;` from the six stock `CTF_` maps |
| `$server::disableTeam... = true/false;` | `CTF_Template.cs`; stock CTF maps; for `dm` and `tdm` stock `DM_City_on_the_Edge.cs` |

<details>
<summary>Details: authors, and the team maps meant</summary>

- `DM_Template.cs` and `CTF_Template.cs` are by Youth in Asia, the stock maps by Chupie Doll and Youth in Asia.
- Stock team maps with `AllowDeathmatch = false;`: `CTF_Winter_Wasteland.cs`, `WAR_Martian_Standoff.cs`,
  `Starsiege_Football.cs`.
- `TDM_Balance_of_Power.cs` gives its reason: "reds would be dropped on 1 base".
- `$server::disableTeam...` in a stock CTF map: `CTF_Winter_Wasteland.cs`.

</details>

### A map script: music, sounds and pads

A *pad* is a place on the map that repairs a vehicle or gives it ammunition.

| form | source |
|---|---|
| `function onMissionLoad() { cdAudioCycle("...", ...); }` | the templates; every stock map |
| `// left over from missionStdLib.cs` `logStandardMissionStart();` | stock `CTF_Balance_of_Power.cs` keeps the call; the comment is as in stock `DMstdLib.cs` |
| `function onMissionStart() { initGlobalVars(); ... }` | `CTF_Template.cs`; `CTF_Winter_Wasteland.cs` ("a necessary call to CTFstdlib.cs") |
| `$healRate = 100; $ammoRate = 3; $padWaitTime = 45; $zenWaitTime = 90;` in `onMissionStart()` | stock `DM_Cold_Titan_Night.cs`, `DM_Heavens_Peak.cs`, `DM_Impact.cs`, `DM_Lunacy.cs` |
| `windSounds();` then `iceSounds();` | stock `CTF_Winter_Wasteland.cs`; the functions are stock `missionStdLib.cs`'s |
| `ZenHeal/ZenAmmo/ZenAll::trigger::onEnter` and `onContact` with `Zen::onEnter(...)` and `Zen::work(...)` | copied from stock `DM_Cold_Titan_Night.cs`; the three other maps above have the same |

### Lines for computer vehicles that come back

The library in this table is `respawnLib.cs`. **None of its lines has been run in the game yet.**

| form | source |
|---|---|
| `exec("respawnLib.cs");`, the `$rwn_...` settings, `rwn_add(...);`, `rwn_onDestroyed(%destroyed);`, `rwn_playerPod(%this);` | the head of `respawnLib.cs`; its example map `TDM_Respawns.cs` |
| `rwn_add(group, way, "redrop", orders);`, `rwn_squad(group, formation);` | the head of `respawnLib.cs`; its example map `TDM_Squads.cs` |
| `if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);` (`ctf`) | **a proposal** of `respawnLib.cs`'s head: no known script has it |

### The overhead map, first orders and texts

| form | source |
|---|---|
| `// move the map` `$server::HudMapViewOffsetX = ...;` `...Y = ...;` after the `exec()` lines | stock `DM_Moonstrike.cs`, `CTF_Titanic_Assault.cs` |
| `order(getObjectId("..."), Guard, "...");` last in `onMissionStart()` | stock `WAR_Martian_Standoff.cs`, in two lines; campaign `HA1.cs`, in one |
| `function X::trigger::onEnter(%this, %object) { say(0, 0, "..."); }` | the function: stock `DM_Lunacy.cs`; `Say(0, 0, "...");`, to everybody: stock `DM_Impact.cs` |

<details>
<summary>Details: the comment, the order in two lines, who reads the text</summary>

- The comment `// move the map` stands in `DM_Twin_Siege.cs` and `DM_Heavens_Peak.cs`.
- `WAR_Martian_Standoff.cs` has `$yellowHerc1 = getObjectId("MissionGroup/yellowHercs/h1");` and
  `order( $yellowHerc1, guard, $yellowHerc1Path );`, with a path as text. One line is also the form in Rax's
  `DM_Knights_Fortress.cs`.
- In `DM_Lunacy.cs` (its trigger `EasterEgg`) only the player who enters reads the text. The tool's form sends it to
  everybody, as `DM_Impact.cs` does.

</details>

### The end of the mission, and whole functions

| form | source |
|---|---|
| `function onMissionEnd() { logStandardMissionEnd(); ... rwn_stop(); }` | the first line: stock `missionStdLib.cs`; the second: `respawnLib.cs` |
| `function vehicle::onAdd(...)` and `function vehicle::onDestroyed(...)`, with our line last | the whole function of stock `DMstdLib.cs`, or for `ctf` `CTFstdLib.cs`, copied from the file |
| the comment lines saying where to save the file and what the mission needs | the notes in `DM_Template.cs` and `CTF_Template.cs`, and this tool's |

In the two copied functions, tabs are written as spaces.

### Stock forms that are not written

The stock configs open with `exec(serverLocation);` and name the server `strcat($Location, ": DM All")`. The tool does not
write these two. The file they need is not in every install, so the tool writes the server's name whole.

<details>
<summary>Details: which installs have serverLocation.cs</summary>

- `serverLocation.cs` is a one-line Dynamix file. It sets `$location` to a short place name (`"US"`), and it asks the
  host to change it.
- The 1.004 patch adds it as `scripts\serverLocation.cs`. The retail 1.000 install has none.
- It is also on some discs: the French release, and the Players Council and beta discs of 1998-99.

</details>

## 8. The facts file

This section is for programmers: people who build a page or a tool on these facts, or who check the generator. A beginner
can skip it.

`facts.json` is one JSON file. `build()`, the part of the program that writes a script, takes its choices from it:
vehicle numbers, map names, music tracks and so on. A copy is shipped with the test vectors (section 9), and you need no
other to use the tool.

To write the file again from its sources, use the command below. It runs only where the stock scripts and the tool
tables are at hand; the release does not hold them.

```
python3 -I tools/cs_gen.py facts OUT.json
```

It is written with sorted keys, one-space indent and ASCII only, so the same tables give the same bytes. It holds the
keys in the four tables below. *sha256* in them means a checksum: a number that changes when one byte of a file changes.

### Ids, stock maps and sounds

| key | what | made from |
|---|---|---|
| `data` | the vehicle, weapon and component ids the data files define | `dat_lint.py --dump-facts` over the data files of the stock 1.004 `scripts.vol` |
| `names` | each id's name, as the stock configs' comments give it | the 12 stock `Server_*.cs` |
| `stock_maps` | the 24 stock multiplayer maps: teams, bases, and what `mode_on_stock_map` needs | the retail 1.000 `multiplayer\*.mis` and their `.cs`; the objects by `mis_tree.py` |
| `cd_tracks` | the track names, in track order | the stock 1.004 `cdAudioTracks.cs`: the lines that run, not the commented-out list |
| `planet_sounds`, `weather_sounds` | the sound functions with no arguments | `missionStdLib.cs` of the stock 1.004 `scripts.vol` |
| `silent_planets` | what is suggested for each planet without a sound: `[the sound's name, the text]` | `cs_lint.py`'s own table, for its note `planet-sounds` |

- **In `planet_sounds`,** a planet is `true`, or `false` when its function plays no sound. (All were `true` before
  version 1.5.) `silent_planets` has an entry for each planet that is `false`.
- **In `weather_sounds`,** each function stands with the planet its comment names.

<details>
<summary>Details: what stock_maps holds for each map</summary>

For every kind:

- `team_play`: its script sets `$server::TeamPlay` true;
- `allow_teams`: the `$server::AllowTeam...` values its script writes. It is `{}` for a map that writes none, as
  `DM_Impact.cs`;
- `base_navs`: which of the four base groups hold a nav marker (a point players can navigate to). They are looked for as
  Rock's `RocksHorsemen.cs` does.

For `mode_on_stock_map` also:

- `pads`: each repair or ammo pad, with its `name`, script `class`, `path`, place (`x`, `y`) in whole metres, height (`z`)
  and `reached`.
  - `z` is a text, such as `"554.5"`, and goes into the script as it stands. It is the height of the pad's own
    building, or of the trigger where no building stands there.
  - `reached` is false when another object has the same path, or a name on the path is missing. Then no script can name
    the pad.
- `spoils`: the paths of its turrets and nav markers;
- `drop_teams`: the teams that have drop points of their own; `middle`: the middle of those drop points;
- `overrun`: the place of the purple nav marker (`nav`) and the script classes of the purple generators (`targets`), or
  `null`;
- `turrets`: whether the map has a turret with a team; `vehicles`: whether it has computer vehicles;
- `music`, `planet_sound` and `weather_sounds`, as its own script has them;
- `own_handlers`: what its own script has functions for, beside the stock pads.
  - A stock pad is in the list when the map's own function for it does something else.
  - `every vehicle`, `every player`, `every turret` and `every structure` stand for a function without a name or class
    in front.
- `own_without_effect`: those of them that change nothing, so no warning names them. That is `every turret` of
  `DM_The_Guardian` and `DM_Requiem_for_Gen_Lanz`. The function makes the turrets neutral in a deathmatch, and in the
  `.mis` they have no team anyway.

</details>

### Commands, the checker's rules and the sources

| key | what | made from |
|---|---|---|
| `commands` | the 763 engine commands of 1.004 | `cs_command_reference.csv` |
| `cs_lint` | what the checker knows: names, values, libraries, keywords and rules | `cs_lint.py`'s own tables |
| `sources` | the sha256 of each stock script and table used here | |

The kinds do not use `commands` and `cs_lint`. They are there so that the checker and a page built on the facts read the
same truth.

<details>
<summary>Details: what commands, cs_lint and sources hold</summary>

- **`commands`**: for each command its name, argument counts, side, whether retail 1.000 has it, and its usage text. The
  eight that only retail 1.000 has are in `cs_lint.only_1000`.
- **`cs_lint`**:
  - order keywords and values, speeds, callback names per object kind, vehicle ids per class, team tags, key-bind words;
  - the libraries a map must `exec` itself, and the language's keywords;
  - every rule with its severity and text;
  - the commands only retail 1.000 has (`only_1000`: lower case name to `[as written, the 1.003 name or null]`).
- **`sources`**: the 1.004 data files are represented by the sha256 of `dat_lint.py --dump-facts`'s output over them, not
  file by file. `cs_lint.py` is represented by the sha256 of its tables as `cs_lint` holds them, not of the whole file.
- The regular expressions among them (`cs_lint.bind_device_regex`, `cs_lint.bind_object_regex`) are in Python's syntax,
  as the checker has them. `(?i)` at the start means "ignore case", which JavaScript writes as the `i` flag.

</details>

### Libraries, pads and game modes

| key | what | made from |
|---|---|---|
| `libraries` | each community library a kind needs, by the file name the maps `exec` | the library files of the scripts corpus, each found by its sha256 |
| `own_libraries` | each library given with this tool: `respawnLib.cs`, `horsemenNavs.cs` | the library files |
| `stock_pads` | the stock library's functions for the 15 kinds of pad and their generators | `multiplayerStdLib.cs` of stock 1.004 |
| `overrun_range` | how far from its nav marker Overrun lets a player go, in metres | `OVStdLib.cs` 3.5 |
| `horsemen_server` | Rock's server file: `file`, `sha256`, and `maps`, the maps of its list in order | `Rocks4HServer.cs` |
| `formations` | the formations of the game: name to the number of places | `datFormation.cs` of stock 1.004 |
| `library_triggers` | the script classes, lower case, whose triggers a stock library has a function for: pads and flags | `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` of stock 1.004 |
| `stock_callbacks` | the lines of `vehicle::onAdd()` and `vehicle::onDestroyed()` that a map script copies | `DMstdLib.cs` and `CTFstdLib.cs` of stock 1.004 |

The *corpus* is the collection of scripts that this tool was built from. The file never holds the text of
`respawnLib.cs` or `horsemenNavs.cs`.

<details>
<summary>Details: the parts of libraries, own_libraries, stock_pads and stock_callbacks</summary>

- **`libraries`**, for each library:
  - `sha256` of the copy the kind was built against, and `seen`, an archive or pack it was found in;
  - `version`, `authors` and `date`, as the file's own text gives them. They are `null` where the text names none: the
    script's head leaves that part out and says so;
  - `functions`: `[name, number of parameters]` of every function it defines, found by `cs_lint.py --list-functions`.
    `check` gives them to `cs_lint.py`.
- **`own_libraries`**, for each library:
  - `sha256`, `folder` (where it is in the release), and `functions` as in `libraries`;
  - `settings`, each setting with its default;
  - for `respawnLib.cs` also `ships` (the numbers it takes), `ship_load_max`, and `squad_most` (how many vehicles a squad
    can have);
  - for `horsemenNavs.cs` also `places` (its own list of maps) and `nearest` (the shortest way between two bases in it,
    in whole metres).
- **`stock_pads`**: script class to event to its lines, without comments and indent.
- **`stock_callbacks`**: a tab is written as spaces, up to the next multiple of three. Blanks at a line's end are left
  out.

</details>

### Campaigns, grounds and flyers

| key | what | made from |
|---|---|---|
| `stock_scripts` | every script name a campaign's mission could be mixed up with, lower case, without `.cs` | the 1.004 `scripts.vol`, main folder, `multiplayer`, `scripts` and the two campaign folders |
| `community_missions` | the missions of Post-Prometheus, Haunts and Traces: name to a list of campaigns | the campaigns' folders in the scripts corpus |
| `squad_pilots` | the ids of the pilots a squad can have, for each of the two stock pilot files | `DatPilot_hu.cs` and `DatPilot_cy.cs` of the stock 1.004 `scripts.vol` |
| `inventory_planets` | the planets whose stores each of the two stock inventory files puts something into | `hu_planet_init.cs` and `cy_planet_init.cs` of the stock 1.004 `scripts.vol` |
| `grounds` | the 24 multiplayer maps and 35 campaign missions whose ground a project can use: `folder` and `planet` | the `.mis` files of retail 1.000: the volume `<Planet>.Sim.vol` each names |
| `flyers` | the numbers of the vehicles that fly | `datVehicle.cs` of stock 1.004 |
| `terms` | "Free to use and share; not to be sold." | |

What the campaign keys are for:

- `stock_scripts` and `community_missions`: the kinds that name a mission file;
- `squad_pilots`: the pilots a mission gives as a reward;
- `inventory_planets`: the warning of `campaign_folder`.

### When the facts change

When a source table changes, `facts.json` changes. Then `check` fails until the vectors are written again and the
difference is reviewed.

`facts_format`, the number of the file's form, is 2 since version 1.2.

<details>
<summary>Details: what versions 1.2 and 1.4 added</summary>

- Version 1.2 added `libraries`.
- Version 1.4 only adds keys: `own_libraries`, `stock_pads`, `overrun_range`, `horsemen_server`, `stock_callbacks`, and
  more for each map in `stock_maps`.

</details>

## 9. The test vectors and the check

This section is for people who change the generator, port it to another language, or want to check that their copy is
right. A beginner can skip it.

A *test vector* is a *spec* (the JSON file you write) kept together with the exact result it must give: a script, or a
refusal. When a change alters one byte of a result, the check shows it.

To check the vectors that are shipped with the tool:

```
python3 -I tools/cs_gen.py check tools/cs_gen_vectors
```

`check` takes some minutes, and ends with `OK` when all is right.

### The files of a vector

`cs_gen.py vectors DIR` writes the vectors again. Like `facts`, it runs only where the source tables are at hand
(section 8). It writes these files for every vector:

| file | what it holds | when |
|---|---|---|
| `NAME.json` | the spec | always |
| `NAME.cs` | the script it gives | the spec builds |
| `NAME.refused.txt` | the refusal, one message per line, in order | the spec is refused |
| `NAME.warnings.txt` | the warnings | the spec gives any |
| `NAME.files.txt` | the paths of its files, one per line, in order | `campaign_folder`, in the place of `NAME.cs` |
| `NAME/campaign/<Folder>/campaign.cs` and so on | each of those files | the same |

It writes these once for the whole folder:

- `facts.json` (section 8) and `keys.json` (section 29);
- `README.md`, which says what the folder holds;
- `vectors.csv`: `file, sha256, note` for every other file. The sha256 is a checksum of the file.

The refusals are in UTF-8, with LF line ends.

### How many vectors there are

There are 361 vectors, 149 that build and 212
refused. (Version 1.6 had 352.) A name begins with the letters of its kind, then a number: `<prefix>NN_...` for a spec
that builds, `<prefix>rNN_...` for a refused one.

| name | kind | built and refused |
|---|---|---|
| `s01`-`s10`, refused `r..` | `server_config` | 10 and 20 |
| `m01`-`m28`, refused `r..` | `map_script` | 28 and 27 |
| `ov` | Overrun | 7 and 6 |
| `sw` | Swarm | 6 and 10 |
| `oc` | Overrun Convoy | 4 and 6 |
| `mi` | Mercenaries, Inc. | 4 and 8 |
| `pb` | Paintball | 6 and 13 |
| `ch` | Capture and Hold | 4 and 5 |
| `na` | NASHERC | 5 and 13 |
| `hu` | Hunter | 4 and 7 |
| `cp` | campaign definition | 6 and 6 |
| `cn` | campaign news | 8 and 15 |
| `ct` | campaign timeline | 6 and 13 |
| `cm` | campaign mission | 13 and 15 |
| `cf` | campaign folder | 10 and 13 |
| `fh` | Four Horsemen | 6 and 4 |
| `mo` | a mode on a map of the game | 14 and 15 |
| `ci` | cinematic | 8 and 13 |

`server_config` and `map_script` share the names `r01`-`r50` for their refusals. Three of those are for no kind, or for a
spec that is not an object.

### Project files among the vectors

Beside the vectors there are 42 project files, 13 that build and 29 refused (`pj01`, `pjr01` and so on; section 31). For
these:

- `NAME.json` is the project, not a spec;
- `NAME.files.txt` lists its files with `ss-built.txt`;
- `NAME.notes.txt` holds the notes;
- `NAME.at_hand.json`, where it is there, is the third argument of `check_project()`.

### What the vectors cover

- **Every key** is used by a vector that builds, so every form the tool writes is compared byte for byte.
- **Every refusal and every warning** the code can give is given by at least one vector.
- **A script that needs a library** is checked with that library's functions known.

<details>
<summary>Details: how the cover is tested, and the odd cases</summary>

- `test_cs_gen.py` checks both the keys and the messages. It finds each `c.err(...)` and `c.warn(...)` of the core and
  fails when no vector reaches one.
- A library's functions come from `libraries` and `own_libraries` in `facts.json`. They are given to `cs_lint.py` as
  `--lib`.
- The vectors also cover both line ends, both item forms, and whole numbers written `100.0` and `90.0` (`9e1` in the
  spec).
- They hold ids that JavaScript reads or prints differently (`1e21`, numbers past 2^53).
- They hold a refused `team_play` (`r23`: neither true nor false, see section 10).

</details>

### What `check` does

`cs_gen.py check DIR` takes these steps:

1. It builds every vector again from its spec and `DIR/facts.json`, and compares the bytes.
2. It checks each file's sha256 against `vectors.csv`, `facts.json` included.
3. It makes `facts.json` again and compares, where the stock scripts and tool tables it is made from are at hand.
   Elsewhere it says that `facts.json` was checked by its sha256 only.
4. It makes `keys.json` again and compares.
5. It runs the checker `cs_lint.py --json` on every script for both builds of the game (`--exe 1000` and `--exe 1004`),
   with and without `--strict`.

**It passes when** every byte matches and `cs_lint.py` finds no syntax error and no finding. With `--strict` one finding
is allowed, `mission-log`, and only on some maps.

**Without `cs_lint.py`** beside `cs_gen.py` it fails, unless you give it `--lint FILE` or `--no-lint`.

<details>
<summary>Details: the maps on which mission-log is allowed</summary>

The finding is allowed on:

- an Overrun map;
- a map of `mode_on_stock_map`;
- a map with `music` and without `"mission_log": true`. Such a map leaves out the library's mission-log call, as the
  templates do.

</details>

### The tests

`test_cs_gen.py` runs the check, and tests:

- every refusal and warning;
- the head of the scripts and the line ends;
- that the output does not depend on the order of the keys;
- the example specs of this manual, and what the manual quotes of their output.

It needs only `cs_gen.py` and the vectors folder. It skips some tests and says so:

- without `cs_lint.py`, the tests that run the checker;
- without the source tables, writing the vectors again, and the tests that read the stock scripts and the libraries.

## 10. Porting `build()` to JavaScript, and the gate

This section is for programmers who want the generator in a web page. A beginner can skip it.

To *port* a program is to write it again in another language. A port to plain JavaScript lets a web page make scripts in
the visitor's own browser. The Python program is the measure: the port must give the same bytes. The *gate* at the end
of this section is the test that shows it.

**What to port:** part 1 of `cs_gen.py`, from `KINDS` to `build()`, the sections of the game-mode kinds included. It is
written so that you can port it line for line.

**What the page does:** it loads `facts.json` as it is and calls `build(spec, facts)`. For the messages it calls
`check(spec, facts)`.

<details>
<summary>Details: what the code to port is made of</summary>

It uses plain objects, arrays, strings and numbers, and explicit loops. It has no regular expressions, no locale, and no
number formatting beyond whole numbers.

</details>

What a port must get right stands under the headings below.

### The kinds and their tables

- **Three tables hold the kinds:** `KIND_KEYS`, `KIND_CHECK` and `KIND_BUILD`, plain objects holding the functions.
  `check()` and `build()` find a kind's keys, check and build there.
- **Each game-mode kind adds itself** in its own section, with `KINDS.append(...)` (JavaScript: `push`) and three table
  entries. So the order of `KINDS`, which a refusal names, is the order of the sections.
- **`KIND_LIBRARIES`** serves the check only.
- **The libraries given with the tool:** `own_libraries(spec)` gives the names of those the script needs, from the table
  `KIND_OWN_LIBRARIES`. A page that builds such a script offers the library for download beside it.
- **A library's head:** `library_head()` reads `facts.libraries[name]`. Its `version`, `authors` and `date` may be `null`
  (`=== null`), and the line leaves each such part out.

### Two kinds with rules of their own

**`mode_on_stock_map`** (section 27) writes no second copy of the other kinds' lines:

- It makes a spec of `cnh_map` or `overrun_map` and calls `cnh_script()`, `overrun_script()` and `mode_options()`.
- One value goes in that no spec key gives: a base's `zen`, 0.
- The height of a pad, `z` in the facts, is a text. Write it as it is, and make no number of it.

**`cinematic`** (section 30) is the one kind whose numbers may have a decimal point:

- `cin_units()` turns each number into whole units at once: `Math.floor(v * scale + 0.5)`. The units are hundredths of a
  second, thousandths of a metre, and millionths for a speed.
- All sums are made with those units, and `cin_text()` writes them with a loop. So no decimal number is ever added or
  printed.
- `a // b` is `Math.floor(a / b)`; neither is below 0.
- Only `cin_leg()` and `cin_reach()` compute with fractions, with `+ - * /` and `Math.sqrt()`. The results are the same
  in both languages if the operations keep their order.

### Types

| JSON value | test in JavaScript |
|---|---|
| object | `v !== null && typeof v === 'object' && !Array.isArray(v)` |
| array | `Array.isArray(v)` |
| `true`/`false` | `typeof v === 'boolean'` |
| whole number | `typeof v === 'number' && Number.isInteger(v)` |
| text | `typeof v === 'string'` |

Test for `true`/`false` before numbers: Python's `bool` is also an `int`.

**`null` is not `false`.** A refused value comes back as `None` in Python and `null` in JavaScript. Later checks compare
it only with `is True`, `is False` and `is None`. Write `=== true`, `=== false` and `=== null`, never `!v` or `if (v)`.

<details>
<summary>Details: two vectors that catch a wrong null</summary>

- `cmr09`: an objective's refused `primary` counts as primary, so no second message is given.
- `r23`: with `"team_play": "yes"` team play is neither on nor off. `teams` is checked as given, and a stock team map in
  the list is not refused. The only refusal is `team_play: must be true or false`.

</details>

### Numbers, JSON and keys

- **Numbers** of all kinds but `cinematic` are written with `String(v)`. The ranges keep them whole and small enough.
- **A refusal never repeats a number** the spec gave, so no number formatting can differ.
- **JSON:** the page parses a spec with `JSON.parse`, which refuses `NaN` and `Infinity`. So does `cs_gen.py build`.
- **The byte order mark** of a file is lost when the browser's UTF-8 decoder reads the file as text. `build` drops it too.
- **`key in spec`** is `Object.prototype.hasOwnProperty.call(spec, key)`.
- **The unknown-key check** walks `Object.keys(spec).sort()`, the same order as Python's for ASCII keys.

<details>
<summary>Details: how large the numbers get, and the vector for it</summary>

- The largest number is 99,999,999, for the dates of the campaign kinds. Every other number stays below 1,000,000.
- `r24` holds `1e21`, which JavaScript prints `1e+21`, and `9007199254740993`, which JavaScript reads as
  `9007199254740992`.

</details>

### Text, messages and line ends

- **`s.find(x)`** is `s.indexOf(x)`, and **`s[a:b]`** is `s.slice(a, b)`. The tool gives neither a negative number.
- **Text** is checked as printable ASCII (char codes 32-126) before its length is taken, so `length` counts the same in
  both. The texts of the campaign kinds, and `code` of a cinematic, may also hold line breaks (char code 10).
- **`lower_ascii()`** lowers A-Z only.
- **Long texts** (`campaign_field()`, sections 22 to 24) are cut first and escaped afterwards, piece by piece. Cut the
  spec's text, not the escaped one: a piece is 90 characters of the spec's text.
- **Joining:** lines are joined with `"\n"` or `"\r\n"`, and one more line end is added at the end.
- **Errors:** `build()` throws with the messages. `check()` returns `{errors, warnings}` in the order the Python form
  gives them.

**The wrong character:** a plain-text refusal ends with the first character that is not allowed. `bad_char()` finds it:

- `ord(s[i])` is `s.codePointAt(i)`. A character such as U+1F600 takes two places of a JavaScript string, and Python
  counts it as one.
- All before the first wrong character is ASCII, so its place is the same in both (`r43`).
- Line breaks count as one place each.
- `hex4()` writes the code with a loop.

### Several files: `build_files(spec, facts)`

`build()` gives one text. `campaign_folder` makes several files, so it has `build_files()` in the place of `build()`:

- It returns a list of `[path, text]`, in order. Each path is relative to the game's folder, with `/`:
  `campaign/<Folder>/campaign.cs`.
- It cuts the spec into the specs of the four other campaign kinds and calls `build()` for each. It adds what it works
  out itself: the next mission, and the paths of the two `.ddb` files.
- The last file, `readme.txt`, is text of its own.
- It writes nothing. To save the files, or to pack them into a `.zip`, is the page's work.
- `build()` refuses this kind, and `build_files()` refuses every other. In `KIND_BUILD` this kind's entry is `None`
  (`null`).
- The kind's check runs the check of each part with a `Checker` of its own. `folder_take()` then puts the place in front
  of each message, and `folder_without()` leaves one message out.

### The gate

The port passes when all of this is true for every row of `vectors.csv`:

1. **Each spec that builds gives the right bytes.** Give `NAME.json` and `facts.json` to the port's `build()`. The
   SHA-256 of the result equals the row of `NAME.cs`. When the vector has a `NAME.files.txt`, `build_files()` gives those
   paths in that order, and each text equals the row of `NAME/<path>`.
2. **Each refused spec is refused with the right messages.** A refused vector has a `NAME.refused.txt`. The port's
   `check()` errors, joined with `"\n"` and one more `"\n"`, equal that file byte for byte. The warnings equal
   `NAME.warnings.txt` in the same way.
3. **`facts.json` is the file the port loaded:** its SHA-256 equals its row.

For the SHA-256 use `crypto.subtle.digest('SHA-256', ...)` on the ASCII bytes.

**Not every `.json` file is a spec:**

- Leave `facts.json`, `keys.json` and each `NAME.at_hand.json` out of steps 1 and 2.
- A vector whose name begins with `pj` is a project file. A page that reads projects takes it the same way, with
  `check_project()` and `project_files()` in the place of `check()` and `build()` (section 31). A page that does not
  leaves it out.

Run the vectors in a headless browser (one without a window) the way the page will run them. Compare every row, and
report the count that pass; all 361 specs must.

### Running the gate from the release

The gate needs the released files only:

- **for the port,** the vectors folder `tools/cs_gen_vectors/`: the specs, outputs, refusals, warnings, `facts.json`,
  `vectors.csv`, and the folder's `README.md`, which the gate checks by its sha256 only;
- **for the Python side,** `cs_gen.py`, `test_cs_gen.py` and `cs_lint.py` in the `tools/` folder above it.

Run these two. Each takes some minutes, and neither needs the stock scripts:

```
python3 -I tools/cs_gen.py check tools/cs_gen_vectors
python3 -I tools/test_cs_gen.py
```

- `check` says `facts.json checked by its sha256 in vectors.csv (the tables it is made from are not here)` and ends with
  `OK`.
- The tests end with `OK (skipped=22)`. Skipped are the rewrite of the vectors, and tests that read the stock scripts,
  the libraries or the description of the project file's format.

**When `cs_gen.py` changes,** do this:

1. Write the vectors again (`vectors`), on a machine that has the tables.
2. Check them (`check`).
3. Run the gate on the port again, with the new vectors.

The Python checker `cs_lint.py` is not ported. It stays the offline check of what the port makes.

## 11. Not offered, and why

This section is for programmers and for scripters who miss something in the tool. A beginner can skip it: nothing here
is needed to use the tool.

### Server configs

- **The location file** (`exec(serverLocation);`): see the end of section 7.
- **An empty last stage** (`$MissionCycling::Stage6 = "";`, a stage being one map in the server's list): what the
  game does with an empty stage has not been run. Stock 1.004's configs leave it out.
- **The other allow keywords** (`all_hercs`, `all_tanks`, `all_human`, `all_cybrid`, `all_common`, `all_alien`,
  `all_ammo`, `all_energy`, `all_locking`): a handful of community maps use them, no stock or community config.
- **`$server::AllowDeathmatch`, `$server::AllowTeamPlay` and `$server::disableTeam...` in a server config:** a dedicated
  server never reads them there. The tool writes them in map scripts only.
- **Packet settings** (`$pref::PacketRate`, `$pref::PacketSize`): not written. If you type them by hand, put them in the
  server config: it is run last.
- **Server variables no stock config sets:** `$TelnetPort` and `$TelnetPassword`, the game's own, for reaching the
  console over telnet; `$server::NoneDedicatedPlayerLimit`, seen in community configs.

<details>
<summary>Details: where these lines are found, and the order of the files</summary>

- An empty last stage ends the list in Dynamix's beta server files and some community configs.
- A dedicated server never reads `$server::AllowDeathmatch`, `$server::AllowTeamPlay` and `$server::disableTeam...` from
  a config [E, retail 1.000 and 1.004]. The lines in the community's `Server_ODM_ALL.cs` (`odm.zip`) and
  `Server_HercRace.cs` (`hercrace.zip`) do nothing there.
- The stock `console.cs` sets `$pref::PacketRate = 10`, then runs `defaultPrefs.cs`, then the server file last
  [S, 1.004].

</details>

### Other game types

The tool offers a game type when its maps share fixed lines and differ in values. The ones below have no kind of their
own. Except where the table says otherwise, they were read for version 1.2 in the corpus, the collection of community and
Dynamix scripts behind this tool.

| game type | why there is no kind for it |
|---|---|
| WAR, Football | each has its own library and needs more than options (not surveyed for 1.2) |
| C&D (Command & Destroy), of the community | no library: all 28 scripts hold the whole mode themselves |
| King of the Hill, on a map of your own | no form shared by two maps |
| Find and Retrieve | two maps, one of which is custom code |
| Multi-Team Campaign | each map holds 40 or more functions of mission logic |
| the M.I.B. modes ION, EXP, SPYDER, EF, RPM and their CTF forms | no library: each map holds the whole mode itself |
| Swarm of Dynamix's beta | another design, with code in the map |

- **King of the Hill:** RedPhoenix's mode can be put on a map that came with the game: section 27.
- **Maps of an offered mode that add code of their own** (a teleport, an elevator, a welcome text, a vote): the kind
  writes the shared form only. Each kind's section names these maps.

<details>
<summary>Details: libraries, authors and sizes of these game types</summary>

- **C&D:** the 28 scripts load only `multiplayerStdLib.cs` and `DMstdLib.cs` ([`mods/COMMAND_AND_DESTROY.md`](mods/COMMAND_AND_DESTROY.md)).
- **King of the Hill:** two separate libraries share the file name `KOTHstdLib.cs` ([`mods/KING_OF_THE_HILL.md`](mods/KING_OF_THE_HILL.md)).
  - Dynamix's is known in an older and a newer version: the Players Council disc of December 1998, and the beta disc of
    January 1999.
  - RedPhoenix's 1.6 (the community's `KOTH_02`) is a script of its own.
  - Each has one map at most, and Dynamix's own `KOTH_Death_Valley` maps hold the game in the map itself.
- **Find and Retrieve:** the library is `FnRStdLib.cs`, by Orogogus. The map with custom code is `Lumberjack.cs`.
- **Multi-Team Campaign:** the library is `multiCampaignStdlib.cs`, by Dungat. It calls functions every map must write
  (`setIndividualSettings`, `initVehicles`, `vehicleOnAddSpecial`, ...).
- **The M.I.B. modes:** by Gen. Raven and Com. Sentinal [M.I.B.]. Each map is a stock DM or CTF map with the mode written
  into it, 330 to 1,167 lines.
- **Dynamix's beta Swarm:** `SWARMstdlib.cs` of the January 1999 beta disc.

</details>

### Campaigns

- **A finished campaign mission:** every mission read is its own code, so there is no shared form to write. What the
  missions do share is the kind `campaign_mission` (section 24): the briefing, the objectives and a few functions.
- **The files around a campaign:** the `.mis` files, the two `.ddb` files, a pilot file and an inventory file are not
  written, and neither is a campaign that branches. Sections 21 to 25 each have a list with the reasons.

<details>
<summary>Details: which missions were read, and what differs in them</summary>

All 35 stock missions and every community campaign's mission read are their own code: the mission's `onSPClientInit()`,
its triggers, and the code that decides the win or the loss. That is 317 to 1,385 lines, with paths into its own `.mis`.

</details>

### Groups that the script makes itself

`map_script` has no key for this. **A group that you name in a key must be in the `.mis`.**

A script can make a group with `newObject(name, SimGroup)`, but nothing that this kind writes would put anything into it.
And each key that names a group needs what stands in it:

- `ai_respawns` needs the vehicles: `respawnLib.cs` looks at them once, at the start;
- `place` and `orders` need the markers.

If you add code that makes a group, `cs_lint.py` sees that since version 1.9 and does not report its path.

## 12. Proposals (not built)

This section is for programmers who want to extend the tool. A beginner can skip it. Each entry is a proposal, in no
version of the tool, and each would need its own sources before it is built.

1. **A map script that makes its AI.** Vehicles that stand in the `.mis` and come back are there already: `ai_respawns`,
   section 5. This one would make vehicles by script, with a `Pilot` block and orders. It is script logic, and every AI
   script needs a game run.
2. **A scoreboard column** of the map's own. It needs a copy of a library function, `initScoreBoard()` from the game
   type's library, with one more pair. It also needs a function of the map's own, the one the pair names.
3. **Key maps and quick chat**, built from the stock key maps' words (`bindAction`, `bindCommand`). The checker's key-bind
   tables are in the facts.
4. **A round trip for server configs:** read the community's configs into specs and write them back. Compare after
   whitespace and comments, and report how many pass.
5. **An "improved build" target** that may use the script extender's names, with its own command table.

(The sixth of this list, the `.mis` and its script from one file, is in version 1.6: section 31.)

<details>
<summary>Details: the calls a map script that makes its AI would write</summary>

- A `Pilot` block with an id of 28 or more.
- Vehicles made in `onMissionStart()` with `newObject`, `setTeam` and `setPilotId`, placed above the ground and moved
  into `MissionGroup`, with orders.
- The community order of these calls is known, from 907 Hercs of the community's scripts.

</details>

<!-- ==== kind overrun_map: start ==== -->
## 13. `overrun_map`: an Overrun map script

**What it is.** In Overrun a few human players, all on the purple team, hold a base against waves of AI attackers. This
kind writes the script of a map made for that mode (`<Map>.cs` beside `<Map>.mis`). The mode itself: [`mods/OVERRUN.md`](mods/OVERRUN.md).

**How it works.** The library `OVStdLib.cs` runs the whole game. The map script only names the map, loads the library
and sets four kinds of value.

To play the mode on a map that came with the game, see section 27.

### What you need

1. **The library, `OVStdLib.cs` version 3.5,** by Orogogus, [OF] Pincushion and SDS Dolf Kooz. It is **not included**.
   It comes with the Overrun map packs, such as `overrun35.zip`. Put it in the server's `multiplayer` folder.
2. **A map file (`.mis`) with the objects the library asks for:** the table below.
3. **For a dedicated server, the library's own server config, `Server_OV.cs`:** team play on, only Purple allowed.

| object in the `.mis` | what it is |
|---|---|
| `MissionGroup/purpleBase/NavPurple` | a nav point: a named point on the map |
| at least three targets, one of them named `radar` | objects with the script class `target` |
| `MissionGroup/StarterPad` | the start pad: a pad on the ground, of the sort called a Zen pad |
| `MissionGroup/Triggers/Starter` | the trigger on the start pad |
| `MissionGroup/DirPosts/nSpawn` (and `s`, `e`, `w`) | optional: the direction posts, with which players turn a direction off or on |

The head of the script quotes the library's own list of these objects.

<details>
<summary>Evidence and details: the library's versions, and what it does for the map</summary>

- The maps' own head says "It requires multiplayer/OVStdLib.cs".
- Packs that hold it: `overrun_map.zip`, `overrun35.zip`, `OVStdLib35.zip` and others. It is dated Mar 17, 2000.
- The script's head names the version, the authors and the sha256 of the copy it was made for. A sha256 is a number
  worked out from a file's content: the same number means the same file. Here it is
  `bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4`.
- 3.5 is the version every Overrun map ships with. 3.2, 3.3 and 3.4 ship alone and take the same map lines. A later
  3.51 ships with no map.
- The library does everything else: the teams, the rules text, the scoreboard and every callback. It writes the
  `$server::` team lines at its top level, so the map writes no `setDefaultMissionOptions()`.
- The list in the head is the library's lines 10-30, word for word, under `// OVStdLib.cs says:`.

</details>

### Example

Attackers come from the north-east and the south-west only, as on `OV_Becks_Last_Stand.cs`:

```json
{"kind": "overrun_map", "author": "me", "mission_name": "OV_Hideout", "weather_sound": "wind",
 "music": ["Purge", "NewTech", "YouGot"], "drop_zones": [0, 3, 0, 0, 0, 3, 0, 0]}
```

The script holds the four head lines, the library lines and the quoted requirements, then:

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

Build it as section 1 shows. Save it in the `multiplayer` folder beside its `.mis`, **under the same name as the
`.mis`**. The game finds a map's script by that name, not by `mission_name`.

`cs_lint.py` reports `OVMissionStart` and `OVMissionLoad` as unknown calls: they are defined in `OVStdLib.cs`, which is
not included. Do not rename them, even where the checker asks "did you mean `onMissionStart`?". With the library at
hand, check both together: `python3 -I tools/cs_lint.py OV_Hideout.cs OVStdLib.cs`.

### The spec keys

`exe` and `line_end` are the common keys (section 3). The script is the same for both builds.

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | text, not empty, not spaces only | required | `$missionName`, the map's title on the rules screen. Plain text (printable ASCII), no `"` or `\` |
| `attacker_tech` | 1, 2 or 3 | 1 | `$OVattackerTech`, the attackers' side: 1 = Cybrid, 2 = Human, 3 = mixed |
| `drop_zones` | a list of eight whole numbers, 0-99999 | eight 1s | `$OVdz[0]` to `$OVdz[7]`: how often attackers drop from N, NE, E, SE, S, SW, W, NW |
| `music` | list of track names, one or more | not written | `cdAudioCycle(...)` first in `onMissionLoad()`. The names of section 5, in any case |
| `planet_sound` | as `map_script` | not written | `venusSounds();` etc. first in `onMissionStart()` (section 5) |
| `weather_sound` | as `map_script` | not written | `windSounds();` (section 5). With a planet sound it comes first |

**`attacker_tech`.** The server has the last word: `$OVforceAttackerTech` in `Server_OV.cs` overrides the map's value.
There 0 means "map defaults".

**`drop_zones`.** 0 means no drops from that direction. The other numbers are relative: 3 comes three times as often as
1. Give all eight.

**If your map has direction posts,** the players can change these numbers. A player who scans a post before the game
starts turns that direction off, or on again. Your weights then no longer hold.

<details>
<summary>Details: <code>mission_name</code> and <code>attacker_tech</code></summary>

- `$missionName` is written **before** `exec("OVStdLib.cs")`. The library runs `setRules()` while it loads, and that
  reads the name (`OVStdLib.cs` lines 267 and 277). `setRules()` shows it on the rules screen, and the library's log
  writes it.
- The Overrun maps write their file name there (`"OV_Venus"`); `OV_Final_Battle.cs` carries another map's.
- The maps' comment on the attackers: "1 = Cybrid, 2 = Human, 3 = mixed". 15 of the 19 maps write 1, four write 2, none
  3. The library and the comment allow 3.
- Any other value makes `OVMissionLoad()` print "invalid tech" and count no attacker type, so it is refused.

</details>

<details>
<summary>Details: <code>drop_zones</code> and the direction posts</summary>

- The maps' comment: "Set an entry to 0 to disable drops from that direction. Non-zero integer values indicate relative
  frequency".
- 16 of the 19 maps write eight 1s. `OV_EaglesNest.cs` has 0,0,1,3,6,3,1,0, `OV_TitanDusk.cs` 2,2,2,2,1,0,1,2 and
  `OV_Becks_Last_Stand.cs` 0,3,0,0,0,3,0,0.
- Always all eight, because the library never resets them: an entry that a map leaves out keeps the last map's value.
- A scan of a post sets that direction's entry to 0, or back to 1. The diagonals beside it become 0 or 1 by their other
  neighbour (`eSpawn::structure::onScan` and the other three). The library deletes the posts when the countdown ends.
- The library adds the eight up. 99999 keeps the sum below 1,000,000 (see section 6).

</details>

<details>
<summary>Details: music and sounds</summary>

- Every Overrun map of the usual shape names three tracks. The names and their check are those of `map_script`
  (section 5): the 12 that the stock 1.004 `cdAudioTracks.cs` registers, written as given (`"NewTech"`, `"YouGot"`).
- Planet sounds in the maps: titan 5 maps, pluto 3, venus 3, ice 2, and temperate, mercury, desert and mars one each.
- `OV_Rebel_Hideaway.cs` writes `windSounds();` alone. Weather before planet is the order of stock
  `CTF_Winter_Wasteland.cs`.

</details>

### Refusals

- `mission_name` missing, empty or spaces only, not plain text, or holding `"` or `\`;
- `attacker_tech` other than 1, 2 or 3;
- `drop_zones` not a list of eight, or an entry that is not a whole number from 0 to 99999;
- an empty `music` list, or a track name that is not plain text;
- an unknown sound, or one in the wrong case;
- a key of another kind (`game_type`, `teams`, ...).

### Warnings

- **All eight `drop_zones` are 0.** The library then turns every direction back on.
- **A track that the stock `cdAudioTracks.cs` does not register,** such as `"SS2"`. The name is written all the same.
  What `cdAudioCycle()` does with it on a server that does not register it is not known. A server with another
  `cdAudioTracks.cs` that registers the track plays it.

<details>
<summary>Evidence and details</summary>

- All eight 0: the library's `OVdzSum()` prints "No drop zones? Reactivating all drop zones."
- The tracks are checked as `map_script` checks them, one rule for every kind. `OV_Anvil.cs` names `"SS2"`, which stock
  1.004's file has only in its commented-out list (`// registerCdAudioTrack(10, "SS2");`).
- The `cdAudioTracks.cs` in the `scripts.vol` of the community release `nightfall_v1.1` registers 18 tracks. `"SS2"` is
  among them (`registerCdAudioTrack(15, "SS2");`), with `"Impact"`, `"Teaser"`, `"March"` and `"SS5"`.
- The test spec with such a name is vector `ov07_ss2`. No script and no run shows what an unregistered name does.

</details>

### Not offered

- **Code of the map's own,** such as a teleport trigger, an elevator or placed guards. Five known maps have some, and
  each is custom to its map.
- **The library's other values,** such as `$OVmaxAttackers`, `$OVsecToStart`, `$OVmaxRange` and `$OVdropRadius`. No map
  sets them.
- **`mission_log`.** No Overrun map keeps `logStandardMissionStart();`.
- **Other versions of the library** in the head. 3.5 is the one the maps ship with.
- **The mission (`.mis`).** It is not made here. The head quotes what the library needs in it.

<details>
<summary>Details: the five maps with code of their own, and the library's other values</summary>

- `OV_Cauldron.cs` has a teleport trigger, `OV_DullWR.cs` an elevator trigger.
- `OV_Permafrost.cs` has beams stopped by a `target::structure::onAttacked`.
- `OV_City_on_the_Edge.cs` has four placed guards with `Pilot` blocks and orders.
- One copy of `OV_Venus.cs` replaces the library's `player::onAdd` with greetings of its own. Players who join are then
  not entered in the library's player list (`$OVplayers`, with `OVstate` and `OVscore`), and the library's
  `vehicle::onAdd()` destroys their vehicle after 3 s.
- Most of the library's other values are set by the library at every load, so a map could change them only after the
  `exec`. `$OVchickenRange` is worked out from `$OVmaxRange` and `$OVdropRadius` at that moment.
- `$OVmaxAttackers` and `$OVforceAttackerTech` belong to the server config (`Server_OV.cs`).

</details>

<details>
<summary>Evidence and details: the maps the shape comes from, and every form with its source</summary>

**The shape.** 19 Overrun map scripts are known, with 17 names. 14 have one shape, line for line, and the generator
writes it:

- by Orogogus and [OF] Pincushion: `OV_Venus.cs`, `OV_01011101.cs`, `OV_Anvil.cs`, `OV_EaglesNest.cs`,
  `OV_FortApache.cs`, `OV_Oasis.cs`, `OV_TitanDusk.cs`;
- by {RR}_Gen. Spawne32 and [OF] Pincushion: `OV_SnowValley.cs`;
- by Killin is fun: `OV_Becks_Last_Stand.cs`, `OV_Circular_Logic.cs`, `OV_Escape_From_Titan.cs`, `OV_Final_Battle.cs`,
  `OV_Rebel_Hideaway.cs`.

The maps indent with a tab; the generator writes three spaces.

| form | source |
|---|---|
| `// Needs OVStdLib.cs 3.5 (...)` and the sha256 | this tool's lines, from the library's own head (`$OVversion = "3.5";`, `// Authors:`, `// Last updated:`) |
| `// This is an Overrun mission.  It requires multiplayer/OVStdLib.cs.` | the head of `OV_Venus.cs` and the other maps of Orogogus and [OF] Pincushion |
| `// Save it in the multiplayer folder beside its .mis, under the same name.` | this tool's line, like `map_script`'s "Save it as ... beside ..." |
| `// OVStdLib.cs says:` and the 21 lines under it | `OVStdLib.cs` 3.5, lines 10-30, word for word |
| the dashed line | `OV_Venus.cs` |
| `$missionName = "...";` before `exec("multiplayerStdLib.cs");` `exec("OVStdLib.cs");` | every Overrun map |
| `function onMissionStart() { <sound>Sounds(); OVMissionStart(); }` | `OV_Venus.cs` (`venusSounds();`); `OV_Rebel_Hideaway.cs` (`windSounds();`); weather before planet: stock `CTF_Winter_Wasteland.cs` |
| `function onMissionLoad() { cdAudioCycle(...); ... OVMissionLoad(); }` | `OV_Venus.cs`; without music, `OV_DullWR.cs` |
| `// AI Attackers: ...` and `$OVattackerTech = N;` | `OV_Venus.cs` and the 18 other maps |
| the five drop-zone comment lines and `$OVdz[0]=1; $OVdz[1]=1; ...` in two rows of four | `OV_Venus.cs` and the 18 other maps |

</details>
<!-- ==== kind overrun_map: end ==== -->

<!-- ==== kind swarm_map: start ==== -->
## 14. `swarm_map`: Swarm

**What it is.** Swarm is a game of tag for Hercs: every player hunts the one who is "IT" (shown purple), and IT scores
more for its own kills. The first to `$winScore` points wins. This kind writes the script of a map made for the mode.
The mode itself, and what its `.mis` must hold: [`mods/SWARM.md`](mods/SWARM.md).

**How it works.** A community library runs the whole game. The map script only sets values and has no function of its
own.

### What you need

1. **One of the two Swarm libraries,** on the server, beside the map's own files. It is **not included**. Both come in
   `swarm scripts and maps.zip`.
2. **A `.mis` for the mode,** with a `MissionGroup\CenterPoint`, the centre of the game. [`mods/SWARM.md`](mods/SWARM.md) lists the rest.
3. **For a dedicated server, team play and the teams in its config:** `$server::TeamPlay` true, with Blue and Purple.
   The library asks for both, but a dedicated server does not run that part of it.

| `library` | what it adds |
|---|---|
| `swarmStdLib.cs` (the default) | the game itself |
| `movingSwarmStdLib.cs` | the same game with a centre that moves along X at every drop, and a `healammo` trigger |

**Read "What the map inherits from the library and cannot change" below before you host the mode.** Both libraries write
test messages into every player's chat, and the moving one places its centre wrongly.

<details>
<summary>Details: what is in each library, and the sha256</summary>

The script's head names the library and the sha256 of the copy the kind was built against. A sha256 is a number worked
out from a file's content: the same number means the same file.

- **`swarmStdLib.cs`**, `7a3b2990e1661eeae65ee428a66188858f62e8ba64035f27e97c7494a456bc8b`. It holds IT, the kill values
  by player count, the scoreboard, a random drop near the centre, the boundary that destroys an IT who runs, and heal
  and reload triggers. Six maps use it: `SWARM arena.cs`, `SWARM Frozen Spires.cs`, `SWARM Kick the Can.cs`,
  `SWARM Mai Lay Dan.cs`, `SWARM Red Cauldron.cs` and `SWARM Titan Monument.cs`.
- **`movingSwarmStdLib.cs`**, `becee525776e68b8bd23287c8f8a95e455bad42db20c6e2a19d44662d60747a0`. It is the same file with
  a moving centre (`movingSphere()`; its Y becomes 0), `$dropRadius` 400, and a `healammo` trigger (repair and reload in
  one) beside the heal and reload ones. One map uses it, `SWARM Titan Run.cs`, and that has `healammo` alone.

**Why a dedicated server needs the teams in its config.** `setDefaultMissionOptions()` of the library sets TeamPlay true
with Blue and Purple, and only the Create Game screen calls it [E, retail 1.000 and 1.004]. Dynamix's Swarm server config
`server_SWARM.cs` sets `$server::TeamPlay = true;`.

</details>

<details>
<summary>Details: who made the maps and the libraries</summary>

- The seven maps are by NTDF-Vyper[Squad Leader] (`AUTHORS: NTDF-Vyper[Squad Leader]` in their heads). They have one
  shape, 23-27 lines, values only, and the kind writes that shape.
- Neither library names an author, a version or a date. Each opens with the banner
  `//==== SWARM standard library ======`, and the script's head says that the file names none.
- The libraries' code is Dynamix's. The Swarm maps on Dynamix's 1998 Players Council and ATR 2 discs hold the same
  functions inside the map (`SWARM_Mai_Lay_Dan.cs`, which opens `// tagStdlib.cs`), `setKillValues()` line for line.
- The community file is that code in a library of its own, changed: `$winScore` 150, the random drop, the boundary
  check.
- Dynamix's maps have a `boundryCheck()` too, at a fixed 2000 metres. It takes a runaway's snuffs, sacks and the IT
  part. The community's adds the two settable distances and the warnings, and destroys the vehicle.

</details>

### If you add lines of your own

**Do not define a callback in the map.** The library defines every one a Swarm map has, and a map's own would take its
place. A map's `onMissionStart()`, for example, would replace the one that sets the kill values, resets the players'
scores and starts the boundary check.

**Keep each line on its side of the `exec`:**

| line | where | why |
|---|---|---|
| `$missionName` | before the library's `exec` | the library makes the rules text from it while it loads |
| `$winScore` and the other game values | after the `exec`, outside any function | the library sets each while it loads, and would overwrite yours |
| `$server::HudMapViewOffsetX/Y` | outside any function | the game reads both right after it has run the map script |

<details>
<summary>Evidence and details: where each line goes, and the missing <code>remotefunctions.cs</code></summary>

From the library's code:

- The library calls `setRules()` at its top level when it is exec'd ("this has to be called after the definition of
  setRules"), and `setRules()` builds the rules text from `$missionName`. Five of the seven maps write the name before
  the `exec`. Two write it after, where the rules show the previous map's name or none.
- All seven maps write their game values after the `exec`, at the top level: `$winScore`, `$dropRadius`,
  `$warningDistance`, `$warningBuffer`, `$movingSphereSpeed`. All are read later, while the mission runs.
- The stock `loadMission()` sets both map offsets to 0 before it execs the map, and passes them to
  `setHudMapViewOffset()` after it. A later change does nothing there.
- The callbacks and functions the library defines: `setDefaultMissionOptions()`, `onMissionStart()`, `player::onAdd`,
  `vehicle::onAdd`, `vehicle::onDestroyed`, `initScoreBoard()` and the trigger handlers.

**`exec("remotefunctions.cs")` is not written.** All seven maps exec it before the library, but no copy of
`remotefunctions.cs` is known: it is not in the zip, and what it held is unknown. The game does not depend on it.
Neither library calls a function it does not define itself, except `missionLog()` of the stock `missionStdLib.cs` and
the engine's commands, and the maps call none. Left out, nothing is exec'd that a server does not have.

</details>

### The spec

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `SWARM_` (any case) with at least one character after it | required | `$missionName`, and the file name of the `.cs` and `.mis`. A stock map's name is refused |
| `library` | `"swarmStdLib.cs"` or `"movingSwarmStdLib.cs"` | `"swarmStdLib.cs"` | the library exec'd |
| `win_score` | 1-999999 | 150 | `$winScore`: the points that win |
| `drop_radius` | 1-999999 | 300 (`movingSwarmStdLib.cs`: 400) | `$dropRadius`: players drop at a random point within this many metres of the centre |
| `warning_distance` | 1-999999 | 750 | `$warningDistance`: this many metres from the centre or more, IT hears a warning |
| `warning_buffer` | 0-999999 | 250 | `$warningBuffer`: at `warning_distance` + this, IT is destroyed and loses its snuffs and sacks |
| `moving_sphere_speed` | 0-999999 | 100 | only with `movingSwarmStdLib.cs`: `$movingSphereSpeed`, the most metres the centre moves along X at a drop |
| `hud_map_offset_x`, `hud_map_offset_y` | -999999 to 999999, both or neither | 0 and 0, with a warning | `$server::HudMapViewOffsetX/Y`, the middle of the overhead map. Whole numbers: round decimals |

A *snuff* is a kill by IT; a *sack* is destroying IT.

#### Notes on the keys

- **`drop_radius`: a small one may leave nowhere to drop.** The library throws away a point that lies near an object of
  the map and draws again. The smallest radius that works is not known; no map uses less than 300.
- **`warning_distance`: IT has until the sixth check.** The library checks every 10 seconds. At the sixth check in the
  warning zone IT is destroyed.
- **The boundary must lie outside the drop zone.** `warning_distance` + `warning_buffer` must be more than
  `drop_radius`, or the spec is refused.
- **`movingSwarmStdLib.cs`: put the `.mis`'s `CenterPoint` at Y = 0.** The library sets the centre's Y to 0 at the first
  drop, whatever `moving_sphere_speed` is. With a speed of 0 the centre does not move along X.
- **Which values are written.** With `swarmStdLib.cs`: `$winScore`, `$dropRadius`, `$warningDistance` and
  `$warningBuffer`. With `movingSwarmStdLib.cs`: `$winScore` and `$movingSphereSpeed`, and the other three only when the
  spec gives them.

<details>
<summary>Evidence and details: what the maps use, and how the drop point is drawn</summary>

- **The name.** `SWARM_` is the prefix of Dynamix's Swarm maps (`SWARM_Mai_Lay_Dan`). The community maps are named with
  spaces (`SWARM Kick the Can`), which this tool does not take.
- **`win_score`.** `playerWonGame()` compares the score `>= $winScore`. 150 is the library's value and every map's.
- **`drop_radius`.** The maps use 300 (four) and 400 (two). A point that fails a test is drawn again every 0.05 seconds.
  One test is `CheckForObjects()`: any mission object with an id from 8195 to 8249 within 120 metres of the point
  (`getDistance(%i, $marker)/3 <= 40`). The point is drawn 100 metres above the terrain, and whether `getDistance()`
  counts height is not recorded.
- **`warning_distance`.** The maps use 750, 550 (four) and 600, always at least `drop_radius` + 150.
- **`warning_buffer`.** The maps use 150, 200 (two) and 250 (three).
- **`moving_sphere_speed`.** `SWARM Titan Run.cs` has 100.
- **The map offsets.** They are the X and Y of the map's centre. Stock maps write whole numbers (`DM_Mercury_Rising.cs`:
  500 and 4000). The Swarm maps write decimals (`161.497`), which are refused here.
- **The defaults** of `win_score`, `drop_radius`, `warning_distance`, `warning_buffer` and `moving_sphere_speed` are the
  libraries' own top-level values (`swarmStdLib.cs` lines 17 and 32-34, `movingSwarmStdLib.cs` the same lines and 49).
  The tool holds them as written in those copies. Its tests compare them with the files where these are at hand.
- **The values written** are those the maps write: six maps with `swarmStdLib.cs`, `SWARM Titan Run.cs` with the other.

</details>

### Example

A wider drop zone, with the warning closer in:

```json
{"kind": "swarm_map", "author": "Me", "mission_name": "SWARM_Kick_Can", "drop_radius": 400,
 "warning_distance": 550, "warning_buffer": 250, "hud_map_offset_x": -1203, "hud_map_offset_y": 5493}
```

Build it as section 1 shows, and save the script beside its `.mis`, under the same name: here `SWARM_Kick_Can.cs` beside
`SWARM_Kick_Can.mis`. After the four head lines the script holds:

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

#### Refusals

| refusal | why |
|---|---|
| `mission_name` missing, not letters, digits and `_`, a stock map's name, not starting `SWARM_`, or nothing after it | the name is the file name; the prefix names the game type |
| `library` not one of the two | in the wrong case, the message gives the spelling |
| `win_score` below 1 | the game would end at the first kill |
| `drop_radius` below 1 | no point is ever within it: the library would draw again for ever |
| `warning_distance` + `warning_buffer` not past `drop_radius` | IT could drop where it is destroyed |
| `warning_distance` below 1 | IT would be warned, then destroyed, wherever it stands |
| `warning_buffer` below 0; any number not whole, above 999999, or a `true`/`false` or text | |
| `moving_sphere_speed` with `swarmStdLib.cs` | that library has no `$movingSphereSpeed` |
| one of `hud_map_offset_x`, `hud_map_offset_y` without the other | the maps set both |

When you give no `drop_radius`, the library's own value counts.

#### Warnings

- **Neither map offset is given.** 0 and 0 are written. The library's own comment: "Don't forget to move the overhead
  map".
- **`drop_radius` is below the library's own value.** There may be no point to find: see "Notes on the keys".
- **`warning_distance` is not past `drop_radius`,** though the boundary is. IT can drop where the library warns it every
  10 seconds and destroys it after five warnings.
- **The library is `movingSwarmStdLib.cs`.** You always get this warning with it: `MissionGroup\CenterPoint` must stand at
  Y = 0 in the `.mis`.
- **`warning_distance` or `warning_buffer` is given with `movingSwarmStdLib.cs`.** Players are told 800 metres all the
  same: see "What the map inherits" below.

<details>
<summary>Evidence and details: the library's functions behind these</summary>

- `checkCenter()` drops players up to `drop_radius` from the centre. `boundryCheck()` destroys IT from
  `warning_distance` + `warning_buffer` and takes its snuffs and sacks. It also gives the warnings.
- `CheckForObjects()` draws again near any mission object, every 0.05 seconds.
- `movingSwarmStdLib.cs` sets the Y of the centre to 0 at the first drop, and then moves it along X only.

</details>

### Every form it writes, with its source

This list is for scripters who want to check where a line comes from.

<details>
<summary>Evidence and details: the forms and their sources</summary>

| form | source |
|---|---|
| the three lines naming the library and its sha256 | this tool's; the banner quoted from the library's line 2 |
| `// Swarm map script. Save it as ...` and the TeamPlay note | this tool's comments; the note rests on `swarmStdLib.cs`'s `setDefaultMissionOptions()`: see the first fold of "What you need" |
| `// swarmStdLib.cs says:` and the two lines after it | quoted from `swarmStdLib.cs` (and `movingSwarmStdLib.cs`), over its commented-out `$server::HudMapViewOffsetX/Y` lines |
| `$missionName = "...";` before `exec("swarmStdLib.cs");` | `SWARM Kick the Can.cs` (and four more maps) |
| `exec("movingSwarmStdLib.cs");` | `SWARM Titan Run.cs` |
| the `Default variable settings` and `MOVE THE MAP` comment blocks | all seven maps, copied there from the library's own block heads |
| `$winScore = 150; $dropRadius = 400; $warningDistance = 550; $warningBuffer = 250;` | the six `swarmStdLib.cs` maps (`SWARM Kick the Can.cs`); the maps align them with tabs, the tool with one space |
| `$winScore = 150; $movingSphereSpeed = 100;` | `SWARM Titan Run.cs` |
| `$server::HudMapViewOffsetX = ...; $server::HudMapViewOffsetY = ...;` | all seven maps; whole numbers as the stock maps (`DM_Mercury_Rising.cs`) |
| the two `// before the exec` / `// after the exec` lines | this tool's comments |

</details>

### Not offered, and why

- **`exec("remotefunctions.cs");`** No copy of that file is known, and the game does not need it.
- **Functions of the map's own,** such as an `onMissionStart()` or trigger handlers. No community Swarm map has one.
- **`$sackValue`, `$snuffValue`, `$chokeValue`.** The library's `setKillValues()` sets them by the number of players at
  every join, leave and mission start. A map's value is overwritten.
- **Other object names** than the library's. No map changes them.
- **Music and planet sounds.** No Swarm map or library has them.
- **Map names with spaces and decimal map offsets,** as the community maps write them.
- **Dynamix's own forms of Swarm.** They are built in another way.

<details>
<summary>Details: the object names, and Dynamix's two Swarms</summary>

- The object names are `$CenterPoint`, `$NewDropPoint`, `$marker`, and the moving library's `$beam`, `$fx1`-`$fx4` and
  `$healammo`. The boundary check reads `"MissionGroup/CenterPoint"` written out, not the variable.
- **Dynamix's January 1999 beta Swarm** (`SWARMstdlib.cs`, sha256 `8c322291...`, and its map
  `SWARM_A_Flaming_Tradition.cs`) is another design. Its values (`$snuffPoints`, `$chokePoints`, `$sackPoints`,
  `$itDistance`, `$gameEnd`) are set before the `exec`. Its map defines trigger handlers with fixed coordinates. Its
  rules text uses `IDMULT_SWARM_` tags that only the beta's string files define.
- **Dynamix's own Swarm map** (`SWARM_Mai_Lay_Dan.cs` of the Players Council and ATR 2 discs) holds the whole game
  inside the map, about 600 lines of functions. It is not a map on a library.

</details>

### What the map inherits from the library and cannot change

These were read in the code, not run. More on each: [`mods/SWARM.md`](mods/SWARM.md), "Known problems".

In both libraries:

- **Test messages in the chat.** Every player sees `checkCenter()` and `checkSpawn()` at each drop the library tries.
- **More boundary checks with each mission.** On a host that is not a dedicated server, each mission starts another
  10-second check beside the earlier ones.
- **Warnings add up.** The count is not cleared when IT comes back or changes. The sixth check in the warning zone
  destroys IT, however long ago the first five were.
- **After a player leaves, the kill values are those for one player too many,** until the next join or mission.
- **The rules text gives a wrong number.** It says that a choke (being destroyed by IT) costs 4 points with 7 or more
  players. `setKillValues()` sets 2.

In `movingSwarmStdLib.cs` only:

- **The centre goes to Y = 0 at the first drop, and then moves along X only.**
- **The `healammo` pad can stop working.** It is made ready again only when the player who used it is still IT as the
  wait ends. Otherwise it serves only vehicles that are shut down, until the mission is loaded again.
- **Each player who drops is told a wrong boundary.** The text is fixed: 800 metres from the beam. The library's own
  values put it at 750 + 250.

<details>
<summary>Evidence and details</summary>

- `checkCenter()` and `checkSpawn()` in the chat are a leftover debug line.
- The count of warnings is `$warnCount`.
- The leaving player is still counted when `player::onRemove()` sets the kill values [R, 1.003r].
- `movingSphere()` writes `moveY` without its `$` in all seven `setPosition()` calls (lines 1003-1009), and such a text
  counts as 0. `SWARM Titan Run` has its centre at Y = 0, so it does not show there.
- The pad is made ready in `resetHealAmmoTrigger()`.
- The text about the boundary is in `vehicle::onAdd`: "Mission boundary is 800m from the beam, and it moves with each
  respawn!"

</details>
<!-- ==== kind swarm_map: end ==== -->

<!-- ==== kind overrun_convoy_map: start ==== -->
## 15. `overrun_convoy_map`: Overrun Convoy

**What it is.** In Overrun Convoy the human players, all on Yellow, guard an AI convoy. It drives from a start nav point
to an end nav point (named points on the map), and AI attackers on Red try to destroy it.

This kind writes the script of a map made for the mode. The mode itself, and what its `.mis` must hold:
[`mods/OVERRUN_CONVOY.md`](mods/OVERRUN_CONVOY.md).

**How it works.** The library `ovcStdlib.cs` does the whole game:

1. It puts every player on Yellow and the attackers on Red.
2. It starts the convoy when a player stands on the starting pad, and drops attackers around it.
3. It ends the mission when the convoy reaches the end nav point ("You Won") or is destroyed ("You Lost").

**The library has faults that the map does not mend.** One can hang the server. Read "The library's own flaws" below
before you host the mode.

### What you need

1. **The library, `ovcStdlib.cs` version 1.0.1,** by dolf (Dolf Kooz). It is **not included**. It comes in
   `OverRunConvoy.zip`. Put it beside the map's files.
2. **A `.mis` with the objects the library looks for.** The script's head quotes the library's own instructions for them.
   The example below shows these lines.
3. **For a dedicated server, team play and the teams in its config:** `$server::TeamPlay = TRUE;`, Yellow and Blue
   allowed, Red and Purple not. `Server_overrun_Convoy.cs`, in the same zip, does so.

**Name the drop point group `DropPointGroup1`,** not `DropPointGroup2` as the library's instructions say. Drop points
are the places where players arrive. Group 2 is the blue team's, and the players of this mode are yellow. A line of this
tool's in the script's head gives the right name.

**You need not make the groups `Convoy` and `AI`.** The library deletes them and makes them again each time the map loads.

<details>
<summary>Evidence and details: the library, and the drop point group</summary>

**The library**

- 1.0.1 is its `$libVersion`, the only version known. The zip holds it with seven maps and the server config.
- The credit lines: "mods to ovstdlib by dolf", and "from pinchsions ovstdlib, shamelessly stolen". The code it took is
  from the Overrun library `OVStdLib.cs` (Orogogus, [OF] Pincushion, SDS Dolf Kooz).
- The script's head names the copy it was made for by its sha256 (`31b694bf...`), a number worked out from the file's
  content.
- The library has no author line and no date of its own. The head names dolf from the credit line, and says that the file
  names no date.
- It sets `$server::TeamPlay` true and the teams Yellow and Blue at its top level, so the map has no
  `setDefaultMissionOptions()`. A dedicated server keeps its own config's values.
- `OVConMissionLoad()` makes the `Convoy` and `AI` groups.

**The drop point group**

- Yellow drops at `DropPointGroup1`, blue at `DropPointGroup2` [E, 1.004].
- The library's code reads no drop group by name: "DropPointGroup2" stands only in that comment.
- A map without group 1 works as long as all its drop points lie near the pad, since the game then uses any of them
  [E, 1.004]. `OVC_Avalanche` and `ovc_City_on_the_Edge` are made so, with group 2 only.

</details>

### Example

The smallest spec:

```json
{"kind": "overrun_convoy_map", "author": "cs_gen vectors", "mission_name": "Convoy Run",
 "music": ["Purge", "Terror", "Watching"]}
```

Build it as section 1 shows, and save the script beside the map's `.mis`, under the same name. After the four head lines
it holds:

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

The lines under "ovcStdlib.cs says:" are the library's own instructions, quoted as it writes them. Only the second, in
parentheses, is this tool's. The spec is the test vector `oc01_minimal`.

### The spec keys

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | text, not empty or only spaces, no `"` or `\` | required | `$missionName`, the title at the start of the rules text. It need not be the file name |
| `music` | list of track names, one or more | required | `cdAudioCycle(...)` in `onMissionLoad()`. The names of section 5, in any case |
| `planet_sound` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus` | not written | `iceSounds();` etc. in `onMissionStart()` |
| `attacker_tech` | 1, 2 or 3 | 1 | `$OVattackerTech`, the attackers' side: 1 = Cybrid, 2 = Human, 3 = mixed |
| `convoy_tech` | 1, 2 or 3 | 2 | `$OVconvoyTech`, the convoy's side, by the same numbers |
| `rocks` | list of shape file names (may be empty) | `[]` | `$rock1 = "...";` and on, then `$numRocks = N;`. The shapes of the rocks near the start |
| `ai_to_human_ratio` | whole number, 0-999999 | not written (the library's 2) | `$AItoHumanRatio`: how many attackers for each player |
| `extra_ai` | whole number, 0-999999 | not written (the library's 3) | `$extraAI`: attackers on top of the ratio |

#### The convoy

Its lead is an Omni Crawler. `convoy_tech` chooses what follows:

| `convoy_tech` | the two vehicles behind the lead |
|---|---|
| 1 | a Jammer and a Protector |
| 2 | a Utility Truck and a Starfield |
| 3 | a Starfield and a Jammer |

Two guards of that side come last.

#### The number of attackers

The library aims at (players x `ai_to_human_ratio`) + `extra_ai` attackers in play. With 4 players and the usual values
that is 11. After the first losses the number is off: see "The library's own flaws" below.

**The library has no upper limit for either.** Each attacker is a whole AI vehicle, so keep the numbers to what a server
holds (the AI pilots skill, "how many AI a server holds").

#### The rocks

The library places nine rocks around the start nav point, each a random one of your list. A name is letters, digits and
`_`, then `.dts`, such as `xSnowRock1.dts` or `xMarsrock1.dts`. **The tool cannot check that the shape is in the game.**

<details>
<summary>Evidence and details: what the maps write, and the library's code behind the keys</summary>

- **`mission_name`** is written before the `exec()` lines. `OVConMissionLoad()` puts it at the start of the rules text.
  The maps write a title, not their file name (`"Cybrid Setback"`, `"OV_Convoy"`, `"DM_Avalanche"`), so any text is
  taken.
- **`music`** is in every one of the seven maps. The names are the 12 of the stock `cdAudioTracks.cs`, as `map_script`'s
  `music`.
- **`planet_sound`** stands before `OCVonMissionStart();` in six of the seven maps; `ovconvoy.cs` has none. The functions
  are those of the stock `missionStdLib.cs`.
- **`attacker_tech`** is set in `onMissionLoad()`, under the maps' comment "AI Attackers: 1 = Cybrid, 2 = Human,
  3 = mixed." Four maps write 1, two write 2, one writes 3.
- **`convoy_tech`:** five maps write 2, two write 1.
- **`rocks`:** `$numRocks` is always written, 0 without rocks. The library never sets it, and a global keeps its value
  from the previous mission. The rocks lie within 300 m east-west and north-south of the start nav point: a square, so up
  to about 424 m away. `makeRocks()` and `placeRocks()` make them with `newObject("Rock", StaticShape, $rockN)`. Shape
  names are as in the stock `RegisterObjects.cs`; the maps use two sets of three, the snow and the Mars rocks.
- **`ai_to_human_ratio`** is written after the `exec()` with the library's own comment ("e.g.; a setting of 2 would give 2
  AI for each human player"). The library: "library Variables - can be modified for each mission", "move to the main CS
  script if they need to be modified". Set before the `exec()`, the library's own line would set it back.
- **`extra_ai`** is written the same way ("extra AI, more than the ratio"). `checkAICount()` drops the missing attackers
  one every 5 seconds.
- No map of the seven sets `$AItoHumanRatio` or `$extraAI`.

</details>

### Refusals

These come on top of those of section 6 for the common keys, and of a key of another kind.

| refusal | why |
|---|---|
| `mission_name` missing, empty or only spaces, not text, or holding `"` or `\` | it is written inside `"..."` and opens the rules text |
| `music` missing, not a list, empty, or a track name that is not plain text | every map of the seven sets its music |
| `attacker_tech` or `convoy_tech` not a whole number from 1 to 3 | the library knows only these three |
| `ai_to_human_ratio` or `extra_ai` not a whole number from 0 to 999999 | |
| `ai_to_human_ratio` and `extra_ai` both 0 | no attacker would ever come |
| `rocks` not a list; a name that is not letters, digits and `_` then `.dts` | each is a shape file |
| `planet_sound` not one of the list (in its case) | |

<details>
<summary>Evidence and details</summary>

- The library makes the convoy's middle vehicles only for 1, 2 or 3 (`dropConvoy()`). For another value its pick of an
  attacker gives up after eleven tries and takes any vehicle (`getRandomAI()`).
- With both numbers 0, `checkAICount()` would never drop an attacker.
- Each rock is a shape for `newObject("Rock", StaticShape, ...)`.

</details>

### Warnings

There is one, that of `map_script`: a track that the stock `cdAudioTracks.cs` does not register (section 5).

### Not offered

- **The stock terrain handlers** that two maps keep, for water towers, a Buddha and a door. Each belongs to one `.mis`.
- **`setDefaultMissionItems()`.** This kind has no item list.
- **The library's other variables.** Some are the names the `.mis` is made with, and no map sets the others.
- **`$server::HudMapViewOffsetX/Y`,** `$gameType = "Multiplayer";`, weather sounds and the mission log call.

<details>
<summary>Details: which map has what, and the variables by name</summary>

- `ovc_City_on_the_Edge.cs` keeps the water towers' `structure::onDestroyed`. `OVC_Terran_Conquest.cs` keeps
  `Buddha::structure::onAttacked` and `Door1::trigger::onEnter`/`onLeave`. Each is copied from the stock deathmatch map of
  the same terrain.
- `setDefaultMissionItems()`: `ovc_City_on_the_Edge.cs` keeps the stock map's; `ovconvoy.cs` writes
  `allowWeapon(150,FALSE);//SMARTGun`.
- The object paths are `$StartNavText`, `$endNav`, `$OVCtriggerText`, `$OVCzenPadText`, `$transportPath1`-`4` and
  `$maxConvoyPaths`. The library: "probably don't need to modify".
- The timings and ranges were taken from `OVStdLib.cs`: `$OVsecToStart`, `$OVminRange`, `$OVmaxRange`, `$PlayermaxRange`
  and others.
- `$OVendPointRadius` does nothing: the library reads a fixed 200 m in its place (`checkConvoyArrive()`).
  `$OVdropRadius` is read nowhere.
- `$server::HudMapViewOffsetX/Y` stands in one map, `OVC_siberia.cs`. `$gameType = "Multiplayer";` stands in
  `ovconvoy.cs`, and no part of this mode reads it. No map of the seven has weather sounds.

</details>

### The library's own flaws

The map does not mend these. They were read in the code, not run. More on each, and a mended loop for the first:
[`mods/OVERRUN_CONVOY.md`](mods/OVERRUN_CONVOY.md), "Known problems".

- **The distance report can hang the server.** When the first convoy vehicle it finds is a wreck, it loops without end.
- **The number of attackers is off.** A loss while attackers are still on their way orders the missing ones a second
  time. Later the library keeps one fewer than the settings say.
- **The scoreboard does not count the convoy.** Nothing feeds the columns "Convoy Destroyed" and "Convoy Remaining".
- **Yellow's "Total Kills" stays at 0.**
- **On a second convoy map, leaving the pad may not stop the countdown.**
- **Keep other modes out of the same map cycle.** The library's `getKills()` and `getTeamKills()` stay defined on later
  maps and hide the game's own commands of those names.

<details>
<summary>Evidence and details</summary>

- **The hang:** `reportConvoyDistance()` (lines 1239-1250) never goes on to the next vehicle after a wreck.
- **The attackers:** `checkAICount()` does not count attackers still on their way. `countAI()` starts at 1.
- **The scoreboard:** the columns read `$convoyVehiclesDestroyed` and `$NUMBER_OF_CONVOY`, which nothing sets.
- **Total Kills:** `$yellowKills` is raised only for a destroyed blue vehicle, and the attackers are red.
- **The countdown:** `$OVstarters`, the count of vehicles on the starting pad, is never set back to 0.

</details>

<details>
<summary>Evidence and details: the maps the form comes from, and every form with its source</summary>

**The form.** Each of the seven maps is a stock deathmatch map script with its `setDefaultMissionOptions()` taken out and
these added:

- `$numRocks` (and `$rock1`, `$rock2`, ...) before the `exec()` lines;
- `exec("ovcStdlib.cs");` as the last `exec()`;
- `OCVonMissionStart();` in `onMissionStart()`;
- `$OVattackerTech`, `$OVconvoyTech` and `OVConMissionLoad();` in `onMissionLoad()`.

The library's own words: "hook these into the corresponding function that doesn't have the OVC ion front of it". Five of
the seven are only that.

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

</details>
<!-- ==== kind overrun_convoy_map: end ==== -->

<!-- ==== kind mercs_sandd_map: start ==== -->
## 16. `mercs_sandd_map`: Mercenaries, Inc. Seek and Destroy

**What it is.** In the community mod Mercenaries, Inc. (by Orogogus, 2001) players log in from a lobby, are sent to a
mission, hunt groups of AI enemies, and are sent back to the lobby. This kind writes the script of one such Seek and
Destroy mission. The mod itself: [`mods/MERCENARIES_INC.md`](mods/MERCENARIES_INC.md).

**How it works.** The mod's library `MI_SandD_StdLib.cs` runs the mission. The map script names the place, the lobby to
go back to and how far away the enemies stand.

**The map alone is not a mission.** The mod sends the server there only from a lobby, and you list the map there by hand:
see "List the map in the lobby" below.

### What you need

1. **The mod, version 0.2.2,** on the server. Its library `MI_SandD_StdLib.cs` lies beside the mod's other files. It is
   **not included** with the generated file.
2. **A `.mis` of the mission's own.** It is not made here. The mod's maps use stock terrains.
3. **A lobby of the mod.** 0.2.2 has three: `MercsIncMarsA`, `MercsIncEarthA` and `MercsIncPlutoA`.

**Older versions of the mod ignore your two distances.** They place the enemy groups 1000 to 1500 from the first
player, whatever the map says.

<details>
<summary>Evidence and details: the library and its versions</summary>

- The library execs `MercsIncMultiplayerStdLib.cs`, `MIConfigCosts.cs`, `MercsIncAIList.cs` and `MercsIncUnitList.cs`.
- The kind is built against the copy of Mercenaries, Inc. 0.2.2, sha256
  `1ccefbc382802bfce03818fe17884af54614e20e4b36df4f78a36b65aca33ddb` (a number worked out from the file's content). It is
  the last of the five versions known, and the only one that reads the map's two distances.
- The copies of 0.0.9 to 0.2.1 set `$MIminDistance`/`$MImaxDistance` and never use them: their `Mercs::moveMarker` loops
  `while(%distance < 1000 || %distance > 1500)`. The mod's `MercsInc_WhatsNew.txt`, 7/12/01: "$MIminDistance and
  $MImaxDistance weren't really working before".
- The library has no head: its text holds no version, author or date (its first line is an `exec`). The script's head
  says so after its line `Needs MI_SandD_StdLib.cs,`.
- The head then quotes the author and the version from the mod's other files: the lobby scripts' `AUTHORS:    Orogogus`
  (`MercsIncPlutoA.cs`) and `MercsInc_WhatsNew.txt`'s `7/11/01 v0.2.2`.
- A map and its terrain: `MI_Pluto_1a_SandD` is on the terrain of `DM_Fear_In_Isolation`.

</details>

### Example

```json
{"kind": "mercs_sandd_map", "author": "Me", "map_name": "MI_Pluto_2a_SandD", "lobby": "MercsIncPlutoA",
 "location": "Pluto, Omega Sector", "location_comment": "DM_Fear_In_Isolation, Nighttime",
 "min_distance": 2000, "max_distance": 2500, "planet_sound": "pluto"}
```

Build it as section 1 shows, and save the script beside its `.mis`, under the same name. After the four head lines and the
library's three, it holds:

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

### List the map in the lobby

The generated script's head says this too. This tool does not write these files, because they are the mod's own.

1. Open the mission template of your lobby. For `MercsIncPlutoA` that is `MercsIncMissionTemplatePlutoA.cs`.
2. Add an entry for your map, by its file name, as the entry of `MI_Pluto_1a_SandD` is written.
3. See that the lobby is in `MercsIncLobbyList.cs`, the list of all lobbies.

[`mods/MERCENARIES_INC.md`](mods/MERCENARIES_INC.md), "List the map in its lobby", goes through step 2 line by line.

<details>
<summary>Details: what an entry holds</summary>

- `MercsIncMissionTemplatePlutoA.cs`, which the lobby's script execs, lists `MI_Pluto_1a_SandD` with
  `%MImisTemplate[0]`, its location, its type `"Seek and Destroy"`, three parameter ranges and its pay.
- `MercsInc_WhatsNew.txt` on `MercsIncLobbyList.cs`: "lists all available lobbies".

</details>

### The spec keys

With the common keys of section 3:

| key | value | default | source and notes |
|---|---|---|---|
| `map_name` | letters, digits and `_` | required | the map's file name (`<map_name>.cs` beside `<map_name>.mis`), as the lobby's template lists it |
| `lobby` | letters, digits and `_` | required | `$MissionCycling::Stage0 = "<lobby>";`: where the server goes when the mission ends |
| `location` | text | required | `$missionName = "<location>";`, such as `"Pluto, Omega Sector"`. Not empty, not only spaces; no `"` or `\` |
| `location_comment` | text | not written | a comment after `$missionName`, such as `// DM_Fear_In_Isolation, Nighttime` |
| `min_distance`, `max_distance` | whole numbers, 1 to 999999 | 1000, 1500 | `$MIminDistance`, `$MImaxDistance`: how far from the first player the enemy groups stand |
| `planet_sound` | as in section 5 | not written | `function onMissionStart() { marsSounds(); }`. Without it the stock `onMissionStart()` stays |

**The mod gives no unit for the two distances.** Each vehicle of a group stands 50 to 150 from its group's place.

**Three things the tool does not catch:**

- **A map named like one of the mod's own replaces it.** The tool does not know the mod's map names, such as
  `MI_Pluto_1a_SandD`. Choose a new one.
- **A lobby name that is no lobby,** such as a misspelling or a map of the mod. Check it against `MercsIncLobbyList.cs`.
- **Distances larger than the terrain.** The library draws places up to `max_distance` away, whether the terrain reaches
  there or not. The mod's maps use 1000 to 2500.

<details>
<summary>Evidence and details: names, lobbies and places</summary>

- The mod's maps are named `MI_<planet>_<n><x>_SandD`; the tool does not require it. A stock map's name is refused, as a
  loose `.cs` would replace the stock map's script.
- Every map of the mod writes `$MissionCycling::Stage0`. The three lobbies of 0.2.2 are in `MercsIncLobbyList.cs`; 0.0.9's
  was `MercsInc`. The tool checks the lobby as a file name only.
- The mod's maps write as `$missionName` the location their template gives (`"Pluto, Omega Sector"`,
  `"Mars, Gamma Sector"`, `"Terra, Beta Sector"`). The comment after it names the stock terrain and the time of day.
- The planet sound is the one call every map of the mod has in `onMissionStart()`: `MarsSounds()` in six maps,
  `temperateSounds()` in three, `PlutoSounds()` in one. The functions are stock `missionStdLib.cs`'s.

</details>

<details>
<summary>Evidence and details: the two distances</summary>

- `Mercs::moveMarker` (`MI_SandD_StdLib.cs`) places the marker of each enemy battle group at a random point between these
  distances from player 0's vehicle. `Mercs::spawnBattleGroup` then puts each vehicle of the group 50 to 150 from the
  marker.
- 1000 and 1500 are the library's own defaults and nine of the ten maps' values. `MI_Pluto_1a_SandD.cs` writes 2000 and
  2500.
- They are always written. The library fills them only when they are unset, and nothing clears them when a mission ends.
  A map without them would keep the last map's values.
- **Why 0 is refused:** `Mercs::moveMarker` starts with `%distance = 0;` and loops
  `while(%distance < $MIminDistance || ...)`. With a min of 0 the loop never runs, and
  `setPosition($marker, %x2, %y2, %z2)` gets no place. `onMissionLoad()` also takes a value that equals `""` as unset.
- 999999 is this tool's general bound, not the mod's. The points are drawn up to `$MImaxDistance` away in x and y.

</details>

### Refusals

| refused | why |
|---|---|
| `map_name`, `lobby` or `location` missing or empty (`location`: or only spaces) | the script needs all three |
| `map_name` or `lobby` with other characters than letters, digits and `_` | they are file names |
| `map_name` a stock map's name (any case) | a loose `.cs` of that name would replace the stock map's script |
| `lobby` a stock map's name (any case) | a stock map is no lobby of the mod |
| `lobby` the map's own name (any case) | the server would never go back to a lobby |
| `min_distance` or `max_distance` not a whole number from 1 to 999999 | with 0 the enemies get no place |
| `min_distance` more than `max_distance` | no place is ever between them, and the server hangs |
| a key of another kind (`music`, `game_type`, ...) | |

<details>
<summary>Evidence and details</summary>

- `map_name` and `lobby` are file names (the map's, the lobby's mission); `location` is the text of `$missionName`.
- `MercsIncLobbyList.cs` lists the lobbies.
- The map sends the server back to its lobby when the mission ends. Naming itself, it never goes back.
- `Mercs::moveMarker` draws points `while(%distance < $MIminDistance || %distance > $MImaxDistance)`. With min above max
  the loop never ends. With 0 it never runs: `%distance = 0;` is not below a min of 0.

</details>

### Warnings

- **`min_distance` equal to `max_distance`: the server can hang.** The library draws places at random until one lies at
  exactly that distance from the first player, which almost never happens. Leave room between the two.

### Not offered

- **Music, `onMissionLoad()`, `setDefaultMissionOptions()`, `player::` and `vehicle::` callbacks.** The library defines
  them. **Do not add your own.** Before the `exec` yours never runs. After it, yours replaces the library's and drops its
  set-up.
- **`$MItransportPercent`, `$MIbountyPercent`, `$MItotalPay`, `$MImissionParameter[]`.** The lobby sets them when it sends
  the server to the mission. A map value would override the lobby's draw.
- **`$server::TeamDamage`.** The library sets it `true` when it is exec'd; no map sets it.
- **The lobby's template entry and the lobby list.** You add the map's entry by hand.
- **The library itself.** It is the mod's; get it with the mod.

<details>
<summary>Evidence and details: the library's functions, and every form with its source</summary>

- The library's `setDefaultMissionOptions` sets team play, red only. Its `onMissionLoad` is the mission's set-up. No map
  of the mod has one of its own.
- The lobby sets the pay values in `MercsInc_LobbyStdLib.cs`, `Mercs::selectNextMission`, from the template.
- The template and the lobby list are data files of the mod, with the mod's own functions in them (`Mercs::statRoll`,
  `randomFloat`).

| form | source |
|---|---|
| `$missionName = "...";` with a comment after it | every map of the mod (`MI_Pluto_1a_SandD.cs`: `// DM_Fear_In_Isolation, Nighttime`) |
| `$MissionCycling::Stage0 = "<lobby>";` | every map of the mod (`MI_Pluto_1a_SandD.cs`: `"MercsIncPlutoA"`) |
| `$MIminDistance = N;` `$MImaxDistance = M;` at the top level, before the `exec` | every map of the mod (`MI_Pluto_1a_SandD.cs`: 2000, 2500); read by `MI_SandD_StdLib.cs` 0.2.2, `Mercs::moveMarker` |
| `function onMissionStart() { marsSounds(); }` before the `exec` | every map of the mod (`MI_Mars_3_SandD.cs`: `MarsSounds();`); the sound functions are stock `missionStdLib.cs`'s |
| `exec("MI_SandD_StdLib.cs");` as the last line | every map of the mod |
| the comment lines of the head and the line over the distances | this tool's own, quoting the mod's `MercsInc_WhatsNew.txt` and `MercsIncPlutoA.cs` and naming the library's functions |

</details>
<!-- ==== kind mercs_sandd_map: end ==== -->

<!-- ==== kind paintball_map: start ==== -->
## 17. `paintball_map`: Paintball (PB)

**What it is.** The script of a Paintball map. Paintball is a deathmatch in which one hit destroys a vehicle. The mode's
library also limits the vehicles, weapons and components. How the mode is played: [`mods/PAINTBALL.md`](mods/PAINTBALL.md).

There are no teams unless the host or the server's config chooses team play. The library then offers red and blue.

### Words used here

- **Head:** the comment lines at the top of a script this tool writes.
- **Config:** the script a dedicated server is started with.
- **sha256:** a long number worked out from a file. Two files with the same sha256 are the same file.
- **Create Game screen:** where a player starts a hosted game (a server they play on themselves).
- **Info screen:** the text about the map that players can read in the game. A script writes it with `setGameInfo()`.
- **Bans:** the vehicles, weapons and components that players may not use.

### What you need

1. **The library `PBstdLib.cs`** by :e: PyRo. It is not included here. It comes in `PB pyros map.zip`. Put it into the
   server's `multiplayer` folder beside the map.
2. **The map file, `.mis`.** It is not made here. A PB map is a deathmatch map.

**The bans do not always run.** It depends on the game:

| game | when the bans start |
|---|---|
| 1.004, dedicated server | with the mission after the first PB map, not with the first |
| 1.004, hosted game | they should start with the first map (by reading, not by a test) |
| retail 1.000 | never |

Once a PB map has loaded, the library's bans also replace a list of your own in the server's config. They stay for the
maps that follow, until another file defines the function `setAllowedItems()` again.

<details>
<summary>Evidence and details: the library, its readme, and when the bans start</summary>

**The files**

- Paintball itself "was created by MaNiaK", the library's readme says.
- `PB pyros map.zip` holds the library, six PB maps with their `.mis` files, a server config `Server_PB.cs` and
  `PB Readme.txt`.
- The library's head gives no version and no date. The copy this kind was made for has the sha256
  `1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504` (the only copy known). The script's head names it.
- The six PB maps use the terrain of the stock `DM_City_on_the_Edge`.
- The readme asks, of :e: PyRo's own maps: "You can distribute them all you want but please dont remove the Creator or
  Webaddy thanks." A map made here is your own; its creator line is `mission_creator`.

**When the bans start**

- The bans are the library's function `setAllowedItems()`. The stock 1.004 `stdlib.cs` calls it just before it execs a
  map's script. So on a dedicated server the library's list is not yet in force for the first PB map. It applies from
  the next mission on, and stays, because a function survives a mission change [S].
- In a hosted game the Create Game screen execs the map's script when the map is picked [E, 1.000 and 1.004]. So the
  list should be in force from the first map on; not run.
- Retail 1.000's `loadMission()` never calls `setAllowedItems()`, so on 1.000 the bans do not run.

</details>

### What the library does

The library first runs two libraries of the game, `multiplayerStdLib.cs` and `DMstdLib.cs`. Then it defines these
functions:

| function | what it does |
|---|---|
| `setDefaultMissionOptions()` | deathmatch; the Create Game menu offers team play too, with red and blue |
| `onMissionStart()` | the sounds of Mars, `marsSounds();` |
| `onMissionLoad()` | the music and the info text with the Paintball rules |
| `vehicle::onAttacked(%attacked, %attacker)` | the one-hit rule: every hit takes 50000 points of health from the vehicle hit |
| `setAllowedItems()` | the bans |

Each one works in every map that execs the library. **If your map defines the same function after its `exec()` lines,
yours takes the library's place whole.**

<details>
<summary>Evidence and details: the library's functions</summary>

- `setDefaultMissionOptions()`: `TeamPlay` is false, both modes are offered in the Create Game menu, teams red and
  blue are allowed, yellow and purple disabled.
- `onMissionLoad()`: `cdAudioCycle("Purge", "Terror", "Watching");` and a `setGameInfo(...)` text with the rules: "1.
  No seeking weapons of any kind this includes mines. 2. Try to keep it fair. 3. Try to keep from doing Kamakazi
  kills". The text writes `$missionname` inside its quotes where the mission's name would go.
- `vehicle::onAttacked()`: the one-hit rule is `healObject(%attacked, -50000);`. The stock `loadMission()` deletes
  every `vehicle::` callback before each map [S], and the library defines this one again each time it is exec'd. So
  the one-hit rule is the library's in every PB map, and the generator does not copy it into the map.
- `setAllowedItems()`: the bans, by id. `allowVehicle( all, false );`, then the vehicles allowed.
  `allowWeapon( all, FALSE );`, then the weapons allowed. Components, the shields among them, one by one. Its comment:
  "It is very useful in banning waeapons and components that cause lag ... you dont have to set it in the Server Setup
  part".

</details>

### Example: the short form

Three keys are enough. The spec:

```json
{"kind": "paintball_map", "author": "YourHandle", "mission_name": "PB_My_Map"}
```

gives, after the head:

```
$missionName = "PB_My_Map";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("PBstdLib.cs");
```

Save it as `PB_My_Map.cs` beside `PB_My_Map.mis`.

This is the form `"form": "minimal"`, the default. Everything else is the library's, the info text too. **That text
names :e: PyRo as the map's creator and shows the word `$missionname` where the map's name belongs.** The tool warns
of it. For your own name there, use the full form.

<details>
<summary>Evidence and details: the readme's advice, and a slip in it</summary>

- The minimal form is what the readme asks for: "PB Maps are pretty simple to make expecially with the PBstdLib.cs
  file. All you do under exec("DMstdLib.cs"); is add exec("PBstdLib.cs); and you are set."
- The readme's own line lacks the quote after `.cs`, a syntax error if you copy it by hand. The head of the script
  quotes it as it stands, in a comment, and says so in the line below it. The script's own `exec()` line is whole.

</details>

### Example: the full form

`"form": "full"` writes the library's settings, sounds, music and info text into your map, so that you can change them:

```json
{"kind": "paintball_map", "author": "YourHandle", "form": "full", "mission_name": "PB_Indoor_Court",
 "music": ["Purge", "Terror", "Watching"]}
```

gives, after the head:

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

- **`setDefaultMissionOptions()`** is run only by the Create Game screen. On a dedicated server the config's team play
  and teams count.
- **`onMissionLoad()`** replaces the library's whole. Without its `setGameInfo()` line (`"game_info": false`) the info
  screen keeps the text that `DMstdLib.cs` sets, not the Paintball rules.

<details>
<summary>Evidence and details: where the full form comes from, and what the head says</summary>

- It is the form of `PB_Indoor_Arena.cs`: the same first lines, then the library's `setDefaultMissionOptions()`
  copied, with `TeamPlay` as a value (`PB_MaNiaK_City.cs` writes `true`), then `onMissionStart()` with `marsSounds();`
  (all six PB maps), and `onMissionLoad()` with the map's tracks.
- The library's `setGameInfo()` text with the mission's name written in is `PB_Indoor_Arena.cs`'s way. The other five
  PB maps have no `setGameInfo()`.
- Without `download_info` the text ends after the rules. That shortening is this tool's cut: the library and
  `PB_Indoor_Arena.cs` both end with a `DOWNLOAD INFO:` part.

The head, after the four standard lines, holds:

- the library (`// Needs PBstdLib.cs (:e: PyRo),`), a line that says it names no version or date, and its sha256;
- where to save the script;
- the readme's three lines quoted, and a line on the quote its `exec` line lacks;
- the library's comment over its `setAllowedItems()`, quoted;
- when the bans start (on 1.004: on a dedicated server and in a hosted game), or that they do not run (on 1.000);
- that the library's `vehicle::onAttacked()` is in effect.

</details>

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). **Every key below `form` is for the full form only.**

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `PB_` (any case) | required | `$missionName`, and the file name of the `.cs` and the `.mis` |
| `form` | `"minimal"` or `"full"` | `"minimal"` | see the two examples |
| `team_play` | true/false | false | `$server::TeamPlay` in `setDefaultMissionOptions()`. The other lines there are fixed |
| `music` | list of track names, one or more | required with `full` | `cdAudioCycle(...)`: the 12 names of the stock `cdAudioTracks.cs`, in any case |
| `game_info` | true/false | true | `false` leaves the `setGameInfo()` text out |
| `mission_title` | text, not empty, not spaces only | the name after `PB_`, `_` as spaces (`PB_Indoor_Arena`: `Indoor Arena`) | the text after `MISSION:` |
| `mission_creator` | text, not empty, not spaces only | `author` | the text after `MISSION CREATOR:`. Required when `author` holds `"` or `\` |
| `download_info` | text, not empty, not spaces only | not written | the text of a `DOWNLOAD INFO:` part at the end |

- **The three texts** may not hold `"` or `\`. They are refused with `"game_info": false`.
- **`music` is required** because your `onMissionLoad()` replaces the library's, and with it the library's music.

<details>
<summary>Evidence and details: what the known maps write</summary>

- `mission_name`: the six PB maps are all named `PB_...` (`PB_Land_Down_under.cs` in mixed case).
- `team_play`: five PB maps write `false`, `PB_MaNiaK_City.cs` `true`. The other lines are the library's. With `true`
  the head says that on a dedicated server the config's `TeamPlay` and teams stand.
- `music`: `"Newtech"` in `PB_Hot_Stuff.cs`, `"NewTech"` in `PB_MaNiaK_City.cs`: the case does not matter. The library
  plays `"Purge", "Terror", "Watching"`, and four PB maps name these three.
- `game_info`: `PB_Indoor_Arena.cs` has the text; the other five maps leave it out.
- `mission_title` stands where the library writes `$missionname`.
- `mission_creator`: `:e: PyRo` in the library and in the PB maps.
- `download_info`: the library's own is "You can download this and other missions by :e: PyRo at www.pyromaniak.com".

</details>

### Refusals

- `mission_name` missing, not text, with characters other than letters, digits and `_`, not starting `PB_`, or `PB_`
  alone;
- `form` not one of the two (case matters), or a `full` key in the minimal form;
- `full` without `music`; an empty track list, or one that is not a list; a track name that is not plain text;
- `team_play` or `game_info` neither true nor false;
- a title, creator or download text that is empty, of spaces only, or holds `"` or `\`;
- one of these three texts with `"game_info": false`;
- no `mission_creator` while `author` holds `"` or `\`.

### Warnings

The script is still written.

- **The minimal form,** chosen or by default: the info screen names :e: PyRo as the creator and shows the word
  `$missionname`.
- **`"exe": "1000"`:** the library's vehicle, weapon and component bans do not run on retail 1.000.
- **The name of one of the six PB maps** (any case): your script would replace that map's own `.cs` in the
  `multiplayer` folder.
- **A track** that the stock `cdAudioTracks.cs` does not register. It plays only on a server whose own copy of that file
  does (section 5).

### Not offered

- **`vehicle::onAttacked` copied into the map.** The library's own is in effect in every map that execs it. A copy
  changes nothing.
- **A welcome of your own.** It would replace the stock welcome and the line in the log for each join.
- **The water tower** of five PB maps, with its splash. It is bound to the objects of one stock map.
- **Other teams, other sounds, `$killPoints` and `$deathPoints`** (the points for a kill and for a death). No PB map
  changes them.
- **Bans of the map's own,** in a `setAllowedItems()`. The library's are the bans of Paintball.

**If you add a value such as `$killPoints` by hand:** one written above `exec("PBstdLib.cs");` is lost. The library runs
`DMstdLib.cs` again, which sets those values and its rules text each time.

<details>
<summary>Evidence and details: what is not offered, and where each form comes from</summary>

- `PB_Indoor_Arena.cs` has a copy of `vehicle::onAttacked`.
- The welcome is `function player::onAdd(%this) { say(%this, 0, "Welcome to PB (PaintBall) ..."); }`, in five PB maps,
  a different text in each. It replaces `DMstdLib.cs`'s `player::onAdd()`, and with it the stock welcome and the
  join's log line. It is a function of each map's own.
- The water tower is `structure::onDestroyed` showing a splash when `MissionGroup\BlueBase\WaterTower1`-`3` is
  destroyed. It is stock code of `DM_City_on_the_Edge.cs`. Of the PB maps only `PB_City_on_the_Edge.mis` holds both
  the towers and the splashes.
- `DMstdLib.cs` sets `$killPoints = 3;` and `$deathPoints = 2;` and its rules text each time it is exec'd.
- `Server_PB.cs` has a `setAllowedItems()` of its own.

| form | source |
|---|---|
| the head's explanation lines (where to save the script, the TeamPlay line for a dedicated server, what the library's version and date slots hold, the `vehicle::onAttacked()` line) | this tool's, as the `map_script` head's |
| `// (The readme's second exec lacks the quote after .cs. ...)` | this tool's; `PB Readme.txt` has `exec("PBstdLib.cs);` |
| the head's library lines | this tool's (the file's name, its `AUTHORS:` line, the game type and web address of its `setGameInfo()` text, its sha256) |
| `// PB Readme.txt says:` and its three lines | `PB Readme.txt` (:e: PyRo), in `PB pyros map.zip` |
| `// PBstdLib.cs says ...` and its two lines | `PBstdLib.cs`, the comment over `setAllowedItems()` |
| the lines on when the bans start | stock 1.004 `stdlib.cs` (`setAllowedItems();` then `exec( strcat( %mission, ".cs" ) );`); for a hosted game a reading [E, 1.000 and 1.004], not run |
| `$missionName = "PB_...";` and `exec("multiplayerStdLib.cs"); exec("DMstdLib.cs"); exec("PBstdLib.cs");` | all six PB maps, by :e: PyRo (below); `PB Readme.txt` |
| `setDefaultMissionOptions()` with its two comments | `PBstdLib.cs`, copied in all six PB maps; `TeamPlay = true` in `PB_MaNiaK_City.cs` (indented with spaces here, tabs there) |
| `function onMissionStart() { marsSounds(); }` | all six PB maps; `PBstdLib.cs` |
| `function onMissionLoad() { cdAudioCycle(...); }` | all six PB maps |
| `setGameInfo("<F2>GAME TYPE:<F0>  Paintball ...");` with the mission written in | `PBstdLib.cs`'s text, as `PB_Indoor_Arena.cs` writes it with `Indoor Arena` and its own creator and download line |

The six PB maps: `PB_Indoor_Arena.cs`, `PB_City_on_the_Edge.cs`, `PB_Guardian_Walkway.cs`, `PB_Hot_Stuff.cs`,
`PB_Land_Down_under.cs`, `PB_MaNiaK_City.cs`.

</details>
<!-- ==== kind paintball_map: end ==== -->

<!-- ==== kind cnh_map: start ==== -->
## 18. `cnh_map`: Capture and Hold

**What it is.** A map script for Capture and Hold. Teams seize bases by powering down on a base's pad, and score for
as long as they hold them. How the mode is played, and what its `.mis` must hold: [`mods/CAPTURE_AND_HOLD.md`](mods/CAPTURE_AND_HOLD.md).

This kind is for a map made for the mode. To play the mode on a map that came with the game, see section 27.

### Words used here

- **Pad:** the place where a vehicle powers down. Here it is also the base that a team takes.
- **Script class:** a word set on an object in the mission editor. It decides which function answers for it.
- **Path:** where an object stands in the map's tree of groups, such as `MissionGroup\B1\trigger`.
- **Spoils:** the objects a team gets with a base, such as its turrets and its nav point (a point on the map to
  navigate by).
- **Head:** the comment lines at the top of the script.
- **Config:** the script a dedicated server is started with.

### What you need

1. **The library `CnHStdLib.cs`,** v1.003 by Orogogus. It is not included here. It comes in `cnhpack.zip`. Put it into
   the server's `multiplayer` folder beside the map.
2. **The map file, `.mis`.** It is not made here. Each base needs a trigger with the script class `Capture`.
3. **The point limit in the server's config.** It is the number of points that wins, and it is not the map's:
   `$server::PointLimit`. Below 1 the library takes 9999.

The library holds the whole mode. A map only names its bases: their triggers, and the spoils of each.

<details>
<summary>Evidence and details: the library</summary>

- Capture and Hold itself is credited to Orogogus, Kore and Buckaroo Banzai in the maps' heads.
- The script's head names the library's version, author, date ("Last updated 6/3/00") and the sha256 (a number worked
  out from the file, to compare copies by) of the copy the kind was made for. That is the one shipped in `cnhpack.zip`
  beside ten of the eleven Capture and Hold maps.
- What the library holds: the pads (`Capture::trigger::onEnter`), the seizing (`giveSpoils`), the scoring every
  `secondsToHold` seconds (`captureScore`), the scoreboard, the rules text, and the win at the server's point limit.
- Each base's trigger "must have a script class of Capture" (its header). The script's `onMissionStart()` names those
  triggers and the spoils of each, which change team and are switched on.
- The point limit: `CnHStdLib.cs` turns a `$server::PointLimit` below 1 into 9999, and its changelog says "see the
  Server_CH.cs file", the mode's own server config (500).

</details>

### Example

Two bases, for the red and the blue team. The first has a turret and a nav point as spoils. In a JSON file each `\` of
a path is written twice.

```json
{"kind": "cnh_map", "author": "Me", "mission_name": "CnH_Two_Bases", "teams": ["red", "blue"],
 "planet_sound": "mars", "music": ["Purge", "Mechsoul", "SS3"],
 "bases": [{"trigger": "MissionGroup\\B1\\trigger", "name": "Alpha Base",
            "spoils": ["MissionGroup\\B1\\T1", "MissionGroup\\B1\\nav"]},
           {"trigger": "MissionGroup\\B2\\trigger", "name": "Bravo Base", "points": 15}]}
```

gives, after the head (the line of three dots stands for lines left out here):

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

Save it as `CnH_Two_Bases.cs` beside `CnH_Two_Bases.mis`.

### What the script holds

1. **`$missionName`** stands before the two `exec()` lines. The library builds its rules text from it when it is run.
2. **`multiplayerStdLib.cs`, then `CnHStdLib.cs`.** Keep this order: the library's `vehicle::onDestroyed` must replace
   the stock one.
3. **`setDefaultMissionOptions()`** sets team play and the teams for the Create Game screen. A dedicated server does
   not run it: set team play and the same teams in its config.
4. **`onMissionStart()`** has one block for each base, then the sounds.
5. **`onMissionLoad()`** plays the music. It is there only with `music`.

**Six values of a block are always the same:** `.timeToCapture = 5` (seconds powered down on the pad to seize it),
`.zen = 1` (the pad also repairs and reloads), and four that are 0.

<details>
<summary>Evidence and details: the form, and the fixed values</summary>

- The form is that of the maps of `cnhpack.zip` (`CnH_Mercury.cs`, by Killin is fun). `setDefaultMissionOptions()` has
  the same lines `map_script` writes for a team deathmatch.
- The six fixed fields have the value that every one of the 41 blocks of the 11 maps has. The four that are 0 are
  `.timeCounted`, `.lastVehicle`, `.owner` and `.heldFor` (the library's header: "The following should all be set to
  0").

</details>

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3):

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `CnH_` (any case) | required | `$missionName`, and the file name of the `.cs` and the `.mis` |
| `teams` | list of 2 to 4 of `red`, `blue`, `yellow`, `purple` | `yellow`, `purple` | the `AllowTeam...` lines. With fewer than four also the `disableTeam...` lines, the opposite |
| `allow_deathmatch` | true/false | true | `$server::AllowDeathmatch`: whether the Create Game menu offers the map as a deathmatch too |
| `bases` | list of at least one base (below) | required | one block for each, `%capture1`, `%capture2`, ... in the list's order |
| `music` | list of track names | not written | as `map_script`'s `music` (section 5) |
| `planet_sound` | as `map_script` | not written | `temperateSounds();` etc., first in the sound calls |
| `weather_sounds` | list of `avalanche`, `earthquake`, `meteor`, `storm`, `wind`, each once | not written | after the planet's, in the list's order |

**`bases`:** give one base for each trigger of script class `Capture` in the mission.

<details>
<summary>Evidence and details: what the known maps write</summary>

- `mission_name`: every map that execs the library is named `CnH_...`.
- `teams`: ten maps allow yellow and purple, `CnH_Stonehenge.cs` (Ditto) red and blue. The library scores all four
  team ids, so three or four are accepted.
- `allow_deathmatch`: 8 of the 11 maps write `true`, 3 `false`.
- `bases`: the maps have 1 to 5.
- `music`: the maps name three tracks (`"CloudBurst", "Newtech", "Mechsoul"` in six of them).
- `weather_sounds`: `CnH_Battlefield_Earth_2.cs` calls `temperateSounds(); stormSounds(); windSounds();`. Two weather
  sounds is the most any Capture and Hold map calls. More are accepted (each is a stock function), but no map writes
  them.

</details>

### The keys of a base

| key | value | default | source and notes |
|---|---|---|---|
| `trigger` | a path | required | the base's trigger: `getObjectId("...")` |
| `name` | text, not empty, not only spaces | required | `.name`, as players read it in the messages |
| `points` | 0-999999 | 10 | `.points`: what the holding team scores every `seconds_to_hold` seconds |
| `seconds_to_hold` | 1-999999 | 60 | `.secondsToHold`: how long a team holds the base for each score |
| `spoils` | list of paths | none | `.spoil[0]`, `.spoil[1]`, ... and `.spoils`, their number |

- **A path** starts at `MissionGroup` and has one `\` between the names, as the mission editor shows them:
  `MissionGroup\B1\trigger`. In a JSON file that is `"MissionGroup\\B1\\trigger"`. A path with `/` is refused.
- **A trigger** belongs to one base only. A second block on the same trigger would replace the first's values.
- **A name** stands in the library's two messages: `<player> seizes <name> for <team>!` and
  `<team> Team receives <points> points for holding <name>!`.
- **Spoils** change to the team that seizes the base, and are switched on. A spoil named twice, or under two bases, is
  accepted and breaks nothing.

<details>
<summary>Evidence and details: paths, names, points and spoils</summary>

- **Paths.** The script writes each `\` doubled, as the maps do. `getObjectId()` also takes `/`
  (`"MissionGroup/navMarkers/navAlpha"` in the stock campaign scripts, e.g. `HA1.cs`). This tool writes only the one
  form of the Capture and Hold maps and the library's header, `\`. The refusal of a path with `/` says to write `\` in
  its place.
- **Names in the maps:** `"Alpha Base"` ... `"Echo Base"`, `"Omega Base"`, `"the West Base"`.
- **Points.** "How many points you get from the pad every .secondsToHold sec" (the library's header). The maps: 10 (37
  blocks), 15, 20.
- **Seconds.** "How long you have to hold the pad to score". The library counts the seconds a base is held by 1 and
  scores when the count equals the value, so it is a whole number of 1 or more. The maps: 60 (40 blocks), 30.
- **Spoils.** `.spoils` is "How many associated objects there are for the pad". The tool writes it from the list's
  length; an empty list writes `.spoils = 0;`. The maps give 2 to 6, the base's turrets and nav point
  (`MissionGroup\B1\T1`, `MissionGroup\B1\nav`).
- **A spoil named twice:** the library gives it to the seizing team again.

</details>

### Refusals

Besides the common ones (section 6):

- no `mission_name`, a name with characters other than letters, digits and `_`, or not starting `CnH_`;
- fewer than two teams, a colour twice or unknown; `allow_deathmatch` not true/false;
- the `music` and `planet_sound` refusals of `map_script`;
- `weather_sounds` not a list, empty, or with a name that is unknown, in the wrong case or there twice;
- no `bases`, an empty list, or a base that is not an object or has a key other than the five;
- a base without `trigger` or `name`; a name that is empty, of spaces only, or holds `"` or `\`;
- `points` or `seconds_to_hold` not a whole number in its range; `spoils` not a list;
- a path that is not text, holds `"` or `/`, does not start with `MissionGroup\`, or has an empty name in it (`\\`, or
  `\` at the end);
- a trigger named by an earlier base (capitals make no difference).

### Warnings

The script is still written. Both warnings are the ones of `map_script`:

- a track that the stock `cdAudioTracks.cs` does not register. It plays only on a server whose own copy of that file
  does (section 5);
- a planet whose sound function plays nothing (section 6).

### Not offered

- **A base that a team owns from the start.** By the library's code it would not score for that team until another team
  has taken it.
- **Another time to seize a base, or a pad that does not repair.** Every known map writes 5 and 1.
- **The library's own values,** such as `$killPoints` or `$ZenHealRate`. One map sets them after the `exec()`. The
  scoring follows them, but the rules text goes on showing the library's values.
- **The code of the three maps that have their own,** such as teleporters or a restart vote.
- **The older Capture and Hold maps,** which carry the whole mode in each map.

**If you add functions by hand:** a map's own `vehicle::onAdd`, `player::onAdd` or `vehicle::onDestroyed` replaces the
library's, and the scoring needs those.

<details>
<summary>Evidence and details: what is not offered</summary>

- **The maps with code of their own:** `CnH_City_on_the_Edge_2.cs` (a restart vote on `BailOut` triggers),
  `CnH_Stonehenge.cs` (its own `player::onAdd` and `vehicle::onAdd`, which replace the library's, and teleport pads)
  and `CnH_Testbed.cs` (a teleporter network and chat commands). Each is a script of its own, not options.
- **What a replaced callback does:** `CnH_Stonehenge.cs`'s `vehicle::onAdd` never sets `%player.color`. So by the code
  no team there is paid for a base or for a player's kill (unless a colour is left over from an earlier Capture and
  Hold map on the same server).
- **A base owned at the start** (`.owner`): the library's header allows it. But its `giveSpoils()` returns before it
  starts the scoring when the seizing team already owns the pad. No map presets one; `.owner` is always 0.
- **`.timeToCapture` and `.zen`:** every block of every map writes 5 and 1.
- **The library's values** are `$killPoints`, `$deathPoints`, `$basePoints`, `$ZenWaitTime`, `$ZenHealRate` and
  `$ZenAmmoRate`. The one map is `CnH_Point_of_Contention_2.cs` (Buckaroo Banzai). The rules text is built when the
  library is run.
- **The older maps** are `CnH_Battlefield_Earth.cs` and `CnH_City_on_the_Edge.cs`. They exec only
  `multiplayerStdLib.cs`.
- **`$nameOfTheGame = "Capture";`** (three maps): no script reads it.
- **The block in `onMissionLoad()`** (`CnH_Point_of_Contention_2.cs`) and `$server::HudMapViewOffsetX/Y`: the
  library's header names `onMissionStart()`.
- **`CnHStdLib.cs` v1.002** is shipped only beside the older `CnH_Testbed.cs`. It has the same base block, no point
  limit, and the players' score columns. The script names v1.003.

</details>

<details>
<summary>Evidence and details: where each form comes from</summary>

| form | source |
|---|---|
| the library's lines in the head, and its instructions to mapmakers after `// CnHStdLib.cs says:` (see below) | `CnHStdLib.cs` v1.003 (Orogogus), lines 30-36 (line 30's trailing space left out) |
| `$missionName = "...";` before `exec("multiplayerStdLib.cs");` `exec("CnHStdLib.cs");` | every map of `cnhpack.zip` (`CnH_Mercury.cs`, Killin is fun; `CnH_Battlefield_Earth_2.cs`, Orogogus, Kore and Buckaroo Banzai) |
| `function setDefaultMissionOptions()` with `TeamPlay = true`, `AllowDeathmatch`, `AllowTeamPlay = true`, the `AllowTeam...` and opposite `disableTeam...` lines | every map of `cnhpack.zip` (`CnH_Mercury.cs`; red and blue: `CnH_Stonehenge.cs`, Ditto; `AllowDeathmatch = false`: `CnH_Grassy_Canyon.cs`); written by `map_script`'s team deathmatch form |
| the block: `%captureN = getObjectId("...");` and the eleven fields, in that order | `CnH_Mercury.cs`, `CnH_Battlefield_Earth_2.cs`; the fields and their meaning: the library's header ("Instructions for mapmakers") |
| `.spoils` the number of the `.spoil[...]` lines | `CnH_Mercury.cs` (each block); not so in every map (see below) |
| `temperateSounds(); stormSounds(); windSounds();` at the end of `onMissionStart()` | `CnH_Battlefield_Earth_2.cs`; the functions are the stock `missionStdLib.cs`'s |
| `function onMissionLoad() { cdAudioCycle("...", ...); }` | every map of `cnhpack.zip` |

- **The quoted instructions** stand whole, up to the sentence that ends "this format:". Then, after a `//` line, comes
  one line of this tool's: `// That format is the onMissionStart() below: one block for each such trigger.`
- **`.spoils` in other maps:** the count is higher than the lines in blocks of `CnH_Battlefield_Earth_2.cs`,
  `CnH_City_on_the_Edge_2.cs`, `CnH_Circular_Logic.cs` and `CnH_Grassy_Canyon.cs`. `CnH_Icy_Front.cs` writes a spoil
  of its second base as `%capture1.spoil[2]`. The tool counts the list itself.

</details>
<!-- ==== kind cnh_map: end ==== -->

<!-- ==== kind nasherc_map: start ==== -->
## 19. `nasherc_map`: NASHERC racing

**What it is.** A race track's script for NASHERC Racing. The players race 5 laps round a closed track with a pit
road, and the first to finish wins. How the mode is played: [`mods/NASHERC_RACING.md`](mods/NASHERC_RACING.md).

### Words used here

- **Track:** the map of a race.
- **Series:** one of five kinds of race. Each allows its own vehicles, weapons and components.
- **Checkpoint:** a trigger on the track. A racer who dies starts again at the last one they passed.
- **Script class:** a word set on an object in the mission editor. It decides which function answers for it.
- **Hook:** a function the library leaves blank and calls at an event, for a map to fill.
- **Head:** the comment lines at the top of the script.
- **Config:** the script a dedicated server is started with.

### What you need

1. **The library `NASHERCstdLib.cs`,** version 2.0, by Com. Sentinal [M.I.B.]. It is not included here. It comes with
   the M.I.B. Map Packs 6 and 6.1 and the NASHERC Racing Fan Pack. Put it into the `multiplayer` folder of your
   Starsiege folder.
2. **The map file, `.mis`,** in the same folder. It is not made here.

The script carries the library author's instructions for building a track, as comments. This is what the `.mis` must
hold:

| what | how |
|---|---|
| a closed track with a pit road | `ZenAll` pads in the pits, which repair and reload |
| triggers of the script classes `finishline`, `checkpoint1`, `checkpoint2`, `pitroad`, `exitpitroad` | with "Is Sphere" off, or errors in the lap scoring will occur |
| a folder `StartGates` | with `StartGate` and `BackWall` |
| 10 deathmatch drop points | between those two |

The library holds the whole race: the countdown, the start gates, the laps, the checkpoints, the pits, the respawn at
the last checkpoint, the scoreboard and the limits of the five series. Your script sets the track's values and may
fill the hooks.

<details>
<summary>Evidence and details: the library and the known tracks</summary>

- The library's head reads "NASHERC Racing Standard Library (version 2.0)". It gives no date, and the script's head
  says so.
- It is the same bytes in every pack. Its sha256 (a number worked out from the file, to compare copies by) is
  `a94b613f78ddd1fa3097a6652abb7ac4134b2053dec352ae1c00b2f904624cdd`.
- Its place, in the Fan Pack readme's words: "move all of the remaining .cs and .mis files into your
  Starsiege\multiplayer folder. (These are the maps and scripts)".
- 116 maps run on the library. The script has the form of the 55 race maps of those packs that carry no code of their
  own: 11 tracks in 5 series each. The tracks: Atlanta, Bristol, Charlotte, Crater, Daytona, LA, Martinsville, New
  York, Sears Point, Talladega, Texas. `RACE_WC_Atlanta.cs` by Gen. Deathrow [M.I.B.] is one.
- That form is the maps' head, the three `exec()` lines, the values, the library's track-building instructions copied
  as comments, and the hooks.

</details>

### Example

The spec. The numbers of a checkpoint are text, in quotes:

```json
{"kind": "nasherc_map", "author": "Track Maker", "series": "Busch", "file_name": "RACE_BSH_Ridge_Loop",
 "track_name": "Ridge Loop Raceway",
 "checkpoint1": {"x": "-310.241", "y": "-2130.62", "z": "703", "rot": "90"},
 "checkpoint2": {"x": "64.5988", "y": "287.575", "z": "230.064", "rot": "193.84"},
 "sounds": ["temperate", "storm"], "music": ["CloudBurst", "Terror", "NewTech", "Mechsoul"]}
```

gives a script of about 205 lines. Its head names the library. Then, in the maps' form (three dots stand for lines
left out here):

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

Save it as `RACE_BSH_Ridge_Loop.cs` beside `RACE_BSH_Ridge_Loop.mis`.

### What the script holds

**The values go after the `exec()` lines.** Remember this if you change the script by hand. The library sets every one
of them itself when it runs, so a value written above `exec("NASHERCstdLib.cs");` is overwritten.

`NASHERCstdLib.cs` is executed last, so that its `player::onAdd`, `vehicle::onAdd` and scoreboard replace
`DMstdLib.cs`'s.

**On a dedicated server the series is only text.** There `$Series` shows in the game info and the welcome message, and
limits nothing. The server's config sets the limits and the allowed items. The packs ship a
`Server_NASHERC_<abbreviation>.cs` for each series. The script says so in its head.

<details>
<summary>Evidence and details: the library's values, and the series on a dedicated server</summary>

- The library sets the values at its own top level (`$missionName = "Daytona International Speedway";`, Daytona's
  checkpoints).
- `$downloadMessage` is built from `$missionCreator` when the library runs (`"You can download this & other missions
  made by " @ $missionCreator @ " ..."`). So every map writes it again after its own `$missionCreator`, and so does
  the tool.
- The library reads `$Series` in two functions. `setDefaultMissionOptions()` sets mixed tech, the mass limit, 10
  players and no time limit. `setDefaultMissionItems()` sets the series' vehicles, weapons and components. Only the
  Create Game screen calls those two; a dedicated server never does [E, retail 1.000 and 1.004].
- The packs' server configs have a `setAllowedItems()` of their own, which stock 1.004's `loadMission()` calls before
  each map. On retail 1.000 the allow lines stand at the config's top level: see `items_form` in section 4.
- The spec above, with a download message and a creator of its own, is the test vector `na02_full` (section 9).

</details>

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3):

| key | value | default | source and notes |
|---|---|---|---|
| `file_name` | letters, digits and `_`: `RACE_<abbreviation>_<track>` | required | the name of the `.cs` and the `.mis`, also in the head (`// FILENAME: ....cs`) |
| `track_name` | text, not spaces only | required | `$missionName`: the track's name as players read it, not the file name |
| `series` | `"Winston Cup"`, `"Busch"`, `"Seeker"`, `"Craftsman Tank"`, `"Goad/Talon"` | `"Winston Cup"` (the library's) | `$Series`, and `$SeriesAbbreviation` with it |
| `mission_creator` | text, not empty | the `author` | `$missionCreator` and `// TRACK CREATOR:`. Required when `author` holds `"` or `\` |
| `download_message` | text, not spaces only | none | added at the end of `$downloadMessage`, which each player who joins sees |
| `checkpoint1`, `checkpoint2` | `{"x", "y", "z", "rot"}`, each a decimal number **as text** | required | where a racer who dies is put back |
| `sounds` | a list: one sound, or one planet sound and one weather sound (below) | the hook left blank | `NashercOnMissionStart()` with `marsSounds();` etc., in the order given |
| `music` | track names, one or more, none twice | the hook left blank | `NashercOnMissionLoad()` with `cdAudioCycle(...)`: names as in section 5, in any case |

#### The series and the file name

The vehicles are named as the library's own list names them:

| `series` | abbreviation | vehicles the library allows |
|---|---|---|
| `"Winston Cup"` | `WC` | Emans, Goads, Talons and Seekers |
| `"Busch"` | `BSH` | Knight's Apocs (turbines) |
| `"Seeker"` | `SK` | Seekers (turbines and rockets) |
| `"Craftsman Tank"` | `TK` | Bolos, Preds and Disrupters (turbines) |
| `"Goad/Talon"` | `GT` | Goads and Talons |

- **Write the series exactly as listed.** The library compares the text. Any other name falls to its "Custom Series
  Restrictions".
- **The file name carries the abbreviation of its series,** in any case: `RACE_WC_Daytona`.

#### The checkpoints

A racer who dies is put back at checkpoint 1 once past it, and at checkpoint 2 once past both.

1. Copy the numbers from the mission editor: `x`, `y`, `z`, and `rot`, the rotation in degrees.
2. Write each as text: `"968.682"`, `"-114.6"`, `"76"`. The tool writes it exactly as given.
3. A number is an optional `-`, digits, and an optional `.` with digits. No exponent, no `+`, no comma.

#### The sounds

- **Planet sounds:** `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus`.
- **Weather sounds:** `avalanche`, `earthquake`, `meteor`, `storm`, `wind`.

<details>
<summary>Evidence and details: what the known maps write</summary>

- **`file_name`:** all 116 maps that run on the library are named with the abbreviation. The M.I.B. Map Pack readme:
  "The series is designated on the maps by a secondary prefix after "RACE"".
- **`track_name`:** `"Atlanta Motor Speedway"`; the library's comment is `//Track Name`. The library shows it in the
  game info and the welcome.
- **`series`:** the library's list runs from "1.  "Winston Cup" & "WC" //Allows Emans, Goads, Talons, & Seekers" to
  "5.  "Goad/Talon" & "GT" //Allows Goads & Talons". It compares `$Series == "Winston Cup"` and so on. One map of the
  packs writes `"Tank"`.
- **`download_message`:** the library says "The download message is used if you have any custom message you would like
  to add when a player joins the game". The message shows in the game info too. The tool always writes the line of 101
  of the 116 maps and of the library, which names `$missionCreator` and the M.I.B. Map Packs. A text you give is added
  after its last sentence, inside the same string, as `RACE_BSH_FartWay.cs` adds its remark. Every map's line reads
  `$missionCreator`.
- **Checkpoints:** "You always start at the last checkpoint you crossed". The library's `vehicle::onAdd()` calls
  `setPosition(%vehicleId, $checkpoint1x, $checkpoint1y, $checkpoint1z, $checkpoint1rot)`. The maps write rotations
  from -180 to 193.84.
- **`sounds`:** the sounds of the stock `missionStdLib.cs` (section 5, `planet_sound` and `weather_sound`). The maps
  call one (`RACE_WC_Atlanta.cs`: `temperateSounds();`) or two, always one planet sound and one weather sound, in
  either order: `RACE_WC_Martinsville.cs`: `temperateSounds(); stormSounds();`; `RACE_WC_Sewer.cs`:
  `earthquakeSounds(); titanSounds();`.
- **`music`:** written as given. The maps: `"CloudBurst", "NewTech", "Mechsoul"` (86 maps),
  `"CloudBurst", "Terror", "NewTech", "Mechsoul"` (20), `"Terror", "CloudBurst", "NewTech", "Mechsoul"` (10).

</details>

### Refusals

Besides those of section 6:

- `file_name` missing, with characters other than letters, digits and `_`, or not `RACE_<abbreviation>_` of its series
  followed by a track name;
- `track_name` missing, empty or spaces only;
- a `series` not one of the five (the case matters);
- `mission_creator` empty, or missing while `author` holds `"` or `\`;
- `"` or `\` in `track_name`, `mission_creator` or `download_message`; a `download_message` that is empty or spaces
  only;
- a checkpoint that is missing or not an object, or has a key other than `x`, `y`, `z`, `rot`;
- a coordinate that is missing, given as a JSON number, or not a decimal number written as text. The message names the
  place, never the value;
- `sounds` not a list of one or two; a sound unknown, in the wrong case or named twice; two planet sounds or two
  weather sounds;
- `music` empty, a track not plain text or named twice;
- any other key. There is no key for the number of laps: the library fixes 5.

<details>
<summary>Evidence and details: why not two planet sounds</summary>

No map pairs them. Every planet sound of `missionStdLib.cs` sets up its sound on the terrain, every weather sound on
`terrainPal`.

</details>

### Warnings

The script is still written.

- A track that the stock `cdAudioTracks.cs` does not register. It plays only on a server whose own copy of that file
  does (section 5).
- A planet whose sound function plays nothing (section 6). `temperate`, as in the example, is one.

### Not offered

- **The extras of single tracks,** such as teleporters or a turning gate. The hooks are in the script, blank, for you
  to fill.
- **A third checkpoint, or another number of laps.** The library has two checkpoints and counts 5 laps. A map sets
  neither.
- **How fast the pads work, and how long they wait** (`$healRate`, `$ammoRate`, `$padWaitTime`, `$zenWaitTime`). The
  `ZenAll` pads use fixed values of the game and read none of these.
- **The state of the race,** such as `$racing` or `$winner`. The library sets and changes it as the race runs.
- **The Phoenix maps and the older NASHERC maps.** They carry race code of their own.
- **A server config.** Make one with `server_config` (section 4). The settings are in the fold below.

<details>
<summary>Evidence and details: the server config, and what is not offered</summary>

- **A server config:** the packs' `Server_NASHERC_<abbreviation>.cs` are ordinary configs: 10 players, no time limit,
  the `RACE_` maps as stages, the series' allow lists in `setAllowedItems()`. A `server_config` (section 4) writes
  settings of the same kind with `"max_players": 10`, `"time_limit": 0`, `"custom_maps_ok": true`,
  `"items_form": "set_allowed_items"` and the series' ids.
- **The per-track extras** of the other 61 maps are teleport, kill and fall triggers, a turning gate, a comet, and
  `NashercSetExtraAllowedItems()` with a sensor ban. Each map wrote that code for itself, under the authors' own head
  "Extra Scripting for this track only / This is not needed to make a custom NASHERC RaceTrack".
- **Phoenix** (`RACE_<abbreviation>_Phoenix.cs`, 5 maps of about 2,900 lines) is a race of its own built on the
  library. It has five checkpoints placed at random at each mission, its own `vehicle::onAdd()`, and its own
  checkpoint and finish triggers. That is not a set of values.
- **Checkpoints and laps:** the library has the trigger classes `checkpoint1` and `checkpoint2` only, and counts 5
  laps in its `finishline` trigger.
- **`$healRate`, `$ammoRate`, `$padWaitTime`, `$zenWaitTime`:** the library sets them. But the `ZenAll` pads use
  `multiplayerStdLib.cs`'s fixed values and read none of them. No map sets them.
- **The race state** (`$racing`, `$countdown`, `$winner`, `$leader1` ...) and the start gates' ids are the library's
  own.
- **The older NASHERC maps:** about 60 `RACE_*.cs` of the earlier packs, each with the whole race in the map and only
  `exec("multiplayerStdLib.cs");`. That is one copy of the race code per map, not a set of values.

</details>

<details>
<summary>Evidence and details: where each form comes from</summary>

| form | source |
|---|---|
| `// FILENAME:`, `// TRACK CREATOR:`, `// Original NASHERC Racing script created by Com. Sentinal [M.I.B.].` | the head of every map (`RACE_WC_Atlanta.cs`) |
| `exec("multiplayerStdLib.cs"); exec("DMstdLib.cs"); exec("NASHERCstdLib.cs");` in that order | all 116 maps on the library |
| `$missionName = "..."; //Track Name`, `$Series = "...";  //Series name`, `$SeriesAbbreviation = "...";  //Series Abbreviation`, `$missionCreator = "...";` after the `exec()` lines, with the comments above them | `NASHERCstdLib.cs`'s own top-level lines, copied into every map (`RACE_WC_Atlanta.cs`) |
| `$downloadMessage = "You can download this & other missions made by " @ $missionCreator @ " ...";` | `NASHERCstdLib.cs`; 101 of the 116 maps |
| the same line with a text of the map's own after `cjb.net.` (`... cjb.net. <text>";`) | the 10 `FartWay` maps (see below); the library's comment ("if you have any custom message") |
| the two checkpoint blocks, four lines each with their comments | `NASHERCstdLib.cs`; every map (negative and decimal values: `RACE_WC_California.cs`, `-114.6`) |
| the track-building instructions (#1 to #5) and the section heads | `NASHERCstdLib.cs`, as every map copies them (`RACE_WC_Atlanta.cs`'s wording) |
| `function NashercOnMissionStart() { temperateSounds(); }` | every map; the sound functions are stock `missionStdLib.cs`'s |
| `function NashercOnMissionLoad() { cdAudioCycle(...); }` | every map |
| the 13 other hooks, `NashercPlayerOnAdd(%player)` ... `NashercPitRoadOnLeave(%trigger, %vehicleId)`, each with `//Blank function`, and the head "Extra optional functions (for advanced scripters)" | every map |
| a hook left blank (`//Blank function`) where no `sounds` or `music` is given | `NASHERCstdLib.cs`'s own `NashercOnMissionStart()` and `NashercOnMissionLoad()` |
| the head's lines on where to save the file and on `$Series` on a dedicated server | this tool's; the place from the NASHERC Racing Fan Pack readme |

- `RACE_BSH_FartWay.cs` writes `... cjb.net. And wuts with the sensors? I dunno you tell me =P";`.
- A literal `$downloadMessage = "...";` that leaves `$missionCreator` unread is in no map and not offered.
- The library defines each of the 13 hooks the same way, blank, and calls it at its event. So a blank copy changes
  nothing.

</details>
<!-- ==== kind nasherc_map: end ==== -->

<!-- ==== kind hunter_map: start ==== -->
## 20. `hunter_map`: Hunter and Team Hunter

**What it is.** The map script of a Hunter map. Every vehicle that dies drops a flag, and players score by carrying
flags through the Nexus in the middle of the map. The more flags a player carries, the more each is worth. Team Hunter
is the same with teams.

How the mode is played, and what its `.mis` must hold: [`mods/HUNTER.md`](mods/HUNTER.md).

### Words used here

- **Nexus:** the place in the middle of the map where flags are turned into points.
- **Greed mode:** a player cannot score with fewer than 5 flags.
- **Hoard mode:** near the end of a match with a time limit there is a period "when nobody can score".
- **Script class:** a word set on an object in the mission editor. It decides which function answers for it.
- **Pad:** the place where a powered-down vehicle is repaired or reloaded.
- **Head:** the comment lines at the top of the script.
- **Config:** the script a dedicated server is started with.

### What you need

1. **The library `HunterStdLib.cs`** by dun_Starscaper. It comes in `hunter.zip`.
2. **`TrigonometryStdLib.cs`,** version 2.1, by Com. Sentinal [M.I.B.]. The first library runs it, and `hunter.zip`
   does **not** hold it. It is in the M.I.B. Map Pack v6 and in `TrigonometryStdLib.zip`.
3. **The map file, `.mis`.** It is not made here. The head of your script quotes the library's own list of what it
   must hold.

Put the libraries into the game's `multiplayer` folder beside the map. Neither is included here. `hunter.zip` has no
folders, so you sort its files yourself ([`mods/HUNTER.md`](mods/HUNTER.md), "The files").

**Do not build on `HUNT_Broadside.mis`.** It has neither the `Nexus` nor the `Templates` group, so there are no flags
to drop and no place to score. Take the `.mis` of one of the other five maps as your model.

The whole game is in the library, `onMissionStart()` included. The map gives values and a few functions only.

<details>
<summary>Evidence and details: the two libraries</summary>

- The mode is dun_Starscaper's port of the Tribes 2 game type ("Game type imported from Tribes 2").
- `HunterStdLib.cs`: "Code by dun_Starscaper", "Last modified 08/13/2005". It has no version line, so the script's
  head names it by its first header line, "Hunter & Team Hunter".
- `hunter.zip` holds the library, six maps with their missions, two server configs (`Server_Hunt_FFA.cs`,
  `Server_Hunt_Team_Hoard.cs`) and `Hunter_Readme.txt`.
- The library's line 30 is `exec("trigonometryStdLib.cs");`. That is `TrigonometryStdLib.cs` "(version 2.1)". The same
  text with LF line ends is in cmd276's mapping tool kits. A copy without a version is in MIB_MapPack5.
- The script's head names both files, with the sha256 (a number worked out from the file, to compare copies by) of the
  copy the kind was built against.
- This section cites `HUNT_Broadside.cs` for the form of its script only, which is sound.

</details>

### Example

The spec:

```json
{"kind": "hunter_map", "author": "me", "mission_name": "HUNT_My_Map", "planet_sound": "pluto",
 "music": ["Purge", "Newtech", "SS4", "SS3"]}
```

gives, after the head:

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

Save it as `HUNT_My_Map.cs` beside `HUNT_My_Map.mis`. It is `HUNT_Fear_in_Isolation.cs` with another name.

### What the script holds

1. **The two mode switches** stand above the `exec()` lines, and are always written. A server keeps its globals from
   one mission to the next, so a map without them would play in the previous map's mode.
2. **`multiplayerStdLib.cs`, then `HunterStdLib.cs`.** Keep this order. The game's library defines
   `vehicle::onDestroyed` and `player::onRemove`, and run second it would replace Hunter's.
3. **`setDefaultMissionOptions()`** is for the Create Game screen. **A dedicated server does not run it:** there the
   config's `$server::TeamPlay` picks Hunter (false) or Team Hunter (true). For Team Hunter set the teams in the config
   too. The head says so.
4. **`onMissionLoad()`** starts the sounds and the music.

<details>
<summary>Evidence and details: the head, and the test vectors</summary>

- The head holds the four standard lines, where to save the script, the two libraries with their sha256, the dedicated
  server note and, with `pads`, that the `.mis` needs their triggers. Then come the library's own lines 14-16 and
  18-27, each block under `// HunterStdLib.cs says:`. They tell what the switches do and what the `.mis` must hold.
- Fixed, as in all six maps: `$server::TeamPlay = false;`, `$server::AllowDeathmatch = true;`,
  `$server::AllowTeamPlay = true;` and the order of the two `exec()` lines. On a dedicated server and
  `setDefaultMissionOptions()` see also section 5.
- The library sets each switch only when it is empty (`if($GreedEnabled == "")`).
- The test vectors (section 9) are `hu01`-`hu04` (builds: the required keys only, every key on retail 1.000, CR LF
  with two teams, the pads) and `hur01`-`hur07` (refusals).

</details>

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3):

| key | value | default | source and notes |
|---|---|---|---|
| `mission_name` | letters, digits and `_`, starting `HUNT_` (any case) with a name after it | required | `$missionName`, and the file name of the `.cs` and the `.mis` |
| `greed_enabled` | true/false | false | `$GreedEnabled`: greed mode |
| `hoard_enabled` | true/false | false | `$HoardEnabled`: hoard mode |
| `teams` | list of `red`, `blue`, `yellow`, `purple`, two or more | all four | the `$server::AllowTeam...` lines, for team play |
| `planet_sound` | `desert`, `europa`, `ice`, `mars`, `mercury`, `moon`, `pluto`, `temperate`, `titan`, `venus` | required | `temperateSounds();` etc., in `onMissionLoad()` |
| `music` | list of track names, one or more | required | `cdAudioCycle(...)` in `onMissionLoad()`: names as in section 5, in any case |
| `pads` | `{"heal_rate", "ammo_rate", "pad_wait_time", "zen_wait_time"}`, all four, each 0-999999 | not written | see "Pads that repair and reload" below |

- **The library shows `mission_name`** in the rules text of the Game Info tab.
- **Greed and hoard mode:** a server config can overrule the map, with `$server::GreedMode` and `$server::HoardMode`.
- **Hoard mode** lasts from 600 to 240 seconds before the end of the match.
- **With fewer than four teams** the `$server::disableTeam...` lines are written too, each the opposite of its
  `AllowTeam` line.

<details>
<summary>Evidence and details: what the known maps write</summary>

- **`mission_name`:** every map of `hunter.zip` and both its configs use the prefix, and the tool keeps it.
- **`greed_enabled`:** the number of flags is `$GreedAmt` (5). All six maps write both switches before the `exec()`
  lines. That the config's `$server::GreedMode` overrides is the library's own comment, quoted in the head.
- **`hoard_enabled`:** "when nobody can score" is the library's rules text. The period is `$HoardStart` = 600 to
  `$HoardEnd` = 240 seconds before the end. `$server::HoardMode`: "Force all maps to be played in hoard mode, ignoring
  their settings" (`Server_Hunt_Team_Hoard.cs`).
- **`teams`:** every Hunter map lets the Create Game menu offer team play (`AllowTeamPlay = true`). Four maps allow
  four teams, two allow two: `HUNT_Broadside.cs` red and blue, `HUNT_Circular_Logic.cs` blue and purple. Three are
  accepted; no Hunter map has three. The `disableTeam...` lines come with `HUNT_Broadside.cs`'s two comments.
- **`planet_sound`:** the stock `missionStdLib.cs` functions. Every Hunter map calls one in `onMissionLoad()`
  (temperate 2, titan 2, pluto 1, ice 1), since the library has its own `onMissionStart()`. The stock maps call them
  in `onMissionStart()`.
- **`music`:** the Hunter maps name 3 or 4 tracks. The names are those of the stock `cdAudioTracks.cs`, as for
  `map_script`.

</details>

### Pads that repair and reload

`pads` writes four values and six pad functions, for three kinds of pad. **Your `.mis` needs triggers of these script
classes,** or the functions are never called:

| script class | what the pad does |
|---|---|
| `ZenHeal` | repairs |
| `ZenAmmo` | reloads |
| `ZenAll` | both |

The four values:

- **`heal_rate`** and **`ammo_rate`:** how much a pad repairs or reloads at each tick, one of the small steps in which
  it works.
- **`pad_wait_time`:** the seconds until a pad works again. This holds for all three pads, `ZenAll` too.
- **`zen_wait_time`:** none of these three pads reads it. It is the recharge time that the library's rules text shows
  on the Game Info tab, and the one that the stock pads in team colours use (`YellowZen`, `BlueZen`, `RedZen`,
  `PurpleZen`).

**The Game Info tab can show an older `zen_wait_time`.** The library makes its rules text when it is run, with the
value from before. It makes the text again when a player joins an empty server.

<details>
<summary>Evidence and details: the pads</summary>

- The values of `HUNT_Heavens_Peak.cs` are 100, 3, 45 and 90, in the order of the key. The tool writes that map's
  comments too, and the six pad functions it copies from stock `DM_Heavens_Peak.cs`. With `pads` the script's head
  says that the `.mis` needs the triggers.
- `HUNT_Heavens_Peak.mis` itself has no trigger of the three classes. Its pads are the coloured ones (`RedZen`,
  `YellowZen`, `BlueHeal`, `BlueAmmo`, `PurpleHeal`, `PurpleAmmo`).
- `$zenWaitTime` is read by the coloured team Zen pads of the stock `multiplayerStdLib.cs`.
- The values are written after the two `exec()` lines, because the stock `multiplayerStdLib.cs` sets
  `$padWaitTime = 40;` and `$zenWaitTime = 70;` when it is run (1.004 lines 701-702). `HUNT_Heavens_Peak.cs` and
  `HUNT_Cold_Titan_Night.cs` set 45 and 90 above the `exec()` lines, so they run with 40 and 70.

</details>

### Refusals

- `mission_name`, `planet_sound` or `music` missing;
- a name with characters other than letters, digits and `_`, not starting `HUNT_`, or `HUNT_` with nothing after it;
- `greed_enabled` or `hoard_enabled` neither true nor false;
- fewer than two teams, a colour twice or unknown. Every Hunter map may be played as Team Hunter;
- an unknown sound, a track that is not plain text, an empty `music`;
- `pads` not an object, a pad value missing, not whole or out of range, an unknown pad key;
- a key of another kind (`game_type`, `weather_sound`, `disable_teams`, ...).

<details>
<summary>Evidence and details: why two teams</summary>

`DM_Template.cs`: "All TDM's must include at least 2 teams".

</details>

### Warnings

The script is still written. Both warnings are the ones of `map_script`:

- a track that the stock `cdAudioTracks.cs` does not register. It plays only on a server whose own copy of that file
  does (section 5);
- a planet whose sound function plays nothing (section 6). `pluto`, as in the example, is one.

### Not offered

- **The numbers of the game,** such as `$HoardAmt` or `$GreedAmt`. They are set in the library, at its top. Written
  above the library's `exec()` line they would be overwritten.
- **The detection of stealth, `$stealthDetect`.** The library's switch has no effect as written.
- **A weather sound,** and the middle of the overhead map. No Hunter map has a weather sound.
- **The special code of three known maps,** such as pads that capture turrets. It is made for each map alone.
- **An `onMissionStart()`** or any other callback the library defines. **If you add one by hand, it replaces the
  library's.**

<details>
<summary>Evidence and details: what is not offered</summary>

- **The library's own values** are `$HoardAmt`, `$YardSize`, `$YardTime`, `$GreedAmt`, `$HoardStart`, `$HoardEnd`,
  `$KillPts`, the `$Camp...` values and the sound names. No Hunter map sets them. `Hunter_Readme.txt` says they are
  "located at the top of HunterStdLib.cs ... feel free to fiddle", i.e. in the library. The library sets each one when
  it is run.
- **`$stealthDetect`** is the library's switch for M.I.B. stealth detection. Its two tests read `%player`, which those
  functions never set (lines 59 and 84).
- **`$server::HudMapViewOffsetX/Y`:** `HUNT_Heavens_Peak.cs`'s map offset is that of its stock terrain
  (`DM_Heavens_Peak.cs`), a value per terrain.
- **The code of the other three maps** is for their terrains, or changes the game; it is custom per map.
  `HUNT_Cold_Titan_Night.cs` has its own `setNexus()` and the stock map's turret code. `HUNT_Circular_Logic.cs` has
  pads that capture turrets. `HUNT_Requiem_for_Gen_Lanz.cs` has its own rules text and the stock map's transporters
  and balls.
- **The callbacks the library defines:** `player::onAdd`, `vehicle::onAdd`, `vehicle::onDestroyed`, `onMissionEnd`,
  `initScoreBoard`, `setRules`, `setNexus`, ...

</details>

<details>
<summary>Evidence and details: where each form comes from</summary>

| form | source |
|---|---|
| `$missionName = "HUNT_...";` | all six Hunter maps (dun_Starscaper) |
| `$GreedEnabled = false;      //Whether game run under greed mode` and the `$HoardEnabled` line, before the `exec()` lines | all six Hunter maps (`HUNT_Broadside.cs`) |
| `exec("multiplayerStdLib.cs");` `exec("HunterStdLib.cs");` | all six Hunter maps |
| `setDefaultMissionOptions()` with `TeamPlay = false`, `AllowDeathmatch = true`, `AllowTeamPlay = true` and the four `AllowTeam...` lines | all six Hunter maps |
| `// what can the client choose for a team` and `// what can the server admin choose for available teams` with the `disableTeam...` lines | `HUNT_Broadside.cs` (red and blue), `HUNT_Circular_Logic.cs` (blue and purple) |
| `function onMissionLoad() { <planet>Sounds(); cdAudioCycle(...); }` | five of the six Hunter maps in this order (`HUNT_Broadside.cs`, `HUNT_Fear_in_Isolation.cs`); `HUNT_Heavens_Peak.cs` puts the music first |
| `$healRate = 100;            //Amount of healing per pad tick` and the three other pad lines | `HUNT_Heavens_Peak.cs` lines 8-11 (also `HUNT_Cold_Titan_Night.cs`), moved below the `exec()` lines (see "the pads" above) |
| the six `ZenHeal`/`ZenAmmo`/`ZenAll` `::trigger::onEnter` and `onContact` functions | `HUNT_Heavens_Peak.cs`, copied from stock `DM_Heavens_Peak.cs` (Chupie Doll & Youth in Asia) |
| the lines under `// HunterStdLib.cs says:` | `HunterStdLib.cs` lines 14-16 and 18-27, quoted whole |
| the other head lines (what to save, the libraries, the dedicated server note, with `pads` the line on the triggers) | this tool's |

</details>
<!-- ==== kind hunter_map: end ==== -->

<!-- ==== kind campaign_definition: start ==== -->
## 21. `campaign_definition`: a single-player campaign's definition file

**What it is.** `campaign.cs`, the file that defines a single-player campaign. It says which mission comes first, on
what date the campaign starts, who the player is, and which films play. It is not a mission. Each mission is a file of
its own; `campaign_mission` writes its frame (section 24).

To make all files of a campaign at once, use `campaign_folder` (section 25).

### Words used here

- **Campaign folder:** the folder of one campaign, `campaign\<Folder>\` in the game's folder.
- **Block:** a list of values between `{` and `};` with a name in front, here `Campaign campaignInfo`.
- **Field:** one value of a block, such as `curMission`.
- **Inventory script:** the script with the stores that the planets hold for the player.
- **Tag:** here a name with `*` in front, such as `*IDSTR_TEAM_YELLOW`, that stands for a text kept in another file.
- **Head:** the comment lines at the top of the script.

### What you need

No community library. You need:

1. **A campaign folder,** `campaign\<Folder>\`, with `campaign.cs` in it. The NEW GAME screen lists a campaign by the
   name of its **folder**, not by the `name` in the file.
2. **The missions,** in the same folder: each is `<name>.cs` with `<name>.mis`. Your file names the first one
   (`cur_mission`). Each next one is named by the `nextMission` field in the `MissionBriefInfo` block of the mission
   before it.
3. **A pilot script and an inventory script.** Without your own the file uses those of the game's Human campaign.
   Every install has them.

<details>
<summary>Evidence and details: the folder and the files</summary>

- The stock campaigns are `campaign\Human\` and `campaign\Cybrid (Advanced)\`. dun_Starscaper's Post-Prometheus
  installs as `campaign\Post-Prometheus\`.
- The campaign list names a campaign by its folder, not by the block's `name` [R, retail 1.000].
- The game wants exactly one `Campaign` object in the file; the tool writes one. With none, the exe makes
  `Campaign campaignInfo { usePlanetInv = true; };`.
- The missions lie beside the file as in the stock folders.
- The default pilot and inventory scripts, `DatPilot_hu.cs` and `hu_planet_init.cs`, are in every install's
  `scripts.vol`.

</details>

### Example

The spec:

```
{"kind": "campaign_definition", "author": "me", "name": "My Campaign", "cur_mission": "mc1", "cur_date": 28300101}
```

gives, after the head:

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

Save it as `campaign.cs` in the campaign folder.

Every value you leave out, the films apart, is that of the stock Human campaign, whatever race the player has.

### What the script holds

1. **The block** with the campaign's values.
2. **The pilot script:** one `exec()` line below the block.
3. **The inventory script:** one `exec()` line inside `campaignInitInventories()`.

Above them the script has a note on where the file goes, and Dynamix's own comments that explain each field.

**The game's pilot and inventory scripts are written for the game's own missions.** A campaign that uses them gets the
stock pilots, and the stock planets' inventories.

<details>
<summary>Evidence and details: the form</summary>

The five campaigns known are the same three forms with values: the stock Human and Cybrid (Advanced) campaigns;
Post-Prometheus by dun_Starscaper; Haunts and Traces of the Ghost SS Expansion by Mercurial and ShatteredStar. So are
the community's edited copies of the stock files (the mod loaders' copies add logic; see "Not offered"). The tool
writes them in the stock layout:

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

- Above it stand the four head lines, the note, and the comment block that both stock files carry over the block (each
  field with Dynamix's description of it).
- Traces keeps the stock pilot file and runs its own inventory file.
- The two builds of the game, 1.000 and 1.004, take the same file.

</details>

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). `exe` changes nothing here.

| key | value | default | writes, and the source |
|---|---|---|---|
| `name` | text, printable ASCII, no `"` or `\` | required (its text may be empty, with a warning) | `name = "...";` |
| `use_planet_inv` | true/false | true | `usePlanetInv = true;` `false`: endless components |
| `scan_x` | a file name ending `.ddb`, with `\` between folders, or empty | `"scanX.ddb"` | `scanX = "...";` the news file |
| `flush_old_news` | true/false | false | `scanXFlush();` and `encyclopediaFlush();` above the block |
| `encyclopedia` | as `scan_x` | `"encyclopedia.ddb"` | `encyclopedia = "...";` the War Timeline's file |
| `cur_mission` | letters, digits and `_` | required | `curMission = "...";` the first mission's file, no ending |
| `cur_date` | whole number, 0 to 99999999 | required | `curDate = ...;` the date at the start |
| `player_team` | `yellow`, `blue`, `red`, `purple` | `yellow` | `playerTeam = *IDSTR_TEAM_YELLOW;` |
| `player_race` | `human_imperial`, `human_rebel`, `cybrid` | `human_rebel` | `playerRace = *IDSTR_RACE_HUMAN_REBEL;` |
| `tech_level` | whole number, 1 to 10 | 3 | `techLevel = 3;` |
| `cinematic_rec` | a file name alone ending `.rec`, or empty | `""` | `cinematicRec = "...";` a scene the game plays |
| `cinematic_smk` | a file name alone ending `.smk`, or empty | not written | `cinematicSmk = "...";` a film |
| `campaign_end_smk` | a file name alone ending `.smk`, or empty | `""` | `campaignEndSmk = "...";` the film at the end |
| `pilot_file` | a file name ending `.cs`, with `\` between folders | `"DatPilot_hu.cs"` | `exec("...");` after the block |
| `inventory_file` | as `pilot_file` | `"hu_planet_init.cs"` | `exec("...");` in the function |

#### File names with folders

- **A name with folders** starts at the game's folder: `campaign\My Campaign\my_pilots.cs`. The tool writes each `\`
  doubled in the script. In the JSON file you write it twice too, as in every JSON text.
- **The folder above (`..`)** is refused.
- **A bare name** is looked up as the stock names are.

**News of your own.** If your campaign has news or a War Timeline of its own, do not leave `scan_x` and `encyclopedia`
at their defaults: write the folder too. Section 22 says why.

<details>
<summary>Evidence and details: names and files of the known campaigns</summary>

- **`name`:** "string: name of the campaign" (the stock head). It is written as plain text, as Post-Prometheus does
  (`name = "Post-Prometheus (Alliance)";`). The stock campaigns name a string tag (`*IDCMP_NAME_HUMAN`), which needs a
  strings file (see "Not offered"). Empty is the stock training folder's form (`name = "";`).
- **`use_planet_inv`:** "bool: otherwise, infinite amounts of all components". All five campaigns write `true`; the
  stock training folder's `campaign.cs` writes `false`.
- **`scan_x`:** "string: scanX file to use", the compiled news file. The ending may be in any case. Stock,
  Post-Prometheus and Traces write `"scanX.ddb"`. Haunts writes a path, `"campaign\\haunts\\scanX.ddb"`. The NOVA
  client pack's copy of the stock Human file (PlagueDog) writes `".\\campaign\\Human\\scanX.ddb"`. Empty is the
  training folder's form (`scanX = "";`); every campaign names its file.
- **`encyclopedia`:** "string: encyclopedia to use". Haunts: `"campaign\\haunts\\encyclopedia.ddb"`. Training:
  `encyclopedia = "";`.
- **`cur_mission`:** "string: mission to start on the campaign". Stock `"ha0"`, `"CA0"`; Post-Prometheus `"aa1"`;
  Haunts `"GL0"`; Traces `"TA0"`.
- **`pilot_file`:** stock `DatPilot_hu.cs` (Human; Traces too), `DatPilot_cy.cs` (Cybrid); Post-Prometheus
  `exec("campaign\\Post-Prometheus\\DatPilot_pp.cs");`.
- **`inventory_file`:** stock `hu_planet_init.cs`, `cy_planet_init.cs`; Post-Prometheus
  `campaign\\Post-Prometheus\\pp_planet_init.cs`; Traces `QSS_Traces_inventory.cs`.
- **Folders:** a leading `.\` is accepted too, as the NOVA copy has it. No campaign of the corpus (the collection of
  known scripts) names the folder above.

</details>

#### The date

Write it without a point. How many digits it has depends on the player:

| player | digits | the stock campaign starts at |
|---|---|---|
| human | 8; the point is shown after the 4th | `28281002` |
| Cybrid | 7; the point is shown after the 3rd | `3583860` |

<details>
<summary>Evidence and details: the date</summary>

- Dynamix's two `scanX.cs` files say it of the news dates. Human: "use 8-digt number for the date. A decimal will be
  automatically placed into the date after the 4th digit". Cybrid (Advanced): "use 7-digit number for the date. A
  decimal will be automatically placed into the date after the 3rd digit".
- Dynamix's December 1998 Players Council copy of the Human file wrote the date with the point, `2828.1002`.
- The upper bound is 8 digits. The lower bound 0, and whole numbers only (training writes `9999.0`), are the tool's
  own choice.

</details>

#### Team, race and tech level

- **Team:** all known campaigns use yellow, and their missions are written for it. Another team is written with a
  warning.
- **Race:** for `cybrid` name the Cybrid files too: `"pilot_file": "DatPilot_cy.cs"` and
  `"inventory_file": "cy_planet_init.cs"`. The defaults stay the Human ones, and the tool warns.
- **Tech level:** how advanced the parts are that the player can have at the start. Both stock campaigns start at 3,
  and their rewards raise it step by step to 10.

<details>
<summary>Evidence and details: team, race and tech level</summary>

- **`player_team`:** "string: team of the player", the four tags the stock head lists. Stock missions:
  `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED);`. Post-Prometheus's library: "Thumper functions assume Yellow Team
  is friendly".
- **`player_race`:** "string: race of player", the three tags the stock head lists. Stock Human writes `HUMAN_REBEL`,
  Cybrid (Advanced) `CYBRID`, Post-Prometheus and Traces `HUMAN_IMPERIAL`. The stock Cybrid (Advanced) campaign runs
  `DatPilot_cy.cs` and `cy_planet_init.cs`.
- **`tech_level`:** "int: current tech level access for the player". Stock `missionStdLib.cs`'s rewards raise it
  (`campaignInfo.techlevel=10;`), and the stock components' tech levels go up to 10. Post-Prometheus starts at 9,
  Haunts at 10, Traces at 5. The lower bound 1 is the tool's own choice.

</details>

#### The films

There are three keys: `cinematic_rec` (a scene that the game itself plays), `cinematic_smk` and `campaign_end_smk`
(films). Each takes a file name alone, without a folder and without a space. To use a scene of the game's own
campaigns, see section 25.

**A campaign that ends without a film (`campaign_end_smk` empty) can leave its news in the game's memory:** see the
next heading.

<details>
<summary>Evidence and details: the films</summary>

- **`cinematic_rec`:** "`string: in game <*.rec> cinematic to be played`". Stock `"cinHA.rec"`, `"cinCA.rec"`. Empty
  is Traces' form (`cinematicRec = "";`).
- **`cinematic_smk`:** "`string: in game <*.smk> cinematic to be played`". No shipped campaign writes it. Dynamix's
  1998 Players Council copies of the Human `campaign.cs` do (`cinematicSmk = "mission1.smk";`, later `"mission.smk"`),
  and the stock training folder's writes `cinematicSmk = "";`.
- **`campaign_end_smk`:** "`string: in game <*.smk> cinematic to be played at campaign end`". Stock
  `"human_finale.smk"`, `"cybrid_finale.smk"`. Empty is Post-Prometheus's form.

</details>

### The news of another campaign

(By reading, not by a test.) A campaign's news and timeline can stay in the game's memory. That happens in two cases:

- the campaign ends without a film (`campaign_end_smk` empty, the default);
- the player goes to the main menu from the debriefing (the screen after a mission).

A campaign started after it in the same session then shows that news instead of its own.

With `"flush_old_news": true` the script clears the memory first. **This is a proposal: no known `campaign.cs` has the
two lines.** They do not help a saved game, since loading one does not run `campaign.cs`.

The key is new in version 1.3.

### Refusals

- `name`, `cur_mission` or `cur_date` missing;
- a key the block does not have. `nextMission` is one: the next mission is named in each mission's `MissionBriefInfo`
  block;
- text that is not printable ASCII on one line, or holds `"` (and `\` outside the file keys);
- a `cur_mission` that is empty, ends in `.cs` or `.mis`, or has characters other than letters, digits and `_`;
- `cur_date` not a whole number from 0 to 99999999; `tech_level` not from 1 to 10;
- a team or race not in the lists, or in the wrong case; `use_planet_inv` or `flush_old_news` not true or false;
- an empty `pilot_file` or `inventory_file`, since `exec()` runs the file it names.
  `scan_x`, `encyclopedia` and the films may be empty.

**A file name** is refused when it:

- does not end with its suffix (`.ddb`, `.rec`, `.smk`, `.cs`), or is only the suffix;
- holds `/`, or another character than letters, digits, space and `_ . - ( )`;
- has two `\` in a row (the tool doubles each one itself), or starts or ends with `\` or a space;
- has a name between `\` that is empty, starts or ends with a space, or is `..` (or `.` past the first);
- has a folder or a space in it, in one of the three film keys.

### Warnings

The script is still written.

- An empty or all-space `name`.
- An empty `scan_x` or `encyclopedia`. Only the training folder's `campaign.cs` writes them so.
- A `cur_date` of fewer than 7 digits.
- A `player_team` other than yellow.
- `player_race` `cybrid` with the Human pilot or inventory file.

### Not offered

- **Finished missions.** `campaign_mission` (section 24) writes a mission's briefing, objectives and fixed functions.
  The rest of every known campaign mission is code of its own.
- **A name by string tag** (`name = *IDCMP_NAME_HUMAN;`). It shows as blank text unless a strings file that the game
  loads defines it, and this tool writes no strings file. Plain text works, as Post-Prometheus shows.
- **Other races,** such as Haunts' `*IDSTR_RACE_HUMAN_GHOST`. That expansion's strings define it, not the game.
- **The training folder's `campaign.cs`.** It is for the game's own `training\` folder only.
- **The mod loaders' `campaign.cs`.** Those hold logic of their own, not values.
- **The news and the timeline themselves.** They are kinds of their own: `campaign_news` (section 22) and
  `campaign_timeline` (section 23).
- **The pilot and inventory scripts.** A campaign may ship its own.

<details>
<summary>Evidence and details: what is not offered</summary>

- **The 35 stock missions:** each sets its actors up in its own `onSPClientInit()` (14 to 75 more functions, 317 to
  1385 lines, paths into its own `.mis`) and ends through a function of its own. Stock `win()` is called by none of
  them but `HE2.cs`.
- **Post-Prometheus's missions** start in their own `onMissionStart()` on top of its library.
- **The Ghost SS Expansion's missions** give their own sequence functions and replace the library's callbacks. That
  expansion's library does turn "destroy N of these" into a value (`$Sim::count1goal = 4;` and `.DFlag = "count1"` on
  each target). But it needs the whole expansion around it, so it is of no use to a campaign on a stock install.
- **The training folder's file** is a `Campaign` block with empty values and one `TrainingMission` block per lesson.
- **The mod loaders' files:** community packs pick a `Campaign` block per language in a loop over the loaded mods, or
  call a mod loader's function after the pilot file.
- **The news files:** `scanX` and `encyclopedia` name compiled `.ddb` files, which the scripts of sections 22 and 23
  make in the game. Post-Prometheus ships only the `.ddb`.
- **Pilots and inventories** of a campaign's own: `DatPilot_pp.cs`, `pp_planet_init.cs`. Their forms are data blocks
  and the inventory commands.

</details>

<details>
<summary>Evidence and details: where each form comes from</summary>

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

</details>
<!-- ==== kind campaign_definition: end ==== -->

<!-- ==== kind campaign_news: start ==== -->
## 22. `campaign_news`: a campaign's news

**What it is.** The file `scanX.cs` of a single-player campaign. It holds the news the player reads between the
missions. The game has a file like it for each of its own two campaigns.

**When you need it.** When your campaign should have news. If you make all files of the campaign at once with
`campaign_folder` (section 25), write the news there: it takes the same items.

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

**Make one `.ddb` file in each start of the game, never two.** A second one may come out wrong or stop the game: after the
first, the game still looks for entries it has already thrown away (by reading, not by a test). The same goes for the
files of another campaign.

#### The line in `campaign.cs`

The campaign's `campaign.cs` names the `.ddb` file. In `campaign_definition` (section 21) that is the key `scan_x`.
**Write it with the folder:**

`"scan_x": "campaign\\My Campaign\\scanX.ddb"`

Do not leave it at the default, the name alone. An install's search path is the list of folders in which the game looks
for its files. Where it lists the game's own campaign folders, the name alone may open the news of the Human campaign.
(By reading, not by a test. The community campaign Haunts writes its folder too.)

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

**Do not repeat the sender's line in `text`.** The tool writes it: see `signed`. A text copied from one of Dynamix's
files has it already, so take it out, or write `"signed": ""`.

### The date

Write the year and four digits more, without the point. Campaigns with a human player use 8 digits: `28300105` is shown
as `2830.0105`. Campaigns with a Cybrid player use 7: `3583858` is shown as `358.3858`.

#### Which news a player sees

By reading, not by a test:

- **The OmniWeb's list** holds everything dated up to the campaign's present date. It opens at the last date the
  player saw; the older news stands above.
- **The ticker** shows only what is new: from the last date up to the present one.

The present date is the campaign's start date (`cur_date`, section 21) before the first mission. After each mission it
is the date that mission ended on (`dateOnMissionEnd` in its script).

**So date the news for mission 3 between the end of mission 1 and the end of mission 2.** Both ends count: an item dated
on the very day mission 1 ends is in the ticker twice, before mission 2 and before mission 3.

**Date at least one item at or before the campaign's start.** With none, the game looks for an entry in front of the
list (by reading, not by a test). Every known campaign has some.

This kind does not know the start date and cannot check it. `campaign_folder` (section 25) does, and it checks the digits
of the dates too.

### The 16 sources

The source says who sends the news. The game has a name and a pair of pictures for each; how it picks the picture is
not known.

The last column is the first line the tool writes when `signed` is left out. It is the one Dynamix's two news files write
most for that source.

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

#### When the first line does not fit

- **`police` names Mars.** For another place write your own, such as `"signed": "IMPERIAL POLICE (Titan):"`.
- In the Human campaign Cybrid news often opens with `<cybrid transmission>:` instead.
- The stock Cybrid campaign starts each text with two spaces after that first line. Put them into `text` if you want them.

### Refusals

The tool names the fault and writes nothing.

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
- **Senders of your own.** dun_Starscaper tried three for the community campaign Post-Prometheus and noted
  "dont work yet" in the file.
- **The `.ddb` file itself.** Only the game makes it.
- **Notes between the blocks**, such as Dynamix's `//HA1 entries`. The spec does not know your missions.

<details>
<summary>Evidence: where each form comes from, the longest texts, equal dates, names of the blocks</summary>

Read for this kind: 12 news files with 1200 blocks. They are the two stock ones, five of Dynamix's 1998/99 copies, the
French and German sets, and Maestro's news of Traces. Every block has the same four fields in the same order.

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
- Names: no name may stand twice in one file, and the game refuses a name in the timeline that the news has used. The
  tool counts them up itself, `aa1`, `aa2` and so on. The timeline's start with `cc`, as in the stock Cybrid campaign,
  so the two files never share a name.
- Which news is shown when: a reading of the engine, and the stock files are grouped the same way ("HA1 entries - after
  2828.1002, before 2828.1131"). It was not tested by a run made for it.
- News dated at or before the campaign's start: 12 in stock Human, 13 in stock Cybrid, 42 in Post-Prometheus, 24 in
  Traces.

</details>
<!-- ==== kind campaign_news: end ==== -->

<!-- ==== kind campaign_timeline: start ==== -->
## 23. `campaign_timeline`: a campaign's War Timeline

**What it is.** The file `encyclopedia.cs` of a single-player campaign. It holds the events of the War Timeline: the
history the player reads on the OmniWeb screen, behind the War Timeline button.

**When you need it.** When your campaign should have a history of its own. If you make all files of the campaign at once
with `campaign_folder` (section 25), write the events there.

It is the twin of `campaign_news` (section 22): the same folder, the same dates, the same way into the game. Read section
22 first; its words are used here too.

This kind is new in version 1.3. What it writes was not run in the game.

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

Like those steps, it is a proposal and was not tried. **Start the game afresh for each of the two files,** for the reason
section 22 gives.

In `campaign_definition` (section 21) the key `encyclopedia` names the `.ddb` file. Write it with the folder, for the
reason section 22 gives:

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

**Date at least one event at or before the campaign's start,** for the reason section 22 gives.

### Refusals

As in section 22 for the folder, the dates, unknown keys and texts that are empty or not plain. Besides:

| refused | why |
|---|---|
| no `events`, an empty list, an event without `date`, `title` or `text` | each is needed |
| a line break in `title` | a title is one line; one title of the stock files has a break, all others have none |
| a title over 142 characters, a text over 1069 (each `<` counts as two) | the longest that ever shipped; the game's own limit is not known |

### Warnings

The script is still written.

- The folder's name is over 17 characters, a date has fewer than 7 digits, dates of 7 and of 8 digits stand in one
  list, or two events have the same date: as in section 22. The oldest events of the stock Cybrid campaign do have
  such short dates (`0008870`).
- A title over 108 characters. No English title that shipped is longer.
- A text over 857 characters. No event of the stock campaigns is longer.
- More than 237 events. The largest file that shipped, the stock Human one, has 237.

### Not offered

- **Accented letters and tabs**, as in section 22.
- **Layout commands** in the text (fonts, colours). No known timeline uses one.

<details>
<summary>Evidence: where each form comes from, single and doubled signs in the stock files, the longest texts</summary>

Read for this kind: 11 timeline files with 1261 blocks. They are the two stock ones, four of Dynamix's 1998 and 1999
copies, the French and German sets, and ShatteredStar's timeline of Haunts.

| form | source |
|---|---|
| the block, its three fields and their order, a tab before `timelineTxt` and `date` | stock `campaign\Human\encyclopedia.cs` |
| the names `cc1`, `cc2`, ... | stock `campaign\Cybrid (Advanced)\encyclopedia.cs` |
| three tabs and `@ "` before each further piece, in a title too | the same two files |
| `<<` for `<` in the text | stock `campaign\Cybrid (Advanced)\encyclopedia.cs`, 37 times; its titles have one `<` |
| `encyclopediaWrite("campaign\\<Folder>\\Encyclopedia.ddb");` | the last line of stock `campaign\Human\encyclopedia.cs` |

The stock Human file has `<<` once too (`<<units>`). It also has one single `<`, in the event `bb208`, and the German
Human file has several. They look like slips.

Events dated at or before the campaign's start: the stock Human campaign has 100, the Cybrid one 44.

The longest title of 142 characters is in the French Cybrid file. The longest text of 1069 is in the `.ddb`
file of dun_Starscaper's Post-Prometheus.

</details>
<!-- ==== kind campaign_timeline: end ==== -->

<!-- ==== kind campaign_mission: start ==== -->
## 24. `campaign_mission`: a mission of a campaign, for you to finish

**What it is.** The script of one mission of a single-player campaign: `<name>.cs`, beside the map file `<name>.mis`.

**When you need it.** For each mission of a campaign of your own. Several missions at once: `campaign_folder` (section
25). Its missions take the same keys, except `next_mission`.

**It is no finished mission.** The tool writes what is the same in every mission: the briefing, the objectives and a few
fixed functions. When you ask, it writes three things more:

- a group that has to be destroyed (`destroy`);
- a group that goes along a path (`patrols`);
- the first nav marker (`first_nav`).

Everything else is your own code, and the file has a marked place for it.

No mission it wrote was run in the game.

### Words used here

| word | what it means |
|---|---|
| `.mis` file | the map file of a mission: the ground and every object on it. You make it in the game's mission editor |
| objective | one line of the player's list of tasks. A primary one decides the mission, a secondary one does not |
| debriefing | the screen after the mission: won or lost |
| nav marker | a named point of the map that the player can be shown the way to |
| group | objects that stand together under one name in the `.mis`, like files in a folder |
| drop point | a place of the `.mis` where the player's vehicle can start |
| path | the place of an object in the tree of the `.mis`, such as `MissionGroup/NavPoints/NavAlpha` |
| `$playerId` | the vehicle ID of the player's vehicle: the number your code uses for it |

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
4. Call `win();` where the player has won. **Call it once.** Each call gives the rewards again. A trigger that is entered
   twice, or a check that repeats, must not call it a second time.

**Do not write a function again that the file already has.** The game keeps only the last one, so yours would silently
replace the tool's.

#### What the `.mis` needs

Counted over Dynamix's 35 campaign missions:

- a drop point, where the player starts. Each mission has one, and 31 have exactly one;
- at least one nav marker;
- every enemy and every friend, placed in the mission editor;
- **no** vehicle for the player, and no group named `PlayerSquad`. No stock mission has either: the game makes both when
  the player drops in.

#### A function that calls `win()`

This is from a hidden duel in Dynamix's `HE2.cs`, the only stock script that calls `win()`:

```
function DrAwkward::vehicle::onDestroyed(%destroyed, %destroyer)
{
    if(%destroyer == $playerId)
        win();
}
```

The word before `::vehicle` is the vehicle's script class. It is a field of the vehicle, and you fill it in in the mission
editor. This function wins only when the player destroys that vehicle, not when a squad mate does.

### Won or lost

By reading, not by a test:

**The primary objectives decide.** The mission is won when each of them is completed at the end. It is lost when one
is still active, or failed. One that stands on `ignore` does not count, and neither does a secondary one.

- **Won:** `win();` completes every objective, gives the rewards and ends the mission three seconds later.
- **Lost:** your code sets a primary objective to failed, then calls `forceToDebrief();`. So do Dynamix's missions
  (`HB4.CS`):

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
| `first_nav` | the path of the nav marker the player is shown first, 200 characters at most; below | none |
| `patrols` | a list of groups that go along a path, below | none |
| `own_code` | where your own code stands, below | the marked place at the end of the script |
| `mis_made` | `true`: another tool makes the `.mis` from the same project file. It changes only the `readme.txt` of `campaign_folder` | `false` |
| `media` | the picture (`.bmp`) or the film (`.smk`) of the briefing | `""` |
| `sound_vol` | the mission's own sound volume (`.vol`) | `""` |
| `success_wav` | the sound of the won debriefing (`.wav`), inside that volume | `""` |
| `end_cinematic_rec`, `end_cinematic_smk` | the recorded scene (`.rec`) and the film (`.smk`) that open the next chapter | not written |

**`first_nav`:** two seconds after the start the player is shown the way to that marker. Without the key they see no label
until they press N.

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

The first objective is `missionObjective1` in the script, the second `missionObjective2`, and so on. To complete one
alone, your code writes `missionObjective1.status = *IDSTR_OBJ_COMPLETED;`.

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

**Every vehicle of the group must have that Script Class.** You fill it in in the mission editor, as above. The game finds
the function by it, not by the group's name. The script then holds:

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

- **It can win the mission.** When this was the last primary objective, the mission ends as won after three seconds, with
  its rewards. You do not have to call `win();`.
- **For an objective that is not primary** it only completes the objective.
- **Two objectives** need two groups and two classes.
- **With `"start": "ignore"`** your own code has to make the objective active first. A group destroyed before that
  completes nothing.

### Groups on their way

Each item of `patrols` sends one group along a path at the start:

| key | value | default |
|---|---|---|
| `group` | the path of the group of vehicles | required |
| `path` | the path of a marker, or of a group of markers | required |

Each vehicle goes to the nearest marker first and then from one to the next, round and round. They do not keep a
formation.

### A file of its own for your code

Without `own_code` you write into the script, at its marked place. **The tool can then not write that script again without
losing your code.**

- **`"own_code": true`**: your code goes into a second file, `mc1_code.cs` for the mission `mc1`. The tool never
  writes that file. The script loads it with its last line and calls your function `init()` when the mission is ready.
  A function in it replaces one of the same name in the script.
- **`"own_code": false`**: the script has no place for code. This is for a mission that the keys above say completely.

### A drop point

It has a `name`, its path in the `.mis`, and a `desc`, the text the player chooses by. Leave the list out when
there is only one place to start: about half of the known missions do.

### The border

`border` ends the mission when the player goes too far away. They are warned once before that.

| key | value | default |
|---|---|---|
| `center` | the path of the object in the `.mis` from which the distance is measured | required |
| `warn_at` | the distance of the warning: 1000 to 8500 metres | required |
| `lost_at` | the distance at which the mission is lost: 2000 to 9000 metres, more than `warn_at` | required |
| `voice` | who speaks: `human` (the pilot's TAC-COM) or `cybrid` (the Nexus) | `human` |

The distance is looked at every five seconds, not at every moment. The object must be in the `.mis`.

If every primary objective is completed by then, the result is not known. So call `win();` as soon as the last one is
done.

### The rewards

They are given by `win()`, before the debriefing:

| key | value |
|---|---|
| `tech_level` | the campaign's new tech level, 1 to 10 |
| `vehicles`, `weapons`, `components` | lists of `{"planet": ..., "id": ..., "count": ...}` |
| `pilots` | a list of `{"planet": ..., "id": ...}`: squad pilots the player can then choose on that planet |

- `planet` is one of the ten planets: its stores get the item. With `stash` the player's own stores get it, which
  belong to no planet. A pilot cannot go to `stash`.
- `id` is the number from the game's data files, `count` is 1 to 99.
- Give a vehicle's parts too. Dynamix's missions give its weapons, engine, reactor and so on beside it, each as an item.

```json
"rewards": {"tech_level": 4, "vehicles": [{"planet": "mars", "id": 30, "count": 1}],
            "weapons": [{"planet": "stash", "id": 150, "count": 1}], "pilots": [{"planet": "mars", "id": 8}]}
```

### What the functions do

| function | what it does |
|---|---|
| `player::onAdd()` | keeps the player ID in `$playerNum` |
| `vehicle::onAdd()` | keeps the vehicle ID of the player's vehicle in `$playerId` |
| `onMissionStart()` | stops the repeating checks of the mission before, and starts the music |
| `onSPClientInit()` | starts the planet's sounds, the border, the first nav marker and the patrols, and your `init()` |
| `<class>::vehicle::onDestroyed()` | completes the objective of a group (only with `destroy`) |
| `leavingArea()`, `leftArea()` | the warning at the border, and the end (only with `border`) |
| `doInventory()` | gives the rewards (only with `rewards`) |
| `win()` | ends the mission as won |

The planet's sounds need the terrain at `MissionGroup\World\terrain` in the `.mis`, where the stock missions have it.

### Refusals

The tool names the fault and writes nothing.

| refused | why |
|---|---|
| a required key that is missing, or a key that is not listed above | a misspelt key would be ignored without a word |
| an empty `title`, `operation` or `location` | every known mission has them; without them the screen showed filler words |
| a `name` or `next_mission` with `.cs`, `.mis`, a path or another character | it is a file name alone |
| the name of a script that comes with the game (`HA1`), of another file of the folder (`campaign`), or of a device (`con`) | the game may run the wrong file |
| `next_mission` that is the mission itself | it would be played again and again |
| no primary objective, or more than 9 objectives | the primary ones decide the mission; no known mission has more than 9 |

#### Refusals for paths, borders, rewards, groups and files

| refused | why |
|---|---|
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
- A one-line text of more than 90 characters (a title, a location, a short briefing, an objective's `short`, a drop
  point's `desc`). No known mission has one so long, and how much of it the screen shows is not known.
- A mission name that one of the community campaigns Post-Prometheus, Haunts and Traces has too.
- `planet` is `europa`. No stock campaign goes there, and no stock file fills its stores.
- `end_date` has fewer than 7 digits.
- A picture, a film or a sound volume is named. The file must be there. The shipped pictures are 235 x 212 pixels, 8 bit.
- `success_wav` without `sound_vol`, or `straight_on` without `next_mission`. No known mission does this.
- No primary objective starts active.
- `destroy` with `"start": "ignore"`.
- A track the stock game does not have.
- A vehicle as a reward that no known campaign gives. Its number may be meant for a weapon: 150 is the SMART gun as a
  weapon, and something else as a vehicle.
- A pilot the two stock pilot files do not have. The campaign's own pilot file must have that pilot.

### Not offered

- **Enemies, other orders, triggers, talk and `Pilot` blocks.** In every mission read they are the mission's own.
- **The stock rewards**, `updatePlanetInventory()`. It knows the names of the stock missions only.
- **The `.mis` file.**

<details>
<summary>Evidence: where each form comes from, the order of the calls, what was seen in test missions</summary>

Read for this kind: 63 campaign missions. They are the 35 stock ones, the 12 of dun_Starscaper's Post-Prometheus, and
the 16 of Haunts and Traces (the Ghost SS Expansion by Mercurial, ShatteredStar and SoMeOnE).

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

- **A plain text in `longDescRichText` and `successDescRichText`** is in no campaign that shipped: they name string
  tags there. A test mission had both as plain text, and the screens showed them (retail 1.000).
- **The order of the calls.** `onMissionStart()` comes first, then the player's `vehicle::onAdd()`, then
  `onSPClientInit()` (seen on retail 1.000 and 1.003r). So the flush does not stop the border's checks, and
  `$playerId` is set when they start.
- **Why the flush.** `checkBoundary()` repeats for ever, and in single player the stock scripts stop nothing between
  two missions. dun_Starscaper's comment: "To prevent self-scheduling functions from ghosting over". That the old
  checks do run on in single player was not tested.
- **The missing `campaign` and `location`.** A test mission without them showed "Yoke Offensive" and "Mole Deep", the
  filler text of the game's screens (retail 1.000).
- **`first_nav`.** Without it the player saw no label until pressing N (retail 1.003).
- **The planet and the stores.** That the briefing's planet picks the stores of the vehicle bay is a reading of the
  engine.
- **The border's ranges** are the smallest and the largest that shipped: a warning at 1000 to 8500 m, the end at 2000
  to 9000 m.
- **The objectives and the result:** by what the missions rely on. A test with the only primary objective completed showed
  "Mission Successful" (retail 1.000).

</details>
<!-- ==== kind campaign_mission: end ==== -->

<!-- ==== kind campaign_folder: start ==== -->
## 25. `campaign_folder`: a whole campaign from one spec

**What it is.** Every script of a single-player campaign, made in one go: `campaign.cs`, one script for each mission,
the news and the War Timeline. A `readme.txt` comes with them and says what is left to do.

**It is no finished campaign.** The maps, the enemies and the moment of victory are yours to make, as in section 24.

**When you need it.** When you make a campaign of your own, rather than one file of it. You write no file name twice. The
tool puts the missions in a chain, gives `campaign.cs` the first one, and checks the dates against each other.

This kind joins the four kinds of sections 21 to 24. Each file is the one its own kind writes; nothing is added to a
script. It is new in version 1.3, and no campaign it wrote was run in the game.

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

### After the example: what you still do by hand

`readme.txt` has these steps in full:

1. Make `dr1.mis`, `dr2.mis` and `dr3.mis` with their terrain, in the game's mission editor. Section 24 says what each
   one needs. `dr2.mis` must have the object `MissionGroup/NavPoints/NavBravo`, since the border in `dr2.cs` is
   measured from it.
2. Write your own code into each mission's script. It calls `win();` once, when the player has won.
3. Bring the picture `dr3_obj1.bmp`.
4. Put the folder `campaign\Dust Road\` into the game's folder, with all these files in it.
5. Make `ScanX.ddb` and `Encyclopedia.ddb` in the game (section 22), one in each start of the game.
6. Start the game. Choose NEW GAME, then CAMPAIGN, then Dust Road.

### You have changed the spec

**The tool never replaces a file that is different.** After you have written your own code into `dr1.cs`, the same
command stops, names that file and writes nothing. Build into a new, empty folder instead, and copy over only the
files you need.

**An example, new news.** Copy `scanX.cs`. Then make `ScanX.ddb` again, as in section 22: the game reads only that
file. Changed events go the same way, with `encyclopedia.cs` and `Encyclopedia.ddb`.

#### The lines to change by hand

**Never copy a new script over one that holds your own code.** Change the line by hand instead. These lines are in the
scripts of the missions:

| what you changed | the line to change |
|---|---|
| a mission added, renamed, moved or taken out | `nextMission` in the mission before it, and in the new or moved mission itself |
| the date a mission ends on | `dateOnMissionEnd` in that mission |

If you gave a mission another name, its `.mis` needs that name too.

`campaign.cs` has no place for code of your own, so copy the new one over the old one, unless you changed it by hand.
You need it when another mission comes first, and after every change under `campaign` in the spec.

A file you have deleted is written again, as long as the others are unchanged.

### The spec keys

Besides `kind`, `author`, `exe` and `line_end` (section 3). They count for every file. If your text editor shows
`readme.txt` as one long line, build with `"line_end": "crlf"`.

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

#### Scenes, code, pilots and stores of your own

**A scene of the game's own campaigns**, such as `cinHA.rec`, lies in `campaign\Human\` or
`campaign\Cybrid (Advanced)\`. Copy it into your folder: your campaign does not look there (by reading, not by a
test).

**A mission** has the keys of section 24, but not `next_mission`: the order of the list says it.

**To build again after you have written code,** give every mission `own_code`, or work with a project file (section 31).
Your code then stands in files the tool never writes.

**For a pilot or inventory file of your own**, name it with its folder: `"campaign\\Dust Road\\my_pilots.cs"`. So does
Post-Prometheus. It may not have the name of a file the tool writes.

### The dates

- **One length.** A human player's campaign has dates of 8 digits, a Cybrid player's of 7. That goes for the news and
  the events too. The game compares dates as whole numbers, so a date with a digit too few counts as older than all
  the others.
- **The exception:** a very old event may be shorter, as `0008870` in the stock Cybrid timeline. The tool warns of it.
- **They rise.** No mission ends before the one before it, and none before `start_date`.
- **The last mission** needs no `end_date`. Left out, it is 99999999 (Cybrid: 9999999), as in the stock campaigns.
- **News for mission 3** is dated after the end of mission 1 and not later than the end of mission 2.
- **Something old.** At least one news item and at least one event is dated at or before `start_date`. Section 22 says
  why.

### What happens after the last mission

By reading, not by a test: the empty `nextMission` ends the campaign. With `campaign_end_smk` the game plays the film,
then the credits, then goes to the main menu. Without it the main menu comes at once.

The news stays in the game's memory in that case. So this kind always writes the two lines of `flush_old_news`
(section 21) into `campaign.cs`, for a campaign started after another one.

### Refusals

**Each message says where the fault is.** `missions[2].title: ...` is the title of the second mission. What section
21, 22, 23 or 24 refuses is refused here too. Besides:

| refused | why |
|---|---|
| no `campaign`, no `missions`, or an empty list | each is needed |
| `next_mission` in a mission | the tool writes it from the order of the list |
| a mission named like the file for another one's code: `dr1_code` beside `dr1` with `own_code` | its script would be written over your code |
| two missions with one name, in any case | they would be one file, and the campaign would go round in a circle |
| a pilot or inventory file with the name of a file this tool writes, such as `campaign.cs` or `dr1.cs` | `campaign.cs` would run itself, or a mission too early |

#### Refused dates

| refused | why |
|---|---|
| a mission without `end_date`, other than the last | the next briefing would have no date and no news |
| an end date before `start_date` or before the end of the mission before | the campaign's date would go back |
| a start or end date without 8 digits (Cybrid 7) | the game compares dates as whole numbers |
| a news item or an event dated with 7 digits for a human player, or with 8 for a Cybrid | the same. The message names the first one |
| news, or events, that are all dated after `start_date` | the game would look in front of the list (by reading, not by a test) |

### Warnings

The files are still written. The warnings of sections 21 to 24 come with their place in front. Besides:

- No `news`, or no `events`. `campaign.cs` names the `.ddb` file all the same. What the game does when it is not there
  is not known; Traces shipped without its timeline.
- Two dates that are the same: the player gets no new news between the two.
- A news item dated on the day the campaign starts or a mission ends. The ticker shows it twice.
- News or an event dated after the start of the last mission. Nobody reads it.
- A planet that the stock inventory file does not fill. Its stores have nothing for the player.
- `straight_on` in the last mission.

The stock Human inventory file fills Mars, Pluto, Titan and Venus. The Cybrid one fills Desert, Ice, Mercury, Moon and
Temperate. No warning comes, for Europa either, when the campaign names an inventory file of its own or has
`"use_planet_inv": false`.

### Not offered

- **The `.mis` files, the terrain, pictures and sounds.**
- **The two `.ddb` files.** The game makes them from the scripts.
- **A pilot file and an inventory file of your own.** Section 21 says why.
- **A campaign that branches.** All known campaigns are straight lines: each mission has one that follows.

<details>
<summary>Evidence: where this comes from, and what was seen of a campaign made by hand</summary>

Read for this kind: the five known campaigns as wholes. They are the stock Human and Cybrid (Advanced) ones,
dun_Starscaper's Post-Prometheus, and Haunts and Traces of the Ghost SS Expansion (Mercurial, ShatteredStar, SoMeOnE,
Velax, Maestro).

| what | source |
|---|---|
| each script | the kind of its own section, 21 to 24 |
| the chain: `curMission`, then `nextMission` from file to file | all five campaigns |
| `scanX` and `encyclopedia` with their folder | Haunts' `campaign.cs` |
| `DatPilot_cy.cs`, `cy_planet_init.cs` for a Cybrid player | stock `campaign\Cybrid (Advanced)\campaign.cs` |
| 99999999 and 9999999 as the last date | stock `Mission.Strings.cs`: "the date after last mission is infinite" |
| the planets an inventory file fills | stock `hu_planet_init.cs`, `cy_planet_init.cs` |
| `readme.txt` | this tool's own text |

- **A campaign of this shape works.** A small one made by hand was listed under NEW GAME, started, and went from
  mission to mission (retail 1.000): a `campaign.cs`, the missions, a terrain and two `.ddb` files. It was not made by
  this tool.
- **A mission without an end date.** In that campaign the next briefing said `DATE: 0000.0000`, and the ticker was empty.
- **`campaign.cs` and saved games.** It runs when a new game starts, and not when a saved one is loaded (retail 1.003r).
- **START is grey until BRIEFING was opened** (retail 1.000).
- **News at or before the start:** 12 items in stock Human, 13 in stock Cybrid, 42 in Post-Prometheus, 24 in Traces.
  Events: 100, 44, 188, and 32 in Haunts.

</details>
<!-- ==== kind campaign_folder: end ==== -->

<!-- ==== kind four_horsemen: start ==== -->

## 26. `four_horsemen`: more maps for Rock's Four Horsemen

**What it is.** Four Horsemen is a game by Rock for a dedicated server. Four strong Hercs, driven by the computer,
patrol a deathmatch map, and the players hunt them together. This kind lets the game run on maps that Rock did not
choose: your own, or one from another player.

**Why a map needs it.** The Horsemen drive from base to base. On a map with no bases Rock's script searches for the
next one for ever, and the server hangs. That was read in his script, not tried.

**You may not need it.** On a map that is in no list, the library `horsemenNavs.cs`, given with this tool, takes up to
four drop points of the map as bases by itself. Use this kind when you want to choose the places.

**What it writes.** One small file, `horsemenMaps.cs`, with the places of the bases for each map. No map is changed,
and players download nothing for it.

**Nothing of this has been run in the game yet.** Try it on a server of your own first.

### Words used here

- **Dedicated server:** a server started on its own, for others to join.
- **Server file:** the script a dedicated server is started with. Rock's is `Rocks4HServer.cs`.
- **Drop point:** a place of the map where players' vehicles arrive.
- **Base:** here only a hidden marker the Horsemen steer by. Nothing is built, and players see nothing.

### What you need

1. **Rock's game**, version 1.1: `RocksFourHorsemen.zip`, from rockshq.com (2002). Set it up as the
   `RocksGameScripts.doc` in it says. It is not included here. How the game is played: [`mods/ROCKS_GAME_SCRIPTS.md`](mods/ROCKS_GAME_SCRIPTS.md).
2. **`horsemenNavs.cs`**, a library given with this tool. It makes the bases. `build` says where the file is.

### Example: two maps

**1. The spec.** Two maps with four bases each. `x` counts the metres to the east, `y` those to the north; a negative
number means west or south:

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

If you check the file with `cs_lint.py`, give it both files, `horsemenMaps.cs` and `horsemenNavs.cs`. Else it does not
know `hmn_place()`.

### The example on your server

**3. Copy** `horsemenMaps.cs` and `horsemenNavs.cs` into the folder `RocksStuff` in your Starsiege folder, beside
`RocksHorsemen.cs`.

**4. Load it.** Make a copy of `Rocks4HServer.cs`, so that you can go back. Then open `Rocks4HServer.cs` itself in
Notepad and write this as the very last line. If a line that loads `horsemenNavs.cs` is there, put this one in its
place:

```
exec("RocksStuff\\horsemenMaps.cs");
```

**5. Put the maps on the server's list.** It is in the same file. Rock's own list ends with an empty line, `Stage5`.
Write these in its place:

```cs
$MissionCycling::Stage5 = "DM_My_Map";
$MissionCycling::Stage6 = "DM_Old_Quarry";
$MissionCycling::Stage7 = "";
```

The head of your file has these lines too. There each has two slashes in front, `//`: take them away when you copy. A line
that starts with `//` is only a comment, and the server passes over it.

- Leave no number out, and keep the empty line at the end. Without it the longer list of a stock file would go on
  below yours.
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
- **Your map may have a base already,** a nav marker in a group `YellowBase`, `RedBase`, `BlueBase` or `PurpleBase`.
  Then the map's own stays, and yours for that colour is not made. The console says for example
  `1 bases found, 3 made`. This tool does not see your `.mis`, so it cannot warn you.
- **The limits of `x` and `y`** are the edges of the terrain in the stock maps.
- **`line_end` and `exe`** (section 3) work here too. `exe` changes nothing in this file.

### Choosing the places

- **Give four, far apart.** Rock chose his maps "because they have four well spread-out bases".
- **Look at the ground between them too.** The Horsemen come down in the middle of the four and drive a little over
  half the way to each. Steep hills and buildings on that way are bad.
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

The tool names the fault and writes nothing.

- no `maps`, an empty list, or an item that is not an object;
- a map's name that is missing or empty, has one of `"` `\` `/` `:` `*` `?` `<` `>` `|` in it, a space at its start or
  end, or ends in `.mis` or `.cs`;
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
- **The server's list of maps in the generated file.** It could set the list, as it is loaded last. But it would
  replace, without a word, a list you have changed. So the head gives you the lines.
- **Places chosen by the tool.** It does not see your map.

<details>
<summary>Evidence: where this comes from, a place given twice, Rock's list of maps</summary>

| what | source |
|---|---|
| `exec("RocksStuff\\...");` as the last line of the server file | Rock's `Rocks4HServer.cs`, which loads his script so [C]; the head of `horsemenNavs.cs` |
| `hmn_place(map, base, x, y);` | `horsemenNavs.cs`: its head, "ADDING A MAP", and its own list. Not yet run |
| the four names and their order | Rock's `RocksMakeAreaNavs()` in `RocksHorsemen.cs` [C] |
| `$MissionCycling::StageN = "...";`, the empty last one too | `Rocks4HServer.cs` [C] |
| 0.6 of the way to each base | `RocksMakeAreaNavs()` [C] |
| which stock maps have bases | the 24 stock multiplayer `.mis`, looked at as Rock's `RocksGetBaseNav()` looks: an object named `nav...` or `Nav...` right in the group [S] |
| 12288 | the terrain of all 75 stock missions [S] |

- **A place given twice:** the later `hmn_place()` replaces the earlier (read in the library). So your places replace
  those of `horsemenNavs.cs` for the same map and colour, and a colour you leave out keeps the library's.
- **The list in the server file:** Rock's first line loads the stock `Server_DM_ALL.cs`, whose list has more stages
  than his. His empty `Stage5` stands before the rest of them.

</details>
<!-- ==== kind four_horsemen: end ==== -->

<!-- ==== kind mode_on_stock_map: start ==== -->
## 27. `mode_on_stock_map`: a game mode on a map of the game

**What it is.** A script that lets you play a community game mode on a multiplayer map that came with the game. There
are three modes:

- **`capture_and_hold`**: teams take bases by powering down on them, and score for as long as they hold them;
- **`king_of_the_hill`**: one player takes the throne and is King, and the others hunt the King;
- **`overrun`**: all players together defend a base against waves of computer vehicles.

**When you need it.** When you want to play one of these modes and have no map made for it.

**How it works.** The map is copied and not changed. Its repair and ammo pads get a second job: they become the bases,
the throne or the start button. Each pad goes on working as a pad.

**Nothing of this has been run in the game yet.** Each line comes from a script that is known, but no known script
puts them together like this. Try it with a friend before you tell others about it.

### Words used here

- **Stock map:** a map that came with the game.
- **`.mis` and `.cs`:** a map is two files of the same name. The `.mis` holds the objects, the `.cs` is the script.
- **Pad:** the place where a powered-down vehicle is repaired or reloaded. In the names below, `Heal` repairs, `Ammo`
  reloads, and `Zen` does both.
- **Drop point:** a place of the map where players' vehicles arrive. Each team can have its own.
- **Library:** a script that the maps of a mode share. It holds the rules of the mode.
- **Server file:** the script a dedicated server is started with.

### What you need

The library of the mode, which is not included here. The head of your script names it, with its sha256: a long number by
which you can check that your copy is the same file.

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

**2. Build it:** `python3 -I tools/cs_gen.py build myspec.json CnH_Guardian.cs`. This part of the script is what is
new. The first line is the game's own, the second calls the library:

```
function RedHeal::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_HEALPAD, true, true);
   Capture::trigger::onEnter(%this, %object);
}
```

**3. Copy the map.** Open the folder `multiplayer` in your Starsiege folder. Copy `DM_The_Guardian.mis`, and name the
copy `CnH_Guardian.mis`. Do not change it, and do not touch `DM_The_Guardian.ted.vol`: that is the ground, and your
map uses it too.

**4. Put `CnH_Guardian.cs` and `CnHStdLib.cs`** into the same folder.

**5. Try it.** Start the game, choose Multiplayer, create a game with the map `CnH_Guardian` and **choose team play**.
Take the yellow or the purple team. Drive onto the repair pad of the red base and power down. After 5 seconds
everybody should read:

```
<your name> seizes the Red Base for Yellow Team!
```

The two turrets there should now be yours. After a minute your team gets 10 points.

### The example on a dedicated server

**6. The server file.** On a dedicated server the game reads team play and the teams from the server file, once, at
its start. This spec makes one:

```json
{"kind": "server_config", "author": "YourHandle", "hostname": "Guardian Hold", "missions": ["CnH_Guardian"],
 "custom_maps_ok": true, "team_play": true, "teams": ["yellow", "purple"]}
```

Add one line to that file by hand. It is the number of points that wins:

```cs
$server::PointLimit = 500;
```

Put the file into your Starsiege folder and start the server with `Starsiege.exe -s <the name of the file>`.

**What players need:** nothing new. The ground of the map came with their game. Two readmes of other community maps
say that this is enough; it was not tried here.

### The spec keys

For every mode:

| key | value | when you leave it out |
|---|---|---|
| `mode` | `capture_and_hold`, `king_of_the_hill` or `overrun` | required |
| `stock_map` | the stock map's name without `.mis`, in any case | required |
| `mission_name` | the new name: letters, digits and `_`. It starts with `CnH_`, `KOTH_` or `OV_`. Choose a name that no file in the folder has yet | required |
| `music` | a list of tracks (section 5) | the stock map's own music |
| `planet_sound` | a planet (section 5) | the stock map's own sound |

A pad is given by its name, such as `"YellowZen"`, or by its path, such as `"MissionGroup/triggers/YellowZen"`.
Capitals do not matter, and `/` and `\` are both right (in a JSON file a `\` is written twice). The list is under "The
pads of the stock maps".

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

##### Before you play King of the Hill

- **The script puts a flag on the throne,** so that players find it.
- **The mode's texts** are in `multiplayer.strings.cs` from the same zip. Put it into the main Starsiege folder. Only
  one file of that name can be there: it takes the place of another mod's.
- **What players need:** no `.mis` and no `.cs`. But a player without the mode's `multiplayer.strings.cs` may not see
  the text of the rules.
- **Only a player can take the throne.** The script lets no computer vehicle do it. Without that test, one that drives
  onto the pad would close the throne: nobody could become King until a computer vehicle is destroyed.
- **The library has some faults.** [`mods/KING_OF_THE_HILL.md`](mods/KING_OF_THE_HILL.md) lists them, with the repairs.
- **If you check the script** with `cs_lint.py --mis`, it warns that `MissionGroup\xKingFlag` is not in the `.mis`.
  That is right: the script makes the flag.

#### `overrun`

| key | value | when you leave it out |
|---|---|---|
| `start_pad` | the pad that starts the game | the pad nearest the purple base: see "The maps for Overrun" |
| `attacker_tech` | 1 Cybrid, 2 human, 3 mixed | 1 |
| `drop_zones` | eight numbers, how often attackers come from N, NE, E, SE, S, SW, W, NW (section 13) | all 1 |

##### Before you play Overrun

- **To start,** drive onto the start pad and stay there for 15 seconds. The library's welcome text speaks of a "gray
  Zen pad". Tell your players which pad it is.
- **The purple generators are what you defend.** A map has one or two of them, and no radar, so nobody reports the drops.
- **A generator that falls explodes,** as on the stock map. It hurts every player within 200 m.
- **Nobody may leave.** The library destroys a player who is more than 2,000 m from the purple base.

### The pads of the stock maps

Give a pad by one of these names. The last column is the throne when you choose none.

#### Capture the flag maps

| map | its pads | nearest the middle |
|---|---|---|
| `CTF_Balance_of_Power` | `PurpleZen`, `BlueZen` | `PurpleZen` |
| `CTF_Circular_Logic` | `trigger1`, `PurpleHeal`, `PurpleAmmo`, `BlueAmmo`, `BlueHeal` | `trigger1` |
| `CTF_City_on_the_Edge` | `BlueAmmo`, `BlueHeal`, `PurpleHeal`, `PurpleAmmo`, `BlueZen`, `PurpleZen` | `PurpleAmmo` |
| `CTF_Stab_n_Grab` | `BlueHeal`, `BlueAmmo`, `PurpleAmmo`, `PurpleHeal` | `PurpleHeal` |
| `CTF_Titanic_Assault` | `PurpleAmmo`, `PurpleHeal`, `BlueAmmo`, `BlueHeal` | `PurpleHeal` |
| `CTF_Winter_Wasteland` | `PurpleHeal`, `PurpleAmmo`, `BlueHeal`, `BlueAmmo` | `PurpleAmmo` |

#### Deathmatch maps

| map | its pads | nearest the middle |
|---|---|---|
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

#### The war map, and pads you cannot name

| map | its pads | nearest the middle |
|---|---|---|
| `WAR_Martian_Standoff` | `YellowAmmo`, `YellowHeal`, `RedAmmo` | `YellowAmmo` |

- **Not in the tables:** `Starsiege_Football`, which has no pad.
- **Three pads cannot be named.** `CTF_Circular_Logic` has three pads with one name, `trigger1`, and a script finds
  only the first, the one in the middle. In `WAR_Martian_Standoff` the red repair pad has no name.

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

The tool names the fault and writes nothing.

- no `mode`, `stock_map` or `mission_name`, or a key of another mode;
- a map that did not come with the game. For a map of your own there are `cnh_map` (section 18) and `overrun_map`
  (section 13);
- a map with no pad; for `overrun` a map without the purple nav marker, or without a purple generator this tool can
  use. It knows a generator by its script class, and the one of `DM_Moonstrike` has none;
- a name that is not a pad of the map, or a pad used for two bases. The message lists the pads;
- a spoil that is no turret and no nav marker of the map. The message lists them;
- fewer than two teams;
- `warn_range` that is not smaller than `king_range`, or either below 50. A pad's area alone reaches 20 m. A distance
  you leave out counts with its usual value. With `"king_range": 120` alone, the usual `warn_range` of 150 is too
  large, so give both;
- a `start_pad` that is 2,000 m or more from the purple base;
- what the kinds of sections 13 and 18 refuse for the same keys.

### Warnings

- a team that has no drop points of its own on the map;
- a map whose own script did more than the usual, such as open doors or teleport. The new script does not have those
  functions. On `CTF_Circular_Logic`, for example, whoever held a zen pad got its turrets. In the new script nobody
  gets them;
- a capture the flag map: its flags stand there, but nobody can take them;
- Capture and Hold on a map with computer vehicles, `WAR_Martian_Standoff`. The library does not tell them from
  players: a team gets the points of a kill for each one its players destroy, one of its own side too. A player whom
  they destroy costs their own team nothing;
- King of the Hill on a map with computer vehicles, or with turrets that belong to a team. The library takes whatever
  destroys a player for a player, and every vehicle that is destroyed too. So its messages and points can be wrong.

### Not offered

- **Other modes.** Capture the flag on any map needs flags that a script makes. It is not known whether a vehicle can
  drive through such a flag.
- **New pads, bases or buildings.** The script uses what the map has; only the King's flag is new.
- **A radar for Overrun,** and posts to choose the directions. No stock map has them.
- **A deathmatch in Capture and Hold.** The library gives points to teams only, so the script switches it off.

<details>
<summary>Evidence: where this comes from, two functions for one pad, generators, heights, how far a pad reaches</summary>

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

- **Two functions for one pad.** A trigger answers by its own name first, then by its script class [R, 1.004 and
  1.000]. On `DM_Avalanche` the pad named `PurpleZen` has the class `PurpleAmmo`, and both have stock functions. So
  the script writes both.
- **No function takes a second pad with it:** on every stock map each pad has a script class of its own. The tool
  checks this when it makes its facts.
- **The pads are handed over before the map's objects are loaded.** Stock `loadMission()` runs the map's script first [S].
- **Overrun's start pad is not deleted** when the game begins, as `OVStdLib.cs` does with its own at
  `MissionGroup\Triggers\Starter`. In three community maps the trigger stands elsewhere, and there it stays too [C].
- **The generators can be a target:** in the `.mis` they are visible, can be sensed and can be targeted, as the
  generators of `WAR_Martian_Standoff` are [E, the file's format]. A computer vehicle ordered onto one of those
  destroyed it [R, 1.000].
- **The flag's height** is that of the pad, not of its trigger. On `CTF_Circular_Logic` the middle trigger is 5.5 m
  above its pad, on `DM_Heavens_Peak` the blue ammo pad's is 8 m below it. Four pads of `DM_Lunacy` have no building
  of their own; there it is the trigger's height [S].
- **Turrets without a team** give no warning. Nothing in the new script gives them one, and a computer vehicle made
  neutral attacks nothing [E, retail 1.000]. Whether a neutral turret shoots was not tried.
- **The middle** is the middle of the drop points of all teams, `DropPointGroup1` to `DropPointGroup4`.
- **How far a pad reaches:** most stock pads' triggers end 20 m from their middle, the rest at 15 or 17 m [S; R, 1.004
  and 1.000: one of the size that most have].

</details>
<!-- ==== kind mode_on_stock_map: end ==== -->

## 28. Versions

What each version of the tool brought. You need this when you have an older copy of the tool, or a script that an older copy
made. The head of each script, the comment lines at its top, says which version wrote it.

- **1.7** Squads, drop points, first orders and texts at triggers, all for map scripts (section 5).
- **1.6** A project file for a whole campaign or a map (section 31), and more keys for a campaign's mission (section 24).
- **1.5** Better messages, any map name, the game's log (section 4), and the new kind `cinematic` (section 30).
- **1.4** Two more kinds (sections 26 and 27), computer vehicles that come back (section 5), and one changed default, the flag
  limit.
- **1.3** Four more kinds for single-player campaigns (sections 22 to 25), and one more key.
- **1.2** Nine more kinds: eight game-mode maps and the campaign definition.

**Not yet run in the game:**

- what is new in 1.4, 1.6 and 1.7;
- the four campaign kinds of 1.3 (sections 22 to 25);
- the kind `cinematic` and the jump out of the dropship (`ship_jumper`), both of 1.5.

### When you change to a newer version

**The same spec (the JSON file you write) gives the same script,** but for the comments in its head and the cases in this list:

1. **You used `ai_respawns` or `player_pods`:** the library `respawnLib.cs` is a new one in 1.7. Build the script again and copy
   both files. An older script works with the new library too.
2. **You used `ai_respawns` with 1.4 or an early 1.5:** with the new library, one of those aboard now gets out of a dropship that
   is shot down (section 5 says when). That is so for an older script too. To have it as before, write `"ship_jumper": false`
   into the spec and build again.
3. **You made a capture the flag map with 1.3 or older:** without `max_flag_count`, the limit is now 8 captures. It was 4.
   **To keep 4, write `"ctf": {"max_flag_count": 4}` into the spec.**
4. **A name that is refused since 1.5:**
   - a map or a stage named only `DM_`, `TDM_`, `CTF_` or the like, with nothing after it;
   - an empty map name, the name of a script that maps load, or a name that Windows keeps for a device;
   - a host name of spaces only.
5. **Your server config names a map with one of `:` `*` `?` `<` `>` `|` in it:** this is refused since 1.4. No file can have such
   a name.

### Every change, by version

The folds hold the full lists. Some lines are for people who port the tool to another language. They use three words:

- a **vector** is a test: a spec, and what the tool must make of it (section 9);
- **`facts.json`** holds the facts about the game that the tool builds from (section 8);
- **`keys.json`** lists every key of every kind (section 29).

<details>
<summary>Details: 1.7, squads, drop points, first orders and texts at triggers</summary>

**A user of 1.6 has nothing to change:** every spec that 1.6 took gives the same script, but for the version and a library's
sha256 in its head. (A sha256 is a number that changes when one letter of a file changes.)

- **`respawnLib.cs` is a new one.** If your map uses `ai_respawns` or `player_pods`, build the script again and copy both files.
  An older script works with the new library too.
- **New in `ai_respawns`** (section 5): the place `"redrop"`, the drop points of the vehicles' own team; the key `squad`.
- **New keys of `map_script`:** `orders`, `triggers`, `hud_map_offset_x` and `hud_map_offset_y`. In a project file they were
  refused until now (section 31). With them there, the script is built whole.
- A project with `"kind": "swarm_map"` may have `hud_map_offset_x` and `hud_map_offset_y`, which that kind needs. 1.6 refused
  them by mistake.
- `mode_on_stock_map` warns of more: the functions for every vehicle and every player that the map's own script had.
- None of it has been run in the game yet.

For a port:

- `facts.json` has the new keys `formations` and `library_triggers`; `squad_most` of `respawnLib.cs`; `own_without_effect` of
  each stock map, and more in `own_handlers`. Its part `cs_lint` is that of checker 1.9, with four new rules.
- In `keys.json` a path can have `words`.
- There are 9 more vectors (`m24` to `m28`, `r47` to `r50`) and 5 more project files (`pj12`, `pj13`, `pjr27` to `pjr29`). Of the
  old ones the texts of `r35`, `pjr14`, `pjr22`, `mo07` and `mo12` changed.

</details>

<details>
<summary>Details: 1.6, a project file for a whole campaign or a map</summary>

**A user of 1.5 has nothing to change:** every spec that 1.5 took gives the same script, but for the version in its head.

- **The new command `project`** (section 31), with `check_project()`, `project_files()` and `project_plan()` for a page. None of it
  has been run in the game.
- **New keys of `campaign_mission`** and of a mission in `campaign_folder` (section 24): `destroy` of an objective, `patrols`,
  `first_nav`, `own_code`, `mis_made`.

For a port:

- `facts.json` has two new keys, `grounds` and `flyers`; `keys.json` has the new keys above.
- There are 8 more vectors for the two campaign kinds, and 37 project files, whose names begin with `pj`. A port that does not read
  projects leaves those out.
- Of the old vectors only the refusal `cmr09` has another text, since it lists the keys of an objective.

</details>

<details>
<summary>Details: 1.5, messages, map names, the game's log, cinematics, the jump from the dropship</summary>

**A user of 1.4 has nothing to change:** every spec that 1.4 took gives the same script, but for the version in its head. Only a map
or a stage named `DM_`, `TDM_`, `CTF_` or the like with nothing after it, and a host name of spaces, are now refused.

- **The new key `log_file`** of `server_config` (section 4). Left out, the script is as before.
- **A map of another name.** `map_script` no longer refuses a name that does not start with the game type. It warns, and says what
  that beginning is good for. A beginning alone (`DM_`) is refused now, in `cnh_map` and `mode_on_stock_map` too. So are an empty
  name, the name of a script that maps load, and a name Windows keeps for a device.
- **New warnings for a server:**
  - it is public and will stand still (1.004);
  - a `CTF_` or `TDM_` map of your own without team play, or a `CTF_` one with other teams than blue and purple;
  - an `"on"` while everything is allowed;
  - nothing allowed at all.
- **New warnings for a map:** a planet whose function plays no sound, in every kind that takes one; Capture and Hold on a stock map
  with computer vehicles.
- **Refusals that say more:** which character of a text is wrong, and where; that the usual `warn_range` or `king_range` counts when
  you gave only the other. A host name of spaces only is refused.
- **The new kind `cinematic`** (section 30): a scene from a list of shots. It has not been run in the game yet.
- **The new command `keys`** and the file `keys.json` beside the vectors: every key of every kind, for a page with forms
  (section 29). It is no spec, so a port's gate (the test that a port passes, section 10) leaves it out.

**Added later, still 1.5: one jumps out of the dropship.**

- `respawnLib.cs` is a new one, and `ai_respawns` has the new key `ship_jumper`, which is on when you leave it out.
- **If your map uses `ai_respawns` or `player_pods`, build the script again and copy both files.** Any older script works with the
  new library too, and then one gets out. To have it as before, write `"ship_jumper": false`.
- The warning about a silent planet says what to use instead.
- `key_sample()` no longer stops when a list has no rows yet.

For a port:

- `facts.json`: a planet in `planet_sounds` is `false` when its function plays nothing. Added later: the new key `silent_planets`,
  and the part `cs_lint` is that of checker 1.8.
- There are 41 more vectors, 21 of them for `cinematic`. Of the old ones, `r14`, `r28` and `r29` have a new spec, as a name without
  the right beginning is no refusal any more.
- In other old vectors only messages changed: the texts of refusals, and `NAME.warnings.txt`, which some have for the first time.
  The refusal `r02` lists all kinds.
- Added later: 5 more vectors (`m23`, `ch04`, `na05`, `mo13`, `mo14`); `m13`, `m14` and `r34` have the new key in their specs.

</details>

<details>
<summary>Details: 1.4, Four Horsemen, modes on stock maps, and the flag limit</summary>

**A user of 1.3 has one thing to look at: the flag limit.**

- **The flag limit.** A capture the flag map without `max_flag_count` now writes `$maxFlagCount = 8;`, where 1.3 wrote 4. All six
  stock `CTF_` maps set 8. **To keep 4, write `"ctf": {"max_flag_count": 4}` into the spec.** Every other spec of 1.3 gives the same
  script as before, but for the version in its head.
- The new kinds: `four_horsemen` (section 26) and `mode_on_stock_map` (section 27).
- The new keys of `map_script`: `ai_respawns` and `player_pods` (section 5). Left out, the script is as before.
- Two libraries come with the tool: `respawnLib.cs` and `horsemenNavs.cs`. `build` says when a script needs one, and where it is.
- **Nothing new has been run in the game yet.** The scripts say so in their heads.
- A new refusal: a map name in `missions` of a `server_config` with one of `:` `*` `?` `<` `>` `|` in it. No file can have such a
  name.

For a port:

- `facts.json` has five more keys: `own_libraries`, `stock_pads`, `overrun_range`, `horsemen_server` and `stock_callbacks`. Each map
  in `stock_maps` has more in it. Two community libraries are new, `RocksHorsemen.cs` and `KOTHstdLib.cs`. Its part `cs_lint` is
  that of checker 1.6, with six new rules.
- There are 46 more vectors: 10 for `four_horsemen`, 23 for `mode_on_stock_map`, and 13 for the new keys and refusals.
- Of the old ones, every script has the new version in its head. Beyond that only two changed: `m04`, which has the new flag limit,
  and the refusal `r02`, which lists all kinds.

</details>

<details>
<summary>Details: 1.3, the four campaign kinds, and six mends</summary>

**A user of 1.2 has nothing to change:** every spec of 1.2 is read as before and gives the same script lines. Only comments in the
head differ, and the version in them.

- The new kinds: `campaign_news` (section 22), `campaign_timeline` (section 23), `campaign_mission` (section 24) and
  `campaign_folder` (section 25).
- `campaign_folder` makes several files. So `build` takes a folder in the place of `OUT.cs`, and the code has `build_files()` beside
  `build()`.
- `campaign_definition` has the new key `flush_old_news`. Left out, the script is as before.

Six mends in the head comments and the warnings of four kinds:

- `overrun_convoy_map`: the head says that the players' drop group is `DropPointGroup1`, under the library's quoted line that names
  `DropPointGroup2`.
- `swarm_map`: a warning with `movingSwarmStdLib.cs` that the centre must stand at Y = 0; the refusal of a wrong
  `moving_sphere_speed` says that the centre moves along X.
- `paintball_map`: the head says when the bans start on a dedicated server and in a hosted game (it gave the first for both); a line
  on the quote missing in the readme's quoted `exec` line; the minimal form warns that the info screen names :e: PyRo and shows the
  word `$missionname`.
- `hunter_map`: with `pads`, the head says which triggers the `.mis` needs.

For a port:

- `facts.json` has four more keys: `stock_scripts`, `community_missions`, `squad_pilots` and `inventory_planets`. Its part `cs_lint`
  holds the checker's two new rules, `team-in-text` and `no-effect`.
- There are 85 more vectors: 84 for the new kinds, and `cp06` for the new key. Every old script has the new version in its head.
- The six mends also changed comment lines in the heads of `hu02`, `hu04`, `oc01` to `oc04` and `pb01` to `pb06`, the warnings of
  `pb04`, `pb06` and `sw02`, and the refusal `swr08`. The refusal `r02` lists all kinds.

</details>

## 29. `keys.json`: the list of the keys, for a page with forms

**This section is for programmers.** It is for people who make a web page or a program with a form for each kind, in the place of
a box in which one types JSON. If you only use the tool, skip it.

`keys.json` lists every key of every kind, with its name for people, its limits and its default. To make it:

```
python3 -I tools/cs_gen.py keys keys.json
```

A copy comes with the test vectors, in `tools/cs_gen_vectors`. **The page loads that file as it is.** Make a new one with each new
version of the tool.

**The list does not replace `check()`,** the function of the tool that looks for mistakes in a spec. The list lets a form show the
right field, and catch a wrong number at once. Rules that join two keys are told in words only. So give the finished spec to
`check()` all the same, and show its refusals and warnings.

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
| `number` | a whole number, unless `decimals` or `as_text` says otherwise (below) |
| `date` | a whole number: the year and four digits more, `28281002` for 2828.1002 |
| `yes_no` | `true` or `false` |
| `choice` | one value of the list named in `list` |
| `list` | a list; `item` says what each item is |
| `row` | an object with the `keys` given there |
| `rows` | a list of such objects |
| `file_name` | the name of a file or of a map |
| `path` | the path of an object of the map, such as `MissionGroup/AI/red` |

- **A `number` with `decimals`** may have a point.
- **A `number` with `as_text`** is a number written as a text, which may have a point.
- **The colour codes** and their colours are in the list `colour_codes`. A `<` that is no code can swallow the rest of the text.

### Limits

A key has only the parts that it needs.

#### Limits of numbers and dates

| part | for | what |
|---|---|---|
| `min`, `max` | numbers and dates | the smallest and the largest value |
| `max_is_last_of` | numbers | the largest is the place of the last item of the list named here, counted from 0; `max` is then `null` |
| `decimals` | numbers, and the items of a list | the most digits after the point; without it the number is whole |
| `not_between` | dates | two values; from the first to the second, both included, a value is refused |
| `warn_above`, `warn_below` | numbers and dates | beyond it the value is taken with a warning |
| `unit` | numbers | the word to write after the field |

#### Limits of texts and paths

| part | for | what |
|---|---|---|
| `chars` | texts | the set of letters |
| `min_length`, `max_length` | texts | the fewest and the most characters |
| `warn_length` | texts | a longer text is taken with a warning |
| `count_with` | texts | the text of this other key, and one more, counts for the length |
| `count_twice` | texts | this character counts as two |
| `not_blank` | texts | `true`: spaces alone are refused, and so is an empty text |
| `may_be_empty` | texts | `true`: an empty text is taken all the same |
| `words` | paths | words that may stand in the place of a path, such as `redrop` |

#### Limits of lists and rows, and keys that go together

| part | for | what |
|---|---|---|
| `min_items`, `max_items` | lists and rows | the fewest and the most items |
| `item_labels` | lists | a name for each item, by its place |
| `no_doubles` | lists | `true`: no value may stand there twice |
| `unique` | a key of a row | `true`: no two rows may have the same value |
| `optional_in_last_row` | a key of a row | `true`: the last row may go without this required key |
| `together` | any | the other key that must be given when this one is |

`unique` in a row inside a row (`destroy` of an objective): no two of the outer rows may have the same value.

#### The sets of letters

| set | what it allows |
|---|---|
| `plain` | one line of plain text |
| `lines` | the same with line breaks |
| `no_quotes` | one line of plain text without `"` and `\` |
| `name` | letters, digits and `_` |
| `file` | a file name |
| `block` | a file name that may have `#` in it |
| `files` | a file name with folders |
| `folder` | the name of a folder |
| `map` | the name of a map |
| `path`, `path_back` | paths |
| `decimal` | a number with a point |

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

**In a row, a key can hang on another key of the row.** Each shot of a `cinematic` has its own `camera`, and with it other keys.
Such a key has **`row_shown_when`**, a list of conditions written like those above, but each names a key of the same row.

If that row has no such key, the row around it counts: a sound's `waypoint` hangs on the `camera` of its shot. `key_in_row()` finds
out.

### Functions to port

`cs_gen.py` has short functions that read the list. They are written like `check()`, to be ported (written again in another
language) line for line (section 10):

| function | gives |
|---|---|
| `keys_of(doc, kind)` | the keys of a kind, the common ones first |
| `key_now(fields, spec, field)` | the key with its changes for this spec, or `None` when it is not shown |
| `key_rows(doc, spec, name)` | the items of a list that can be chosen for this spec |
| `key_in_row(rows, field)` | whether a key of a row is shown there (`row_shown_when`) |
| `sample_spec(doc, start, all_keys)` | a whole example spec, for a button "Example" |
| `key_row(doc, spec, rows, field, start, all_keys)` | an example of one row, for a button "Add a shot" |
| `key_sample(doc, spec, rows, field, all_keys)` | an example value for one key |

What to give them:

- `doc` is the loaded file.
- `fields` is what `keys_of()` gave.
- `start` holds at least the `kind`; for `key_row()` it holds the keys of the row that are chosen already.
- `rows` is a list of the rows around the place, from the outermost to the nearest, each as `[its keys, the row]`. For a list at the
  top of the spec it is empty.

**After each change of a value, ask `key_now()` again for every key.**

**A list can be empty for a while.** The pads hang on `stock_map`: before a map is chosen, `key_rows()` gives none. `key_sample()`
then gives the key's own `sample`, which may be a pad of another map; for `spoils`, a list, it gives an empty list. Ask again once
the map is chosen.

`make_keys()` makes the file. It needs no port.

### Why the list can be trusted

The limits in the list are the numbers the checks use, and `test_cs_gen.py` tries the list against `check()`, for every kind and
every form of a kind.

**Five keys write a line even when you give them their default:** `ai_to_human_ratio` and `extra_ai` of `overrun_convoy_map`;
`drop_radius`, `warning_distance` and `warning_buffer` of `swarm_map` with the moving library. Left out, they write none. The line
sets the value that the library has already.

<details>
<summary>Details: what the tests try</summary>

- a value at each limit is taken, and one past it is refused with that key named;
- each letter of a set is taken, and each other one is refused;
- each value of a list is taken, and another one is refused or warned of, as the list says;
- a key written with its default gives the same script as the key left out (but for the five keys above);
- a key that is not shown is refused, and so is a spec without a required key;
- a spec of samples only builds, with the required keys alone and with all;
- each key has an example also in a spec that holds nothing but its `kind`;
- the key tables of this manual name the same keys, limits and defaults.

</details>

<!-- ==== kind cinematic: start ==== -->
## 30. `cinematic`: a scene the game plays by itself

**What it is.** The camera leaves the cockpit, vehicles drive, a voice speaks, and the picture fades from one view to the next. You
write a list of *shots*, each with its length in seconds. The tool writes the script: every fade, every change of the camera,
and every delay between them.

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

#### The map

**1. Make the map.** Copy a stock map (one that came with the game), such as `multiplayer\DM_Avalanche.mis`, and name the copy
`cin_first.mis`. Leave the file `DM_Avalanche.ted.vol` alone: it is the ground, and your map uses it too.

**Keep a copy of `DM_Avalanche.ted.vol` in a safe place.** The editor can write that file anew when it saves, and then you cannot
join other players on that map. After you have saved, put your copy back.

**2. Place the things.** Beside `cin_first.mis` make a file `cin_first.cs` with one comment line only, so that no scene starts while you
work. Start the game with its mission editor, `Starsiege.exe -me`, host the map, and place:

| what | its name |
|---|---|
| a group with one Herc in it | group `scene`, Herc `herc1` |
| a group with three or four Path Markers in a line, about 100 m apart, the first in front of the Herc | `scenePath` |
| a camera path of two points, 100 m apart, each with the speed 5 | `path1` (see "The camera path" below) |
| one drop point, far away, where the camera never looks | any. Delete the groups `DropPointGroup1` to `DropPointGroup4` and the other drop points |

Both groups stand in `MissionGroup`. Save with Ctrl+S and leave the game.

#### The spec and the script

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

#### Watching and changing it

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

#### The scene

| key | value | default |
|---|---|---|
| `where` | `own_mission` or `in_mission` | required |
| `name` | the name of the scene: letters, digits and `_`, a letter in front, at most 31 characters | required |
| `shots` | a list of 1 to 20 shots, in the order they are shown | required |
| `groups` | a list of groups of vehicles that drive together | none |
| `music` | a `.wav` file that plays from the start, on channel 1 | none |
| `widescreen` | `true` or `false`: black bars above and below the picture | `true` |
| `end` | how the scene ends: an object with `fade` and `then` | a fade of 1 second |
| `stars` | `true` or `false`: whether the stars are seen. Only for `own_mission` | as the map has them |
| `preload` | a list of blocks of the ground to load before the scene, such as `cin_ha.ted#2.dtb`. Only for `own_mission` | none |

The functions of the script start with the `name`. A map of its own has this name for its `.mis` and `.cs`.

#### A shot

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
| `code` | one text holding lines of script of your own, the lines parted by `\n`, such as `"echo(1);\necho(2);"`. They run when the shot begins. A list is refused | none |

#### What each camera needs

`object`, `other` and every other object are written as a path from `MissionGroup` down, such as
`MissionGroup/scene/herc1`.

| key | cameras | value | default |
|---|---|---|---|
| `path` | `path` | the name of the Camera Path Rep, without a folder: letters, digits and `_`, at most 31 characters | required |
| `points` | `path` | a list of the camera points (see below) | not checked |
| `object` | the four others | what the camera looks at | required |
| `offset` | `flyby`, `dominant` | three numbers: metres to the side, ahead and up from the object | `[-6, 40, 2]` for `flyby`, `[0, -25, 12]` for `dominant` |
| `place` | `tower` | three numbers: where on the map the camera stands | required |
| `distance` | `orbit` | metres from the object, 1 to 10000 | 20 |
| `azimuth` | `orbit` | from which side, in degrees, -360 to 360. 0 is behind, 180 most likely in front | 180 |
| `incidence` | `orbit` | how steeply it looks down, in degrees, -90 to 90 | 20 |
| `other` | `dominant` | the second object: the camera looks over the shoulder of `object` towards it | required |

- **Each camera path can be used in one shot only.**
- **To find the numbers of `place`,** put a path marker there in the editor and read its position.

#### A sound of `say`

| key | value | default |
|---|---|---|
| `file` | a `.wav` file, by its name alone | required |
| `at` | seconds after the start of the shot, 0 to 600 | 0 |
| `waypoint` | counts `at` from the moment the camera is at this point of its path, 2 to 99 | from the start of the shot |
| `channel` | 2 for the first speaker, 3 for the second (2 to 3) | 2 |

- Your own sound files lie in the main Starsiege folder.
- On one channel the second sound waits for the end of the first.

#### An action of `do`

| key | value | default |
|---|---|---|
| `action` | `guard`, `attack`, `speed`, `damage`, `animation` or `drop_pod` | required |
| `who` | the vehicle, the group or the thing | required |
| `path` | for `guard`: a group of path markers it drives along, or an object it guards | required |
| `target` | for `attack`: what it attacks | required |
| `speed` | for `speed`: `low`, `medium` or `high` | required |
| `amount` | for `damage`: 1 to 999999 | required |
| `marker` | for `drop_pod`: the marker on which the pod comes down | required |
| `at` | seconds after the start of the shot, 0 to 600 | 0 |
| `waypoint` | as for a sound, 2 to 99 | from the start of the shot |

- **`animation`** starts the movement that a shape has built in, such as a door or a landing ship.
- **`damage`:** Dynamix's cinematics take 4500 to 25000 for a Herc.
- **`drop_pod`:** `who` is the vehicle in the pod.

#### A camera point of `points`

| key | value | default |
|---|---|---|
| `x`, `y`, `z` | its position in the editor, -99999 to 99999 | required |
| `speed` | its speed in metres a second, 0.000001 to 1000 | required |

#### A group of `groups`

| key | value | default |
|---|---|---|
| `group` | the group of the map in which the vehicles stand | required |
| `leader` | the vehicle that drives in front | none |
| `speed` | `low`, `medium` or `high` | `low` |
| `formation` | `line` (30 m between two) or `places`. It needs a `leader` | none |
| `places` | with `"formation": "places"`: 1 to 8 places behind the leader, each such as `{"x": 20, "y": -20}`, -1000 to 1000 | required with `places` |
| `path` | the group of path markers it drives along | it stays where it is |
| `shot` | the shot in which it sets off, 1 to 20 | from the start of the scene |
| `at` | with `shot`: seconds after the start of that shot, 0 to 600 | 0 |

In `places`, `x` is metres to the side of the leader and `y` metres ahead.

#### The end of the scene

| key | value | default |
|---|---|---|
| `fade` | seconds of the last fade out, 0.25 to 10 | 1 |
| `then` | `black`, `back` or `debrief` | `black` for `own_mission`, `back` for `in_mission` |

- **`black`:** it stays dark, as a recording should. For `own_mission` only.
- **`back`:** the cockpit comes back.
- **`debrief`:** the mission ends and its debriefing (the screen after a mission) comes. For `in_mission` only; see
  [A scene inside a mission](#a-scene-inside-a-mission).

### How one shot follows another

A shot of 12 seconds with the usual numbers, and the next one:

| second | what happens |
|---|---|
| 0 | the camera of the shot |
| 10.5 | fade out, 1 second long |
| 11.5 | the screen is dark for half a second |
| 12 | the next camera, and its fade in |

If the next shot has an object camera, its fade in waits a quarter of a second more, because such a camera can come up to a third
of a second late.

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
- **With several players** the camera takes the view of all of them. Whether a player who joined sees a camera path is not known. So
  take object cameras there.

**A scene at the end of the mission:** `"then": "debrief"` ends the mission after the scene.

- The scene does not win the mission: the *primary objectives* decide that. So set them first, as `win()` of a `campaign_mission`
  does (section 24).
- In that function, write `my_scene_play();` in the place of `schedule("forceToDebrief();", 3.0);`. Else the debriefing cuts the
  scene off after 3 seconds.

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

`ci02_convoy.json` warns about its last camera path (see Warnings below): give that path's last point the speed
0.000001 in the editor. The spec has no `points`, so the tool cannot see the speeds and the warning stays; it goes
when you add the path's `points` with that speed at the last one.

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
- a key that changes nothing: `in` of the first shot of an `own_mission`, `out` and `black` of the last shot, `black` and `colour`
  with a cut.

### Not offered

- **The camera paths themselves,** and everything else in the `.mis`.
- **The length of a sound.** The tool does not see your files. Write the seconds down before you begin.
- **A change of the sky,** the combat camera and a locked keyboard. Write such lines into `code`.
- **A dedicated server.** Nothing starts an `own_mission` scene there.

<details>
<summary>Evidence and details: where each command comes from, and how a path's length is reckoned</summary>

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
  0.65 s is a fit; that every path starts from rest was also read in the program [E, 1.004]. A change of speed takes the camera a
  moment more, which the tool leaves out.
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
stands on each map and what each script is to do.

You give a thing a name once. The group `Raiders` on the map is the group that the objective "destroy" means and the group that the
script sends along a path.

**What this tool makes of it:** the scripts, and a list of everything that does not fit together. **It does not make the map files
(`.mis`).** They come from the same project file by a second tool, `tools/from_reconstruction/scripts/mission_to_spec.py` (step 3 below).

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
2. Write the script: `python3 -I tools/cs_gen.py project dm.ssproject.json my_folder`. You get
   `my_folder/multiplayer/DM_My_First.cs`.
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
| `terrain` | the ground: `{"map": "HA0"}` or `{"own": "MyLand", "world": "Mars"}` |
| `script` | the keys of `campaign_mission` (section 24) or of `map_script` (section 5), without those that follow from the project |
| `groups` | groups of vehicles, each with `id` and `name`. For a campaign only |
| `objects` | what stands on the map, below |
| `own_code` | `true`: your own code is in `<name>_code.cs` (section 24). For a campaign only |
| `own_mis` | `true`: you bring the `.mis` yourself |
| `planet` | for a campaign, when it is not that of the ground |

- **`terrain` with `map`** takes the ground of one of the 24 multiplayer maps or the 35 campaign missions of the game.
- **`terrain` with `own`** takes your `MyLand.ted.vol`. `world` is the planet whose sky it gets.
- **A group** can also have `class` (the Script Class) and `patrol` (`"@"` and the `id` of a path).
- **With `own_mis`,** leave out `terrain`, `groups` and `objects`, and write whole paths in the script. A campaign needs `planet`
  then, and a team map needs `teams` in its script.

#### Keys that stand elsewhere, and `"@"`

**Leave these out of `script`:** `name`, `mission_name`, `planet`, `next_mission`, `own_code`, `mis_made`, `patrols`, `author`, `exe`
and `line_end`. They stand elsewhere in the project or follow from it. The next mission is the next one of the list. The teams of a
map are those with a drop point.

**`"@"` and an `id`** can stand in these places:

- in a script: `destroy`, `first_nav`, `border.center` and `drop_points[].name`;
- in `group` of a vehicle and in `patrol` of a group.

With `destroy` the tool takes the Script Class from the group: its `class`, or else its name.

### The objects

Each has an `id`, a `kind`, and `x` (to the east) and `y` (to the north) in metres from the middle of the map. The name in the
`.mis` is `name`, or the `id` without one. There is no height: the tool that makes the `.mis` puts each thing on the ground.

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

Each message begins with the place of the key. **Places are counted from 0:** `missions[0].objects[2].group` is the key `group` of
the third object of the first mission.

- **`REFUSED:`** the scripts are not written.
- **`warning:`** they are written, and something will probably not be as you want it.
- **`note:`** good to know.

**Two kinds of refusal:**

- **The file is not even opened** when it has another `format`, a key or a word that this version does not know, or a text where a
  number belongs. It may come from a newer tool.
- **Everything else** is told when you build, all at once. So a project that is only half done can be saved and opened.

### Refusals

Everything the sections of the scripts refuse is refused here too. The tables below hold what is refused besides.

#### Names and paths

| refused | why |
|---|---|
| an `"@"` that nothing has, or that means a thing of another sort | the script would name something that is not there |
| a path in a script that the `.mis` will not have | the same |
| `destroy` for a group without a vehicle | the objective could never be completed |
| `destroy` for a group whose name cannot begin a function, such as `1st` | give the group a `class` |
| two things with one path, or one `id` | a script reaches only the first |
| a name the `.mis` has already: `Volumes`, `world`, `Environment`, `Turrets`, `triggers`, `PowerGenerators`, `BlueBase`, `PurpleBase`, `DropPointGroup` | the game's scripts and the other tool use them |
| a mission named like the file for another one's code | your code would be written over |

#### What stands on the map

| refused | why |
|---|---|
| a mission of a campaign without a drop point | the player could not start |
| a map without the drop points and flags of its game; a team in `teams` without a drop point | players could not start, or not score |
| a first nav marker that is `hidden` | the player could not see it |

Also refused: a place beyond 12288 m, `above` below 0, a flyer without `above`, and a number that is no vehicle.

#### Keys in the wrong place

| refused | why |
|---|---|
| `next_mission` in a script, whether that mission exists or not | the order of the list says it |
| `ai_respawns` or `orders` on a map without `own_mis` | a map from a project has no computer vehicles yet |
| `triggers` on a map without `own_mis` | its only triggers are those of its pads and flags |
| `orders` or `triggers` in another kind of script than `map_script` | only `map_script` has them; in the other kinds the functions belong to the library of the mode |

### Warnings and notes

- A primary objective that nothing completes: it has no `destroy`, and the mission no `own_code`.
- A nav marker, and no `first_nav`. More than one marker, and none hidden. No marker at all.
- A flyer less than 3 m over the ground, or on a path without `above`.
- `planet` is not that of the ground.
- News or an event that nobody can read, or that comes twice (section 25).
- Your `<name>_code.cs` is not there, or has no `init()`.
- Your `<name>_code.cs` has a function that the tool writes too, or a function for a Script Class that no vehicle has.
- Your own `.mis` was not looked at.
- A campaign mission on ground of the game. The `.mis` names it with its folder. Multiplayer maps do so, but no campaign mission that
  uses it so has been tried.

**Give the folder, and the tool looks into it.** Then your `<name>_code.cs` is read. Your own `.mis` is read too when `mis_tree.py`
lies beside `cs_gen.py`: a path that it does not have is refused, and so is a `.mis` without a drop point.

### Building again: `ss-built.txt`

**Change the project file, not the scripts, and put your own code into `<name>_code.cs`.** The tool never writes that file. If you
gave a mission a new name, rename its code file yourself.

Beside the scripts lies `ss-built.txt`. It lists each script with its sha256, a number that changes when one letter of the file
changes. At the next build:

| the file | what happens |
|---|---|
| is as the last build wrote it | it is replaced |
| was changed since, or was not written by this tool | **nothing at all is written.** The tool names the file |
| is not there | it is written |
| comes from an earlier build, and the project makes it no more | it stays, and the tool names it |

If a file of the last row was changed since, the tool says that too: look for your own code in it. The command
`sha256sum -c ss-built.txt` compares the files too.

### Not offered

- **The `.mis`, and what only its maker can know:** heights, a thing in bad ground, whether your `.ted.vol` is there.
- **Whether the paths in your own code are right.** `cs_lint.py --mis` looks at that once you have the `.mis`.
- **Buildings, triggers, computer vehicles on a multiplayer map, camera paths.** The format has no place for them yet. Use
  `own_mis`.

### For a page

This is for programmers who read project files in a page of their own. These functions are pure (they read and write no files) and
written to be ported line for line, as in section 10:

| function | gives |
|---|---|
| `check_project(project, facts, at_hand)` | `{"opening", "errors", "warnings", "notes"}`, each a list of messages. With something in `opening` nothing else was looked at |
| `project_files(project, facts)` | the scripts, as `build_files()` gives them |
| `project_spec(project, facts)` | the spec for `campaign_folder` or `map_script` that the project means |
| `project_still_to_make(project)` | the files that are not made here: `[path, "tool" or "you", what it is]` |
| `project_plan(project, made, old, there)` | what a build does with a folder, and the new `ss-built.txt`. The caller works out the sha256 |

- `at_hand` is `None` (`null`) when nobody looked into the folder. Else it is
  `{"mis": {name: [paths]}, "drops": {name: number}, "code": {name: text}}`, names and paths in lower case, with `/` in the paths.
  `drops` is how many drop points (`SimDropPoint`) that `.mis` has. It may be left out.
- The scripts get `"own_code": false` when the project does not have `own_code`. So they never have the marked place for your code:
  it would stop the next build.
- `isinstance(v, (int, float))` in `is_number()` is `typeof v === 'number'`. A number as large as `1e999` is endless and is refused.

<details>
<summary>Evidence and details: what the format takes from the game</summary>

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

A function for a vehicle is found by the vehicle's name too, not only by its Script Class. So a function for a vehicle's name brings
no warning.

</details>
<!-- ==== project files: end ==== -->

## How we know

The tags stand in the folded blocks, beside the fact they belong to.

| Tag | Known from |
|---|---|
| none | experienced scripters |
| [S] | the scripts and documents that came with the game |
| [C] | community scripts and documents, credited by handle |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

- "A proposal" is a solution worked out for this tool, not taken from a script.
- A version in a tag is the version of the game it was seen or read on.
- "Retail 1.000" is the game as sold. "1.003r" is the community's `Starsiege.exe` of 2021, which prints `V 001.003r`.
- "Not run" means that nobody has tried it in the game for this page. "Not known" means that no answer was found.
