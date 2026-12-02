# Reading a script

**Home of:** how to read a Starsiege script before changing, reviewing or describing it: the fixed steps, the tool
that does them (`scripts/cs_read.py`), and a worked reading. **Not here:** the rules the steps rest on (SKILL.md, the
two fundamental rules and sections 1.7, 2.0 and 4; `handlers.md`); what each game type's maps are made of
(`corpus-map-scripts.md`).

The scripts are plain: their names say what things are, their authors wrote comments, and a handful of fixed rules
decide what is loaded. Decades of working maps and libraries are written this way, so a working script is the reference
for how a thing is done. Nearly every wrong statement about a script comes from skipping a step below: answering
from a search hit, a count, a file of the same name, or one function read alone.

## The steps, in this order

1. **What is it meant for?** Read the file name's prefix (`DM_`, `CTF_`, `WAR_`, `C&D_`, `RACE_` ...: a game type, or
   the clan, league or server the map was made for), then the author's own words: the comments at the head of the
   file, `$missionName`, the `setGameInfo("... GAME TYPE: ...")` line, the welcome `say()` in `player::onAdd`, and
   the team settings in `setDefaultMissionOptions()`. Odd names are usually explained there (a map whose welcome line
   says "you earn scarps (credits)" has a column function `getScarps`).
2. **What is the order of execution?** It is one chain, and it decides everything. At game start `console.cs` runs
   top to bottom and execs its files: the string tables, `squadActions.cs`, `stdlib.cs`, `datLoad.cs` (the data
   scripts and `autoexec.cs`), and on a dedicated server that server's own file and `server.cs`. Then, for every
   mission, `loadMission()` in `stdlib.cs` execs `missionStdLib.cs` and the map script; the map's top-level
   statements run in the order they are written, each `exec()` loading its library at that point; and last
   `loadMission()` calls `onMissionPreLoad()`, `initScoreBoard()` and `onMissionLoad()`. An unpacked file beside a
   volume is the one loaded. An `exec()` inside a function loads only when that function runs. An exec'd file you do
   not have is unknown: say so, do not guess what it holds.
3. **What does the map inherit, and which definition is in effect?** A map is the last link of the chain. Every
   function a library or a stock script defined before it is the map's to call, and to be called by the game, as if
   the map had written it: that is what a library is. A simple `DM_` map writes no scoreboard, no `player::onAdd`, no
   `vehicle::onDestroyed`: it has `DMstdLib.cs`'s. For each name the definition in effect is the one loaded last, and
   only that one: a map's function written below its `exec()` lines replaces the library's; written above them, it is
   itself replaced; the same name twice in a file, the later; a function written inside another function or block
   exists only once that code has run; and nothing below a file's first syntax error is defined at all. So never
   judge a map by its own file alone: ask what its chain has.
4. **Who calls it?** The game calls callbacks by name (`onMissionStart`, `player::onAdd`, `vehicle::onDestroyed`,
   `<name>::trigger::onEnter` ...); the libraries call the rest (`initScoreBoard()`, `setRules()`,
   `getPlayerScore()`). A map that defines one of them again has replaced the library's whole function: read the
   map's, not the library's.
5. **Follow a value to where it changes.** A function that returns `%player.numKills` says nothing by itself. Find
   every line that sets or raises `.numKills` and the function each line is in: that function, and the conditions
   around the line, say what is counted.
6. **Read the scoreboard the same way.** The `initScoreBoard()` in effect, its columns (a script may set two layouts,
   one with teams and one without), the function each column names (step 3), and that function's values (step 5).
7. **Is it called at all?** A name matters only where something the game runs calls it. The game runs the top level
   of each loaded file, the callbacks it calls by name, and the functions the scoreboard's columns name; from there,
   only definitions in effect. A function that nothing calls needs no definition and needs nothing it would have
   called: a map with its own `initScoreBoard()` that names neither `getPlayerScore` nor `getKills` has no use for
   either, whatever its library still defines. Ask this before saying a map lacks something.
   **What is outside the chain?** A name that is called, that no loaded file defines and that is no command. It answers only if an
   earlier map on the same server left it defined; alone, it prints `Unknown command`.
