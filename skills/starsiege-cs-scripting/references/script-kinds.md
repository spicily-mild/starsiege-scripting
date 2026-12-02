# Kinds of script: skeletons, settings files and stock helpers

**Home of:** what each kind of script must contain and when the game loads it, the stock library helpers, the script
side of pilots, maps and files. **Not here:** a command's own behaviour (`commands.md`), a running server
(`servers-and-lifecycle.md`), what a `dat*.cs` line defines (`starsiege-data-scripts`).

Evidence tags as in SKILL.md. Contents:

1. Campaign and training missions
2. Campaign and cinematic idioms
3. Dedicated server configs
4. Settings files read at start-up
5. Stock library helpers
6. Vehicle ids
7. The order scripts load in, and what the server does when it loads a map
8. Pilots: the script side
9. Maps, menus and files
10. The multiplayer map script skeleton

## 1. Campaign and training missions [S]

A mission script declares its briefing data, then drives the mission from callbacks and
`schedule()` polling loops:

```
MissionBriefInfo missionData
{
   title = *IDSTR_XX_TITLE;
   shortDesc = *IDSTR_XX_SHORTBRIEF;
   longDescRichText = *IDSTR_XX_LONGBRIEF;
   successDescRichText = *IDSTR_XX_DEBRIEF_SUCC;
   failDescRichText = *IDSTR_XX_DEBRIEF_FAIL;
   nextMission = *IDSTR_XX_NEXTMISSION;
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = *IDSTR_XX_OBJ1_SHORT;
   longTxt = *IDSTR_XX_OBJ1_LONG;
};

function onSPClientInit()              // single player: set up actors here
{
   $enemy = getObjectId("MissionGroup/enemies/lead");
   order($enemy, Guard, "MissionGroup/paths/patrol1");
}

function player::onAdd(%this) { $playerNum = %this; }

function vehicle::onAdd(%this)
{
   if (%this == playerManager::playerNumToVehicleId($playerNum))
      $playerNum.id = %this;
}

function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 5.0);
}
```

Other `MissionBriefInfo` fields seen in stock missions: `planet`, `campaign`, `dateOnMissionEnd`,
`media`, `location`, `successWavFile`, `endCinematicSmk`, `soundvol`. `nextMission` holds the next mission's file name without the `.cs`: plain text (`nextMission = "ha2";`, `HA1.cs`) or a tag with that text (`IDSTR_HA0_NEXTMISSION = 00206621, "HA1";`, `mission.strings.cs`), and the empty text for a campaign's last mission (`IDSTR_HE3_NEXTMISSION = 00202349, "";`) [S]. A field takes plain text where stock has a tag (`title = "Convergence";`, dun_Starscaper's Post-Prometheus campaign) [C]. Objectives take plain text the same way: `shortTxt = "Find patrol"; longTxt = "Go to Nav Alpha and look for the patrol.";` (Post-Prometheus `ab2.cs`, in 14 of its mission files) [C]. `scrambleNextMission = true;`, written in the block of the mission being left, beside its `nextMission` (stock `HE1.cs`, `HE2.cs`), sends the player from that mission's debrief straight on to the next mission (only the mission being left needs the line; `HE1.cs` and `HE2.cs` each write it in their own block): the campaign screen is skipped, so there is no vehicle bay and no save; only the briefing and the start are offered, and the player's Herc is healed: repaired and its ammunition refilled, and each living squad mate's vehicle repaired too (weapons lost and squad members lost stay lost). Objective status values:
`*IDSTR_OBJ_ACTIVE`, `*IDSTR_OBJ_COMPLETED`, `*IDSTR_OBJ_FAILED`. Data-block fields are written
with `missionObjective1.status = …`. Every tag a mission uses must be defined in a
`*.strings.cs` file; stock missions reference a few that are not, and those show as blank text.

**A campaign mission against a multiplayer map** (the 35 stock campaign missions against the 24 stock maps) [S]:
- **The chain is shorter.** No campaign mission calls `exec()`: what is loaded is `stdlib.cs`, `missionStdLib.cs` and the
  mission (`loadMission()` runs for it too: it deletes `onSPClientInit` with the other callbacks). With no game-type
  library there is no scoreboard, no death message and no drop-in handling: each callback is the mission's own or
  `missionStdLib.cs`'s empty one.
- **It starts in `onSPClientInit()`** (all 35 define it and set their actors up there); `onMissionStart()` (33) holds
  little more than the music; none defines `onMissionLoad()`.
- **There is one player.** All 35 define `player::onAdd()` and most keep his number there (`$playerNum = %this;`);
  29 define `vehicle::onAdd()` (`HA1.cs` keeps his vehicle: `$playerNum.id = %this;`); none loops over
  `playerManager::getPlayerCount()`. His death is the
  mission's to notice (`vehicle::onDestroyed()`: `if(%this == $playerNum.id) $playerNum.missionFailed = true;`, `HA1.cs`).
- **The squad comes with him:** the set `PlayerSquad` (section 2), named by 29 missions; enemies are sent at it
  (`order(%group.lead, Attack, pick(playerSquad) );`).
- **The sides are declared:** `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED,
  *IDSTR_TEAM_YELLOW);` in `onSPClientInit()` (`setHostile()` in 9 missions); only 4 call `setTeam()`: the teams are in the `.mis`.
- **Every actor is in the `.mis`:** no campaign mission calls `newObject()`, `loadObject()`, `cloneVehicle()` or
  `deleteObject()`; they move what is there (`setPosition()` in 22, `dropPod()` in 15). Community campaigns do make
  vehicles in single player (dun_Starscaper's `NewObject("Dummy", Herc, 4 );`, the QSS library's `cloneVehicle()`) [C].
  An enemy Herc made in `onSPClientInit()` (`newObject()`, `setTeam(..., *IDSTR_TEAM_RED)`, `setPilotId()`, placed,
  `order(..., Attack, pick(playerSquad))`) fought the player with the stock `setHostile()` pair and without it. Put it
  into MissionGroup (`addToSet("MissionGroup", %v);`): left out, it outlived the mission and the next mission's load
  never ended (1.003r) or its campaign screen was drawn broken (retail 1.000); put in, it was gone in the next mission,
  its id given to one of that mission's own vehicles (so test by path, not `isObject(<old id>)`) [R, 1.003r and 1.000,
  lab GenCampaignSP (i)]. Stock campaign `CE2.cs` puts a vehicle into a MissionGroup subgroup the same way
  (`addToSet( myGetObjectId( "MissionGroup/Metagens" ), %vehicle );`) [S].
