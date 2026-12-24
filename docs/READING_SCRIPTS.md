# Reading a script

How to read a Starsiege script before you change it, review it or describe it. Start with the short example below. Then
follow the eight steps in order.

**Words used on this page**

| Word | Meaning |
|---|---|
| function | a named piece of script, written `function myName() { ... }` |
| definition | the place where a function is written. One name can have several |
| in effect | the one definition that the game uses |
| callback | a function that the game calls when something happens, such as `vehicle::onDestroyed()` |
| library | a script of ready-made functions that maps load, such as `DMstdLib.cs` |
| `exec()` | the command that loads another script |
| chain | the files loaded for a map, in order. The map script comes last |
| top level | the lines of a file that stand outside every function |
| stock | made by Dynamix, shipped with the game |
| `.mis` | the mission file: the map's objects |
| dedicated server | a server that runs on its own, from a server file |
| `%player.numKills` | a value kept on a player, named after the dot |
| scoreboard | the table of players and points. A function fills each column |
| syntax error | a typing mistake that the game cannot read past |

**On this page**

- [Start here](#start-here)
- [The steps, in this order](#the-steps-in-this-order)
  (step [1](#1-what-is-it-meant-for), [2](#2-what-is-the-order-of-execution),
  [3](#3-what-does-the-map-inherit-and-which-definition-is-in-effect),
  [4](#4-who-calls-it), [5](#5-follow-a-value-to-where-it-changes),
  [6](#6-read-the-scoreboard-the-same-way), [7](#7-is-it-called-at-all),
  [8](#8-say-what-you-read-with-file-and-line))
- [The tool](#the-tool)
- [A worked reading: the Kills column of a stock map](#a-worked-reading-the-kills-column-of-a-stock-map)
- [Wrong readings, and the step each one skipped](#wrong-readings-and-the-step-each-one-skipped)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read: sources and rare cases.

## Start here

The tool `cs_read.py` does most of the reading for you. It needs Python 3 and does not start the game.

1. Ask it about a whole map:

   ```
   python3 -I tools/cs_read.py MAP.cs
   ```

2. Then ask it about one function of that map:

   ```
   python3 -I tools/cs_read.py MAP.cs --function getKills
   ```

On Windows, type `python -I` in place of `python3 -I`.

For the stock map `WAR_Martian_Standoff.cs`, the second answer contains these lines (shortened):

```
   1. WAR_Martian_Standoff.cs:349        IN EFFECT
   .numKills: set to 0 in initGlobalVars() (WAR_Martian_Standoff.cs:92);
              raised by 1 in vehicle::onDestroyed() (WAR_Martian_Standoff.cs:209)
```

Read it like this: `getKills()` is written at line 349 of the map. It returns `.numKills`. That value goes up at line
209, when a vehicle is destroyed. Open the file at line 209 to see which kills count.

**A working script shows how a thing is done.** The names say what things are, and the authors wrote comments. A few
fixed rules decide what is loaded. Decades of working maps and libraries are written this way.

**Do not answer too early.** Nearly every wrong statement about a script comes from skipping a step. People answer from
a search hit, a count, another file of the same name, or one function read alone.

<details>
<summary>Where other things are written</summary>

- This page is the home of the reading steps, the tool that does them and a worked reading.
- The rules that the steps rest on: [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), the two fundamental rules and sections 1.7, 2.0 and 4; and [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md).
- What each game type's maps are made of: [`corpus-map-scripts.md`](../skills/starsiege-cs-scripting/references/corpus-map-scripts.md).

</details>

## The steps, in this order

### 1. What is it meant for?

**Read the start of the file name first.** `DM_`, `CTF_`, `WAR_`, `C&D_` or `RACE_` names a game type. Other prefixes
name the clan, league or server that the map was made for.

**Then read the author's own words:**

- the comments at the top of the file;
- `$missionName`;
- the line `setGameInfo("... GAME TYPE: ...")`;
- the welcome text, a `say()` in `player::onAdd()`;
- the team settings in `setDefaultMissionOptions()`, which count only for a game made on the Create Game screen.

**Odd names are usually explained there.** One map's welcome line says "you earn scarps (credits)". So its scoreboard
function `getScarps` shows the player's credits.

<details>
<summary>Evidence and details</summary>

- Only the Create Game screen calls `setDefaultMissionOptions()`. On a dedicated server the server file's values count
  [E, retail 1.000 and 1.004].
- The map with the scarps is `C&D Into The Light.cs` [C].

</details>

### 2. What is the order of execution?

**The game loads the files in one fixed order, the chain. That order decides everything.**

1. **When the game starts:** `console.cs` and the files it loads. On a dedicated server, the server's own file and
   `server.cs` come last.
2. **For every mission:** the function `loadMission()` in `stdlib.cs` does these things in turn:

   1. load `missionStdLib.cs`;
   2. call `setAllowedItems()`;
   3. load the map script;
   4. load the `.mis`;
   5. call `onMissionPreLoad()`, then `initScoreBoard()`, then `onMissionLoad()`.

`cs_read.py` prints this order for your map.

**While you read, keep four rules in mind:**

- The map's top-level lines run in the order they are written. Each `exec()` loads its library at that point.
- An `exec()` inside a function loads its file only when that function runs.
- A volume is a `.vol` file: many game files packed into one. If an unpacked copy of a file lies beside the volume,
  the game loads the unpacked one.
- If you do not have a file that the map loads, its content is unknown. Say so. Do not guess.

<details>
<summary>Evidence and details</summary>

- Each step and what it loads: [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md) 2.0 and [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 7.
- Version 1.004 calls `setAllowedItems()`. Retail 1.000 has no such call [S].

</details>

### 3. What does the map inherit, and which definition is in effect?

**A map has every function that was loaded before it.** A simple `DM_` map writes no scoreboard of its own. It has the
one in `DMstdLib.cs`, and that library's `player::onAdd()` and `vehicle::onDestroyed()` too.

So never judge a map by its own file alone. Ask what its chain has.

**For each name, only the definition loaded last is in effect:**

| Where the function is written | What happens |
|---|---|
| in the map, below its `exec()` lines | it replaces the library's |
| in the map, above its `exec()` lines | the library's replaces it |
| twice in one file | the later one counts |
| inside another function or block | it exists only once that code has run |
| in or below a file's first syntax error | the game never defines it |

The last row covers the whole function or block that holds the error, and everything below it in that file.

<details>
<summary>Evidence and details</summary>

- What a map inherits: [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md) 2.0.
- What a syntax error costs: [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md) 1.7 [R, 1.003r and 1.000].

</details>

### 4. Who calls it?

To call a function means to make it run.

- **The game calls the callbacks by name:** `onMissionStart()`, `player::onAdd()`, `vehicle::onDestroyed()`,
  `<name>::trigger::onEnter()` and others.
- **The libraries call the rest:** `initScoreBoard()`, `setRules()`, `getPlayerScore()`.

**When a map writes one of these again, it replaces the library's whole function.** Nothing of the library's version
is left. Read the map's version, not the library's.

### 5. Follow a value to where it changes

**A function that returns `%player.numKills` tells you nothing by itself.** You need to know what raises the number.

1. Find every line that sets or raises `.numKills`.
2. For each line, note which function it is in.
3. Read the conditions (`if`) around the line.

The function and its conditions say what is counted.

### 6. Read the scoreboard the same way

1. Find the `initScoreBoard()` that is in effect (step 3).
2. List its columns. A script may set two layouts, one with teams and one without.
3. For each column, find the function that it names (step 3).
4. Follow the values of that function (step 5).

### 7. Is it called at all?

**A name matters only where something that the game runs calls it.** The game runs:

- the top level of each loaded file;
- the callbacks, which it calls by name;
- the functions that the scoreboard's columns name;
- whatever those call in turn. Only definitions in effect count.

**A function that nothing calls needs no definition.** It also needs nothing that it would have called. An example: a
map has its own `initScoreBoard()`, which names neither `getPlayerScore` nor `getKills`. That map has no use for
either, whatever its library still defines.

Ask this before you say that a map lacks something.

**Then look for names from outside the chain.** Such a name is called, but no loaded file defines it and it is no
command of the game. It works only if an earlier map on the same server left it defined. When the map runs alone, the
console prints `Unknown command`.

### 8. Say what you read, with file and line

**Name the file and the line, so that others can check you.**

"Not defined" and "nobody does this" are large claims. The first speaks about every file of the chain, the second about
every script you have. Make them only after you have read all those files as text.

A search or an index can mislead you: it may stop at a syntax error, or find a different file of the same name.

## The tool

`cs_read.py` does steps 1 to 7 from the files. It reads only. To find mistakes, use the checker, `cs_lint.py`.

```
python3 -I tools/cs_read.py MAP.cs
python3 -I tools/cs_read.py MAP.cs --lib FOLDER
python3 -I tools/cs_read.py MAP.cs --lib other/MyLib.cs
python3 -I tools/cs_read.py MAP.cs --function getKills
python3 -I tools/cs_read.py MAP.cs --server Server_X.cs
```

| What you add | What it does |
|---|---|
| `--lib FOLDER` | also looks in this folder, for example one with the game's unpacked scripts |
| `--lib other/MyLib.cs` | adds one library that is not in the map's folder |
| `--function getKills` | shows every definition of one function, the one in effect, and whether anything the game runs calls it |
| `--server Server_X.cs` | puts a dedicated server's own file into the chain |
| `--as server` | reads the file as that kind; also `map`, `library`, `client` |

### What it prints for a map

1. What the map is meant for.
2. The order of execution, from `console.cs` to the calls that `loadMission()` makes.
3. What the map inherits, library by library.
4. The map's own functions, and what each one replaces. It also shows which are lost to a later `exec()` or a syntax
   error.
5. The callbacks in effect, each with its file.
6. The scoreboard: every column's function, its body, and where its values change.
7. What is outside the chain.

### Other kinds of script

It also reads server files, libraries and key maps. A `KIND` line under the title says what the file is. The reading
then shows the file where the game runs that kind. `KIND: not known` means that the file does not tell. Use `--as` then.

<details>
<summary>Evidence and details</summary>

- It looks for a library in the map's folder, then among the `--lib` files, then in the `--lib` folders.
- A file given with `--lib MyLib.cs` is read where the map loads it, as one of the map's own.
- A stock library that is not at hand is known by its function names only.
- `--function` also prints the body of the definition in effect.
- The callbacks part lists every `<kind>::onX` event that the engine calls ([`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 4).
  `turret::onAttacked()` and `trigger::onAdd()` are among them.

</details>

## A worked reading: the Kills column of a stock map

**The question:** what does the Kills column of stock `WAR_Martian_Standoff.cs` count?

1. **What is it for?** The prefix is `WAR_`. The map is for team play only: `setDefaultMissionOptions()` sets
   `$server::TeamPlay = True` and `$server::AllowDeathmatch = False` (lines 99-100).
2. **What does it load?** It loads `multiplayerStdLib.cs` and no other library. The deathmatch library is not in its
   chain, so the map inherits nothing from `DMstdLib.cs`.
3. **Which scoreboard?** The map has its own `initScoreBoard()` (line 316). Its Kills column names `getKills`.
4. **What does the function return?** `getKills()` is in the map too (line 349):

   ```
   if( %player.numKills != "")
      return %player.numKills;

   return "0";
   ```

5. **Where does `.numKills` change?** In two places. `initGlobalVars()` sets it to 0 for every player (line 92). The
   map's own `vehicle::onDestroyed()` raises it by 1 (line 209). That function replaces the library's.
6. **Under which conditions?** Two `if` lines stand around the `++` that raises it:
   - `getTeam(%destroyer) != getTeam(%this)`: the two vehicles are on different teams.
   - `playerManager::vehicleIdToPlayerNum(%destroyer)` is not 0: a player drives the destroyer.

**The answer:** the column counts vehicles of the other team that a player's vehicle destroyed. The other team's AI
(vehicles driven by the computer) count too. The player's own team never counts.

Every part of that answer is a line of the script. None of it needs a game run.

<details>
<summary>Evidence and details</summary>

All of this is read in the stock scripts [S].

- The settings in `setDefaultMissionOptions()` are for the Create Game screen. The dedicated server's side is stock
  `Server_WAR.cs`. It sets `$server::TeamPlay` true (line 62) and allows Red and Yellow only (lines 91-94).
- The whole player table: Team `getTeam2`, Kills `getKills`, Buildings Destroyed `getBuildingsDestroyed`.
- The team table: Structures Remaining `getRemainingStructures`, Total Kills `getTeamKills`.
- All five functions are defined in the map.

</details>

## Wrong readings, and the step each one skipped

Each of these sounds right. Each was wrong, because a step was left out.

| The wrong statement | What the script said | Step skipped |
|---|---|---|
| "This column's function is defined nowhere; a typo." | It was in the same file, below a syntax error. The welcome line explained its name. | 1, 3 |
| "These maps exec only `multiplayerStdLib.cs`." | True of one file. Another file of the same name execs two more libraries. | 2, 8 |
| "What does the Kills column count? A game run must show it." | The map's own `vehicle::onDestroyed()` raises the count under two conditions, in plain sight. | 5 |
| "The board has these seven columns." | It has two layouts, of five and four columns: one with teams, one without. | 6 |
| "Only 42 of the map files define this function, so most maps lack it." | Most maps inherit it from a library. Count by chain, never by file. | 2, 3 |
| "No file of this map's chain defines the function: a gap." | Nothing the map runs calls that function: it needs none. | 7 |
| "A `C&D_` map is a deathmatch map with extras." | Its prefix and its GAME TYPE line name a game type of its own, Command & Destroy. | 1 |
| "To count only some kills in a `C&D_` map, add this condition." | The Command & Destroy maps already count kills their own way. | all |

**The last one was worked out, not read.** Before you invent a way, read the scripts that already do the thing.

<details>
<summary>Evidence and details</summary>

- **The function below the syntax error:** the game never defined it either.
- **The two layouts** are set in the two branches of `if ($server::TeamPlay == "True")`.
- **Counting by chain:** over 800 maps of the collection behind these pages have `initScoreBoard()` because
  `DMstdLib.cs`, which they exec, defines it.
- **A game type of its own:** Command & Destroy has its own rules in the script.
- **Kills in Command & Destroy:** the Kills column names `getAllKills()`, which returns
  `getKills(%player) + %player.extraKills` ([`corpus-map-scripts.md`](../skills/starsiege-cs-scripting/references/corpus-map-scripts.md), "Command & Destroy") [C].
- **Whose maps they are:** the collection holds 28 Command & Destroy map scripts, for 18 maps: ten maps are there in
  two versions. All 28 name Gen. Raven [M.I.B.] as their author. Seven of them were changed by others, and say in the
  game who made that map: five name Ghost Velax, two the Tarazedi Alliance Mapper's Craft [C].

</details>

## How we know

| Tag | Meaning |
|---|---|
| [S] | read in the stock scripts |
| [C] | read in the community's scripts |
| [R, 1.003r and 1.000] | seen in a game run, on these versions of the game |
| [E, retail 1.000 and 1.004] | read in the game's own code, in these versions; not seen in a run |

What has no tag is a rule of the script language, or can be read in the script that the sentence names.
