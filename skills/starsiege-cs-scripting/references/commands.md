# Commands by purpose

**Home of:** what a command takes, returns and did in the runs. **Not here:** where a command belongs in a script
(`script-kinds.md`), which machine runs it (`client-server.md`), what an AI does under an order (`starsiege-ai-pilots`).

Signatures use the engine's own usage text where it has one; `[x]` is optional. Evidence tags as in SKILL.md (no tag:
settled knowledge of the game): **[S]** = seen in stock scripts, **[C]** = community scripts and tutorials only, **[R]**
= seen in a game run (with the exe version: 1.004, 1.003r, retail 1.000), **[E]** = read from the executable (the
weakest). **In every table below, a row with no tag of its own rests on the engine's usage text and its handlers [E].**
For a name that is not on this page, search `command-index.md`; it lists every registered command. A long row's rules
are in a subsection under its table (`postAction`, `messageBox`, `healObject`, `export` and others); what commands
return for an id that names nothing is under section 2's table.

## Contents

1. Talking to players
2. Objects and the world
3. Creating objects at run time
4. Vehicles and teams
5. Time, flow and randomness
6. Scoring and game flow
7. Strings, maths and data
8. Files and persistence
9. Server administration and networking
10. HUD, cameras and effects
11. Stock library functions that look like commands
12. Formatted text (layout tags)
13. What the `playerManager::` commands give

## 1. Talking to players

