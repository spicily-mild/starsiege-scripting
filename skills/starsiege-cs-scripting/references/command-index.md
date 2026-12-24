# Engine command index

Every script command registered by the Starsiege 1.004 executable (763 names), grouped by the plugin that registers it. Generated from the command table, `cs_command_reference.csv` (in the tools); do not edit by hand.

- **Usage text** is the message the command prints when it is called wrongly, copied from the executable. Empty means none was found for it; it does not mean the command takes no arguments.
- **Args** is the accepted number of arguments where known, with where it comes from: *traced* was read from the handler in the executable [E]; *usage* was parsed from the usage text and fits every stock call; *sweep* was parsed from the usage line retail 1.000 printed when the command was called with no arguments in a game run [R, 1.000]. *usage* and *sweep* ranges were kept only where every stock call fits them; *traced* ones were not checked so: stock `cd3.cs` calls `schedule()` with one argument, below its traced 2-3. Not known: what the engine does with such a call.
- A usage text that begins with "ours:" is not the exe's: the exe has none for that command.
- **Stock** is how many times the scripts shipped with the game call it. Community use, with examples: `corpus-usage.md`, `## name`; a command no script of either calls has no card there.

To find one command, search this file for its name (case does not matter to the engine). A name that is not here, is not a stock library function and is not defined by the script does not exist (these are 1.004's names; the commands only retail 1.000 has: `servers-and-lifecycle.md`, section 6; the checker's option `--exe 1000`).

## Contents

- ESBasePlugin: the game (players, teams, world, HUD, scoring, server) (171)
- Console built-ins and SimGame (objects, sets, focus, files, networking basics) (56)
- HercPlugin: vehicles, AI orders, cameras (47)
- ChatPlugin: say and chat channels (5)
- DatPlugin: data definitions (dat*.cs) and campaign inventory (117)
- TedPlugin: terrain editor (Ted::) (84)
- SimGui: GUI controls and dialogs (35)
- FearMissionPlugin: mission editor (ME::) (29)
- ToolPlugin: editor tools (27)
- DynamicDataPlugin (22)
- GFXPlugin: video (21)
- SoundFXPlugin: sound (20)
- MissionPlugin (19)
- SimInputPlugin: key and action binding (18)
- LSPlugin (17)
- RedbookPlugin: CD audio (16)
- IRCPlugin (10)
- MEObjectList: the mission editor object tree (the prefix is the control name) (9)
- MovPlayPlugin: movies (7)
- NetPlugin: connections, demos (7)
- TerrainPlugin: terrain objects (6)
- SkyPlugin (5)
- InputConfig: input configuration screens (5)
- SimTreePlugin: object tree inspector (5)
- MEPopup: pop-up list controls (4)
- MEPopupButton (1)

