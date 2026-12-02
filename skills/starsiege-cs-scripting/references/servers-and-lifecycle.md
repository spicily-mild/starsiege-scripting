# Servers and the mission lifecycle

What game runs showed about how a server loads, runs and changes missions, and what that means for a script.
A line with no tag is settled knowledge of the game; the tags: [S] stock scripts; [C] community scripts; [R] seen in a
game run; [E] read in the exe, which explains but never overrules the others.
Runs were on the 2021 community `Starsiege.exe` (prints `V 001.003r`) unless a line says 1.000 or 1.004.
The checker (`cs_lint.py`) warns about the mistakes marked **(checked)**.

## 1. The order of things

| moment | what runs | notes |
|---|---|---|
| server start, and every mission change | stock `loadMission` (`stdlib.cs`): deletes `MissionGroup` and `MissionCleanup`, runs the map `.cs`, loads `MissionGroup` from the `.mis`, makes a new `MissionCleanup` (`newObject("MissionCleanup", "SimSet")`), then `onMissionLoad()` | [S]. MissionCleanup is made by script, not held in the `.mis` |
| first player drops in | the engine calls `onMissionStart()`, then the player's `vehicle::onAdd`, in the same tick | [S] "called when the first player enters the sim (from the wait room)"; hosted or dedicated; with one client: `player::onAdd` at the join, `onMissionStart` at the wait room's JOIN GAME [R, 1.003r and 1.000] |
| the script calls `missionEndConditionMet()` | `onMissionEnd()`, then the next mission loads | [R]; stock WAR and CTF end missions this way [S] |

- A dedicated server runs `onMissionLoad`, scheduled text and `missionEndConditionMet()` with nobody joined [R].
- Globals and functions survive a mission change; a later definition replaces an earlier one, wherever it sits in
  its file [R, 1.003r and 1.000]. On a dedicated server the map's top level runs once per mission load [R].

## 2. AI start at the first drop-in, and only then

- With nobody ever dropped in, AI do not think or move, whatever the order, pilot or placement; physics still runs
  (they fall to the ground). Even the stock AI of WAR_Martian_Standoff, ordered the stock way, stood still [R].
- No script starts them: calling `onMissionStart()` yourself, `forceScope`, `dropPod` and `drop` were all tried [R].
  The exe gates `Vehicle::aiThink` and the Herc and Tank movement on a flag that only the first drop-in sets; mission
  load clears it [E, 1.004].
- Once a player has dropped in, the AI keep running after the last player leaves, until the next mission load [R,
  seen in one long session].
- So an AI test needs one drop-in per mission, and nothing after that.
- The drop-in must be a player's: a client that joins by script (`joinServer`) and calls `drop()` gets its vehicle
  on the server but never brings `onMissionStart`; the wait room's JOIN GAME button pressed with real key presses
  does [R, 1.003r].
- A vehicle with no pilot is not a still one (`AI_PILOTS.md`, section 3; the skill `starsiege-ai-pilots`).

## 3. What survives a mission change

- `MissionGroup` is deleted with its members. `MissionCleanup` is deleted **without** them [R].
- On 1.004 and the 2021 exe (1.003r) every vehicle made by `newObject` or `cloneVehicle` is a member of MissionCleanup by
  itself, no `addToSet` needed [R; 1.004: a new SimGroup holding a new Herc left 2 members in it, the Herc among them] (the set went from 0 to 20 members for 20 new vehicles). **Not on retail 1.000**: there a
  `newObject` vehicle is in no set (MissionCleanup went from 0 to 10 for 20 probes, only the 10 added by `addToSet`), so
  Hunter's loop misses it and it survives every change (5 of 5 each round; 950 left after 19 changes) [R, 1.000]. What
  works on both: `addToSet` each vehicle into MissionGroup or a group inside it (the community way), or into
  MissionCleanup and then Hunter's loop.
- So on retail 1.000 every script-made vehicle not put in a set is left on the server after every mission change, and
  nothing deletes it later. Ids then climb about 8 per vehicle per change; with a clean-up they stay in one range [R].
  This is a measurable part of the ghost-object build-up of long-running servers. **(checked)**
- Deleting them keeps memory flat: 2,000 Hercs made and deleted, or destroyed and their wrecks deleted, left an empty
  server's private memory where it started (about 19 MB), while objects left standing cost about 1 MB per 100
  StaticShapes and 0.44 MB per 10 Herc wrecks [R, 1.003r and 1.000, nobody joined]. **(checked)**