| Command | Notes |
|---|---|
| `say(to, channel, text [, wav…])` | **`to` chooses who hears:** `0` or `"Everybody"` = all; a player ID = that player only (`say(%player, 0, "Welcome");`); an unstarred team tag (`IDSTR_TEAM_RED`, no quotes) = that team's players only: `say(IDSTR_TEAM_YELLOW, 1234, %txt, "ene_struct_dest.wav");` (`WAR_Martian_Standoff.cs`) [S]. From a player's own client (quick chat) also `"Team"`, `"Target"`, `"TargetTeam"` (the header of stock `quickchat.cs`) [S]; a client reaches one player with that player's ID, itself with its own (SQCGen 4.0's `qcx::say()`, `qcx::sayself()`) [C]. Not run: other words (SQCGen 3.1's `"MyTeam"`, `"MyTarget"`). **`channel` is a number** that names the line for `killChannel` (the row below). For a plain announcement, to all, to a team or to one player, pass 0, as stock `DMstdLib.cs`'s death message does (`say( 0, 0, %message);`); stock multiplayer scripts pass 0 or 1234 (`WAR_Martian_Standoff.cs`'s team messages) [S]. Extra `.wav` names: one is picked at random. Text may be a starred tag (`*IDMULT_…`); a `\n` starts a new line; empty text with a wav plays the sound only [C]. A `say()` line "will scroll off the screen" (Dolf Kooz) [C]: text that must be read goes in a `messageBox`. Not known: what the engine does with two lines on one channel. |
| `say3D(to, channel, "message", wav, profileid, [{x,y,z} \| {simObject}])` | positional chat sound |
| `messageBox(player, text)` | `0` = everyone. The box stays until the player closes it. **Keep a box to 254 characters or fewer**; the rules: `messageBox` below the table |
| `localMessageBox(text)` | on the machine that runs it; the same 255-character box as `messageBox` [R, 1.003r client] |
| `setHudTimer(seconds, direction, header, timerSet [, player])` | direction: text starting `-` or `d` counts down, anything else up (`-1`, `1`, `down`, `up`). `timerSet` is a string of the digits `1`, `2`, `3` naming the HUD timers to set (`12` sets two). Without `player` it goes to every player. Clear with `setHudTimer(0, 0, "", 1, %player)` [S] |
| `setHudLabel(index, text, posX, posY, visible)` | a free text label on the HUD; index 0 or 1, position as 0–1 screen fractions; clear with `setHudLabel(0, "", 0, 0, false)` [C]. Who calls it: below the table |
| `playSound(player, sound, profile [, object \| x, y, z])` | `0` = all; profiles `IDPRF_2D`, `IDPRF_NEAR`, `IDPRF_MEDIUM`, `IDPRF_FAR`. At most 17 sounds play at once (the limit is 16, tested one late); `sfxSetMaxBuffers` raises it, to 32 at most; the rest are suspended by priority, and a sound that does not loop stops [E, 1.004, not run] |
| `fadeEvent(player, in\|out, seconds, r, g, b)` | **`out` fades the player's view to the colour over `seconds`; `in` fades from the colour back to the view** [S, every stock call]. The seconds are the third argument (the usage text `fadeEvent id In/Out duration redF greenF blueF` [E], every stock call); the dunSiege site's tutorial, which writes the time last, is wrong [S, C]. `player`: `0` = every player (`CTFstdLib.cs` `winEvent()`), else a player ID; a player ID got from `vehicleIdToPlayerNum()` is 0 for an AI, which would fade every screen, so stock tests `if(%playerNum != 0)` first (`randomTransport()`) [S]. The colour is red, green, blue, each 0–1 (`Starsiege_Football.cs`: "Fade to Blue" over `0,0,1`) [S]. Stock pairs `out` then `in` of one colour, the `in` scheduled once the `out` is done: `fadeEvent(%playerNum, out, 1.0, 1.0, 1.0, 1.0);` then `schedule(strcat("fadeEvent(", %playerNum, ",in, 1.0, 1.0, 1.0, 1.0);"), 1.2);`, and schedules the `setPosition()` between them, at 1.0, while the screen is all one colour (`randomTransport()`, `multiplayerStdLib.cs`); stock seconds run from `0.0` to `5` [S]. The cinematics fade to black before a camera change (`script-kinds.md`, campaign). Not run: `HE2.cs`'s colours over 1 and empty seconds (`fadeEvent(0, out, 2, 250,250,250 );`, `schedule("fadeEvent(0, in, , 0,0,0 );",4);`) |
| `setGameInfo(text)` | rules text shown in the game-info screen |
| `killChannel(channel)`, `flushChannel(channel)` | stop the lines on a chat channel (0–65535); `flushChannel` cuts a playing wav at once [C]. Give a speaker a channel of its own so that it can be silenced: Dynamix's `actorTalks(%id, %tag, %wav)` is `say(0, %id, *(%tag), %wav);`, and `killChannel(%id)` runs when that actor dies; cinematic narration is on 2 [S]. OVStdLib 3.51 (dun_Starscaper) puts its messages on channels 10-12 and ambient sounds on 100-200 "to prevent interference" [C] |
| `echo(a, …)`, `dbecho(level, a, …)` | console output |

### `messageBox`

- **Keep a box to 254 characters or fewer, counting each `\n` as one and a tag by its letters.** A box of 254 or
  fewer was drawn whole in every run. At 255 or more every long box of a run is drawn the same wrong way: as its
  first 255 characters, or as only a short centred beginning (4 to 21 characters); what decides which is not known
  [R, 1.000 server, 1.003r client]. The community saw the cut too ("it can only hold so much text", Dolf Kooz;
  "Messagebox is cutting it off", G0liath) [C].
- **The box keeps its size and wraps the text by width,** about 53 characters a line, mid-word. A `\n` starts a new
  line and `\n\n` leaves a blank line, but the box does not grow: a seventh line lies under the OK button [R, 1.000
  server, 1.003r client]. Dynamix uses `\n` in its boxes (`"You've committed too many fouls!\nWelcome to The Penalty
  Box!"`, `Starsiege_Football.cs`) [S, pre-release]; the community uses `\n\n` for a blank line
  (`messagebox(0,"GAME OVER\n\n" @getName(%playerNum)@" won the Game!");`, `SwarmStdLib.cs`) [C].
- **A font tag is not drawn in a box:** a `<F2>` at the start shows as the text `<F2>` [R, 1.000 server, 1.003r
  client]; not run: other tags. Yet two community scripts start boxes with a font tag (CybriTron's
  `AI_CybriTron_Earth_Arena_systems.cs`, `TDM_Bombardment.cs`) [C].
- **A longer text goes out as several boxes:** they wait at the client, the first sent on top, and each Enter closes
  the front box and shows the next (six calls in one function) [R, 1.000 server, 1.003r client; C, dun_Starscaper and
  Wetsun]. Gen. Raven [M.I.B.]'s quick chat gives its help as 17 `localMessageBox()` calls, each numbered `(1/17)` ...
  [C]. `say()` drew the same 300 and 500 characters whole, as several chat lines [R, 1.000 server, 1.003r client].
- **The 255 is the box's:** `localMessageBox()` on a client cuts and wraps the same way [R, 1.003r client].
- **A box sent at the join is the community's greeting:** 261 `player::onAdd()` bodies in the corpus call
  `messageBox(%player, ...)` (NASHERC's "Welcome to NASHERC's " @ $missionName @ "! ...") [C]. It is drawn in the wait
  room at once, over SET PLAYER INFO, before a vehicle is chosen, and waits for OK; while it is open the wait room's
  keys go to the box (JOIN GAME is not reached), and it is not shown again at the drop-in [R, 1.000 server, 1.003r
  client].
- **In the field, a box takes the throttle keys:** while it is open the player's throttle keys do not reach the
  vehicle [R, 1.003r and 1.004] (`fixing-scripts.md`). A long briefing therefore goes at the join.

### `setHudLabel`

Called only by scripts on the player's own machine; Starsiege Nova's server helper reaches it by `remoteEval()` to a
client that has Nova [C]. Not run: the call on a server. For players with only the game, a server script shows a figure
with `say()` or in a scoreboard column.

## 2. Objects and the world

| Command | Notes |
|---|---|
| `getObjectId(path)` / `getObjectName(id)` / `isObject(idOrPath)` | Each takes an id, the id as text, or a path with `\\` or `/`. A missing path gives `getObjectId` empty (`""`) and `isObject` `False` [R, 1.003r]. A bare object name is no reference once the object is in MissionGroup (`getObjectId("h1")` gives nothing); a vehicle just made by `newObject("Name", ...)`, still at the root, is reached by it [R, all three exes]. `getObjectId(0)` is 2048, `isObject(0)` `True` [R, 1.003r and 1.000]. **An id is handed out again once its object is deleted:** the next object made can take it at once, so `isObject()` of an old id says nothing about the old object [R, 1.000 server]. **An id kept across a mission change may name another object:** the next mission's first new Herc took a wreck's old id [R, 1.004, 1.003r and 1.000]; keep no id from one mission to the next (`examples/ss_cleanup_lib.cs`). A wreck keeps its id until it is deleted, and while it exists no new vehicle takes that id [R, 1.004, 1.003r and 1.000]. So check in the same tick as the delete, or keep a number of your own (a mission count). |
| `getNextObject(group, previous)` / `getGroup(obj)` | Walk a group from `0`, passing the last object back, until it returns 0; the group is an id or a path string (`getNextObject("MissionGroup\\City", 0)`, Tem's `DM_City_moving_code.cs`; Rock's `RocksHorsemen.cs`) [C]. **Stop a walk after a count as well:** one walk handed back two objects in turn without end and hung the server [R, a 1.004-based server; the cause not read]; the count is a precaution, not a measured limit. A list of the vehicles kept in array slots as they are made cannot hang (`patterns.md` 9). `getGroup(obj)` gives the parent group's id, which compares with `getObjectId()`'s: `if (getGroup(%this) == $delta)`, `$delta` from `getObjectId("MissionGroup\\vehicles\\CYBRID\\Delta")` through a wrapper (`HE1.cs`) [S]. Inside an `onDestroyed()` handler the destroyed object's `getGroup()` still gives its group (`HE1.cs`, `HC2.cs`; `ce4.cs`'s `destroyGroup(getGroup(%this));`) [S] |
| `addToSet(set, obj…)` / `isMember(set, obj)` | put script-made objects into `MissionGroup` or your own `SimGroup` |
| `getPosition(obj [, x\|y\|z\|r\|d])` | none = `"x y z"`; `r`/`rot` = heading in radians, `d` = heading in degrees. Only the first letter of the axis counts (`xyz` is x, `q` gives 0) [R, 1.003r and 1.000]. To copy a heading into `setPosition`, pass `d`: `rot` passed back turned 90 into 1.57 degrees [R, 1.003r and 1.000] |
| `setPosition(obj, x, y, z [, zrot [, xrot]])` | **The heading (`zrot`) is in degrees:** set 90, `getPosition(obj, rot)` reads 1.570796 [C; R, 1.003r and 1.000]. Heading 0 faces north, and north is +y (Mercs' `MI_Mars_3_SandD.cs` calls `%dy >= 0.866` "north"; `BoostStdLib.cs` moves a vehicle at heading 0 along +y) [C]. **The heading grows to the left:** 90 faces west (-x), -90 east (+x). With the heading `%h` in degrees (`getPosition(%obj, d)`), the point `%m` metres ahead is x + `cos(%h + 90) * %m`, y + `sin(%h + 90) * %m`, as `forward()` in Com. Sentinal's `BoostStdLib.cs` and Gen. Raven's `RC_Rampage.cs` write it (`sin()` and `cos()` are library functions, not commands: `patterns.md`, section 7, which also has stock's way without them, `calcAndDrop()`) [C; S for the directions]; an `xrot` of 180 turns a turret upside down [C]. **A player's vehicle (joined or hosting) keeps its heading:** `setPosition` moves it and leaves the heading as it was (a hosting client's vehicle given 0 kept -1.615235), while a script-made Herc turns; a player's vehicle takes its heading from its drop point in the `.mis` [R, retail 1.000 server, 1.003r and 1.000 clients]. Not known: a way for a server script to turn a player's vehicle (a client's own script turns it with `postAction` `IDACTION_YAW`: `postAction`, below section 4). z: the `getTerrainHeight` row. **A group or set as `obj`** stands in stock campaign scripts: `setPosition( playerSquad, 220,3640,80 );` (`ca0.cs`), `$goad`, a group of two Hercs (`HC2.cs`); `HD1.cs` moves its `zebraGroup`, three Hercs, and then places two of them one by one [S]. Not run: where each member ends up, so place the members one by one when it matters. **The new place reads back a tick later:** a vehicle just made by `newObject` reads `0,0,0` (and heading 0) until a tick after it is placed [R, 1.003r]; a `.mis` StaticShape moved by `setPosition` reads its old place in that tick and the new one 2 s later [R, retail 1.000]. **The map's middle** is `$server::HudMapViewOffsetX`, `$server::HudMapViewOffsetY`: `loadMission()` sets both to 0 before the map script runs, the map script may set them (`DM_Heavens_Peak.cs`: -1500, 2500), then they go to `setHudMapViewOffset()` [S]; `examples/map_middle.cs` gives functions for it (`ss_mapMiddleX()`, `ss_mapMiddleY()`, `ss_mapMiddleZ()`). The HUD map shows 8192 m by 8192 m around it; the terrain's main area is -4096 to 4096 on both axes and repeats outside [C, Super Powio's Terrain Exporter]. No command reads a map's size. **On a building:** a joined player's Herc set 5 m above the roof of an interior (City 8207, 92 m tall) stood on the roof, read back there 3 s and 10 s later (z 192.12); set the same way above a destructible building, a StaticShape (City 8244, 50 m tall; 8235, 18 m), it ended inside the shape (z 105.47 on 8244, 5.5 m above the ground) and could not walk on it, and 8235, already destroyed and drawn as its wreck shape, was not walkable either [R, a 1.004-based improved build, not stock; dedicated server, City]. So a script can put a vehicle on an interior's roof, not on a destructible building (a StaticShape) such as City's 8244 and 8235 (two shapes tried). 8207 and 8244 read their base as their place (`getPosition` z = the ground, 100.0); not known for other shapes. |
| `getDistance(a, b)` / `getGroupDistance(a, b)` | metres between two objects, each an object id or a full path: `getDistance(%obj1, %obj2)` (`missionstdlib.cs` `checkDistance()`), `getDistance(getObjectId("MissionGroup/Center"), $playerId)` (`CA2.cs`) [S]. **For a player pass the vehicle ID:** stock `$playerId` is `playerManager::playerNumToVehicleId($playerNum)` (`CA1.cs`); the community keeps the vehicle ID on the player (`getDistance(%player.car, $navRed)`, `RC_Rampage.cs`) [S, C]. Not run: a player ID. To a deleted vehicle's id it reads 0 or a wrong distance (57-821 m): test `isObject()` first [R, 1.000 server] |
| `getTerrainHeight(x, y)` | the ground's height at x, y; negative where there is no terrain. **Every z a script passes** (`setPosition`, `dropPod`, `setDropPodParams`, an `order(..., Guard, x, y, z)` point, a new object's place) is `getTerrainHeight(%x, %y)` plus a height above it, unless it is read from an existing object with `getPosition(%obj, z)`: `setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );` (`CA4.cs`), `%z = getTerrainHeight(%x, %y) + 60;` (`multiplayerStdLib.cs`) [S]; the community the same (`%z = getTerrainHeight(%x,%y)+20;`) [C]. **It is the ground, not a building or a vehicle on it:** Dolf Kooz's `checkPosition(%this)` (`ovcStdlib.cs`), scheduled 5 s after a convoy vehicle is placed, moves a vehicle that stands more than 10 m above the ground ("on top of a building or another vehicle") by up to 150 m in x and y and checks again 4 s later, and lifts one found below the ground to 3 m above it; one placed inside a building stands at ground height and is not caught [C] |
| `healObject(id, amount)` / `damageObject(id, amount)` / `reloadObject(id, amount)` | `healObject` restores armor and parts, `reloadObject` ammunition; negative amounts reverse them; `healObject(veh, -50000)` kills. The rules: `healObject` below the table |
| `damageArea(obj, x, y, z, radius, damage)` | offsets relative to `obj` [C]; hits structures as well as vehicles; zero damage still shoves things [C]. Not known: who is named as `%destroyer` after such a kill; the M.I.B. ION, EXP and SPYDER maps allow for no player there [C] |
| `damage()` / `damageDetail()` | print, they damage nothing: one console line per part of the vehicle this game's own player controls (name, percent, current/full, armor; `damageDetail()`: what each part contains), so nothing on a dedicated server, which has no such vehicle [E, read in retail 1.000, not run in the game]. No command damages one component: `damageObject()` takes a whole object, `damageArea()` a place [E] |
| `setShapeVisibility(obj, bool)` / `deleteObject(obj…)` / `renameObject(obj, name)` | |
| `playAnimSequence(shape, seq [, forward])`, `stopAnimSequence(shape, seq)`, `setAnimSequence(shape, seq, pos)` | animated static shapes |
| `setStaticShapeShortName(shape, text)` / `setStaticShapeLongName(shape, text)` | scan/target text |
| `objectsWithinRadius(obj, x, y, radius)` | usage text: `(object-id) x y radius`; no stock example |
| `storeObject(obj, file)` / `loadObject(name, file)` | save an object (or tree) to a file and load it back; `loadObject` returns the id. Not every property survives [C]. A group is stored with its members: below the table. A `.veh`/`.fvh` gives a vehicle at 0,0,0 with the file's loadout and skin (bare name found in `Vehicles\`; `vehicle::onAdd` runs inside the call); then `addToSet` it into MissionGroup and set team, pilot and place [R, 1.003r and 1.000]; ordered, it moved and fired after a drop-in [R, 1.003r]. A skin field such as `skins\olyp_cow.bmp` drew on a joined client that has that bitmap [R, 1.000 server, 1.003r client]. With `newObject`, `cloneVehicle` and `dropPod` these are the commands that put a vehicle into the game; `newHerc`, `newTank` and the other data `new...` commands define types and spawn nothing. Not known: what file the mission editor's `ME::PasteFile` (1.003 and later) reads, and whether `loadObject()` reads it |