## ESBasePlugin: the game (players, teams, world, HUD, scoring, server)

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `addGeneralOrder` | addGeneralOrder(&lt;label>, &lt;consoleExecStr>) | 2 (usage) | 20 |
| `addSquadOrder` | addSquadOrder(&lt;label>, &lt;consoleExecStr>) | 2 (usage) | 7 |
| `appendSearchPath` |  |  | 3 |
| `ban` | ban(playerId, minutes, &lt;reason>); | 2–3 (traced) | 0 |
| `cdAudioCycle` | cdAudioCycle &lt;track num 1> &lt;track num 2> &lt;track num n> | 1–any (traced) | 63 |
| `cdAudioFadeStop` |  |  | 11 |
| `cdAudioGetVolume` |  |  | 0 |
| `cdAudioNew` |  |  | 1 |
| `cdAudioStop` |  |  | 0 |
| `cdAudioStoponEndCurTrack` |  |  | 0 |
| `checkDirectXVersion` |  |  | 1 |
| `checkDisk` |  |  | 1 |
| `checkDiskFreeSpace` | checkDiskFreeSpace(&lt;sizeInMB>); | 1 (usage) | 1 |
| `CheckForDups` |  |  | 0 |
| `checkForFile` |  |  | 1 |
| `clientCursorOff` |  |  | 0 |
| `clientCursorOn` |  |  | 5 |
| `convertSpaces` |  |  | 1 |
| `copyVolToDisk` | copyVolToDisk(&lt;volName>); | 1 (usage) | 0 |
| `createServer` | createServer serverName [noPlayers] [password] | 1–3 (sweep) | 1 |
| `createSSMutex` |  |  | 2 |
| `cycleCamera` |  |  | 2 |
| `damage` |  |  | 0 |
| `damageArea` | damageArea( objectId, posx, posy, posz, radius, damage ); | 6 (usage) | 15 |
| `damageDetail` |  |  | 0 |
| `damageObject` | damageObject( targetId, fValue ); | 2 (usage) | 67 |
| `dist` | dist(&lt;x y z>, &lt;x y z>); | 2 (usage) | 1 |
| `dropPod` | dropPod(marker,[vehicle]); or dropPod(x,y,z,[vehicle]); or | 1–7 (traced) | 96 |
| `editWG` | editWG: group[A\|B\|C] wp1 wp2 wp3... |  | 0 |
| `fadeEvent` | fadeEvent id In/Out duration redF greenF blueF | 6 (sweep) | 139 |
| `ffEvent` | ffEvent: PlayerPacketStreamClient doesn't exist |  | 0 |
| `fileWrite` | fileWrite(filename, append/overwrite, string0, ... , stringn) | 3–any (traced) | 2 |
| `flushConsoleScheduler` |  |  | 1 |
| `flushDustManager` | flushDustManager: no client manager |  | 2 |
| `flushVolFromDisk` | flushVolFromDisk(&lt;volName>); | 1 (usage) | 0 |
| `focusCamera` |  |  | 73 |
| `forceFrameRender` |  |  | 1 |
| `forceToDebrief` | forceToDebrief(&lt;reason>) | 0–1 (traced) | 146 |
| `ForceToShellRes` |  |  | 1 |
| `FPU_setCW` | FPU_setCW: control word is set to 0x%x | 1 (sweep) | 0 |
| `FPU_showCW` | FPU_showCW: control word is set to 0x%x |  | 0 |
| `getCDRomDrive` |  |  | 1 |
| `getConnectedClient` | getConnectedClient(); | 0 (usage) | 2 |
| `getConnection` |  | 1 (sweep) | 5 |
| `getCurrentTargetID` | getCurrentTargetID(&lt;Vehicle ID>); | 1 (usage) | 7 |
| `getCurrentTime` |  |  | 5 |
| `getDate` |  |  | 1 |
| `getDeaths` | getDeaths( id ); | 1 (usage) | 2 |
| `getDistance` | getDistance( obj1, obj2 ); | 2 (usage) | 148 |
| `getFancyDeathMessage` | getFancyDeathMessage(destroyedName, destroyerName) | 2 (usage) | 3 |
| `getGroupDistance` |  |  | 1 |
| `getHUDName` | GetHUDName( objectId ); | 1 (usage) | 28 |
| `getKills` | getKills( id ); | 1 (usage) | 1 |
| `GetLeader` |  |  | 7 |
| `getMarkerName` | getMarkerName( id ) | 1 (usage) | 0 |
| `getName` | getName( id ); | 1 (usage) | 14 |
| `getNavMarkerStatus` | getNavMarkerStatus(&lt;Nav Marker ID>); | 1 (usage) | 2 |
| `getObjectId` | getObjectId: objectName | 1 (sweep) | 791 |
| `getObjectName` | getObjectName: objectId | 1 (sweep) | 27 |
| `getPing` | getPing( id ); | 1 (usage) | 0 |
| `getPosition` | getPosition(%object, [ x \| y \| z \| rot ]) | 1–2 (traced) | 102 |
| `getShieldDirStr` | getShieldDirStr(&lt;Vehicle ID>); | 1 (usage) | 1 |
| `getSquad` | getSquad( id ); | 1 (usage) | 0 |
| `getTeam` | getTeam( id ); | 1 (usage) | 147 |
| `getTeamAvgPing` | getTeamAvgPing( id ); | 1 (usage) | 0 |
| `getTeamBitsFromColor` | getTeamBitsFromColor( color ); | 1 (usage) | 0 |
| `getTeamColorFromBits` | getTeamColorFromBits( color ); | 1 (usage) | 0 |
| `getTeamDeaths` |  |  | 1 |
| `getTeamKills` | getTeamKills( id ); | 1 (usage) | 1 |
| `getTeamNameFromTeamId` | getTeamNameFromTeamId( id ); | 1 (usage) | 7 |
| `getTime` |  |  | 0 |
| `getVehicleHUDName` | GetVehicleHUDName( vehicleId ); | 1 (usage) | 11 |
| `getVehicleNavMarkerId` | getVehicleNavMarkerId(&lt;Vehicle ID>); | 1 (usage) | 1 |
| `getVehicleNavMarkerLocation` | getVehicleNavMarkerLocation(&lt;Vehicle ID>); | 1 (usage) | 3 |
| `getWindowTitle` |  |  | 0 |
| `GoFullWhenBoth640x480` |  |  | 1 |
| `GoToShellRes` |  |  | 0 |
| `GoToSimRes` |  |  | 0 |
| `healObject` | healObject( targetId, fValue ); | 2 (usage) | 21 |
| `heapCheck` |  |  | 0 |
| `ignorePlayer` |  |  | 0 |
| `initializeServer` |  |  | 2 |
| `isCloaked` | isCloaked(&lt;Vehicle ID>); | 1 (usage) | 6 |
| `isEqualIP` | isEqualIP( address, mask ); | 2 (usage) | 0 |
| `isGroupDestroyed` | isGroupDestroyed: groupId [, objectId, groupId,...] | 1–any (traced) | 80 |
| `isMultiplayer` |  |  | 4 |
| `isSafe` | ours: isSafe(team, centreObject, radius [, true])   True when no living Herc, tank or turret hostile to the team is that near; a fourth argument leaves the turrets out [E, 1.004; not run] | 3–4 (traced) | 53 |
| `isShutdown` | isShutdown( vehicle ); | 1 (usage) | 9 |
| `joinServer` |  | 1–3 (sweep) | 0 |
| `listHostilities` |  |  | 0 |
| `loadExplosionTables` |  |  | 1 |
| `loadMissionSoundVolume` | loadMissionSoundVolume(); | 0 (usage) | 1 |
| `loadSinglePlayMission` |  |  | 0 |
| `localMessageBox` | localMessageBox( mesg ); | 1 (usage) | 0 |
| `lockUserInput` | lockUserInput(&lt;true / false>); | 1 (usage) | 4 |
| `messageBox` | messageBox( id, mesg ); - id of 0 implies broadcast | 2 (usage) | 6 |
| `missionEndConditionMet` |  |  | 4 |
| `missionObjStatus` | missionObjStatus() returns "ALL_COMPLETED", "ONE_OR_MORE_FAILED", "IN_PROGRESS", "NO_PRIMARY_OBJS" | 0 (usage) | 6 |
| `newNavigation` |  |  | 0 |
| `notifyMissionEnd` | NotifyMissionEnd &lt;SimTag/Text> | 1 (sweep) | 0 |
| `objectsWithinRadius` | objectsWithinRadius: (object-id) x y radius | 4 (sweep) | 0 |
| `orbitCamera` | orbitCamera objName |  | 1 |
| `Pick` | pick() no objects to pick from | 1–any (traced) | 151 |
| `PickStaticShape` |  |  | 0 |
| `PickVehicle` |  |  | 0 |
| `playAnimSequence` | playAnimSequence: shape-id seq-num [forward(t/f)] |  | 57 |
| `PlayerDropNavMarker` | playerDropNavMarker(x,y) | 2 (usage) | 0 |
| `playerFocusCamera` |  |  | 5 |
| `playerList` |  |  | 0 |
| `playerManager::getPlayer` | playerManager::getPlayer(index) | 1 (usage) | 0 |
| `playerManager::getPlayerCount` |  |  | 12 |
| `playerManager::getPlayerNum` | playerManager::getPlayerNum(index) | 1 (usage) | 13 |
| `playerManager::playerNumToVehicleId` | playerManager::playerNumToVehicleId(playerNum) | 1 (usage) | 44 |
| `playerManager::vehicleIdToPlayerNum` | playerManager::vehicleIdToPlayerNum(vehicleId) | 1 (usage) | 90 |
| `players` |  |  | 0 |
| `playSound` | playSound( id, soundName, soundProfile, {,object or (x,y,z position) } ); | 3–7 (usage) | 42 |
| `playVoice` |  |  | 0 |
| `preLoad` | $pref::preLoad |  | 2 |
| `preLoadDTS` |  |  | 0 |
| `PreLoadEcho` |  |  | 0 |
| `PreLoadExplosionTables` |  |  | 2 |
| `preLoadFile` | preLoadFile(&lt;filename>); | 1 (usage) | 62 |
| `preLoadMaterialList` | preLoadMaterialList(&lt;filename>); | 1 (usage) | 1 |
| `purgeDebris` |  |  | 2 |
| `randomfloat` | randomFloat( limit ); | 2 (traced) | 14 |
| `randomInt` | randomInt( min, max ); | 2 (usage) | 232 |
| `record` | already recording |  | 0 |
| `regEqual` | regEqual(&lt;path>,&lt;tag>,&lt;value>); | 3 (usage) | 1 |
| `registerCdAudioTrack` | registerCdAudioTrack(%trackNo, %trackName) | 2 (usage) | 12 |
| `regOk` | regOk(&lt;path>,&lt;tag>); | 2 (usage) | 1 |
| `reloadObject` | reloadObject( targetId, fValue ); | 2 (usage) | 11 |
| `removeGeneralOrder` | removeGeneralOrder(&lt;label>) | 1 (usage) | 38 |
| `removeSquadOrder` | removeSquadOrder(&lt;label>) | 1 (usage) | 7 |
| `resetGhostManager` |  |  | 2 |
| `resetLastHitBy` | resetLastHitBy(vehicleId); | 1 (usage) | 4 |
| `resetPlayerManager` |  |  | 2 |
| `resetSimTimer` |  |  | 1 |
| `roundingErrorTest` |  |  | 0 |
| `serverInitScoreBoard` |  |  | 4 |
| `serverResetScores` |  |  | 2 |
| `setAnimSequence` | setAnimSequence: shape-id seq-num pos | 3 (sweep) | 4 |
| `setDropPodParams` | setDropPodParams(dir.x,dir.y,dir.z,[dropHeight],[dropSpeed],[dropNearDist]); | 3–6 (usage) | 6 |
| `setGameInfo` | setGameInfo(mesg); | 1 (usage) | 9 |
| `setHostile` |  |  | 22 |
| `setHudChatDisplayType` | setHudChatDisplayType(&lt;Type ID>); | 1 (usage) | 1 |
| `setHudLabel` | setHudLabel(index, txt, posX, posY, visible); | 5 (usage) | 0 |
| `setHudMapViewOffset` | setHudMapViewOffset(originX, originY); | 2 (usage) | 2 |
| `setHudTimer` | setHudTimer: elapse direction header timerSet [playerId] | 4–5 (traced) | 22 |
| `setNavMarker` | setNavMarker(markerId,active) | 2–3 (traced) | 164 |
| `setPosition` | setPosition objName x y z [zrot [xrot]] | 4–6 (traced) | 108 |
| `setStaticShapeLongName` | setStaticShapeLongName(shapeId, string) | 2 (usage) | 1 |
| `setStaticShapeShortName` | setStaticShapeShortName(shapeId, string) | 2 (usage) | 8 |
| `setTeam` | setTeam( id/name, team ); | 2 (usage) | 33 |
| `setWidescreen` | setWidescreen(&lt;bool>); | 1 (usage) | 20 |
| `showMem` |  |  | 0 |
| `showVersion` |  |  | 1 |
| `smoothCameraPath` |  |  | 0 |
| `snow` | snow: intensity [wind-x wind-y] | 1–3 (sweep) | 0 |
| `SquadVictoryYell` |  |  | 0 |
| `squawkChatEnabled` |  |  | 1 |
| `squawkEnabled` | squawkEnabled( squadmateId, t/f ); | 1–2 (sweep) | 8 |
| `stopAnimSequence` | stopAnimSequence: shape-id seq-num | 2 (sweep) | 11 |
| `stopPlayerVehicle` | stopPlayerVehicle(&lt;Player ID>); | 1 (usage) | 2 |
| `strAlign` | strAlign(width, left/right, string) | 3 (usage) | 6 |
| `strlen` |  |  | 1 |
| `tagGetString` | tagGetString id | 1 (sweep) | 0 |
| `toggleFPS` |  |  | 0 |
| `TRForceToDebrief` | TRForceToDebrief: must be called from a single player training | 1 (traced) | 1 |
| `TRMissionObjStatus` | TRMissionObjStatus() returns "ALL_COMPLETED", "ONE_OR_MORE_FAILED", "IN_PROGRESS" | 0 (usage) | 0 |
| `unFocusCamera` |  |  | 1 |
| `warpObject` | warpObject objName | 1 (sweep) | 0 |

