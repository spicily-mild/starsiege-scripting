# Servers and the mission lifecycle

**Home of:** how a server loads, runs and changes missions, what survives a mission change, the clock, the build
differences of commands, and running and restarting a server, each with what it means for a script. **Not here:** a
command's arguments and returns (`commands.md`); two machines, joining and the drop (`client-server.md`).

A line with no tag is settled knowledge of the game. Tags: [S] stock scripts; [C] community scripts; [R, exe] seen in
a game run on that exe (1.003r is the 2021 community `Starsiege.exe`, which prints `V 001.003r`); [E] read in the exe,
which explains but never overrules the others. The checker (`cs_lint.py`) warns about the mistakes marked
**(checked)**.

## 1. The order of things

| moment | what runs | notes |
|---|---|---|
| server start, and every mission change | stock `loadMission()` (`stdlib.cs`), in this order: deletes `MissionGroup` and `MissionCleanup`; `flushPilots()`; deletes the `vehicle::`, `structure::`, `turret::` and `trigger::` callbacks and `onSPClientInit()`; on a command-line server `resetSimTimer()` and `flushConsoleScheduler()`; runs `missionStdLib.cs`, `setAllowedItems()`, then the map `.cs`; loads `MissionGroup` from the `.mis`; makes a new `MissionCleanup` (`newObject("MissionCleanup", "SimSet")`); `onMissionPreLoad()`; `serverResetScores()`, `initScoreBoard()`; `onMissionLoad()` | [S]. MissionCleanup is made by script, not held in the `.mis` |
| first player drops in | the engine calls `onMissionStart()`, then the player's `vehicle::onAdd`, in the same tick | [S] "called when the first player enters the sim (from the wait room)"; hosted or dedicated. `player::onAdd` runs at the join, `onMissionStart` at the wait room's JOIN GAME [R, 1.003r and 1.000] |
| the script calls `missionEndConditionMet()` | `onMissionEnd()`, then the next mission loads | [R, 1.003r]; stock WAR and CTF end missions this way [S] |

- A dedicated server runs `onMissionLoad`, scheduled text and `missionEndConditionMet()` with nobody joined [R, 1.003r].
- **Globals survive a mission change, and so do functions,** except these: stock `loadMission()` deletes every
  `vehicle::`, `structure::`, `turret::` and `trigger::` callback, also with a script class in front
  (`*::vehicle::*`), and `onSPClientInit()`. Then `missionStdLib.cs` defines `onMissionLoad()`, `onMissionStart()`,
  `onCinematicStart()`, `onMissionEnd()`, `onMissionPreLoad()`, `player::onRemove()` and its own vehicle, structure,
  turret and trigger callbacks anew, before the map `.cs` runs [S]. A later definition replaces an earlier one,
  wherever it sits in its file [R, 1.003r and 1.000].
- Every mission load runs the map's top level again, hosted or dedicated (`loadMission()` runs the map `.cs`) [S]. In
  a hosted game the Create Game screen also runs it once when the host picks the map [E, retail 1.000 and 1.004].

## 2. AI start at the first drop-in, and only then

- **With nobody ever dropped in, AI do not think or move,** whatever the order, pilot or placement; physics still
  runs (they fall to the ground). The stock AI of `WAR_Martian_Standoff.cs`, ordered the stock way, stand still too
  [R, 1.003r].
- **No script starts them:** calling `onMissionStart()` yourself, `forceScope`, `dropPod` and `drop` do not [R,
  1.003r]. The exe gates `Vehicle::aiThink` and the Herc and Tank movement on a flag that only the first drop-in sets;
  mission load clears it [E, 1.004]. Turrets wait for it too: a turret picks no target before the first player's
  mission start [E, 1.004].
- Once a player has dropped in, the AI keep running after the last player leaves, until the next mission load [R,
  1.003r]. So an AI test needs one drop-in per mission, and nothing after that.
- The drop-in must be a player's pressing JOIN GAME in the wait room; a scripted `drop()` does not count
  (`client-server.md`, section 7).
- A vehicle with no pilot is not a still one (the skill `starsiege-ai-pilots`, section 3).
- **AI that never move:** first check that a player has dropped in since this mission loaded (above); the whole list,
  in the order to check, and the AI that move but never fire: the skill `starsiege-ai-pilots`, "When AI misbehave:
  where the cause is".

## 3. What survives a mission change