### `healObject`, `damageObject`, `reloadObject`

- **One `healObject(v, 50000)` puts every part back to full at once,** the armor of every part and the weapons [R,
  1.004 and 1.000; script-made Hercs given no `setPilotId()`, nobody joined]. A heal stops at full; it does not overfill [R,
  1.003r and 1.000].
- **A repair is a heal; ammunition is `reloadObject`.** Its amount is, in Dynamix's words for the pads, the "percent
  of ammo to each weapon" [S]; the stock campaign passes 30, community scripts mostly 5000. `reloadObject(veh, -15)`
  removes ammo [C].
- **For a joined player's vehicle, heal as Rock does:** eight `healObject(v, 50000)` calls 0.1 s apart, then a
  `reloadObject(v, 50000)`, so his heal also reloads [C]. Rock's `RocksVehicleHeal()` (`RocksServerAdmin.cs`):

  ```
  function RocksVehicleHeal(%vehicle)
  {
  	if (!(%vehicle && isObject(%vehicle)))
  		return;

  	schedule("healObject(" @ %vehicle @ ", 50000);", 0.0);
  	schedule("healObject(" @ %vehicle @ ", 50000);", 0.1);
  	// ... the same at 0.2, 0.3, 0.4, 0.5 and 0.6 ...
  	schedule("healObject(" @ %vehicle @ ", 50000);", 0.7);
  	schedule("reloadObject(" @ %vehicle @ ", 50000);", 0.8);
  }
  ```

  In his words, "I don't know why we have to do this so many times to achieve the heal", and the spacing fixed "the
  phantom-damage SS-glitch where damage appears on the HUD, yet the vehicle is healed" (his `version.txt` 2.2) [C].
  Not run: what a joined player's HUD shows after a single call.
- **A smaller heal goes down a priority list:** first the Head's armor (the first part `dumpDamage` lists; a heal
  larger than its lack does not flow on to another part), then the `Armor:` total alone, then the other parts'
  armor together, then the weapons one at a time in `dumpDamage` order [R, 1.004 and 1.000].
- **A heal puts back a weapon that was shot off,** of its mount's type: one weapon per heal call, with a positive
  amount only, once that part's repair has nothing left to change; `reloadObject` skips an empty mount [E, 1.004;
  not run].
