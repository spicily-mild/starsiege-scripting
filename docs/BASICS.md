# Basics card: read before writing a line of Starsiege script

A line with no tag is known from experienced scripters. Tags: [S] the scripts and documents that came with the game;
[C] community scripts and documents, credited by handle; [R, 1.004] a run of that version of the game (each tag names
its version: 1.000, 1.003r or 1.004; 1.003r is the community's version of 2021); [E] reading the game's program.
This is the weakest: doubt it first. The runs behind each
rule are in the release's reference, [`docs/STARSIEGE_SCRIPTING.md`](STARSIEGE_SCRIPTING.md). A running server, the
mission lifecycle and the clock: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md).

## The words: the M.I.B. Scripting Tutorial's (Com. Sentinal [M.I.B.])

The tutorial is small (13 chapters) and it is where these basics are explained. Use its words, and read the chapter
before writing about its subject: search the tutorial for `CHAPTER #n`.

| ch. | its heading | its words |
|---|---|---|
| 1 | FUNCTIONS | a function "activates" when something happens; arguments; commands end in a semi-colon; a script class in front makes a function specific (`pinball::structure::onScan`); trigger functions `onEnter`, `onContact` (the contact rate), `onLeave` |
| 2 | VEHICLE AND PLAYER ID's | a player ID (`%player`) and a vehicle ID are different things; `playerManager::vehicleIdToPlayerNum`, `playerNumToVehicleId`; anything placed in the mission editor (structure, turret, AI) has a vehicle ID |
| 3 | BASIC LIST OF COMMANDS | `say("Everybody", 1, ...)`, `healObject` (negative hurts), `setPosition`, `messageBox` (0 = all), `reloadObject`, `blast`, `setTeam(v, *IDSTR_TEAM_BLUE)` |
| 4 | CHECKING FOR CERTAIN CONDITIONS | `if()` checks, `==`, `!=`, `&&`, `else if`, `else`; `getHudName`, `getTeam`, `getSquad`, `getName`, `getVehicleName`, `getPosition`, `getDistance` |
| 5 | GLOBAL AND LOCAL VARIABLES | local (`%`), global (`$`); a local is a player ID, a vehicle ID or a constant variable; a variable given a command value (`%destination = randomInt(1,2);`); `@` joins text |
| 6 | ADVANCED COMMANDS | `getTerrainHeight`, `dropPod`, `cloneVehicle` (set it equal to a variable), `randomTransport`, `setShapeVisibility`, `playSound`, `damageObject`, `damageArea`, `schedule` and concatenation, `setHudTimer`, `reDrop`, `deleteObject`, `missionEndConditionMet` |
| 7 | DEFINING OBJECTS WITH GLOBAL VARIABLES | `$x = getObjectId("Missiongroup\\name");`; a folder as `"Missiongroup/folder"` |
| 8 | AI VEHICLES | the pilot function (`Pilot Name { id = 28; ... };`), `setPilotId`, the `order` forms, guarding a path, `vehicle::onArrived`; keep the death messages when you write `vehicle::onDestroyed` |
| 9 | MAKING YOUR OWN FUNCTIONS | a custom function, run by its command line |
| 10 | "DOT OPERATER" VARIABLES | `%vehicleId.variable`, `%player.variable`: two variables attached to each other, the one that owns it before the dot, the variable after; a player's last while the player is in the server, a vehicle's go with the vehicle; every variable holding the same vehicle ID names the same one; `%player.kills` is not `%vehicleId.kills` |
| 11 | CREATING NEW OBJECTS FROM THE SCRIPT | `newObject("Name", herc, 28)`; structures from a shape file; delete what you made (AI ghosts) |
| 12 | MAKING A GROUP OF COMMANDS RUN FOR EVERYBODY IN THE SERVER | the `for()` statement over `playerManager::getPlayerCount()` |
| 13 | USING THE CONSOLE TO CHECK FOR SYNTAX ERRORS | the line number of a syntax error on the Create Game screen |

## How to work