8. **Say what you read, with file and line.** "Not defined" and "nobody does this" are statements about every file
   of the tree, read as text: a search or an index may stop at a syntax error or find a different file of the same
   name.

## The tool

```
python -I scripts/cs_read.py MAP.cs                      # add --lib <folder with the game's unpacked scripts>
python -I scripts/cs_read.py MAP.cs --function getKills  # every definition of one function, the one in effect, its body,
                                                         # and whether anything the game runs calls it at all
```

It does steps 1 to 7 from the files and prints seven parts: what the map is meant for; the order of execution, from
`console.cs` to the calls `loadMission()` makes; what the map inherits, library by library; the map's own functions
with what each replaces (and which are lost to a later `exec()` or a syntax error); the callbacks in effect, each
with its file; the scoreboard with every column's function, its body and where its values change; and what is
outside the chain. `--server Server_X.cs` puts a dedicated server's own file into the chain. A library is looked for in the map's folder, then in the `--lib` folders;
a stock library that is not at hand is known by its function names only. It reads; `cs_lint.py` checks.

## A worked reading: what does the Kills column of stock `WAR_Martian_Standoff.cs` count?

1. Prefix `WAR_`; team play only (`$server::TeamPlay = True`, `$server::AllowDeathmatch = False`).
2. It execs `multiplayerStdLib.cs` and nothing else: the deathmatch library is not in its chain, so nothing of
   `DMstdLib.cs` is inherited.
3. `initScoreBoard()` is the map's own (line 316). Its player table is Team `getTeam2`, Kills `getKills`, Buildings
   Destroyed `getBuildingsDestroyed`; its team table Structures Remaining `getRemainingStructures`, Total Kills
   `getTeamKills`. All five functions are defined in the map.
4. `getKills()` (line 349): `if( %player.numKills != "") return %player.numKills; return "0";`
5. `.numKills` changes in two places: set to 0 for every player in `initGlobalVars()` (line 92), raised by 1 in the
   map's own `vehicle::onDestroyed()` (line 209), which replaces the library's.
6. The lines around that `++`: only when `getTeam(%destroyer) != getTeam(%this)`, and only when
   `playerManager::vehicleIdToPlayerNum(%destroyer)` is not 0.

So the column counts vehicles of the other team destroyed by a player's vehicle, the other team's AI included, the
player's own team never. Every part of that answer is a line of the script; none of it needs a game run.

## Wrong readings, and the step each one skipped

| The wrong statement | What the script said | Step skipped |
|---|---|---|
| "This column's function is defined nowhere; a typo." | It was defined in the same file, below a syntax error (so the game never defined it either), and the welcome line named what it was. | 1, 3 |
| "These maps exec only `multiplayerStdLib.cs`." | True of one file; another file of the same name execs two more libraries. | 2, 8 |
| "What does the Kills column count? A game run must show it." | The map's own `vehicle::onDestroyed()` raises the count under two conditions, in plain sight. | 5 |
| "The board has these seven columns." | Two layouts of five and four columns, set in the two branches of `if ($server::TeamPlay == "True")`. | 6 |
| "Only 42 of the map files define this function, so most maps lack it." | A map is not its file: 810 maps have `initScoreBoard()` because `DMstdLib.cs`, which they exec, defines it. Count by chain, never by file. | 2, 3 |
| "No file of this map's chain defines the function: a gap." | Nothing the map runs calls that function: it needs none. | 7 |
| "A map of this kind is a deathmatch map with extras." | Its prefix and its GAME TYPE line name a game type of its own, with its own rules in the script. | 1 |
| "To count only some kills, add this condition." (worked out, not read) | Twenty-eight working maps of that game type already count kills and credits their way. | all: read the scripts that do it first |