- **A negative heal kills:** `healObject(veh, -50000)` leaves a wreck that is still an object, its fields and
  data-store keys kept [S; R, 1.004, 1.003r and 1.000]. Such a kill, or one by `damageObject()`, names the vehicle's
  last attacker as `%destroyer`, or the vehicle itself when nothing had hit it [R, 1.000] (`handlers.md`, "Who
  `%destroyer` is"). A heal of a wreck returns `true` and leaves it destroyed [R, 1.004 and 1.000].
- **Nothing repairs by itself:** a damaged vehicle stays damaged [R, 1.004].
- **No script of the corpus reads how damaged a vehicle is:** `dumpDamage(%v)` only prints it to the console
  (`fixing-scripts.md`, section 4), and Rock's heal is given without a test [S, C].
- **`damageObject` is not taken one for one:** on an Olympian (10000 armor) `damageObject(v, 100)` took 67 to 72
  [R, 1.003r and 1.000]. On a vehicle with an armor component it lowers the armor of every part and leaves their
  structure whole; on one whose armor and shield mounts are empty it lowers the structure of every part and weapon
  (about 8 each for 100) [R, 1.000 server, nobody joined; a weapon's hit on such a vehicle not run]. It also works
  on structures [C].
- **A new vehicle is full:** it is added with full ammunition and armor, so a `reloadObject` or `healObject` in
  `vehicle::onAdd` changes nothing; reload or heal after damage or firing.

### `storeObject` on a group

**A group is stored with its members** [R, retail 1.000]. PlagueDog's "macros" are such files: `storeObject(<group id>,
"Filename.mac");`, later `loadObject("Name", "Filename.mac");`, then `addToSet()` [C; loading a group back not run]. The
game loads a map's `.mis` the same way, `loadObject( "MissionGroup", $server::MissionFileName );` [S, `stdlib.cs`].

### Commands given an id that names nothing

**Test `isObject()` first; never read a command's return value as success.** Given an id or path that names no
object, a command may print a line such as `isGroupDestroyed: object not found: <id>` and goes on; the line is only a
print [E, retail 1.000 and 1.004; not run]. What it then returns:

- **A true value:** `"true"` from `getPosition()`, `setPosition()`, `orbitCamera()`, `warpObject()`,
  `playAnimSequence()`, `stopAnimSequence()`, `editWG()`; `"True"` from `listObjects()` and `inspectObject()`. An
  `if` takes both as true.
- **`0` or `False`** from the others, among them `isObject()`, `getGroup()`, `isMember()`, `deleteObject()`,
  `storeObject()`, `focusCamera()`, `orbitPlayer()`, `setHercOwner()`, `setTurretOwner()`, `redrop()`,
  `cloneVehicle()`, `getVehicleName()`, `getWeaponCount()`, `getWeaponId()`, `getComponentCount()`,
  `getComponentId()`, `setShapeVisibility()`, `setVehicleRadarVisible()`, `forceScope()`,
  `playerManager::vehicleIdToPlayerNum()` (`0`).
- `addToSet()` returns `False` but still adds the members that exist; `objectsWithinRadius()` skips the id and counts
  the others; `isGroupDestroyed()` stops at that id (its row in section 5).

## 3. Creating objects at run time

`newObject(name, Class, args…)` returns the new id. Forms seen in the mission editor's own
scripts [S] and in server mods [C]:

| Form | Makes |
|---|---|
| `newObject(name, Herc, vehicleId)` / `Tank` / `Flyer` | a vehicle with its default loadout, the `defaultWeapons` and `defaultMountables` of the data file that defines its id (a mod's own file included). **There is no `Drone` class: a drone is class `Tank` with a drone id** (`Drone` returns 0 with any case or quotes; `Tank` with drone ids 60, 65, 71, 94, 134 made them) [R, all three exes]. **A wrong vehicle id ends the server with no message** (a Herc with id `"abc"`, 0, -1, 999 or 25, a Tank's id; `Tank, 1`; `Flyer, 1`) [C; R, 1.003r and 1.000]. **An unknown class returns 0 and the server goes on** (`Drone` prints `newObject: persistent create failed`) [R, 1.004, 1.003r and 1.000]; extra arguments (`Herc, 1, 5, 6`) or a missing name return 0 too [R, 1.003r and 1.000]. An id the script first defined itself (`newHerc(id, "H"); exec(file);`) works [R, retail 1.000]: `starsiege-data-scripts`, "Load order" |
| `newObject(name, Turret, turretId)` | then `setTurretOwner(turret, vehicle)`, `setTeam`, `order(turret, Attack, target)`. `Turret, 999` ends the server [R, 1.003r and 1.000]. **Reach:** a turret starts with 200 m; the "Activation distance" set in the mission editor changes it, the 500 in `datTurret.cs` is never read [E, 1.004]. So a turret made by script should keep 200 m (concluded from that, not run) |
| `newObject(name, StaticShape, "file.dts")` / `StaticInterior, "file.dis"` | a `.dis` in a `StaticShape` or a `.dts` in a `StaticInterior` ends the server; a file that does not exist still returns an object [C; R, 1.003r and 1.000]; `setTeam` often does not stick to these [C] |
| `newObject(name, SimGroup)` / `SimSet` | containers; add them to `MissionGroup` with `addToSet` |
| `newObject(name, SimTrigger)`, `ESNavMarker`, `SimMarker` | |
| `newObject(name, ESDropPointGroup)` + `newObject(name, SimDropPoint)` | drop points made by script; spawning with no drop point puts a player under the terrain [C] |
| `newObject("rain", Snowfall, 1, 0, 0, 1)`, `newObject("stars", SimStarField)` | weather and sky: the mission editor makes Rain as `Snowfall, 1, 0, 0, 1`, Snow as `Snowfall, 1, 0, 0, 0`, Stars as `SimStarField` (`registerobjects.cs`) [S]. The editor's New Mission asks for class `StarField` instead (`newMission.cs`) [S], which the exe does not have [E, 1.004], so a new map gets no stars: add them from the object menu (Environment, Stars); `snow(intensity [, windX, windY])` starts snow and `snow(0)` stops it |
| `newObject(name, SimVolume, "file.vol")` | mounts a volume so its files can be loaded (stock `quickchat.cs`: `newObject( TauntsVol, SimVolume, "Taunts.vol" );`) [S]. A map whose terrain volume (the planet's `.Sim.vol`) is missing has no terrain; the console prints `Failed to registerObject of type: SimVolume (terrainVol)` and the same for its `SimTerrain` [R, 1.003r] |

**After making a vehicle:** `setTeam`, `setPilotId` (which ids: SKILL.md section 8), `addToSet` it into a group in
MissionGroup (a mission change then removes it [R, 1.004, 1.003r and 1.000]), and place it above the ground with
`setPosition` or `redrop`; a new vehicle sits at 0,0,0, under most maps, until placed. **An order given in the same
tick as `newObject` is often lost** [C]: give it from `schedule()` a second later. A vehicle of the `.mis` takes its order in
`onMissionStart()` itself (`patterns.md` 1). Delete the vehicle when it dies.
A vehicle's components can be read inside `vehicle::onAdd()` [R, retail 1.000 server, a player's vehicle; C, Rock's
`RocksKlones.cs`, AI clones]. Not run: one made by `newObject()`.

`dropPod(marker [, vehicle])`, `dropPod(x, y, z [, vehicle])` or
`dropPod(x1, y1, z1, x2, y2, z2 [, vehicle])` delivers a vehicle by pod (server only);
`setDropPodParams(dirX, dirY, dirZ [, height] [, speed] [, nearDist])` with `dirZ` negative.
Com. Sentinal advises pods for AI only, since a player's vehicle in one may crash the game; two published maps do it all
the same [C]: `patterns.md` 8. How fast a pod falls: `script-kinds.md` 2, "Drop pods".

## 4. Vehicles and teams

| Command | Notes |
|---|---|
| `getTeam(id)` / `setTeam(id, team)` | **`setTeam` takes one of the four team names:** `*IDSTR_TEAM_YELLOW`, `*IDSTR_TEAM_BLUE`, `*IDSTR_TEAM_RED`, `*IDSTR_TEAM_PURPLE`, or their text (`Red Team`), compared in any case; anything else (an unstarred tag, `"Yellow"`, `*IDSTR_TEAM_NEUTRAL`) makes the object neutral [R, 1.004, 1.003r and 1.000]. `setTeam` works on the server only. **`getTeam` gives that text** (`Red Team`) for a vehicle, or for a player ID (the player's vehicle's team) [R, 1.004]; a neutral object reads `False` [R, 1.004]. `getTeam` takes only an id: a path, a group or 0 reads `Neutral` [R, 1.003r and 1.000]. **`getTeamNameFromTeamId(bit)` gives the same text for a team bit** (1, 2, 4, 8; any other bit `False`: SKILL.md section 3): stock `multiplayerStdLib.cs`'s `getNumberOfPlayersOnTeam(%bits)` counts a team's players with `%name = getTeamNameFromTeamId(%bits);`, then for each player `%team = getTeam(%player);` and `if(%team == %name)` [S]. On a joined client: `client-server.md` 1 |
| `getHUDName(id)`, `getVehicleName(id)`, `getName(id)`, `getSquad(id)` | **The name to show for a player is `getName(%player)`** with the player ID: the commonest call by far; `getName(2049)` read the joined player's name [R, 1.004 and 1.000]. `getHUDName(%vehicle)` is the name the HUD shows for a vehicle, the Pilot block's name for an AI with one. For a turret it is a text with a colour: a script-made one gave `Yellow Turret` [R, 1.003r], one of four such texts in `gui.strings.cs` (`IDSTR_YELLOW_TURRET`, Red, Blue, Purple) [S]; not run: after a `setTeam()`. `getVehicleName(%vehicle)` is the vehicle type's name (`*IDVEH_TR_NIKE`'s text: `Olympian`, `Harabec's Predator`, `Goad`) [C, M.I.B. Scripting Tutorial; R, 1.003r and 1.000], already set inside `vehicle::onAdd(%vehicle)`, where 102 handlers of the corpus read it to pick out a type [C]. **Compare it with the exact name:** the plain tank is `Disrupter`, the Knights' one `Knight's Disruptor` (`Sim.Strings.cs`) [S]; five community scripts wrote `Knight's Disrupter`, which never matches, and one of them destroys the tank for it (`teamSetupStdlib.cs`) [C]. German and French games have other names there (`Trublion du Chevalier`) [S], so comparing with the tag is safer: `if (%name == *IDVEH_KN_TALO)` (`WAR_AI_ShakeUp.cs`) [C]; it is `False` for an object that is not a vehicle [R, 1.003r]. `getName` and `getSquad` take both player IDs and vehicle IDs [C] |
| `getVehicleTechBase(veh)` | e.g. `"H"` for human tech [S] |
| `getWeaponCount(veh)` / `getWeaponId(veh, i)`; `getComponentCount(veh)` / `getComponentId(veh, i)` | loadout inspection, for rule enforcement. The index runs from 0 to the count less 1, and the id is the item's data id, the number its `dat*.cs` block defines. Armor and internal mounts count as components too: `ScanComponents.cs` names the armors (926-931), the cloaks (830, 831), the Shield Modulator (840) and the Shield Capacitor (845) from it, and Rock's `RocksKlones.cs` finds the last two with `if (%compID == 840)` and `== 845` [C]. Stock `vehicle::salvage()` walks them with `%index = 0; while (%index < %componentCount) { %id = getComponentId(%this, %index);` and passes `%id` to `inventoryComponentAdjust()` (`missionStdLib.cs`) [S]. Stock `datWeapon.cs` numbers the weapons a player fits from 101; its ids below 101 (1-4, 6-15, 20 and 21) are special weapons, among them the Nike siege gun, two bombs, two artillery guns and the turrets' weapons; 5 is commented out [S] |
| `isShutdown(veh)`, `isCloaked(veh)`, `getTargetId(veh)`, `getCurrentTargetID(veh)` | With no target (an AI that had just lost its target), `getTargetId()` read empty and `getCurrentTargetID()` `0` [R, 1.000 server]; a client script tests `if (!%vehicle)` after `getTargetId(getNextObject("Squad", 0))` (RocksSock.cs) [C]. Not run: `isShutdown()` of a turret |
| `getShieldDirStr(veh)` | how far the shield is focused, from `0.0` (even) to `1.0` (all of it on the focused side) [E, 1.004]. More: below the table |
| `cloneVehicle(id)` | **Makes an AI copy of a live vehicle, loadout included, and returns the clone's id;** a clone of a player's vehicle is an AI and needs `setPilotId` [C]. Place it with `redrop(%clone)`; it needs no `setPosition`. It writes `temp\temp.veh`: the game's `Temp` folder must exist [R, 1.003r]. Called in `vehicle::onDestroyed()` on the dying vehicle, it makes a live copy in the same second [R, retail 1.000] (Com. Sentinal's `AI_Rampage.cs` clones there too [C]). A clone can take the id of a wreck deleted before it (the `getObjectId` row) [R, retail 1.000] |
| `redrop(veh)` | **Puts the vehicle on the next drop point in turn, and returns `False`.** With `$server::TeamPlay` true it uses the team's group, `MissionGroup\DropPointGroup<N>` (Yellow 1, Blue 2, Red 3, Purple 4), else `MissionGroup\DropPointGroup`; an empty or missing team group falls back to every drop point. Each group walks round robin from its own counter and takes the first point with nothing standing on it, or the last one tried when every point is taken [E, 1.004]. **So set the team before `redrop`;** `setTeam` then `redrop` moves a player to a new team [C]. Server only. On a deathmatch map one counter is shared by every vehicle, and it wraps: two Hercs redropped in turn took points 0, 2, 4, 0 and 1, 3, 5, 1, moved or not [R, 1.004 and 1.000, script-made AI Hercs]; a Herc placed in the `.mis` takes the next point the same way and does not go back to its `.mis` place [R, 1.000 server, deathmatch map, nobody joined]. So the M.I.B. tutorial's "a random drop point" and `SS function.doc`'s "puts them back to their me position" [C] do not hold on a deathmatch map. Not run: a team map; whether a player's own drop moves the counter **When to use it:** the vehicles of a standard DM, TDM or CTF map, respawns included; `setPosition` slightly above the terrain for a chosen spot, for the first load of more AI than drop points (redropped, they stack), and in novel game modes such as Overrun (the basics card, "Making AI"). |
| `setVehicleRadarVisible(obj, bool)` | |
| `setVehicleSpecialIdentity(veh, on\|off [, Yellow\|Blue\|Red\|Purple])` | glow marker (flag carrier) |
| `setHostile(team, hostileTeam…)` | by its name, which teams `team` treats as enemies; stock calls it once each way. Nine stock campaign missions call it, eight in `onMissionStart()`, `HA1.cs` in `onSPClientInit()`: `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW);` [S]. **One team alone** makes it hostile to nobody and undoes an earlier call for it: `KOTHstdLib.cs` of Dynamix's January 1999 beta sets `setHostile(*IDSTR_TEAM_PURPLE, *IDSTR_TEAM_RED);  // purple hostile only to red` and later `setHostile(*IDSTR_TEAM_PURPLE);  // no purple hostilities` [S, pre-release]; eight of the nine stock missions write this one-team line for Purple [S]. A team may be given itself, or several teams: `setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);` (Gen. Stormtrooper's `DM_Outpost_Terra.cs`) [C]. No stock multiplayer map of 1.004 calls it; community ones do, most in `onMissionStart()` [C]. **On a server it holds for the maps after it too:** the sides are set back only when the server is created [E, 1.004, not run]. The one run is of a campaign mission: an enemy ordered to attack fought the player with the pair and without it (`script-kinds.md`, campaign) [R, 1.003r] |
| `setNavMarker(marker, active [, player])` | `-1` as player selects the marker for the single player [S]. **In multiplayer it shows the player nothing:** `setNavMarker(marker, true, %vehicle)` (the `ctfStdLib.cs` form) gave no label and no mark until the player pressed N (`IDACTION_NAVPOINT_NEXT`), and N labelled the marker the same without the call [R, 1.000 server, 1.003r client]. **A named nav point is placed in the `.mis`:** N labels a marker with its string tag from `mission.strings.cs` (training1's `Nav Alpha (57 m)`, `ctf_stab_n_grab.mis`'s `Blue Base (57 m)`; the object name is not the text); a script-made marker has no tag and reads `nav point (148 m)`, and no command sets the tag [R, 1.000 server, 1.003r and 1.000 clients, each marker given `setTeam(..., *IDSTR_TEAM_RED)` and `setNavMarker(marker, true, %vehicle)`]. The label's distance reads about 3 m under the server's `getDistance`; under 125 m a flat green mark is drawn on the ground at the marker [R, 1.000 server, 1.003r client]. Not known: why a `.mis` marker left Neutral, with no `setNavMarker`, showed no label after N |
| `getVehicleNavMarkerId(veh)` | the nav marker a player dropped; `getPosition` works on it [C] |
| `violate(veh)` | shuts the vehicle down and strips ammo |
| `setPilotId(veh, pilotId)`, `setHercOwner(slave, owner)`, `setTurretOwner(turret, owner)` | AI pilot; escort ownership. `setPilotId` has no return value (the console prints `False`). Which ids to use, and what it does on a player's vehicle: SKILL.md section 8 |
| `postAction(vehicleId, IDACTION_X, value)` | fires an input action from script, e.g. `IDACTION_ECM_TOGGLE` [S], on a vehicle that exists, never on the player. The rules: `postAction` below the table |
| `allowVehicle(id\|keyword, bool)`, `allowWeapon(...)`, `allowComponent(...)` | server rules; keywords and ids in `script-kinds.md`. **Every call returns `False`; only the keyword `display`, given with a second argument (`allowComponent(display, true);`), shows whether it worked: it prints the allowed ids in the console; without the second argument only the usage text is printed** [R, 1.004 and 1.000]. **There is no count argument on a multiplayer server:** with three arguments `allowComponent` and `allowWeapon` print their usage text and change nothing [R, 1.004 and 1.000], though one community command list gives one (`allowComponent(133,true,1);#allow one(1) zeta reactor`, `SS function.doc`) [C]. A ban does not reach AI a script makes (`script-kinds.md` 3) [R, 1.000]. Stock campaigns set counts with `inventoryComponentSet(planet, id, amount)` and `InventoryComponentAdjust(planet, id, n)` [S] |