1. **Find a script that already does it first** ([`corpus-usage.md`](../skills/starsiege-cs-scripting/references/corpus-usage.md), in the `.cs` skill's `references/`, the M.I.B. documents) and cite
   it. If none does, label your code a proposal, in no script of the corpus.
2. **Call only names that exist:** an engine command (`cs_command_reference.csv`, in `tools/`), a
   function of a library the script `exec`s, or one of the script's own. Any other name does not exist.
3. **One new thing per run**, then read the result.
4. **After every run:** `log_errors.py <console.log>` (in `tools/`). Never call a run good while it
   prints errors.
5. **Run `cs_lint.py`** on every file before it goes into the game.
6. **The exe is not the authority:** settled knowledge, the stock scripts and the community scripts decide.
7. **Write every name with its symbol, every time:** `$global`, `%local`, `function()`. A name with no symbol is the
   bare name of an object (a vehicle named by `newObject("Name", ...)`, or a `Pilot Name { ... };` block, which the
   M.I.B. tutorial calls the pilot function): say so. Say what a variable holds (a player ID, a vehicle ID, text)
   before putting a dot after it: only an existing object takes a dot-operator variable.

## Loading and maps

- A loose `.cs` beats the one inside a volume. The last definition loaded wins, so your names must not collide.
- `onMissionLoad()` runs when the mission loads; `onMissionStart()` when the first player drops in.
- **A map is a `.mis` and a `.cs` of the same name.** The `.mis` is a copy of a stock one, or one made or changed in
  the mission editor (where objects such as triggers are placed); it points to the terrain and holds the default
  objects. Never copy or change a stock `.ted.vol` (the terrain). The planet's `Terrain\*.Sim.vol` holds textures and
  sky. A dedicated server needs all four files.
- A client whose `.ted.vol` differs from the server's by one byte is refused at the join (`Could not verify Terrain`
  [R, 1.000 server, 1.003r client]; 1.004: `The server has a different version of the map. ...` [E, 1.004]).
- A file new to a running game needs `appendSearchPath();` (or Multiplayer from the main menu) before `exec`; an
  `exec` typed into a dedicated server's console failed the same way [R, a 1.004-based improved build, not stock]
  ([`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9). Retail 1.000 has no such command: it returns
  `False` there and the file stays unfound [R, 1.003r and 1.000].

## Variables and text

- **Keywords are lower case only:** `If` or `Function` is a syntax error that loses the rest of the file. Names are
  not case-sensitive. `=` assigns, `==` compares, 0 is false.
- **`if` reads text as True/False or as a number** [R, 1.000, 1.003r and 1.004]: `"abc"`, `"0"` and `"False"` are
  false; `"True"`, `"1abc"` and `"0.5"` true; the empty string (an unset variable) is false. Test `if (%x)`, not
  `%x == false`, which is false for the empty string too.
- **A bare number is an id:** vehicle IDs are in the 8000s, player IDs 2049 and up, the server 2048 (the commands
  call a player ID a player number: `playerManager::vehicleIdToPlayerNum()`). The id the mission editor's tree view
  shows next to an object's name is for the console (`echo(getPosition(8282, z));`), not for a script: "It can
  change when the mission is reloaded" (Dynamix's DrAwkward, tJY forum, 1999) [C]. Scripts write the path,
  `getObjectId("MissionGroup/...")` [S].
- **Script text for `schedule` and `eval` needs its own `;`.** `schedule` runs it after the function has ended, so a
  `%local` named inside is empty: concatenate its value in, `"f(" @ %x @ ");"`. A `$global` named inside is read when
  the text runs. A text value goes in inside escaped quotes, so that its spaces stay one argument:
  `schedule("say(0, 1, \"" @ %msg @ "\");", 1);` ([`schedule-and-eval.md`](../skills/starsiege-cs-scripting/references/schedule-and-eval.md)).
- `schedule(text, s, object)` does not run if the object is gone by then ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 5).

## Objects, arrays, dot-operator variables

- **A dot-operator variable needs an existing object, a player ID or a vehicle ID** (tutorial, chapter 10):
  `%player.kills = 0;`, `%vehicleId.home = %pad;`. A pilot id or a count is not an object: a dot-operator variable on
  it fails (`Could not locate object: 40`) [R, 1.003r]. One never set on an object reads empty, which is not
  `== false`: test `!%v.flag` [R, 1.000, 1.003r and 1.004]. A player's last while the player is on the server; a
  vehicle's go with that vehicle ([`dot-operator-variables.md`](../skills/starsiege-cs-scripting/references/dot-operator-variables.md)).
- `$a[2049]` is `$a2049`; `$a[i, j]` is `$ai_j`; `$a[i][j]` is a syntax error. Count with `$a[$n++] = x;`.
- A dot-operator variable written as a function, `%x.f(args)`, calls the script function `dot_op_f(%x, args)`. Any
  value may stand before the dot, an object or not; with no `dot_op_f()` it prints `dot_op_f: Unknown command.` [R,
  1.003r and 1.000].
- **Loop an array and check what exists** (`if ($a[%i] != "")`); arrays beat linked lists here. Store names
  directly: `$redTeam[1] = getHUDName(%vehicleId);`. `!= 0` is for entries that hold ids only: a name compared with a
  number counts as 0 [R, 1.004], so an entry holding a name would read as empty.
- What `newObject` and `cloneVehicle` return is the new object's id (for a vehicle, its vehicle ID).

## Making AI (Console Stuff, Gen. Raven [M.I.B.])

- **One recipe, in this order** [C, the M.I.B. tutorial, chapters 6 and 8; the corpus's 907 script-made Hercs]:
  make the vehicle, `setTeam`, `setPilotId`, `addToSet` into MissionGroup or a group in it, put it on the ground,
  then `order` it a second later: orders given in the same instant are often lost [C] (the `.cs` skill's [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 8;
  [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md)). **On the ground: `reDrop(%v)` or `setPosition`, by the game type.** On a standard multiplayer
  map (DM, TDM, CTF), respawns included, use `reDrop(%v)`: it puts the vehicle on the next drop point in turn (in team
  play its team's group; it looks random in play) ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), `redrop`). Use
  `setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5)` instead, slightly above the terrain, for a place of your
  choosing (a guard post); for the first load of the AI at the map's start when there are more AI than drop points (96
  AI redropped onto 16 drop points all get stuck on top of each other: once every point is taken, `reDrop` uses the
  last one it tried [E, 1.004]); and in novel game modes (Overrun and the community's other creative modes), respawns
  included, where the `.mis` does not tell you whom its drop points are meant for. Community scripts add 24 to
  `getTerrainHeight()` most often (also 150, 20, 5) [C]. They put vehicles into MissionGroup or a group in it, and
  rarely into MissionCleanup (36 of about 3,300 `addToSet` calls) [C]. In a function of your own:

  ```
  function my_makeGuard(%x, %y)
  {
     %v = newObject("MyHerc", Herc, 33);    // 33: the Olympian (script-kinds.md, section 6)
     setTeam(%v, *IDSTR_TEAM_PURPLE);
     setPilotId(%v, 28);                    // a Pilot block of your own, id 28 or more
     addToSet("MissionGroup", %v);          // deleted with MissionGroup at the next mission load
     setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);   // or reDrop(%v);
     return %v;                             // order it a second later
  }
  ```
- **Make the AI a map starts with in `onMissionStart()`,** as 43 multiplayer map files do and none in
  `onMissionLoad()` [C]. They stand still until the first drop-in either way. Respawns are made from
  `vehicle::onDestroyed()` [C].
- **The type id** in `newObject("Name", Herc, typeId)` comes from the table ([`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 6): a wrong
  one ends the server. `cloneVehicle(v)` copies a vehicle (it needs the `Temp` folder).
