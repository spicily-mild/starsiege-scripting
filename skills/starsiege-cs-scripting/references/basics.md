# Basics card: read before writing a line of Starsiege script

A line with no tag is settled knowledge of the game, from players and scripters who know it well; tags: [S] the stock
scripts, [C] community scripts, [R] seen in a game run (with the exe version), [E] read in the exe. Evidence in full:
`STARSIEGE_SCRIPTING.md` and `SERVERS_AND_LIFECYCLE.md`.

## The words: the M.I.B. Scripting Tutorial's (Com. Sentinal [M.I.B.])

The tutorial is small (13 chapters) and it is where these basics are explained. Use its words, and read the chapter
before writing about its subject (the line numbers below are those of the tutorial's plain-text copy).

| ch. | line | subject | its words |
|---|---|---|---|
| 1 | 5 | functions | a function "activates" when something happens; arguments; commands end in a semi-colon; a script class in front makes a function specific (`pinball::structure::onScan`); trigger functions `onEnter`, `onContact` (the contact rate), `onLeave` |
| 2 | 107 | vehicle and player ID's | a player ID (`%player`) and a vehicle ID are different things; `playerManager::vehicleIdToPlayerNum`, `playerNumToVehicleId`; anything placed in the mission editor (structure, turret, AI) has a vehicle ID |
| 3 | 165 | basic commands | `say("Everybody", 1, ...)`, `healObject` (negative hurts), `setPosition`, `messageBox` (0 = all), `reloadObject`, `blast`, `setTeam(v, *IDSTR_TEAM_BLUE)` |
| 4 | 194 | checking for conditions | `if()` checks, `==`, `!=`, `&&`, `else if`, `else`; `getHudName`, `getTeam`, `getSquad`, `getName`, `getVehicleName`, `getPosition`, `getDistance` |
| 5 | 385 | global and local variables | local (`%`), global (`$`); a local is a player ID, a vehicle ID or a constant variable; a variable given a command value (`%destination = randomInt(1,2);`); `@` joins text |
| 6 | 549 | advanced commands | `getTerrainHeight`, `dropPod`, `cloneVehicle` (set it equal to a variable), `randomTransport`, `setShapeVisibility`, `playSound`, `damageObject`, `damageArea`, `schedule` and concatenation, `setHudTimer`, `reDrop`, `deleteObject`, `missionEndConditionMet` |
| 7 | 841 | defining objects with global variables | `$x = getObjectId("Missiongroup\\name");`; a folder as `"Missiongroup/folder"` |
| 8 | 946 | AI vehicles | the pilot function (`Pilot Name { id = 28; ... };`), `setPilotId`, the `order` forms, guarding a path, `vehicle::onArrived`; keep the death messages when you write `vehicle::onDestroyed` |
| 9 | 1343 | making your own functions | a custom function, run by its command line |
| 10 | 1507 | dot-operator variables | `%vehicleId.variable`, `%player.variable`: two variables attached to each other, the one that owns it before the dot, the variable after; a player's last while the player is in the server, a vehicle's go with the vehicle; every variable holding the same vehicle ID names the same one; `%player.kills` is not `%vehicleId.kills` |
| 11 | 1633 | creating new objects from the script | `newObject("Name", herc, 28)`; structures from a shape file; delete what you made (AI ghosts) |
| 12 | 1732 | commands for everybody in the server | the `for()` statement over `playerManager::getPlayerCount()` |
| 13 | 1847 | the console and syntax errors | the line number of a syntax error on the Create Game screen |

## How to work

1. **Find a script that already does it first** (the skill's `corpus-usage.md`, the M.I.B. documents) and cite
   it. If none does, say "untested idea". A command not in `cs_command_reference.csv` does not exist.
2. **One new thing per run**, then read the result.
3. **After every run:** `log_errors.py <console.log>` (in the skill's `scripts/`).
   Never call a run good while it prints errors.
4. **Run `cs_lint.py`** on every file before it goes into the game.
5. **The exe is not the authority:** settled knowledge, the stock scripts and the community scripts decide.
6. **Write every name with its symbol, every time:** `$global`, `%local`, `function()`. A name with no symbol is the
   bare name of an object (a vehicle named by `newObject("Name", ...)`, a `Pilot Name { ... };` block, which the M.I.B.
   tutorial calls the pilot function): say so. Say what a variable holds (a player ID, a vehicle ID, text) before
   putting a dot after it: only an existing object takes a dot-operator variable.

## Loading and maps

- A loose `.cs` beats the one inside a volume. The last definition loaded wins, so your names must not collide.
- `onMissionLoad` runs when the mission loads; `onMissionStart` when the first player drops in.
- A map is a `.mis` (a copy of a stock one, or one made or changed in the mission editor, where objects such as
  triggers are placed) and a `.cs` of the same name. Never copy or change a stock `.ted.vol`
  (clients whose copy differs cannot join). The `.ted.vol` is the terrain; the `.mis` points to it and holds the default objects; the planet's
  `Terrain\*.Sim.vol` holds textures and sky. A dedicated server needs all four files. A client whose `.ted.vol` differs
  from the server's by one byte is refused at the join (`Could not verify Terrain`) [R, 1.000 server, 1.003r client].
- A file new to a running game needs `appendSearchPath();` (or Multiplayer from the main menu) before `exec`. Retail
  1.000 has no such command (it returns `False` there and the file stays unfound) [R, 1.003r and 1.000].

## Variables and text

- Keywords are lower case only: `If` or `Function` is a syntax error that loses the rest of the file. Names are not
  case-sensitive. `=` assigns, `==` compares, 0 is false. `if` reads text as True/False or as a number: `"abc"`,
  `"0"` and `"False"` are false, `"True"`, `"1abc"` and `"0.5"` true; the empty string (an unset variable) is false:
  test `if (%x)`, not `%x == false`, which is false for it as well [R].
- A bare number is an id: vehicles are in the 8000s, players 2049 and up, the server 2048. The id the mission
  editor's tree view shows next to an object's name is for the console (`echo(getPosition(8282, z));`), not for a
  script: "It can change when the mission is reloaded" (Dynamix's DrAwkward, tJY forum, 1999) [C]. Scripts write the
  path, `getObjectId("MissionGroup/...")` [S].
- Script text for `schedule` and `eval` needs its own `;`. `schedule` runs it after the function has ended, so a `%local`
  named inside is empty: concatenate it, `"f(" @ %x @ ");"`. A `$global` named inside is read when the text runs. Two
  words need quotes inside the text.
  `schedule(text, s, object)` does not run if the object is gone by then.

## Objects, arrays, dot-operator variables

- A dot-operator variable (tutorial, chapter 10) needs an object (a player number or a vehicle id): `$team[%p] = %p;` first, then `$team[%p].kills = 0;`.
  A pilot id or a count is not an object: a dot-operator variable on it fails (`Could not locate object: 40`) [R, 1.003r].
  One never set on an object reads empty, which is not `== false`: test `!%v.flag` [R]. Where a
  pilot's values go instead is not a rule of the game: a plain array (`$pilotKills[40]`) is a proposal for a new script
  concept, in no script of the corpus.
- `$a[2049]` is `$a2049`; `$a[i, j]` is `$ai_j`; `$a[i][j]` is a syntax error. Count with `$a[$n++] = x;`.
- A dot-operator variable written as a function, `%x.f(args)`, calls the script function `dot_op_f(%x, args)`; any value
  may stand before the dot, an object or not; with no `dot_op_f` it prints `dot_op_f: Unknown command.` [R, 1.003r and 1.000].
- Players and AI on one roster: a proposal for a script to build (not built or run yet). The key is
  the player number, or for an AI the pilot id you gave it (`playerManager::vehicleIdToPlayerNum(v)` is 0 for an AI); the
  vehicle id and the score hang on the entry as dot-operator variables. What an AI's entry holds is open (a pilot id is not an
  object, above): settle it by a run when the script is built.
- Loop an array and check what exists (`if ($a[%i] != "")`); arrays beat linked lists here. Store names directly:
  `$redTeam[1] = getHUDName(%vehicleId);`. (`!= 0` is for entries that hold ids only: a name compared with a number
  counts as 0 [R, 1.004], so an entry holding a name would read as empty.)
- What `newObject` and `cloneVehicle` return is the new object's id.
- The community order for a vehicle (907 Hercs, `scripts/corpus_makers.py`): `setTeam`, `setPilotId`, `addToSet` into a group
  in MissionGroup, place it (`setPosition` above `getTerrainHeight(x, y)`: the corpus adds 24 most often, also 150, 20, 5), then `order`. MissionCleanup is rare (36 of 3,300 addToSet).

## Making AI (Console Stuff, Gen. Raven [M.I.B.])

- `newObject("AI", Herc, typeId)` with an id from the table (a wrong one crashes the game), or `cloneVehicle(v)` (needs
  the `Temp` folder), then `setTeam`, `setPilotId(v, id)` (a `Pilot` block) and `reDrop(v)`. The only exception to
  `reDrop` is a vehicle teleported to a chosen place. Give the pilot your own id, 28 or more: ids 1-15 are the
  single-player squad's, and a map's block on one did not name the pilot [R, 1.004]. A vehicle with no pilot still moves and shoots [R, 1.003r]; what AI do with
  their pilots and orders: `AI_PILOTS.md` (the skill `starsiege-ai-pilots`).
- A new vehicle starts at 0,0,0, under the ground, and falls for ever there: place it above the ground,
  `setPosition(v, x, y, getTerrainHeight(x, y) + 5)` (placed 20 m up, a Herc logged one `vehicle::onAttacked` with
  itself as attacker; 5 m up, none [R, 1.003r]). Its position reads 0,0,0 until a tick after that.
- No command sets a live vehicle's loadout. A custom one comes from a file: `%v = loadObject(name, "x.veh");` then
  `addToSet("MissionGroup", %v);` (Com. Sentinal, Desolation, Gen. Raven's C&D), then team, pilot and place it. A stock
  `.fvh` by bare name (`"Olympian.fvh"`) or `"vehicles\\Olympian.fvh"`, and a `.veh` from `storeObject`, each gave a
  vehicle [R, 1.003r and 1.000]; `vehicle::onAdd` runs inside `loadObject`; it starts at
  0,0,0. The vehicle is whatever the file holds, whatever its name. After a drop-in it moved and
  fired, and was gone after a mission change [R, 1.003r].

## Scoreboard

- **The board is a table.** A row for each joined player (and, with team play, a second table with a row per team);
  a column for each pair `$ScoreBoard::PlayerColumnHeaderN` (its title) and `$ScoreBoard::PlayerColumnFunctionN` (the
  bare name of a function), `TeamColumn...` for the team table. Each cell is that function called with the row's
  player number (or team bit), and the cell shows what it returns. `initScoreBoard()` fills in the pairs and ends with
  `serverInitScoreBoard();` once per map load. The player sorts the rows: the client keeps them in the order of the selected column, PLAYER (by name, ascending, a green up-arrow on its header) until a header is clicked; a number that changes in another column moves no row [R, 1.000 server, two 1.003r clients]. Stock `DMstdLib.cs`'s, in order:
  `deleteVariables("$ScoreBoard::PlayerColumn*");` and the same for `TeamColumn*`; the player columns in two layouts
  under `if($server::TeamPlay == "True")` / `else`; the four team columns after the branch, so set in both cases (they
  are asked only in team play); then `serverInitScoreBoard();` [S].
- **A column holds text, not a function.** `$ScoreBoard::PlayerColumnFunction3 = "getKills";` stores a name as a
  string, the way `schedule()` and `eval()` take their code as text: nothing is called and nothing is checked when
  the line runs. Each time the board updates, the game makes the call from that text for every player in turn,
  `getKills(<player number>)`, one call per row (about once a second while a player has the board open [R, 1.004]).
  So what answers is whatever function has that name at that moment: the definition loaded last, as a `$global`
  named in scheduled text is read when the text runs. A map therefore changes what a column shows without touching
  the board: it defines a function of the name the column holds. `Martian_Jailbreak.cs` writes no board, keeps
  `DMstdLib.cs`'s, and defines `getKills()` to return `%player.numKills`; 47 maps keep `DMstdLib.cs`'s board and
  define their own `getPlayerScore()` [C].
- The function is any function, an engine command or a script's own: the board calls whatever bare name the column
  holds with the row's player number and shows the return (`"randomInt"` would do). `getKills` is only the name the
  stock libraries write into a column. A map shows what
  it wants by naming a function of its own (`$ScoreBoard::PlayerColumnFunction5 = "getCredits";` with
  `function getCredits(%player) { return %player.credits; }`, Gen. Raven's C&D maps [C]). What each game type puts in
  its columns: `patterns.md`, section 9.
- **Where a stock deathmatch map counts kills: in no script.** `DMstdLib.cs`'s `vehicle::onDestroyed()` logs the
  death, says the death message and calls `antiTeamKill()` in team play; nothing on the chain defines `getKills()` or
  `getDeaths()`, so the Kills and Deaths columns are answered by the engine's commands of those names [S]. A map that
  defined neither read `getKills(2049)` 0, and after `deleteFunctions("getKills")` the call printed `getKills: Unknown
  command.` until the server was restarted [R, 1.004 and 1.000]. A script kill counted a death
  (`getDeaths()` 1) [R, 1.000]; a player's kill prints `KILL: <killer's player number> <the killed's>` on the server
  console (2048 for an AI) [R, 1.000]; `serverResetScores()`, called by stock `loadMission()`, zeroes the counts at
  each load [S, R]. Stock CTF counts its own kills in script (`getPlayerGenericKills`, `CTFstdLib.cs`) [S]; a map
  that counts differently defines its own `getKills()` (`patterns.md` 9, "How a map counts kills its own way").
- Columns are numbered from 1, left to right: stock deathmatch has Squad, Score, Kills, Deaths (1-4) and with
  team play Team first (1-5) [S, `DMstdLib.cs` `initScoreBoard()`]; a new column takes the next number. The stock
  headers are tags: `*IDMULT_SCORE_TEAM`, `*IDMULT_SCORE_SQUAD`, `*IDMULT_SCORE_SCORE`, `*IDMULT_SCORE_KILLS`,
  `*IDMULT_SCORE_DEATHS`, and for the team columns `*IDMULT_SCORE_SCORE`, `*IDMULT_SCORE_PLAYERS`, `*IDMULT_SCORE_KILLS`,
  `*IDMULT_SCORE_DEATHS` [S]; a header of your own is text. The board
  reads the headers from 1 up to the first one that is empty or unset, at most 49 [E, retail 1.000].
- A player column function gets the player number; a team column function the team's bit (Yellow 1, Blue 2, Red 4,
  Purple 8). Team columns exist only with `$server::TeamPlay` true. A cell shows any text as text, cut to the column:
  `<F2>` tags show as typed, `"two\nlines"` as `two`, a box, `lines` [R, 1.004] (an earlier picture of a board showed
  such a cell empty). The board asks the server for every cell about once a second while a player has it open, so a
  value changed on the server shows at the next look; a team column's number shows on its row even for a team with
  no players (an AI-only team's player count stays 0: it counts players) [R, 1.004].
- Build it once, never on a timer: rebuilding resets the board on the players' screens.
- The board asked 49 player columns at most (a 50th was never asked); the cell that takes a row past 800 bytes kept
  its old text; the column functions run at a player's join and while the board is open, not otherwise;
  `serverResetScores()` zeroed the deaths; without `$server::TeamPlay` true no team column is asked [R, retail 1.000].
- Team columns stop at 49 too: of 50 set, the 50th was never asked and has no header on the board [R, 1.004 and 1.000]. The board in the field shows only the columns that fit its width (with 50 short ones, `T1` and `T2`);
  the wait room's scoreboard tab shows every header, scrolled right with the Right arrow. In team play that tab has a
  team board (`TEAM`, then the team columns) above the player board, each with its own scroll bar [R, 1.004 and 1.000].
- A board may be listed the other way round: one team column per AI (headed by `getHUDName(%ai)`) and one team row per
  statistic (the team column's function returns a label for each team bit), changed in the field by
  `deleteVariables("$ScoreBoard::TeamColumn*")`, the new names and `serverInitScoreBoard()`. It worked; the team rows
  are sorted by team name, so the statistics come in the order of the team names, not of the bits [R, 1.004 and 1.000; a test layout, in no script of the corpus].
- The board has a row for each joined player only: an AI on a Pilot block with id 2050, or with the client's own
  2049, got no row and changed nothing on the player's; the board asked `getPlayerScore()` for 2049 only [R, 1.004
  and 1.000].

## Deathmatch

- In DM there are no teams: everyone fights everyone,
  whatever colour `setTeam` gives them (DMstdLib's `setTeam(%this, *IDSTR_TEAM_RED)` for players is not a team).

## Servers

- Hosted (Create Game): the host leaving ends it; the console needs `focusServer();`, then `focusClient();`. Dedicated
  (`Starsiege.exe -s Server_X.cs`): joined and left freely; its window is its console.
- AI start only when the first player drops in, and no script can start them; then they run until the next mission
  load, players or not.
- Every vehicle a script makes survives each mission change unless the script removes it: move it into MissionGroup
  (`addToSet("MissionGroup", %v);`, stock WAR), which works on every exe. Hunter's loop (delete MissionCleanup's members
  in `onMissionEnd`) catches only vehicles in MissionCleanup: 1.004 puts every new vehicle there by itself [R, 1.004 and 1.003r].
- After a mission change a dedicated server's clock races to its uptime; scheduled text fires during the race.
- Some commands work on one side only (`setTeam`, `redrop`, `dropPod`: server; `drop`: client).
- Test servers are never public (`$Server::HostPublicGame = false; $ServerHeartBeat = false;`), one per folder, few at a
  time, each stopped after its run.
- Ghost objects build up on long-running servers; AI slow down; servers cycle hourly and restart daily.
  A script can count what is left after a mission change; the AI slowing down is judged by eye.