### `getShieldDirStr`

It reads `0.0` when the shield is even (`50 / 50` on the meter) and `1.0` when all of it is on the focused side, the
front unless the shield was turned; `0.0` too for an id that is no vehicle [E, 1.004]. Stock `training4.cs` checks it
once a second, `if (getShieldDirStr($playerId) == 1.0)`, after telling the player to press PGUP "several times to
transfer your shield energy forward" [S]. It is not the shield's charge: Rock found no way to read that and estimated
it (`starsiege-ai-pilots`, `cases.md`, section 6) [C]. Not run: an AI vehicle; a vehicle with no Shield Modulator.

### `postAction`

**A posted value is not a key's press and release:** each post sets the action anew, whatever came before, and 0 is
not a release. Unless a line says otherwise, these are a client's own script posting to its own vehicle [R, 1.000
server, 1.003r client].

- **Only to a vehicle that exists,** never to the player, and **with its value:** without one it prints its usage
  and does nothing [R, 1.003r client]. On the client the own vehicle is `getNextObject("squad", 0)`, which in the
  vehicle bay already gives an object at 0 0 0 (`client-server.md` 7). `postAction` returns `True` also when the
  value is not applied (an unpowered vehicle).
- **A posted 0 or fraction does not arrive as written; as text with a sign, `"-0"`, `"+0.5"`, it should** [E, 1.004;
  not run in Starsiege]. `postAction` first takes a value that begins with a digit for an object's id, because an
  action may be given an object (stock `editor.cs`: `postAction(EditorGui, Attach, $ME::camera);`) [S]; only when no object has that id is it read as a
  number. The part before the point is the id, and id 0 finds the simulation itself, whose own id is 2048. So `0`, `0.0`
  and `0.5` all arrive as 2048, while 1, 2 and anything with a sign arrive as written. That fits the runs below: a
  posted 0 turns and drives as 1 does, 0 and 0.5 do not stop a fire, -1 works. Tribes, on the same engine, had this
  fault: its scripts post `-0` [C], and Dynamix's release notes for Tribes 1.2 say "PostAction now correctly deals with
  0 action values (no longer have to post -0)." By the same reading `IDACTION_WEAPON_SELECT` 0 (weapon 1) and
  `IDACTION_WEAPON_GROUP_SELECT` 0 (group 1) need the sign too. A value in a key map (`bindAction`) does not pass
  through `postAction`: stock's plain `0` and `"0.2"` work there. Not run: whether a posted `"-0"` ends a turn, a drive
  or a fire; end those as the next bullets say.
- **Turn:** `IDACTION_YAW` 1 and 0 turn left (heading rising, the left arrow's way), -1 turns right; a -1 posted
  during a turn reverses it at the same rate (the right arrow's make is `IDACTION_YAW, "-1.0"`, stock
  `keyMaps\_defKeyboard.cs:26` [S]). The rate is about 1.05 rad/s whatever the value. **Only `IDACTION_STOP` 1 ends a
  turn,** and the heading then holds.
- **Throttle:** `IDACTION_SPEED` 1 and 0 drive full forward, -1 backward. `IDACTION_REVERSE_THROTTLE` (posted with 1)
  inverts a full throttle, a second one turns it back, and one posted from a stop does nothing; the key maps bind it
  with no value (`keyMaps\_defKeyboard.cs:21`, numpad0; `Joystick.cs`'s `button4`) [S, C]. **Only `IDACTION_STOP` 1
  stops the vehicle;** it then holds its place, after rolling a few metres. An Adjudicator at full forward went on forward
  2.0 to 2.5 s after a -1 and backed at about 11-13 m/s from 3.5-4 s after the post: a backward time counted from the
  -1 includes those seconds (other vehicles not run). On a stock 1.004 client, `IDACTION_SPEED` 1.0 moved a Herc within a second, to about
  23.8 m/s [R, stock 1.004 client]. Not run: -1 from a standstill or after `IDACTION_STOP` 1; whether the player's own
  throttle keys pressed during a posted move stay in effect.
- **Fire: a posted fire is never released by a 0.** `IDACTION_FIRE` 1 fires at every reload until the ammunition is gone
  (all six mines of a Proximity 6 pack, 1.5 s apart); `IDACTION_FIRE` -1 ends it, and a later 1 fires again.
  `IDACTION_FIRE` 0, 0.5, a second 1, 2, `IDACTION_STOP` 1 and `inputRelease()` (returns `False`) do not end it; a -1
  with nothing before it fires nothing. **One shot is 1, then -1 within the reload:** 1 then -1 0.2 s later laid one
  mine. A real key's release (its binding's `break`) ends a key's fire. No corpus script posts `IDACTION_FIRE`. -1 is
  also a press value in stock key maps (`WingmanLight.cs`: `client-server.md` 4). A fire action fires the selected
  weapon group: linked weapons together, unlinked ones in turn, one a shot. Different weapons start unlinked (Pilot
  Guide) [S]. `IDACTION_WEAPON_MODE_SELECT` 1 linked the selected group's two weapons [R, retail 1.000 server, 1.003r
  client]; it is the L and Tab keys' action, which links and unlinks [S]. Not run: 1 on a group already linked. For one
  weapon of several, select it first: `IDACTION_WEAPON_SELECT` 0 to 5 is weapon 1 to 6 (post the 0 as `"-0"`, above),
  until `IDACTION_WEAPON_GROUP_SELECT` 0 to 2 selects a group again [S, `actionTable.cs`; Dynamix's `Docs\Input.txt`,
  Aug 1998]. Not run: a posted `IDACTION_WEAPON_SELECT` (the Herc of the run above carried only a mine pack).
- **Target:** `IDACTION_TARGET_SELECTED` 0 selects at once.
- **Shield focus:** `IDACTION_SHIELD_FOCUS_ADJ` adds its value to the focus, which stays between 0 and 1 [E, 1.004; not
  run]. A positive value narrows the shield, a negative one widens it (`Narrow shield focus`, `Widen shield focus`,
  stock `action.strings.cs`) [S]. So one post of 1 gives the narrowest focus from any setting; the PgUp key's 0.2 is a
  fifth of that (`client-server.md` 4). It needs a Shield Modulator. To AI, Rock posts 1 once and Drake six times in
  half a second; Drake does not say why [C].
- **From the server:** a server's own script that posted `IDACTION_SPEED` 1 or `IDACTION_STOP` 1 to a Herc it made,
  with nobody joined, ended the retail 1.000 server (0xC0000005); `IDACTION_FIRE` 1 moved nothing and hit nothing
  [R, 1.000; 1.004 and a joined player not run]. Servers do post shield actions to their AI (Drake's
  `duelStdLib.cs` `smodFocus()`) [C]; the forms: `starsiege-ai-pilots`, section 8. Not run: a shield
  post from a server with nobody joined.