- **Give the pilot your own id, 28 or more.** Ids 1-15 read only the campaign roster, which multiplayer leaves empty:
  a map's `Pilot` block for one is never used, and on 1.004 the vehicle gets no pilot (retail 1.000 ends the server)
  [E, 1.004; R, 1.004 and 1.000]. A vehicle given no `setPilotId()` still moves and shoots [R, 1.003r]: it flies
  pilot 0, Dynamix's default [E, retail 1.000 and 1.004]. What AI do with their pilots and orders: the guide
  [`AI_PILOTS.md`](AI_PILOTS.md).
- **A new vehicle starts at 0,0,0**, under the ground, and falls for ever there: place it above the ground. 5 m up
  is enough; from 20 m up a Herc took one `vehicle::onAttacked` with itself as attacker [R, 1.003r]. Its position
  reads 0,0,0 until a tick after it is placed ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 5).
- **No command sets a live vehicle's loadout;** the corpus makes a custom one from a file [C]:
  `%v = loadObject(name, "x.veh");`, then `addToSet("MissionGroup", %v);` (Com. Sentinal; {HM} Sabre's Desolation; Gen. Raven's
  C&D), then team, pilot and place. A stock `.fvh` (`"Olympian.fvh"` or `"vehicles\\Olympian.fvh"`) or a `.veh`
  written by `storeObject` works; the vehicle is whatever the file holds, whatever its name; `vehicle::onAdd` runs
  inside `loadObject`; it starts at 0,0,0 [R, 1.003r and 1.000].
  **A second way, with no extra file to give out:** build the vehicle in the mission editor, place it far from the play
  in a group of its own, and copy it by its path: `%herc = cloneVehicle("MissionGroup/Embryos/Embryo1");` (Orogogus,
  `StarsiegeAssault.cs`; about a dozen files do it), then team, pilot, group and place as for every new vehicle [C]. Not
  known: whether players see or shoot the parked one.

