# Commands by purpose

**Home of:** what a command takes, returns and did in the runs. **Not here:** where a command belongs in a script
(`script-kinds.md`), which machine runs it (`client-server.md`), what an AI does under an order (`starsiege-ai-pilots`).

Signatures use the engine's own usage text where it has one; `[x]` is optional. Evidence tags as in SKILL.md (no tag:
settled knowledge of the game): **[S]** = seen in stock scripts, **[C]** = community scripts and tutorials only, **[R]**
= seen in a game run (with the exe version: 1.004, 1.003r, retail 1.000), **[E]** = read from the executable (the
weakest). **In every table below, a row with no tag of its own rests on the engine's usage text and its handlers [E].**
For a name that is not on this page, search `command-index.md`; it lists every registered command. A long row's rules
are in a subsection under its table (`postAction`, `messageBox`, `healObject`, `export` and others); what commands
return for an id that names nothing is under section 2's table. The calls that end the game are listed in section 9.

**Leave no argument out of one of the game's own commands unless its form allows it.** In stock 1.004 the missing one is
an old pointer from memory: usually nothing crashes, but the value is chance [R, 1.004, under Wine]. A script function
is different: there a missing argument is the empty text.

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
| `say(to, channel, text [, wav…])` | **`to` chooses who hears:** `0` or `"Everybody"` = all; a player ID = that player only (`say(%player, 0, "Welcome");`); an unstarred team tag (`IDSTR_TEAM_RED`, no quotes) = that team's players only: `say(IDSTR_TEAM_YELLOW, 1234, %txt, "ene_struct_dest.wav");` (`WAR_Martian_Standoff.cs`) [S]. From a player's own client (quick chat) also `"Team"`, `"Target"`, `"TargetTeam"` (the header of stock `quickchat.cs`) [S]; a client reaches one player with that player's ID, itself with its own (SQCGen 4.0's `qcx::say()`, `qcx::sayself()`) [C]. Not run: other words (SQCGen 3.1's `"MyTeam"`, `"MyTarget"`). **`channel` is a number** that names the line for `killChannel` (the row below). For a plain announcement, to all, to a team or to one player, pass 0, as stock `DMstdLib.cs`'s death message does (`say( 0, 0, %message);`); stock multiplayer scripts pass 0 or 1234 (`WAR_Martian_Standoff.cs`'s team messages) [S]. Extra `.wav` names: one is picked at random. Text may be a starred tag (`*IDMULT_…`); a `\n` starts a new line. **A sound alone:** give the sound file's name as the text, `say( 0, 1, "scene1.wav" );` (stock `cin_HA.cs`, and 25 more campaign scripts) [S]; a text that ends in `.wav` is not shown [E, retail 1.000]. An empty text before the wav, `say(0, 1, "", "x.wav");`, does the same [C]. A voice line of a stock campaign mission needs its volume open: "A campaign mission's voice lines", in section 3. A `say()` line "will scroll off the screen" (Dolf Kooz) [C]: text that must be read goes in a `messageBox`. Two lines on one channel can wait for each other: "Lines on one channel" below the table. **In deathmatch the team-chat key still goes by the vehicle's colour:** players whom a script gave another colour than Red with `setTeam()` can chat among themselves with it (Rock, `ExampleTDMAdmin.cs`) [C; not run]. |
| `say3D(to, channel, "message", wav, profileid, [{x,y,z} \| {simObject}])` | positional chat sound |
| `messageBox(player, text)` | `0` = everyone. The box stays until the player closes it. **Keep a box to 254 characters or fewer**; the rules: `messageBox` below the table |
| `localMessageBox(text)` | on the machine that runs it; the same box as `messageBox`: 254 characters or fewer [R, 1.003r client] |
| `setHudTimer(seconds, direction, header, timerSet [, player])` | direction: text starting `-` or `d` counts down, anything else up (`-1`, `1`, `down`, `up`). `timerSet` is a string of the digits `1`, `2`, `3` naming the HUD timers to set (`12` sets two). Without `player` it goes to every player. Clear with `setHudTimer(0, 0, "", 1, %player)` [S]. At every map load the player's own game takes all three off by itself (its console shows `setHudTimer(-1,1,"",1)`, then 2 and 3) [R, retail 1.000 client; E, 1.004], so a map need not clear a clock for the next one. The time left for a late joiner: `servers-and-lifecycle.md`, section 4, "The time limit" |
| `setHudLabel(index, text, posX, posY, visible)` | a free text label on the HUD; index 0 or 1, position as 0–1 screen fractions; clear with `setHudLabel(0, "", 0, 0, false)` [C]. Who calls it: below the table |
| `playSound(player, sound, profile [, object \| x, y, z])` | `0` = all; profiles `IDPRF_2D`, `IDPRF_NEAR`, `IDPRF_MEDIUM`, `IDPRF_FAR`; the looping ones, for a sound that goes on: "Sound profiles" below the table. At most 17 sounds play at once (the limit is 16, tested one late); `sfxSetMaxBuffers` raises it, to 32 at most; the rest are suspended by priority, and a sound that does not loop stops [E, 1.004, not run] |
| `fadeEvent(player, in\|out, seconds, r, g, b)` | **`out` fades the player's view to the colour over `seconds`; `in` fades from the colour back to the view** [S, every stock call]. The seconds are the third argument (the usage text `fadeEvent id In/Out duration redF greenF blueF` [E], every stock call); the dunSiege site's tutorial, which writes the time last, is wrong [S, C]. `player`: `0` = every player (`CTFstdLib.cs` `winEvent()`), else a player ID; a player ID got from `vehicleIdToPlayerNum()` is 0 for an AI, which would fade every screen, so stock tests `if(%playerNum != 0)` first (`randomTransport()`) [S]. The colour is red, green, blue, each 0–1 (`Starsiege_Football.cs`: "Fade to Blue" over `0,0,1`) [S]. Stock pairs `out` then `in` of one colour, the `in` scheduled once the `out` is done: `fadeEvent(%playerNum, out, 1.0, 1.0, 1.0, 1.0);` then `schedule(strcat("fadeEvent(", %playerNum, ",in, 1.0, 1.0, 1.0, 1.0);"), 1.2);`, and schedules the `setPosition()` between them, at 1.0, while the screen is all one colour (`randomTransport()`, `multiplayerStdLib.cs`); stock seconds run from `0.0` to `5` [S]. The cinematics fade to black before a camera change (`script-kinds.md`, campaign). **Colours above 1** are in scripts too, for a blinding flash: the stun grenade of Gen. Raven's Command & Destroy maps runs `fadeEvent(%player2,in,20,3,3,3);` on the player it hits [C], stock `HE2.cs` passes 250. Not run: whether they look different from 1; `HE2.cs`'s empty seconds (`fadeEvent(0, out, 2, 250,250,250 );`, `schedule("fadeEvent(0, in, , 0,0,0 );",4);`) |
| `setGameInfo(text)` | rules text shown in the game-info screen |
| `flushChannel(channel)` | stops the sound that plays on a channel (0–65535) at once [C; E, 1.004] and drops the lines that wait [E, 1.004]; the channel can be used again. Stock `stopAmbientSoundSource()` uses it (`missionStdLib.cs`) [S] |
| `killChannel(channel)` | the same, **and closes the channel for good:** a player who has had a line on it gets no more on it, text included, until he leaves the server [E, 1.004; not run]. For a speaker who has died: Dynamix's `actorTalks(%id, %tag, %wav)` is `say(0, %id, *(%tag), %wav);`, and `killChannel(%id)` runs at that actor's death [S]. More: "Lines on one channel" below the table |
| `setChannel(channel, sounds, waiting)` | how many sounds of the channel play at once (1-4) and how many lines may wait (1-8) [E, 1.004]; in no script of the corpus. When it works: "Lines on one channel" below the table |
| `echo(a, …)`, `dbecho(level, a, …)` | console output; keep a line under about 500 characters (`patterns.md` 8) |

### Sound profiles

**The profile says how far a sound carries and whether it goes on.** Stock `sound.cs` gives each one two distances in
metres, a near and a far one [S]:

| Profile | Distances | Plays |
|---|---|---|
| `IDPRF_2D` | everywhere | once |
| `IDPRF_NEAR`, `IDPRF_MEDIUM`, `IDPRF_FAR` | 10 and 100, 10 and 500, 10 and 1000 | once |
| `IDPRF_2D_LOOPING` | everywhere | over and over |
| `IDPRF_FIRE` | 20 and 150 | over and over |
| `IDPRF_TANK` | 5 and 200 | over and over |
| `IDPRF_FLYER_LOOPING` | 5 and 1000 | over and over |
| `IDPRF_ALARM` | 5 and 3500 | over and over |

- **A sound that belongs to a place** is started in `onMissionStart()` on an object that stands there, and loops by itself:
  `playSound(0, "sfx_industrial.wav", IDPRF_FIRE, $soundLow);` (Gen. Raven's `DM_Cybrid_Core.cs`) [C; not run].
- **One that must stop again** is started with stock's `alarmSoundsOn(%obj, "alarm2.wav");` and ended with
  `alarmSoundsOff(%obj);` (`missionStdLib.cs`) [S]. `playSound()` takes no channel, so `flushChannel()` cannot name its
  sound.

### `messageBox`

- **Keep a box to 254 characters or fewer, counting each `\n` as one and a tag by its letters.** A box of 254 or fewer
  was drawn whole in every run. At 255 or more every long box of a run is drawn the same wrong way: as its first 255
  characters, or as only a short centred beginning (4 to 21 characters); chance decides which, by what the server's
  memory held before [E, 1.004], so one good run proves nothing [R, 1.000 server, 1.003r client]. The community saw the
  cut too ("it can only hold so much text", Dolf Kooz; "Messagebox is cutting it off", G0liath) [C].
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

### Lines on one channel

**On one channel, a line with a sound makes the next line wait until the sound is over. Lines on different channels do
not wait for each other** [E, 1.004; not run]. So a talk can go on one channel, each line with its wav, with no timing
by `schedule()` (a proposal; stock times its talks by `schedule()`, `HE3.cs`):

```
say(0, 5, "First line.", "first.wav");
setChannel(5, 1, 8);                         // only for a talk of more than four lines
say(0, 5, "Second line.", "second.wav");     // text and voice come when first.wav is over
```

- **A line with no sound waits like the others, but holds nothing up.** A wav a player does not have counts as no sound,
  so on his computer the talk runs through at once.
- The next line comes up to 2 s after the sound has ended.
- **At most three lines wait** behind the one that plays (the checker warns at a fifth). A further one pushes out the
  oldest waiting line, which nobody sees. `setChannel(5, 1, 8);` lets eight wait. It works only for players who have
  already had a line on that channel, so it stands after the first `say()`.
- With three waiting, a new line equal to the last waiting one is dropped.
- **Text that must show at once goes on another channel.** dun_Starscaper gave the messages of `OVStdLib.cs` 3.51 the
  channels 10 to 12 and the ambient sounds 100 to 200 "to prevent interference" [C]; stock `HE3.cs` gives each speaker
  his own, his vehicle's ID, and the cinematics' narration is on 2 [S].
- **To interrupt, use `flushChannel()`; `killChannel()` ends a speaker for good.** Stock counts on that: `hd2.cs`'s
  `NTDFSpeaks()` closes channel 200 once the speaker is dead and leaves the `say()` after it as it is [S]. A channel
  that has had no line yet is not closed. Dungat noted that `killChannel()` "does not seem to work" for one speaker of
  his `MTC_Into_Thick_Air.cs` but "works perfectly" for another [C]; this may be why.
- **When a vehicle is destroyed, the game closes the channel numbered as its ID,** as `killChannel()` does. A speaker's
  last words go on another number: `HD1.cs` closes channel 4 and plays the cry on 44 [S].

Without a tag of its own, a line of this list is [E, 1.004; not run].

### `setHudLabel`

Called only by scripts on the player's own machine; Starsiege Nova's server helper reaches it by `remoteEval()` to a
client that has Nova [C]. Not run: the call on a server. For players with only the game, a server script shows a figure
with `say()` or in a scoreboard column.

## 2. Objects and the world

| Command | Notes |
|---|---|
| `getObjectId(path)` / `getObjectName(id)` / `isObject(idOrPath)` | Each takes an id, the id as text, or a path with `\\` or `/`. A missing path gives `getObjectId` empty (`""`) and `isObject` `False` [R, 1.003r]. A bare object name is no reference once the object is in MissionGroup (`getObjectId("h1")` gives nothing); a vehicle just made by `newObject("Name", ...)`, still at the root, is reached by it [R, all three exes]. `getObjectId(0)` is 2048, `isObject(0)` `True` [R, 1.003r and 1.000]. **An id is handed out again once its object is deleted:** the next object made can take it at once, so `isObject()` of an old id says nothing about the old object [R, 1.000 server]. So empty a `$global` that holds a vehicle ID when that vehicle dies (`fixing-scripts.md`, section 2, "Players, vehicles and AI"). **An id kept across a mission change may name another object:** the next mission's first new Herc took a wreck's old id [R, 1.004, 1.003r and 1.000]; keep no id from one mission to the next (`examples/ss_cleanup_lib.cs`). A wreck keeps its id until it is deleted, and while it exists no new vehicle takes that id [R, 1.004, 1.003r and 1.000]. So check in the same tick as the delete, or keep a number of your own (a mission count). |
| `getNextObject(group, previous)` / `getGroup(obj)` | Walk a group from `0`, passing the last object back, until it returns 0; the group is an id or a path string (`getNextObject("MissionGroup\\City", 0)`, Tem's `DM_City_moving_code.cs`; Rock's `RocksHorsemen.cs`) [C]. **Stop a walk after a count as well:** one walk handed back two objects in turn without end and hung the server [R, a 1.004-based server; the cause not read]; the count is a precaution, not a measured limit. A list of the vehicles kept in array slots as they are made cannot hang (`patterns.md` 9). `getGroup(obj)` gives the parent group's id, which compares with `getObjectId()`'s: `if (getGroup(%this) == $delta)`, `$delta` from `getObjectId("MissionGroup\\vehicles\\CYBRID\\Delta")` through a wrapper (`HE1.cs`) [S]. Inside an `onDestroyed()` handler the destroyed object's `getGroup()` still gives its group (`HE1.cs`, `HC2.cs`; `ce4.cs`'s `destroyGroup(getGroup(%this));`) [S] |
| `addToSet(set, obj…)` / `isMember(set, obj)` | put script-made objects into `MissionGroup` or your own `SimGroup`; `if ( isMember( $cybridA, %this ) == true )` asks whether a vehicle is in a group, `$cybridA` holding the group's id from `getObjectId()` (Dolf Kooz's `DefendSaThauri.cs`) [C] |
| `getPosition(obj [, x\|y\|z\|r\|d])` | none = `"x y z"`; `r`/`rot` = heading in radians, `d` = heading in degrees. Only the first letter of the axis counts (`xyz` is x, `q` gives 0) [R, 1.003r and 1.000]. To copy a heading into `setPosition`, pass `d`: `rot` passed back turned 90 into 1.57 degrees [R, 1.003r and 1.000] |
| `setPosition(obj, x, y, z [, zrot [, xrot]])` | **The heading (`zrot`) is in degrees:** set 90, `getPosition(obj, rot)` reads 1.570796 [C; R, 1.003r and 1.000]. Heading 0 faces north, and north is +y (Mercs' `MI_Mars_3_SandD.cs` calls `%dy >= 0.866` "north"; `BoostStdLib.cs` moves a vehicle at heading 0 along +y) [C]. **The heading grows to the left:** 90 faces west (-x), -90 east (+x). With the heading `%h` in degrees (`getPosition(%obj, d)`), the point `%m` metres ahead is x + `cos(%h + 90) * %m`, y + `sin(%h + 90) * %m`, as `forward()` in Com. Sentinal's `BoostStdLib.cs` and Gen. Raven's `RC_Rampage.cs` write it (`sin()` and `cos()` are library functions, not commands: `patterns.md`, section 7, which also has stock's way without them, `calcAndDrop()`) [C; S for the directions]. **The sixth value (`xrot`) tilts the object, in degrees:** 180 turns it upside down, 90 or -90 stands a flat one on its edge. `DM_SS_Castle.cs` places its doors with 90, `OCC_Delta_Construct.cs` swings its bridges in steps to 90 or -90, and `Harvest_StdLib.cs` points a bomb with -90 [C; not run]; a flat shape laid along a slope: "`playAnimSequence` and moving shapes" below the table. **A player's vehicle (joined or hosting) keeps its heading:** `setPosition` moves it and leaves the heading as it was (a hosting client's vehicle given 0 kept -1.615235), while a script-made Herc turns; a player's vehicle takes its heading from its drop point in the `.mis` [R, retail 1.000 server, 1.003r and 1.000 clients]. The direction a player's vehicle faces comes from his own machine, and the server takes it as it is [E, 1.004]: an `order()` turns it while the order lasts (SKILL.md 8), and a client's own script turns it with `postAction` `IDACTION_YAW` (`postAction`, below section 4). z: the `getTerrainHeight` row. **A group or set as `obj`** (stock: `setPosition( playerSquad, 220,3640,80 );`, `ca0.cs`; `$goad`, two Hercs, `HC2.cs`) [S] puts every member on the one point [E, 1.004; not run]: "`setPosition` on a group", below the table. **The new place reads back a tick later:** a vehicle just made by `newObject` reads `0,0,0` (and heading 0) until a tick after `setPosition` or `warp` placed it, and its place at once after `redrop` [R, 1.003r]; a `.mis` StaticShape moved by `setPosition` reads its old place in that tick and the new one 2 s later [R, retail 1.000]. **The map's middle** is `$server::HudMapViewOffsetX`, `$server::HudMapViewOffsetY`: `loadMission()` sets both to 0 before the map script runs, the map script may set them (`DM_Heavens_Peak.cs`: -1500, 2500), then they go to `setHudMapViewOffset()` [S]; `examples/map_middle.cs` gives functions for it (`ss_mapMiddleX()`, `ss_mapMiddleY()`, `ss_mapMiddleZ()`). The HUD map shows 8192 m by 8192 m around it; the ground goes on outside it, and is not a copy of it (the `getTerrainHeight` row). No command reads a map's size. **On a building:** a joined player's Herc set 5 m above the roof of an interior (City 8207, 92 m tall) stood on the roof, read back there 3 s and 10 s later (z 192.12); set the same way above a destructible building, a StaticShape (City 8244, 50 m tall; 8235, 18 m), it ended inside the shape (z 105.47 on 8244, 5.5 m above the ground) and could not walk on it, and 8235, already destroyed and drawn as its wreck shape, was not walkable either [R, a 1.004-based improved build, not stock; dedicated server, City]. So a script can put a vehicle on an interior's roof, not on a destructible building (a StaticShape) such as City's 8244 and 8235 (two shapes tried). 8207 and 8244 read their base as their place (`getPosition` z = the ground, 100.0); not known for other shapes. **Moving a thing in steps, and an object a player carries:** `moving-things.md` |
| `getDistance(a, b)` / `getGroupDistance(a, b)` | metres between two objects, each an object id or a full path: `getDistance(%obj1, %obj2)` (`missionstdlib.cs` `checkDistance()`), `getDistance(getObjectId("MissionGroup/Center"), $playerId)` (`CA2.cs`) [S]. **For a player pass the vehicle ID:** stock `$playerId` is `playerManager::playerNumToVehicleId($playerNum)` (`CA1.cs`); the community keeps the vehicle ID on the player (`getDistance(%player.car, $navRed)`, `RC_Rampage.cs`) [S, C]. Not run: a player ID. To a deleted vehicle's id it reads 0 or a wrong distance (57-821 m): test `isObject()` first [R, 1.000 server] |
| `getTerrainHeight(x, y)` | the ground's height at x, y; where there is no terrain it is negative (its usage text) [S]; far outside it reads -999 [R, 1.003r and 1.000]. **Where the ground ends:** a terrain of the stock size runs from -12288 to 12288 on both axes. The main area is -4096 to 4096; round it lies one other area of the same size, repeated eight times. Exactly 12288 already counts as empty: ask at 12287.99 [C, Super Powio's Terrain Exporter; not run]. **Every z a script passes** (`setPosition`, `dropPod`, `setDropPodParams`, an `order(..., Guard, x, y, z)` point, a new object's place) is `getTerrainHeight(%x, %y)` plus a height above it, unless it is read from an existing object with `getPosition(%obj, z)`: `setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );` (`CA4.cs`), `%z = getTerrainHeight(%x, %y) + 60;` (`multiplayerStdLib.cs`) [S]; the community the same (`%z = getTerrainHeight(%x,%y)+20;`) [C]. **It is the ground, not a building or a vehicle on it:** Dolf Kooz's `checkPosition(%this)` (`ovcStdlib.cs`), scheduled 5 s after a convoy vehicle is placed, moves a vehicle that stands more than 10 m above the ground ("on top of a building or another vehicle") by up to 150 m in x and y and checks again 4 s later, and lifts one found below the ground to 3 m above it; one placed inside a building stands at ground height and is not caught [C] |
| `setTerrainContainer("Terrain", "0 0 -4", drag, height)` | the map's gravity, for players who join afterwards only [E, 1.004; not run]; a map of your own is better given its gravity in the mission editor: below the table |
| `setTerrainVisibility(8, visible, haze, hazeLow, hazeHigh)` | the map's view and haze in metres, then two heights for the haze (1000 and 2000 in most stock maps) [S]; what the heights do is not known. 8 is the terrain's fixed id: stock `newMission.cs` removes it with `deleteObject(8);` [S], Starsiege Nova passes 8 [C]. Called by a server's script it reaches every player, in play too [E, 1.004; not run]. What the numbers do: `script-kinds.md` 9, "How far a player sees" |
| `lightTerrain("Terrain")`, `saveTerrain("Terrain", "NAME.ted.vol")` | work out the light on the ground anew; write the terrain to its file: below the table |
| `setTerrainDetail(8, perspective, screenSize)` | how finely the ground is drawn; stock `newMission.cs` gives a new map 120 and 140 [S]. The second number: the same section. It reaches every player [E, 1.004; not run] |
| `healObject(id, amount)` / `damageObject(id, amount)` / `reloadObject(id, amount)` | `healObject` restores armor and parts, `reloadObject` ammunition; negative amounts reverse them; `healObject(veh, -50000)` kills. The rules: `healObject` below the table. Weapons taken away for a while and given back: `patterns.md` 19 |
| `damageArea(obj, x, y, z, radius, damage)` | a blast: damages the vehicles and structures within `radius` metres of `obj` [S, C], much in the middle and little at the edge [E, 1.004]; `x, y, z` move the middle away from `obj` [C]. How much, buildings on a server, who gets the kill: `damageArea` below the table |
| `damage()` / `damageDetail()` | print, they damage nothing: one console line per part of the vehicle this game's own player controls (name, percent, current/full, armor; `damageDetail()`: what each part contains), so nothing on a dedicated server, which has no such vehicle [E, read in retail 1.000, not run in the game]. No command damages one component: `damageObject()` takes a whole object, `damageArea()` a place [E] |
| `setShapeVisibility(obj, bool)` / `deleteObject(obj…)` / `renameObject(obj, name)` | |
| `forceScope(obj, seconds)` | keeps an object on every player's machine although it is far away; called on the server. **Always give the seconds:** left out, it lasts 2 s [E, 1.004; not run]. Stock campaign missions: `forceScope( "MissionGroup/fliers/f1", 9999 );` (`CB4.cs`), in `HA2.cs` under "keep these objects in scope for camera stuff" [S]; not run in multiplayer. For one or two objects: each takes room from the rest. What a player's machine is told without it: `client-server.md` 1 |
| `playAnimSequence(shape, seq [, forward])`, `stopAnimSequence(shape, seq)`, `setAnimSequence(shape, seq, pos)` | animated static shapes. **Give `seq` only a number the shape has:** below the table |
| `activateObject(obj, number)`, `deactivateObject(obj, number)` | **not a switch for a trigger, a turret, a vehicle or a `.dts` building:** nothing happens [E, 1.004; not run]. What works instead, and what the two do act on: below the table |
| `setStaticShapeShortName(shape, text)` / `setStaticShapeLongName(shape, text)` | the name a player reads for a building or a turret: your own text, or the name of a tag in quotes. `shape` is an id, not a path. The rules: "Names of a building or a turret", below the table |
| `objectsWithinRadius(obj, x, y, radius)` | usage text: `(object-id) x y radius`; no stock example |
| `localNavIgnoreObject(obj)`, `localNavIgnoreEverything(veh, bool)` | what an AI does not steer round: the first takes one object out for every AI (stock `HE3.cs` gives it for a hut [S]), the second makes one vehicle ignore every obstacle. **Single player only:** a multiplayer game answers `single player only` [C, `SS function.doc`]. `newNavigation()` makes a path finder that no AI asks: it changes nothing [E, 1.004] |
| `storeObject(obj, file)` / `loadObject(name, file)` | save an object (or tree) to a file and load it back; `loadObject` returns the id. Not every property survives [C]. **Load only vehicle files you know:** the game trusts the numbers in the file, and a damaged one can end it [E, 1.004; not run]. A group is stored with its members: below the table. A `.veh`/`.fvh` gives a vehicle at 0,0,0 with the file's loadout and skin (bare name found in `Vehicles\`; `vehicle::onAdd` runs inside the call); then `addToSet` it into MissionGroup and set team, pilot and place [R, 1.003r and 1.000]; ordered, it moved and fired after a drop-in [R, 1.003r]. A skin field such as `skins\olyp_cow.bmp` drew on a joined client that has that bitmap [R, 1.000 server, 1.003r client]; giving one by hand: `starsiege-data-scripts`, "A skin given by hand". With `newObject`, `cloneVehicle` and `dropPod` these are the commands that put a vehicle into the game; `newHerc`, `newTank` and the other data `new...` commands define types and spawn nothing. Not known: what file the mission editor's `ME::PasteFile` (1.003 and later) reads, and whether `loadObject()` reads it. A random enemy from saved files: `patterns.md` 4 |
| `getPathOf("file.ext")` | the folder a file is in, or empty text when the game does not find it. Test before `newObject()` when the shape's name comes from outside: `if (getPathOf(%name @ ".dts") != "")` it is a StaticShape, `else if (getPathOf(%name @ ".dis") != "")` a StaticInterior (^TFW^ Wilzuun). Super Powio's `remoteInteract.cs` asks the same way whether a player has a file [C; not run]. Not known: what comes back for a file inside a volume |

### `playAnimSequence` and moving shapes

- **Give it only a sequence number the shape has.** With one it lacks (15, -1 and 99999999 on a Herc) the server ended
  [R, 1.004, under Wine]. Stock mostly uses 0, and `HB4.CS` plays number 2 on its thumpers [S]. Write a
  number, not a word: `HD1.cs` has `true` there [S], and which number the game makes of that is not known.
- **For smooth movement use the animation inside the model.** Each player's machine works it out for itself. A shape
  moved by repeated `setPosition()` moves in steps, with nothing drawn in between [E, 1.004; not run]. Stock moves its
  cinematic ships with `playAnimSequence()` [S].
- **For who builds the model:** the animation is drawn only while the box of the model's part `bounds` is in the
  picture, so `bounds` has to cover the whole movement [E, 1.004; not run].
- **A big thing that drives by itself: let an AI be its motor** [C; not run]. An AI tank follows a path, and a function
  that schedules itself sets the shapes to the tank's place plus a fixed offset. Slade's `Arctic_Survey` moves a ship so
  every 0.2 s, with its tank far from the play; Gen. Stormtrooper's `Mino_Land.cs` drives a gun platform on the tank's own
  place. The heading comes from `getPosition(%tank, d)`, the degrees `setPosition()` wants. Schedule at 0.1 s or more,
  and only while the tank lives (a proposal; `Mino_Land.cs` has 0.01).
- **How scripts build doors, lifts, rides and shots that follow:** `moving-things.md`.
- **To lay a flat shape along a north-south slope,** give as `setPosition()`'s sixth value the ground's height a little
  north of it less the height as far south of it; over 50 to 60 m, 1 m of difference is about 1 degree:
  `setPosition(%pad, %x, %y, %z, 0, getTerrainHeight(%x, %y + 25) - getTerrainHeight(%x, %y - 25));`. For a shape at
  heading 180 turn the sign round (`configTester.cs`, `TDM_City_on_Edge.cs`, authors not named) [C; not run].

### `lightTerrain` and `saveTerrain`

`lightTerrain("Terrain");` works out the light on the ground anew, and `saveTerrain("Terrain", "NAME.ted.vol");` writes
the terrain (stock `stdlib.cs`, in this order) [S]. The game does not do the first by itself when it loads a map.

- **Save a terrain that was loaded from a file under that file's own name.** Under a new name 1.004 ended at the call
  [R, 1.004, a dedicated server under Wine]. A terrain a script has just made is saved under a new name in stock
  (`newMission.cs`) [S].
- **Work on a copy that you renamed before the load.** With a changed stock `.ted.vol` a client can no longer join
  (`script-kinds.md` 9).
- `lightTerrain()` prints `False` although it has worked [R, the same]. Not run: what players see of the new light.

### `setPosition` on a group

**Every member goes to the one point you give; the spacing between them is lost** [E, 1.004; not run]. Members of
groups inside the group go there too, all with the same heading (the checker warns with `--strict`). To keep a squad
apart, place each vehicle by itself:

```
// puts the vehicles of a group in a row, 40 m apart from west to east (20 at most)
function my_placeRow(%group, %x, %y)
{
   %n = 0;
   %v = getNextObject(%group, 0);
   while (%v != 0 && %n < 20)
   {
      %px = %x + %n * 40;
      setPosition(%v, %px, %y, getTerrainHeight(%px, %y) + 5);
      %n++;
      %v = getNextObject(%group, %v);
   }
}
```

- Stock `HD1.cs` moves its `zebraGroup`, three Hercs, as a group, then gives `z1` and `z2` places of their own [S].
- **A vehicle put where another vehicle stands is lifted** 10 m at a time until there is room, a wreck counted as a
  vehicle [E, 1.004; not run]: a squad moved as a group ends as a column, one above the other. A building in the way
  is not looked for (the roof case in the `setPosition` row).
- The vehicle's speed becomes 0, and with no heading given it faces heading 0 [E, 1.004; not run]; a player's vehicle
  keeps its heading (the `setPosition` row) [R].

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
- **No script of the corpus reads how damaged a vehicle is, except a lost weapon, by `getWeaponCount()`**
  (`starsiege-ai-pilots`, section 4, the repair pad): `dumpDamage(%v)` only prints it to the console
  (`fixing-scripts.md`, section 4), and Rock's heal is given without a test [S, C].
- **`damageObject` is not taken one for one:** on an Olympian (10000 armor) `damageObject(v, 100)` took 67 to 72
  [R, 1.003r and 1.000]. On a vehicle with an armor component it lowers the armor of every part and leaves their
  structure whole; on one whose armor and shield mounts are empty it lowers the structure of every part and weapon
  (about 8 each for 100) [R, 1.000 server, nobody joined; a weapon's hit on such a vehicle not run]. It also works
  on structures [C].
- **A new vehicle is full:** it is added with full ammunition and armor, so a `reloadObject` or `healObject` in
  `vehicle::onAdd` changes nothing; reload or heal after damage or firing.

### Names of a building or a turret

```
setStaticShapeShortName(%gen, "Blue Generator #1");      // your own text (Gen. Raven's CTF_Energy_Barrier.cs)
setStaticShapeLongName($SafeHouse, "IDSTR_HA5_SCN2");    // a tag's name in quotes: shows "Rebel Safehouse" (HA5.cs)
```

- **A text that is the name of a tag shows the tag's text,** to each player in his own language; any other text is
  shown as written (both forms stand in scripts [S, C]; what is shown [E, 1.004; not run]). A starred tag works too, in
  the server's language (`CA4.cs`: `setStaticShapeShortName($turret1, *IDACS_C_NOPOWERTURRET);`) [S].
- **Give the id, not a path:** with a path nothing happens and no message comes [E, 1.004; not run]. Stock takes the id
  first, `myGetObjectId("MissionGroup/...")`, a function of its own around `getObjectId()` [S].
- It works on a `StaticShape` (a building made of a `.dts` file) and on a turret, not on a `.dis` building
  [E, 1.004; not run].
- The long name is what a friendly player reads, and anyone who has scanned the object; the others read the short
  name [E, 1.004; not run].
- Keep to one form per object during a map: once a plain text was given, a tag given later does not show to the players
  who already have the object [E, 1.004; not run]. One plain text after another is what community scripts do
  (`rescue.cs`: `"Apartment House"`, then `"Dignitary Captive"`) [C].

### `damageArea`

**A blast that damages everything near a point.** Leave the three offsets at 0 to put it on the object itself:

```
damageArea(%mine, 0, 0, 0, 150, 2500);      // reaches 150 m; at most 2500 to each part of a vehicle
```

- **It falls off fast.** With a radius of 30 m, a part 1 m away takes all of the damage, one 15 m away 28 percent, one
  30 m away next to nothing: damage times (1 - (d - 1) / radius) squared, `d` being the distance to the nearest point of
  that part, at least 1. Each part inside the radius takes its own share, so a big vehicle is hit several times over.
  Shields absorb first [E, 1.004; not run].
- **What it hits:** vehicles, static shapes, turrets, projectiles that can be targeted, and `obj` itself. "Unlike the
  `blast()` command, it can damage structures as well as vehicles" (the M.I.B. tutorial) [C]. Interiors (buildings of
  the kind StaticInterior) take nothing, nor does a shape marked indestructible. A wall or hill between does not
  protect: nothing tests the line of sight [E, 1.004; not run].
- **On a 1.004 server a structure takes 1 percent of it,** unless the server's settings have
  `$server::TeamDamage = true;` (1.003 takes an unset value as true). Vehicles always take the full amount, a turret's
  weapons too, and in single player nothing is cut [E, 1.003 and 1.004; not run]. The other way is a very large number:
  Gen. Raven's Command & Destroy maps give 999999999 [C].
- **Keep the damage at 0 or above:** a negative one has "strange side-effects" (the M.I.B. tutorial) [C].
- **A push without damage: damage 0.** `damageArea(%vehicleId, 0, 0, 0, 10, 0);` shoves the vehicle upwards, once per
  call; a call every 0.1 s keeps it rising [C; not run]. Gen. Raven's `CTF_Particle_Accelerator.cs` launches a vehicle
  from a trigger with 100 to 250 calls, stops when its player dies, and turns 11 tanks away by name.
  {HM} Sabre's `DM_Burst_Arena.cs` gives four at each hit, set 1 m below the vehicle (z -1), and heals the victim:
  shots knock players out of the arena.
- **With an `obj` that names nothing, `x, y, z` are map coordinates.** An object that has no position prints
  `damageArea:  illegal object`, and nothing happens [E, 1.004; not run].
- **Nobody gets the kill:** `%destroyer` is -1 [C; E, 1.004] (`handlers.md`, "Who `%destroyer` is"). A blast calls no
  `vehicle::onAttacked()` [E, 1.004; not run]. What a building's handlers are told: `handlers.md`, "Structure
  callbacks".

### `storeObject` on a group

**A group is stored with its members** [R, retail 1.000]. PlagueDog's "macros" are such files: `storeObject(<group id>,
"Filename.mac");`, later `loadObject("Name", "Filename.mac");`, then `addToSet()` [C; loading a group back not run]. The
game loads a map's `.mis` the same way, `loadObject( "MissionGroup", $server::MissionFileName );` [S, `stdlib.cs`].

### `activateObject` and `deactivateObject`

**They do not switch a trigger, a turret, a vehicle or a `.dts` building on or off,** and no message says so [E, 1.004;
not run]. No script of the corpus calls them; `SS function.doc`, an annotated copy of Orogogus's function list, notes
"no effect in M-player" beside `deactivateObject` [C]. What does it:

- **A turret:** `order(%turret, ShutDown, true);`, and `false` to switch it on again (`hc3.cs`) [S].
- **A trigger:** a variable of your own, tested first in the handler:

  ```
  function gate::trigger::onEnter(%trigger, %vehicle)
  {
     if ($gateOff == true)
        return;
     say(0, 0, "Somebody is at the gate.");
  }
  ```

  Gen. Raven's `RC_Rampage.cs` keeps such a flag on the trigger itself, `%trigger.active` [C]. The trigger's own field
  does not do it: after `%trigger.isEnabled = false;` the next contact calls `onEnter` again [E, 1.004; not run].

What they do act on [E, 1.004; not run]: the light animations of a `.dis` building (`activateObject(%id, 0);` switches
the first one on, `deactivateObject(%id, 0);` off), a `SimLight` (the number is its brightness; `deactivateObject` does
nothing), a `SimSoundSource` (`activateObject` plays its sound for everyone), a moving interior or shape (forward,
back). A group passes the call to its members. Both return `True` even when the object does not exist.

### `setTerrainContainer`: gravity

**For a map of your own set the gravity in the mission editor,** in the terrain object's field `Gravity:`: it is saved
in the `.mis`. Nearly all stock maps have -9.8, most Mars missions too; `HB3.mis` has -3.79, the Venus missions `hc1.mis`
to `hc3.mis` -8.87 [S, read from the `.mis` files]. The command does it from a script:

```
function onMissionLoad()
{
   logStandardMissionStart();                          // what the library's own onMissionLoad() does
   setTerrainContainer("Terrain", "0 0 -4", 0, 5000);  // name, gravity, drag, height (0 and 5000: most stock maps)
}
```

- **Call it before anyone has joined.** A player who joins afterwards gets the values; one already in the game does
  not [E, 1.004; not run]. The server moves the vehicles, so they follow the new gravity for everyone; the shots and
  debris his own machine draws follow the old one. Not known: whether players kept over a mission change get the next
  map's values.
- **The gravity is one text of three numbers,** `"0 0 -4"`, the last negative for down. A single number leaves the rest
  undefined [E, 1.004].
- An object already on the map keeps its old gravity until it next enters the terrain, for instance out of a building
  [E, 1.004; not run]. The first argument is not used [E, 1.004].
- No map script of the corpus calls it.

### Commands given an id that names nothing

**Test `isObject()` first; never read a command's return value as success.** Given an id or path that names no
object, a command may print a line such as `isGroupDestroyed: object not found: <id>` and goes on; the line is only a
print [E, retail 1.000 and 1.004; not run]. What it then returns:

- **A true value:** `"true"` from `healObject()`, `getPosition()`, `setPosition()`, `orbitCamera()`, `warpObject()`,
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
| `newObject(name, Herc, vehicleId)` / `Tank` / `Flyer` | a vehicle with its default loadout, the `defaultWeapons` and `defaultMountables` of the data file that defines its id (a mod's own file included). **There is no `Drone` class: a drone is class `Tank` with a drone id** (`Drone` returns 0 with any case or quotes; `Tank` with drone ids 60, 65, 71, 94, 134 made them) [R, all three exes]. **A wrong vehicle id ends the server with no message** (a Herc with id `"abc"`, 0, -1, 999 or 25, a Tank's id; `Tank, 1`; `Flyer, 1`) [C; R, 1.003r and 1.000; `Herc, 9999` on 1.004, under Wine]. **An unknown class returns 0 and the server goes on** (`Drone` prints `newObject: persistent create failed`) [R, 1.004, 1.003r and 1.000]; extra arguments (`Herc, 1, 5, 6`) or a missing name return 0 too [R, 1.003r and 1.000]. An id the script first defined itself (`newHerc(id, "H"); exec(file);`) works [R, retail 1.000]: `starsiege-data-scripts`, "Load order" |
| `newObject(name, Turret, turretId)` | then `setTurretOwner(turret, vehicle)`, `setTeam`, `order(turret, Attack, target)`. `Turret, 999` ends the server [R, 1.003r and 1.000]. **Reach:** a turret starts with 200 m; the "Activation distance" set in the mission editor changes it, the 500 in `datTurret.cs` is never read [E, 1.004]. So a turret made by script should keep 200 m (concluded from that, not run) |
| `newObject(name, StaticShape, "file.dts")` / `StaticInterior, "file.dis"` | a `.dis` in a `StaticShape` or a `.dts` in a `StaticInterior` ends the server; a file that does not exist still returns an object [C; R, 1.003r and 1.000]; `setTeam` in play holds on a `StaticShape` and does nothing to a `StaticInterior`; on a map built by script in the mission editor it may stick to neither (section 4, "`setTeam` on a building"). A vehicle's own model works as a `StaticShape` too, for a parked Herc or a landed ship with no pilot: `"kn_APOC.DTS"`, `"cy_drop.DTS"` (Com. Sentinal's `Interactive_Mission_Editor.cs`) [C; not run] |
| `newObject(name, SimGroup)` / `SimSet` | containers; add them to `MissionGroup` with `addToSet` |
| `newObject(name, SimTrigger)`, `ESNavMarker`, `SimMarker` | |
| `newObject(name, SimVolumetric)` | a see-through box that is only drawn: vehicles pass through it, and the "Damage / Sec", drag, density and current of its editor page do nothing [E, 1.004; not run]. No stock map has one [S]; BuzzMod 3.1 puts it in the editor's object menu [C]. Give it one flat colour: with a texture list (`.dml`) it can end a player's game when it comes into view, under OpenGL and Glide [E, 1.004; not run]. For a zone that acts, use a small trigger with `trigger::onContact`, or `getDistance()` in a repeated check (`patterns.md` 2) |
| `newObject(name, SimLight, Directional, r, g, b, dirX, dirY, dirZ [, ambR, ambG, ambB])`, `newObject(name, SimLight, Point, range, r, g, b, x, y, z [, ambR, ambG, ambB])` | light from one direction, or from a point. Stock writes `newObject("light", "SimLight", "Directional", 1, 1, 1, 0, 0, -1);` before `lightTerrain()` [S]; PlagueDog's model viewer `dtsviewer.cs` uses the point form [C]. With a wrong number of values it prints its usage [E]. Not run: what joined players see of a light made in play |
| `newObject(name, ESDropPointGroup)` + `newObject(name, SimDropPoint)` | drop points made by script; spawning with no drop point puts a player under the terrain [C] |
| `newObject("rain", Snowfall, 1, 0, 0, 1)`, `newObject("stars", SimStarField)` | weather and sky: the mission editor makes Rain as `Snowfall, 1, 0, 0, 1`, Snow as `Snowfall, 1, 0, 0, 0`, Stars as `SimStarField` (`registerobjects.cs`) [S]. The editor's New Mission asks for class `StarField` instead (`newMission.cs`) [S], which the exe does not have [E, 1.004], so a new map gets no stars: add them from the object menu (Environment, Stars). Snow and rain in play, `snow()` and `snow(0)`: "Snow and rain", below the table |
| `newObject(name, SimVolume, "file.vol")` | mounts a volume so its files can be loaded (stock `quickchat.cs`: `newObject( TauntsVol, SimVolume, "Taunts.vol" );`) [S]. With `true` as a fourth value the players' games open it too [E, 1.004]; the mission editor's own menu writes it so (stock `editor.cs`) [S]. Each player needs the file. **For a model of your own open the volume in `onMissionLoad()` and make the model in `onMissionStart()`:** with both at one moment a player already in the game ran into the model and did not see it; a player without the file is sent back to the main menu, `Could not load Volume: ...` [R, a stock 1.004 server]. A map whose terrain volume (the planet's `.Sim.vol`) is missing has no terrain; the console prints `Failed to registerObject of type: SimVolume (terrainVol)` and the same for its `SimTerrain` [R, 1.003r] |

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

### A campaign mission's voice lines

**A voice line that belongs to one campaign mission is silent until its volume is open.** Such lines are in a volume of
the mission's name (`he3_bad07.wav` in `HE3.vol`); at start-up the game opens only the general ones (`sound.vol`,
`generic.vol` with the `GEN_` lines, `cybrid.vol`, `cinematic.vol`; `Taunts.vol` with the quick chat) [S]. Hetch's
`1on1.cs` opens it at the top of the map script [C]; add the fourth value `true` for joined players [E, 1.004]:

```
newObject(soundVol, SimVolume, "HE3.vol", true);     // Hetch's line has no true
say(0, 0, "he3_bad07.WAV");                          // later, in play
```

Not run: whether joined players hear it without the `true`.

### Snow and rain

```
snow(5, 0, 0);                                      // snow (Gen. Stormtrooper's DM_Frostbite.cs, in onMissionStart)
$rain = newObject("rain", Snowfall, 1, 0, 0, 1);    // rain: the last 1; a last 0 is snow (DM_Sky_City.cs)
snow(0);                                            // stops either one (DM_Sky_City.cs)
```

- **Called by a server's script, every player sees it** [C; E, 1.004], those who join later too [E, 1.004; not run]. In
  the console of a hosted game the host types `focusserver(); snow(5,0,0); focusclient();`; without the two focus
  commands, or typed by a player who is not the host, it snows for that player alone (Gen. Raven's `Console Stuff`) [C].
- **Stop it when the map ends:** the weather object is in no mission group, so the mission change does not delete it
  and it snows on in the next map [E, 1.004; not run]. Weather placed in the mission editor is part of the map and goes
  with it (`MissionGroup/world/Snowfall1` in stock `CTF_Winter_Wasteland.mis`) [S].

  ```
  function onMissionEnd()
  {
     logStandardMissionEnd();      // what the library's own onMissionEnd() does
     snow(0);
  }
  ```

- **`snow()` takes one number or three:** how strong (scripts pass 5 and 7 [C]), then the wind along x and along y. The
  y wind has no effect [E, 1.004; not run]. For a wind along y make the object:
  `newObject("snow", Snowfall, 1, 0, 5, 0);`, the numbers being strength, x wind, y wind, rain, four at most; give at
  least the first two, for with the strength alone it reads as 0 [E, 1.004; not run].
- **It snows inside buildings too.** The flakes fall around each player's own view (200 m, rain 110 m) and stop at no
  roof and no ground [E, 1.004; not run].
- **`snow()` never changes rain to snow:** after rain, `snow(5, 0, 0);` rains again. For snow then, make the object
  with a last 0 [E, 1.004; not run].
- Rain kept in a variable is also stopped with `deleteObject($rain);` (SLaSh's `Playin'_God.cs`; HitMan's
  `FireStormStdLib.cs`, with `snow(0)` after it) [C].
