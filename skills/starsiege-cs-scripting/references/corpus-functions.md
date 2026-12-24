# Script functions that other scripts call

Counted from 4812 Starsiege scripts (stock 293, dynamix 782, installs 364, community 3373): **stock** are the scripts shipped with the game, **dynamix** the scripts of Dynamix's other discs (the betas, the German and French discs), **installs** scripts found in players' installs that are not stock, **community** the rest.
Functions defined in a script and called from other files, most relied-on first. "defined in" names the stock file
when there is one (a library function), else a community file. An engine command that some script defines again
(117 names, such as `getTeam` or `randomInt`) is left out: its calls are calls of the command (its card in
`corpus-usage.md` says "also defined as a script function").

| function | parameters | defined in | called from scripts (stock / dynamix / installs / community) |
|---|---|---|---|
| `marsSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 15, dynamix 5, installs 9, community 452 |
| `Zen::work` | `(%trigger, %object, %healRate, %ammoRate, %reset, %shutdown)` | [stock] multiplayerStdLib.cs (+10 other definitions) | stock 8, dynamix 23, installs 10, community 293 |
| `Zen::onEnter` | `(%trigger, %object, %message, %isReady, %countdown)` | [stock] multiplayerStdLib.cs (+8 other definitions) | stock 7, dynamix 22, installs 10, community 240 |
| `antiTeamKill` | `(%offender)` | [stock] multiplayerStdLib.cs (+5 other definitions) | stock 3, dynamix 4, installs 7, community 251 |
| `vehicle::onDestroyedLog` | `(%destroyed, %destroyer)` | [stock] missionStdLib.cs (+14 other definitions) | stock 3, dynamix 3, installs 9, community 242 |
| `temperateSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 6, dynamix 4, community 181 |
| `titanSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 6, dynamix 2, community 164 |
| `windSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 10, dynamix 5, installs 9, community 135 |
| `kick` | `(%playerId, %reason)` | [stock] stdlib.cs (+11 other definitions) | stock 2, dynamix 2, community 145 |
| `timeDifference` | `(%t1, %t2)` | [stock] multiplayerStdLib.cs (+11 other definitions) | stock 5, dynamix 1, installs 9, community 133 |
| `iceSounds` | `()` | [stock] missionStdLib.cs (+6 other definitions) | stock 6, dynamix 4, installs 1, community 120 |
| `initGlobalVars` | `()` | [stock] CTFstdLib.cs (+71 other definitions) | stock 7, dynamix 11, community 108 |
| `randomTransport` | `(%object, %x1, %y1, %x2, %y2)` | [stock] multiplayerStdLib.cs (+8 other definitions) | stock 4, dynamix 8, community 110 |
| `updatePlanetInventory` | `(%key)` | [stock] missionStdLib.cs (+11 other definitions) | stock 35, dynamix 67, community 11 |
| `desertSounds` | `()` | [stock] missionStdLib.cs (+6 other definitions) | stock 4, installs 2, community 78 |
| `venusSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 4, dynamix 3, community 74 |
| `plutoSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 4, dynamix 5, community 63 |
| `earthquakeSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 5, dynamix 3, community 64 |
| `genericDrone` | `(%cargoCount)` | [stock] datDroneGeneric.cs (+7 other definitions) | stock 12, dynamix 13, installs 24, community 12 |
| `player::onAddLog` | `(%this)` | [stock] missionStdLib.cs (+16 other definitions) | stock 1, dynamix 6, community 48 |
| `clearGeneralOrders` | `()` | [stock] missionStdLib.cs (+10 other definitions) | stock 11, dynamix 21, community 20 |
| `moonSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 4, community 48 |
| `mercurySounds` | `()` | [stock] missionStdLib.cs (+6 other definitions) | stock 5, dynamix 3, community 43 |
| `checkBoundary` | `(%dir, %obj1, %obj2, %distance, %callback, %time)` | [stock] missionStdLib.cs (+13 other definitions) | stock 13, dynamix 23, community 11 |
| `guiLoad` | `(%a)` | [stock] stdlib.cs (+15 other definitions) | community 41 |
| `stormSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 1, dynamix 2, community 38 |
| `blast` | `(%exploder, %range, %damage, %exclude)` | [stock] multiplayerStdLib.cs (+11 other definitions) | stock 1, dynamix 11, community 27 |
| `vehicle::salvage` | `(%this)` | [stock] missionStdLib.cs (+11 other definitions) | stock 8, dynamix 20, community 6 |
| `Zen::onLeave` | `(%trigger, %object)` | [stock] multiplayerStdLib.cs (+8 other definitions) | stock 1, dynamix 11, community 22 |
| `europaSounds` | `()` | [stock] missionStdLib.cs (+6 other definitions) | stock 1, community 29 |
| `console::mute` | `(%bool)` | [community] Nova_Core.cs (+2 other definitions) | community 28 |
| `createAmbientSoundSource` | `(%source, %range, %minTime, %maxTime)` | [stock] missionStdLib.cs (+6 other definitions) | community 28 |
| `addToAmbientSoundSource` | `(%source, %soundFile, %soundProfile)` | [stock] missionStdLib.cs (+6 other definitions) | community 28 |
| `MIConfigCosts::checkValue` | `(%vehicle)` | [community] MIConfigCosts.cs (+2 other definitions) | community 27 |
| `warp` | `(%obj1, %obj2)` | [stock] multiplayerStdLib.cs (+8 other definitions) | dynamix 4, community 23 |
| `initScoreBoard` | `()` | [stock] DMstdLib.cs (+315 other definitions) | stock 2, dynamix 9, installs 4, community 9 |
| `meteorSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 2, dynamix 2, community 20 |
| `teamToColor` | `(%team)` | [stock] CTFstdLib.cs (+18 other definitions) | stock 2, community 22 |
| `adjTeamCount` | `(%team, %amount)` | [stock] CTFstdLib.cs (+13 other definitions) | stock 2, community 22 |
| `onMissionLoad` | `()` | [stock] missionStdLib.cs (+1318 other definitions) | stock 2, dynamix 9, installs 4, community 8 |
| `setFlag` | `(%team, %bool)` | [stock] CTFstdLib.cs (+16 other definitions) | stock 2, community 21 |
| `ME::RegisterObject` | `(%group, %name, %func, %a1, %a2, %a3, %a4, %a5, %a6, %a7, %a8, %a9, %a10)` | [stock] editor.cs (+6 other definitions) | stock 1, dynamix 1, installs 1, community 17 |
| `getTeamPlayerCount` | `(%team)` | [stock] CTFstdLib.cs (+15 other definitions) | community 20 |
| `colorToTeam` | `(%color)` | [stock] CTFstdLib.cs (+15 other definitions) | community 20 |
| `playerDropsFlag` | `(%vehicle)` | [stock] CTFstdLib.cs (+17 other definitions) | community 20 |
| `OVMissionStart` | `()` | [community] scripts/OVStdLib.cs (+4 other definitions) | community 19 |
| `OVMissionLoad` | `()` | [community] scripts/OVStdLib.cs (+4 other definitions) | community 19 |
| `onMissionPreLoad` | `()` | [stock] missionStdLib.cs (+31 other definitions) | stock 2, dynamix 5, installs 4, community 7 |
| `SETUP::echo` | `(%this)` | [community] SSLoad.cs | community 18 |
| `alarmSoundsOn` | `(%center, %sound)` | [stock] missionStdLib.cs (+5 other definitions) | stock 3, dynamix 2, community 12 |
| `dropMeteor` | `(%type, %rate, %count, %xHigh1, %yHigh1, %xHigh2, %yHigh2, %xLow1, %yLow1, %xLow2, %yLow2)` | [stock] multiplayerStdLib.cs (+7 other definitions) | stock 1, community 16 |
| `duel::onMissionLoad` | `()` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duel::onMissionStart` | `()` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duel::onMissionEnd` | `()` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duelPlayer::onAdd` | `(%player)` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duelVehicle::onAdd` | `(%vehicleId)` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duelVehicle::onAttacked` | `(%attacked, %attacker)` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duelVehicle::onScan` | `(%scanned, %scanner)` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duelVehicle::onTargeted` | `(%target, %vehicleId)` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `duelVehicle::onDestroyed` | `(%destroyed, %destroyer)` | [community] duelStdLib.cs (+1 other definitions) | community 17 |
| `GSE::preLoadVeh` | `(%mission, %situation, %pilot, %team, %at, %dist)` | [community] QSS_libVehicles.cs | community 17 |
| `logStandardMissionStart` | `()` | [stock] missionStdLib.cs (+14 other definitions) | stock 1, community 15 |
| `EDMonMissionStart` | `()` | [community] Elimination.cs | community 16 |
| `loadMission` | `(%mission)` | [stock] stdlib.cs (+15 other definitions) | stock 1, dynamix 5, installs 2, community 8 |
| `_` | `(%v, %n)` | [community] Nova_Lib.cs (+7 other definitions) | community 15 |
| `QSSP::win` | `()` | [community] QSS_libSequence_Haunts.cs (+2 other definitions) | community 15 |
| `flt` | `(%flt)` | [community] Nova_Core.cs (+2 other definitions) | community 15 |
| `RocksPlayerOnAdd` | `(%player)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 14 |
| `alarmSoundsOff` | `(%center)` | [stock] missionStdLib.cs (+5 other definitions) | stock 2, dynamix 2, community 10 |
| `stringM::explode` | `(%string, %delim, %arr)` | [community] stringManager.cs (+3 other definitions) | community 14 |
| `Nova::getHudObjects` | `()` | [community] Nova_LibExt.cs (+4 other definitions) | community 13 |
| `enableNavMarker` | `(%marker, %who)` | [stock] missionStdLib.cs (+6 other definitions) | stock 2, dynamix 2, community 9 |
| `Nova::reloadScriptData` | `()` | [community] Nova_Databases.cs (+4 other definitions) | community 13 |
| `IsNumeric` | `(%v)` | [community] ClientScript.cs (+2 other definitions) | community 13 |
| `displayPercentage` | `(%this, %percentage)` | [stock] multiplayerStdLib.cs (+6 other definitions) | dynamix 9, community 4 |
| `Nova::findGuiTagControl` | `(%groupID, %tagID)` | [community] Nova_LibExt.cs (+5 other definitions) | community 12 |
| `onMissionCompleted` | `(%string, %speech)` | [stock] training/training_fns.cs (+1 other definitions) | stock 4, dynamix 8 |
| `msay` | `(%channel, %client, %string, %wave)` | [stock] training/training_fns.cs (+1 other definitions) | stock 4, dynamix 8 |
| `Nova::initConstructors` | `()` | [community] Nova_Lib.cs (+7 other definitions) | community 12 |
| `Nova::setTerrainVisibilities` | `()` | [community] Nova_LibExt.cs (+5 other definitions) | community 11 |
| `modloadergui::onOpen` | `()` | [community] Nova_Lib.cs (+7 other definitions) | community 11 |
| `repeatGeneralOrder` | `(%playerId, %order)` | [stock] missionStdLib.cs (+5 other definitions) | stock 5, dynamix 4, community 2 |
| `repath::append` | `(%dir, %cd)` | [community] Nova_Lib.cs (+7 other definitions) | community 11 |
| `tellIt` | `(%subject, %do, %object, %speed, %formation, %leader)` | [community] GSE_libPreLoad.cs (+4 other definitions) | community 11 |
| `cos` | `(%angle)` | [community] scripts/trigonometrystdlib.cs (+14 other definitions) | community 10 |
| `sin` | `(%angle)` | [community] scripts/trigonometrystdlib.cs (+14 other definitions) | community 10 |
| `actorTalks` | `(%actorId, %txt, %snd)` | [stock] campaign/Human/HA1.cs (+38 other definitions) | community 10 |
| `strAlignR` | `(%count, %string)` | [community] scripts/DUAL_newFunctions.cs (+7 other definitions) | community 10 |
| `ensureNavPointSet` | `(%nav_point)` | [stock] training/training_fns.cs (+1 other definitions) | stock 3, dynamix 6 |
| `String::Char` | `(%string, %index)` | [community] Nova_Lib.cs (+7 other definitions) | community 9 |
| `Nova::getGuiObjectPosition` | `(%id)` | [community] Nova_LibExt.cs (+5 other definitions) | community 9 |
| `Nova::purgeControlAndAttach` | `()` | [community] Nova_LibExt.cs (+5 other definitions) | community 8 |
| `getOrdinal` | `(%highPlace)` | [community] multiplayer/WhackAApoc.cs (+13 other definitions) | community 8 |
| `me` | `()` | [dynamix] STARSIEG/SCRIPTS/STDLIB.CS (+7 other definitions) | stock 1, dynamix 1, installs 2, community 4 |
| `logIt` | `(%_1, %_2, %_3, %_4, %_5, %_6, %_7, %_8, %_9, %_10, %_11, %_12, %_13, %_14, %_15)` | [community] missionStdLib.cs | community 8 |
| `RocksVehicleOnAdd` | `(%vehicle)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 8 |
| `RocksVehicleOnDestroyed` | `(%destroyed, %destroyer)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 8 |
| `SEAIHC::isDead` | `(%id)` | [community] generated/Campaign/Human/seai_human_pr.. | community 8 |
| `SEAIHuman::log` | `(%text)` | [community] generated/Campaign/Human/seai_human_ta.. | community 8 |
| `modloader::buildFactoryList` | `()` | [community] Nova_LibExt.cs (+5 other definitions) | community 8 |
| `newGUIObject` | `(%name, %class, %x, %y, %width, %height, %conVar, %conCmd)` | [community] Nova_LibExt.cs (+7 other definitions) | community 8 |
| `UPCTicker` | `()` | [community] Nova_LibExt.cs (+5 other definitions) | community 8 |
| `getAngle` | `(%x1, %y1, %x2, %y2)` | [community] scripts/trigonometrystdlib.cs (+14 other definitions) | community 8 |
| `Nova::getPing` | `()` | [community] Nova_NetLib.cs (+4 other definitions) | community 7 |
| `objsetteam` | `(%t)` | [community] multiplayer/objlib.cs | community 7 |
| `objsetorigin` | `(%x, %y, %z, %r)` | [community] multiplayer/objlib.cs | community 7 |
| `objsimshapegroup` | `(%id, %name)` | [community] multiplayer/objlib.cs | community 7 |
| `lobj` | `(%id, %name, %type, %shape, %dx, %dy, %dz, %dr)` | [community] multiplayer/objlib.cs | community 7 |
| `nobj` | `(%id, %name, %type, %shape, %dx, %dy, %dz, %dr)` | [community] multiplayer/objlib.cs | community 7 |
| `objdpgroup` | `()` | [community] multiplayer/objlib.cs | community 7 |
| `OCVonMissionStart` | `()` | [community] ovcStdlib.cs | community 7 |
| `OVConMissionLoad` | `()` | [community] ovcStdlib.cs | community 7 |
| `ME::Move` | `(%speed, %rot, %turbo)` | [stock] move.cs (+5 other definitions) | stock 1, dynamix 2, installs 2, community 2 |
| `ted` | `(%window)` | [stock] ted.cs (+22 other definitions) | stock 1, dynamix 2, installs 2, community 2 |
| `logDrop` | `(%this)` | [community] missionStdLib.cs | community 7 |
| `SEAIHA3::isDead` | `(%id)` | [community] mod/seai_campaign_probe.cs | community 7 |
| `SEAI::log` | `(%text)` | [community] mod/seai_tactics.cs | community 7 |
| `Nova::loadTextureHashes` | `(%directory)` | [community] Nova_Lib.cs (+7 other definitions) | community 7 |
| `guiMouse` | `()` | [stock] stdlib.cs (+15 other definitions) | community 7 |
| `Nova::reloadBaseClient` | `()` | [community] Nova_LibExt.cs (+5 other definitions) | community 7 |
| `Nova::externalSetCollMeshColors` | `()` | [community] Nova_LibExt.cs (+4 other definitions) | community 7 |
| `modLoader::Logger::newEntry` | `(%type, %string)` | [community] Nova_Lib.cs (+7 other definitions) | community 7 |
| `saveMission` | `(%missionFile)` | [stock] stdlib.cs (+13 other definitions) | stock 1, dynamix 1, installs 2, community 3 |
| `antistealth` | `(%this, %inout)` | [community] maps/DF_RemoteLib.cs | community 7 |
| `Nova::batchGenerateTextureHasher` | `()` | [community] Nova_Lib.cs (+7 other definitions) | community 6 |
| `objgetteambase` | `()` | [community] multiplayer/objlib.cs | community 6 |
| `setAllowedItems` | `()` | [stock] console.cs (+135 other definitions) | stock 1, installs 2, community 3 |
| `QSSP::objective2` | `(%status)` | [community] QSS_libSequence_Traces.cs (+1 other definitions) | community 6 |
| `QSSP::objective1` | `(%status)` | [community] QSS_libSequence_Traces.cs (+1 other definitions) | community 6 |
| `onMissionFailed` | `(%pause, %order_disregarded)` | [stock] training/training_fns.cs (+1 other definitions) | stock 2, dynamix 4 |
| `cinnamonServer` | `(%bas, %tzd, %car, %pdm, %spc)` | [community] cinnamon.cs (+1 other definitions) | community 6 |
| `winEvent` | `(%team)` | [stock] CTFstdLib.cs (+15 other definitions) | community 6 |
| `String::getSubStr` | `(%string, %start, %length)` | [community] Nova_Lib.cs (+7 other definitions) | community 6 |
| `RocksMissiles` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 6 |
| `SEAIHC::validContext` | `()` | [community] generated/Campaign/Human/seai_human_pr.. | community 6 |
| `Mercs::round` | `(%number)` | [community] MercsInc.cs (+15 other definitions) | community 6 |
| `Mercs::fillMissionList` | `()` | [community] MercsInc.cs (+9 other definitions) | community 6 |
| `Nova::FlushCanvas` | `()` | [community] Nova_OpenGL.cs (+6 other definitions) | community 6 |
| `Nova::executeEvent` | `(%object_str, %class_str, %event_str, %handle1, %handle2)` | [community] Nova_OverridesLib.cs (+2 other definitions) | community 6 |
| `Nova::createShellCullers` | `()` | [community] Nova_OpenGL.cs (+6 other definitions) | community 6 |
| `Nova::initScriptGLContext` | `()` | [community] Nova_OpenGL.cs (+6 other definitions) | community 6 |
| `repath::remove` | `(%dir)` | [community] Nova_Lib.cs (+7 other definitions) | community 6 |
| `Nova::playerNameToID` | `(%playerName)` | [community] Nova_NetLib.cs (+4 other definitions) | community 6 |
| `Nova::UpscaledGUI` | `()` | [community] Nova_OpenGL.cs (+6 other definitions) | community 6 |
| `SEAIHA4::isDead` | `(%id)` | [community] generated/Campaign/Human/seai_ha4_prob.. | community 6 |
| `SEAI4::log` | `(%text)` | [community] generated/Campaign/Human/seai_ha4_tact.. | community 6 |
| `QSSP::offCourse` | `()` | [community] QSS_libSequence_Haunts.cs | community 6 |
| `QSSP::bell` | `()` | [community] QSS_libSequence_Haunts.cs (+2 other definitions) | community 6 |
| `spawnRandomVehicle` | `(%targetedPlayer)` | [installs] mkswar.cs (+4 other definitions) | installs 5, community 1 |
| `Mercs::statRoll` | `(%number, %sides)` | [community] MercsInc.cs (+14 other definitions) | community 6 |
| `WARP::transV` | `(%player, %dest, %variance)` | [community] BoPMaps/multiplayer/BoPstdlib.cs | community 6 |
| `lightSounds` | `()` | [community] missionStdLib.cs (+1 other definitions) | community 6 |
| `noCheapWeapons` | `()` | [community] maps/DF_RemoteLib.cs | community 6 |
| `QSSP::lose` | `(%how, %v, %d)` | [community] QSS_libSequence_Haunts.cs (+2 other definitions) | community 6 |
| `objdpcircle` | `(%dpgid, %n, %rad, %dx, %dy, %dz, %dr)` | [community] multiplayer/objlib.cs | community 5 |
| `abs` | `(%number)` | [community] scripts/trigonometrystdlib.cs (+98 other definitions) | community 5 |
| `selectNavMarker` | `(%marker)` | [stock] missionStdLib.cs (+6 other definitions) | stock 3, dynamix 2 |
| `AnimateBeams` | `(%this, %Object)` | [community] nightfall_v1.1/Multiplayer/AI_CybriTro.. (+4 other definitions) | community 5 |
| `RocksAllowAll` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 5 |
| `RocksMines` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 5 |
| `RocksDisrupters` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 5 |
| `objdpline` | `(%dpgid, %n, %g, %dx, %dy, %dz, %dr)` | [community] multiplayer/objlib.cs | community 5 |
| `countdown` | `()` | [stock] campaign/Human/hd2.cs (+66 other definitions) | community 5 |
| `getStandings` | `(%player)` | [community] NASHERCstdLib.cs (+60 other definitions) | community 5 |
| `startRace` | `()` | [community] NASHERCstdLib.cs (+60 other definitions) | community 5 |
| `MercsIncUnitList::Generator` | `(%difficulty)` | [community] MercsIncUnitList.cs (+2 other definitions) | community 5 |
| `MercsAIList::getPilot` | `(%difficulty)` | [community] MercsIncAIList.cs (+1 other definitions) | community 5 |
| `nameStuff` | `(%x)` | [community] iai/clone.cs (+11 other definitions) | community 5 |
| `Nova::randomStr` | `(%length)` | [community] Nova_Core.cs (+2 other definitions) | community 5 |
| `nameVehicleControllerObjects` | `()` | [community] Nova_LibExt.cs (+5 other definitions) | community 5 |
| `Nova::getVehicleMass` | `(%id, %type)` | [community] Nova_LibExt.cs (+5 other definitions) | community 5 |
| `QSSP::sandal3FireControl` | `()` | [community] QSS_libSequence_Haunts.cs | community 5 |
| `Nova::setGuiObjectFillColor` | `(%id, %index)` | [community] Nova_LibExt.cs (+3 other definitions) | community 5 |
| `Nova::setGuiObjectOpaque` | `(%id, %bool)` | [community] Nova_LibExt.cs (+3 other definitions) | community 5 |
| `SEAIHA4::validContext` | `()` | [community] generated/Campaign/Human/seai_ha4_prob.. | community 5 |
| `missionLog` | `(%_1, %_2, %_3, %_4, %_5, %_6, %_7, %_8, %_9, %_10)` | [stock] missionStdLib.cs (+14 other definitions) | community 5 |
| `QSSP::salvage` | `(%this, %prob)` | [community] QSS_libSequence_Haunts.cs | community 5 |
| `avalancheSounds` | `()` | [stock] missionStdLib.cs (+5 other definitions) | stock 1, dynamix 1, community 3 |
| `tasteVehicle` | `(%this)` | [community] cinnamon.cs | community 5 |
| `addInventory` | `(%which, %where)` | [community] missionStdLib.cs | community 5 |
| `logStandardMissionEnd` | `()` | [stock] missionStdLib.cs (+14 other definitions) | community 5 |
| `objsetverbosity` | `(%v)` | [community] multiplayer/objlib.cs | community 4 |
| `objgetteamcolor` | `()` | [community] multiplayer/objlib.cs | community 4 |
| `cybridBaseSounds` | `(%center, %radius)` | [stock] missionStdLib.cs (+5 other definitions) | stock 1, dynamix 2, community 1 |
| `deselectNavMarker` | `(%marker)` | [stock] missionStdLib.cs (+6 other definitions) | stock 2, dynamix 2 |
| `modloader::appendPilotData` | `()` | [community] Nova_Lib.cs (+7 other definitions) | community 4 |
| `getHypotenuse` | `(%deltaX, %deltaY, %deltaZ)` | [community] scripts/trigonometrystdlib.cs (+25 other definitions) | community 4 |
| `removeSquadmateOrders` | `()` | [stock] missionStdLib.cs (+6 other definitions) | stock 1, dynamix 1, community 2 |
| `RocksHeavies` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 4 |
| `RocksTanks` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 4 |
| `QSSP::allowFire` | `(%a)` | [community] QSS_libSequence_Haunts.cs (+2 other definitions) | community 4 |
| `Nova::guiObjectMove` | `(%id, %direction, %numPixels, %delay)` | [community] Nova_GuiLib.cs (+1 other definitions) | community 4 |
| `PlayerClone::copyVehicle` | `(%player)` | [community] PlayerClone/PlayerClone.cs (+2 other definitions) | community 4 |
| `bigExplosion` | `(%this)` | [stock] multiplayerStdLib.cs (+4 other definitions) | community 4 |
| `RocksPlayerScore` | `(%a)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `logKill` | `(%this2, %this)` | [community] missionStdLib.cs | community 4 |
| `SEAIHA3::validContext` | `()` | [community] mod/seai_campaign_probe.cs | community 4 |
| `RocksVehicleOnScan` | `(%scanned, %scanner)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `RocksPlayerOnRemove` | `(%player)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `RocksVehicleOnTargeted` | `(%targeted, %targeter)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `RocksStructureOnScan` | `(%scanned, %scanner)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `RocksOnMissionPreLoad` | `()` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `RocksOnMissionEnd` | `()` | [community] RocksServerAdmin.cs (+2 other definitions) | community 4 |
| `String::Len` | `(%string)` | [community] Nova_Lib.cs (+7 other definitions) | community 4 |
| `objdpbox` | `(%dpgid, %nc, %nr, %gc, %gr, %dx, %dy, %dz, %dr)` | [community] multiplayer/objlib.cs | community 3 |
| `round` | `(%number)` | [community] scripts/trigonometrystdlib.cs (+77 other definitions) | community 3 |
| `withinDistance` | `(%obj1, %obj2, %distance)` | [stock] multiplayerStdLib.cs (+6 other definitions) | community 3 |
| `setHarvestVariables` | `()` | [community] Harvester Maps/Harv_Desolate.cs (+3 other definitions) | community 3 |
| `modloader::enforceModloader` | `(%playerID)` | [community] Nova_NetLib.cs (+4 other definitions) | community 3 |
| `vehicle::onAdd` | `(%this)` | [stock] DMstdLib.cs (+919 other definitions) | community 3 |
| `onForceToDebrief` | `(%string)` | [stock] training/training_fns.cs (+1 other definitions) | stock 1, dynamix 2 |
| `buildHerc` | `(%id, %techBase, %script)` | [stock] datVehicle.cs (+29 other definitions) | community 3 |
| `buildTank` | `(%id, %techBase, %script)` | [stock] datVehicle.cs (+29 other definitions) | community 3 |
| `RocksLights` | `(%onoff)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 3 |
| `SEAIWorld::valid` | `(%slot)` | [community] mod/seai_tactics.cs | community 3 |
| `checkForPlayersDead` | `()` | [community] sshmaps/Covert_Strike.cs (+166 other definitions) | community 3 |
| `QSSP::seq1` | `()` | [community] Campaign/Traces/TA5.cs (+14 other definitions) | community 3 |
| `QSSP::seq2` | `()` | [community] Campaign/Haunts/gl4.cs (+8 other definitions) | community 3 |
| `QSSP::seq3` | `()` | [community] Campaign/Traces/TA4.cs (+2 other definitions) | community 3 |
| `QSSP::seq4` | `()` | [community] Campaign/Traces/TA3.cs (+1 other definitions) | community 3 |
| `QSSP::actors` | `()` | [community] Campaign/Traces/TA5.cs (+14 other definitions) | community 3 |
| `QSSP::counts` | `()` | [community] Campaign/Traces/TA5.cs (+14 other definitions) | community 3 |
| `QSSP::patrols` | `()` | [community] Campaign/Traces/TA5.cs (+14 other definitions) | community 3 |
| `SEAI4World::valid` | `(%slot)` | [community] generated/Campaign/Human/seai_ha4_tact.. | community 3 |
| `player::onRemoveLog` | `(%this)` | [stock] missionStdLib.cs (+16 other definitions) | community 3 |
| `SEAIHumanWorld::valid` | `(%slot)` | [community] generated/Campaign/Human/seai_human_ta.. | community 3 |
| `Cleaners` | `()` | [community] nightfall_v1.1/Multiplayer/AI_CybriTro.. (+5 other definitions) | community 3 |
| `checkRedropSquad` | `()` | [community] maps/starsiege/multiplayer/h_Boot Camp.. (+67 other definitions) | community 3 |
| `Mercs::makeMission` | `(%missionNum)` | [community] MercsInc.cs (+14 other definitions) | community 3 |
| `Mercs::inscribeMissions` | `()` | [community] MercsInc.cs (+13 other definitions) | community 3 |
| `getArraySize` | `(%array)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | installs 1, community 2 |
| `grabData` | `(%array, %slot)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | installs 1, community 2 |
| `fullheal` | `(%this)` | [community] maps/DF_RemoteLib.cs | community 3 |
| `SEAIHC::log` | `(%text)` | [community] generated/Campaign/Human/seai_human_pr.. | community 3 |
| `QSSP::objective3` | `(%status)` | [community] QSS_libSequence_Traces.cs (+1 other definitions) | community 3 |
| `retaliateAgainstPlayer` | `()` | [community] campaign/post-prometheus/ab4.cs (+1 other definitions) | community 3 |
| `disableNavMarker` | `(%marker)` | [stock] missionStdLib.cs (+6 other definitions) | stock 1, dynamix 1, community 1 |
| `setRules` | `()` | [stock] DMstdLib.cs (+92 other definitions) | community 3 |
| `placeObject` | `(%object, %where)` | [stock] campaign/Cybrid (Advanced)/CA4.cs (+131 other definitions) | community 3 |
| `RocksTeamScore` | `(%a)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 3 |
| `countdownOffenses` | `(%offender)` | [stock] multiplayerStdLib.cs (+4 other definitions) | community 3 |
| `RocksVehicleOnAttacked` | `(%attackee, %attacker)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 3 |
| `RocksVehicleOnArrived` | `(%vehicle, %where)` | [community] RocksServerAdmin.cs (+2 other definitions) | community 3 |
| `endTimer` | `()` | [community] sshmaps/DED_Covert_Strike.cs (+8 other definitions) | community 3 |
| `Nova::determineConsoleFont` | `()` | [community] Nova_LibExt.cs (+1 other definitions) | community 3 |
| `QSSP::cloneMe` | `(%v)` | [community] QSS_libSequence_Haunts.cs (+2 other definitions) | community 3 |
| `QSSP::end` | `()` | [community] Campaign/Haunts/gl3.cs | community 3 |
| `cameraBack` | `()` | [community] GSE_libPreLoad.cs (+2 other definitions) | community 3 |
| `debugLog` | `(%string)` | [community] campaign/post-prometheus/PPcampaignStd.. | community 3 |
| `checkForTeamDead` | `(%team)` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `checkThatTeamReports` | `(%team, %obj1, %task)` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `setTeamMarker` | `(%nav, %status, %team)` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `logPlayerList` | `()` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `fadeToRed` | `()` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `fadeToYellow` | `()` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `reinforcementWave` | `(%team)` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `deletePlayerVehicles` | `()` | [community] MTC MP1/multiCampaignStdlib.cs | community 2 |
| `Qcheck` | `(%pid)` | [community] qban.cs | community 2 |
| `SEAIHuman::withinLoadout` | `(%slot, %distance)` | [community] generated/Campaign/Human/seai_human_ta.. | community 2 |
| `SEAIHumanEngage::managed` | `(%s)` | [community] generated/Campaign/Human/seai_human_en.. | community 2 |
| `SEAIHumanWorld::blocked` | `(%slot, %target, %held)` | [community] generated/Campaign/Human/seai_human_ta.. | community 2 |
| `SEAIEngage::managed` | `(%s)` | [community] mod/seai_engagement.cs | community 2 |
| `RevealOrb` | `()` | [community] nightfall_v1.1/Multiplayer/TDM_Earth_A.. (+1 other definitions) | community 2 |
| `Fireworks` | `()` | [community] nightfall_v1.1/Multiplayer/TDM_Earth_A.. (+5 other definitions) | community 2 |
| `setMoles` | `(%player, %box)` | [community] multiplayer/WhackAApoc.cs (+7 other definitions) | community 2 |
| `IAI::Msg` | `(%msg)` | [community] iai/iai.cs | community 2 |
| `onHoldFire` | `()` | [stock] missionStdLib.cs (+8 other definitions) | dynamix 1, community 1 |
| `guardianInit` | `()` | [dynamix] multiplayer/DM_Galilean_Legacy.cs (+3 other definitions) | dynamix 1, community 1 |
| `tacticalUpdate` | `(%mode, %arg1, %arg2)` | [community] campaign/post-prometheus/ab3.cs (+2 other definitions) | community 2 |
| `objsimgroup` | `(%id, %name)` | [community] multiplayer/objlib.cs | community 2 |
| `Nova::setGuiObjectPosition` | `(%id, %x, %y)` | [community] Nova_LibExt.cs (+3 other definitions) | community 2 |
| `GSEM::logKill` | `(%veh1, %veh2, %team1, %team2)` | [community] GSE_logMissions.cs | community 2 |
| `GSEM::logObjective` | `(%status, %text)` | [community] GSE_logMissions.cs | community 2 |
| `buildFlyer` | `(%id, %script)` | [stock] datVehicle.cs (+28 other definitions) | community 2 |
| `buildDrone` | `(%id, %script)` | [stock] datVehicle.cs (+28 other definitions) | community 2 |
| `shape::getNextId` | `(%groupName)` | [community] ss-mappingtools-master/ShapeLogics/Sha.. (+1 other definitions) | community 2 |
| `IAI::StatDump` | `()` | [community] iai/stats.cs | community 2 |
| `IAI::StatClear` | `()` | [community] iai/stats.cs | community 2 |
| `IAI::StatSpawn` | `(%vid, %vix)` | [community] iai/stats.cs | community 2 |
| `prophecy` | `(%player)` | [community] sshmaps/Land_of_LEXX.cs | community 2 |
| `tracesSounds` | `()` | [community] QSS_libSequence_Traces.cs | community 2 |
| `SEAI4::withinLoadout` | `(%slot, %distance)` | [community] generated/Campaign/Human/seai_ha4_tact.. | community 2 |
| `SEAI4World::blocked` | `(%slot, %target, %held)` | [community] generated/Campaign/Human/seai_ha4_tact.. | community 2 |
| `getNPC` | `(%name, %hercs, %tanks, %ter, %kni, %pir, %reb, %cyb, %met, %spe, %dis, %art)` | [community] wilzuun-scripts-library-master/wilzuun.. (+1 other definitions) | community 2 |
| `createArray` | `(%array)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | community 2 |
| `clearArray` | `(%array)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | community 2 |
| `checkArray` | `(%array, %info)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | community 2 |
| `removeFromArray` | `(%array, %info)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | community 2 |
| `addToArray` | `(%array, %info)` | [installs] Starsiege/Scripts/arrayFunctions.cs (+2 other definitions) | community 2 |
| `SEAIHC::start` | `()` | [community] generated/Campaign/Human/seai_human_pr.. | community 2 |
| `SEAIHuman::start` | `()` | [community] generated/Campaign/Human/seai_human_ta.. | community 2 |
| `SEAIHuman::stop` | `(%reason)` | [community] generated/Campaign/Human/seai_human_ta.. | community 2 |
| `SEAIHC::stop` | `(%reason)` | [community] generated/Campaign/Human/seai_human_pr.. | community 2 |
| `SEAIHumanWorld::member` | `(%slot)` | [community] generated/Campaign/Human/seai_human_ta.. | community 2 |
| `SEAIHumanEngage::ownedDelete` | `(%id, %name)` | [community] generated/Campaign/Human/seai_human_en.. | community 2 |
| `SEAIHumanWorld::allyBlocks` | `(%shooter, %target, %ally, %radius, %blast)` | [community] generated/Campaign/Human/seai_human_ta.. | community 2 |
| `initTrainer` | `()` | [stock] training/training4.cs (+16 other definitions) | stock 1, dynamix 1 |
| `onNearingNavPoint` | `(%arg)` | [stock] training/training4.cs (+8 other definitions) | stock 1, dynamix 1 |
| `onArriveNavPoint` | `(%arg)` | [stock] training/training4.cs (+15 other definitions) | stock 1, dynamix 1 |
| `SEAI4Engage::managed` | `(%s)` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 2 |
| `RocksTeamKills` | `(%a)` | [community] RocksServerAdmin.cs | community 2 |
| `RocksTeamDeaths` | `(%a)` | [community] RocksServerAdmin.cs | community 2 |
| `IAI::RandomVehicle` | `(%fn)` | [community] iai/iai.cs | community 2 |
| `SEAI::withinLoadout` | `(%slot, %distance)` | [community] mod/seai_tactics.cs | community 2 |
| `SEAIWorld::blocked` | `(%slot, %target, %held)` | [community] mod/seai_tactics.cs | community 2 |
| `shutup` | `(%bool)` | [stock] missionStdLib.cs (+6 other definitions) | stock 1, dynamix 1 |
| `sphere::__IdUsed` | `(%id)` | [community] ss-mappingtools-master/ShapeLogics/sph.. | community 2 |
| `initFormations` | `()` | [stock] campaign/Human/HA4.cs (+67 other definitions) | stock 1, community 1 |
| `OVBearing` | `(%dx, %dy)` | [community] scripts/OVStdLib.cs (+2 other definitions) | community 2 |
| `QSSP::setVehiclePos` | `(%veh, %where)` | [community] QSS_libSequence_Traces.cs (+1 other definitions) | community 2 |
| `GSEC::attachVehicleInfo` | `(%n)` | [community] GSE_datVehicleInfo.cs | community 1 |
| `componentsString` | `(%them)` | [community] GSE_libPreLoad.cs | community 1 |
| `weaponsString` | `(%them)` | [community] GSE_libPreLoad.cs | community 1 |
| `DOVOverRide` | `()` | [community] wilzuun-scripts-library-master/example.. | community 1 |
| `outerplanetSounds` | `()` | [community] S&S Black Ice.cs (+5 other definitions) | community 1 |
| `cinnamonVehicle` | `(%this)` | [community] cinnamon.cs | community 1 |
| `CinWallsOn` | `(%this, %Object)` | [community] nightfall_v1.1/Multiplayer/AI_CybriTro.. | community 1 |
| `countLiving` | `(%team)` | [community] MTC MP1/multiCampaignStdlib.cs | community 1 |
| `playerLoop` | `(%task1, %task2, %team)` | [community] MTC MP1/multiCampaignStdlib.cs | community 1 |
| `fadeToNeutral` | `()` | [community] MTC MP1/multiCampaignStdlib.cs | community 1 |
| `dungatsCloneVehicle` | `(%globalVarName, %old, %x, %y, %z)` | [community] dropship.cs (+1 other definitions) | community 1 |
| `Scrap::structure::onDestroyed` | `(%scrap, %vehicle)` | [community] Harvester Maps/Harvest_StdLib.cs (+1 other definitions) | community 1 |
| `SEAIHumanLane::ally` | `(%index)` | [community] mod/seai_human_support.cs (+1 other definitions) | community 1 |
| `SEAIHuman::blastUnsafe` | `(%distance, %blast, %margin)` | [community] generated/Campaign/Human/seai_human_ta.. | community 1 |
| `SEAIHuman::blocksSegment` | `(%sx, %sy, %sz, %tx, %ty, %tz, %ax, %ay, %az, %radius)` | [community] generated/Campaign/Human/seai_human_ta.. | community 1 |
| `SEAIHumanEngage::canEngage` | `(%s)` | [community] generated/Campaign/Human/seai_human_en.. | community 1 |
| `GSEL::logToServers` | `(%_1, %_2, %_3, %_4, %_5)` | [community] GSE_libPreLoad.cs | community 1 |
| `onAttackMyTarget` | `()` | [stock] missionStdLib.cs (+13 other definitions) | community 1 |
| `onJoinOnMe` | `()` | [stock] missionStdLib.cs (+13 other definitions) | community 1 |
| `onDefendMyTarget` | `()` | [stock] missionStdLib.cs (+9 other definitions) | community 1 |
| `onGoToNavPoint` | `()` | [stock] missionStdLib.cs (+7 other definitions) | community 1 |
| `onFireAtWill` | `()` | [stock] missionStdLib.cs (+8 other definitions) | community 1 |
| `onHalt` | `()` | [stock] missionStdLib.cs (+12 other definitions) | community 1 |
| `MPTeamCheckBoundary` | `(%dir, %obj2, %distance, %team, %callback, %time)` | [community] MTC MP1/multiCampaignStdlib.cs | community 1 |
| `copyObject` | `(%object, %name)` | [community] othermaps/maps/SS_Chess.cs (+41 other definitions) | community 1 |
| `SEAI4World::apply` | `(%slot, %action, %target)` | [community] generated/Campaign/Human/seai_ha4_tact.. | community 1 |
| `keepcursor` | `()` | [community] dtsviewer.cs | community 1 |
| `forceThis` | `()` | [community] dtsviewer.cs | community 1 |
| `loadmymenu1` | `()` | [community] dtsviewer.cs | community 1 |
| `loadmymenu2` | `()` | [community] dtsviewer.cs | community 1 |
| `hidedts` | `()` | [community] flushdts.cs (+1 other definitions) | community 1 |
| `MEModeToggle` | `()` | [stock] editor.cs (+6 other definitions) | community 1 |
| `alienSounds` | `()` | [community] multiplayer/IHI_Cave.cs (+5 other definitions) | community 1 |
| `IAI::IsArty` | `(%vid)` | [community] iai/iai.cs | community 1 |
| `PlayerClone::spawnRandomVehicle` | `()` | [community] PlayerClone/PlayerClone.cs (+2 other definitions) | community 1 |
| `objsetlogfn` | `(%fn)` | [community] multiplayer/objlib.cs | community 1 |
| `objdp` | `(%dpgid, %k, %dx, %dy, %dz, %dr)` | [community] multiplayer/objlib.cs | community 1 |
| `SEAIHumanWorld::apply` | `(%slot, %action, %target)` | [community] generated/Campaign/Human/seai_human_ta.. | community 1 |
| `RocksLogEntry` | `(%logstring)` | [community] RocksServerAdmin.cs (+1 other definitions) | community 1 |
| `clone` | `()` | [community] multiplayer/Mirror.cs (+3 other definitions) | community 1 |
| `checkFlagRetrieved` | `(%team, %vehicle)` | [stock] CTFstdLib.cs (+23 other definitions) | community 1 |
| `setNavBravoON` | `()` | [community] maps/starsiege/multiplayer/h_rescue.cs (+73 other definitions) | community 1 |
| `QSSP::inventory` | `(%which)` | [community] QSS_libSequence_Haunts.cs (+1 other definitions) | community 1 |
| `pi` | `()` | [community] scripts/trigonometrystdlib.cs (+2 other definitions) | community 1 |
| `SEAI4Threat::loadValues` | `()` | [community] generated/Campaign/Human/seai_ha4_thre.. | community 1 |
| `SEAI4EngageUI::close` | `()` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4EngageUI::clearLinkWarning` | `()` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4EngageUI::clearStatus` | `()` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4Survival::reset` | `(%s)` | [community] generated/Campaign/Human/seai_ha4_surv.. | community 1 |
| `SEAI4Lane::reset` | `(%s)` | [community] generated/Campaign/Human/seai_ha4_lane.. | community 1 |
| `SEAI4Lane::cancel` | `(%s, %reason, %halt)` | [community] generated/Campaign/Human/seai_ha4_lane.. | community 1 |
| `SEAI4EngageUI::setStatus` | `(%state)` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4EngageUI::linkWarning` | `(%epoch)` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4Threat::score` | `(%id, %key)` | [community] generated/Campaign/Human/seai_ha4_thre.. | community 1 |
| `SEAI4EngageUI::showEarly` | `(%token, %count, %observed, %direction)` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4EngageUI::showCounts` | `(%token, %count, %observed, %direction)` | [community] generated/Campaign/Human/seai_ha4_enga.. | community 1 |
| `SEAI4Survival::tick` | `(%s)` | [community] generated/Campaign/Human/seai_ha4_surv.. | community 1 |
| `SEAI4Lane::tick` | `(%s, %target, %protect)` | [community] generated/Campaign/Human/seai_ha4_lane.. | community 1 |
| `SEAI4Survival::move` | `(%s)` | [community] generated/Campaign/Human/seai_ha4_surv.. | community 1 |
| `IAI::ArtyCreate` | `(%objname)` | [community] iai/arty.cs | community 1 |
| `IAI::VehicleCreate` | `(%objname)` | [community] iai/v/Bus.cs (+5 other definitions) | community 1 |
| `IAI::StatDeath` | `(%vid)` | [community] iai/stats.cs | community 1 |
| `IAI::StatKill` | `(%vid)` | [community] iai/stats.cs | community 1 |
| `IAI::DPScramble` | `()` | [community] iai/dpscram.cs | community 1 |
| `nameGun` | `(%x)` | [community] iai/clone.cs (+9 other definitions) | community 1 |
| `QSSP::AddVehicleSet` | `(%vehicle)` | [community] QSS_libSequence_Traces.cs | community 1 |
| `wilzuun::initScoreBoard` | `()` | [community] wilzuun-scripts-library-master/wilzuun.. (+1 other definitions) | community 1 |
| `wilzuun::setRules` | `()` | [community] wilzuun-scripts-library-master/wilzuun.. | community 1 |
| `wilzuun::onMissionEnd` | `()` | [community] wilzuun-scripts-library-master/wilzuun.. | community 1 |
| `wilzuun::onMissionLoad` | `()` | [community] wilzuun-scripts-library-master/wilzuun.. | community 1 |
| `wilzuun::onMissionStart` | `()` | [community] wilzuun-scripts-library-master/wilzuun.. (+1 other definitions) | community 1 |
| `wilzuun::player::onAdd` | `(%player)` | [community] wilzuun-scripts-library-master/wilzuun.. | community 1 |
| `wilzuun::player::onRemove` | `(%player)` | [community] wilzuun-scripts-library-master/wilzuun.. | community 1 |
| `wilzuun::vehicle::onAdd` | `(%vehicleId)` | [community] wilzuun-scripts-library-master/wilzuun.. (+1 other definitions) | community 1 |
| `SEAIHA3::log` | `(%text)` | [community] mod/seai_campaign_probe.cs | community 1 |
| `SEAIShield::reset` | `(%slot)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIEngage::start` | `()` | [community] mod/seai_engagement.cs | community 1 |
| `SEAIEngage::stop` | `()` | [community] mod/seai_engagement.cs | community 1 |
| `SEAIShield::release` | `(%slot)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIEngage::onOrder` | `()` | [community] mod/seai_engagement.cs | community 1 |
| `SEAIShield::destroyed` | `(%id)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIShield::capacitorTick` | `(%slot)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIShield::tick` | `(%slot, %target)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIEngage::tick` | `()` | [community] mod/seai_engagement.cs | community 1 |
| `SEAIEngage::attacked` | `(%victim, %attacker)` | [community] mod/seai_engagement.cs | community 1 |
| `SEAIShield::onAttacked` | `(%victim, %attacker)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIShield::capacitorEligible` | `(%slot)` | [community] mod/seai_shields.cs | community 1 |
| `SEAIShield::hasModulator` | `(%slot)` | [community] mod/seai_shields.cs | community 1 |
| `metaWarp` | `(%player, %dest)` | [community] BoPMaps/multiplayer/BoPstdlib.cs | community 1 |
| `SEAIHumanEngage::answer` | `(%token, %yes)` | [community] generated/Campaign/Human/seai_human_en.. | community 1 |