- **It ends by `forceToDebrief()`** (all 35). The argument is the result the debrief screen heads with: stock passes the screen's own strings, `*IDSTR_MISSION_SUCCESSFUL` ("MISSION SUCCESSFUL") or `*IDSTR_MISSION_FAILED` ("MISSION FAILED"), both in `gui.strings.cs` beside `IDSTR_DEBRIEF` "DEBRIEFING" and `IDSTR_REPLAY` "REPLAY MISSION", or text of its own (`forceToDebrief("Mission scrubbed");`, `HD1.cs` `fail()`). Of the 146 calls in the 35 missions, 105 pass nothing (`win()` sets every objective completed, then `schedule("forceToDebrief();", 3.0);`, `HA2.cs`), 22 `*IDSTR_MISSION_FAILED`, 18 `*IDSTR_MISSION_SUCCESSFUL`, 1 its own text. Which way it went is written into the primary objectives, in the words of the objectives section: `win()` sets every one `*IDSTR_OBJ_COMPLETED` before its bare call; a loss is the event that section names (`HA1.cs`'s primary objective 4, "Harabec Storm must survive.": its `rebel::vehicle::onDestroyed()` for Harabec sets `$playerNum.missionFailed = true;` and calls `schedule("forceToDebrief();", 5.0);`; `HE1.cs`'s `caanon::structure::onDestroyed()` calls `missionFailed(caanonDied)`, which sets objective 8, "Rescue Caanon Weathers...", `*IDSTR_OBJ_FAILED`, then `forceToDebrief();`). The player's own death is one line, `if(%this == $playerNum.id) $playerNum.missionFailed = true;` in `vehicle::onDestroyed()` (`HA1.cs`, `ha6.cs`), a flag the later code tests (`HA1.cs`'s `actorTalks()` stays silent after it). The debriefing's body is the block's `successDescRichText` or `failDescRichText` [S], after `updatePlanetInventory(<mission>)` on a win (all 35); none calls
  `missionEndConditionMet()` or `messageBox()`. The reward function also writes the campaign's block from inside a
  mission: `campaignInfo.techlevel=4;` (14 lines of `missionStdLib.cs`).
- **No mission defines `onMissionEnd()`:** none of the 35, no training mission and no community campaign mission of the corpus; what is in effect is `missionStdLib.cs`'s, which only calls `logStandardMissionEnd();`. A mission's closing work goes before its `forceToDebrief()` (`HA1.cs`: `schedule("forceToDebrief();", 5.0);` after the objective's `status` is set). In single player the engine did not call a mission's own `onMissionEnd()`: no line after `forceToDebrief()`, the debrief, the campaign screen or the next mission's load [R, retail 1.000, lab GenCampaignSP (j)].
- **Training missions are a campaign folder of their own:** the game's `training\` folder holds `campaign.cs` (a `Campaign campaignInfo` block and one `TrainingMission trainingMission<n>` block per lesson: `desc`, `name = "training1";`, `bmp`, `playerVeh = "TR_Emancipator.fvh";`, `squadMate1`-`3` and `squadMateVeh1`-`3`), `training1.cs` to `training4.cs` with their `.mis` of the same names, and `training_fns.cs`, which each lesson `exec()`s on its first line. `training_fns.cs` defines `onSPClientInit()` (it reads the nav points, switches them all off with `disableAllNavPoints()`, then calls `initTrainer()`), `onMissionStart()` (the music, a key map, `$Client::TrainingMissionStatus = "IN_PROGRESS";`), `player::onAdd()`, `vehicle::onAdd()` and the pass and fail helpers; each lesson defines its own `initTrainer()`, where the lesson starts: the instructor's lines as a `schedule()` list, then the first task (`schedule("setNavAlpha();", 115);`, `training1.cs`). A lesson ends by `TRForceToDebrief(text)`, the training form of `forceToDebrief()`, called through `training_fns.cs`'s `onForceToDebrief(%string)` from its `onMissionCompleted()` and `onMissionFailed()`, which also set `$Client::TrainingMissionStatus` [S].
- **Commands only the campaign missions call:** the order menu (`addGeneralOrder`, `forceCommandPopup`), the cameras
  (`setDominantCamera`, `setPlayerCamera`, `setOrbitCamera`, `setWidescreen`, `lockUserInput`), `isSafe`, `pick`,
  `setHercOwner`, `killChannel`, the inventory commands. Only the maps call `allowVehicle` and its kin, `redrop`,
  `serverInitScoreBoard`, `getFancyDeathMessage`, `missionEndConditionMet`.

**From one mission to the next** [E, a reading of retail 1.000; R, game runs, each named]:
- `$mission::*` variables are the only ones the campaign carries: at the debrief's accept the engine keeps every
  `$mission::` variable (the save writes that list), and when the single-player main screen comes up, just before the
  next mission's script runs, it runs `deleteVariables("$mission::*");` and sets the kept ones again. So a value set
  during a mission, up to its debrief, reaches the next mission and the save; a save made before the debrief carries
  the previous mission's values. No command reaches the list; none is needed: set `$mission::name` and it is kept.
  Stock `cb3.cs` counts in one (`$mission::suppliesDestroyed++;` in `convoy::vehicle::onDestroyed()`, set to 0 at the
  mission's start) [S].
- **What held, in runs.** Straight on through the campaign screen, a `$mission::` value and a plain `$global` set in one
  mission were there in the next (also with `scrambleNextMission`, and in a mission that named itself as next); a
  dot-operator variable on the player's number (`$playerNum.x`) was empty, the player's number the same, 2049
  [R, retail 1.000]. After a save on the campaign screen, a restart of the game and a load, the `$mission::` value was
  there and the plain `$global` was empty; the save file holds the `$mission::` pair and no other variable [R, 1.003r].
  So a campaign's state that must outlive a save is kept in `$mission::` names. A save made inside a mission (the
  console command `gameSave("name")`, which returned `True`; no script of the corpus calls it) held the campaign as
  that mission began, no `$mission::` pair, and its load started that mission again [R, 1.003r]. Made in the second mission, 2 s after that mission set `$mission::claude_gc = 8`, the save held the pair as the previous debrief had left it (`7`) and the second mission as current; its load started that mission, which read `7` [R, 1.003r]: a save made inside a mission keeps the `$mission::` values as they stood when the mission began, not what the mission has set since. The sim clock runs on
  from one mission to the next [R, retail 1.000].
- The next mission is read from the `MissionBriefInfo` block as it stands at the debrief's accept, not from a copy made
  at load: its `nextMission` becomes the campaign's current mission (with `scrambleNextMission`, `endCinematicRec`,
  `endCinematicSmk` and `dateOnMissionEnd`), and the main screen then runs `exec(<that name>);`, so `nextMission` is a
  script file name. A script's write counts: `missionData.nextMission = "gcc";` 5 s before the mission's end sent the
  campaign to gcc, not to the block's gcb; a block that names its own mission (`nextMission = "gca";`) loads it again
  [R, retail 1.000].
- The `Campaign` block has no `nextMission` field (its fields: `name`, `usePlanetInv`, `scanX`, `encyclopedia`,
  `curMission`, `curDate`, `techLevel`, `playerTeam`, `playerRace`, `cinematicRec`, `cinematicSmk`, `campaignEndSmk`):
  stock `stdlib.cs`'s `loadSinglePlayMission()` writes `campaignInfo.nextMission`, which the engine never reads, and the
  console command of that name does nothing on retail 1.000. A script's `campaignInfo.nextMission = "gcc";` printed
  `object: "campaignInfo" does not have a field: "nextMission"`, and the block's next mission came [R, retail 1.000].
- **The brief block takes script values:** its fields took `$globals` the previous mission set (`title = $claude_gcTitle;`,
  an objective's `shortTxt = $claude_gcObj;`), and `missionObjective1.shortTxt = "Destroy " @ 4 @ " vehicles";` written
  in `onSPClientInit()` showed in the debriefing's objectives [R, retail 1.000, lab GenCampaignSP (g)].
- **A campaign of one's own** is a folder `campaign\<Folder>\` with its `campaign.cs` and missions; NEW GAME's
  CAMPAIGN list names it by the folder, not by the block's `name` [R, retail 1.000; the community's Post-Prometheus
  installs so, C]. The campaign screen's START is greyed until BRIEFING has been opened [R, retail 1.000].
- `campaign.cs` must define exactly one `Campaign` object (with none, the exe makes `Campaign campaignInfo {
  usePlanetInv = true; };`).

## 2. Campaign and cinematic idioms [S]

- **Nav markers.** At its start a stock mission sets every marker it does not want shown: `training_fns.cs`'s `disableAllNavPoints()` in `onSPClientInit()`, the `initNavPoints()` of `HB3.cs` (`setNavMarker($navBravo, false);` and the rest) and `CC1.cs`, `ca3.cs`'s `initPlayer()`; a marker placed in the `.mis` reads back its loaded state before any call (`getNavMarkerStatus()` true for one the
  `.mis` has on, false for one it has off), yet the HUD drew no label before the script's
  `setNavMarker(marker, true, -1)` [R, 1.003r, lab GenCampaignSP (k)]; in multiplayer `setNavMarker(marker, true, %vehicle)` drew no label either, and the player's N key (which selects the next nav point) drew it with or without the call [R, retail 1.000 server, 1.003r client]: the label is drawn for the selected marker, and the `-1` selects it as N does (stock `selectNavMarker()` is `setNavMarker(%marker, True, -1);`, `CB1.cs` calls `enableNavMarker()` then `selectNavMarker()`) [S],
  so set each one.
  `setNavMarker(marker, true|false)` switches a marker on or off;
  `setNavMarker(marker, true, -1)` also selects it as the player's current nav point. The mission
  library wraps these as `enableNavMarker(%marker)`, `disableNavMarker(%marker)` and
  `selectNavMarker(%marker)`. `getNavMarkerStatus(marker)` reads the state.
- **Order menu entries.** `addGeneralOrder(label, "code();")` adds a line to the player's command
  menu that runs the code when chosen; `removeGeneralOrder(label)` takes it away.
  `addSquadOrder(label, "code();")` does the same for squad-mate orders. When a squad order
  runs, the engine has set `$Order::Recipient` (and the library reads `$Order::Target`), so
  handlers look like `orderSquadMate($Order::Recipient, Attack, $Order::Target);`.
  `forceCommandPopup()` opens the menu. Labels are starred tags (`*IDSTR_ORDER_…`).
- **What the engine sets before squad-order code runs** [E: 0x52C520]: `$Order::Target` (the
  player's current target id, or -1); `$Order::PosX`/`PosY` (where the player's line of sight
  hits the ground, out to 2000 m; `$Order::LosDefaultLen` is read when nothing is hit);
  `$Order::NavPosSet` (true when a nav point is selected) with `$Order::NavPosX`/`NavPosY`. It
  then evaluates `focusServer();`, sets `$Order::Recipient` to `PlayerSquad\squadmateN` and runs
  the order code once for each selected squad mate (1–3), then `focusClient();`. In one mode
  (flag at 0x703B05, probably "whole squad") the code runs once and `$Order::Recipient` is
  **not** set, so it keeps its last value. The map view's cursor orders produce the same kind of
  text (`order($Order::Recipient, "attack", id)`, `"guard"`, `"formation"`). All of this runs
  on the player's own machine through `focusServer`, so squad orders work only where the player
  hosts the server: single player.
- **The library's squad orders** (`missionStdLib.cs`, added at load by `addSquadmateOrders()`):
  attack my target = `Attack` + `HoldPosition`; join on me = `Formation` + `HoldPosition`;
  defend my target = `Guard` target; go to nav point = `Guard` at `$Order::NavPosX`, `NavPosY`
  (only when `$Order::NavPosSet`); hold fire / fire at will = `HoldFire` true / false;
  halt = `Clear` + `HoldPosition`. A mission overrides one by redefining `onAttackMyTarget()`
  etc., or removes them all with `removeSquadmateOrders()`.
- **Nagging for an order:** `repeatGeneralOrder(%player, %orderText)` opens the command menu
  every 20 s until `dataRetrieve(%player, %orderText)` is true; the mission's order code must
  `dataStore(%player, %orderText, true)` to stop it. `clearGeneralOrders()` (run when the
  library loads) removes the campaign's own order labels.
- **Polling helpers never stop**: `checkDistance(a, b, metres, callback)` and
  `checkBoundary("enter"|"leave", a, b, metres, callback)` re-check every 5 s and call
  `callback()` *every* time the condition holds (their `%time` argument is ignored), so the
  callback must set a flag and ignore later calls. In a run both called back at every 5 s check while the
  objects stayed in range (12 calls in 60 s), stopped when one was moved away, and a second `checkDistance`
  with the same callback doubled the calls [R, 1.004 and 1.000]. `checkBoundary` uses `getGroupDistance`.
  `cycleNavPoint(player, nav, next)` switches from `nav` to `next` (and selects it) whenever the
  player is within 250 m, checking every 2 s, forever.
- **Repair and reload triggers**: a trigger whose script class is `heal` or `reload` uses the
  library's `heal::trigger::onContact` / `reload::trigger::onContact`: only a **shut-down**
  vehicle (`isShutdown`) is healed by 120 or reloaded by 10 per contact, and entering says
  "Entering repair area." to the vehicle.
- **The player's squad** is the named set `PlayerSquad` (`PlayerSquad\Player`,
  `PlayerSquad\squadmate1`…`3`); `order(PlayerSquad, Formation, delta)` and `Pick(PlayerSquad)`
  use it. `squawkEnabled(mate, bool)` mutes a squad mate's radio.
- **Formations.** `newFormation(name, x,y,z, x,y,z, …)` gives one offset per slot. Stock pattern:
  `order(leader, MakeLeader, true);`, `order(leader, Speed, Low);`, then
  `order(groupPath, Formation, name);` on the whole group. `datFormation.cs` predefines
  `Att0`…`Att8`, `Delta`, `Pickup` and `SingleFile`.
- **Cinematics** (`cin_*.cs`): `onMissionPreLoad()` calls `preLoadFile(...)`; `onCinematicStart()`
  sets the scene (`setWidescreen(true)`, `setStarsVisibility`, `setSkyMaterialListTag`) and starts
  a camera path with `focusCamera(splineCamera, path1);`. Each waypoint then fires
  `path1::camera::waypointN(%id)`, where the script schedules fades, sounds, animations and
  the next `focusCamera`. [E: `fire_cameraWaypoint` 0x4955E8] The engine tries
  `<pathName>::camera::waypointN` first, then a plain `camera::waypointN`; it passes one argument
  (an object id, which the stock scripts ignore) and fires only on the server. Waypoints without
  a function are skipped silently, so only the numbers that matter need one.
- **Cinematic recipe** [S] (the eleven stock `cin_*.cs`): `onMissionPreLoad()` preloads the
  terrain blocks (`preLoadFile("cin_xx.ted#N.dtb")`); `onCinematicStart()` turns on widescreen,
  starts the narration with `say(0, 1, "scene1.wav")`, sets formations and orders, then
  `focusCamera(splineCamera, path1)`. Path changes are always hidden behind a fade:
  `schedule("fadeEvent(0, out, 1.0, 0, 0, 0);", 0.35); schedule("focusCamera(splineCamera, path2);", 1.75);`
  and `fadeEvent(0, in, 1.0, 0, 0, 0)` in the next path's `waypoint1`. Narration lines use their
  own channel (`say(0, 2, "cin_xx_01.wav")`). A global such as `$AllowHercsToMove` guards the
  `order` calls so the camera can be tested alone.
- **Drop pods** [E, S]: `dropPod(marker [, object])`, `dropPod(x, y, z [, object])` or
  `dropPod(x1, y1, z1, x2, y2, z2 [, object])` (server only) creates a pod that falls along the
  direction set by `setDropPodParams(dirX, dirY, dirZ [, height] [, speed] [, nearDist])`, or in
  the six-number form from the first point to the second. The optional object (a name or id) is
  looked up when the pod is added and **teleported to the landing point** when the pod lands; if
  it is deleted first the pod lands empty. It need not be a vehicle: the multiplayer library
  drops `MissionGroup\meteorite` this way. Stock campaign scripts call
  `setDropPodParams(0.25, 0.25, -0.935, getTerrainHeight(%x, %y) + 1000)` first, then
  `schedule("dropPod(...)", n)` per pod.