## 5. Time, flow and randomness

| Command | Notes |
|---|---|
| `schedule(codeText, seconds [, object])` | runs the text later, with no function running; delays may be fractional. It works on a joined client too (below). The rules of the text: SKILL.md section 6; the return value and the third argument: below the table |
| `flushConsoleScheduler()` | cancels every pending `schedule`, the stock libraries' included (`CTFstdLib.cs` `carrierDeath()`, `multiplayerStdLib.cs` `Zen::recharged()`, `missionStdLib.cs` `checkDistance()`) [S]. Stock `stdlib.cs` calls it at each mission load on a command-line server only (`if ($CmdLineServer)`); Rock's admin package calls it in `onMissionEnd()` ("less crashes for schedule-intense implementations... like AIs and cloning"), Post-Prometheus `ab4.cs` "To prevent self-scheduling functions from ghosting over" [C] |
| `eval(codeText)` / `exec(file)` | `eval` runs in the caller's frame and returns the text's value. `exec` takes `.cs`, `.mis`, `.dsc`, `.mac`; without an extension `.cs` is assumed [C]. **A path with a folder is read from the game folder:** stock `training_fns.cs` runs `exec("keymaps\\Key_Mouse_DigiJoy.cs");` [S]; Rock's packs go in a `RocksStuff` folder in the game folder ("The resulting files should be located in the ./Starsiege/RocksStuff directory", his `RocksServerAdmin.doc`) and run `exec("RocksStuff\\RocksKlones.cs");` after `if (isFile("RocksStuff\\RocksKKAdmin.cs"))` (`RocksKKServer.cs`) [C]. A bare name is looked up in the search path, stock `repath.cs`'s `$basePath = ".;keymaps;faces;scripts;vehicles;logos;movies;sounds";` [S]; a file in `multiplayer\` was found by its bare name too [R, retail 1.000] (section 8, `export`) |
| `getCurrentTime()` | whole seconds of simulation time; stock pads compare it with stored reset times |
| `getSimTime()` | simulation time in seconds, with fractions; differences give durations [C]. In a scheduled call it is the time the call was scheduled for, to 0.01 s (a 0.01 s chain reads 5, 5.01, 5.02 ...) [R, 1.004, 1.003r and 1.000]. It works on a joined client too: client scripts time with it (Nova's `Nova_NetLib.cs` ping, Gen. Raven's `quickchat.cs` ping and flood guard `$lastQCtime`, SQCGen's `$qcx::daemonTime`) [C] |
| `getDate()`, `getTime()` | wall-clock text, for logs |
| `randomInt(min, max)` | both ends included; if `max` is below `min` the result is always `min` [R, 1.003r and 1.000]. Seeded from the clock when the game starts (the AI's shared generator at each vehicle made); no command sets a seed, so a scene with AI never plays the same twice [E, 1.004; not run] |
| `randomFloat(min, max)` | needs both arguments (its usage text says one) |
| `isGroupDestroyed(group [, more…])` | `True` when every listed object or group is destroyed; a single vehicle id works too. A wreck counts as destroyed; a group or list with one live vehicle does not [R, 1.003r and 1.000]. **A deleted vehicle is not "destroyed":** after `deleteObject()` it reads `isObject` `False` and `isGroupDestroyed` `False` (the console prints `isGroupDestroyed: object not found: <id>`), as does a path or id that names nothing; so test `isObject()` first [R, 1.000]. **It stops at the first id that names nothing** and returns `False`; later arguments are not looked at. With no argument it prints its usage and returns lowercase `"true"` [E, retail 1.000 and 1.004; not run]. **It works on structures:** stock `CE2.cs` tests `isGroupDestroyed(myGetObjectId("MissionGroup/Metagens/Alpha"))` [S], and `.mis` Zen generators destroyed by `damageObject()` read destroyed [R, retail 1.000] |
| `isSafe(team, centreObject, radius [, flag])` | `True` when no live object hostile to `team` (a team name, not Neutral) is inside the box reaching `radius` metres each way from the object. The fourth argument changes which object kinds count (not fully traced) |
| `Pick(objOrSet, …)` | a random vehicle or shape from the objects/sets given |
| `deleteVariables(pattern)` / `deleteFunctions(pattern)` | wildcards, e.g. `"$ScoreBoard::*"`. `deleteVariables("$st*")` cleared `$stNote` and `$stPlace` and left `$st` itself [R, retail 1.000]: to clear the bare name as well, name it too |
| `isFile(name)` | **Returns `True` or `False`, so test it plainly: `if (isFile(name))`** [R, 1.003r and 1.000], as stock `stdlib.cs` does (`if( isFile("playerPrefs.cs"))`); `autoexec.cs`'s `if (isFile("defaultPrefs.cs") != "")` is true for both answers (`False` is not the empty string) [S]. The name is the path from the game folder, a folder included (Rock's `isFile("RocksStuff\\RocksKKAdmin.cs")` [C]); letter case does not matter and `\\` or `/` both work. It does not search: `isFile("Olympian.fvh")` was `False` for a file only in `Vehicles\`, which `loadObject()` found by that bare name, while `isFile("vehicles\\Olympian.fvh")` was `True`. A file written by `storeObject()` reads `True` at once [R, 1.003r and 1.000]. `True` does not mean `exec()` will find the file: one new in the run is not in the file index (the `appendSearchPath()` row) [R, 1.000] |

### `schedule`: the return value and the third argument

- `schedule` **returns the time it will fire**, in whole seconds on the `getCurrentTime()` clock
  [R, 1.004, 1.003r and 1.000], or `False` when nothing was scheduled (the third argument names no object
  [R, 1.003r and 1.000]; the scheduler not running [E]). There is no cancel by id [E]. The stock CTF library
  uses the return value instead: `%vehicle.timer = schedule("carrierDeath(" @ %vehicle @ ");", $flagTime);`, then in
  `carrierDeath()` `if(%vehicle.timer == 0) return;` and `if(%vehicle.timer <= getCurrentTime()) { ... }`
  (`CTFstdLib.cs`) [S]. Setting the field to 0 cancels it, and an old timer that fires after a newer one was set sees
  a later time and does nothing.
- The optional third argument posts the event to that object instead of the console scheduler
  [E]: if the object is deleted before the time, the text never runs; an object already gone at the call
  makes `schedule` return `False`; `0` behaves as no object [R, 1.003r and 1.000]. No script of the corpus passes a
  third argument (about 25,000 calls, stock, Dynamix's discs and community) [S, C].
- **The third argument does not drop the text at a death:** a destroyed vehicle is a wreck, still an object. On a
  joined client, text tied to the client's own vehicle (`getNextObject("squad", 0)`) ran at its time, also after the
  server destroyed that vehicle (`isObject` stayed `True` on the client) [R, 1.000 server, 1.003r client]. A text
  that must not run after a death tests the vehicle inside the text (`isGroupDestroyed()`; on a client not run). Not
  run: a vehicle deleted on the client before the time. (A vehicle's id differs between the two machines:
  `client-server.md` 7.)

## 6. Scoring and game flow

| Command | Notes |
|---|---|
| `getKills(player)`, `getDeaths(player)`, `getTeamKills(team)`, `getTeamDeaths(team)` | what the stock libraries read for the Kills and Deaths columns and the score. **A map may define `getKills()` itself** (45 map files do), to return a count it keeps in its own `vehicle::onDestroyed` (`WAR_Martian_Standoff.cs`: `%player.numKills`); that function is then `getKills()` for every caller [S, C], so read the map's tree before saying what a call returns (`patterns.md` 9, "How a map counts kills its own way"). On a stock deathmatch map no file of the chain defines them, and the engine's commands answer [S; R, 1.004 and 1.000] (`basics.md`, "Scoreboard") |
| `serverResetScores()` / `serverInitScoreBoard()` | zero the scores / rebuild the board |
| `missionObjStatus()` | `ALL_COMPLETED`, `ONE_OR_MORE_FAILED`, `IN_PROGRESS` or `NO_PRIMARY_OBJS` |
| `forceToDebrief([reason])` | ends a single-player mission |
| `MissionBriefLoad()`, `MissionBriefFlush()`, `MissionBriefEcho()` | the mission brief's blocks (`MissionBriefInfo`, `MissionBriefObjective`, `DropPoint`). Stock `stdlib.cs` calls only `MissionBriefFlush()` [S]. `Echo` prints nothing when no brief is loaded [R, 1.000]. Read in retail 1.000, not run [E]: `Load` takes the first `MissionBriefInfo` (a second is ignored), sorts the objectives by `isPrimary`, and refuses while one is loaded (`MissionBrief::Info is already loaded, call flush first`); `Flush` empties the lists and deletes the declared blocks of the three kinds, which must then be declared again; `Echo` prints the loaded brief. The objectives dialog reloads by itself when the number of declared objectives changes, so one declared in mid-mission should show with no command [E, a prediction]; a changed `status` needs no reload. The vehicle lab's inventory goes by the info's `planet` field [E] |
| `missionEndConditionMet()` | **ends a multiplayer map:** a dedicated server moves to the next map in its cycle, a hosted game restarts the map [C]. It takes no argument and names no winner, so the script says who won first, as stock does: `fadeEvent( 0, out, 1.5, 1.0, 0, 0 );` in the winner's colour, `schedule( "missionEndConditionMet();", 1.6 );`, then `messageBox(0, "Red team wins!")` (`WAR_Martian_Standoff.cs`, `checkForWin()`); `CTFstdLib.cs`'s `winEvent()` fades after 5 s and ends after 10 s, so the box is read [S]. To change map: set `$server::Mission` (and `$MissionCycling::Stage0`) first [C]. There is no `cycleNextMission()`: no command and no script of the corpus has that name; a timed map change calls `missionEndConditionMet()` |
| `notifyMissionEnd(text)` | sends everyone to the wait room with a message [C] |

The scoreboard's columns (`$ScoreBoard::PlayerColumnHeaderN`, `getPlayerScore()`, `$killPoints`): `basics.md`,
"Scoreboard"; the stock library functions behind them: `script-kinds.md`, "Stock library helpers".

## 7. Strings, maths and data

| Command | Notes |
|---|---|
| `strcat(a, b, …)`, `strlen(s)` | |
| `strAlign(width, left\|right, s)` | pads to `width` (`right` pads on the left), or **cuts to the first `width` characters** when `s` is longer, for `right` as for `left`. Width 0 gives `""`; a negative width gives `s` unchanged, not cut. Only the first letter of the second argument counts (`l` = left) [R, 1.004, 1.003r and 1.000] |
| `convertSpaces(s)` | returns the text with an underscore for each space (Rock's comment in `RocksServerAdmin.cs`) [C]; since 1.003, not in retail 1.000 [E]. Stock `newMission.cs` passes a typed mission name through it before it builds the file names (`%missionName = convertSpaces($NM::missionName);`) [S]; the community calls it on player names before comparing them (`BoPstdlib.cs`) and in {GotLag?}'s `GLUtil.cs` string helpers [C] |
| `floor(x)`, `sqrt(x)` | the only maths functions |
| `tagGetString(tag)` | a tag's text, like the `*` operator |
| `dataStore(obj, key, value)` / `dataRetrieve(obj, key)` / `dataRelease(obj, key)` | key/value storage on an object; use object `0` for global data [S]. The keys go with `deleteObject` and at a mission change; a wreck keeps them; keys on object `0` survive a mission change; `dataRelease` returns True even for a key never stored [R, 1.003r and 1.000] |

## 8. Files and persistence

| Command | Notes |
|---|---|
| `fileWrite(filename, append\|overwrite, string0, …, stringN)` | writes the strings as one line, joined with nothing between; `overwrite` writes from the start of the file without shortening it (old bytes stay after shorter new text) [R, 1.003r and 1.000] |
| `export(pattern, file [, true])` | writes matching globals as assignment statements, ready to `exec` back. **It starts the file anew unless the third argument is `true`.** The rules: `export` below the table |
| `exportFunctions(pattern, file)` | by its name the same for functions [E, the name only]: no script of the corpus calls it and it has not been run |
| `record(name)` | **a client records its game, if called after the main menu has opened and directly before the join:** `record("mygame"); joinServer("IP:...");`. It prints `Recording file set to "recordings\<name>.rec"` (the game adds the folder and `.rec`; a backslash in the name becomes `_`) and the file is made; called in the game it prints `you must start recording BEFORE you enter a game` [R, a 1.003r client on a retail 1.000 server; the file made on 1.004 too, R]. **The printed line does not prove a file:** opening the main menu empties the name [E, 1.004], so `record()` in a start-up script followed by a join with `+connect` printed it and made no file [R, an improved 1.004 build, not stock]. If the file exists, the new name gets a number: `gate3_S2` became `gate3_S20.rec` [R, 1.004]. `$pref::PromptToRecord = "True"` before a scripted `joinServer()` gave no dialog and no file [R, a 1.003r client on a retail 1.000 server]. The manual's way: the Recordings option shows a Record prompt at the start of each mission, with a time limit (about 60K a minute; 0 for no limit) [S, the Starsiege pilot guide] |
| `appendSearchPath()` | re-scan the search path so a newly written file can be found: needed before `exec` of a file written during the run; it returns `true` [R, 1.004 and 1.003r]. Not in retail 1.000: it prints `appendSearchPath: Unknown command.`, returns `False`, and `exec()` of a file new in that run prints `exec: invalid script file`; a file already on the disk at the start is read [R, 1.000] |

### `export`

- **It starts the file anew unless the third argument is `true`** [R, 1.004 and 1.000]. With `true` the lines are
  added (stock `stdlib.cs`'s second call, `export("$IRC::*", "defaultPrefs.cs", true);`); with none, or with the bare
  words `append`, `false` or `overwrite` (the corpus's commonest, 49 calls), only the new lines are left.
- **What it writes:** one assignment per matching global, every value in quotes (`$ex5 = "12288.5";`; an array entry
  by its pasted name, `$ex71_2 = "arr";`), e.g. `export("$pref::*", "defaultPrefs.cs")` (stock `stdlib.cs`) [S]. The
  pattern may be one exact name with no `*`: `export("$ex1", file)` wrote `$ex1 = "plain";` [R, 1.004 and 1.000], and
  the corpus's commonest first argument is `"$MIplaceHolder"` (Mercenaries, Inc.) [C]. A pattern that matches nothing
  writes nothing and still returns `True`; `export("*", file)` wrote every variable a client in play held (736
  lines) [R, retail 1.000 client]. The `$` may be left off: Starsiege Nova's `export("client::*", "playerPrefs.cs");`,
  PlagueDog's `Export("RV_*","RVCSettings.cs");` [C]. **A pattern is a prefix and a `*`,** as stock's
  `"$pref::*"`; the community also uses prefixes with no `::` (Orogogus's `export("$MIPlayer*",
  "multiplayer\\MercsIncPlayerList.cs", False);`, `MercsInc.cs`; `export("$best*", ...)` in his `StarsiegeAssault.cs`
  and in `TDM_CybriTron_Venus.cs`) [C]. Such a prefix works: `export("$ex*", file)` wrote every global whose name
  begins so [R, 1.004 and 1.000].
- **A character whose hex code has a digit A to F is written wrong** (`\xA9` as `\xK9`, `\xFF` as `\xPP`), and
  `exec()` of the file stops at that line with a syntax error, losing the lines after it; quotes, backslashes, tabs,
  newlines, numbers and codes with digits 0 to 9 come back the same [R, 1.004 and 1.000]. GLUtil's `ExportEx()` works
  round "the export() bug (it exports invalid hex)" [C].
- **A state file is begun with one `export()` and continued line by line,** as Orogogus's Mercenaries, Inc. writes
  its lists (`export("$MIplaceHolder", "multiplayer\\MercsIncPlayerList.cs", overwrite);`) [C]. A line is added with
  `export("$exactName", file, true)`, which quotes the value for you, or with `fileWrite(file, append, ...)`, which
  writes the text as given, so a text value needs its quotes written as `\"`. Ship the file with its starting values
  and read it back with `exec()`, as Mercenaries, Inc. does at each load of its lobby map [C].