- Without a clean-up the memory never comes back: 50 Hercs and 50 wrecks made per mission, in no group, through five
  mission changes: all 500 still existed at the sixth load, and private memory climbed about 5.4 MB per mission (24 to
  45 MB), flat through each change. With the clean-up the same load, run as quickly, ended at 18.4 MB, ids freed by it
  were used again, and each change came through in under a wall-clock second with 100 vehicles [R, 1.003r and 1.000,
  nobody joined]. **(checked)**
- Two ways that work:
  - the stock way: move the vehicle into MissionGroup, `addToSet("MissionGroup", %clone);`
    (`WAR_Martian_Standoff.cs`) [S]; MissionGroup's members were deleted at every change [R];
  - Hunter's way: in `onMissionEnd`,
    `for(%i = getNextObject("MissionCleanup", 0); %i != 0; %i = getNextObject("MissionCleanup", 0)) deleteObject(%i);`
    (`HunterStdLib.cs`) [C]; 0 vehicles left [R]. The loop ended in every case tried (a Herc, a group holding a Herc, a
    nav marker, a StaticShape, an object already deleted, and the set `MissionGroup` itself, which it then deleted),
    in 0 to 2 steps [R, 1.004, 1.003r and 1.000].
- Scheduled text does not outlive the mission on a dedicated server: a `deleteObject` scheduled 20 s ahead, then
  `missionEndConditionMet()`, never ran in the next mission, not even on a new Herc that took the same id, with or
  without a `flushConsoleScheduler()` of the script's own in `onMissionEnd` (stock `console.cs` already flushes on a
  command-line server) [S; R, 1.004, 1.003r and 1.000]. A hosted game keeps pending schedules: they ran in the next mission at their time, and did not hold up its load [R, retail 1.000 hosted, lab PendingLoad] (the skill's `schedule-and-eval.md`).

## 4. The clock

- `getSimTime()` has fractions, `getCurrentTime()` whole seconds: on a chain of 0.5 s schedules from load, `0 0.5 1 1.5`
  against `0 0 1 1` [R, 1.003r and 1.000]; in a scheduled call `getSimTime()` reads the time asked for, to 0.01 s
  (a 0.01 s chain: 5, 5.01, 5.02 ...) [R, 1.004 and 1.000]. Inside one long piece of work in `onMissionLoad` both read 0 throughout [R,
  1.003r and 1.000]: time it by the console log's stamps instead.
- After a mission change on a dedicated (command-line) server, the game clock restarts at 0 and then races until it
  has caught up with the time since the first mission loaded: 605 s of game time in 0.85 s after 10 minutes of
  uptime [R, 1.003r; seen again on 1.004 and 1.000: loads 2 to 4 of a cycle each read `sim=0` at load and `sim=30` at a
  30 s schedule within one wall-clock second]. Scheduled text fires during the race, so a 30 s schedule made in `onMissionLoad` runs at once. Starting
  the work later does not help.
- Stock `loadMission` calls `resetSimTimer()` only on a command-line server [S]; in a server hosted from a client
  the clock was not reset [R]. With a client joined and waiting in the wait room through the change, the second
  mission's clock read 120 s when 47 s (and, in a second run, 49 s) had passed since its load, which was 72 s (70 s)
  after the first mission's load: a `schedule(..., 120)` made at the load ran after 47 s; from the player's drop the
  clock ran second for second [R, retail 1.000 server, 1.003r client, the two AllowCarried runs]. The sums fit the
  race above (72 + 47, 70 + 49); they fit a clock about 2.5 times fast until the drop as well, and no stamp between
  the load and the 120 s tells the two apart. Whether the time limit counts the race is not known. With nobody
  joined, `$server::TimeLimit = 1;` ended no mission in 200 s [R, 1.004 and 1.000].

## 5. New vehicles

- A vehicle from `newObject` starts at 0,0,0, which is under the ground on most maps [R] (height -12 on a map whose
  ground is near 1270). A vehicle spawned below the map falls forever; a fall from high up does not normally damage it.
  `reDrop` it, or place it: `setPosition(v, x, y, getTerrainHeight(x, y) + 5)`; `getTerrainHeight` is negative where
  there is no terrain [S usage text] (`-999` off the map [R]). **(checked)** A vehicle placed 20 m up logged one
  `vehicle::onAttacked` with itself as attacker about 1 s later; placed 5 m up, none; a fall from 1000 m did no damage
  and called no callback [R, 1.003r; the fall also on 1.000].
- `reDrop` every vehicle made by script, except one you teleport to a chosen place.
- The position of a vehicle just made by `newObject` and placed with `setPosition` or `warp` read `0,0,0` in the
  same function, and its real place a second later; after `reDrop` it read its place at once [R]. Not known for an
  object that already existed (community scripts move and read those freely [C]). **(checked)**
- `setPosition(obj, x, y, z, heading)`: the heading is in **degrees**, while `getPosition(o, rot)` reads radians
  (set 90, read back 1.570796) [R, 1.003r and 1.000]; heading 0 faces north. (`Desolation.cs` passes
  `getPosition(o, rot)` straight back [C]: that gives a heading in radians where degrees are wanted.)
- A `newObject` call with a wrong class or id ends the server with no message (a Herc with id 0, -1, 25 or 999;
  `Tank, 1`; `Flyer, 1`; `Turret, 999`; a `.dts` in a StaticInterior; a `.dis` in a StaticShape) [R, 1.003r and
  1.000]. An id the script first defined with `newHerc` and a data file does not [R, retail 1.000]: `starsiege-data-scripts`. Pilot ids: 28 or more (the skill's `script-kinds.md` 8).
  **(checked)**

## 6. Which side a command works on

Retail 1.000, every command called with no arguments on a dedicated server, in a client, and in the server a
client hosts [R]; the `side` column of the command reference (`cs_command_reference.csv`).

- Server only (they say "only on server", "server side only", "only in the server" or "focus server first"):
  `setTeam`, `redrop`, `dropPod`, `setHostile`, `serverInitScoreBoard`, `serverResetScores`, `cameraLockFocus`,
  `setPlayerCamera`, `setCombatCamera`, `setDominantCamera`, `setFlybyCamera`, `setOrbitCamera`, `setTowerCamera`,
  `getConnection`.
- Client only ("only on client", "only works on a client", "can only record from client"): `drop`,
  `freeLookCamera`, `flybyCamera`, `towerCamera`, `combatCamera`, `targetPrimaryCamera`,
  `targetSecondaryCamera`, `record`. A map or server script runs on the server. **(checked)**
- In a hosted game the console acts on the client until `focusServer();`, and again after `focusClient();`. `focusServer()` returns a value that stock tests
  (`editor.cs`: `if(focusServer()) ME::init();`) [S]; on a client joined to another machine's server it has not been run.
- A data-definition command (`newArmor`, `hercPos`, ...) or a `Ted::` editor command called with no arguments ends a
  dedicated server and mostly hangs a client. All `ME::` and `LS::` commands are unknown in retail 1.000.
- Added with the 1.004 Action Pack (not in retail 1.000 [E, every build compared]): `ME::`, `LS::`, `Popup::` and
  `appendSearchPath`, `convertSpaces`, `defineKey`, `ignorePlayer`, `isEqualIP`, `loadSky`, `reCalcCRC`, `regEqual`,
  `resetUpdateRegion`, `unFocusCamera`. A script meant for 1.000 players must not rely on them (column `retail_1000`
  of the command reference).
- Keywords are lower case only: `If`, `Else`, `While`, `For`, `Return` and `Function` are syntax errors that lose
  the rest of the file [R, 1.003r and 1.000]. **(checked)**

## 7. Running a server

- Dedicated: `Starsiege.exe -s Server_X.cs`. Its folder needs, per map, the `.mis`, the `.cs`, the `.ted.vol`
  (the terrain) **and** the planet's `Terrain\*.Sim.vol` (shared textures and sky): without the `.Sim.vol` the
  terrain failed to load, `Failed to registerObject of type: SimTerrain` [R].
- A client whose copy of the map's `.ted.vol` differs from the server's by a single byte cannot join: it is shown an
  ERROR box, `Could not verify Terrain: <map>.ted.dtf`, and is back in the shell; the server logs `player::onAdd` then
  `player::onRemove`, no `onMissionStart`; neither console carries the text; the server alone loads the changed file
  and says nothing [R, retail 1.000 server, 1.003r client].
- Keep a test server off the public lists: `$Server::HostPublicGame = false; $ServerHeartBeat = false;` in the
  server file (the exe sends heartbeats only while both are true [E, 1.004]); commenting out the master lines of
  `Scripts\master.cs` as well makes sure of it.
- A client can host by script: `$basePath = $basePath @ ";multiplayer"; $consoleWorld::defaultSearchPath = $basePath;
  $server::Mission = "X"; exec("server.cs");`. `createServer(...)` makes no server in 1.004
  (`newNetProvider: Unknown command`) **(checked)**. Its own client did not join by script (`connect(LOOPBACK)`,
  six tries) [R]. A separate client does join a dedicated server by script
  (`joinServer($client::ConnectTo, "", "Join.gui");`), but no script command drops a player in: `drop()` makes the
  vehicle without `onMissionStart` (section 2) [R, 1.003r]. `newClient()` returned `True` and made no player, no
  `player::onAdd` and no scoreboard row; `deleteClient()` called after it ended the server 4 s later (exit code
  0xC0000005) [R, 1.004].
- Two dedicated servers can read one `.ted.vol`: add the other folder's Multiplayer and Terrain to `$basePath` and
  set `$consoleWorld::defaultSearchPath = $basePath;` in the second server's file [R, 1.003r].
- Multiplayer maps on campaign terrain: the community's own `repath.cs` replaces the stock one (which `console.cs` runs
  at start-up with `exec(repath);`) and adds the folders `campaign\human` and `campaign\Cybrid (Advanced)` to `$basePath` (the M.I.B.
  Map Pack 6, the campaign map packs; one copy adds `multiplayer` too). The pack's readme says that with it "anyone
  could join your server without having to copy the campaign terrain files to their multiplayer folder", and puts
  the file in the multiplayer folder; other readmes put it in the main folder [C]. A client with a stock install joins
  such a map: the campaign terrain ships with every install, and the client needs nothing added [C, the map packs'
  readmes]. The same holds for the map's own `.mis` and `.cs`: on a stock terrain only the host has them ("only the
  server admin will need the map...all others may join with no problem", the starsparkle2 and IRONAISingle readmes,
  maps built on City on the Edge) [C].