## Scoreboard

- **The board is a table.** A row for each joined player, and with team play a second table with a row per team. A
  column for each pair `$ScoreBoard::PlayerColumnHeaderN` (its title) and `$ScoreBoard::PlayerColumnFunctionN` (the
  bare name of a function); `$ScoreBoard::TeamColumnHeaderN` and `...FunctionN` for the team table. Each cell is that
  function called with the row's player ID (or team bit); the cell shows what it returns.
- **`initScoreBoard()` builds it once per map load and ends with `serverInitScoreBoard();`.** Stock `DMstdLib.cs`'s,
  in order: `deleteVariables("$ScoreBoard::PlayerColumn*");` and the same for `TeamColumn*`; the player columns in two
  layouts, under `if($server::TeamPlay == "True")` / `else`; the four team columns after the branch (asked only in
  team play); then `serverInitScoreBoard();` [S]. Never rebuild it on a timer: rebuilding resets the board on the
  players' screens. Changed once in play (`deleteVariables(...)`, the new pairs, `serverInitScoreBoard()`), the board
  shows the new columns [R, 1.004 and 1.000].
- **A column holds text, not a function.** `$ScoreBoard::PlayerColumnFunction3 = "getKills";` stores a name as a
  string, as `schedule()` takes its code as text: nothing is called or checked when the line runs. At each update the
  game calls `getKills(<player ID>)` once per row, so whatever function has that name at that moment answers: the
  definition loaded last. A map changes what a column shows by defining a function of that name, without touching
  the board: `Martian_Jailbreak.cs` keeps `DMstdLib.cs`'s board and defines `getKills()` to return
  `%player.numKills`; 47 maps keep the board and define their own `getPlayerScore()` [C].
- **Any function will do**, an engine command or the script's own (`"randomInt"` would): `getKills` is only the name
  the stock libraries write into a column. A map names a function of its own:
  `$ScoreBoard::PlayerColumnFunction5 = "getCredits";` with `function getCredits(%player) { return %player.credits; }`
  (Gen. Raven's C&D maps) [C]. A map that tidies up in `onMissionEnd()` does not delete the functions its columns name
  ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 5). What each game type puts in its columns: [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 9. Not run: what a
  cell shows when no function has its column's name.
- **When the board asks:** at a player's join, then about once a second while a player has the board open; not
  otherwise, and not at `serverInitScoreBoard()` or `serverResetScores()` [R, 1.004 and 1.000]. A value changed on the
  server shows at the next look.
- **Columns** are numbered from 1, left to right. Stock deathmatch has Squad, Score, Kills, Deaths (1-4), and with
  team play Team first (1-5) [S, `DMstdLib.cs`]; a new column takes the next number. The stock headers are tags:
  `*IDMULT_SCORE_TEAM`, `*IDMULT_SCORE_SQUAD`, `*IDMULT_SCORE_SCORE`, `*IDMULT_SCORE_KILLS`, `*IDMULT_SCORE_DEATHS`,
  and for the team columns `*IDMULT_SCORE_SCORE`, `*IDMULT_SCORE_PLAYERS`, `*IDMULT_SCORE_KILLS`,
  `*IDMULT_SCORE_DEATHS` [S]; a header of your own is text. The board reads the headers from 1 up to the first one
  that is empty or unset: at most 49 player columns [E, retail 1.000; R, retail 1.000] and 49 team columns [R, 1.004
  and 1.000].
- **Cells:** any text shows as text, cut to the column's width: `<F2>` tags show as typed, `"two\nlines"` as `two`,
  a box, `lines`; `""` is a blank cell [R, 1.004]. A cell that would take its row past 800 bytes keeps its old text
  [R, retail 1.000].
- **Rows:** one per joined player. AI have no row, even an AI whose `Pilot` block has the id 2050 or a joined
  player's 2049 [R, 1.004 and 1.000]. Each player sorts the rows on their own screen: by name (the PLAYER column)
  until they click another header; a changing number does not move a row [R, 1.000 server, 1.003r clients].
- **Team columns** exist only with `$server::TeamPlay` true. A team column function gets the team's bit (Yellow 1,
  Blue 2, Red 4, Purple 8). Every team's row shows, also with no players on it; stock's player count counts players,
  so an AI-only team shows 0 [R, 1.004]. The team rows come sorted by team name, not by bit [R, 1.004 and 1.000].