- «§kyßlade» wrote in `DM_Cybrid_City_on_the_Edge.cs`, "The snow functions will work but they freeze the game" [C];
  his sentence stands in the file without `//`, a syntax error, so nothing below it in that map loads. Gen. Stormtrooper's
  maps call `snow()` in play [C]. Not run: `snow()` with players joined.

## 4. Vehicles and teams

| Command | Notes |
|---|---|
| `getTeam(id)` / `setTeam(id, team)` | **`setTeam` takes one of the four team names:** `*IDSTR_TEAM_YELLOW`, `*IDSTR_TEAM_BLUE`, `*IDSTR_TEAM_RED`, `*IDSTR_TEAM_PURPLE`, or their text (`Red Team`), compared in any case; anything else (an unstarred tag, `"Yellow"`, `*IDSTR_TEAM_NEUTRAL`) makes the object neutral [R, 1.004, 1.003r and 1.000]. `setTeam` works on the server only, and not on a `.dis` building ("`setTeam` on a building", below the table). **`getTeam` gives that text** (`Red Team`) for a vehicle, or for a player ID (the player's vehicle's team) [R, 1.004]; a neutral object reads `False` [R, 1.004, 1.003r and 1.000]. **So ask for neutral with `if (getTeam(%v) == "False")`, never with `== *IDSTR_TEAM_NEUTRAL`,** which is not true for it: four C&D maps (`C&D Starsparkle.cs`) refuse pay for a neutral defender on that test and so pay after all [C, read]. `getTeam` takes only an id: a path, a group or 0 reads `Neutral` [R, 1.003r and 1.000]. **`getTeamNameFromTeamId(bit)` gives the same text for a team bit** (1, 2, 4, 8; any other bit `False`: SKILL.md section 3): stock `multiplayerStdLib.cs`'s `getNumberOfPlayersOnTeam(%bits)` counts a team's players with `%name = getTeamNameFromTeamId(%bits);`, then for each player `%team = getTeam(%player);` and `if(%team == %name)` [S]. On a joined client: `client-server.md` 1 |
| `getHUDName(id)`, `getVehicleName(id)`, `getName(id)`, `getSquad(id)` | **The name to show for a player is `getName(%player)`** with the player ID: the commonest call by far; `getName(2049)` read the joined player's name [R, 1.004 and 1.000]. `getHUDName(%vehicle)` is the name the HUD shows for a vehicle, the Pilot block's name for an AI with one. For a turret it is a text with a colour: a script-made one gave `Yellow Turret` [R, 1.003r], one of four such texts in `gui.strings.cs` (`IDSTR_YELLOW_TURRET`, Red, Blue, Purple) [S]; not run: after a `setTeam()`. **A turret given a short name in the mission editor answers with that name,** so a kill by it is known by `getHUDName(%destroyer) == "Omega Construct"` (Temujin's `OCC_Omega_Construct.cs`) [C; not run for a turret; a named `.mis` shape gave its name, R, 1.003r]; to count such kills for the turret's holder: `patterns.md` 9. `getVehicleName(%vehicle)` is the vehicle type's name (`*IDVEH_TR_NIKE`'s text: `Olympian`, `Harabec's Predator`, `Goad`) [C, M.I.B. Scripting Tutorial; R, 1.003r and 1.000], already set inside `vehicle::onAdd(%vehicle)`, where 102 handlers of the corpus read it to pick out a type [C]. **Compare it with the exact name:** the plain tank is `Disrupter`, the Knights' one `Knight's Disruptor` (`Sim.Strings.cs`) [S]; five community scripts wrote `Knight's Disrupter`, which never matches, and one of them destroys the tank for it (`teamSetupStdlib.cs`) [C]. German and French games have other names there (`Trublion du Chevalier`) [S], so comparing with the tag is safer: `if (%name == *IDVEH_KN_TALO)` (`WAR_AI_ShakeUp.cs`) [C]; it is `False` for an object that is not a vehicle [R, 1.003r]. `getName` and `getSquad` take both player IDs and vehicle IDs [C] |
| `getVehicleTechBase(veh)` | e.g. `"H"` for human tech [S] |
| `getWeaponCount(veh)` / `getWeaponId(veh, i)`; `getComponentCount(veh)` / `getComponentId(veh, i)` | loadout inspection, for rule enforcement. The index runs from 0 to the count less 1, and the id is the item's data id, the number its `dat*.cs` block defines. Armor and internal mounts count as components too: `ScanComponents.cs` names the armors (926-931), the cloaks (830, 831), the Shield Modulator (840) and the Shield Capacitor (845) from it, and Rock's `RocksKlones.cs` finds the last two with `if (%compID == 840)` and `== 845` [C]. Stock `vehicle::salvage()` walks them with `%index = 0; while (%index < %componentCount) { %id = getComponentId(%this, %index);` and passes `%id` to `inventoryComponentAdjust()` (`missionStdLib.cs`) [S]. Stock `datWeapon.cs` numbers the weapons a player fits from 101; its ids below 101 (1-4, 6-15, 20 and 21) are special weapons, among them the Nike siege gun, two bombs, two artillery guns and the turrets' weapons; 5 is commented out [S]. No command gives an item's name: "An item's name from its id" below the table. A mission can hang on a component too: in ShatteredStar and SoMeOnE's `TA3.cs` only a vehicle with the ECM 810 can switch on the jammer [C] |
| `getVehicleAvailableMass(veh)` | how many tons the vehicle could still carry: the `MaxMass` of its data line less what it weighs now, as text with decimals, below 0 when overloaded [E, retail 1.000; not run]. It wants the vehicle ID, not a path; anything else gives `False`. **No command gives the weight itself:** scripts keep a table of `MaxMass` by `getVehicleName()` and take this value off (Temujin's `DM_Psychotic_Night.cs`, where heavy vehicles jump lower) [C]. His table misspells `Apocalpyse` and `Knight's Disrupter`, so those two never match |
| `stopPlayerVehicle(veh)` | by its name and uses, halts a player's vehicle. **Pass the vehicle ID,** though its usage text says `<Player ID>`: stock `training2.cs` passes the vehicle [S]. Nightfall[oAo] calls it right after a teleport by `setPosition()` (`TDM_Earth_Arena.cs`) [C]. Not run. Never call it with no argument (section 9) |
| `isShutdown(veh)`, `isCloaked(veh)`, `getTargetId(veh)`, `getCurrentTargetID(veh)` | With no target (an AI that had just lost its target), `getTargetId()` read empty and `getCurrentTargetID()` `0` [R, 1.000 server]; a client script tests `if (!%vehicle)` after `getTargetId(getNextObject("Squad", 0))` (RocksSock.cs) [C]. Not run: `isShutdown()` of a turret |
| `getShieldDirStr(veh)` | how far the shield is focused, from `0.0` (even) to `1.0` (all of it on the focused side) [E, 1.004]. More: below the table |
| `cloneVehicle(id)` | **Makes an AI copy of a live vehicle, loadout included, and returns the clone's id;** a clone of a player's vehicle is an AI and needs `setPilotId` [C]. It takes a path too, `cloneVehicle("MissionGroup/Embryos/Embryo1")`, a vehicle parked in the `.mis` (`basics.md`, "Making AI") [C]. Place it with `redrop(%clone)`; it needs no `setPosition`. It writes `temp\temp.veh`: the game's `Temp` folder must exist [R, 1.003r]. Called in `vehicle::onDestroyed()` on the dying vehicle, it makes a live copy in the same second [R, retail 1.000] (Com. Sentinal's `AI_Rampage.cs` clones there too [C]). A clone can take the id of a wreck deleted before it (the `getObjectId` row) [R, retail 1.000] |
| `redrop(veh)` | **Puts the vehicle on the next drop point in turn, and returns `False`.** With `$server::TeamPlay` true it uses the team's group, `MissionGroup\DropPointGroup<N>` (Yellow 1, Blue 2, Red 3, Purple 4), else `MissionGroup\DropPointGroup`; an empty or missing team group falls back to every drop point. Each group walks round robin from its own counter and takes the first point with nothing standing on it, or the last one tried when every point is taken [E, 1.004]. **So set the team before `redrop`;** `setTeam` then `redrop` moves a player to a new team [C]. Server only. On a deathmatch map one counter is shared by every vehicle, and it wraps: two Hercs redropped in turn took points 0, 2, 4, 0 and 1, 3, 5, 1, moved or not [R, 1.004 and 1.000, script-made AI Hercs]; a Herc placed in the `.mis` takes the next point the same way and does not go back to its `.mis` place [R, 1.000 server, deathmatch map, nobody joined]. So the M.I.B. tutorial's "a random drop point" and `SS function.doc`'s "puts them back to their me position" [C] do not hold on a deathmatch map. Not run: a team map; whether a player's own drop moves the counter **When to use it:** the vehicles of a standard DM, TDM or CTF map, respawns included; `setPosition` slightly above the terrain for a chosen spot, for the first load of more AI than drop points (redropped, they stack), and in novel game modes such as Overrun (the basics card, "Making AI"). A whole team moved in play: `patterns.md` 19 |
| `setVehicleRadarVisible(vehicle, bool)` | `false` takes a vehicle off radar, `true` puts it back; called on the server. What it hides and what it does not: below the table |
| `setVehicleSpecialIdentity(veh, on\|off [, Yellow\|Blue\|Red\|Purple])` | glow marker (flag carrier) |
| `setHostile(team, hostileTeam…)` | makes the named teams the enemies of `team`. **Name all of them in one call:** each call forgets the team's old enemies, and the change outlives the map ("`setHostile`: one call for each team", below the table). Nine stock campaign missions call it, eight in `onMissionStart()`, `HA1.cs` in `onSPClientInit()`: `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW);` [S]. **One team alone** makes it hostile to nobody and undoes an earlier call for it: `KOTHstdLib.cs` of Dynamix's January 1999 beta sets `setHostile(*IDSTR_TEAM_PURPLE, *IDSTR_TEAM_RED);  // purple hostile only to red` and later `setHostile(*IDSTR_TEAM_PURPLE);  // no purple hostilities` [S, pre-release]; eight of the nine stock missions write this one-team line for Purple [S]. A team may be given itself, or several teams: `setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);` (Gen. Stormtrooper's `DM_Outpost_Terra.cs`) [C]. No stock multiplayer map of 1.004 calls it; community ones do, most in `onMissionStart()` [C]. The one run is of a campaign mission: an enemy ordered to attack fought the player with the pair and without it (`script-kinds.md`, campaign) [R, 1.003r] |
| `setNavMarker(marker, active [, player])` | `-1` as player selects the marker for the single player [S]. **In multiplayer, given a vehicle ID, it shows the player nothing until he presses N:** `setNavMarker(marker, true, %vehicle)` (the `ctfStdLib.cs` form) gave no label and no mark until the player pressed N (`IDACTION_NAVPOINT_NEXT`), and N labelled the marker the same without the call [R, 1.000 server, 1.003r client]. **A named nav point is placed in the `.mis`:** N labels a marker with its string tag from `mission.strings.cs` (training1's `Nav Alpha (57 m)`, `ctf_stab_n_grab.mis`'s `Blue Base (57 m)`; the object name is not the text); a script-made marker has no tag and reads `nav point (148 m)`, and no command sets the tag [R, 1.000 server, 1.003r and 1.000 clients, each marker given `setTeam(..., *IDSTR_TEAM_RED)` and `setNavMarker(marker, true, %vehicle)`]. The label's distance reads about 3 m under the server's `getDistance`; under 125 m a flat green mark is drawn on the ground at the marker [R, 1.000 server, 1.003r client]. Not known: why a `.mis` marker left Neutral, with no `setNavMarker`, showed no label after N. For players who join late, Slade's `Long Patrol` keeps the current marker in a `$global` and calls `setNavMarker($CurrentNav, true, %this);` in `vehicle::onAdd()` [C]. Not run: a player ID in third place, as Dungat passes it for each player of one team (`setTeamMarker()`, `multiCampaignStdlib.cs`) [C] |
| `getVehicleNavMarkerId(veh)` | the nav marker a player dropped; `getPosition` works on it [C]. **Whether he has set one, ask by its position:** `if (getPosition(getVehicleNavMarkerId(%vehicleId)) == "0.000000 0.000000 0.000000")` means none (Gen. Raven's C&D maps). ][)ull first tested the id for `""` in his `Harv_Desert_of_Ice` and later changed it to x and y being 0 [C; not run] |
| `violate(veh)` | shuts the vehicle down and strips ammo; called on the server. A knock-out that leaves the ammo: "`violate`" below the table |
| `setPilotId(veh, pilotId)`, `setHercOwner(slave, owner)`, `setTurretOwner(turret, owner)` | AI pilot; ownership: with `setHercOwner` the AI named first does not pick the second as its target [S] (`starsiege-ai-pilots`, section 5). **Give `setTurretOwner()` a turret or a group of turrets, nothing else** (section 9). It makes the turrets spare that vehicle in deathmatch: Dynamix's `KOTH_Death_Valley.cs` gives the king the four round the throne ("make the turrets not fire at the king") [S, pre-release; not run]. No full protection: the map has a message for a king killed by his turrets. Both it and `KOTHstdLib.cs` pass 0 when there is no king; what 0 does is not known. `setPilotId` has no return value (the console prints `False`). Which ids to use, and what it does on a player's vehicle: SKILL.md section 8 |
| `postAction(vehicleId, IDACTION_X, value)` | fires an input action from script, e.g. `IDACTION_ECM_TOGGLE` [S], on a vehicle that exists, never on the player. The rules: `postAction` below the table |
| `allowVehicle(id\|keyword, bool)`, `allowWeapon(...)`, `allowComponent(...)` | server rules; keywords and ids in `script-kinds.md`. **Every call returns `False`; only the keyword `display`, given with a second argument (`allowComponent(display, true);`), shows whether it worked: it prints the allowed ids in the console; without the second argument only the usage text is printed** [R, 1.004 and 1.000]. **There is no count argument on a multiplayer server:** with three arguments `allowComponent` and `allowWeapon` print their usage text and change nothing [R, 1.004 and 1.000], though one community command list gives one (`allowComponent(133,true,1);#allow one(1) zeta reactor`, `SS function.doc`) [C]. A ban does not reach AI a script makes (`script-kinds.md` 3) [R, 1.000]. **To allow only so many of a type, count them in play:** Gen. Raven's `VehicleLimiter.cs` counts by `getVehicleName()` in `vehicle::onAdd()` and `vehicle::onDestroyed()` and destroys a player's vehicle over the limit, with a `messageBox()` [C; not run]. The rules hold for everybody: to keep an item from one player, test his vehicle in `vehicle::onAdd()` (`script-kinds.md` 3). Stock campaigns set counts with `inventoryComponentSet(planet, id, amount)` and `InventoryComponentAdjust(planet, id, n)` [S] |

### An item's name from its id

No command gives it. Write a table of your own beside the definitions, and a function that also answers for an id the
table lacks (after ShatteredStar and Mercurial, `GSE_libPreLoad.cs`) [C]:

```
$my_component[926] = *IDMNT_ARM1_L;       // the long name's tag from the item's data block, with a * in front
function my_componentName(%id)
{
   if ($my_component[%id] != "")
      return $my_component[%id];
   return "Unknown component " @ %id;
}
```

### `violate`: a knock-out that leaves the ammunition

`violate()` empties the ammunition, so give it back a quarter of a second later (Gen. Raven's
`EMP_Cold_Titan_Night.cs` and his Command & Destroy maps) [C; not run]:

```
schedule("violate(" @ %v @ ");", 1);
schedule("reloadObject(" @ %v @ ", 5000);", 1.25);
```

An AI is given `order(%v, shutdown, true);` with it and `order(%v, shutdown, false);` 4 to 6 s later (not a
flyer: SKILL.md section 8).

### `setTeam` on a building

**During play a building made of a `.dts` file (a `StaticShape`; a turret too) takes the team you give. One made of a
`.dis` file (a `StaticInterior`) does not, and no message says so.**

```
%id = getObjectId("MissionGroup/MidBase/Structures/mcomm");
setTeam(%id, *IDSTR_TEAM_RED);
if (getTeam(%id) == *IDSTR_TEAM_RED)        // ask with the id: with a path getTeam() always reads Neutral
   say(0, 0, "Red has the communications tower.");
```

- A `StaticShape` read back the team it was given [R, 1.003r and 1.000, nobody joined]. Players see the change, later
  joiners too, and nothing sets it back during play; the building looks the same [E, 1.004; not run]. ACrisp and
  Kayosoni's `DM_Martian_Assualt.cs` gives a captured base's four turrets, its nav marker and four `.dts` buildings to
  the team that takes it [C].
- On a `StaticInterior` `setTeam()` does nothing; the team set in the mission editor stays [E, 1.004; not run]. The
  checker warns where the script or its `.mis` shows what the building is.
  `getTeam()` of one reads `Neutral` and prints `GetTeam: Object 8204 of type 22060 is not a vehicle or staticshape`
  [R, 1.003r and 1.000].
- **Making a map in the mission editor with a script is another matter:** there a team given by `setTeam()` "doesn't
  stick to many objects, notably StaticShapes and StaticInteriors" (Pincushion's `objlib.html`, 2001) [C]. He sets the
  team by hand in the editor, or loads a ready-made object from a file; do the same before you save the map. In the maps
  he made so (`DM_`/`CTF_Dunes.mis`, `DM_`/`CTF_Arbeit.mis`) every `.dts` shape has its team and no `.dis` building [C].
- **Which of the two a building is:** `python -I <this skill>/scripts/mis_tree.py map.mis` prints its class and file.
- **For a `.dis` building give the team to what stands around it:** stock `CTF_Circular_Logic.cs` hands over the four
  turrets and the nav marker of its `hZendark.dis` pad, not the pad [S]. Who holds it can be kept in a dot-operator
  variable, `%id.owner = %team;`.
- Do not test what `setTeam()` returns: a nav marker takes the team and the call still returns `False` [E, 1.004; not
  run].
- On a 1.004 server the team also decides damage: from anyone who is not its enemy a building takes 1 percent, and a
  neutral building is nobody's enemy, unless `$server::TeamDamage` is true (`script-kinds.md` 3) [E, 1.004; not run].

### `setHostile`: one call for each team, and setting it back

- **A call forgets the team's old enemies first, and works both ways** [E, 1.004]. After
  `setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_PURPLE);` Red has one enemy, Purple. Purple gets Red as an enemy and keeps
  those it had. Red vehicles are no longer enemies of each other: with team damage off, as 1.004 has it by itself, a red player does 1 percent of the
  damage to another one (`script-kinds.md` 3).
- **On a server it holds for the maps after it too:** the sides are set back only when the server is created [E, 1.004;
  not run].

**So a map that calls `setHostile()` sets the sides back when it ends.** On a deathmatch server each team is an enemy of
all four, itself included [E, 1.004]:

```
// deathmatch server: call this in your map's onMissionEnd(), below the lines that function already has
function my_allHostile()
{
   setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_PURPLE);
   setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_PURPLE);
   setHostile(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_PURPLE);
   setHostile(*IDSTR_TEAM_PURPLE, *IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW, *IDSTR_TEAM_BLUE, *IDSTR_TEAM_PURPLE);
}
```

The first line is ^TFW^ Wilzuun's (`Functionality.cs`) [C]; the function is a proposal, in no script of the corpus, not
run.

### `setVehicleRadarVisible`

**`setVehicleRadarVisible(%vehicle, false);` takes a vehicle off everyone's radar; `true` puts it back.** Call it on the
server, with the vehicle's id. There is no way to hide it from some players only: it "would make the vehicle invisable
to everyone" (Dynamix's DrAwkward, tJY forum, 1999) [C]. Stock hides vehicles that wait for the player and shows them
when they wake (`HA3.cs`, shortened) [S]:

```
order( $imp1, shutdown, True );
setVehicleRadarVisible( getObjectId( $imp1 ), False );      // at the start: "not visible on radar"

order( $imp1, shutdown, False );
order( $imp1, attack, Pick( PlayerSquad ) );
setVehicleRadarVisible( getObjectId( $imp1 ), True );       // when the player comes near
```

- **Hidden:** no radar contact, no next or previous target, no name tag, not on the map; the sensors of AI and turrets
  do not see it [E, 1.004; not run]. An AI targets only what shows on radar or what attacks it
  (`starsiege-ai-pilots`, section 5); read in the code, an AI with no target can also attack an enemy within 40 m
  without its sensor, a hidden one too [E, 1.004; not run].
- **Not hidden:** it is drawn as always, and a player can still target it by pointing at it. Whoever has it as a target
  already keeps it [E, 1.004; not run].
- Every player gets the change, later joiners too; on a vehicle that stands still it can take about 7 seconds
  [E, 1.004; not run].
- In multiplayer: Com. Sentinal's hide and seek maps hide each vehicle in `vehicle::onAdd()`; Nightfall's
  `CTF_Balance_of_Power_Revision.cs` hides its shut-down defenders [C].
- **A radar jammer that can be destroyed** (campaign, dun_Starscaper's `ab2.cs`): once a second go through the vehicles,
  `false` for each one within 1500 m of a jammer that still stands (`getDistance()`, `!isGroupDestroyed($Jammer1)`),
  `true` for the others. Set the player's own vehicle back to `true` every time, or the AI do not attack him [C; not
  run].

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
- **A plain 0 or a plain fraction does not arrive as you wrote it. Write it as text with a sign:** `"-0"`, `"+0.5"`
  (the checker warns) [E, retail 1.000 and 1.004; not run on a vehicle].

  | You write | What the action gets [E, retail 1.000 and 1.004] |
  |---|---|
  | `0`, `0.0`, `0.5` | a large number: 2048 on a server, another object's id on a client. The throttle cuts it to 1, which is full forward [E, 1.004] |
  | `1`, `2`, `-1` | what you wrote |
  | `1.5` | 1.5, or 1 where an object has the id 1, as on a server |
  | `"-0"`, `"+0"`, `"+0.5"` | what you wrote |

  The reason: an action may be given an object (stock `editor.cs`: `postAction(EditorGui, Attach, $ME::camera);`) [S],
  so a value that begins with a digit is first looked up as an object's id, the part before the point alone, and id 0
  finds the game's own object list. `getObjectId("0.2")` gave 2048 and `getObjectId("+0.2")` nothing [R, a rebuilt
  1.004, not stock]. That fits the runs below: a posted 0 turns and drives as 1 does, 0 and 0.5 do not stop a fire, -1
  works. Tribes, on the same engine, had this fault: its scripts post `-0` [C], and Dynamix's release notes for Tribes
  1.2 say "PostAction now correctly deals with 0 action values (no longer have to post -0)."
  - By the same reading `IDACTION_WEAPON_SELECT` 0 (weapon 1) and `IDACTION_WEAPON_GROUP_SELECT` 0 (group 1) need the
    sign too.
  - A value in a key map (`bindAction`) does not pass through `postAction`: stock's plain `0` and `0.2` work there
    (`client-server.md` 4).
  - Not run: whether a posted `"-0"` ends a turn, a drive or a fire. End those as the next bullets say.