## Console built-ins and SimGame (objects, sets, focus, files, networking basics)

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `activateObject` |  | 2 (sweep) | 0 |
| `addToSet` |  | 1–any (traced) | 7 |
| `cls` |  |  | 1 |
| `Console::enable` |  | 1 (sweep) | 3 |
| `dataRelease` |  |  | 1 |
| `dataRetrieve` |  |  | 44 |
| `dataStore` |  | 3 (sweep) | 79 |
| `dbecho` |  | 2–any (traced) | 233 |
| `deactivateObject` |  | 2 (sweep) | 0 |
| `debug` |  |  | 0 |
| `deleteClient` |  |  | 0 |
| `deleteFunctions` |  | 1 (sweep) | 18 |
| `deleteObject` |  | 1–any (traced) | 7 |
| `deleteServer` |  |  | 4 |
| `deleteVariables` |  | 1 (sweep) | 8 |
| `echo` |  | 1–any (traced) | 99 |
| `eval` |  | 1 (sweep) | 10 |
| `exec` |  | 1 (sweep) | 211 |
| `export` |  | 1–3 (sweep) | 2 |
| `exportFunctions` |  | 1–3 (sweep) | 0 |
| `floor` |  |  | 0 |
| `focus` |  |  | 4 |
| `focusClient` |  |  | 18 |
| `focusServer` |  |  | 18 |
| `getGroup` |  | 1 (sweep) | 65 |
| `getNextObject` |  | 2 (sweep) | 56 |
| `getPathOf` |  | 1 (sweep) | 0 |
| `getSimTime` |  |  | 0 |
| `HTMLOpen` |  | 1 (sweep) | 0 |
| `HTMLOpenAndGoWin` |  | 2 (sweep) | 0 |
| `inspectObject` |  | 0–1 (sweep) | 0 |
| `isFile` |  | 1–any (sweep) | 10 |
| `isMember` |  | 2 (sweep) | 0 |
| `isObject` |  | 1–any (traced) | 5 |
| `listObjects` |  |  | 0 |
| `listVolumes` |  |  | 0 |
| `loadObject` |  | 2 (sweep) | 1 |
| `loadTerrain` |  |  | 0 |
| `newClient` |  |  | 0 |
| `newObject` |  | 2–any (traced) | 51 |
| `newServer` |  |  | 3 |
| `newTerrain` |  |  | 0 |
| `newTerrainParam` |  |  | 0 |
| `postAction` |  | 3 (sweep) | 4 |
| `purgeResources` |  |  | 2 |
| `quit` |  |  | 0 |
| `remoteEval` |  | 2–32 (traced) | 0 |
| `renameObject` |  | 2 (sweep) | 0 |
| `schedule` |  | 2–3 (traced) | 1536 |
| `setObjectId` |  | 2 (sweep) | 0 |
| `setWindowTitle` |  |  | 1 |
| `sqrt` |  |  | 2 |
| `storeObject` |  | 2–3 (sweep) | 0 |
| `strcat` |  | 1–any (traced) | 109 |
| `trace` |  | 0–any (traced) | 0 |
| `unfocus` |  |  | 7 |