- **Seeing wide boards:** the board in the field shows only the columns that fit its width; the wait room's
  scoreboard tab shows every header, scrolled with the Right arrow, and in team play the team board above the player
  board [R, 1.004 and 1.000].
- **Where a stock deathmatch map counts kills: in no script.** `DMstdLib.cs`'s `vehicle::onDestroyed()` logs the
  death, says the death message and calls `antiTeamKill()` in team play. Nothing on the chain defines `getKills()` or
  `getDeaths()`, so the engine's commands of those names answer the Kills and Deaths columns [S]. An AI vehicle that a
  player destroys counts as a kill too [E, 1.004] ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 6, "What `getKills()` counts by itself"). A kill by
  script counts a death for the vehicle's player [R, 1.000]. A player's kill prints
  `KILL: <killer's player ID> <the killed's>` on the server console (2048 for an AI) [R, 1.000]. `serverResetScores()`,
  called by stock `loadMission()`, zeroes the counts at each load [S; R, 1.000]. Stock CTF counts its own kills in
  script (`getPlayerGenericKills`, `CTFstdLib.cs`) [S]. A map that counts differently defines its own `getKills()`,
  which stays in effect for every later map on that server ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 9, "How a map counts kills its own way";
  [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md) 2).
- **The stock Score column is `getPlayerScore()`:** kills times `$killPoints` less deaths times `$deathPoints`, set
  to 3 and 2 at `DMstdLib.cs`'s top level [S]. A deathmatch map changes them in its `onMissionStart()` (community
  `Cybrid_Hall_Ways.cs`: `$killPoints = 5;`); set before its `exec("DMstdLib.cs");` they are replaced [S, C;
  [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 10]. The rules text `DMstdLib.cs` built with `setRules()` still shows 3 and 2; stock
  `DM_Requiem_for_Gen_Lanz.cs` writes its own rules text with `$killPoints` in `onMissionLoad()` [S].

## Deathmatch

- In DM there are no teams: everyone fights everyone, whatever colour `setTeam` gives them (DMstdLib's
  `setTeam(%this, *IDSTR_TEAM_RED)` for players is not a team).
- DM is `$server::TeamPlay` false. The server reads it once, when it is created (Create Game's choice, or a dedicated
  server's own file); then every new player is Red and all vehicles are hostile to all. A map that sets
  `$server::TeamPlay` later changes only the stock scripts' branches (rules text, scoreboard), not the engine's team
  mode [E, retail 1.000 and 1.004] (the `.cs` skill's [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 2.2).

## Servers

- Hosted (Create Game): the host leaving ends it; the console needs `focusServer();`, then `focusClient();`.
  Dedicated (`Starsiege.exe -s Server_X.cs`): joined and left freely; its window is its console.
- AI start only when the first player drops in, and no script can start them; then they run until the next mission
  load, players or not.
- **Every vehicle a script makes is left on the server at a mission change unless the script removes it,** on every
  build. Put it in MissionGroup, `addToSet("MissionGroup", %v);` (stock WAR) [S]: it is deleted with MissionGroup at
  the next load, and so is its wreck [R, 1.004, 1.003r and 1.000], so it needs no delete in `onMissionEnd()`. A
  loop in `onMissionEnd()` that deletes MissionCleanup's members (Hunter's, `HunterStdLib.cs`) [C] catches only
  vehicles in MissionCleanup: 1.004 puts every new vehicle there by itself, retail 1.000 none [R, 1.004, 1.003r and
  1.000] ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3).
- A `schedule` made in `onMissionLoad()` of a later mission on a dedicated server runs early by the server's uptime:
  start long timers from a player's join [R, 1.004, 1.003r and 1.000] ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 4).
- Some commands work on one side only (`setTeam`, `redrop`, `dropPod`: server; `drop`: client).
- A server not meant for the public list sets `$Server::HostPublicGame = false;` and `$ServerHeartBeat = false;` in
  its server file. Both default to true; the heartbeat's failed master-server lookups stall a stock 1.004 server
  about 30 s every 2 minutes, freezing joined clients [E, 1.004; R, 1.004].
- Ghost objects build up on a long-running server and AI react more slowly. Servers commonly changed the mission
  about hourly (a script ends one with `missionEndConditionMet();` [S]) and restarted daily. What a mission change
  leaves behind can be counted from script ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3).