- **Now and then a posted turn or throttle does nothing, and the answer is still `True`.** With every such value the
  vehicle is told what it comes from: a key, a stick or a mouse. `postAction` leaves that note unwritten, so chance
  decides [E, 1.004]. Taken for a key or a stick, 1 is full throttle; taken for a mouse step it is two thousandths of
  it. This fits one run in which `IDACTION_YAW` -1, posted into a left turn, did nothing; in all other runs it turned
  the vehicle round [R, 1.000 server, 1.003r client]. A script that must be sure reads `getPosition()` a second later
  (for a turn its `rot`) and posts again (a proposal, in no script of the corpus).
- **Turn:** `IDACTION_YAW` 1 and 0 turn left (heading rising, the left arrow's way), -1 turns right; a -1 posted
  during a turn reverses it at the same rate (the right arrow's make is `IDACTION_YAW, "-1.0"`, stock
  `keyMaps\_defKeyboard.cs:26` [S]). The rate is about 1.05 rad/s whatever the value. **Only `IDACTION_STOP` 1 ends a
  turn,** and the heading then holds.
- **Throttle:** `IDACTION_SPEED` 1 and 0 drive full forward, -1 backward. `IDACTION_REVERSE_THROTTLE` (posted with 1)
  inverts a full throttle, a second one turns it back, and one posted from a stop does nothing; the key maps bind it
  with no value (`keyMaps\_defKeyboard.cs:21`, numpad0; `Joystick.cs`'s `button4`) [S, C]. **Only `IDACTION_STOP` 1
  stops the vehicle;** it then holds its place, after rolling a few metres. An Adjudicator at full forward went on
  forward 2.0 to 2.5 s after a -1 and backed at about 11-13 m/s from 3.5-4 s after the post: a backward time counted
  from the -1 includes those seconds (other vehicles not run). On a stock 1.004 client, `IDACTION_SPEED` 1.0 moved a
  Herc within a second, to about 23.8 m/s [R, stock 1.004 client]. Not run: -1 from a standstill; whether the player's
  own throttle keys pressed during a posted move stay in effect.
- **After `IDACTION_STOP` the value you had before does nothing.** The vehicle ignores a value within 0.25 of the one
  before the stop, so that a stick left pushed forward does not start it again [E, 1.004]. In two runs, after a left
  turn and a stop, `IDACTION_YAW` 1 gave no turn and -1 did [R, 1.000 server, 1.003r client]. To go on as before, post
  another value in between (the two lines together: not run):

  ```
  postAction(%v, IDACTION_STOP, 1);         // ends a left turn
  postAction(%v, IDACTION_YAW, "-0.1");     // clearly different from the 1 before
  postAction(%v, IDACTION_YAW, 1);          // turns left again

  postAction(%v, IDACTION_STOP, 1);
  postAction(%v, IDACTION_SPEED, "-0.1");   // clearly different from the old value
  postAction(%v, IDACTION_SPEED, 1);        // now it counts
  ```
- **When the player changes to another window, the game itself sends `IDACTION_STOP` to his vehicle** [E, 1.004; not
  run]. A posted drive or turn ends there, and the same value posted afterwards does nothing (above). Test with the
  game's window in front.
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
- **Shield tracking:** `IDACTION_SHIELD_TRACK` is an on/off switch ("Shield Tracking on/off", stock
  `action.strings.cs`) [S]. Each post turns it over, whatever the value: a 1 does not mean "on". It needs a Shield
  Modulator [E, retail 1.000 and 1.004; not run]. Post it to a player's vehicle from that player's client script: his
  game sends the server its own setting again and again, so a post by the server does not last [E, 1.004; not run]. To
  an AI it is posted on a loop: `starsiege-ai-pilots`, section 8.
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
| `getSimTime()` | simulation time in seconds, with fractions; differences give durations [C]. In a scheduled call it is the time the call was scheduled for, to 0.01 s (a 0.01 s chain reads 5, 5.01, 5.02 ...) [R, 1.004, 1.003r and 1.000]. It works on a joined client too: client scripts time with it (Nova's `Nova_NetLib.cs` ping, Gen. Raven's `quickchat.cs` ping and flood guard `$lastQCtime`, SQCGen's `$qcx::daemonTime`) [C]. **It shows six digits in all:** hundredths of a second after 1,000 s, tenths after 10,000, whole seconds after 100,000 (28 hours) [E, 1.004]. It stands still while a function runs, so a function cannot time itself with it [R, 1.004 and 1.000] |
| `$SimGame::TimeScale = 0.5;` | a variable, not a command: the speed of game time on the machine that sets it. 1 is normal, 0 stops it. Stock's film helper `ppStart()` puts 0 to 10 on the number keys (`stdlib.cs`) [S]. Starsiege Nova's server sends one value to every client with `remoteEval()`, 0.05 to 5 [C]. What it does [E, 1.004; not run] |
| `getDate([1])`, `getTime()` | wall-clock text, for logs. `getDate(1)` gives date and time together, `Fri Dec 04 20:00:07 2026` [E, 1.004]; stock's `missionLog()` begins its lines with it [S], and a server log of 2000 has this form [C, `ReppiksLogEntries.txt`]. `getDate()` gives the short date; its form is not known |
| `randomInt(min, max)` | both ends included; if `max` is below `min` the result is always `min` [R, 1.003r and 1.000]. Seeded from the clock when the game starts (the AI's shared generator at each vehicle made); no command sets a seed, so a scene with AI never plays the same twice [E, 1.004; not run] |
| `randomFloat(min, max)` | needs both arguments (its usage text says one) |
| `isGroupDestroyed(group [, more…])` | `True` when every listed object or group is destroyed; a single vehicle id works too. A wreck counts as destroyed; a group or list with one live vehicle does not [R, 1.003r and 1.000]. **A deleted vehicle is not "destroyed":** after `deleteObject()` it reads `isObject` `False` and `isGroupDestroyed` `False` (the console prints `isGroupDestroyed: object not found: <id>`), as does a path or id that names nothing; so test `isObject()` first [R, 1.000]. **It stops at the first id that names nothing** and returns `False`; later arguments are not looked at. With no argument it prints its usage and returns lowercase `"true"` [E, retail 1.000 and 1.004; not run]. **It works on structures:** stock `CE2.cs` tests `isGroupDestroyed(myGetObjectId("MissionGroup/Metagens/Alpha"))` [S], and `.mis` Zen generators destroyed by `damageObject()` read destroyed [R, retail 1.000] |
| `isSafe(team, centreObject, radius [, true])` | `True` when no living Herc, tank or turret hostile to `team` (a team name, not Neutral) is within `radius` metres of the object. What is left out, the fourth argument: `isSafe` below the table |
| `Pick(objOrSet, …)` | a random vehicle or shape from the objects/sets given |
| `deleteVariables(pattern)` / `deleteFunctions(pattern)` | **the name goes in quotes;** wildcards, e.g. `"$ScoreBoard::*"`. What a map must not delete: below the table. `deleteVariables("$st*")` cleared `$stNote` and `$stPlace` and left `$st` itself [R, retail 1.000]: to clear the bare name as well, name it too. `$x = "";` deletes one `$global` as well: to the game unset and empty are the same [E, 1.004] |
| `isFile(name)` | **Returns `True` or `False`, so test it plainly: `if (isFile(name))`** [R, 1.003r and 1.000], as stock `stdlib.cs` does (`if( isFile("playerPrefs.cs"))`); `autoexec.cs`'s `if (isFile("defaultPrefs.cs") != "")` is true for both answers (`False` is not the empty string) [S]. The name is the path from the game folder, a folder included (Rock's `isFile("RocksStuff\\RocksKKAdmin.cs")` [C]); letter case does not matter and `\\` or `/` both work. It does not search: `isFile("Olympian.fvh")` was `False` for a file only in `Vehicles\`, which `loadObject()` found by that bare name, while `isFile("vehicles\\Olympian.fvh")` was `True`. A file written by `storeObject()` reads `True` at once [R, 1.003r and 1.000]. `True` does not mean `exec()` will find the file: one new in the run is not in the file index (the `appendSearchPath()` row) [R, 1.000] |

### `deleteVariables` and `deleteFunctions`

```
deleteVariables("$navAlpha");          // the $global's name as text
deleteFunctions("createDropShip");     // the bare name, without brackets
```

- **Without the quotes the command gets what the variable holds,** a path or a number, so the `$global` stays [C, read;
  not run]. 107 community files end in such lists (`DefendSaThauri.cs` as Slade's packs have it); they work only because the next
  start sets the values again.
- **Give `deleteFunctions()` a full name or your own prefix, not a short wildcard.** It deletes engine commands too:
  after `deleteFunctions("getKills")` the command stays gone until the server is restarted [R, 1.004 and 1.000]. So
  `"red*"` may take `redrop` from every later map, and `"check*"`, `"target*"`, `"turret*"` fit engine commands as well
  (Dungat's MTC maps use these four) [C]. Not run: a wildcard that fits a command.
- **Leave alone the functions the scoreboard names, and the `$global` they return.** Com. Sentinal took
  `getPlayerStatus()`, `getActivePlayers()`, `getPlayerVehicle()` and `$currentActivePlayers` out of the clean-up in
  `onMissionEnd()` of his maps "because of errors during cycling" (`DED_Covert_Strike.cs`) [C]. A likely reason (ours, not
  run): an open scoreboard goes on calling its columns until the next map builds its board.

### `isSafe`

**"Is no enemy Herc, tank or turret near this object?"** `True` means none is. Stock campaign missions ask it before
they end a mission or call the drop ship. `CA4.cs` asks again every 5 s until it is so [S]:

```
if( IsSafe(*IDSTR_TEAM_YELLOW, $playerId, 1000 ) )
   objectiveCompleted(2);                      // the mission's own function
else
   schedule("isPlayerSafe();", 5.0);           // the function these lines stand in
```

- **It counts** living Hercs and tanks hostile to the team, and living hostile turrets that can be targeted. One that
  is shut down still counts [E, 1.004; not run].
- **It never counts** flyers (cargo ships, drop ships), drones (trucks), wrecks, buildings, neutral objects and the
  centre object itself [E, 1.004; not run]. Stock `HA2.cs` fits: its disabled cargo ship still stands there when
  `isSafe()` has to answer `True` [S]. For those use `isGroupDestroyed()` or `getDistance()`.
- **A fourth argument leaves the turrets out.** Only its being there counts: `false` does the same as `true` [E, 1.004;
  not run]. Stock gives it once: `CA4.cs` passes `true` when the base has lost its power and its turrets were ordered to
  shut down, so that they do not hold up the objective [S].
- **`radius` is measured along each axis,** height included: a box, not a ball [E].
- **In deathmatch every other Herc and tank is an enemy,** one of the same colour too [E, 1.004; not run].
- **It also answers `False` when the centre object does not exist** or the team is Neutral, with an error line in the
  console [E]. If the centre may be gone, test `isObject()` first.
- **To count an area as safe only when it stays so, ask twice:** when `isSafe()` is true the first time, set a flag and
  ask again 20 s later; complete the objective only if it is still true, and clear the flag whenever it is not
  (Dynamix's December 1998 `HE1.cs`, `isPlayerSafe()`; the released mission asks once) [S, beta; not run].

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
  that must not run after a death tests the vehicle inside the text with `isGroupDestroyed()`, on
  the server only (`client-server.md` 1). Not known: how a joined client tells that its own vehicle is a wreck. Not run: a vehicle deleted on the client before the time. (A vehicle's id differs between the two machines:
  `client-server.md` 7.)

## 6. Scoring and game flow

| Command | Notes |
|---|---|
| `getKills(player)`, `getDeaths(player)`, `getTeamKills(team)`, `getTeamDeaths(team)` | what the stock libraries read for the Kills and Deaths columns and the score. **A map may define `getKills()` itself** (45 map files do), to return a count it keeps in its own `vehicle::onDestroyed` (`WAR_Martian_Standoff.cs`: `%player.numKills`); that function is then `getKills()` for every caller [S, C], so read the map's tree before saying what a call returns (`patterns.md` 9, "How a map counts kills its own way"). On a stock deathmatch map no file of the chain defines them, and the engine's commands answer [S; R, 1.004 and 1.000] (`basics.md`, "Scoreboard"); what that count holds: "What `getKills()` counts by itself" below |
| `serverResetScores()` / `serverInitScoreBoard()` | zero the scores / rebuild the board |
| `missionObjStatus()` | `ALL_COMPLETED`, `ONE_OR_MORE_FAILED`, `IN_PROGRESS` or `NO_PRIMARY_OBJS` |
| `forceToDebrief([text])` | ends a single-player mission. The primary objectives decide whether it is won; the text only fills the box that closes it [E, 1.004]: `script-kinds.md`, section 1 |
| `MissionBriefLoad()`, `MissionBriefFlush()`, `MissionBriefEcho()` | the mission brief's blocks (`MissionBriefInfo`, `MissionBriefObjective`, `DropPoint`). Stock `stdlib.cs` calls only `MissionBriefFlush()` [S]. `Echo` prints nothing when no brief is loaded [R, 1.000]. Read in retail 1.000, not run [E]: `Load` takes the first `MissionBriefInfo` (a second is ignored), sorts the objectives by `isPrimary`, and refuses while one is loaded (`MissionBrief::Info is already loaded, call flush first`); `Flush` empties the lists and deletes the declared blocks of the three kinds, which must then be declared again; `Echo` prints the loaded brief; its `CinematicSmk` line shows the closing recording (`endCinematicRec`) in place of the film [E, 1.004]. The objectives dialog reloads by itself when the number of declared objectives changes, so one declared in mid-mission should show with no command [E, a prediction]; a changed `status` needs no reload. The vehicle lab's inventory goes by the info's `planet` field [E] |
| `missionEndConditionMet()` | **ends a multiplayer map:** a dedicated server moves to the next map in its cycle, a hosted game restarts the map [C]. It takes no argument and names no winner, so the script says who won first, as stock does: `fadeEvent( 0, out, 1.5, 1.0, 0, 0 );` in the winner's colour, `schedule( "missionEndConditionMet();", 1.6 );`, then `messageBox(0, "Red team wins!")` (`WAR_Martian_Standoff.cs`, `checkForWin()`); `CTFstdLib.cs`'s `winEvent()` fades after 5 s and ends after 10 s, so the box is read [S]. To change map: set `$server::Mission` (and `$MissionCycling::Stage0`) first [C]. There is no `cycleNextMission()`: no command and no script of the corpus has that name; a timed map change calls `missionEndConditionMet()`. **To skip a map from a dedicated server's console type `missionEndConditionMet();`, not `loadMission("X");`:** stock's `loadMission()` never calls `onMissionEnd()` (`stdlib.cs`) [S], so the map's clean-up is left out. A hub map that the server comes back to: `script-kinds.md` 3, "The mission list" |
| `notifyMissionEnd(text)` | sends everyone to the wait room with a message [C] |

The scoreboard's columns (`$ScoreBoard::PlayerColumnHeaderN`, `getPlayerScore()`, `$killPoints`): `basics.md`,
"Scoreboard"; the stock library functions behind them: `script-kinds.md`, "Stock library helpers".

### What `getKills()` counts by itself

This is for a map whose scripts define no `getKills()`: with one of its own, the map's script decides. **The game adds 1
for every vehicle a player destroys, and does not ask whether a player sat in it** [E, 1.004; not run]:

| Destroyed by a player's vehicle | The player's count |
|---|---|
| another player's vehicle, an AI, a drone, a flyer, a neutral vehicle | plus 1 |
| a vehicle of his own side, in team play | minus 1, also below zero |
| a building or a turret | no change |
| his own vehicle | no change |

- In deathmatch nobody is on his side, so every one adds 1.
- A kill by an AI or by a `damageArea()` blast counts for nobody. Nor does one whose shooter has lost his vehicle by
  then, or already has a new one.
- **The count is raised before `vehicle::onDestroyed()` runs:** read inside the handler, it holds this kill.
- `getKills()` takes a player ID or the ID of his vehicle; for an AI vehicle it gives 0.
- `$server::FragLimit` looks at the same number, so kills of AI can end a map.
- **On a team server give a script-made vehicle its team:** a new Herc is Yellow [R, 1.003r and 1.000], and a yellow
  player who destroys it loses a point.

To leave kills of AI out, keep a count of the map's own in `vehicle::onDestroyed()`, raised only when
`playerManager::vehicleIdToPlayerNum(%destroyed) != 0`: `patterns.md` 9, "How a map counts kills its own way".

## 7. Strings, maths and data

| Command | Notes |
|---|---|
| `strcat(a, b, …)`, `strlen(s)` | |
| `strAlign(width, left\|right, s)` | pads to `width` (`right` pads on the left), or **cuts to the first `width` characters** when `s` is longer, for `right` as for `left`. Width 0 gives `""`; a negative width gives `s` unchanged, not cut. Only the first letter of the second argument counts (`l` = left) [R, 1.004, 1.003r and 1.000] |
| `convertSpaces(s)` | returns the text with an underscore for each space (Rock's comment in `RocksServerAdmin.cs`) [C]; since 1.003, not in retail 1.000 [E]. Stock `newMission.cs` passes a typed mission name through it before it builds the file names (`%missionName = convertSpaces($NM::missionName);`) [S]; the community calls it on player names before comparing them (`BoPstdlib.cs`) and in {GotLag?}'s `GLUtil.cs` string helpers [C] |
| `floor(x)`, `sqrt(x)` | the only maths functions. **Never give `sqrt()` a negative number:** the game, a dedicated server too, stands still behind a small Windows box (`sqrt: DOMAIN error`) until somebody clicks OK [E, 1.004; not run]. Test first: `if (%n < 0) %n = 0;` |
| `tagGetString(tag)` | a tag's text, like the `*` operator |
| `dataStore(obj, key, value)` / `dataRetrieve(obj, key)` / `dataRelease(obj, key)` | key/value storage on an object; use object `0` for global data [S]. The keys go with `deleteObject` and at a mission change; a wreck keeps them; keys on object `0` survive a mission change; `dataRelease` returns True even for a key never stored [R, 1.003r and 1.000] |

## 8. Files and persistence

| Command | Notes |
|---|---|
| `fileWrite(filename, append\|overwrite, string0, …, stringN)` | writes the strings as one line, joined with nothing between; `overwrite` writes from the start of the file without shortening it (old bytes stay after shorter new text) [R, 1.003r and 1.000] |
| `export(pattern, file [, true])` | writes matching globals as assignment statements, ready to `exec` back. **It starts the file anew unless the third argument is `true`.** The rules: `export` below the table |
| `exportFunctions(pattern, file)` | by its name the same for functions [E, the name only]: no script of the corpus calls it and it has not been run |
| `record(name)` | **a client records its game, if called after the main menu has opened and directly before the join:** `record("mygame"); joinServer("IP:...");`. It prints `Recording file set to "recordings\<name>.rec"` (the game adds the folder and `.rec`; a backslash in the name becomes `_`) and the file is made; called in the game it prints `you must start recording BEFORE you enter a game` [R, a 1.003r client on a retail 1.000 server; the file made on 1.004 too, R]. **The printed line does not prove a file:** opening the main menu empties the name [E, 1.004], so `record()` in a start-up script followed by a join with `+connect` printed it and made no file [R, an improved 1.004 build, not stock]. If the file exists, the new name gets a number: `gate3_S2` became `gate3_S20.rec` [R, 1.004]. **A game recorded on a 1.004 server does not play back on any stock version,** though the file is made; one from an older server plays [C, players in the Sierra forum, January 2000; E, 1.004]. Which server it was: a 1.004 client's console prints `Accept: Server Version 1.004 detected` at the join, `1.000` for every older one [E, 1.004]. `$pref::PromptToRecord = "True"` before a scripted `joinServer()` gave no dialog and no file [R, a 1.003r client on a retail 1.000 server]. The manual's way: the Recordings option shows a Record prompt at the start of each mission, with a time limit (about 60K a minute; 0 for no limit) [S, the Starsiege pilot guide] |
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
  newlines, numbers and codes with digits 0 to 9 come back the same [R, 1.004 and 1.000]. **So keep saved texts to plain
  letters:** é is written `\xO9`. It holds for every text the game saves so, the `$pref::` values, the call sign and
  the key maps too. With such a call sign one start with the main menu was enough: name and vehicle were gone from
  `playerPrefs.cs` [R, 1.004, under Wine]. GLUtil's `ExportEx()` works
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

Keep file names plain, counted from the game folder: `"multiplayer\\my_notes.txt"`. Community authors report crashes
with other folders [C]; `vehicles\` and `temp\` took a file in the runs [R, retail 1.000 client]. Never build a file
name from player-supplied text.

**Read the script of a map you do not know before you pick it.** Picking a map in Create Game already runs its `.cs` [R,
1.004], and nothing in the game keeps a script from writing outside the game folder [E, 1.004; not run]. For the same
reason do not start a server with administrator rights.

## 9. Server administration and networking

| Command | Notes |
|---|---|
| `kick(player [, reason])` | stock script wrapper around `net::kick(player, reason)`, defined in stock `stdlib.cs`, retail 1.000's included (the retail disc's `scripts.vol`) [S]. **Keep the reason short, here and in `ban()`, under 400 characters:** the message has room for 512, the game's own words included, and a longer one can crash the server [E, 1.004; not run]; cut a text a player has typed |
| `ban(playerId, minutes [, reason])` | forgotten when the server restarts; no script can lift it [C]. It is no lasting ban: for that, block the player's IP address in the server's firewall. A negative number of minutes does nothing [E, 1.004; not run] |
| `getConnection(player)` | `"IP:a.b.c.d:port"`, or `"LOOPBACK"` for the host [C] |
| `isEqualIP(address, mask)` | compares addresses; a 0 octet or port in the mask is a wildcard [C]; since 1.003 (its patch readme) [S], not in retail 1.000 [E] |
| `getPing(id)`, `getTeamAvgPing(id)` | read 0 (and `0.0`) for a client on the same PC as the server, in the wait room and in the field [R, 1.004 and 1.000]; Rock wrote that it always returns 0 [C]. Not run: a client on another machine |
| `playerList()` / `players()` | print players and their IDs to the console |
| `getConnectedClient()` | on a client: its own player ID |
| `ignorePlayer(player, bool)` | mutes a player's chat on the machine that runs it; 1.004, not in retail 1.000. A server's script has no mute: below the table |
| `remoteEval(target, Name, args…)` | call a `remoteName` function on another machine (SKILL.md section 7) [R, 1.003r and 1.000] |
| `focusServer()` / `focusClient()` | choose which side the following console commands act on. `focusServer()` returns a value: stock `editor.cs` ends `if(focusServer()) ME::init();` [S]. Not run: what it returns, and where the commands after it act, on a client joined to another machine's server |
| `newServer()` / `deleteServer()`, `joinServer(address, password)`, `disconnect()` | calling `joinServer` from anywhere but the Join screen can crash [C]; the menu's own form, `joinServer($client::ConnectTo, "", "Join.gui");`, joined from a start-up script [R, 1.003r client]. A join that ends with `Invalid packet.`: `client-server.md` 7. **Never call `disconnect()` with the map view open:** the client crashes [R, 1.004]. Test it first: `if (!$Client::InMapView) disconnect();` (`client-server.md` 5). When it is open, test again a second later by `schedule()`: no command that closes the map view is known |

**Calls that end the game** [R, stock 1.004 under Wine, one run each, unless said]:

- **`fov(N);` in a script for the stock game: do not call it.** It never changes the view. On a server or in the main
  menu it ends the game; with a vehicle in the squad it writes into the wrong memory. In the script collection only
  Starsiege Nova calls it (`Nova_Lib.cs`, `Nova_OpenGL.cs`) [C]; Nova runs with memstar, which puts a command of its own
  in its place.
- **`setTurretOwner()` on an object that is no turret.** The game's own help line says of both values "id's may be
  group's", and Gen. Raven's Command & Destroy maps give it a group that holds only turrets:
  `setTurretOwner(%player.turgroup, %player.turgroup);` [C]. An id that names nothing gives only `False` (section 2).
- **`playAnimSequence()` with a number the shape lacks:** section 2.
- **`getFancyDeathMessage(a, b)` while the counts of `$deathMessage` are unset or 0,** that is, when
  `deathMessages.cs` was not loaded. Stock `console.cs` loads it [S]. So this meets only a changed `console.cs`, or a
  death message file of your own without `genericCount`, `activeCount` and `passiveCount`.
- **`newObject()` with a vehicle id that no data file defines:** section 3.
- **`saveTerrain()` under a new name:** section 2.
- **Very long texts and names:** `patterns.md` 8.

**Commands that ended or broke the game when typed bare** [C: `SS function.doc`, an annotated copy of Orogogus's function list, which called each console command with no arguments; made on 1.004]: crashed, `debug()`, `deleteClient()`, `loadSinglePlayMission()`, `preLoad()`, `Ted::attachToTerrain()`, `Ted::getMaxBrushDetail()`, `Ted::redo()`; a "Pure Virtual Function" error, `inputOpen()`, `world()`, and `stopPlayerVehicle()` ("crashes server"); "causes problems, eventually crashes", `newServer()`, `deleteServer()`, `disconnect()`, `ME::ReloadMission()`; `newClient()` closed the client; `inputClose()` "kills all input on the client" until the game is restarted; `createSSMutex()` and `quit()` closed the game. `resetSimTimer(300);` froze the game and Windows 98, by one report (an annotated copy of the same list); stock calls it with nothing in the brackets, `resetSimTimer();` in `loadMission()` [C; S]. On a 1.004 server `newClient()` returned `True` and made no player, and `deleteClient()` after it ended the server (`servers-and-lifecycle.md`) [R, 1.004].

**Commands that do nothing:** `nightVision`, `goto`, `playVoice` and `loadSinglePlayMission` are registered with no
code behind them [E, 1.004]. The first three, called bare, print nothing [R, retail 1.000], and no script of the corpus
calls them. For `loadSinglePlayMission()` stock `stdlib.cs`'s function of that name [S] runs in the command's place: called
bare it printed `Could not locate object: campaignInfo` and hung the client [R, retail 1.000].

### `ignorePlayer`

It mutes a player's chat on the machine that runs it. **Call it only on a client that is in a game:** where no chat is
running it can end the game [E, 1.004; not run]. Only client scripts call it (Rock's `RocksSock.cs`,
[OF]Pincushion's `SQCGen.cs`) [C]; not run on a server. **A server's script has no mute:** no command of 1.004 is named
for one [E, the names], and no known callback hands it what a player says. It can `kick()` or `ban()`: the M.I.B. IP
Logger/Banner's `motd.cs` kicks a listed address at each join [C]. The mute for flooding the chat is made by the
sender's own client (`client-server.md` 1).

## 10. HUD, cameras and effects

| Command | Notes |
|---|---|
| `setHudMapViewOffset(x, y)` | centres the HUD map on x, y; stock `loadMission()` feeds it `$server::HudMapViewOffsetX/Y` after the map script ran, so a map sets those globals at its top level; they then hold the map's middle (the `setPosition` row) [S]. A later call moves the HUD map without changing the globals. **Setting the globals in `onMissionLoad()` or `onMissionStart()` is too late:** they have been read by then, before the `.mis` loads [S]. A map whose centre is an object of the `.mis` calls the command itself in `onMissionLoad()`: `setHudMapViewOffset(getPosition(%o, x), getPosition(%o, y));` (Gen. Powio's `DM_Dookie_Land.cs` calls it there with numbers) [C; not run]. A client script can centre the map view on its own vehicle the same way, with `getNextObject(squad, 0)` (Starsiege Nova, `Nova_OpenGL.cs`) [C; not run on the stock client] |
| `setWidescreen(bool)`, `setStarsVisibility(bool)`, `setSkyMaterialListTag(tag)` | the look of a cinematic: black bars above and below, which also hide the chat lines [C, dun_Starscaper's tutorial; not run]; the stars; the sky (`IDDML_SKY_PLUTO_DAY`, or 0 for a black one) [S] |
| `focusCamera(splineCamera, path)`, `setFlybyCamera`, `setTowerCamera`, `setOrbitCamera`, `setDominantCamera`, `setCombatCamera`, `setPlayerCamera`, `cameraLockFocus` | the cameras: "The cameras" below the table |
| `cdAudioCycle(track, …)`, `cdAudioStop()` | music from the game CD: the named tracks in turn, then from the first again. A map calls it on the server, in `onMissionLoad()`, as the stock multiplayer maps do [S]; each player's own game then plays his own CD [E, 1.004]. The names: below the table |
| `setCursor(simCanvas, "file.bmp")` | the mouse cursor's picture, on the machine that calls it; stock `console.cs` sets `"cursor.bmp"` [S]; another of the game's `.bmp` files works the same [C] |
| `squawkEnabled(squadmate, bool)` | `false` mutes that squad mate's radio, `true` opens it again (stock `CE2.cs`). With one argument, `squawkEnabled(false);`, it is all squad mates at once (stock `HE1.cs`, `training4.cs`) [S] |
| `addGeneralOrder(label, "code();")` / `removeGeneralOrder(label)`, `addSquadOrder(label, "code();")` / `removeSquadOrder(label)`, `forceCommandPopup()` | entries in the player's command menu (campaign); the code runs later, like `schedule` text |

**The music tracks.** `cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");` (stock `DM_Avalanche.cs`) takes the names that
stock `cdAudioTracks.cs` registers: `Yougot`, `Newtech`, `CloudBurst`, `SS4`, `Purge`, `Mechsoul`, `SS3`, `Watching`,
`Terror`, `SS1`, `Gnash`, `Cyberntx` [S]. The file of some community packs adds five (`SS2`, `Impact`, `Teaser`,
`March`, `SS5`) [C]; a map for everybody keeps to the twelve. A player without the CD hears nothing, unless a helper
program stands in for the drive: the community's packs use DxWnd, with the music as `Music\Track02.ogg` to
`Track18.ogg` in the game folder [C]. A real drive can make the game halt for a moment when the track changes
(Dynamix's 1.002 readme) [S].

A `.wav` of your own as background sound or music: `script-kinds.md` 5, "A background sound of your own".

**`cdAudioCycle("");` stops the music,** or leaves a map without any: Nightfall[oAo] plays a track once by scheduling the
empty call at its end, and notes that it prints a harmless error (`CTF_Balance_of_Power_Revision.cs`); three FOTR
maps have it in `onMissionLoad()` [C; not run]. His track lengths in seconds: CloudBurst 200, Cyberntx 192, Gnash 195,
Newtech 182. No script of the corpus calls `cdAudioStop()`.

### The cameras

`focusCamera(splineCamera, path1);` starts a camera path of the `.mis`; each of its points calls
`path1::camera::waypointN(%this)`. Paths, fades and the order of a scene: `script-kinds.md` 2, "Cinematics". The other
cameras need no path. The forms and defaults are Dave Scott's of Dynamix, in a mail posted in the Sierra forum on
12 January 2000 [S]; square brackets mark what may be left out:

| Call | What it shows | Left out, it is |
|---|---|---|
| `setFlybyCamera(object, [x, y, z, [ox, oy, oz]])` | stands still at a spot measured from the object and turns after it | -6, 40, 2; it looks at 0, 0, 5 from the object |
| `setTowerCamera(object, X, Y, Z, [ox, oy, oz])` | the same from a fixed place on the map | looks at 0, 0, 5 from the object |
| `setOrbitCamera(object, [distance, azimuth, incidence])` | the outside view, round the object. Azimuth 0 shows its back; incidence 0 is from the side, 90 from above | 20, 90, 20. Write all four: he calls these a frontal view, which by his own rule is 180, the number in dun_Starscaper's tutorial [C] |
| `setDominantCamera(a, b, [x, y, z])` | over the shoulder of `a`, towards `b` | 0, -25, 12 from `a` |
| `setCombatCamera(a, b, L or R, angle)` | both on the screen, equally far away, seen from the left or the right | none: give all four |
| `setPlayerCamera()` | the cockpit again, from any of them | |

- **Call them on the server.** They are server commands, "so they are safe to call from mission scripts" [S]; a client
  gets `only on server` [R, 1.000]. `flybyCamera`, `towerCamera`, `combatCamera`, without `set`, are the client's own
  (alt+1 and others in `autoexec.cs`); typed with no arguments each hung the client [R, retail 1.000].
- **The view changes a moment after the call.** The game first brings the object to every client, so the camera "may
  take [...] up to about a third of a second to take effect on the client(s)" [S, the same mail]. After an object camera
  let the fade in wait: stock's come 0.25 and 0.75 s later (`cin_HB.cs`, `cin_CB.cs`).
- **Several players: every player's view moves,** players wrote (Deathrow [M.I.B.] in the same thread, Dolf Kooz of his
  own maps) [C]. No known form names one player.
- **With one joined client** `setFlybyCamera(%v, -15, 0, 15)` moved its view to an outside camera close on `%v`, its own
  vehicle or another, with no HUD (the M.I.B. RACE maps' winner camera; Dolf Kooz's `assasination.cs` on a held AI
  Herc), and `setPlayerCamera()` put it back in the cockpit; each returns `False` (no return value) [R, retail 1.000
  server, 1.003r client]. Not run: two clients; driving meanwhile.
- **`focusCamera()` and `setWidescreen()` act on the machine that calls them.** On a dedicated server they do nothing
  for the players [E, 1.004], and no script of the corpus uses them there. The path itself is sent to every player, so
  a joined player's own script can fly it [R, a newer build made from 1.004]. The map's `waypoint` function then runs
  on the server, by the code once for each player that flies the path [E, 1.004]. The map cannot make a player fly it
  who has no such script.
- **Write plain numbers.** Stock's `setFlybyCamera($HAR, cameraOffset -8, 60, 0);` is a word minus 8, which gives -8;
  with a positive number after the word it is a syntax error [S; the checker reports it].
- `cameraLockFocus(true)` stands just before or after a scene inside a mission begins, `cameraLockFocus(false)` beside
  the `setPlayerCamera()` that ends it (`HE1.cs`, `CA4.cs`, `ca0.cs`, `HE3.cs`) [S]. By its name it keeps the player
  from changing the view; not run.
- To film something far away, call `forceScope(object, 9999);` first, as `HA2.cs` ("keep these objects in scope for
  camera stuff") and `ca0.cs` do [S].
- **A closing film in a multiplayer map:** Com. Sentinal's `DED_Defend_Alexandria.cs` runs 11 camera calls from one
  function, the first at once, the others by `schedule()` 5 to 15 s apart, with `say()` lines between them, and ends the
  mission after it. A function `cameraTest()` plays the film alone, to try it from the console [C; not run].
- **A camera that follows a live fight:** dun_Starscaper and ShatteredStar's `cin_gl5.cs` keeps each vehicle's target in
  `vehicle::onTargeted()` (`%targetter.target = %target;`), and every 2 s takes a random shot of a fighter and its target,
  `setDominantCamera(%who, %who.target);` or `setCombatCamera(%who, %who.target, L, 60);`, until the enemy group is
  destroyed. It calls `setWideScreen(true);` again after every change [C; not run].
- `smoothCameraPath()` takes nothing and returns true [R, 1.000]; what it does is not known, and no stock script calls
  it.

GUI, key binding and client-only commands are in `client-server.md`.

## 11. Stock library functions that look like commands

Not commands but stock script functions (`kick`, `randomTransport`, `getPlayerScore`, ...), each available once the
library that defines it is loaded: `script-kinds.md`, "Stock library helpers".

## 12. Formatted text (layout tags)

Briefing fields, `setGameInfo` text and chat text accept layout tags [S]; a `messageBox` showed `<F2>` as text (section 1):

- `<f0>`…`<f6>` font (Dynamix's list in `esf.strings.cs`: 0 normal green, 1 pale yellow, 2 bright yellow, 3 bright
  green, 4 gray, 5 red, 6 italic [S]); `<jl>` `<jc>` `<jr>` justify; `<L#>` / `<R#>` margins; `<n>` new line;
  `<b#,#:file.bmp>` bitmap (in a briefing or `setGameInfo` text of yours keep it narrower than the room between your
  `<L#>` and `<R#>` margins, or the reader's game hangs [E, 1.004]); `<tIDSOME_TAG>` inserts a tag's text; `<Y#>` moves
  up # pixels; `<S#>` line spacing, the digit double the spacing (`<S2>` single, `<S3>` one and a half, `<S4>` double:
  Dynamix's note in the 1.004 `sim.strings.cs` [S, not seen in a run]).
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
- **A player's name can hold colour tags such as `<F4>`:** players write them into `$client::name` in `playerPrefs.cs`
  ([BH] Relic), and `getName()` is then compared with the tags in it. A script that looks for a name or a clan tag has
  to allow for them [C; what `getName()` returns for such a name was not run].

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
- **A player ID is given out again.** Once its player has left, the next one to join, whoever he is, can get the same
  number, with none of the old player's dot-operator variables [E, 1.004; R, 1.003r: one player who left and joined
  again]. So put a mark on the player ID (`%player.inRace = true;`) and test it when a line scheduled for him runs, and
  empty in `player::onRemove()` what a `$global` array keeps under his number.
- **`getPlayerCount()` counts joined players only,** never AI. `resetPlayerManager()` called mid-mission changed
  nothing these commands read.