- **Reading it back:** in Mercenaries, Inc.'s form (`export(... "multiplayer\\state.cs", overwrite)` and `fileWrite`
  lines, the file shipped with `$st = 1;`), `exec("state.cs")` read the new text in the same run, at the next mission
  and after a restart; the path written with `multiplayer\\` and the bare name given to `exec()` were one file, in
  `multiplayer\`; the lines end CR LF [R, retail 1.000]. A file on the disc at the start is found by `exec()` after an
  `export()` into it in the same run; one new in the run is not, on retail 1.000 (the `appendSearchPath()` row) [R,
  1.000]; a file written in one run is read at the next start of the same folder [R, 1.004 and 1.000].

Keep file names plain. Community authors report crashes when a path names a folder, and that
only the game folder and `multiplayer\` work [C]. Never build a file name from player-supplied
text.

## 9. Server administration and networking

| Command | Notes |
|---|---|
| `kick(player [, reason])` | stock script wrapper around `net::kick(player, reason)`, defined in stock `stdlib.cs`, retail 1.000's included (the retail disc's `scripts.vol`) [S] |
| `ban(playerId, minutes [, reason])` | forgotten when the server restarts; no script can lift it [C]. Read in 1.004's code [E, not run]: a ban is kept by address AND port, in memory only, so a player who comes back from another port is not recognised; a negative number of minutes does nothing |
| `getConnection(player)` | `"IP:a.b.c.d:port"`, or `"LOOPBACK"` for the host [C] |
| `isEqualIP(address, mask)` | compares addresses; a 0 octet or port in the mask is a wildcard [C]; since 1.003 (its patch readme) [S], not in retail 1.000 [E] |
| `getPing(id)`, `getTeamAvgPing(id)` | read 0 (and `0.0`) for a client on the same PC as the server, in the wait room and in the field [R, 1.004 and 1.000]; Rock wrote that it always returns 0 [C]. Not run: a client on another machine |
| `playerList()` / `players()` | print players and their IDs to the console |
| `getConnectedClient()` | on a client: its own player ID |
| `ignorePlayer(player, bool)` | mutes a player's chat on the machine that runs it; 1.004, not in retail 1.000. A server's script has no mute: below the table |
| `remoteEval(target, Name, args…)` | call a `remoteName` function on another machine (SKILL.md section 7) [R, 1.003r and 1.000] |
| `focusServer()` / `focusClient()` | choose which side the following console commands act on. `focusServer()` returns a value: stock `editor.cs` ends `if(focusServer()) ME::init();` [S]. Not run: what it returns, and where the commands after it act, on a client joined to another machine's server |
| `newServer()` / `deleteServer()`, `joinServer(address, password)`, `disconnect()` | calling `joinServer` from anywhere but the Join screen can crash [C]; the menu's own form, `joinServer($client::ConnectTo, "", "Join.gui");`, joined from a start-up script [R, 1.003r client] |

**Commands that ended or broke the game when typed bare** [C: one community command list, `SS function.doc`, which called each console command with no arguments; its exe version is not named]: crashed, `debug()`, `deleteClient()`, `loadSinglePlayMission()`, `preLoad()`, `Ted::attachToTerrain()`, `Ted::getMaxBrushDetail()`, `Ted::redo()`; a "Pure Virtual Function" error, `inputOpen()`, `world()`, and `stopPlayerVehicle()` ("crashes server"); "causes problems, eventually crashes", `newServer()`, `deleteServer()`, `disconnect()`, `ME::ReloadMission()`; `newClient()` closed the client; `inputClose()` "kills all input on the client" until the game is restarted; `createSSMutex()` and `quit()` closed the game. On a 1.004 server `newClient()` returned `True` and made no player, and `deleteClient()` after it ended the server (`servers-and-lifecycle.md`) [R, 1.004].

**Commands that do nothing:** `nightVision`, `goto`, `playVoice` and `loadSinglePlayMission` are registered with no
code behind them [E, 1.004]. The first three, called bare, print nothing [R, retail 1.000], and no script of the corpus
calls them. For `loadSinglePlayMission()` stock `stdlib.cs`'s function of that name [S] runs in the command's place: called
bare it printed `Could not locate object: campaignInfo` and hung the client [R, retail 1.000].

### `ignorePlayer`

It mutes a player's chat on the machine that runs it. Only client scripts call it (Rock's `RocksSock.cs`,
[OF]Pincushion's `SQCGen.cs`) [C]; not run on a server. **A server's script has no mute:** no command of 1.004 is named
for one [E, the names], and no known callback hands it what a player says. It can `kick()` or `ban()`: the M.I.B. IP
Logger/Banner's `motd.cs` kicks a listed address at each join [C]. The mute for flooding the chat is made by the
sender's own client (`client-server.md` 1).

## 10. HUD, cameras and effects

| Command | Notes |
|---|---|
| `setHudMapViewOffset(x, y)` | centres the HUD map on x, y; stock `loadMission()` feeds it `$server::HudMapViewOffsetX/Y` after the map script ran, so a map sets those globals at its top level; they then hold the map's middle (the `setPosition` row) [S]. A later call moves the HUD map without changing the globals |
| `setWidescreen(bool)`, `setStarsVisibility(bool)`, `setSkyMaterialListTag(tag)` | cinematic scene setting |
| `focusCamera(camera, path)`, `setFlybyCamera`, `setOrbitCamera`, `setTowerCamera`, `setDominantCamera`, `setPlayerCamera`, `cameraLockFocus` | cinematic cameras; each waypoint fires `<path>::camera::waypointN`. **In multiplayer `setFlybyCamera(%v, -15, 0, 15)` moves a joined client's view** to an outside camera close on `%v`, its own vehicle or another, with no HUD (the M.I.B. RACE maps' winner camera; Dolf Kooz's `assasination.cs` on a held AI Herc), and `setPlayerCamera()` puts it back in the cockpit; each returns `False` (no return value) [R, retail 1.000 server, 1.003r client, one client joined]. Not run: two clients joined (whose view moves); driving during the fly-by |
| `cdAudioCycle(track, …)`, `cdAudioStop()` | CD music; runs on the machine that calls it |
| `setCursor(simCanvas, "file.bmp")` | the mouse cursor's picture, on the machine that calls it; stock `console.cs` sets `"cursor.bmp"` [S]; another of the game's `.bmp` files works the same [C] |
| `squawkEnabled(squadmate, bool)` | mutes a squad mate's radio |
| `addGeneralOrder(label, "code();")` / `removeGeneralOrder(label)`, `addSquadOrder(label, "code();")` / `removeSquadOrder(label)`, `forceCommandPopup()` | entries in the player's command menu (campaign); the code runs later, like `schedule` text |

GUI, key binding and client-only commands are in `client-server.md`.

## 11. Stock library functions that look like commands

Not commands but stock script functions (`kick`, `randomTransport`, `getPlayerScore`, ...), each available once the
library that defines it is loaded: `script-kinds.md`, "Stock library helpers".

## 12. Formatted text (layout tags)

Briefing fields, `setGameInfo` text and chat text accept layout tags [S]; a `messageBox` showed `<F2>` as text (section 1):

- `<f0>`…`<f6>` font (Dynamix's list in `esf.strings.cs`: 0 normal green, 1 pale yellow, 2 bright yellow, 3 bright
  green, 4 gray, 5 red, 6 italic [S]); `<jl>` `<jc>` `<jr>` justify; `<L#>` / `<R#>` margins; `<n>` new line;
  `<b#,#:file.bmp>` bitmap; `<tIDSOME_TAG>` inserts a tag's text; `<Y#>` moves up # pixels; `<S#>` line spacing, the
  digit double the spacing (`<S2>` single, `<S3>` one and a half, `<S4>` double: Dynamix's note in the 1.004
  `sim.strings.cs` [S, not seen in a run]).