- **`MissionGroup` is deleted with its members; `MissionCleanup` is deleted without them** [R, 1.003r and 1.000].
- **Every vehicle a script makes is left on the server at a mission change unless the script deletes it,** on every
  build, and nothing deletes it later. **(checked)** On 1.004 and 1.003r each vehicle made by `newObject` or
  `cloneVehicle` is put in `MissionCleanup` by itself, also when the script puts it into a group of its own, so a
  loop over MissionCleanup finds it [R, 1.004 and 1.003r]. **On retail 1.000 it is in no set** unless `addToSet`
  puts it in one [R, 1.000]. Left vehicles keep their ids, so new ids climb about 8 per vehicle per change; with a
  clean-up they stay in one range [R, 1.000]. This is a measurable part of the ghost-object build-up of long-running
  servers.
- **Deleted objects give their memory back:** Hercs made and deleted, or destroyed and their wrecks deleted, leave a
  server's private memory where it started (about 19 MB, empty). Objects left standing cost about 1 MB per 100
  StaticShapes and 0.44 MB per 10 Herc wrecks [R, 1.003r and 1.000, nobody joined]. **(checked)**
- **Without a clean-up the memory never comes back:** with 50 Hercs and 50 wrecks made per mission and left in no
  group, every one stays through every change and private memory climbs about 5.4 MB per mission. With the clean-up,
  freed ids are used again and a change with 100 vehicles takes under a second [R, 1.003r and 1.000, nobody joined].
  **(checked)** Ids are used again during play too, not only at a change: in one mission of about 5.5 hours with a
  player joined, 39,289 of 40,780 `cloneVehicle()` respawns took an id that a deleted wreck had held [R, an improved
  build based on 1.004, not stock 1.004: dedicated server, 192 AI].
- **Two ways that work on every build:**
  - the stock way: move the vehicle into MissionGroup (or a group inside it), `addToSet("MissionGroup", %clone);`
    (`WAR_Martian_Standoff.cs`) [S]. MissionGroup's members are deleted at every change, a member's wreck too [R,
    1.004, 1.003r and 1.000];
  - Hunter's way: `addToSet` each vehicle into MissionCleanup (1.004 does it by itself), and in `onMissionEnd()`
    `for(%i = getNextObject("MissionCleanup", 0); %i != 0; %i = getNextObject("MissionCleanup", 0)) deleteObject(%i);`
    (`HunterStdLib.cs`) [C]. It leaves 0 vehicles [R, 1.003r]. The loop ends in every case tried, in 0 to 2 steps: a
    Herc, a group holding a Herc, a nav marker, a StaticShape, an object already deleted, and the set `MissionGroup`
    itself, which it then deletes [R, 1.004, 1.003r and 1.000].
- **Pending `schedule` text is dropped at each load on a command-line server** (stock `loadMission()` calls
  `flushConsoleScheduler()` there) and kept on a hosted game, where it runs in the next mission at its time [S; R,
  1.004, 1.003r and 1.000 dedicated, retail 1.000 hosted]. How a script stops its own repeating schedule at the end
  of a mission, hosted games included (`flushConsoleScheduler()` in `onMissionEnd()`, or a generation counter the
  repeat compares): `schedule-and-eval.md`.

## 4. The clock

- **`getSimTime()` has fractions, `getCurrentTime()` whole seconds** [R, 1.003r and 1.000]. In a scheduled call
  `getSimTime()` reads the time asked for, to 0.01 s [R, 1.004 and 1.000]. Inside one long piece of work in
  `onMissionLoad()` both read 0 throughout [R, 1.003r and 1.000]: time it by the console log's stamps instead.
- **After a mission change on a dedicated (command-line) server, a `schedule` made in `onMissionLoad()` runs early by
  the server's uptime.** Stock `loadMission()` calls `resetSimTimer()` only when `$CmdLineServer` is set [S].
  `getSimTime()` then reads 0 in `onMissionLoad()` and, at the first frame after the load, jumps to the server's
  uptime U; from then on it runs with the wall clock [E, retail 1.000 and 1.004; R, 1.004, 1.003r and 1.000]. A
  `schedule(..., D)` made in `onMissionLoad()` runs at once when D is less than U, otherwise after D - U seconds. In
  the first mission U is about 1 s, so it goes unnoticed. A short `schedule` there that starts the long one does not
  help: it runs while the clock is still behind. **Start a long timer from something that happens after the load,**
  such as a player's join. With a client waiting in the wait room through the change, a `schedule(..., 120)` made at
  the load still ran early by the uptime; from the player's drop the clock ran second for second [R, retail 1.000
  server, 1.003r client].