## HercPlugin: vehicles, AI orders, cameras

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `addVehicleMass` | addVehicleMass id metricTons | 2 (sweep) | 0 |
| `cameraLockFocus` | cameraLockFocus(on); | 1 (usage) | 9 |
| `cloneVehicle` | cloneVehicle(%id), returns id of clone | 1 (usage) | 1 |
| `CollisionDetail` |  |  | 0 |
| `combatCamera` |  |  | 0 |
| `componentIsInPlanetInventory` | componentIsInPlanetInventory(%componentId) | 1 (usage) | 1 |
| `drop` | drop [dropPointNo] |  | 1 |
| `dumpDamage` | dumpDamage(%vehicle) | 1 (usage) | 1 |
| `flybyCamera` |  |  | 0 |
| `forceCommandPopup` |  |  | 8 |
| `forceScope` | forceScope(%object, [%timeoutTime]) | 1–2 (usage) | 48 |
| `fov` | fov radians | 1 (sweep) | 0 |
| `freeLookCamera` |  |  | 0 |
| `getComponentCount` | getComponentCount(%objectId) | 1 (usage) | 1 |
| `getComponentId` | getComponentId(%objectId, %componentIndex) | 2 (usage) | 1 |
| `getTargetId` | getTargetId(%vehicle) | 1 (usage) | 2 |
| `getTerrainHeight` | getTerrainHeight(x, y) returns a negative value if no terrain at x,y | 2 (usage) | 26 |
| `getVehicleAvailableMass` |  |  | 0 |
| `getVehicleName` | getVehicleName id | 1 (sweep) | 0 |
| `getVehicleTechBase` | getVehicleTechBase(%vehicleId) | 1 (usage) | 4 |
| `getWeaponCount` | getWeaponCount(%objectId) | 1 (usage) | 1 |
| `getWeaponId` | getWeaponId(%objectId, %weaponIndex) | 2 (usage) | 1 |
| `goto` |  |  | 0 |
| `localNavIgnoreEverything` | localNavIgnoreEverything(%object, t/f); causes %object to ignore all obsticles | 2 (usage) | 0 |
| `localNavIgnoreObject` | localNavIgnoreObject(%object); | 1 (usage) | 2 |
| `nightVision` |  |  | 0 |
| `orbitPlayer` | orbitPlayer(dist, az, inc) | 3 (usage) | 0 |
| `order` | Order: too few arguments. Order( obj, order, [params] ); | 2–any (traced) | 1591 |
| `orderSquadMate` |  | 2–any (traced) | 21 |
| `redrop` |  |  | 4 |
| `setCombatCamera` | setCombatCamera(object0, object1, L \| R, angle | 4 (sweep) | 0 |
| `setDominantCamera` | setDominantCamera(object0, object1, [ x, y, z ] | 2–5 (sweep) | 16 |
| `setFlybyCamera` | setFlybyCamera(object, [ cameraOffsetX, Y, Z, objectOffsetX, Y, Z] | 1–7 (sweep) | 11 |
| `setHercOwner` |  | 2 (sweep) | 49 |
| `setOrbitCamera` | setOrbitCamera(object, [ distance, azimuthDegrees, incidenceDegrees ]) | 1–4 (usage) | 6 |
| `setPilotId` | SetPilotId( vehicleId, pilotId ); | 2 (usage) | 0 |
| `setPlayerCamera` |  |  | 8 |
| `setShapeVisibility` | setShapeVisibility id t/f | 2 (sweep) | 24 |
| `setTowerCamera` | setTowerCamera(object, cameraPositionX, Y, Z, [ objectOffsetX, Y, Z] | 4–7 (sweep) | 8 |
| `setTurretOwner` |  |  | 0 |
| `setVehicleRadarVisible` | setVehicleRadarVisible(%object, true \| false) | 2 (usage) | 71 |
| `setVehicleSpecialIdentity` | setVehicleSpecialIdentity id on/off [Yellow/B/R/P] | 2–3 (sweep) | 6 |
| `targetPrimaryCamera` |  |  | 0 |
| `targetSecondaryCamera` |  |  | 0 |
| `towerCamera` |  |  | 0 |
| `violate` | violate must be called from server | 1 (sweep) | 2 |
| `weaponIsInPlanetInventory` |  |  | 1 |

## ChatPlugin: say and chat channels

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `flushChannel` | flushChannel(channel); | 1 (usage) | 1 |
| `killChannel` | ours: killChannel(channel)   stops the sound and the waiting lines of a chat channel and closes it for good; flushChannel(channel) leaves it open [E | 1 (traced) | 36 |
| `say` |  | 3–any (traced) | 500 |
| `say3D` | say3D(to, channel, "message", wav, profileid, [{x,y,z} \| {simObject}] ); | 5–8 (usage) | 1 |
| `setChannel` | ours: setChannel(channel, sounds, waiting)   1 to 4 sounds at once, 1 to 8 lines waiting; after the first say() on that channel [E, 1.004; not run] | 3 (traced) | 0 |

## DatPlugin: data definitions (dat*.cs) and campaign inventory

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `addComponentToPlanetSalvage` | AddComponentToPlanetSalvage: no save game loaded |  | 1 |
| `addComponentToStashSalvage` | AddComponentToStashSalvage: no save game loaded |  | 1 |
| `addWeaponToPlanetSalvage` | AddWeaponToPlanetSalvage(weapon, amount) | 2 (usage) | 1 |
| `addWeaponToStashSalvage` | AddWeaponToStashSalvage: no save game loaded |  | 1 |
| `allowComponent` | allowComponent(&lt;short name or id>, &lt;bool>); | 2 (usage) | 1823 |
| `allowVehicle` | allowVehicle(&lt;short name or id>, &lt;bool>); | 2 (usage) | 588 |
| `allowWeapon` | allowWeapon(&lt;short name or keyword>, &lt;bool>); | 2 (usage) | 583 |
| `armorInfo1` |  |  | 6 |
| `armorInfo2` |  |  | 6 |
| `armorInfoSpecial` |  |  | 3 |
| `cloakInfo1` |  |  | 0 |
| `cloakInfo2` |  |  | 0 |
| `defaultMountables` |  |  | 71 |
| `defaultWeapons` |  |  | 54 |
| `droneAnim` |  |  | 8 |
| `droneBase` |  |  | 19 |
| `droneColl` |  |  | 8 |
| `droneExplosion` | droneExplosion allwaysFieryDeath_t/f extraExplosionImpulse | 2 (sweep) | 29 |
| `dronePos` |  |  | 8 |
| `droneRot` |  |  | 8 |
| `droneSlide` |  |  | 0 |
| `droneSound` |  |  | 8 |
| `engineInfo1` |  |  | 32 |
| `engineInfo2` |  |  | 32 |
| `FlyerAI` |  |  | 11 |
| `FlyerBase` |  |  | 11 |
| `FlyerColl` |  |  | 11 |
| `FlyerCpit` |  |  | 11 |
| `FlyerExhaust` | flyerExhaust(shapeT,shapeNT,numSources) | 3 (usage) | 8 |
| `FlyerExhaustOffset` |  |  | 2 |
| `FlyerNav` | flyerNav: maxlean maxBank |  | 11 |
| `FlyerPos` |  |  | 11 |
| `FlyerRot` |  |  | 11 |
| `FlyerSound` | flyerSound: startup shutdown fly damagedFly | 4 (sweep) | 11 |
| `getPlanet` |  |  | 2 |
| `hardPointDamage` |  |  | 33 |
| `hardPointSpecial` |  |  | 12 |
| `hercAI` |  |  | 33 |
| `hercAnim` |  |  | 33 |
| `hercBase` |  |  | 33 |
| `hercColl` |  |  | 33 |
| `hercCpit` |  |  | 33 |
| `hercFootprint` |  |  | 6 |
| `hercPos` |  |  | 33 |
| `hercRot` |  |  | 33 |
| `inventoryComponentAdjust` | inventoryComponentAdjust: no save game loaded |  | 742 |
| `inventoryComponentSet` | inventoryComponentSet: no save game loaded |  | 627 |
| `inventoryList` | inventoryList: no save game loaded |  | 0 |
| `inventoryPilotSet` | inventoryPilotSet: no save game loaded |  | 129 |
| `inventoryVehicleAdjust` | inventoryVehicleAdjust: no save game loaded |  | 91 |
| `inventoryVehicleSet` | inventoryVehicleSet: no save game loaded |  | 0 |
| `inventoryWeaponAdjust` | inventoryWeaponAdjust: no save game loaded |  | 175 |
| `inventoryWeaponSet` | inventoryWeaponSet: no save game loaded |  | 415 |
| `mountInfo1` |  |  | 27 |
| `mountInfo2` |  |  | 27 |
| `newAmplifier` |  |  | 1 |
| `newArmor` |  |  | 6 |
| `newBattery` |  |  | 1 |
| `newBeam` |  |  | 14 |
| `newBomb` |  |  | 2 |
| `newBooster` |  |  | 2 |
| `newBullet` |  |  | 6 |
| `newCapacitor` |  |  | 2 |
| `newCloak` |  |  | 2 |
| `newComponent` |  |  | 765 |
| `newComputer` |  |  | 6 |
| `newConfiguration` |  |  | 756 |
| `newDrone` |  |  | 1 |
| `newECM` |  |  | 4 |
| `newEnergy` |  |  | 9 |
| `newEngine` |  |  | 32 |
| `newFlyer` |  |  | 1 |
| `newFormation` |  |  | 102 |
| `newHardPoint` |  |  | 167 |
| `newHardPointExt` |  |  | 27 |
| `newHerc` |  |  | 1 |
| `newMine` |  |  | 2 |
| `newMissile` |  |  | 7 |
| `newModulator` |  |  | 1 |
| `newMountable` |  |  | 6 |
| `newMountPoint` | newMountPoint: vehicle already has the max # of mount points (%d) |  | 499 |
| `newReactor` |  |  | 12 |
| `newRepair` |  |  | 1 |
| `newSensor` |  |  | 18 |
| `newShield` |  |  | 16 |
| `newTank` |  |  | 1 |
| `newThermal` |  |  | 1 |
| `newTurret` |  | 1 (sweep) | 34 |
| `newWeapon` |  |  | 53 |
| `reactorInfo1` |  |  | 12 |
| `reactorInfo2` |  |  | 12 |
| `sensorInfo1` |  |  | 18 |
| `sensorInfo2` |  |  | 18 |
| `sensorMode` |  |  | 36 |
| `shieldInfo1` |  |  | 16 |
| `shieldInfo2` |  |  | 16 |
| `tankAI` |  |  | 19 |
| `tankAnim` |  |  | 19 |
| `TankBase` |  |  | 19 |
| `TankColl` |  |  | 19 |
| `TankCpit` |  |  | 19 |
| `TankPos` |  |  | 19 |
| `TankRot` |  |  | 19 |
| `tankSlide` |  |  | 3 |
| `tankSound` |  |  | 19 |
| `translucentCockpit` |  |  | 2 |
| `turretAI` |  | 1 (sweep) | 10 |
| `turretBase` |  |  | 34 |
| `vehicleArtillery` |  |  | 3 |
| `vehiclePilotable` |  |  | 18 |
| `weaponAmmo` |  |  | 32 |
| `weaponEnergy` |  |  | 21 |
| `weaponGeneral` |  |  | 53 |
| `weaponInfo1` |  |  | 53 |
| `weaponInfo2` |  |  | 53 |
| `weaponMuzzle` |  |  | 42 |
| `weaponShot` |  |  | 57 |

## TedPlugin: terrain editor (Ted::)

Only the `Ted::` names exist: the bare names (`initTed`, `setBrushDetail`, ...) are unknown commands on retail
1.000 [R]. Called with no arguments, 33 of them ended a dedicated 1.000 server [R].

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `Ted::addNamedSelection` | &lt; name > |  | 0 |
| `Ted::assignMatList` | &lt; material list file > | 1 (sweep) | 0 |
| `Ted::attachToTerrain` | &lt;terrain name> |  | 3 |
| `Ted::clearFlags` | [rotate] [flipx] [flipy] [empty{0-7}] [edit] [all] |  | 0 |
| `Ted::clearPinMaps` |  |  | 0 |
| `Ted::clearSelect` |  |  | 0 |
| `Ted::close` |  |  | 0 |
| `Ted::copy` |  |  | 1 |
| `Ted::floatPaste` |  |  | 1 |
| `Ted::floatSelection` |  |  | 1 |
| `Ted::focus` |  |  | 0 |
| `Ted::forceTerrainType` |  |  | 0 |
| `Ted::getActionName` | &lt;action index> | 1 (sweep) | 6 |
| `Ted::getBrushDetail` |  |  | 1 |
| `Ted::GetConsoleOptions` |  |  | 1 |
| `Ted::getLButtonActionIndex` |  |  | 1 |
| `Ted::getMaterialCount` |  |  | 1 |
| `Ted::getMaterialIndex` |  |  | 1 |
| `Ted::getMaterialName` | &lt;material index> |  | 1 |
| `Ted::getMaxBrushDetail` |  |  | 1 |
| `Ted::getNumActions` |  |  | 1 |
| `Ted::getNumTerrainTypes` |  |  | 1 |
| `Ted::getRButtonActionIndex` |  |  | 0 |
| `Ted::getTerrainType` |  |  | 1 |
| `Ted::getTerrainTypeName` | &lt; index > | 1 (sweep) | 1 |
| `Ted::getWorldName` |  |  | 1 |
| `Ted::initTed` |  |  | 2 |
| `Ted::isActionMouseable` | &lt;action index> | 1 (sweep) | 1 |
| `Ted::listCommands` |  |  | 0 |
| `Ted::listNamedSelections` |  |  | 0 |
| `Ted::loadMatList` | &lt; material list file > |  | 0 |
| `Ted::loadPalette` | &lt; palette file > |  | 0 |
| `Ted::loadSelection` | &lt;name> |  | 0 |
| `Ted::mirrorGridBlock` | &lt;top\|bottom\|left\|right> [x,y - block position] |  | 0 |
| `Ted::new` |  |  | 0 |
| `Ted::open` | &lt; filename > |  | 0 |
| `Ted::paste` | &lt; material \| height \| all > |  | 0 |
| `Ted::processAction` | &lt;action> | 1 (sweep) | 1 |
| `Ted::quitTed` |  |  | 0 |
| `Ted::redo` |  |  | 1 |
| `Ted::relight` | &lt;hires - bool> | 1 (sweep) | 0 |
| `Ted::removeNamedSelection` |  |  | 0 |
| `Ted::rotate` |  |  | 0 |
| `Ted::save` | &lt; filename > |  | 0 |
| `Ted::saveSelection` | &lt;name> |  | 0 |
| `Ted::selectMaterial` | &lt; material index > |  | 0 |
| `Ted::selectNamedSelection` |  |  | 0 |
| `Ted::setAdjustVal` | &lt; height adjustment > |  | 2 |
| `Ted::setBlockFrameColor` | &lt;color> | 1 (sweep) | 0 |
| `Ted::setBlockOutline` | &lt; bool > | 1 (sweep) | 2 |
| `Ted::setBrushDetail` | &lt;detail level> | 1 (sweep) | 1 |
| `Ted::setBrushPos` | &lt; x > &lt; y > | 2 (sweep) | 0 |
| `Ted::setFeather` | &lt;bool> | 1 (sweep) | 2 |
| `Ted::setFlags` | [rotate] [flipx] [flipy] [empty{0-7}] [edit] [all] |  | 0 |
| `Ted::setFlagVal` | [rotate] [flipx] [flipy] [empty{0-7}] [edit] [all] |  | 0 |
| `Ted::setHeightVal` | &lt; height > |  | 2 |
| `Ted::setHilightFillColor` | &lt;color> | 1 (sweep) | 2 |
| `Ted::setHilightFrameColor` | &lt;color> | 1 (sweep) | 2 |
| `Ted::setHilightShow` | &lt;frame fill outline> |  | 2 |
| `Ted::setLButtonAction` | &lt;action> | 1 (sweep) | 6 |
| `Ted::setMatIndexVal` | &lt; value > |  | 3 |
| `Ted::setPasteVal` | &lt;material \| height \| all> |  | 0 |
| `Ted::setPinDetailMax` | &lt; detail level > |  | 2 |
| `Ted::setPinDetailVal` | &lt; detail level > |  | 2 |
| `Ted::setPlanet` | setPlanet( planetName ); |  | 0 |
| `Ted::setRButtonAction` | &lt;action> | 1 (sweep) | 5 |
| `Ted::setScaleVal` |  |  | 2 |
| `Ted::setSelectFillColor` | &lt;color> | 1 (sweep) | 2 |
| `Ted::setSelectFrameColor` | &lt;color> | 1 (sweep) | 2 |
| `Ted::setSelectShow` | &lt;frame fill outline> |  | 2 |
| `Ted::setShadowFillColor` | &lt;color> | 1 (sweep) | 2 |
| `Ted::setShadowFrameColor` | &lt;color> | 1 (sweep) | 2 |
| `Ted::setShadowShow` | &lt;frame fill outline> |  | 2 |
| `Ted::setSmoothVal` | &lt;smooth value> |  | 2 |
| `Ted::setSnap` | &lt;bool> | 1 (sweep) | 2 |
| `Ted::setStatusText` | &lt; pane > &lt; text > | 2 (sweep) | 0 |
| `Ted::setTerrainType` | &lt; type index > |  | 1 |
| `Ted::setUndoLimit` | &lt; limit > | 1 (sweep) | 0 |
| `Ted::terrainAction` | &lt;action> |  | 0 |
| `Ted::toggleFlags` | [rotate] [flipx] [flipy] [empty{0-7}] [edit] [all] |  | 0 |
| `Ted::undo` |  |  | 1 |
| `Ted::unfocus` |  |  | 0 |
| `Ted::updateToolBar` |  |  | 0 |
| `Ted::window` |  |  | 2 |

## SimGui: GUI controls and dialogs

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `Control::getActive` |  | 1–2 (sweep) | 0 |
| `Control::getText` |  | 1–2 (sweep) | 0 |
| `Control::getValue` |  | 1–2 (sweep) | 2 |
| `Control::getVisible` |  | 1–2 (sweep) | 24 |
| `Control::performClick` |  | 1–2 (sweep) | 0 |
| `Control::setActive` |  | 2 (sweep) | 5 |
| `Control::setText` |  | 2 (sweep) | 9 |
| `Control::setValue` |  | 2 (sweep) | 5 |
| `Control::setVisible` |  | 2 (sweep) | 34 |
| `cursorOff` |  | 1 (sweep) | 2 |
| `cursorOn` |  | 1 (sweep) | 6 |
| `GuiBringToFront` |  | 1 (sweep) | 0 |
| `GuiEditMode` |  | 1 (sweep) | 3 |
| `GuiEditNewControl` |  | 2 (sweep) | 1 |
| `GuiInspect` | GuiInspect: simCanvas [simTagDictionary] | 1–2 (sweep) | 3 |
| `GuiJustify` |  | 2 (sweep) | 0 |
| `GuiLoadContentCtrl` |  | 2 (sweep) | 9 |
| `GuiLoadSelection` |  | 2 (sweep) | 0 |
| `GuiNewContentCtrl` |  | 2 (sweep) | 2 |
| `GuiPopDialog` |  | 2 (sweep) | 1 |
| `GuiPushDialog` |  | 2 (sweep) | 1 |
| `GuiSaveContentCtrl` |  | 2 (sweep) | 1 |
| `GuiSaveSelection` |  |  | 0 |
| `GuiSendRootMessage` |  | 2 (sweep) | 1 |
| `GuiSendToBack` |  | 1 (sweep) | 0 |
| `GuiSetAddSet` |  | 2 (sweep) | 0 |
| `GuiSetSelection` |  | 3 (sweep) | 0 |
| `GuiToolbar` | GuiToolbar is already running | 1 (sweep) | 2 |
| `setCursor` |  | 2 (sweep) | 1 |
| `TextList::AddLine` |  | 2 (sweep) | 2 |
| `TextList::Clear` |  | 1–2 (sweep) | 3 |
| `windowsKeyboardDisable` |  | 1 (sweep) | 0 |
| `windowsKeyboardEnable` |  | 1 (sweep) | 0 |
| `windowsMouseDisable` |  | 1 (sweep) | 1 |
| `windowsMouseEnable` |  | 1 (sweep) | 1 |

## FearMissionPlugin: mission editor (ME::)

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `ME::CameraToObject` |  |  | 1 |
| `ME::CopySelection` |  |  | 1 |
| `ME::Create` |  |  | 1 |
| `ME::CreateGroup` |  |  | 0 |
| `ME::CreateObject` | ME::CreateObject: failed on addObject |  | 0 |
| `ME::CutSelection` |  |  | 1 |
| `ME::DeleteSelection` |  |  | 1 |
| `ME::DropSelection` |  |  | 1 |
| `ME::DuplicateSelection` |  |  | 1 |
| `ME::GetConsoleOptions` |  |  | 3 |
| `ME::GotoBookmark` |  |  | 0 |
| `ME::MissionLight` |  |  | 0 |
| `ME::ObjectToCamera` |  |  | 1 |
| `ME::ObjectToSC` |  |  | 1 |
| `ME::onSelected` |  |  | 1 |
| `ME::onSelectionCleared` |  |  | 1 |
| `ME::onUnselected` |  |  | 1 |
| `ME::onUseTerrainGrid` |  |  | 1 |
| `ME::PasteFile` |  |  | 0 |
| `ME::PasteSelection` |  |  | 1 |
| `ME::PlaceBookmark` |  |  | 0 |
| `ME::RebuildCommandMap` |  |  | 0 |
| `ME::Redo` |  |  | 1 |
| `ME::RegisterType` |  |  | 0 |
| `ME::Save` |  |  | 0 |
| `ME::SetDefaultPlaceMask` |  |  | 1 |
| `ME::SetGrabMask` |  |  | 1 |
| `ME::SetPlaceMask` |  |  | 0 |
| `ME::Undo` |  |  | 1 |

## ToolPlugin: editor tools

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `addStatusBar` |  |  | 0 |
| `addToolButton` |  | 3–5 (sweep) | 0 |
| `addToolGap` |  | 2 (sweep) | 0 |
| `browseBox` |  | 5–any (sweep) | 0 |
| `clearStatusField` |  |  | 0 |
| `confirmBox` |  | 2 (sweep) | 0 |
| `delStatusBar` |  | 1 (sweep) | 0 |
| `delToolButton` |  | 2 (sweep) | 0 |
| `edit2Box` |  | 6 (sweep) | 0 |
| `editBox` |  | 3 (sweep) | 0 |
| `getStatusField` |  |  | 0 |
| `hideToolWin` |  | 1 (sweep) | 0 |
| `hideToolWinAll` |  |  | 0 |
| `isButtonDown` |  | 2–3 (sweep) | 0 |
| `listToolButtons` |  | 1 (sweep) | 0 |
| `listToolWindows` |  |  | 0 |
| `newToolStrip` |  | 3–4 (sweep) | 0 |
| `newToolWindow` |  | 2–3 (sweep) | 0 |
| `openFile` |  | 3–any (sweep) | 0 |
| `saveFileAs` |  | 3–any (sweep) | 0 |
| `setButtonHelp` |  | 3 (sweep) | 0 |
| `setMainWindow` |  | 1 (sweep) | 2 |
| `setStatusField` |  |  | 0 |
| `setToolCommand` |  | 3–4 (sweep) | 0 |
| `setToolWinPos` |  |  | 0 |
| `showToolWin` |  | 1 (sweep) | 0 |
| `showToolWinAll` |  |  | 0 |

## DynamicDataPlugin

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `CampaignEcho` | CampaignEcho() | 0 (usage) | 0 |
| `CampaignLoad` | CampaignLoad(&lt;campaign>,&lt;playerName>) | 2 (usage) | 0 |
| `dynDataReadClassType` | dynDataReadClassType(&lt;fileName>); | 1 (usage) | 0 |
| `dynDataReadObject` | dynDataReadObject(&lt;objectName>, &lt;fileName>); | 2 (usage) | 0 |
| `dynDataWriteClassType` | dynDataWriteClassType(className, &lt;fileName>); | 2 (usage) | 0 |
| `dynDataWriteObject` |  | 2 (sweep) | 0 |
| `EncyclopediaEcho` | EncyclopediaEcho() | 0 (usage) | 0 |
| `EncyclopediaFlush` | EncyclopediaFlush() | 0 (usage) | 0 |
| `EncyclopediaLoad` | EncyclopediaLoad(&lt;filename>) | 1 (usage) | 0 |
| `EncyclopediaWrite` | encyclopediaWrite(&lt;dest filename> | 1 (sweep) | 2 |
| `FlushPilots` | FlushPilots() | 0 (usage) | 2 |
| `GameLoad` | gameLoad(&lt;filename>) | 1 (usage) | 0 |
| `GameSave` | gameSave(&lt;filename>) | 1 (usage) | 0 |
| `GameSetSquadMate` | gameSetSquadMate(&lt;1-3>, &lt;name of pilot>) | 2 (usage) | 0 |
| `GameSetVehicle` | gameSetVehicle(&lt;0-3>, &lt;*.fvh or *.veh>) | 2 (usage) | 0 |
| `MissionBriefEcho` | MissionBriefEcho() | 0 (usage) | 0 |
| `MissionBriefFlush` | MissionBriefFlush() | 0 (usage) | 1 |
| `MissionBriefLoad` | MissionBriefLoad() | 0 (usage) | 0 |
| `scanXEcho` | scanXEcho() | 0 (usage) | 0 |
| `scanXFlush` | scanXFlush() | 0 (usage) | 0 |
| `scanXLoad` | scanXLoad(&lt;filename>) | 1 (usage) | 0 |
| `scanXWrite` | scanXWrite(&lt;dest filename> | 1 (sweep) | 2 |

## GFXPlugin: video

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `flushTextureCache` | flushTextureCache: simCanvasName |  | 14 |
| `isFullscreenMode` |  |  | 0 |
| `isGfxDriver` |  | 2 (sweep) | 0 |
| `isVirtualFS` | isVirtualFS: simCanvasName | 1 (sweep) | 0 |
| `listDevices` |  |  | 0 |
| `lockWindowSize` | lockWindowSize: simCanvasName | 1 (sweep) | 0 |
| `messageCanvasDevice` | messageCanvasDevice: simCanvasName string |  | 1 |
| `nextRes` | nextRes: simCanvasName | 1 (sweep) | 0 |
| `prevRes` | prevRes: simCanvasName | 1 (sweep) | 0 |
| `resetUpdateRegion` | resetUpdateRegion: simCanvasName |  | 0 |
| `screenShot` |  |  | 0 |
| `setFSResolution` | setFSResolution: simCanvasName CxC | 2 (sweep) | 0 |
| `setFullscreenDevice` | setFullscreenDevice: simCanvasName deviceName | 2 (sweep) | 1 |
| `setFullscreenMode` | setFullscreenMode: simCanvasName (true/false) |  | 0 |
| `setGamma` | setGamma: simCanvasName gammaValue | 2 (sweep) | 0 |
| `setScreenShotSeq` |  |  | 0 |
| `setWindowedDevice` | setWindowedDevice: simCanvasName deviceName | 2 (sweep) | 0 |
| `setWindowSize` | setWindowSize: simCanvasName width height | 3 (sweep) | 0 |
| `swapSurfaces` | swapSurfaces: simCanvasName | 1 (sweep) | 0 |
| `testDevice` | testDevice &lt;deviceName> | 1 (sweep) | 0 |
| `unlockWindowSize` | unlockWindowSize: simCanvasName | 1 (sweep) | 0 |

## SoundFXPlugin: sound

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `newSfx` |  |  | 1 |
| `sfxAdd2DProfile` | sfxAdd2DProfile( id, baseVolume, [flags] ) |  | 4 |
| `sfxAdd3DProfile` | sfxAdd3DProfile( id, baseVolume, minDist, maxDist, [coneVolume, coneInside, coneOutside, vector.x, vector.y, vector.z,] [flags] | 4–11 (sweep) | 12 |
| `sfxAddPair` | sfxAddPair( id, profileId, wav_name. [0.0-1.0 priority] ) | 3–4 (usage) | 228 |
| `sfxClose` |  |  | 0 |
| `sfxGetFormat` |  |  | 0 |
| `sfxGetMaxBuffers` |  |  | 0 |
| `sfxMute` | sfxMute( true/false ); | 1 (usage) | 0 |
| `sfxOpen` |  |  | 0 |
| `sfxPlay` | sfxPlay handle = %d | 1 (sweep) | 0 |
| `sfxQuery` |  |  | 0 |
| `sfxRemovePair` |  |  | 0 |
| `sfxRemoveProfile` |  |  | 0 |
| `sfxSetFormat` | sfxSetFormat kHz bits bool(stereo) |  | 1 |
| `sfxSetListenerPosition` | sfxSetListenerPosition x y z | 3 (sweep) | 0 |
| `sfxSetMaxBuffers` |  |  | 0 |
| `sfxSetPan` | sfxSetPan id fPan(-1.0 to +1.0) |  | 0 |
| `sfxSetPosition` | sfxSetPosition id x y z | 4 (sweep) | 0 |
| `sfxSetVolume` | sfxSetVolume float {SFX_HANDLE} |  | 0 |
| `sfxStop` | sfxStop id | 1 (sweep) | 0 |

## MissionPlugin

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `addMissionButton` | addMissionButton buttonName bitmap helpString commandA commandB | 5 (sweep) | 0 |
| `isMissionButtonChecked` | isMissionButtonChecked [name] | 0–1 (sweep) | 0 |
| `isMissionButtonEnabled` | isMissionButtonEnabled [name] | 0–1 (sweep) | 0 |
| `MissionAddObject` | MissionAddObject: Must call MissionCreate first | 1 (sweep) | 0 |
| `MissionCreateObject` | MissionCreateObject: failed argument list |  | 1 |
| `missionLoadObjectPersist` | missionLoadObjectPersist: parentobj filename | 2 (sweep) | 1 |
| `MissionLoadObjects` | MissionLoadObjects fileName.mis | 1 (sweep) | 0 |
| `MissionRegObject` | MissionRegObject: Must call MissionCreate first |  | 577 |
| `MissionRegTerrain` | MissionRegTerrain: Must call MissionCreate first |  | 30 |
| `MissionRegType` | MissionRegType: Must call MissionCreate first | 2 (sweep) | 5 |
| `missionSaveObjectPersist` | missionSaveObjectPersist: objName, fileName | 2 (sweep) | 1 |
| `missionSetAutoSaveInterval` | missionSetAutoSaveInterval: &lt; minutes > - 0 to turn off | 1 (sweep) | 0 |
| `missionSetAutoSaveName` | missionSetAutoSaveName: &lt; autosave.mis > | 1 (sweep) | 0 |
| `missionUndoMoveRotate` | missionUndoMoveRotate: must call MissionCreate first |  | 0 |
| `newMissionGroup` | newMissionGroup MissionGroup already exists |  | 0 |
| `removeMissionButton` | removeMissionButton [buttonName] | 0–1 (sweep) | 0 |
| `removeMissionButtons` | removeMissionButtons: failed to remove button(s) |  | 0 |
| `setMissionButtonChecked` | setMissionButtonChecked [name] [true\|false] |  | 0 |
| `setMissionButtonEnabled` | setMissionButtonEnabled [name] [true\|false] |  | 0 |

## SimInputPlugin: key and action binding

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `bind` | bind keyboard[0-n] [make, break] {ctrl, alt, shift} {ascii, keyName} |  | 45 |
| `bindAction` | bindAction keyboard[0-n] [make, break] {ctrl, alt, shift} {ascii, keyName} |  | 815 |
| `bindCommand` | bindCommand keyboard[0-n] [make, break] {ctrl, alt, shift} {ascii, keyName} |  | 30 |
| `defineKey` | defineKey expected 4 parameters |  | 120 |
| `editActionMap` |  |  | 20 |
| `getInputDeviceInfo` |  | 1 (sweep) | 0 |
| `inputActivate` | inputActivate {[all/joystick/mouse/keyboard/device][0-n]} |  | 3 |
| `inputCapture` |  |  | 0 |
| `inputClose` |  |  | 0 |
| `inputDeactivate` | inputDeactivate {[joystick/mouse/keyboard/device][0-n]} |  | 1 |
| `inputOpen` |  |  | 0 |
| `inputRelease` |  |  | 0 |
| `listInputDevices` |  |  | 0 |
| `newActionMap` |  |  | 11 |
| `newInputManager` |  |  | 0 |
| `saveActionMap` | saveactionMap filename.cs mapname1 {mapname2 ...} |  | 0 |
| `saveInputDeviceInfo` |  | 1 (sweep) | 0 |
| `unbind` | unbind keyboard[0-n] [make, break] {ctrl, alt, shift} {ascii, key} |  | 2 |

## LSPlugin

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `LS::addCommand` |  |  | 55 |
| `LS::addRule` |  |  | 0 |
| `LS::addTerrainTexture` |  |  | 0 |
| `LS::addTerrainType` |  |  | 0 |
| `LS::ApplyLandScape` |  |  | 2 |
| `LS::ApplyTextures` |  |  | 2 |
| `LS::Create` |  |  | 1 |
| `LS::createGridFile` |  |  | 0 |
| `LS::Editor` |  |  | 1 |
| `LS::flushCommands` |  |  | 2 |
| `LS::flushRules` |  |  | 0 |
| `LS::flushTextures` |  |  | 0 |
| `LS::flushTypes` |  |  | 0 |
| `LS::parseCommands` |  |  | 2 |
| `LS::Rules` |  |  | 0 |
| `LS::Script` |  |  | 0 |
| `LS::Textures` |  |  | 1 |

## RedbookPlugin: CD audio

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `newRedbook` |  | 2 (sweep) | 0 |
| `rbClose` |  | 1 (sweep) | 0 |
| `rbEject` |  | 1 (sweep) | 0 |
| `rbGetStatus` |  |  | 0 |
| `rbGetTrackCount` | rbGetTrackCount &lt;obj Id> | 1 (sweep) | 0 |
| `rbGetTrackInfo` | rbGetTrackInfo &lt;obj Id> &lt;track num> | 2 (sweep) | 0 |
| `rbGetTrackPosition` | rbGetTrackPosition &lt;obj Id> | 1 (sweep) | 0 |
| `rbGetVolume` | rbGetVolume &lt;obj Id> | 1 (sweep) | 0 |
| `rbOpen` |  | 3 (sweep) | 0 |
| `rbPause` | rbPause &lt;obj Id> | 1 (sweep) | 0 |
| `rbPlay` | rbPlay &lt;obj Id> &lt;track num> | 2 (sweep) | 0 |
| `rbResume` | rbResume &lt;obj Id> | 1 (sweep) | 0 |
| `rbRetract` |  | 1 (sweep) | 0 |
| `rbSetPlayMode` | rbSetPlayMode &lt;obj Id> &lt;play mode [0=oneshot, 1=loop, 2=continuous]> | 2 (sweep) | 0 |
| `rbSetVolume` | rbSetVolume &lt;obj Id> &lt;volume> | 2 (sweep) | 0 |
| `rbStop` | rbStop &lt;obj Id> | 1 (sweep) | 0 |

## IRCPlugin

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `ircConnect` | ircConnect( ircServerAddress, {port} ); | 1–2 (usage) | 0 |
| `ircDisconnect` | ircDisconnect(); | 0 (usage) | 0 |
| `ircEcho` | ircEcho( {all\|system\|current\|none} ); | 0–1 (usage) | 0 |
| `ircListChannels` |  |  | 0 |
| `ircListPeople` |  |  | 0 |
| `ircName` | ircName( realname ); | 1 (usage) | 0 |
| `ircNick` | ircNick( nickname ); | 1 (usage) | 0 |
| `ircSend` | ircSend( "message" ); | 1 (usage) | 0 |
| `ircSetChannel` | ircSetChannel( channel_name ); | 1 (usage) | 0 |
| `ircWho` |  |  | 0 |

## MEObjectList: the mission editor object tree (the prefix is the control name)

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `MissionObjectList::AddDisplayGroup` |  |  | 2 |
| `MissionObjectList::Apply` |  |  | 1 |
| `MissionObjectList::ClearDisplayGroups` |  |  | 2 |
| `MissionObjectList::ClearSelection` |  |  | 0 |
| `MissionObjectList::ExpandToObject` |  |  | 0 |
| `MissionObjectList::Inspect` |  |  | 4 |
| `MissionObjectList::SelectObject` |  |  | 0 |
| `MissionObjectList::SetSelMode` |  |  | 1 |
| `MissionObjectList::UnselectObject` |  |  | 0 |

## MovPlayPlugin: movies

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `closeMovie` | closeMovie &lt;movObjId> | 1 (sweep) | 0 |
| `newMovPlay` | newMovPlay &lt;objId> | 1 (sweep) | 0 |
| `openMovie` | openMovie &lt;movObjId> &lt;avi, mpg, mov file> | 2 (sweep) | 0 |
| `pauseMovie` | pauseMovie &lt;movObjId> | 1 (sweep) | 0 |
| `playMovie` | playMovie &lt;movObjId> | 1 (sweep) | 0 |
| `playMovieToComp` | playMovieToComp &lt;movObjId> | 1 (sweep) | 0 |
| `stopMovie` | stopMovie &lt;movObjId> | 1 (sweep) | 0 |

## NetPlugin: connections, demos

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `connect` | Connect: &lt;net_address> | 1 (sweep) | 2 |
| `disconnect` | Disconnect: no CSDelegate. |  | 1 |
| `DNet::TranslateAddress` |  |  | 0 |
| `logPacketStats` |  |  | 0 |
| `net::kick` |  |  | 1 |
| `netStats` |  |  | 0 |
| `playDemo` | PlayDemo: no CSDelegate. |  | 0 |

## TerrainPlugin: terrain objects

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `lightTerrain` | lightTerrain: objectName [minx miny maxx maxy] | 1–5 (sweep) | 1 |
| `reCalcCRC` |  |  | 2 |
| `saveTerrain` | saveTerrain: objectName volumeName | 2 (sweep) | 2 |
| `setTerrainContainer` | setTerrainContainer NEEDS: objectName Gravity Drag Height | 4 (sweep) | 0 |
| `setTerrainDetail` | setTerrainDetail: objectName perspectiveDist screenSquareSize | 3 (sweep) | 2 |
| `setTerrainVisibility` | setTerrainVisibility: objectName visibleDist hazeDist hazeVerticalMin hazeVerticalMax |  | 1 |

## SkyPlugin

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `globeLines` |  |  | 0 |
| `loadSky` |  |  | 0 |
| `setSkyMaterialListTag` |  |  | 8 |
| `setStarsVisibility` |  |  | 8 |
| `showLowerStars` |  |  | 0 |

## InputConfig: input configuration screens

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `icActionAllowed` | icActionAllowed(&lt;action tag>); | 1 (usage) | 76 |
| `icDefaultAxialAction` | icDefaultAxialAction(&lt;action tag>, &lt;axisFlipped>, &lt;deadzone>, &lt;scale>, &lt;centered>, &lt;rangeType;linear;squared;cubed>, &lt;optional moreInfoDesc>); |  | 16 |
| `icDefaultButtonAction` | icDefaultButtonAction(&lt;action tag>, &lt;make-break paired>, &lt;make value>, &lt;break value>, &lt;optional moreInfoDesc>); |  | 123 |
| `icEchoDefaultActionTable` |  |  | 0 |
| `icNewActionMapType` | icNewActionMapType(&lt;action map desc>, &lt;sae name>); | 2 (usage) | 3 |

## SimTreePlugin: object tree inspector

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `simTreeAddSet` | simTreeAddSet: TreeName TargetSimSet [TargetSimSet...] | 2–any (sweep) | 2 |
| `simTreeCreate` | simTreeCreate: TreeName parentWindowName [Server\|Client] |  | 2 |
| `simTreeRegBitmaps` | simTreeRegBitmaps: TreeName bitmap1.bmp [bitmapn.bmp] ... | 2–any (sweep) | 10 |
| `simTreeRegClass` |  |  | 10 |
| `simTreeRegScript` | simTreeRegScript: TreeName menuText scriptName |  | 16 |

## MEPopup: pop-up list controls

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `Popup::addLine` |  |  | 8 |
| `Popup::clear` |  |  | 8 |
| `Popup::getSelected` |  |  | 3 |
| `Popup::setSelected` |  |  | 8 |

## MEPopupButton

| Command | Usage text in the exe | Args | Stock |
|---|---|---|---|
| `PopupButton::makeCurrent` |  |  | 1 |