- **`<V name>` and `<V$name>` (variable text) show the value of that `$global` on the client that draws the text,**
  in the Game Info panel and in chat: a server's `setGameInfo()` and `say()` lines showed the client's own value,
  never the server's, and `[]` on a client that had not set it; a `say()` sent from `player::onAdd` reached the
  joining player's wait-room chat [R, 1.000 server, 1.003r client].
- **Upper and lower case both work:** `<f2>`, `<f0>`, `<jl>`, `<jr>`, `<jc>` changed font and alignment in the Game
  Info panel and in chat, as the upper case does [R, 1.003r and 1.004]. Dynamix's note calls the commands "CASE
  SENSITIVE" and writes `<F#>`, `<Jl>`, `<Jr>`, `<Jc>`, yet the stock scripts write both cases [S]. The parser reads
  the code letters in any case [E, retail 1.000]; it also treats `<S0>` as `<S1>`, takes fonts 0-9 in `<F#>` (a
  number with no font loaded gives font 0) and at most 8 bitmaps per text [E, retail 1.000].
- `<<` is a literal `<`; an unclosed `<` drops the rest of the text.
- **Filter `<` from chat and names on servers.** Chat is shown through the same parser on every client, so
  player-typed tags take effect: a `<L#>`/`<R#>` margin wider than the line stops the client (the word wrap then
  writes backwards through memory [E]; a server's `say()` with `<L999>` or `<R999>` hung a retail 1.000 client [R, 1.000]:
  `patterns.md` 8), and a too-wide `<B…>` bitmap hangs it [E; a missing bitmap file printed the text]. The test for a
  `<`: `patterns.md` 7, "Does a text hold another?".

## 13. What the `playerManager::` commands give

**The server, 2048, acts as a player: AI (server) vehicles belong to it**; the console's `KILL` line shows such a
vehicle's side as 2048 [R, 1.003r]. An AI vehicle's pilot is only a name on the vehicle: `getHUDName(%veh)` returns
that pilot name. Seen in runs on 1.004 and retail 1.000, one client joined [R], unless a line says otherwise:

- **`vehicleIdToPlayerNum(%veh)` tells a human from an AI:** it gives the player ID for a player's vehicle, and for a
  player's wreck too; it gives 0, which reads as false, for everything else (an AI Herc, a Herc given no `setPilotId()`, a
  turret, a shape, a marker, a group, 2049 itself, 2048, 0, -1, text), printing `vehicle id N not found` for a
  non-vehicle. So `if (%player)` tells a human from an AI (OVStdLib uses the same test [C]).
- **`playerNumToVehicleId(%player)` is empty while the player has no vehicle:** in the wait room before a drop-in,
  and for anything but a player ID; test it with `if (%veh)` or `isObject()`. **After the player's vehicle is
  destroyed it goes on giving that wreck's id** (10 s on, with the player back at the vehicle choice), so test it
  with `isObject()` and `isGroupDestroyed()` (a wreck counts as destroyed) before using it. Deleting that wreck
  while the player is at the vehicle choice is safe.
- **A player who goes back from play to the wait room** (Esc, then YES) still counts in the player count, and that
  vehicle still exists (`isObject` `True` half a minute later); after the wait room's EXIT GAME both are gone [R,
  1.000 server, 1.003r client]. If he enters the vehicle bay from the wait room instead, that vehicle is destroyed and
  `vehicle::onDestroyed()` runs for it (`handlers.md`, "Who `%destroyer` is"). Not run: what `playerNumToVehicleId()`
  gives in the wait room. A community arena (Gladiator, Mars Systems) warns its players in its boxes: "DO NOT PRESS
  ESCAPE & EXIT TO WAIT ROOM" [C].
- **`getPlayerNum(i)` counts from 0:** stock walks the players with `for(%i = 0; %i < %count; %i = %i + 1)` over
  `%count = playerManager::getPlayerCount()` (`multiplayerStdLib.cs`, `Starsiege_Football.cs`) [S]; past the last
  player it gives 0, and a text index reads as 0. `getPlayer(i)` gives the player's name, and `true` past the last.
- **`getPlayerCount()` counts joined players only,** never AI. `resetPlayerManager()` called mid-mission changed
  nothing these commands read.