- A server hosted from a client does not reset the clock at a load [S; R, retail 1.000 hosted].
- With nobody joined, `$server::TimeLimit = 1;` ended no mission in 200 s [R, 1.004 and 1.000]. Not known: whether
  the time limit counts the jump.

## 5. New vehicles

- **A vehicle from `newObject` starts at 0,0,0,** which is under the ground on most maps [R, 1.003r]. Below the map
  it falls for ever; a fall from high up does not normally damage it (a fall from 1000 m did no damage and called no
  callback [R, 1.003r and 1.000]). `reDrop` it, or place it: `setPosition(v, x, y, getTerrainHeight(x, y) + 5)`.
  **(checked)** `getTerrainHeight` is negative where there is no terrain [S, its usage text] (`-999` off the map [R,
  1.003r]). Placed 5 m up, a Herc logs no `vehicle::onAttacked`; from 20 m up it logged one, with itself as
  attacker, about 1 s later [R, 1.003r].
- **`reDrop` on standard maps and for respawns; `setPosition` for chosen places, more AI than drop points, and novel
  game modes.** A standard DM, TDM or CTF map `reDrop`s every vehicle a script makes and every respawn. A script
  places with `setPosition`, slightly above the terrain, a vehicle meant for a chosen spot, the AI of the map's
  first load when they outnumber the drop points (redropped, they stack on the taken points), and the vehicles of a
  novel game mode (Overrun and the like), whose `.mis` drop points were not made for it (the basics card, "Making
  AI").
- **Its position reads `0,0,0` until a tick after it is placed:** a vehicle just made by `newObject` and placed with
  `setPosition` or `warp` reads `0,0,0` in the same function, and its real place a second later; after `reDrop` it
  reads its place at once [R, 1.003r]. Not known for an object that already existed (community scripts move and read
  those freely [C]). **(checked)**
- `setPosition`'s heading is in degrees, `getPosition(o, rot)` reads radians; heading 0 faces north, and north is +y:
  `commands.md`, `setPosition`. (`Desolation.cs` passes `getPosition(o, rot)` straight back [C]: that gives a heading
  in radians where degrees are wanted.)
- **A `newObject` call with a wrong vehicle type id or the wrong kind of shape file ends the server** with no
  message [R, 1.003r and 1.000]; an unknown class word returns 0 and the server goes on [R, 1.004, 1.003r and
  1.000]: the cases in `commands.md`, `newObject`. **(checked)** A type id first defined by the script with
  `newHerc` and a data file works [R, retail 1.000]: `starsiege-data-scripts`. Pilot ids: 28 or more
  (`script-kinds.md`, section 8).

## 6. Which side a command works on

Retail 1.000, every command called with no arguments on a dedicated server, in a client, and in the server a client
hosts [R, retail 1.000]; the `side` column of the command reference (`cs_command_reference.csv`).

- **Server only** (they say "only on server", "server side only", "only in the server" or "focus server first"):
  `setTeam`, `redrop`, `dropPod`, `setHostile`, `serverInitScoreBoard`, `serverResetScores`, `cameraLockFocus`,
  `setPlayerCamera`, `setCombatCamera`, `setDominantCamera`, `setFlybyCamera`, `setOrbitCamera`, `setTowerCamera`,
  `getConnection`.
- **Client only** ("only on client", "only works on a client", "can only record from client"): `drop`,
  `freeLookCamera`, `flybyCamera`, `towerCamera`, `combatCamera`, `targetPrimaryCamera`, `targetSecondaryCamera`,
  `record`. A map or server script runs on the server. **(checked)**
- In a hosted game the console acts on the client until `focusServer();`, and again after `focusClient();`.
  `focusServer()` returns a value that stock tests (`editor.cs`: `if(focusServer()) ME::init();`) [S]. Not run: what
  it does on a client joined to another machine's server.
- A data-definition command (`newArmor`, `hercPos`, ...) or a `Ted::` editor command called with no arguments ends a
  dedicated server and mostly hangs a client [R, retail 1.000].
- **Which build has a command.** 1.003 added `ME::`, `LS::`, `Popup::` and `appendSearchPath`, `convertSpaces`,
  `defineKey`, `isEqualIP`, `loadSky`, `reCalcCRC`, `regEqual` (already in 1.002), `resetUpdateRegion`,
  `unFocusCamera`; 1.004 added `ignorePlayer` and `LS::flushTypes` [E, every build's strings compared]. A script
  meant for 1.000 players must not rely on them (column `retail_1000` of the command reference); retail 1.000 answers
  each with `Unknown command` [R, 1.000].
- **Eight commands only retail 1.000 has:** `LSCreate`, `LSRules`, `LSTextures`, `LSScript`, `LSApplyTextures`,
  `LSApplyLandScape` and `LSEditor`, which the 1.003 patch renamed `LS::Create` ..., and `MissionEditor(canvas,
  SERVER)`, which 1.003 dropped. Dynamix's `stdlib.cs` of the 1.000 disc calls all eight [S]; the stock 1.004
  `stdlib.cs` still calls the `LS` ones (in its terrain-building function and `lse()`), which 1.004 answers with
  `Unknown command` [E, every build's strings compared]. Not known: the arguments of `LS::Rules` and `LS::Script`
  (no script calls them and the exe gives no usage text); the 1.000 names take one, `LSRules($rulesVar);` (stock
  `stdlib.cs` of the 1.000 disc). Not known: a 1.000 replacement for any `ME::` command (`ME::PasteFile` among them).
- **The checker for 1.000:** `cs_lint.py --exe 1000` reports each call to one of the 79 commands 1.000 lacks (every
  `ME::`, `LS::` and `Popup::` command among them) and accepts the eight 1.000-only ones, which the default (1.004)
  check reports.
- **The mission editor** came with the 1.003 patch and starts with the `-me` argument [S, the 1.003 readme and the
  Mission Editor readme]: stock `console.cs` then sets `$me::enableMissionEditor = true;` and `$serverHeartBeat =
  false;` [S]. Stock scripts open it by running `editor.cs` (`newMission.cs`: `exec(editor);`), whose last lines are
  `if(focusServer()) ME::init();`; `ME::init()` runs `med.cs`, which calls `ME::Create(simCanvas);` [S]. Not run:
  the same from a map script, or in a game started without `-me`.

## 7. Running a server

- **Dedicated:** `Starsiege.exe -s Server_X.cs`. Its folder needs, per map, the `.mis`, the `.cs`, the `.ted.vol`
  (the terrain) **and** the planet's `Terrain\*.Sim.vol` (shared textures and sky): without the `.Sim.vol` the
  terrain fails to load, `Failed to registerObject of type: SimTerrain` [R, 1.003r].
- **A client whose copy of the map's `.ted.vol` differs from the server's by a single byte cannot join:** it is shown
  an ERROR box, `Could not verify Terrain: <map>.ted.dtf`, and is back in the shell. The server logs `player::onAdd`
  then `player::onRemove`, no `onMissionStart`; neither console carries the text; the server alone loads the changed
  file and says nothing [R, retail 1.000 server, 1.003r client].
- **A server not meant for the public lists sets `$Server::HostPublicGame = false;` and `$ServerHeartBeat = false;`**
  in its server file. Both are true by default, no stock `Server_*.cs` sets them, and the exe sends heartbeats only
  while both are true [S; E, 1.004]. With both left true, a stock 1.004 server stalls about 30 s at 2:00 and again at
  4:00 after its start while it looks up Dynamix's old master servers (stock `master.cs`) on its main thread, and
  joined clients freeze [R, 1.004; E, 1.004]; how long each lookup takes depends on how the machine's name lookup
  answers for those dead names. Commenting out the master lines of `Scripts\master.cs` as well keeps the server off
  the lists for certain.
- **A dedicated server's `$pref::` values** (packet settings among them) go in its server file: stock `console.cs`
  runs `master.cs`, sets `$pref::PacketRate = 10;`, runs `datLoad.cs` (which runs `autoexec.cs`, which runs
  `defaultPrefs.cs`), and runs the server file last [S, 1.004]. A dedicated server never writes `defaultPrefs.cs` [E,
  1.004]. When a client writes it: `script-kinds.md`, section 4.
- A dedicated server's team switches are its server file's `$server::TeamPlay` and `$server::AllowTeam<Colour>`,
  which the engine reads once, when the server starts [E, retail 1.000 and 1.004]: `SKILL.md`, section 2.2.
- A game folder copied, not installed, crashes 4 to 7 minutes after the start, server or client, unless the line
  `regOk(...)` of `console.cs` is commented out, as the community's copies do. The sign of the planted crash is a
  `$Version` that reads `V.001.004r` on 1.004 [E; C] (`patterns.md` 8).
- **A client can host by script:** `$basePath = $basePath @ ";multiplayer"; $consoleWorld::defaultSearchPath =
  $basePath; $server::Mission = "X"; exec("server.cs");`. `createServer(...)` makes no server in 1.004
  (`newNetProvider: Unknown command`) **(checked)**. No script joined the host's own client (`connect(LOOPBACK)`) [R,
  1.003r]. `newClient()` returns `True` and makes no player, no `player::onAdd` and no scoreboard row;
  `deleteClient()` called after it ended the server 4 s later [R, 1.004].
- Two dedicated servers can read one `.ted.vol`: add the other folder's Multiplayer and Terrain to `$basePath` and
  set `$consoleWorld::defaultSearchPath = $basePath;` in the second server's file [R, 1.003r].
- **Multiplayer maps on campaign terrain** [C]: the community's own `repath.cs` replaces the stock one and adds the
  folders `campaign\human` and `campaign\Cybrid (Advanced)` to `$basePath` (the M.I.B. Map Pack 6, the campaign map
  packs; one copy adds `multiplayer` too). A campaign map pack's `repath.cs` begins
  `$basePath = ".;keymaps;faces;scripts;vehicles;logos;movies;sounds;campaign\\human;campaign\\Cybrid (Advanced);";`.
  The stock `repath.cs` sets `$basePath` to `.;keymaps;faces;scripts;vehicles;logos;movies;sounds` (and the CD's
  folders), no campaign folder, and stock `console.cs` runs it once, at start-up, with `exec(repath);` [S]: a changed
  `repath.cs` takes effect at the next start. The pack's readme puts the file in the multiplayer folder and says that
  with it "anyone could join your server without having to copy the campaign terrain files to their multiplayer
  folder"; other readmes put it in the main folder [C]. A client with a stock install joins such a map: the campaign
  terrain ships with every install [C, the map packs' readmes]. The same holds for the map's own `.mis` and `.cs`: on
  a stock terrain only the host has them ("only the server admin will need the map...all others may join with no
  problem", the starsparkle2 and IRONAISingle readmes, maps built on City on the Edge) [C].
- **Several dedicated servers run side by side,** one folder each (they share the folder's `console.log`); each takes
  the next free port from 29001, and after 20 refused ports a server does not start. Only dedicated servers may run
  in several copies (stock `console.cs`: "Only dedicated servers can be run in multiple instances") [S]; a client
  beside another client: `client-server.md`, section 3.
- A client runs beside dedicated servers on one PC [R, 1.003r]. With DxWnd in the client's folder the servers lost
  their ports [R, 1.003r, seen once].
- **Restarting a dedicated server** [C]: the dedicated-server shortcut is
  `Launch.exe infiniteSpawn starsiege -s <server file>`. The readmes of six community game types (HercRace,
  Jailbreak, Starsiege Arena, Starsiege Assault, Whack-A-Goad, Team Arena) tell the reader to "copy one of the ones
  included with Starsiege" and point it at their `Server_*.cs`; the Sentinal Mod's adds its own argument after the
  file (`... -s server_DM_ALL.cs -sentmod`). Rock's server was started the same way: his scripts end it with
  `quit();` (60 s after warnings, on the last map of the list or at an admin's command), having written the next
  configuration to a `.cs` file the server file `exec`s at start. Dynamix published `InfiniteSpawn.exe` as a download
  (starsiege.com, 1999).
- **`InfiniteSpawn.exe <exe name without .exe> -s <server file>` starts the server again about 1 s after `quit();`,**
  with the same command line, each time [R, 1.004]. The server file runs again at each start, so a counter kept in a
  file (`fileWrite`, then `exec` of it) carries across restarts; sim time starts at 0 each time; every start appends
  to the same `console.log` [R, 1.004]. `schedule("quit();", 30)` made in the server file itself never runs; made in
  `onMissionLoad()` it does [R, 1.004]: the first `loadMission()` runs after the server file and flushes the
  scheduler on a command-line server [S]. `$version` reads empty while the server file runs and `V 001.004r` in
  `onMissionLoad()` [R, 1.004].
- The scoreboard: built once per map load, never on a timer (`basics.md`, "Scoreboard"). **(checked)**

## 8. Testing a script on a server

- One new thing per run; a test server that is not public (section 7), one per folder, stopped after its run.
- A test that needs AI: one player's drop-in per mission; the player may leave after it (section 2).
- Setting up an AI shooting test or a load test, and what holds an AI still: the skill `starsiege-ai-pilots`,
  sections 4 and 7.
- After every run: `log_errors.py <console.log>` (in the skill's `scripts/`); never call a run good while it prints
  errors.