- Several dedicated servers run side by side, one folder each (they share the folder's `console.log`); each takes
  the next free port from 29001, and after 20 refused ports a server does not start. Only dedicated servers may run
  in several copies (`createSSMutex`, stock `console.cs`) [S]: a second client on one desktop ended within 3 s (exit code 1); with the `createSSMutex();` calls taken out of its `console.cs` it ran to the line that makes the game window (`newObject(simCanvas, SimGui::GuiCanvas, ...)`) and ended there (exit code 0, no window) [R, the 2021 build and 1.004, lab 2026-11-23]. Retail 1.000 and a second Windows session were not tried.
- A client runs beside dedicated servers on one PC [R]. Seen once: with DxWnd in the client's folder the servers lost
  their ports [R].
- **Restarting a dedicated server** [C]: the dedicated-server shortcut is
  `Launch.exe infiniteSpawn starsiege -s <server file>`; the readmes of six community game types (HercRace, Jailbreak,
  Starsiege Arena, Starsiege Assault, Whack-A-Goad, Team Arena) tell the reader to "copy one of the ones included with
  Starsiege" and point it at their `Server_*.cs`, and the Sentinal Mod's adds its own argument after the file
  (`... -s server_DM_ALL.cs -sentmod`). Rock's server was started the same way, and his scripts end it with `quit();` (60 s after warnings, on
  the last map of the list or at an admin's command), having written the next configuration to a `.cs` file the server
  file `exec`s at start. Dynamix published `InfiniteSpawn.exe` as a download (starsiege.com, 1999). In a run it did
  what this use implies: a server started as `InfiniteSpawn.exe <exe name without .exe> -s <server file>` was started
  again about 1 s after `quit();`, with the same command line, each time; the server file ran again at each start, so
  a counter kept in a file (`fileWrite`, then `exec` of it) carries across restarts; sim time starts at 0 each time,
  and every start appends to the same `console.log` [R, 1.004]. A `schedule("quit();", 30)` made in the server file
  itself never ran; made in `onMissionLoad()` it did [R, 1.004] (stock `console.cs` flushes the scheduler on a
  command-line server; that this removed it is a reading). `$version` reads empty while the server file runs and
  `V 001.004r` in `onMissionLoad()` [R, 1.004].
- Never rebuild the scoreboard on a timer: it resets the board on the players' screens **(checked)**.

## 8. Testing a script on a server

- One new thing per run; a test server that is not public (section 7), one per folder, stopped after its run.
- A test that needs AI: one player's drop-in per mission; the player may leave after it (section 2).
- Setting up an AI shooting test or a load test, and what holds an AI still: `AI_PILOTS.md`, sections 4 and 7 (the
  skill `starsiege-ai-pilots`).
- After every run: `python3 -I scripts/log_errors.py <console.log>` (the skill bundles it); never call a run good
  while it prints errors.