- **Campaign inventory.** A mission's `win()` calls the library's `updatePlanetInventory(key)` (the key a bare word, the mission's name: `updatePlanetInventory(ha1);`; the function is one `if(%key == ...)` block per stock mission, so a key with no block of its own grants nothing),
  which grants rewards with `inventoryVehicleAdjust(planet, vehicleId, n)`,
  `inventoryWeaponAdjust(-1, weaponId, n)` and `inventoryComponentAdjust(planet, componentId, n)`
  (`-1` means the player's own stash). These work only with a saved game loaded.
  The rewards table in `missionStdLib.cs` is one `if (%key == ha0) { … }` block per mission and
  can also set data-block fields (`campaignInfo.techlevel = 4;`). Planet start-up inventories
  (`cy_planet_init.cs`) use the `…Set` forms: `InventoryComponentSet`, `InventoryWeaponSet`,
  `InventoryPilotSet(planet, pilotId, bool)`.
- **Salvage** [S]: nothing is salvaged automatically. A mission calls the library's
  `vehicle::salvage(%vehicle)` from a destroy callback (`ambush::vehicle::onDestroyed(%this, %who)
  { vehicle::salvage(%this); }`, sometimes only on `randomInt(1, 4) == 1`). It does nothing in
  multiplayer; otherwise every component and weapon of the wreck goes to the current planet's
  inventory when `componentIsInPlanetInventory` / `weaponIsInPlanetInventory` says the planet
  stocks it, else to the stash (`-1`), and is listed on the debrief with
  `add{Component|Weapon}To{Planet|Stash}Salvage(id, 1)`. Those print "no save game loaded" when
  run without a campaign save. Stock bug: the planet branch for **weapons** calls
  `inventoryComponentAdjust` with the weapon id, so those weapons are credited as a component
  id instead; a copy of the function should use `inventoryWeaponAdjust` there.
- **Speaker helper.** Missions define `actorTalks(%id, %tag, %wav)` as
  `say(0, %id, *(%tag), %wav);` and call `killChannel(%id)` when that actor dies.

## 3. Dedicated server configs [S]

Plain assignments and `allow*` calls, top to bottom:

```
$server::Hostname = "My Server";       // under 22 characters; may be changed while running [C]
$server::Password = "";
$server::MaxPlayers = 16;
$server::FragLimit = 0;                // 0 = no limit
$server::TimeLimit = 20;               // minutes
$server::TeamPlay = false;
$server::DropInProgress = true;
$MissionCycling::Stage0 = "DM_Avalanche";
$MissionCycling::Stage1 = "DM_Lunacy";
$server::Mission = $MissionCycling::Stage0;
allowVehicle(all, true);
allowVehicle(29, false);               // by id
allowWeapon(all, true);
allowComponent(all, true);
```

**`$server::DropInProgress = false;`** refuses a join while a game is under way; the joining client is told
`IDSTR_SERVER_NO_DROP_ERROR`: "This server does not allow drop-in progress.  You may only join this server while a game
is being set up." [S, `gui.strings.cs`]. A game mode that lets some players back in keeps its own state instead:
`OVStdLib.cs` 3.5 (Orogogus, Pincushion, Dolf Kooz) marks each player in `player::onAdd` (`%player.OVstate = "wait";`, then
`"alive"`, `"dead"`, `"tked"`), and its `vehicle::onAdd` destroys the vehicle of a player who drops once the game is under
way, a late joiner or one already killed, 3 s after it is added, `schedule("healObject(" @ %vehicle @ ", -50000);", 3);` (Dolf
Kooz's comment: "i tried 1 second but wasn't long enough"), with `Say(%player,0,"Sorry, you can't join until the next
game.");`, unless `$OVjoinGameInProgress` is set or the game has not started; a team-killed player may drop again [C].

**The mission list.** The game steps through `$MissionCycling::Stage0`, `Stage1`, ... by itself when a mission ends
(the time or frag limit, or a script's `missionEndConditionMet();`), and after the last stage goes back to `Stage0`:
two stages played A, B, A, B, A [R, 1.004 and 1.000, nobody joined]. A `$server::Mission` that is not in the list is
played first, then `Stage0` [R]. A stage naming a map that does not exist stops the cycle: `exec: invalid script file
<name>.cs.` and `loadObject: Error reading file`, then the server stays up with no mission, with no fall-back to `Stage0`
[R, 1.004 and 1.000]: check every stage's name. `$server::TimeLimit` counts in minutes from the first drop-in (`onMissionStart`), not from the load: at 1 the mission ended 60.0 s after `onMissionStart`; with a player only joined (JOIN GAME never pressed), or nobody joined, it ended nothing [R, retail 1.000 server, 1.003r client]. Whether it restarts at a later drop-in, or after everybody leaves: not run. Community configs end the list with an empty stage, `$MissionCycling::Stage6 = "";`
[C]. No script has to cycle the maps.

Other `$server::` variables in stock configs: `MassLimit`, `CombatValueLimit`, `TeamMassLimit`,
`TeamCombatValueLimit`, `TechLevelLimit` (0–128), `AllowMixedTech`, `FactoryVehOnly`,
`AllowTeamRed/Blue/Yellow/Purple`, `UDPPortNumber`, `SpawnLimit`. `$server::disableTeamRed/Blue/Yellow/Purple` are set in nine stock map scripts' `setDefaultMissionOptions()`, each to the
opposite of its `AllowTeam` (`CTF_Stab_n_Grab.cs`: Red and Yellow allowed false, disabled true) [S]; Dynamix's `CTF_Template.cs`
sets all four `disable` to true beside four `Allow` true (its comments: `Allow` "allow the client", `disable` "allow the server");
what the engine reads from `disable` is written nowhere. Seen in community configs [C]:
`$server::TeamDamage`, `$TelnetPort`,
`$TelnetPassword`, `$server::NoneDedicatedPlayerLimit`. A hosted (non-dedicated) team game
needs at least two teams enabled [C].

**`$server::dynamix = true;` and `$server::wonnet = true;`** on the host each put a logo before the server's name in a
client's JOIN GAME list: a red "Dynamix" logo, a red "WON" logo (the mark the public WON servers carry); with neither set
there is none [R, 1.000 server, 1.003r client, each set at the map file's top level; both at once, a server config instead of the map, and any effect besides the list not run]. Stock
`gui.strings.cs` names the two pictures, `IDBMP_ICON_WON` (`icon_won.bmp`) and `IDBMP_ICON_DYNAMIX` (`icon_dyn.bmp`) [S].
No stock script sets either; 12 community maps (7 of them D.I Juice's) carry `// $server::wonnet = true;`, commented out [C].

**What the host's fields mean, in Dynamix's manual** (the Pilot Guide's Host Menu pages; the `$server::` variable of the
same name is matched by name only: the manual names no variable) [S, Pilot Guide]: the time limit is in minutes, blank for none, and a
multiplayer game lasts 24 hours (1,440 minutes) at most; the frag limit is kills by one player and ends the game; the
spawn limit is how often a player comes back after being killed, and then "the game will end for that particular
player"; the tech level, combat value and mass limits are per vehicle, and combat value and mass can be set per team
too; at least two teams; drop in progress lets players enter a game already running; factory vehicles only allows only
the preset vehicles. **A `$server::` switch does what its name says when `TRUE` and the opposite when `FALSE`, and the game behaves so.**
**`$server::AllowMixedTech = TRUE;` lets human vehicles use Cybrid components and Cybrid vehicles
human ones; `FALSE` keeps each to its own**: as the name says, and as the manual's Vehicle Depot page says (it
lists the other side's components "when the Tech Mixing option is utilized"); the stock Cybrids-against-humans config
sets `FALSE` ("no tech mixing", Dynamix's comment on such a map, `CTF_Titanic_Assault.cs`), the other CTF configs
`TRUE` [S]. (The manual's Host Menu sentence, "If this option is enabled, Cybrid vehicles are not allowed to use human
components", reads the other way round.) A dedicated server holds "about twice as many
players" as a hosted one, and a host should set up the vehicles before creating the server: loading vehicles and
components while hosting lags the players [S, Pilot Guide].

**From Dynamix's patch readmes** (1.003 and 1.004) [S; not seen in a run unless said]:
- `$server::TeamDamage = false;` turns off damage between team-mates. In 1.003 team damage is on by default, in 1.004
  off. Set it at the top of the `Server_*.cs` config (dedicated) or the map script (hosted), or in `autoexec.cs` for
  every mission. Retail 1.000 has no such variable [E]; about 200 community scripts set it [C].
- Since 1.003 `allowVehicle(all, false)` acts on every vehicle, cheat vehicles included, so `allowVehicle(all, false);
  allowVehicle(30, true);` allows only Emancipators. Earlier it left the cheat vehicles allowed.
- `disallow.cs` (1.003 readme): "called on the server *after* the mission is setup and after any server scripts are
  called, so that it has the last word on what vehicles are allowed"; by default it disallows the cheat vehicles. No copy
  of it is in any volume or script of the corpus, and no stock script `exec`s it. On a server with nobody joined, a
  loose `disallow.cs` (in the game folder or in `scripts\`) did not run, at the first load or at a mission change
  [R, 1.004 and 1.003r], and not with a player joined and dropped in, nor at the next mission load [R, 1.004 and 1.003r]:
  in these builds the game does not run a `disallow.cs` by itself; a script that wants one `exec`s it, as the community map
  `DM_Prometheus.cs` (sshmaps) does [C].
- 1.004: "All vehicle data is now downloaded from the server". A server admits only 1.004 clients unless
  `$allowOldClients = true;` (stock `console.cs` sets it `false`), which gives up that protection. Cheat commands such
  as `allowWeapon` no longer work from a multiplayer client; the server reaches them with `focusServer()` "for the
  purposes of setting up mods". Known issue: vehicle values are not reset between multiplayer sessions, so a client that
  played a modded 1.004 server can keep some of them on a 1.003 server.
- 1.004: chat wav files longer than 15 seconds are ignored; `ignorePlayer(id, true|false)` blocks a player's chat, with
  the id from `playerList()`.

`allowVehicle` keywords: `all all_tanks all_hercs all_human all_cybrid display`;
`allowWeapon`: `all all_common all_human all_cybrid all_alien all_ammo all_energy all_locking display`, or a weapon id (stock `Server_TDM.cs`: `allowWeapon(all, FALSE);` then `allowWeapon(101, TRUE); //Laser` and one line per weapon) [S];
`allowComponent`: `all all_common all_human all_cybrid all_alien display`. A config can also
define `setAllowedItems()`, which the server calls before each map script [S]. A client cannot
use a vehicle the server disallows, whatever its own `defaultVehicles.cs` says [C].
**Where the calls go, and who has the last word** [S, C]: stock's server configs (`Server_ATR_DM.cs` and the others) call `allowVehicle`, `allowWeapon`, `allowComponent` at the file's top level, once when the server starts; community configs put the same calls in `function setAllowedItems()`, under the comment "These items will be allowed by default -- your mission script can change these by calling allowVehicle, allowComponent, or allowWeapon" (98 server files). Stock `stdlib.cs`'s `loadMission()` calls `setAllowedItems();` just before `exec(<map>.cs)`, so the config's list is set again at every mission and a map's own calls at its top level, run after it, win: ShatteredStar's `MvI_BridgesSS.cs` calls `setRules();` at its top level, which disallows single ids (`allowComponent(845,FALSE); //scap`) and says so in its `setGameInfo` text [C]. The 40 community configs of one form open `setAllowedItems()` with a reset, `exec("defaultVehicles.cs"); allowComponent(all, TRUE); allowWeapon(all, TRUE);`, so no map's list carries into the next mission [C]. Under a stock config nothing in the stock scripts sets the list again between missions (stock `console.cs`'s client branch defines `setAllowedItems()` empty; the stock configs make their calls once, at their top level), so a map's own `allowVehicle(9, true)` is still in force on the next map unless that map or the config sets it again [S, read from the code; not run]: a server that wants each map's list to stand alone uses the resetting `setAllowedItems()` above; stock `multiplayer\defaultVehicles.cs` turns every vehicle off (`allowVehicle( all, false);   // first turn them all off`) and on again one by one, the Flyers among them (`allowVehicle(   9, true );  // Banshee Flyer`, 91 Cybrid Advocate, 93 Consul Bomber), leaving off only single-player, cinematic, pirate and cargo ids (27, 28, 40, 42-44, 50, 51, 60-71, 73, 95, 96, 133-136) [S, the patched `defaultvehicles.cs`]. A server that bans an item for every map puts the ban in `setAllowedItems()`, after that reset, and runs maps that do not allow it again. `setDefaultMissionItems()` is not that place: Dynamix's comment over its empty stock body says "called by the create multiplayer shell to initialize the vehicle, component, and weapon list" (`multiplayerStdLib.cs`), the Create Game screen; stock maps that allow all do it there (`CTF_City_on_the_Edge.cs`: `allowVehicle("all", true); allowComponent("all", true); allowWeapon("all", true);`) [S]. `TRUE`/`FALSE` and `true`/`false` are the same: stock writes `allowComponent(200, TRUE);`, `allowComponent("all", true)` and the keyword bare or quoted (`allowVehicle(all, FALSE);`) [S]. A ban does not reach AI vehicles a script makes: with `allowWeapon()` false for all six of the Olympian's weapons (105, 107, 115; `allowWeapon(display, true)` listed them gone), an AI Olympian made by `newObject()` and one by `loadObject(name, "Olympian.fvh")` kept them (their stored files hold the stock loadout) and hit the target with them, as Pincushion guessed in the tJY thread "OV - Overrun" ("you can ban the Sguns (or anything) for players but the AI (including turrets) will still use them") [R, retail 1.000 server, lab AllowAI; turrets not run]. Nor does a ban reach a player's vehicle that already carries the item: with the Shield Modulator (840) and all three of an Olympian's weapon kinds (105, 107, 115) banned while the player's vehicle was in the field (the `display` lists left all four out), the vehicle kept every component and weapon and went on hitting its target with them (48 hits in the next 10 s); after a mission change to a map that makes the same bans at its top level, the player dropped in again with the same saved vehicle, with no message box, everything fitted and firing [R, retail 1.000 server, 1.003r client, lab AllowCarried]. Not run: whether the vehicle depot refuses a banned item when a player builds or changes a vehicle there. Scripts that keep an item out of the field read what a vehicle carries in `vehicle::onAdd()`: Gen. Raven's Console Stuff, under "Ban Inviso Predators" ("Kills on spawn if they have a Predator with Carlam armor"), walks `getComponentCount(%v)` and `getComponentId(%v,%i)` and for id 926 gives `healobject(%v,-50000);messagebox(%p,"Inviso-Predators are not allowed in this server.");` (as printed there, its `while` loop lacks the `%i++`) [C].

`$CmdLineServer` is true on a dedicated server; server mods test it before doing server-only work.

## 4. Settings files read at start-up [S]

| File | Holds |
|---|---|
| `quickchat.cs` | `function QuickChat1()` … `QuickChat9()`, each one `say(...)` call. The client also calls `InitQuickChat()` if the file defines it, at each join, in the wait room [E; R, 1.003r client] |
| `deathmessages.cs` | `$deathMessage::genericCount`, `generic0…`, `activeCount`, `active0…` (killer `%s` first), `passiveCount`, `passive0…` (victim first) |
| `censor.cs` | `$censor::word0…`, lower case, longest form of a word first. Server admins add `<r`, `<y`, `<s`, `<l`, `<b` here to block formatting tags in chat; `<L#>`/`<R#>` wider than the line crash clients (traced in the exe, not run) |
| `autoexec.cs` | user start-up: runs `defaultPrefs.cs` when it is there, the `$Console::*` settings, and Dynamix's alt camera views, nine lines from `bind( keyboard, make, alt, 1, to, "flybyCamera(5, -6, 40, 2);");` to `bind( keyboard, make, alt, 9, to, "focusCamera(player);");` [S, stock `autoexec.cs`]; community copies add `Console::enable(true);` (][)ull's Player Admin) [C]. A community key bind made with `bindCommand` goes in the player's key map, not here (`client-server.md` 4) |
| `keyMaps\*.cs` | `newActionMap(Herc)` / `editActionMap(Herc)` then `bindAction(keyboard0, make|break, [shift|control|alt,] key, TO, IDACTION_NAME [, value])` |
| `master.cs`, `motd.cs` | `$Inet::Master1…` server lists (`"IP:host:29000"`); `$motd` text. Stock `master.cs` (a loose file in `Scripts`), whole: `$Inet::Master1` to `3` (`"IP:ss1m1.masters.dynamix.com:29000"` ... `ss1m3`), `$inet::IPBroadcast1 = "IP:broadcast:29001";`, `$inet::IPXBroadcast1 = "IPX:broadcast:29001";`, and under `# times here are in ms` `$pref::maxConcurrentPings = 20;`, `pingTimeoutTime = 1500;`, `pingRetryCount = 2;`, `maxConcurrentRequests = 10;`, `requestTimeoutTime = 3000;`, `requestRetryCount = 2;` [S]; a replacement keeps them all (Artimae's 2013 community copy does, with new master addresses [C]). Each time a player joins a non-campaign game the server runs `exec("motd.cs")`, sends `$motd` to that player alone with `say`, then calls `player::onAdd` |
| `defaultVehicles.cs` | `allowVehicle(id, bool)` lines for local games |
| `defaultPrefs.cs` | the Options screen's settings, `$pref::*` then `$IRC::*` assignments in name order, each value in quotes as text (`"0.0"`, `"True"`, `"10"`; the stock presets write them so too), written by the game (stock `stdlib.cs` holds the same as `saveDefaultPrefs()`: `export("$pref::*","defaultPrefs.cs"); export("$IRC::*", "defaultPrefs.cs", true);`; no script calls it [S]); run by `autoexec.cs` at start-up, `if (isFile("defaultPrefs.cs") != "") exec("defaultPrefs.cs");` (`autoexec.cs` is a loose file in the game's `Scripts` folder, not in `scripts.vol`: the retail install and the betas) [S]. Each name matched to its Options label by name only (`gui.strings.cs`, the Pilot Guide's Options pages) [S]: `sceneryDetail`, `vehicleDetail`, `fxDetail`, `autoDetail` the Graphics sliders SCENERY DETAIL, VEHICLE DETAIL, SPECIAL EFFECTS DETAIL, AUTO DETAIL AGGRESSIVENESS (`"0.0"` to `"1.000000"`); `softwareTranslucency` object translucency (software only); `waitForVSync` SYNC WITH MONITOR REFRESH (hardware only); `chatCensor` CENSOR CHAT MESSAGES (the words of `censor.cs`, cut from incoming chat); `backturnReversed` INVERT REVERSE TURN; `packetRate` PACKET RATE (4-15 a second, 10 by default); `PromptToRecord` and `RecordTimeOut` (minutes, 0 for no limit) the Recordings option; `Display::gammaValue` GAMMA; `CDAudioOn`, `CDAudioVolume`, `2DAudioVolume`, `3DAudioVolume`, `playShellMusic` the sound settings; `SoundSystem` None, Direct Sound or Direct Sound 3D (`useDSound`, `useDSound3D`, `useAureal3D`, `useLive3D` beside it, by their names the sound drivers); `GWC::SIM_WINDOWED_DEVICE`, `SIM_FS_DEVICE`, `SIM_IS_FULLSCREEN`, `SIM_FS_WIDTH`, `SIM_FS_HEIGHT` the display settings; `OpenGL::*`, `mipcap`, `3DCardType` have no Options label. Stock `console.cs` sets `$pref::canvasCursorTrapped=false;` on a command-line server (with the console on) [S]. A client script can set any of them in `autoexec.cs` below that `exec` (the later line wins). A stock mission changes one in play: in its cinematic, when scenery detail is under 0.3 and effects detail 0.91 or more, `CA4.cs` sets `$pref::fxDetail   = 0.8;` and puts the player's value back 20 s later (`$fxDetail = $pref::fxDetail;` first, then `schedule( "$pref::fxDetail = $fxDetail;", 20.0);`) [S]. SCENERY DETAIL is the detail of the terrain as well, and the setting that moved a client's frame rate most (section 9, "Sensorable"). `GWC::SIM_FS_DEVICE` written as `"Glide"` or `"Software"` into `defaultPrefs.cs` before the start changed the device the game drew with; set by a script at the main menu, before a join, it changed nothing [R, retail 1.000 client] (the scripts that switch the device also call `setFullscreenDevice()`: `client-server.md`, section 5) |
| `playerPrefs.cs` | the player's `$client::*` values in name order, written by the game (the exe holds `export("$client::*","playerPrefs.cs");` [E]; no stock script writes it): `$client::Name`, `SquadName`, `Team`, `Vehicle` (a vehicle file, `"Myrmidon2.veh"`), `InputConfig` (`"Keyboard_Mouse.cs"`), `ConnectionType`, `ConnectTo` (`"IP:<addr>:<port>"`), `$client::autoDrop` first when set [R] (names are not case-sensitive, SKILL.md 1.1: `$Client::Camera` and `$client::Name` are written side by side), and the column widths of the game's lists, `$client::GFLServerList0` ... (with `...Pos0`, `...Sort`, `...SortInc` in a later form); no `$pref::` value (the two installers that ship one: ATR 2's `Starsiege/playerPrefs.cs`, Nightfall 1.1's [C]). Run by stock `stdlib.cs`'s `loadPlayerPref()`, `if( isFile("playerPrefs.cs")) exec( "playerPrefs.cs" );`, at each entry to the vehicle bay [S, R] |
| `ircdefaults.cs`, `datIRC.cs` | the Internet Chat (IRC) client's settings, all client side: no map, server or mod script of the corpus reads or sets a `$IRC::` value [S, C]. `ircdefaults.cs` (in `scripts.vol`, `// Default IRC values`) sets `$IRC::Server = "";`, `$IRC::ServerPort = 6667;`, `$IRC::NickName = "";`, `$IRC::RealName = "Starsiege Player";` (the German disc `"Starsiege-Spieler"`, the French `"Joueur de Starsiege"`), `$IRC::AutoReconnect = true;`, `$IRC::ShowJoinLeave = true;` [S]; no script execs it: the exe runs it only on a start with no `defaultPrefs.cs` (the first start, or after the file was deleted), before the detail preset (next row), and from the Options screen's DEFAULT button [E, retail 1.000]. `datIRC.cs`, the last `exec` of stock `datload.cs` (after `autoexec.cs`), defines the preset channels as data blocks, `IRCChannel channel1` ... `channel6`, each with `name` and `topic`: `#Starsiege`, `#Starsiege-Beginners`, `#Starsiege-Multiplayer`, `#Starsiege-Squads`, `#Starsiege-Tactics`, `#Starsiege-Troubleshooting` [S]; every `IRCChannel` block of the corpus is named `channel` and a number, 1 to 7 [S, C]. The game writes every `$IRC::` value into `defaultPrefs.cs` (the row above); copies it wrote (Nightfall 1.1's, an install's) also hold `$IRC::MsgHistory "50"`, `$IRC::OnInSim "True"`, `$IRC::Server1 "irc.dynamix.com"`, `$IRC::Port1 "6667"`: the CHAT SERVER LIST, numbered from 1 (the exe holds `$IRC::Server%d` and `$IRC::Port%d`, read by the connect box's server list and the Options screen, written when the Options screen is left [E, retail 1.000]; stock `gui.strings.cs` names the defaults `IDSTR_DEFAULT_IRC_SERVER` `"irc.dynamix.com"`, `IDSTR_DEFAULT_IRC_PORT` `"6667"`, `IDSTR_DEFAULT_IRC_SERVER2` `"irc.won.net"`) [C]. Each matched to its label by name only (`gui.strings.cs`; the Pilot Guide's Chat page and its Internet Chat connect screen) [S]: `NickName` NICKNAME:, `RealName` REAL NAME: (the name shown at a channel's join and leave and to `/whois`), `AutoReconnect` AUTOMATICALLY RECONNECT:, `ShowJoinLeave` the connect box's "show join/leave messages", `Server` and `ServerPort` the server picked in the connect box's list (irc.dynamix.com:6667 is always in it; the Pilot Guide: it "may not be modified or removed"), `OnInSim` the Chat page's DISCONNECT FOR NETWORK GAME: (`IDSTR_DISCONNECT_IN_SIM`): true is No, stay connected; false is Yes: the host and join screens disconnect the chat when a game starts only if it is false [E, retail 1.000], `MsgHistory` no label. The exe also reads `$IRC::LogFile`, `$IRC::UseLogFile`, `$IRC::censorChannel` and sets `$IRC::InviteChannel`, `$IRC::InvitePerson` when the player is invited [E]; no script of the corpus names them. A community `master.cs` (Artimae's 2013 update) adds a seventh channel, `IRCChannel channel7{ name = "#wtc"; topic = "Connect to the new IRC channel."; };`, and sets `$IRC::Server1 = "irc.dynamix.com";`, `$IRC::Server2 = "irc.freenode.net";`, `$IRC::NickName = $client::name;` (its comment: "Name you currently use in game is automatically set as your IRC Nickname") [C]. Stock `console.cs` runs `exec( "master.cs" );` (line 182) before `exec( "datLoad.cs" );` (line 190), whose `autoexec.cs` runs `defaultPrefs.cs` and whose last line is `datIRC.cs` [S]: a `$IRC::` value `defaultPrefs.cs` also holds replaces `master.cs`'s (the later line wins), and `channel7` stands beside `datIRC.cs`'s six (another name). Pre-release discs: the Players Council beta of 7 Oct 1998 sets `$IRC::server = "198.74.38.222";` in `console.cs`; that of 28 Oct 1998 `$IRC::Server = "us.undernet.org";` and `$IRC::PresetChannels = "#starsiege;";` in `IRCDefaults.cs` [S, pre-release] |
| `prefs133.cs` … `prefs333.cs` | seven stock presets of the four detail sliders (scenery, vehicle and effects `"0.0"` in 133 and 166, then `0.45`, `0.59`, `0.69`, `0.85`, `0.95`; `autoDetail` `0.0` to `0.3`) and the same other options (`packetRate` `"10"`, `RecordTimeOut` `"0"`, the volumes); no script runs them [S]. The Pilot Guide: "Starsiege auto-detects your system capabilities the first time you run the game and sets your initial defaults accordingly" [S]; the exe does it [E, retail 1.000]: only on a start with no `defaultPrefs.cs` it measures the processor's clock in MHz (500 ms; one with no clock counter counts as 166), runs `exec("IRCDefaults.cs");`, then the preset, then `saveDefaultPrefs();`: up to 140 MHz `prefs133`, 172 `prefs166`, 210 `prefs200`, 240 `prefs233`, 280 `prefs266`, 310 `prefs300`, 450 `prefs333`; above 450 MHz retail 1.000 runs `exec(prefs0);`, a file the game does not ship, so the sliders keep the exe's own values (not yet seen in a game run). The Options screen's DEFAULT button measures again and runs `exec("Prefs%i.cs");` and `exec("IRCDefaults.cs");` [E, retail 1.000]. A player's own `defaultPrefs.cs` is therefore never replaced by a preset at a start |

## 5. Stock library helpers [S]

Available after `exec("multiplayerStdLib.cs")` (which builds on the mission library):

| Function | Use |
|---|---|
| `randomTransport(%obj, %x1, %y1, %x2, %y2)` | teleport to a random spot in the rectangle, with sound and fade: `setPosition()` 1 s later at `getTerrainHeight(%x, %y) + 60` (its comment and Dynamix's `STDLIBIN.DOC`, "Multiplayer Standard Library" (Ryan R. Phay, 1999-04-23, on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`) say 40 m; the code adds 60, and the code is what runs) [S] |
| `warp(%obj1, %obj2)` | move obj1 to obj2's position |
| `withinDistance(%obj1, %obj2, %distance)` | true/false |
| `blast(%exploder, %range, %damage [, %exclude])` | damage players' vehicles within `%range` of an object, falling off with distance (linear to 0 at `%range`); vehicles only (use `damageArea` for structures); it calls `resetLastHitBy()` before each `damageObject()`, so a vehicle it destroys has no `%destroyer` [S] |
| `dropMeteor(%type, %rate, %count, %xHigh1, %yHigh1, %xHigh2, %yHigh2, %xLow1, %yLow1, %xLow2, %yLow2)`, `bigExplosion(%this)` | effects. `dropMeteor`'s `%type`, in Dynamix's comment above it [S]: `focalStart` (meteorites start from one point), `focalEnd` (they hit one point), `vertical` (they fall straight down inside the box), anything else (random start and end inside the two boxes); `%rate` is the seconds before the next meteorite (negative: 0 to that many seconds, at random), `%count` how many fall. The code tests the words `"focus"` (start and end at `%xHigh1, %yHigh1`: in no comment or document), `"focalStart"`, `"focalEnd"` and `"vertical"`; the comment's examples write `"verticle"` and `"focalend"`, and `"verticle"` is none of the code's words, so it takes the random path (every `dropMeteor()` of the corpus tests the same words; `Playin'_God.cs` calls it with `"verticle"`). The next meteorite is scheduled while `%count` is not 0, so a count below 0 never ends the shower. The first falls at the call; with `"vertical"` each falls at a random point of the second (landing) box, which is the first box when the second is left out or all 0. Each one is `dropPod()` of the shape `MissionGroup\meteorite` from z 1800 to the ground, and `blast()` of 120 m and 7000 at its landing (the distance / 400 s later): the map supplies that shape (stock `DM_Impact.mis` holds a StaticShape `MissionGroup/Meteorite`; `DM_Impact.cs` calls `dropMeteor("default", -40, -1, ...)`) [S]. With a count below 0 it never stops by itself and the library has no call to stop it (stock `DM_Impact.cs` uses -1); a dedicated server drops pending schedules at a mission change (`servers-and-lifecycle.md`) [S] |
| `timeDifference(%t1, %t2)` | "1 minute, 32 seconds" text |
| `getFullPath(%object)` | `MissionGroup\...\name` |
| `antiTeamKill(%offender)` | stock team-kill penalty |
| team-hit penalty (`vehicle::onAttacked` in `multiplayerStdLib.cs`) | off by default; turn it on with `$enableTeamHittingPenalty = true;` (team play only). Each hit on a team-mate adds `$teamHitPenalty` (7) offence points, at most once per `$probeFrequency` (1.5 s); at `$allowableOffenses` (10) the library calls the engine's `violate(%attacker)` (its comment: the Herc shut down, reactor, shields and ammo drained, probation for a time) and tells the player. The library's comment names the switch `$teamHittingPenalty`, which nothing reads: two community maps set that one, with no effect; a map that defines its own `vehicle::onAttacked` loses the penalty [S] |
| `Zen::onEnter(%trigger, %obj, %message, %isReady, %countdown)`, `Zen::work(%trigger, %obj, %healRate, %ammoRate, %reset, %shutdown)`, `Zen::onLeave(%trigger, %obj)` | heal/reload pad logic; triggers with script class `ZenHeal`, `ZenAmmo`, `ZenAll` are already wired. So are twelve pads with a power generator: `<Color>Heal`, `<Color>Ammo`, `<Color>Zen` for `Yellow`, `Blue`, `Red`, `Purple` (`YellowHeal::trigger::onEnter` ... `PurpleZen::structure::onDestroyed`). Give the trigger that script class; give a structure (the generator) the same script class, and when it is destroyed `bigExplosion()` plays and that colour's rate is divided: `$<color>HealRate` (200) by `$damagedHealDenominator` (2), `$<color>AmmoRate` (25) by `$damagedAmmoDenominator` (5), `$<color>ZenHealRate` (1000) and `$<color>ZenAmmoRate` (40) by the same two; ammo pads wait `$padWaitTime` (40), Zen pads `$zenWaitTime` (70) [S]. Dynamix's set-up, in Dynamix's `STDLIBIN.DOC`, "Multiplayer Standard Library" (Ryan R. Phay, 1999-04-23, on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`): the pad shape from the stock levels (heal: a red cross; ammo: a bullseye; Zen: the Starsiege bitmap), a trigger at the same place, 40 40 40, collisions with projectiles off, contact rate 1 (Zen), 0.25 (Heal), 2 (Ammo); generators named `<Color>ZenGenerator` and so on, short name `IDMULT_ZEN_POWER`, `IDMULT_HEAL_POWER` or `IDMULT_AMMO_POWER`, sustainable damage 25,000; one script class per trigger in a level (in the code each colour's rate is one `$global`, shared by every trigger of that class); the colour is not a team's: any player can use any pad [S]. An object has one script class, so a generator given another class for a game mode's own handlers is no longer linked to its pad: Overrun's base generators, given class `target`, lost the stock rate cut (`OVStdLib.cs` 3.5's `target::structure::onDestroyed` divides no rate; Orogogus, tJY forum, 2000) [S, C] |
| `desertSounds()`, `iceSounds()`, `marsSounds()`, `moonSounds()`, `mercurySounds()`, `venusSounds()`, `europaSounds()`, `titanSounds()`, `plutoSounds()`, `temperateSounds()`, `windSounds()`, `stormSounds()` | ambient sound sets |
| `checkDistance(%obj1, %obj2, %distance, %callback, %time)` | polling helper: calls `%callback()` whenever the two are within `%distance`; it never stops by itself. In a run it and `checkBoundary(enter, …)` called back at every 5 s check while the objects stayed in range (12 calls in 60 s), and a second `checkDistance` with the same callback doubled the calls [R, 1.004 and 1.000]: the callback must guard itself with a flag |
| `missionLog(...)` | logging; writes only when `$missionLogFile` names a file [C] |
| `getPlayerScore(%p)`, `getTeamScore(%t)`, `initScoreBoard()`, `setRules()`, `teamToColor(%team)` | defined by the game-type library |

### Capture the flag (`CTFstdLib.cs`) [S]

A CTF map needs, per team colour (`yellow`, `blue`, `red`, `purple`): a group
`MissionGroup\<color>Base` holding a shape `<color>Flag` and, optionally, a nav marker `NavPoint`,
and a trigger whose script class is `<color>FlagTrigger`. Settings come from the map script:
`$flagTime` (seconds a carrier may hold a flag; 0 = no limit), `$maxFlagCount` (captures to win),
`$flagValue`, `$carrierValue`, `$killPoints`, `$deathPoints`.

- State is kept in `dataStore(0, key, …)` on object 0: `<color>FlagCount` (1 = the flag is **not**
  at its base), `<color>FlagCarried`, `<color>FlagsCollected`, `<color>CarriersKilled`, and
  `<team>Count` (players alive on a team; the key is the team *name*). The carrier holds
  `dataStore(vehicle, "hasFlag", color)`. Per-player tallies are fields on the player number:
  `%player.flagsCollected`, `.carriersKilled`, `.genericKills`.
- A flag is shown at its base only while that team has a living player: `vehicle::onAdd`
  counts the player in and calls `setFlag(team, true)`; `vehicle::onDestroyed` counts them out
  and hides the flag when the team is empty.
- Entering a flag trigger: an enemy with no flag **steals** it (`checkFlagStolen`: hides the
  base flag, `setVehicleSpecialIdentity(vehicle, true, color)` glow, a HUD timer of `$flagTime`
  and a `carrierDeath` schedule, selects the thief's home `NavPoint` for them); a team member
  who carries an enemy flag **captures** it at their own trigger, but only while their own flag
  is home (`checkFlagRetrieved`). Reaching `$maxFlagCount` calls `winEvent(team)`: a message box,
  a fade to the team colour after 5 s, `missionEndConditionMet()` after 10 s, and
  `$scoringFreeze = true`.
- A carrier who dies or whose time runs out drops the flag: it goes straight back to its base
  (there is no dropped flag in the world). Killing a carrier scores `CarriersKilled` for the
  flag's own team.
- A map that overrides `vehicle::onAdd` or `vehicle::onDestroyed` must call the same bookkeeping
  (`adjTeamCount`, `setFlag`, `playerDropsFlag`), or flags vanish or never return.
- Stock bug: `initFlagTrigger` stores `dataStore(0, %flagsCollected, 0)` with an unset local (the
  key variable is `%flagsCollectedKey`), so the per-colour capture count is not reset there;
  `initGlobalVars()` resets it at mission start anyway.

## 6. Vehicle ids [S]

For `allowVehicle` and `newObject(name, Class, id)`:

| Ids | Vehicles |
|---|---|
| 1–8 | Herc/Tank (Terran): 1 Apocalypse, 2 Minotaur, 3 Gorgon, 4 Talon, 5 Basilisk, 6 Paladin (Tank), 7 Myrmidon (Tank), 8 Disrupter (Tank) |
| 10–17 | the Knight versions in the same order |
| 20–26, 29 | Cybrid: 20 Seeker, 21 Goad, 22 Shepherd, 23 Adjudicator, 24 Executioner, 25 Bolo (Tank), 26 Recluse (Tank), 29 Prometheus |
| 27, 28 | Platinum Guard Adjudicator / Executioner (single-player versions) |
| 30–33 | Rebel: 30 Emancipator, 31 Avenger (Tank), 32 Dreadlock (Tank), 33 Olympian |
| 35–39 | Metagen Seeker, Goad, Shepherd, Adjudicator, Executioner |
| 40–45 | 40 Harabec's Apocalypse, 41 Predator (Tank), 42 Caanan's Basilisk, 43/44 cinematic Apocalypse/Basilisk, 45 Super Predator (Tank) |
| 50–56 | 50 Pirate Apocalypse, 51 Outrider Dreadlock, 52 Pirate Emancipator, 55/56 Platinum Adjudicator/Executioner (selectable) |
| 9, 18, 19, 91–93, 110, 111, 130–132 | Flyers: 9 Banshee, 18 Cargo Ship, 19 Escape Ship, 91 Advocate, 92 Cybrid Dropship, 93 Consul Bomber, 110 Knight's Banshee, 111 Knight's Dropship, 130 Terran Dropship, 131 Draco Bomber, 132 Conveyor |
| 60–73, 94–96, 134–136 | Drones (class `Tank`) |
| 90, 133, 137, 138, 150 | Tanks: 90 Cybrid Artillery, 133 Nike, 137 Rebel Artillery, 138 Pouncer bike, 150 Magic Bus |

The authoritative list is `datVehicle.cs`: `buildHerc(id, …)`, `buildTank`, `buildFlyer`,
`buildDrone`. A class that does not match the id ends the server with no message (`Tank, 1`; `Flyer, 1`; a Herc with id
25, a Tank's; ids 0, -1, 999) [C; R, 1.003r and 1.000, lab 2026-11-21]; `newObject(n, Drone, 65)` returns 0.

**A player in a Flyer** [C; R, 1.000 server, 1.003r client]: Flyers were never fully made playable by Dynamix;
the community has worked to make them as playable as the other vehicles, with limited success. The community's way is `enableFlyers.cs` (MIB Flyer
Expansion Pack 2.0; the same code in Com. Sentinal's SentMod), run "at the top of your map's script" or from the console: it
calls `allowVehicle` for the eleven flyer ids between `focusserver();` and `focusclient();`, defines
`function vehicle::onAdd(%vehicleId) { order(%vehicleId, guard, 0); }` under the comment "Let flyers take-off on
spawn" (it replaces the chain's `vehicle::onAdd()`, and it orders every vehicle that is added, not only flyers), and
reloads every player's Banshee, Knight's Banshee or Advocate every 5 s (`reloadObject(%vehicleId, 99999)` in a
`schedule`d `autoReload()`; the copy in the M.I.B. Map Pack 6-1 reloads every player's vehicle, with no
`isFlyer()` test; `isFlyer(%vehicleId)` in `enableFlyers.cs` returns true when `getVehicleName(%vehicleId)` reads `Banshee`, `Knight's Banshee` or `Advocate`) [C]. In a run with `allowVehicle(9, true);` at the top level of the map's
script (no `focusserver()`, on a dedicated server) and that `vehicle::onAdd()`, a player flew a Banshee
(`getVehicleName()` read `Banshee`): it climbed from the ground (100) to about 197 within 4 s and flew on north at about 25 m/s, also after
the client posted speed 0 and stop [R, 1.000 server, 1.003r client]; the file's own comments give each part its job: "Let flyers take-off on
spawn" over the `guard, 0` order, "Auto-reload for the flyers" over `autoReload()`; a map that lets players fly copies both [C]. A client that hosted a game (retail 1.000) after its start-up script had defined a Flyer (`buildFlyer(47, file)`, the stock Banshee's data) and a Herc 46 and allowed both (`allowVehicle(47, true)`) printed no error; the vehicle lab's STANDARD list showed no Banshee [R, 1.000 client hosting]: that list comes from the `.fvh` files in `Vehicles\` (the data skill, "Adding or changing a vehicle"). A vehicle file whose Banshee had no computer was refused in the wait room with "THIS
VEHICLE IS UNPILOTABLE BECAUSE IT DOES NOT HAVE A COMPUTER." and nothing dropped [R]; the same file with computer 801 in that mount flew (the Banshee above) [R, 1.000 server, 1.003r client]: the file was built from stock `HA1.mis`'s Banshee record, as no stock or community loadout file of a Flyer is known; the stock Banshee 9 itself gives its computer mount nothing (`defaultMountables( 100, 200, 0, 926 )`, stock `datFlyer_tr_bans.cs`: the data skill, weapon ids) [S]; stock `gui.strings.cs` has the
same text for a missing reactor and a missing engine (`IDSTR_MISSING_REACTOR`, `_ENGINE`, `_COMPUTER`) [S]. Once in
three runs of the same armed Banshee the server ended (exit code 0xC0000005) as the player pressed JOIN GAME [R, retail 1.000
server, 1.003r client: one end in three runs, one in four, and one in three under a fault monitor, which caught a read of
address 0 inside the exe; cause not known]. Its two weapons (ids 10 and 11) are bombs that no stock mission or multiplayer map uses, only partly
implemented (data skill, weapon ids) (stock `datProjectile.cs`: "launched with zero
velocity and accelerate only due to gravity") [S]; one shot posted by the client took each weapon panel's count from 5
to 4, the run without the shot stayed at 5 [R, 1.000 server, 1.003r client]; how long after the post the count fell was
not measured closer than a few seconds. No bomb was seen fall, from the cockpit or from the outside view (Ctrl+O, `IDACTION_ORBIT_CAMERA`,
as stock `keyMaps\EarthSiege2.cs` binds it) [R; S]. The drop reaches the ground and hits all the same: released by a player's Banshee about 98 m up, the first `vehicle::onAttacked` on a held vehicle below came 4.4 and 4.5 s later; a Herc 33 took 12 calls naming the Banshee and lost no armor (`dumpDamage` 100% before and after, every part), a Talon with no shield took 20 and was destroyed (`KILL: 2049 2048`); the same flight without the shot hit nothing. Where it came down differed between the two runs: 125 m ahead along the Banshee's motion in one, at the release point in the other; what decides it is not known [R, retail 1.000 server, 1.003r client, one run each].

## 7. The order scripts load in [S]

Read from the stock scripts themselves (`console.cs`, `datLoad.cs`, `stdlib.cs`, `server.cs`) and matched against
`console.log` of a real session [R, 1.004]. Everything a map script can call was loaded by this chain.

1. **Start-up.** The exe runs `exec("console.cs");` (the only script it names itself). `console.cs` then, in order:
   - reads the command line (`$cargv1`: `-me` mission editor, `-s <prefs file>` dedicated server, `+connect <address>`);
   - `$cargc` is the count of command-line words, the exe's name included (`console.cs`: `if ($cargc > 2)` before reading `$cargv1`, `$cargv2`, `$cargc == 4` for a password); `-s` sets `$CmdLineServer = true;` and `$CmdLineServerPrefs`, `+connect` `$CmdLineJoin = true;`, `$CmdLineJoinAddr`, `$CmdLineJoinPassword`, which the main menu reads [E]; with no `-s` (and no `dbstarsiege.ilc` or `rbstarsiege.ilc` file) it runs `verifyCDRomInDrive();` and sets `$playOldRecording = true;` [S];
   - `3DHardwareCard.cs`, `keyboardSetup.cs`;
   - the string tables: `editor.strings.cs`, `darkstar.strings.cs`, `gui.strings.cs`, `addendum.strings.cs`, `esf.strings.cs`,
     `commonEditor.strings.cs`, `mission.strings.cs`, `sim.strings.cs`, `itag.strings.cs`, `sfx.strings.cs`,
     `action.strings.cs`, `multiplayer.strings.cs` (this is where every `IDSTR_...` tag comes from);
   - `show.cs`, `deathMessages.cs`, `censor.cs`, `squadActions.cs`, `cdAudioTracks.cs`, `nocd.cs`;
   - `exec(repath);` (sets `$basePath`, the folders searched for files; when `$CDROM_drive`, set by `getCDRomDrive();` earlier in `console.cs`, is not empty it adds the CD's `data\\movies`, `faces`, `logos`, `sounds`); `nocd.cs`'s `noCD3()` and `noCD4()` set `$Gui::MainMenuTab` to `142003` (`IDMMT_SP`, "single-player") or `142002` (`IDMMT_MP`, "multi-player", `gui.strings.cs`) before loading the main menu, which then opens on that tab [S];
   - **`exec(stdlib);`**: `stdlib.cs` is loaded once, here, and stays for the whole session. It holds `loadMission()`,
     which loads **every** mission, plus `kick`, `guiLoad`, `loadPlayerPref`, `loadServerPref`, the editor helpers;
   - the canvas, `sound.cs`, `quickchat.cs` (not on a dedicated server); the volumes (`patch.vol` if present, `Darkstar.vol`,
     `Editor.vol`, `gameObjects.vol`, `shell.vol`); the splash screen; `master.cs`;
   - **`exec("datLoad.cs");`** which runs the data scripts (`datProjectile`, `datWeapon`, `datTurret`, `datSensor`, `datReactor`,
     `datShield`, `datEngine`, `datIntMounts`, `datArmor`, `datVehicle`, which execs each `datHerc_*`, `datTank_*`, ... file),
     then **`exec("autoexec.cs");`** (the user's configuration file; it execs `defaultPrefs.cs`), then `datFormation.cs`, `datIRC.cs`;
   - then either the dedicated server branch (`exec(<prefs file>)`, `exec("server.cs")`) or the client branch
     (`easyCamera.cs`, `actionTable.cs`, the client delegate, and an empty `function setAllowedItems() {}`).
   - What a map then finds in the engine's own `$` names: on a retail 1.000 dedicated server, 197 names the exe reads and
     no script sets, echoed at a map file's top level and in `onMissionLoad`: 172 empty, 17 holding what the folder's
     `defaultPrefs.cs` (written by the game) sets, 8 set by the exe itself (`$OpenGL::ET`, `FogEnd`, `FogStart`, `HSL`,
     `LMDL`, `TexDL` `0`; `$pref::OpenGL::DontBuildMipMaps` `True`, `$pref::OpenGL::NoMipmapping` `False`). Switches such
     as `$client::autoDrop`, `$server::dynamix`, `$server::wonnet` read empty: a script does not learn an engine default
     by reading the name; it sets the value it wants [R, 1.000 server, nobody joined; a client's start-up values not run].
2. **Create Game screen:** `defaultVehicles.cs`, `serverPrefs.cs`, `playerPrefs.cs`; picking a map clears `$server::*`, blanks
   `setDefaultMissionItems` / `setDefaultMissionOptions`, execs `<map>.cs` once (so the map's top-level code and its library
   `exec`s run here already), then calls those two functions.
3. **Starting the mission:** `loadMission($server::Mission)` (from the Create Game screen, or from `server.cs` on a dedicated
   server after `newServer(); focusServer(); initializeServer();` and the network delegate). `loadMission` in `stdlib.cs`:
   deletes `MissionGroup` and `MissionCleanup` and the previous map's `vehicle::`, `structure::`, `turret::`, `trigger::`
   callbacks; `exec("missionStdLib.cs")` (default pilots, default callbacks, helpers; it execs `squadActions.cs`);
   `setAllowedItems()`; **`exec(<map>.cs)`** (again), which execs `multiplayerStdLib.cs` and `DMstdLib.cs` or `CTFstdLib.cs`
   (or its own libraries); `loadObject("MissionGroup", <map>.mis)`; `onMissionPreLoad()`; `initScoreBoard()`; `onMissionLoad()`.
4. **Players:** a join runs `motd.cs` and `player::onAdd`; `onMissionStart()` runs when the first player enters the sim from
   the wait room; `vehicle::onAdd` for each vehicle that appears.

So later definitions replace earlier ones in this order: `stdlib.cs` < `missionStdLib.cs` < `multiplayerStdLib.cs` <
`DMstdLib.cs` / `CTFstdLib.cs` < the map's own functions (a map `exec`s its libraries first, then defines its own).

### What the server does when it loads a map [S]

The stock `loadMission()` runs these steps in order, and a map script has to fit them:

1. Deletes the old `MissionGroup`, then **deletes every `vehicle::`, `structure::`, `turret::`
   and `trigger::` callback** (plain, and with an object's name or a class in front) and `onSPClientInit`. Other functions and all
   globals stay. A dedicated server also cancels every pending `schedule()`.
2. `exec("missionStdLib.cs")`: default callbacks, ambient sounds, nav and logging helpers.
3. `setAllowedItems();` then `exec("<Map>.cs")`. **The map's objects do not exist yet**, so
   top-level code must not call `getObjectId` or touch `MissionGroup`; do that in `onMissionLoad`
   or `onMissionStart`.
4. Loads the `.mis` (each object's `onAdd` callback fires now), then calls `onMissionPreLoad()`,
   resets scores, `initScoreBoard()`, and finally `onMissionLoad()`.
5. A join runs `motd.cs` and `player::onAdd`; the engine calls `onMissionStart()` "when the first player enters
   the sim (from the wait room)" (stock `missionStdLib.cs` comment), and `vehicle::onAdd` for each vehicle that appears.
   Seen with one client, the same on 1.003r and 1.000 [R]: `onMissionLoad`; `player::onAdd` at the join; `onMissionStart`
   then the player's `vehicle::onAdd` in one tick at JOIN GAME; at the leave `player::onRemove`, then
   `vehicle::onDestroyed` with the vehicle as its own destroyer; `onMissionEnd`.

**A loose file beats a volume** [R: a loose `console.cs` in the launch
   folder ran in place of the one in `scripts.vol`, and `console.log` started at the first script. Dynamix's Mission
   Editor readme says the same: "Starsiege will only use the volumized version if there is not one extracted" [S].]

## 8. Pilots: the script side [R]

What each field makes the AI do, Dynamix's ten default pilots with their values, and how a vehicle with no pilot
behaves are in the skill `starsiege-ai-pilots`. Here: the block as a script writes it, and what `setPilotId` does with
an id.

A `Pilot` data block, as map scripts write it [S]:

```
Pilot Sentry
{
   id = 28;                  // unique per pilot; 28 or more for a block of your own (below)
   name = "Sentry";          // shown when the AI is targeted; may be left out
   skill = 0.9;              // what the ten numbers do: starsiege-ai-pilots, section 1
   accuracy = 1.0;
   aggressiveness = 0.6;
   activateDist = 600.0;     // metres
   deactivateBuff = 300.0;   // metres
   targetFreq = 2.0;         // the ...Freq values are seconds
   trackFreq = 0.0;
   fireFreq = 0.3;
   LOSFreq = 0.4;
   orderFreq = 2.0;
};
```

Dynamix's own list of a `Pilot` block's fields, each with its type and unit, is the comment block that opens the stock
pilot files `datPilot_hu.cs` and `datPilot_cy.cs` [S]. The stock scripts never call `setPilotId()` (0 of 278 files): a
vehicle placed in the mission editor carries its pilot id in the `.mis` [S; the saved id E]; `setPilotId()` is for
vehicles a script makes or wants changed (329 community scripts) [C].

A block may also stand inside a function; it is then made each time that function runs. Rock's Turkey Shoot
(`RocksTurkeys.cs`) defines its two blocks, `Pilot Turkey` (id 33) and `Pilot Farmer` (34), in the function it
runs at the start of every mission, before it makes the vehicles that use them [C]. A field's value may be a `$global`, read when the block is made: `WAR_AI_ShakeUp.cs` (in the starsparkle2
pack; "mods here by dolf kooz") makes its `Pilot Special` (id 33) again inside the function that clones a player's
vehicle, with `name = $assasinName;` after `$assasinName = "Evil " @ getHUDName( %playerVeh );`, under the comment
"this gets the name to work, dunno how to display it on the HUD by default / it only displays after scanning" [C].

**What a Pilot block is to a script** [R, 1.004, 1.000 and 1.003r]. Its bare name (the word after `Pilot`, `ClaudeP`
below) is no object with an id: `isObject(ClaudeP)` is False and `getObjectId(ClaudeP)` empty. Yet the bare name
before a dot reaches the block's fields, to read and to write:

- `ClaudeP.name`, `ClaudeP.id`, `ClaudeP.skill` read what the block holds (the case of the name does not matter;
  `%n.name` with `%n` holding the text `ClaudeP` reads the same); a field the block did not set reads empty.
- A written `name` shows at once in `getHUDName()` of every vehicle on that pilot, whether written before or after
  `setPilotId()`, with no new `setPilotId()`. Community scripts use this to name a pilot after a player:
  `Elite1.name = getName(%scanner) @ "'s Clone"; setPilotId($herc1, 38);` (Gen. Raven, `AI_Generator.cs`), the same in
  Com. Sentinal's `SS_Millionaire.cs` [C]. That run read `getHUDName()` on the server with nobody joined: two
  vehicles given the block before and after its `name` was changed both read the later name. Orogogus's tutorial
  (*Starsiege Scripting Tutorial: AIs*, 2000) says the opposite: "Once setPilot() is run on an AI
  unit, however, the properties stick to it, and stay put even if the pilot profile is changed", so one block makes
  several pilots (his Wingman script names each player's clone `"Mecha-" @ getHudName(%vehicleId)`) [C]. On a joined
  client of the same team the HUD showed each vehicle by the name the block held when the client received the vehicle
  (at its join, or when a later vehicle was made), and a rename in play changed no label already shown, while the
  server's `getHUDName()` followed every rename: two vehicles given the block as "First" and "Second" both showed
  "Second" (the name at the join), one made after the rename to "Third" showed "Third" [R, retail 1.000 server and
  client, one run; not run: a client that joins after the rename]. So the name "sticks" on the client, though as the
  name at the client's receipt, not at `setPilotId()`.
- The fields are those of Dynamix's list (the comment that opens `datPilot_hu.cs`): the twelve a multiplayer block
  sets, and the campaign's `callsign`, `headMedia`, `race`, `personality`, `soundVolName`, the voice lines `CR1` …
  `DC1` and the rest [S]; in the stock blocks each voice line holds a `.wav` file name in the volume `soundVolName` names (`CR1 = "sm_Jaguar_CR1.wav";`, `datpilot_hu.cs`) [S]. A campaign field holds text a script can use: Orogogus's wingman script (tJY forum, "Notes
  on AI profiles", 2000) sets `CR1 = "My honor is to obey";` in its `Pilot Spirit` block and reads it back as
  `%wingmanName.CR1`, `%wingmanName` holding `getHudName(%wingman)` (so the block's bare name and its `name` are the
  same word, `Spirit`) [C]. A name not on the list cannot be added: `ClaudeP.mine = 5;` stores nothing, and reading it
  gives `False` with the console line `object: "ClaudeP" does not have a field: "mine"` [R, 1.004, 1.000 and 1.003r;
  the run read `name`, `id`, `skill` and `mine`, no campaign field]. A float read back may show its rounding: 0.9
  written reads `0.899998` on 1.004 and 1.003r (`0.9` on 1.000).
- The block exists from the moment its definition runs: in a function, only after that function has run (before it,
  `ClaudeP.name` gives `False` and `Could not locate object: ClaudeP`). It is gone at the next mission load unless it
  is made again: a block made in a function that ran in mission 1 only read `False` in mission 2, and its id then
  left a vehicle its own name.
- **Two blocks on one id: the first defined is the pilot.** A later block on the same id is made (its own fields
  read back by its bare name) but no vehicle takes it, whether `setPilotId()` ran before or after it was made; a name
  written on it shows nowhere. This is why a map's block on 16-24 does not name the pilot: stock `missionStdLib.cs`
  defines those ids first.

**setPilotId in the game** [R, 1.003r and 1.000]: it has no return value; the console prints that as `False` [E, R],
so do not test it. With a map `Pilot` block it sets the pilot (`getHUDName` shows its `name`); an id with no block
leaves the earlier pilot in place. Only a vehicle takes a pilot (buildings, shapes, turrets, markers: no change, no
harm). Which ids are whose:

- **0 and 16-24: Dynamix's default pilots**, defined at the top of stock `missionStdLib.cs` ("the default pilots --
  very important!"), which every mission loads [S]: `setPilotId(v, 21);` works with no block in the map. They have no
  `name`. A map's own block on one of these ids did not name the pilot: `getHUDName` kept the vehicle's name for ids
  16-24 on 1.004, 1.000 and 1.003r, as stock's blocks come first (above) [R].
- **1 to 15: the single-player squad's slots** [E]. On 1.004 and 1.003r none of 0-30 ended the server, but ids 5
  and 12, which had Pilot blocks in the map, read the vehicle's name, not the block's [R, 1.004]; on retail 1.000
  `setPilotId` with any id of 1-15 ended the server, with or without a block for it [R, 1.000]: leave 1-15 to the
  campaign.
- **25 and up: free.** Blocks with these ids named the pilot on all three exes [R]. Use 28 or more for a block of your
  own, as the M.I.B. tutorial ("ID numbers start at 28 and go from there") and the corpus do [C].

**What an AI's hits report:** each projectile that hits is one `vehicle::onAttacked`. Physical contact is logged too,
the other way round: when AI Hercs ran into a player's standing Herc, the calls named the AI (the one that rammed) as
attacked and the player's vehicle as attacker, and the rebound moved the Herc [R, 1.003r]. A pilot set in
`onMissionLoad` counts after the first drop-in. A vehicle with no `setPilotId` is not a still one
(`starsiege-ai-pilots`, section 3).

How a campaign's saved pilots change with experience: `starsiege-ai-pilots`, section 1. What a campaign
carries from one mission to the next: section 1.

## 9. Maps, menus and files

- A new map is a `.mis` (an unchanged copy of a stock one, which names the retail `.ted.vol`) and a `.cs` of the same name.
  Do not change a stock `.ted.vol`: clients whose copy differs cannot join (below), and Dynamix's Mission Editor readme
  warns the same; for new terrain it copies and renames both the `.mis` and the `.ted.vol`. The terrain is the `.ted.vol`; the `.mis` points to it and
  holds the default objects; the planet's `Terrain\*.Sim.vol` holds textures and sky, and a dedicated server needs it too.
  An object of the `.mis` is what its record says: a stock building (a `StaticInterior`) whose record was edited to
  name another stock `.dis` loaded at its place and was drawn as that `.dis`; its team edited from 0 to 1 changed nothing
  a deathmatch player saw (radar included), and `getTeam` read `Neutral` both times [R, 1.000 server, 1.003r client; team
  play and AI not run]. The `.mis` is edited in the mission editor, or with a tool that writes its format.
  A client whose copy of the map's `.ted.vol` differs from the server's by a single byte cannot join: it is shown an ERROR box, `Could not verify Terrain: <map>.ted.dtf`, and is back in the shell; the server logs `player::onAdd` then `player::onRemove`, no `onMissionStart`; neither console carries the text; the server alone loads the changed file and says nothing [R, retail 1.000 server, 1.003r client].
- The game reads only files in its resource index, rebuilt at start-up, by the main menu's Multiplayer button, or by
  `appendSearchPath();` (1.003r; on retail 1.000 it returned False and a file written during the run stayed unfound [R]).
  After adding a map file: back to the main menu, Multiplayer again, then pick it. Otherwise
  `exec: invalid script file`, `loadObject: Error reading file`, and entering that empty world froze the game twice [R, 1.004].
- Picking a map in Create Game runs its `.cs` at once, after `deleteVariables("$server::*")` and empty
  `setDefaultMissionOptions` / `setDefaultMissionItems`, then calls those two; other globals and functions of a previously
  picked map stay defined [R, 1.004]. An unchanged copy of a stock `.mis` under a new name, with a new `.cs`, is listed
  as a new map [R, 1.004]. The mission editor calls `appendSearchPath()` after writing new files [E].
- Left untouched at the main menu, the game plays the `.rec` files of its `Recordings` folder (attract mode) [R, 1.004]. `$pref::RecPlayTimeOut` sets the wait in seconds: set to 10 by a line run at the end of the game's `console.cs` (after `autoexec.cs`, before the main menu), the 1.003r client played the first recording of the folder (the first line of the SELECT RECORDING list, which looks like name order, letter case aside: a reading, not tested) about 10 s after the main menu, at 20 about 20 s; unset, it stayed at the main menu past 50 s; with no `.rec` in the folder nothing played. Set by a line in `autoexec.cs` (below its `exec( "defaultPrefs.cs" );`) it started the first recording the same way; when that recording ended the client went to the SELECT RECORDING screen with the next recording by name marked, and played it; after the second, the last of two, the play view stayed as one still picture to the end of the run at 200 s [R, a retail 1.000 client alone]. Before the play the exe issues `exec($tempVar);` (`exec: invalid script file recordings\<name>.cs`: it looks for a `.cs` of the recording's name beside it; a reading, not tested). On the SELECT RECORDING screen `$pref::NextRecordingTimeOut` is the wait in seconds before the marked recording starts (5, unset and 40 played in that order: unset acts as about 15 s) [R, a 1.003r client alone]. No stock script sets either pref. `$playOldRecording` decides whether a recording of another version plays: the four shipped recordings say `V 000.305r`; with it false, set by a line run after stock `console.cs` (which sets it true at every start without `-s`), a 1.000 client printed `obsolete recording (V 000.305r, current is V 001.000r)` and went back to the menu, nothing played; true, `war!.rec` played; a recording made on 1.000 (`V 001.000r`) played with it false [R, a retail 1.000 client alone]. Where a client sets these: a line in `autoexec.cs` below its `exec("defaultPrefs.cs");` comes after stock `console.cs` sets `$playOldRecording = true;` (`autoexec.cs` is run later, after `datLoad.cs`) and no later stock line sets either value [S; the runs used a file run at the end of `console.cs`, not `autoexec.cs`].

**Testing** [C]: enable the console (click the small white mark under the version number on the
main menu, or put `console::enable(true);` in `autoexec.cs`), host the map, and open the console
with `~`. A load problem shows as `Line: N - SYNTAX ERROR.`; `echo()` output appears there too.
Functions can be redefined live by typing them on one console line. `$Console::logMode = 1;` writes the console to
`console.log` in the game folder [R, 1.004]; read it back with `scripts/log_errors.py`.
- **Cinematic shapes on a dedicated server.** Stock `sound.cs` opens `cinematic.vol` at start-up, but `console.cs` runs `sound.cs` only when the game is not a command-line server, so a dedicated server never opens it [S]. A mission that uses cinematic shapes opens it in its own `.cs`: `newObject(cinematicsVol, SimVolume, "cinematic.vol");` [S, Mission Editor readme; community maps do it, C].

**The terrain editor's `$TED::` values** [S; the engine side E]. Only the stock editor scripts set or read them; no
map, server or client script of the corpus does. In the mission editor (`-me`) F4 runs `MEShowTed()` (stock `move.cs`)
and O the TED options box, "different from the options menu you will see with the ME" (Mission Editor readme).
`ted()` sets every value and passes it to the editor (`Ted::setHeightVal($TED::heightVal);` and the others). Two
definitions: stock `stdlib.cs` and `ted.cs`; `editor.cs` runs `exec("ted.cs")` when the editor first loads, so in the
editor `ted.cs`'s is the one in effect. It differs from `stdlib.cs`'s in `$TED::pinMaxVal` (12, not 6), the three
`...DisplayFill` values (false, not true), `$TED::terrainExt` (`"ted"`, not `"ted.vol"`), no `$SimTerrain::InteriorMask`
line (`stdlib.cs`'s: `( 1 << 13 ); // from defs.h`), and it shows its window only `if( !$ME::Loaded )`.
- **The options box's fields, by name** (the readme's labels; the match is by name only): Height Adjust (Elevate,
  Depress, RaiseHeight, LowerHeight) `$TED::adjustVal` 5; Height Set `$TED::heightVal` 50; Scale Factor `$TED::scaleVal`
  1; Pin Detail Min `$TED::pinDetailVal` 0, Max `$TED::pinMaxVal` 12; Smooth Adjust `$TED::smoothVal` 0.5; Flag Mask
  `$TED::flagCorner`, `flagEdit`, `flagEmpty1`..`3` (holes of 1, 2x2, 4x4 tiles), `flagFlipX`, `flagFlipY`, `flagRotate`,
  all false; Paste Mode `$TED::pasteHeight`, `$TED::pasteMaterial` (true: "defaulted to on"); Brush Snap and Feather
  `$TED::brushSnap`, `$TED::brushFeather` (true); Display Options `$TED::selection...`, `hilight...`, `shadow...`
  (`DisplayFrame`, `DisplayOutline`, `DisplayFill`, `ColorFrame`, `ColorFill`, a palette index) and
  `$TED::blockDisplayOutline`. Seed Value, Gen. Random and Quick Light are `$ME::terrainSeed`, `$ME::genRandSeed`,
  `$ME::LightQuick` (`editor.cs`'s `ME::init()`). The material list sets `$TED::matIndexVal` through
  `Ted::setMatIndexVal()`. When the box shuts, `MEHideOptions()` calls `Ted::GetConsoleOptions();`, which reads the
  values back into the editor [S; the names it reads E].
- **The others:** `$TED::success` is set by each `Ted::` query, and stock tests it after one (`%i =
  Ted::getNumTerrainTypes(); if( $TED::success == true )`, `editor.cs`); `$TED::currPath` is the folder a new mission's
  files are named in (`newmission.cs`: `strcat( $Ted::currPath, %missionName, ".ted.vol" )`, the `.cs` and `.mis` the
  same); `$TED::currFile`, `$TED::diskName` the open terrain file, set by the editor's open and save [E];
  `$TED::mainWindow` the canvas (`"simCanvas"` when `ted()` gets no argument); `$TED::castInteriorShadows` true;
  `$TED::castHiresShadows` is read by the engine [E] and set by no script.
- **`ted.cs`'s `ted()`, in outline** (stock `ted.cs`; the lines elided are the `$TED::` assignments named above, each
  `$TED::name = value;`, in the order of the list):
  ```
  function ted( %window )
  {
     if( %window == "" )
     {
        $TED::mainWindow = "simCanvas";
     }
     else
     {
        $TED::mainWindow = %window;
     }
     $TED::flagCorner                 = false;
     // ... every other $TED:: value, through $TED::editValue = "";
     Ted::initTed();
     Ted::attachToTerrain();
     Ted::setHeightVal( $TED::heightVal );
     Ted::setAdjustVal( $TED::adjustVal );
     // ... setScaleVal, setPinDetailVal, setPinDetailMax, setSmoothVal, setMatIndexVal, the Show/Color calls
     Ted::setSnap( $TED::brushSnap );
     Ted::setFeather( $TED::brushFeather );
     Ted::setBlockOutline( $TED::blockDisplayOutline );
     // only show if not in new editor
     if( !$ME::Loaded )
     {
        Ted::window( $Ted::mainWindow );
        setMainWindow( $Ted::mainWindow );
        cursorOn( simCanvas );
        GuiNewContentCtrl( simCanvas, SimGui::TSControl );
     }
  }
  ```
  A copy is taken whole from the game's own `ted.cs` (in `scripts.vol`), not rebuilt from this outline.
- **Changing one** (a reading of the order; no script of the corpus does it): when the editor first loads, `editor.cs`'s
  `ME::init()` runs, in this order, `exec("move.cs")`, `exec("med.cs")`, `exec("ted.cs")`, `exec("terrains.cs")`,
  `exec("RegisterObjects.cs")`, then the user's `editorconfig.cs` "to allow overriding of ted/med variables", then calls
  `ted();`, which sets every `$TED::` value again.
  A `$ME::` line at the top level of `editorconfig.cs` stands (`ME::init()` set those before it), a `$TED::` line is
  reset. The definition executed later wins, so a `ted()` defined in `editorconfig.cs`, copied from `ted.cs` with the
  value changed, is the one `editor.cs` then calls. Calling `Ted::setAdjustVal()` and the like by hand after `ted()` has run is
  not shown by any script either. Names are not case-sensitive: stock writes `$Ted::mainWindow` and `$TED::mainWindow`
  for one value.
- The `ted.vol` menu scripts (`new.cs`, `open.cs`, `sethval.cs` ...) are in the older console form and use `$Ted::`
  names of their own (`Ted::bW`, `Ted::undoLim`): the checker does not check that form (`fixing-scripts.md`).

**Editor numbers and drop points** [S, Mission Editor readme]:

- **Editor numbers are not ids to keep.** The number the mission editor shows left of an object "is usually the same, but can change each time you load the mission": type it at the console to test (`damageObject(8284, 1000);`), but a script names the object by its full path (`damageObject("MissionGroup/RedBase/Command Center", 1000);`; a name may hold spaces) [S, Mission Editor readme].
- **Drop points** [S, Mission Editor readme]: vehicles drop at the drop points of the group in turn (the first vehicle at the first, the second at the second; after the last the first again), facing the way the point's arrow points. `mis_tree.py --find DropPoint map.mis` lists a map's drop points with their groups (`--groups` lists the groups only). Team games use `DropPointGroup1` yellow, `DropPointGroup2` red, `DropPointGroup3` blue, `DropPointGroup4` purple; the stock maps carry `DropPointGroup` and `DropPointGroup1`..`4` [S]. A vehicle or player on a team drops at that team's group: red at red's, blue at blue's. Of the 23 retail multiplayer `.mis` files, 20 hold `MissionGroup/DropPointGroup` and `DropPointGroup1`..`4` (class `ESDropPointGroup`), 3 only `1`..`4` [S] (`mis_tree.py --groups map.mis` lists them). Keep nothing but drop points in a drop-point group: the game asks every member of the group for its place, and in retail 1.000 a member that gives none (anything that is not a marker) leaves the place unset, so a joining vehicle can land at a random spot and the server can end [E, read in retail 1.000, not run in the game]. A script walks a drop-point group like any other group and reads or moves each point: `%ob = getNextObject("MissionGroup\\DropPointGroup", 0);`, then `getPosition(%ob, x)` (`y`, `z`, `rot`) and `setPosition(%ob, ...)`, the next with `getNextObject("MissionGroup\\DropPointGroup", %ob)` (Tem's `moveDPG()` in `DM_City_moving_code.cs`, which moves a city and its drop points together) [C].
- **Sensorable** (a flag of a StaticInterior in the mission editor's inspector): with it off, the building is not drawn on
  the radar (with it on, a mark), yet it still stops a Herc driven into it and a Laser shot at a target behind it, and
  that target can still be selected [R, 1.000 server, 1.003r client].
  SLaSh's `Mapper's_Lounge.cs` tells its players that "making objects un-sensorable helps to reduce map lag" [C]. In a
  run that measured the client's frame rate only, 19 StaticInteriors in view lowered it by about 1 fps at most, inside
  the spread of the control runs, and `sensorable` 0 made no difference the runs could tell apart: the client drew
  about 12 fps whatever was in view [R, 1.000 server, 1.003r client, nothing moving]. Five times as many, 95
  StaticInteriors 1150 to 3560 m ahead, took about 1 fps off (10.55 and 10.65 against 11.28 and 12.14 with none).
  What changed the frame rate was where the client looked: turning on the spot near the south edge of a flat map
  2.8 km long, a frame took 70 to 89 ms facing north up the field and 20 ms facing south, with the 95 buildings
  north as with none (they added 5 to 15 ms near north). The same turn from the middle of the field, with about
  1400 m of ground to the north and south and 850 m to the east and west, gave 52 and 48 ms facing north and south
  and about 40 ms facing east and west: the frame takes longer the farther the ground in view reaches [R, 1.000
  server, 1.003r client, one PC; not run: another graphics card]. A trace of a standing client on the empty flat map shows
  where such a frame goes: the terrain in view, drawn one square at a time in two passes (texture, then lightmap),
  with the game's own code about 7 % of the frame [E, retail 1.000 client, OpenGL, one PC]. So on the client it is
  the ground in view, more than the buildings on it, that costs frames. How much of that ground is drawn is the
  player's own setting, the Options screen's SCENERY DETAIL (`$pref::sceneryDetail`, 0 to 1): standing near that south
  edge facing north, 0 gave 268 fps with 358 terrain polygons a frame, 0.05 116 fps (1,166), 0.1 62 (2,300), 0.2 24
  (6,333), 0.3 14.9 (10,182), 0.398 and 1 11 to 13 fps (12,016 at both); zoomed in at 0.398, 33 fps with 4,302. At 0
  the ground is a few very large squares and the hills at the horizon are gone [R, retail 1.000 client and server,
  OpenGL, one PC; the setting changed in `defaultPrefs.cs` before the client's start]. Set by a client script in play
  (`$pref::sceneryDetail = 0;`, 20 s later `= 1;`, each from `schedule`) it acted by the next second counted, both ways:
  358 polygons and 195-303 fps, then 12,016 polygons at once, the fps falling to 12 over about 15 s; no menu or call
  was needed [R, retail 1.000 client, one run; not run: the slider moved in
  play, a hilly map, AI or buildings in view]. `$pref::autoDetail` (the Sim Prefs box's AUTO DETAIL AGGRESSIVENESS)
  set to 0, 0.3 or 1 in `defaultPrefs.cs` moved no detail pref and no polygon count in 80 s, standing still at about
  13 fps [R, retail 1.000 client, one run each; not run: moving, a lower frame rate]. The counters behind these figures: `client-server.md`, section 5. What the
  claim says of the server and the link was not measured. Not run: whether an AI sees or shoots through an interior
  with it off.
  Destruction: sshmaps' `CTF_Fortresses map info.txt` (/ {HM} Sabre -*-) says destroying the base's Zen power generators "may cause lag" and that damage to one "will set off a chain reaction" [C]. With the map's 60 generators (StaticShapes `xzen_dark.dts`, two stacks of 30) copied onto a flat map, `damageObject(<generator>, 50000)` (stock `CE2.cs`'s call) on one destroyed that one only, no chain, with a client joined or nobody; on all 30 of a stack 300 m in front of a joined client the frame rate did not fall (17.5 fps before the damage, 19.7 to 20.2 after; the control 21.1 to 21.3; the early fall, before any damage, is not explained); none of these destructions called `structure::onDestroyed()` or `structure::onAttacked()`, which the map defined [R, retail 1.000 server, 1.003r client, one run each; not run: generators destroyed by weapon fire].

## 10. The multiplayer map script skeleton [S]

What a stock deathmatch map script does, written from scratch (`SKILL.md` section 2.2 says what each part is for and what happens when a map redefines a library callback):

```
$missionName = "DM_My_Map";            // stock maps use the file name; shown in the rules text

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");                   // or CTFstdLib.cs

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

function onMissionStart()
{
   $healRate = 100;                    // values read by the stock pad triggers
   $ammoRate = 3;
   $padWaitTime = 45;
   $zenWaitTime = 90;
   marsSounds();                       // ambient sound set from the mission library
}

function onMissionLoad()
{
   // left over from missionStdLib.cs
   logStandardMissionStart();          // the mission log; most stock maps leave this line out

   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
}
```

**Dynamix's templates** [S]: `DM_Template.cs` and `CTF_Template.cs` (author "Youth in Asia", on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`, beside `STDLIBIN.DOC`, which says a DM or 4-team TDM map needs only `DM_Template.cs` renamed). `DM_Template.cs` is this skeleton without the `logStandardMissionStart();` line, with the ambient sound lines commented out to pick one, its comments: `$server::AllowDeathmatch` and `$server::AllowTeamPlay` "Do not edit this line!!!", the two `exec()` lines likewise; "All DM's must include DropPointGroup", "All TDM's must include at least 2 teams", "For straight DM's, everyone is red" (`DMstdLib.cs`'s `vehicle::onAdd` puts a player's vehicle on red outside team play). `CTF_Template.cs` sets `$maxFlagCount` (4), `$flagValue` (5), `$carrierValue` (2), `$killPoints` (1), `$deathPoints` (1), `$flagTime` (240) before its `exec()` lines, `$server::TeamPlay = true` and `AllowDeathmatch = false` ("Do not edit"), and its `onMissionStart()` calls `initGlobalVars()` (`CTFstdLib.cs`'s) before the sound line.

**Testing for team play:** the stock libraries write `if($server::TeamPlay == true)` (and `!= true`), once
`== "True"` (`DMstdLib.cs` `initScoreBoard()`); the community writes the same (`== true` in over 300 files, `== "true"`
in about 200, a bare `if($server::TeamPlay)` in about 30) [S, C]. Any of these reads the switch; copy the stock form.

**What the stock libraries' callbacks do: repeat it when a map script defines one again** [S]. A function the map
script defines replaces the library's of the same name, whole. The code of each, whole: `stock-callbacks.md`. The facts
of each, so that a map's own version can keep them:

*Deathmatch and team deathmatch, `DMstdLib.cs`:*
- `player::onAdd(%player)`: `player::onAddLog(%player);`, then the welcome line to that player
  (`say(%player, 0, *IDMULT_DM_WELCOME);`, `*IDMULT_TDM_WELCOME` in team play).
- `vehicle::onAdd(%vehicle)`: only when `$server::TeamPlay` is not true, and only for a player's vehicle
  (`playerManager::vehicleIdToPlayerNum(%vehicle)` not 0): `setTeam(%vehicle, *IDSTR_TEAM_RED);`. For an AI vehicle, and
  in team play, it does nothing.
- `vehicle::onDestroyed(%destroyed, %destroyer)`, three steps: `vehicle::onDestroyedLog(%destroyed, %destroyer);`; then
  `%message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));` said to everyone (`say(0, 0,
  %message);`) when it is not empty; then, in team play only, a team kill is when `getTeam(%destroyed) ==
  getTeam(%destroyer)` and the two are not the same vehicle: `antiTeamKill(%destroyer);`. It keeps no score: the game
  counts kills and deaths itself (`getKills(%player)`, `getDeaths(%player)`), and `getPlayerScore(%player)` is kills
  times `$killPoints` (3) less deaths times `$deathPoints` (2). The checker warns when a deathmatch map's own
  `vehicle::onDestroyed` has neither of the first two steps (220 of the 269 deathmatch maps that define their own
  keep them [C]).
- `initScoreBoard()`: deletes `$ScoreBoard::PlayerColumn*` and `$ScoreBoard::TeamColumn*`, sets the columns, and ends
  with `serverInitScoreBoard();`. Player columns: Squad `getSquad`, Score `getPlayerScore`, Kills `getKills`, Deaths
  `getDeaths` (headers `*IDMULT_SCORE_SQUAD`, `_SCORE`, `_KILLS`, `_DEATHS`); team play puts Team `getTeam`
  (`*IDMULT_SCORE_TEAM`) first. Team columns: Score `getTeamScore`, Players `getNumberOfPlayersOnTeam`, Kills
  `getTeamKills`, Deaths `getTeamDeaths`. The player's name needs no column. **To add a column,** define
  `initScoreBoard()` again in the map script with these lines and one more pair before `serverInitScoreBoard();`:
  `$ScoreBoard::PlayerColumnHeader5 = "AI Kills"; $ScoreBoard::PlayerColumnFunction5 = "mym_getAIKills";` (5 without
  team play; with it Team takes 1, so the new pair is 6), and a function `mym_getAIKills(%player)` that returns the value
  (a prefix of the map's own, SKILL.md 1.2); plain text works as a header (community maps use up to 8 columns [C]).

*Capture the flag, `CTFstdLib.cs`:* `player::onAdd` says the welcome line; `vehicle::onAdd` counts the vehicle into its
team (`adjTeamCount(%team, 1);`) and puts that team's flag back in play when it is the first; `vehicle::onDestroyed`
counts it out, drops a flag the vehicle carried (with its message and sound) and scores a carrier kill;
`getPlayerScore` is flags times `$flagValue` plus carriers killed times `$carrierValue` plus other kills times
`$killPoints` less deaths times `$deathPoints`. These are long: a CTF map that needs lines of its own in one of them
starts from a copy of the library's function, as the community's edited libraries do (`patterns.md`, section 5) [C].

*Every map, `missionStdLib.cs`* (`loadMission()` loads it before the map) [S]: `onMissionLoad()` calls
`logStandardMissionStart();`, which writes "Mission Started" and the server's settings to the mission log;
`onMissionEnd()` calls `logStandardMissionEnd();`, the final scores; `player::onRemove` calls
`player::onRemoveLog(%this);`, a line for each leave. `player::onAddLog(%this)`, a line for each join, is defined here too, but
`missionStdLib.cs` has no `player::onAdd` of its own: `DMstdLib.cs`'s calls it, `CTFstdLib.cs`'s does not. Each writes only when
`$missionLogFile` is set. 23 of the 24 stock maps with an `onMissionLoad()` of their own leave `logStandardMissionStart();`
out (`CTF_Balance_of_Power.cs` keeps it), so on those maps the log has no "Mission Started".
**The checker warns on any callback a map defines again that calls none of what the chain's earlier definition calls**
(itself or through the map's own functions), and names those calls; a call the map makes in another of its functions
counts as kept (stock `CTF_Stab_n_Grab.cs` calls CTFstdLib's `initGlobalVars()` in its `onMissionLoad()`, not in its
`onMissionStart()`). Where all that is left out is a mission-log call (those above, or `vehicle::onDestroyedLog()`), it says so only with `--strict`
(rule `mission-log`): the stock maps and Dynamix's `DM_Template.cs` leave `logStandardMissionStart();` out themselves.
