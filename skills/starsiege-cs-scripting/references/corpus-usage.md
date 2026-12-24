# How real scripts call each engine command

Counted from 4812 Starsiege scripts (stock 293, dynamix 782, installs 364, community 3373): **stock** are the scripts shipped with the game, **dynamix** the scripts of Dynamix's other discs (the betas, the German and French discs), **installs** scripts found in players' installs that are not stock, **community** the rest.
Counts are scripts (files), then calls. "args" lists how many arguments the calls pass. Under each argument the
commonest values, a bare word counted in any case (`guard` and `Guard` are one value: names are not case-sensitive)
and shown as most scripts write it. Examples: stock first, then dynamix, installs and community (author where the
file names one), each argument text once. The usage text each command prints is in `command-index.md`.
A command missing here is registered in the exe but called by no script in the corpus (223 of 763). Headings keep the
exe's spelling (`## GetLeader`): search without case.

## The 100 commands most scripts call

`exec` 1975, `say` 1494, `cdAudioCycle` 1491, `schedule` 1138, `newComponent` 1094, `newMountPoint` 1090, `newConfiguration` 1086, `defaultMountables` 1067, `playerManager::vehicleIdToPlayerNum` 1006, `getObjectId` 999, `newHardPoint` 966, `setPosition` 954, `defaultWeapons` 941, `getTeam` 728, `randomInt` 712, `order` 701, `getHUDName` 688, `healObject` 655, `setGameInfo` 631, `messageBox` 604, `playerManager::getPlayerCount` 564, `hercAI` 563, `hercAnim` 563, `hercBase` 563, `hercColl` 563, `hercCpit` 563, `hercPos` 563, `hercRot` 563, `getPosition` 561, `playerManager::getPlayerNum` 556, `setTeam` 554, `newObject` 532, `playerManager::playerNumToVehicleId` 503, `deleteVariables` 470, `echo` 469, `deleteObject` 453, `getFancyDeathMessage` 439, `addToSet` 430, `getDistance` 425, `getTerrainHeight` 416, `missionEndConditionMet` 412, `setNavMarker` 411, `playAnimSequence` 404, `reloadObject` 380, `getName` 371, `allowComponent` 369, `allowWeapon` 350, `TankCpit` 343, `tankAnim` 340, `TankPos` 340, `TankRot` 340, `setPilotId` 339, `tankAI` 339, `TankBase` 339, `tankSound` 337, `TankColl` 335, `strcat` 332, `hardPointDamage` 328, `serverInitScoreBoard` 318, `setHudTimer` 283, `playSound` 282, `flushConsoleScheduler` 278, `isGroupDestroyed` 278, `getVehicleName` 269, `allowVehicle` 266, `redrop` 263, `setShapeVisibility` 251, `vehiclePilotable` 235, `dropPod` 233, `fadeEvent` 233, `strAlign` 230, `newFormation` 222, `getKills` 213, `damageObject` 202, `droneExplosion` 194, `getCurrentTime` 182, `hardPointSpecial` 181, `getNextObject` 179, `deleteFunctions` 161, `setFlybyCamera` 161, `focusServer` 159, `focusClient` 154, `loadObject` 152, `setVehicleRadarVisible` 150, `sqrt` 150, `getObjectName` 149, `isShutdown` 148, `floor` 145, `getDeaths` 144, `forceToDebrief` 141, `FlyerAI` 137, `FlyerBase` 137, `FlyerColl` 137, `FlyerCpit` 137, `FlyerPos` 137, `FlyerRot` 137, `FlyerNav` 136, `bindAction` 132, `cloneVehicle` 123, `setVehicleSpecialIdentity` 122

## addComponentToPlanetSalvage
- scripts: stock 1, dynamix 3, installs 2, community 4; calls: stock 1, dynamix 3, installs 2, community 4
- args: 2: stock 1, dynamix 3, installs 2, community 4
  - arg 1: `%id` 10
  - arg 2: `1` 10
  - [stock] `addComponentToPlanetSalvage(%id, 1)` missionStdLib.cs:981

## addComponentToStashSalvage
- scripts: stock 1, dynamix 3, installs 2, community 4; calls: stock 1, dynamix 3, installs 2, community 4
- args: 2: stock 1, dynamix 3, installs 2, community 4
  - arg 1: `%id` 10
  - arg 2: `1` 10
  - [stock] `addComponentToStashSalvage(%id, 1)` missionStdLib.cs:986

## addGeneralOrder
- scripts: stock 12, dynamix 32, community 10; calls: stock 20, dynamix 50, community 25
- args: 2: stock 20, dynamix 50, community 25
  - arg 1: `*IDSTR_ORDER_HA2_1` 8, `"Call in dropship"` 5, `*IDSTR_ORDER_HB4_1` 5, `*IDSTR_ORDER_HC2_1` 5, `*IDSTR_ORDER_HC2_2` 5 ... 37 other values
  - arg 2: `"selectTurret(getObjectId(\"MissionGro..` 16, `"radioRecoveryTeam();"` 12, `"callInDropship();"` 6, `"onReportNexusPosition();"` 5, `"onReportSurvivors();"` 5 ... 27 other values
  - [stock] `addGeneralOrder(*IDSTR_ORDER_HD2_1 , "useTransmitter();")` campaign/Human/hd2.cs:180
  - [stock] `addGeneralOrder(*IDSTR_ORDER_CD3_1,"directTurretFire();")` campaign/Cybrid (Advanced)/cd3.cs:320
  - [dynamix] `addGeneralOrder("Call in dropship", "callInDropship();")` campaign/Human/HA3.cs:388
  - [community] `addGeneralOrder(*IDSTR_TA3_HEALCOM, "QSSP::HealMe();")` Campaign/Traces/TA3.cs:115 (SoMeOnE)
  - [community] `addGeneralOrder("Attack my target", "attackTarget();")` campaign/post-prometheus/aa2.cs:422

## addMissionButton
- scripts: dynamix 7; calls: dynamix 7
- args: 5: dynamix 7
  - arg 1: `Pause` 7
  - arg 2: `"SetPauseGame.bmp"` 7
  - arg 3: `"Pause game"` 7
  - arg 4: `"$SimGame::TimeScale = 0.0;"` 7
  - arg 5: `"$SimGame::TimeScale = 1.0;"` 7
  - [dynamix] `addMissionButton(Pause, "SetPauseGame.bmp", "Pause game", "$SimGame::TimeScale = 0.0;", "$SimGame::TimeScale = 1.0;")` scripts/stdlib.cs:261

## addSquadOrder
- scripts: stock 1, dynamix 5, installs 2, community 4; calls: stock 7, dynamix 57, installs 14, community 31
- args: 2: stock 7, dynamix 57, installs 14, community 31
  - arg 1: `*IDSTR_SQORDER_1` 7, `*IDSTR_SQORDER_2` 7, `*IDSTR_SQORDER_3` 7, `*IDSTR_SQORDER_4` 7, `*IDSTR_SQORDER_5` 7 ... 31 other values
  - arg 2: `"onAttackMyTarget();"` 12, `"onDefendMyTarget();"` 11, `"onFireAtWill();"` 11, `"onHalt();"` 11, `"onHoldFire();"` 11 ... 23 other values
  - [stock] `addSquadOrder(*IDSTR_SQORDER_1, "onAttackMyTarget();")` missionStdLib.cs:1542
  - [dynamix] `addSquadOrder("Formation (LINE)", "onFormationLine();")` AutoExec.cs:43
  - [installs] `addSquadOrder(*IDSTR_SQORDER_3, "onDefendMyTarget();")` missionstdlib.cs:1544
  - [community] `addSquadOrder(*IDSTR_SQORDER_4, "onGoToNavPoint();")` QSS_libSequence_Haunts.cs:246
  - [community] `addSquadOrder(*IDSTR_SQORDER_6, "onFireAtWill();")` scripts/scripts.vol/missionStdLib.cs:1547

## addStatusBar
- scripts: community 1; calls: community 1
- args: 2: community 1
  - arg 1: `$GLEdit::Toolbar` 1
  - arg 2: `500` 1
  - [community] `addStatusbar($GLEdit::Toolbar,500)` GLToolbar.cs:184

## addToolButton
- scripts: installs 1, community 3; calls: installs 11, community 29
- args: 3: community 10; 5: installs 11, community 19
  - arg 1: `$GLEdit::Toolbar` 19, `GuiEditBar` 11, `DtsMenu` 4, `LightMenu` 4, `terrainBar` 2
  - arg 2: `AutoHSpace` 2, `AutoVSpace` 2, `BottomAlign` 2, `BringToFront` 2, `CenterJustify` 2 ... 24 other values
  - arg 3: `"arrow.bmp"` 2, `"tb_back.bmp"` 2, `"tb_bottomAlign.bmp"` 2, `"tb_centerJustify.bmp"` 2, `"tb_edit.bmp"` 2 ... 23 other values
  - arg 4: `0` 30
  - arg 5: `0` 29, `1` 1
  - [installs] `addToolButton(GuiEditBar, EditMode, "tb_edit.bmp", 0, 0)` guitbsetup.cs:28
  - [community] `addToolButton(DtsMenu, "Visit Our Site", "dts_src.bmp")` dtsviewer.cs:164
  - [community] `addToolButton(terrainBar, MarsTerrain, "arrow.bmp")` dbshow/show2.cs:348

## addToolGap
- scripts: installs 1, community 2; calls: installs 5, community 13
- args: 2: installs 5, community 13
  - arg 1: `$GLEdit::Toolbar` 11, `GuiEditBar` 5, `terrainBar` 2
  - arg 2: `gap1` 3, `gap2` 3, `gap3` 2, `gap4` 2, `gap6` 2 ... 6 other values
  - [installs] `addToolGap(GuiEditBar, gap1)` guitbsetup.cs:11
  - [community] `addToolGap($GLEdit::Toolbar, gap10)` GLToolbar.cs:276
  - [community] `addToolGap(terrainBar, gap1)` dbshow/show2.cs:346

## addToSet
- scripts: stock 3, dynamix 8, installs 14, community 405; calls: stock 7, dynamix 117, installs 30, community 3910
- args: 2: stock 5, dynamix 115, installs 26, community 3886; 3: community 18; 4: stock 1, dynamix 1, installs 2, community 3; 5: stock 1, dynamix 1, installs 2, community 2; 7: community 1
  - arg 1: `"MissionGroup"` 651, `%player.group` 647, `$AIhercs` 458, `%name @ "_container"` 88, `$AIhercs2` 84 ... 237 other values
  - arg 2: `%herc` 890, `%trig` 111, `%pad` 90, `"dropShipGroup"` 82, `%clone` 73 ... 491 other values
  - arg 3: `%name @ "_container2"` 16, `"World"` 7, `"terrain"` 7, `$NovaMainFrame` 2
  - arg 4: `"DropPoints"` 7, `"sky"` 6, `"terrain2"` 1
  - arg 5: `"planet"` 6, `"terrain3"` 1
  - arg 6: `"sky"` 1
  - arg 7: `"planet"` 1
  - [stock] `addToSet("MissionGroup\\Volumes", "terrainVol")` newMission.cs:115
  - [stock] `addToSet(myGetObjectId( "MissionGroup/Metagens" ), %vehicle)` campaign/Cybrid (Advanced)/CE2.cs:470
  - [dynamix] `addToSet("MissionGroup\\Scenario", "CybridBase1")` scripts/stdlib.cs:349
  - [installs] `addToSet("MissionGroup\\Volumes", "tedVol")` newmission.cs:145
  - [community] `addToSet("MissionGroup\\remove\\Ai\\Blue", %newAi)` Harvest_StdLib_26.cs:1883
  - [community] `addToSet(%playerInfoController,reset_server_cache)` Nova_NetLib.cs:729

## addVehicleMass
- scripts: community 1; calls: community 1
- args: 2: community 1
  - arg 1: `%player.rc_tv` 1
  - arg 2: `100` 1
  - [community] `addVehicleMass(%player.rc_tv,100)` maps/DF_RemoteLib.cs:445

## addWeaponToPlanetSalvage
- scripts: stock 1, dynamix 3, installs 2, community 4; calls: stock 1, dynamix 3, installs 2, community 4
- args: 2: stock 1, dynamix 3, installs 2, community 4
  - arg 1: `%id` 10
  - arg 2: `1` 10
  - [stock] `addWeaponToPlanetSalvage(%id, 1)` missionStdLib.cs:1000

## addWeaponToStashSalvage
- scripts: stock 1, dynamix 3, installs 2, community 4; calls: stock 1, dynamix 3, installs 2, community 4
- args: 2: stock 1, dynamix 3, installs 2, community 4
  - arg 1: `%id` 10
  - arg 2: `1` 10
  - [stock] `addWeaponToStashSalvage(%id, 1)` missionStdLib.cs:1005

## allowComponent
- scripts: stock 28, dynamix 14, installs 1, community 326; calls: stock 1823, dynamix 910, installs 4, community 19459
- args: 2: stock 1823, dynamix 910, installs 4, community 19459
  - arg 1: `all` 553, `880` 386, `860` 332, `875` 328, `910` 319 ... 117 other values
  - arg 2: `FALSE` 12778, `TRUE` 9413, `%bool` 5
  - [stock] `allowComponent("all", true)` multiplayer/CTF_City_on_the_Edge.cs:69 (Chupie Doll & Youth in Asia)
  - [stock] `allowComponent(203, FALSE)` Server_ATR_DM.cs:149
  - [dynamix] `allowComponent(840, FALSE)` Server_CVH_CTF.cs:301
  - [installs] `allowComponent(830, FALSE)` mkswar.cs:132
  - [community] `AllowComponent("all_cybrid", false)` MTC MP1/MTC_New_Turkhazakstan.cs:72
  - [community] `allowComponent(%ComponentID,%bool)` Nova_NetLib.cs:1063

## allowVehicle
- scripts: stock 24, dynamix 10, installs 1, community 231; calls: stock 588, dynamix 369, installs 83, community 3402
- args: 2: stock 588, dynamix 369, installs 83, community 3402
  - arg 1: `all` 516, `21` 203, `20` 193, `13` 191, `17` 135 ... 91 other values
  - arg 2: `TRUE` 2760, `FALSE` 1609, `%onoff` 68, `%bool` 5
  - [stock] `allowVehicle("all", true)` multiplayer/CTF_City_on_the_Edge.cs:68 (Chupie Doll & Youth in Asia)
  - [stock] `allowVehicle(all, false)` Server_ATR_DM.cs:123
  - [dynamix] `allowVehicle(133, false)` multiplayer/defaultVehicles.cs:22
  - [installs] `allowVehicle(134, false)` defaultvehicles.cs:13
  - [community] `AllowVehicle("all_cybrid", false)` MTC MP1/MTC_New_Turkhazakstan.cs:71
  - [community] `allowVehicle(%vehicleID,%bool)` Nova_NetLib.cs:995

## allowWeapon
- scripts: stock 27, dynamix 14, community 309; calls: stock 583, dynamix 292, community 9622
- args: 2: stock 583, dynamix 292, community 9622
  - arg 1: `all` 572, `150` 347, `126` 345, `127` 340, `124` 332 ... 43 other values
  - arg 2: `FALSE` 7223, `TRUE` 3235, `%onoff` 34, `%bool` 5
  - [stock] `allowWeapon("all", true)` multiplayer/CTF_City_on_the_Edge.cs:70 (Chupie Doll & Youth in Asia)
  - [stock] `allowWeapon(all, FALSE)` Server_ATR_DM.cs:128
  - [dynamix] `allowWeapon(113, FALSE)` Server_CVH_CTF.cs:166
  - [community] `AllowWeapon("all_cybrid", false)` MTC MP1/MTC_New_Turkhazakstan.cs:70
  - [community] `allowWeapon(%weaponID,%bool)` Nova_NetLib.cs:1029

## appendSearchPath
- scripts: stock 2, dynamix 3, installs 4, community 27; calls: stock 3, dynamix 4, installs 6, community 91
- args: 0: stock 3, dynamix 4, installs 6, community 91
  - [stock] `appendSearchPath()` newMission.cs:129

## armorInfo1
- scripts: stock 1, dynamix 4, installs 2, community 14; calls: stock 6, dynamix 24, installs 12, community 117; **also defined as a script function in the corpus**
- args: 7: stock 6, dynamix 24, installs 12, community 117
  - arg 1: `IDMNT_ARM1` 18, `IDMNT_ARM2` 18, `IDMNT_ARM3` 18, `IDMNT_ARM4` 18, `IDMNT_ARM5` 18 ... 22 other values
  - arg 2: `IDMNT_ARM1_L` 18, `IDMNT_ARM2_L` 18, `IDMNT_ARM3_L` 18, `IDMNT_ARM4_L` 18, `IDMNT_ARM5_L` 18 ... 22 other values
  - arg 3: `"armor1_S.bmp"` 30, `"armor2_S.bmp"` 29, `"armor3_S.bmp"` 27, `"armor4_S.bmp"` 26, `"armor6_S.bmp"` 25 ... 1 other values
  - arg 4: `"armor1_SD.bmp"` 30, `"armor2_SD.bmp"` 29, `"armor3_SD.bmp"` 27, `"armor4_SD.bmp"` 26, `"armor6_SD.bmp"` 25 ... 1 other values
  - arg 5: `"armor1_L.bmp"` 27, `"armor2_L.bmp"` 26, `"armor3_L.bmp"` 25, `"armor6_L.bmp"` 25, `"armor4_L.bmp"` 24 ... 7 other values
  - arg 6: `"armor1_LD.bmp"` 27, `"armor2_LD.bmp"` 26, `"armor3_LD.bmp"` 25, `"armor6_LD.bmp"` 25, `"armor4_LD.bmp"` 24 ... 7 other values
  - arg 7: `IDSPEC_ARM6` 21, `IDSPEC_ARM1` 20, `IDSPEC_ARM2` 19, `IDSPEC_ARM3` 19, `IDSPEC_ARM4` 19 ... 21 other values
  - [stock] `armorInfo1(IDMNT_ARM1, IDMNT_ARM1_L, "armor1_S.bmp", "armor1_SD.bmp", "armor1_L.bmp", "armor1_LD.bmp", IDSPEC_ARM1)` datArmor.cs:14
  - [dynamix] `armorInfo1(IDMNT_ARM2, IDMNT_ARM2_L, "armor2_S.bmp", "armor2_SD.bmp", "armor2_L.bmp", "armor2_LD.bmp", IDSPEC_ARM2)` scripts/datArmor.cs:31
  - [installs] `armorInfo1(IDMNT_ARM3, IDMNT_ARM3_L, "armor3_S.bmp", "armor3_SD.bmp", "armor3_L.bmp", "armor3_LD.bmp", IDSPEC_ARM3)` datarmor.cs:42
  - [community] `armorInfo1(IDMNT_ARM4, IDMNT_ARM4_L, "armor4_S.bmp", "armor4_SD.bmp", "armor4_L.bmp", "armor4_LD.bmp", IDSPEC_ARM4)` datArmor.cs:56
  - [community] `armorInfo1(IDMNT_ARM5, IDMNT_ARM5_L, "armor5_S.bmp", "armor5_SD.bmp", "armor5_L.bmp", "armor5_LD.bmp", IDSPEC_ARM5)` datArmor.cs:62

## armorInfo2
- scripts: stock 1, dynamix 4, installs 2, community 14; calls: stock 6, dynamix 24, installs 12, community 117; **also defined as a script function in the corpus**
- args: 6: stock 6, dynamix 24, installs 12, community 117
  - arg 1: `1` 42, `3` 24, `5` 24, `2` 21, `9` 21 ... 5 other values
  - arg 2: `A` 112, `X` 28, `H` 11, `C` 8
  - arg 3: `1480` 17, `1182` 16, `1367` 16, `844` 16, `773` 15 ... 43 other values
  - arg 4: `0.08` 23, `0.07` 22, `0.06` 21, `0.09` 21, `0.05` 20 ... 15 other values
  - arg 5: `s` 78, `M` 52, `L` 26, `X` 3
  - arg 6: `1` 144, `100` 6, `1.5` 3, `0.75` 2, `1.15` 1 ... 3 other values
  - [stock] `armorInfo2(2 , A, 1367 , 0.08 , M, 1)` datArmor.cs:45
  - [dynamix] `armorInfo2(2 , A, 1041 , 0.08 , M, 1)` STARSIEG/SCRIPTS/DATARMOR.CS:45
  - [installs] `armorInfo2(3 , A, 1182 , 0.06 , s, 1)` datarmor.cs:59
  - [community] `armorInfo2(10 , C, 1000 , 0.00 , S, 10000)` sspw_mods/xj9/DatArmor.cs:99
  - [community] `armorInfo2(5 , A, 1567 , 0.0957 , M, 1.5)` sspw_mods/Krystal_Mod/datArmor.cs:135

## armorInfoSpecial
- scripts: stock 1, dynamix 4, installs 2, community 12; calls: stock 3, dynamix 12, installs 6, community 100; **also defined as a script function in the corpus**
- args: 3: stock 3, dynamix 12, installs 6, community 100
  - arg 1: `42` 23, `15` 22, `14` 21, `54` 5, `11` 3 ... 34 other values
  - arg 2: `35` 21, `500` 21, `400` 15, `95` 7, `55` 6 ... 21 other values
  - arg 3: `1.75` 28, `1.25` 26, `1.6` 20, `0.55` 9, `1.35` 7 ... 11 other values
  - [stock] `armorInfospecial(14 , 400 , 1.75)` datArmor.cs:85
  - [dynamix] `armorInfospecial(42 , 35 , 1.25)` datArmor.cs:48
  - [installs] `armorInfospecial(15 , 500 , 1.75)` datarmor.cs:88
  - [community] `armorInfospecial(13 , 1000000000 , 1000)` sspw_mods/xj9/DatArmor.cs:102
  - [community] `armorInfospecial(51 , 25000 , 20.25)` X ModSet 2/DatArmor.cs:103

## ban
- scripts: community 10; calls: community 14
- args: 3: community 14
  - arg 1: `%player` 6, `%pid` 3, `%scanned` 3, `%player.rc_tp` 1, `%who` 1
  - arg 2: `$Qmin` 2, `20` 2, `240` 2, `30` 2, `999999999` 2 ... 4 other values
  - arg 3: `"You were warned."` 2, `"\n\nAdministrative Ban"` 2, `$Qreason` 2, `%reason` 2, `"-"` 1 ... 5 other values
  - [community] `ban(%scanned, 999999999, "You were warned.")` SLaSh' s MaPz Pack/Target Training/Target_Training.cs:93 (SLaSh.)
  - [community] `ban(%player, 30, "\n\nAdministrative Ban")` RocksServerAdmin.cs:452

## bind
- scripts: stock 6, dynamix 25, installs 4, community 74; calls: stock 45, dynamix 232, installs 53, community 862
- args: 3: stock 10, dynamix 81, installs 20, community 50; 5: stock 14, dynamix 97, installs 21, community 286; 6: stock 21, dynamix 54, installs 12, community 468; 7: community 58
  - arg 1: `keyboard0` 536, `keyboard` 353, `"keyboard"` 302, `joystick0` 1
  - arg 2: `make` 874, `"make"` 302, `break` 16
  - arg 3: `alt` 264, `shift` 165, `"shift"` 86, `"control"` 60, `control` 38 ... 69 other values
  - arg 4: `TO` 267, `"TO"` 151, `shift` 58, `"numpad+"` 35, `"numpad-"` 35 ... 71 other values
  - arg 5: `TO` 555, `"screenShot(simCanvas);"` 36, `"$SimGame::TimeScale = 0.0;"` 32, `"$SimGame::TimeScale = 0.05;"` 16, `"$SimGame::TimeScale = 0.1;"` 16 ... 97 other values
  - arg 6: `TO` 58, `"nextRes(simCanvas);"` 28, `"prevRes(simCanvas);"` 28, `"combatCamera(L, 50);"` 13, `"flybyCamera(5, -6, 40, 2);"` 13 ... 133 other values
  - arg 7: `"Mem::editDefaultPrefs();"` 7, `"if($pref::GWC::SIM_FS_MODE == 'Upscal..` 7, `"toggleBorder();"` 7, `"RocksNewServer(33);"` 2, `"remoteEval(2048, RocksRemote, 21);"` 2 ... 19 other values
  - [stock] `bind(keyboard, make, space, TO, "skipWait();")` training/training2.cs:65
  - [stock] `bind(keyboard, make, alt, f5, TO, "meModetoggle();")` scripts/autoexec.cs:44
  - [dynamix] `bind(keyboard, make, m, TO, "dummy();")` training/training2.cs:23
  - [installs] `bind(keyboard, make, alt, 4, to, "combatCamera(L, 50);")` Starsiege/Scripts/autoexec.cs:36
  - [community] `bind(keyboard, make, alt, "F4", TO, "quit();")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:24
  - [community] `bind(keyboard, make, alt, f, to, "GetPing();")` quickchat.cs:2850

## bindAction
- scripts: stock 27, dynamix 41, installs 5, community 59; calls: stock 815, dynamix 2494, installs 245, community 5302
- args: 4: stock 2, dynamix 8, community 7; 5: stock 190, dynamix 565, installs 51, community 1280; 6: stock 433, dynamix 1369, installs 132, community 2714; 7: stock 128, dynamix 459, installs 43, community 1096; 8: stock 43, dynamix 59, installs 10, community 151; 9: stock 17, dynamix 33, installs 9, community 52; 10: stock 2, dynamix 1, community 2
  - arg 1: `keyboard0` 3751, `keyboard` 3143, `joystick` 827, `joystick0` 734, `mouse0` 377 ... 1 other values
  - arg 2: `make` 6587, `break` 1587, `yaxis` 138, `xaxis` 134, `yaxis0` 69 ... 10 other values
  - arg 3: `control` 1259, `shift` 860, `TO` 682, `button0` 385, `button1` 205 ... 177 other values
  - arg 4: `TO` 5981, `IDACTION_YAW` 150, `IDACTION_LOOK_Y` 127, `IDACTION_LOOK_X` 125, `IDACTION_SPEED` 120 ... 111 other values
  - arg 5: `TO` 2193, `IDACTION_SPEED` 565, `IDACTION_YAW` 561, `IDACTION_FIRE` 420, `deadzone` 281 ... 88 other values
  - arg 6: `0.000000` 714, `0.0` 611, `IDACTION_QUICKCHAT` 496, `1.000000` 452, `1.0` 285 ... 142 other values
  - arg 7: `center` 271, `0.000000` 169, `0.0` 102, `DeadZone` 87, `1.000000` 82 ... 48 other values
  - arg 8: `square` 250, `0.100000` 32, `DeadZone` 23, `0.099995` 10, `0.099999` 10 ... 13 other values
  - [stock] `bindAction(joystick0, xpov, TO, IDACTION_YAW,center)` keyMaps/HG.cs:22
  - [stock] `bindAction(keyboard, make, p, TO, IDACTION_REACTOR)` keyMaps/Sidewinder3DPro.cs:46
  - [dynamix] `bindAction(keyboard, break, p, TO, IDACTION_REACTOR)` STARSIEG/KEYMAPS/INHOUSE_.CS:50
  - [installs] `bindAction(keyboard0, make, "q", TO, IDACTION_TURBO)` Starsiege/Keymaps/keyboard_mouse.cs:66
  - [community] `bindAction(keyboard, make, F5, TO, IDACTION_TELL_ALL)` gameActions.cs:32
  - [community] `bindAction(keyboard, make, f, TO, IDACTION_FIRE, 1.0)` Starsiege/KeyMaps/Inhouse_Favorite.cs:88

## bindCommand
- scripts: stock 2, installs 4, community 26; calls: stock 30, installs 60, community 196
- args: 5: stock 20, installs 40, community 37; 6: stock 10, installs 20, community 118; 7: community 38; 8: community 3
  - arg 1: `keyboard` 148, `keyboard0` 138
  - arg 2: `make` 233, `break` 53
  - arg 3: `control` 174, `b` 8, `g` 8, `shift` 8, `t` 8 ... 17 other values
  - arg 4: `TO` 97, `shift` 29, `"w"` 16, `alt` 12, `"a"` 11 ... 34 other values
  - arg 5: `TO` 148, `"popMouseAction();"` 12, `"ME::Move(" @ ( 1 << %i ) @ ");"` 6, `"ME::Move(1024);"` 6, `"MECopySelection();"` 5 ... 32 other values
  - arg 6: `TO` 38, `"remoteEval(2048, cancelswitch);"` 10, `"ME::CreateGroup();"` 5, `"ME::GotoBookmark(" @ %i @ ");"` 5, `"ME::PlaceBookmark(" @ %i @ ");"` 5 ... 80 other values
  - arg 7: `"RemoteEval(2048, Admin, \"password\",..` 3, `TO` 3, `"remoteEval(2048, EliteGuards);"` 2, `"remoteEval(2048, FOGStrike);"` 2, `"remoteEval(2048, RepairTarget);"` 2 ... 29 other values
  - arg 8: `"remoteEval(2048, IonParticlePulseCann..` 1, `"remoteEval(2048, RainbowSeizure);"` 1, `"remoteEval(2048, TacticalNuclearMissi..` 1
  - [stock] `bindCommand(keyboard, make, 0, TO, "ME::Move(1024);")` move.cs:90
  - [stock] `bindCommand(keyboard, break, t, to, "popMouseAction();")` editorConfig.cs:22
  - [installs] `bindCommand(keyboard, make, f5, TO, "MEGameMode();")` move.cs:46
  - [community] `bindCommand(keyboard, make, f9, TO, "METoggleHelp();")` scripts/scripts.vol/move.cs:47
  - [community] `BindCommand(keyboard,make,%key,TO,"CDInterface();")` CDInterface.cs:437

## cameraLockFocus
- scripts: stock 4, dynamix 6, community 3; calls: stock 9, dynamix 14, community 8
- args: 1: stock 9, dynamix 14, community 8
  - arg 1: `true` 16, `false` 15
  - [stock] `cameraLockFocus(false)` campaign/Human/HE1.cs:916
  - [stock] `cameraLockFocus(true)` campaign/Human/HE3.cs:478

## cdAudioCycle
- scripts: stock 62, dynamix 72, installs 12, community 1345; calls: stock 63, dynamix 73, installs 12, community 1510; **also defined as a script function in the corpus**
- args: 1: dynamix 9, community 80; 2: stock 12, dynamix 24, community 64; 3: stock 48, dynamix 33, installs 12, community 1181; 4: stock 3, dynamix 7, community 104; 5: community 68; 6: community 9; 7: community 4
  - arg 1: `"Purge"` 476, `"CloudBurst"` 204, `"Yougot"` 149, `"Gnash"` 93, `"Mechsoul"` 87 ... 51 other values
  - arg 2: `"Terror"` 364, `"Newtech"` 192, `"NewTech"` 168, `"Watching"` 135, `"Cloudburst"` 118 ... 45 other values
  - arg 3: `"Mechsoul"` 408, `"Watching"` 311, `"Terror"` 145, `"Cyberntx"` 129, `gnash` 60 ... 42 other values
  - arg 4: `"Mechsoul"` 72, `"Watching"` 34, `"SS3"` 30, `"Terror"` 15, `"Cyberntx"` 10 ... 10 other values
  - arg 5: `"Cyberntx"` 37, `"NewTech"` 19, `"Mechsoul"` 11, `"Watching"` 6, `"Newtech"` 3 ... 2 other values
  - arg 6: `"Yougot"` 9, `"Mechsoul"` 2, `"Cloudburst"` 1, `"Cyberntx"` 1
  - arg 7: `"Purge"` 2, `"Cloudburst"` 1, `"Delirium"` 1
  - [stock] `cdAudioCycle("Watching", "Cyberntx", "Cloudburst")` multiplayer/DM_Bloody_Brunch.cs:29 (Chupie Doll & Youth in Asia)
  - [stock] `cdAudioCycle("Yougot", "Terror", "Cloudburst", "Mechsoul")` multiplayer/Starsiege_Football.cs:105 (Brother Youth in Asia of the clan NHMK)
  - [dynamix] `cdAudioCycle("Cyberntx", "Cloudburst", "Terror")` Extras/Editor/Doco/CTF_Template.cs:82 (Youth in Asia)
  - [installs] `cdAudioCycle("Gnash", "Cloudburst", "Cyberntx")` Starsiege/Multiplayer/dm_avalanche.cs:30 (Chupie Doll & Youth in Asia)
  - [community] `cdAudioCycle("Watching", "Gnash", "Newtech", "Yougot")` RocksServerAdmin.cs:755
  - [community] `cdAudioCycle("Mechsoul", "Watching", "NewTech", "SS3")` DM_Dookie_Land.cs:42 (Gen. Powio [MIB])

## cdAudioFadeStop
- scripts: stock 11, dynamix 13, community 8; calls: stock 11, dynamix 13, community 65
- args: 0: stock 11, dynamix 13, community 65
  - [stock] `cdAudioFadeStop()` campaign/Human/cin_HD.cs:116

## cdAudioNew
- scripts: stock 1, dynamix 6, installs 1, community 22; calls: stock 1, dynamix 6, installs 1, community 24
- args: 0: stock 1, dynamix 6, installs 1, community 24
  - [stock] `cdAudioNew()` console.cs:236

## checkDirectXVersion
- scripts: stock 1, dynamix 3, installs 1, community 15; calls: stock 1, dynamix 3, installs 1, community 16
- args: 0: stock 1, dynamix 3, installs 1, community 16
  - [stock] `checkDirectXVersion()` console.cs:79

## checkDisk
- scripts: stock 1, dynamix 3, installs 1, community 13; calls: stock 1, dynamix 3, installs 1, community 13
- args: 0: stock 1, dynamix 3, installs 1, community 13
  - [stock] `checkDisk()` console.cs:76

## checkDiskFreeSpace
- scripts: stock 1, dynamix 3, installs 1, community 22; calls: stock 1, dynamix 3, installs 1, community 24
- args: 1: stock 1, dynamix 3, installs 1, community 24
  - arg 1: `8` 29
  - [stock] `checkDiskFreeSpace(8)` console.cs:55

## checkForFile
- scripts: stock 1, dynamix 3, community 11; calls: stock 1, dynamix 3, community 11
- args: 1: community 3; 6: stock 1, dynamix 3, community 8
  - arg 1: `"smackw32.dll"` 12, `"Nova.vol"` 2, `"rc_execute.cs"` 1
  - arg 2: `"shell.vol"` 12
  - arg 3: `"dinput.dll"` 12
  - arg 4: `"ddraw.dll"` 12
  - arg 5: `"dsound.dll"` 12
  - arg 6: `"dinput.dll"` 12
  - [stock] `checkForFile("smackw32.dll", "shell.vol", "dinput.dll", "ddraw.dll", "dsound.dll", "dinput.dll")` console.cs:78
  - [community] `checkForFile("rc_execute.cs")` maps/DF_RemoteLib.cs:645
  - [community] `checkForFile("Nova.vol")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/console.cs:14

## clientCursorOff
- scripts: community 17; calls: community 18
- args: 0: community 18
  - [community] `clientCursorOff()` Nova_OpenGL.cs:565

## clientCursorOn
- scripts: stock 3, dynamix 22, installs 5, community 47; calls: stock 5, dynamix 45, installs 9, community 89
- args: 0: stock 5, dynamix 45, installs 9, community 89
  - [stock] `clientCursorOn()` stdlib.cs:143

## cloneVehicle
- scripts: stock 1, installs 8, community 114; calls: stock 1, installs 25, community 453
- args: 1: stock 1, installs 25, community 453
  - arg 1: `%old` 59, `%destroyed` 38, `%playerVeh` 27, `%scanner` 15, `"MissionGroup/Lexx Scene/Platform/Brid..` 10 ... 148 other values
  - [stock] `cloneVehicle(%old)` multiplayer/WAR_Martian_Standoff.cs:693
  - [installs] `cloneVehicle($yellowHerc1)` WAR_Improved_Martian_Knock_Your_Socks_Standoff.cs:659
  - [community] `cloneVehicle(getObjectID("MissionGroup/Models/apoc1"))` MP Campaigns  Version S16/Contents to Multiplayer Folder/SyrtisRaid.cs:291 (ACrisp)
  - [community] `cloneVehicle("MissionGroup/Cybritrons/Cybritron10")` nightfall_v1.1/Multiplayer/AI_CybriTron_Blue_World.cs:410 (Nightfall[oAo] = = = = = = =)

## cls
- scripts: stock 1, dynamix 8, community 6; calls: stock 1, dynamix 8, community 14
- args: 0: stock 1, dynamix 8, community 14
  - [stock] `cls()` multiplayer/Starsiege_Football.cs:90 (Brother Youth in Asia of the clan NHMK)

## componentIsInPlanetInventory
- scripts: stock 1, dynamix 5, installs 2, community 4; calls: stock 1, dynamix 5, installs 2, community 4
- args: 1: stock 1, dynamix 5, installs 2, community 4
  - arg 1: `%id` 12
  - [stock] `componentIsInPlanetInventory(%id)` missionStdLib.cs:978

## confirmBox
- scripts: community 4; calls: community 4
- args: 2: community 4
  - arg 1: `"Previous Game Session"` 2, `"Close"` 1, `"Exit Dts editor"` 1
  - arg 2: `"The last session of Starsiege termina..` 2, `"Are you sure you want to close the to..` 1, `"Are you sure you want to exit the dts..` 1
  - [community] `ConfirmBox("Close","Are you sure you want to close the toolbar?")` GLToolbar.cs:157
  - [community] `ConfirmBox("Exit Dts editor","Are you sure you want to exit the dts editor?")` dtsviewer.cs:232

## connect
- scripts: stock 2, dynamix 10, installs 4, community 13; calls: stock 2, dynamix 10, installs 4, community 13
- args: 1: stock 2, dynamix 10, installs 4, community 13
  - arg 1: `"IP:127.0.0.1:28002"` 16, `"IP:127.0.0.1:29001"` 7, `$client::connectTo` 3, `$client::ConnectTo` 2, `"yup_you_betcha"` 1
  - [stock] `connect("IP:127.0.0.1:28002")` stdlib.cs:290
  - [stock] `connect("IP:127.0.0.1:29001")` newMission.cs:283
  - [dynamix] `connect("yup_you_betcha")` ds.cs:10
  - [community] `connect($client::connectTo)` Nova_NetLib.cs:745

## Console::enable
- scripts: stock 2, dynamix 7, installs 2, community 78; calls: stock 3, dynamix 13, installs 3, community 101
- args: 1: stock 3, dynamix 13, installs 3, community 101
  - arg 1: `true` 96, `false` 24
  - [stock] `Console::enable(false)` console.cs:80
  - [stock] `Console::enable(true)` scripts/autoexec.cs:12

## Control::getText
- scripts: installs 2, community 1; calls: installs 28, community 5
- args: 1: installs 28, community 5
  - arg 1: `ContextPosition` 2, `Drag` 2, `Gravity` 2, `GridFile` 2, `HazeDistance` 2 ... 14 other values
  - [installs] `Control::GetText(ContextPosition)` editor.cs:206
  - [community] `Control::GetText($CDMenu::CounterName[%c])` CDInterface.cs:83

## Control::getValue
- scripts: stock 1, dynamix 2, installs 2, community 17; calls: stock 2, dynamix 4, installs 4, community 38
- args: 1: stock 2, dynamix 4, installs 4, community 38
  - arg 1: `"mod" @ %mod @ "_checkbutton"` 16, `"FileList"` 8, `"GroupList"` 7, `"NameList"` 7, `InspectTagListObject @ %index` 6 ... 4 other values
  - [stock] `Control::getValue("GroupList")` editor.cs:93
  - [dynamix] `Control::getValue("NameList")` editor.cs:102
  - [community] `control::getValue(InspectTagListObject @ %index)` Nova_LibExt.cs:752
  - [community] `control::getValue("mod" @ %mod @ "_checkbutton")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:334

## Control::getVisible
- scripts: stock 1, dynamix 2, installs 2, community 15; calls: stock 24, dynamix 48, installs 48, community 68
- args: 1: stock 24, dynamix 48, installs 48, community 68
  - arg 1: `"MEObjectList"` 70, `"TedBar"` 49, `"HelpCtrl"` 14, `"OptionsCtrl"` 14, `"TedOptionsCtrl"` 14 ... 3 other values
  - [stock] `Control::getVisible("TedOptionsCtrl")` editor.cs:212
  - [dynamix] `Control::getVisible("MEObjectList")` editor.cs:227
  - [installs] `Control::getVisible("OptionsCtrl")` editor.cs:278
  - [community] `control::getVisible(IDPPF_CTRL_BTN_FACE)` Nova_LibExt.cs:1171
  - [community] `control::getVisible(IDHUD_AIM_RET)` Nova_OpenGL.cs:1329

## Control::setActive
- scripts: stock 1, dynamix 2, installs 2, community 23; calls: stock 5, dynamix 10, installs 10, community 127
- args: 2: stock 5, dynamix 10, installs 10, community 127
  - arg 1: `removemod_button` 24, `IDSTR_TAB_VEHICLE_LAB` 13, `"mod" @ %m @ "_checkbutton1"` 8, `addmod_button` 8, `addmod_popup` 8 ... 14 other values
  - arg 2: `0` 59, `$ME::SnapToGrid` 28, `false` 25, `true` 22, `%bool` 8 ... 2 other values
  - [stock] `Control::setActive(RotationSnapCtrl, $ME::SnapRotations)` editor.cs:187
  - [dynamix] `Control::setActive(UseTerrainGrid, $ME::SnapToGrid)` editor.cs:174
  - [installs] `Control::setActive(XGridSnapCtrl, $ME::SnapToGrid)` editor.cs:243
  - [community] `control::setActive(reset_server_cache,$Gui::AllStaticsGhosted)` Nova_NetLib.cs:810
  - [community] `Control::setActive(check_showdronevehicles, false)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:1273

## Control::setText
- scripts: stock 1, dynamix 2, installs 2, community 32; calls: stock 9, dynamix 18, installs 18, community 601
- args: 2: stock 9, dynamix 18, installs 18, community 601
  - arg 1: `IDSTR_LOADING` 95, `%name @ "_helpButton"` 32, `"LockButton"` 28, `%name @ "_text"` 24, `VehicleLoadPanelTab_Custom` 24 ... 59 other values
  - arg 2: `%text` 40, `*IDSTR_NOVA_NET_INT_MOUNT_DATA` 40, `"?"` 32, `$modloader::mod[%m,fileName]` 24, `trunc($consoleWorld::frameRate) @ "FPS"` 24 ... 75 other values
  - [stock] `Control::setText(SeedTerrain, "Gen: " @ $ME::terrainSeed)` editor.cs:216
  - [dynamix] `Control::setText(TEDProcessAction, " -- Selection Action --")` editor.cs:427
  - [installs] `Control::setText("LockButton", "Unlock")` editor.cs:140
  - [community] `Control::SetText(%TempLabelName,$CDMenu::CatagoryText[%i])` CDInterface.cs:139
  - [community] `control::setText("HudDLGChatInput", $pref::chatPrependText)` Nova_OpenGL.cs:901

## Control::setValue
- scripts: stock 1, dynamix 2, installs 2, community 16; calls: stock 5, dynamix 10, installs 10, community 48
- args: 2: stock 5, dynamix 10, installs 10, community 48
  - arg 1: `"mod" @ $ml::m @ "_checkbutton"` 8, `"mod" @ %m @ "_checkbutton"` 8, `"mod" @ %mod @ "_checkbutton"` 8, `%name @ "_check"` 8, `MEUsePlaneMovement` 7 ... 5 other values
  - arg 2: `$modloader::mod[$ml::m,enabled]` 8, `$modloader::mod[%m,enabled]` 8, `$modloader::mod[%mod,disabled]` 8, `true` 8, `$ME::UsePlaneMovement` 7 ... 5 other values
  - [stock] `Control::setValue(MEUsePlaneMovement, $ME::UsePlaneMovement)` editor.cs:230
  - [dynamix] `Control::setValue(TerrainSeedText, $ME::terrainSeed)` editor.cs:239
  - [installs] `Control::setValue(XGridSnapCtrl, $ME::XGridSnap)` editor.cs:252
  - [community] `control::setValue(InspectTagListObject @ %index, %data)` Nova_LibExt.cs:785
  - [community] `Control::setValue(YGridSnapCtrl, $ME::YGridSnap)` editor.cs:182

## Control::setVisible
- scripts: stock 1, dynamix 2, installs 2, community 27; calls: stock 34, dynamix 68, installs 68, community 425
- args: 2: stock 34, dynamix 68, installs 68, community 425
  - arg 1: `"mod" @ %m @ "_txt_version"` 32, `"Creator"` 28, `"Inspector"` 28, `"LightingBox"` 28, `"MEObjectList"` 28 ... 60 other values
  - arg 2: `0` 189, `false` 182, `true` 127, `1` 83, `%bool` 13 ... 1 other values
  - [stock] `Control::setVisible("TedOptionsCtrl", false)` editor.cs:214
  - [dynamix] `Control::setVisible("TedOptionsCtrl", true)` editor.cs:238
  - [installs] `Control::setVisible("MEObjectList", false)` editor.cs:433
  - [community] `Control::SetVisible($CDMenu::CounterName[%c]@"Container",true)` CDInterface.cs:85
  - [community] `control::setVisible(enforceModloaderCheckerGreen, false)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:695

## convertSpaces
- scripts: stock 1, dynamix 1, installs 2, community 13; calls: stock 1, dynamix 1, installs 2, community 25
- args: 1: stock 1, dynamix 1, installs 2, community 25
  - arg 1: `%str` 12, `$NM::missionName` 7, `%c` 4, `$Banned::name[%index]` 1, `$CONF::scanAuthSquad` 1 ... 4 other values
  - [stock] `convertSpaces($NM::missionName)` newMission.cs:58
  - [community] `convertSpaces($Banned::name[%index])` BoPMaps/multiplayer/BoPstdlib.cs:465 (~BoP~Crow)
  - [community] `convertSpaces(%str)` RocksServerAdmin.cs:604

## createServer
- scripts: stock 1, dynamix 1, installs 2, community 3; calls: stock 1, dynamix 1, installs 2, community 3
- args: 2: stock 1, dynamix 1, installs 2, community 3
  - arg 1: `%mission` 7
  - arg 2: `false` 7
  - [stock] `createServer(%mission, false)` newMission.cs:210

## createSSMutex
- scripts: stock 1, dynamix 3, installs 1, community 15; calls: stock 2, dynamix 6, installs 2, community 32
- args: 0: stock 2, dynamix 6, installs 2, community 32
  - [stock] `createSSMutex()` console.cs:23

## cursorOff
- scripts: stock 2, dynamix 3, installs 4, community 5; calls: stock 2, dynamix 3, installs 4, community 5
- args: 1: stock 2, dynamix 3, installs 4, community 5
  - arg 1: `simCanvas` 14
  - [stock] `cursorOff(simCanvas)` newMission.cs:190

## cursorOn
- scripts: stock 3, dynamix 5, installs 6, community 19; calls: stock 6, dynamix 11, installs 12, community 35
- args: 1: stock 6, dynamix 11, installs 12, community 35
  - arg 1: `simCanvas` 60, `MainWindow` 4
  - [stock] `cursorOn(simCanvas)` ted.cs:106
  - [dynamix] `cursorOn(MainWindow)` STARSIEG/SCRIPTS/TED.CS:105

## cycleCamera
- scripts: stock 2, dynamix 9, installs 4, community 8; calls: stock 2, dynamix 9, installs 4, community 8
- args: 0: stock 2, dynamix 9, installs 4, community 8
  - [stock] `cycleCamera()` stdlib.cs:286

## damageArea
- scripts: stock 4, dynamix 6, community 94; calls: stock 15, dynamix 6, community 248
- args: 6: stock 15, dynamix 6, community 248
  - arg 1: `%target` 21, `%r` 13, `%player.bomb` 12, `%trigger` 10, `%scanned` 9 ... 73 other values
  - arg 2: `0` 249, `10` 3, `20` 3, `-16` 2, `16` 2 ... 6 other values
  - arg 3: `0` 238, `10` 12, `-50` 3, `5` 3, `-40` 2 ... 8 other values
  - arg 4: `0` 236, `-8` 6, `5` 6, `-5` 5, `42.5` 4 ... 6 other values
  - arg 5: `400` 72, `150` 48, `10` 25, `60` 13, `300` 11 ... 33 other values
  - arg 6: `2000` 39, `0` 38, `750000` 36, `1000` 19, `7500000` 15 ... 31 other values
  - [stock] `damageArea(getObjectId($fodder2), 5,5,10,12,2000)` campaign/Cybrid (Advanced)/CE3.cs:326
  - [stock] `damageArea($transport.dead, 50,50,0, 60, 10000)` campaign/Human/hc1.cs:184
  - [dynamix] `damageArea(getObjectId("MissionGroup/flyerGroup/flyer1"), 0,10,0, 60, 1000)` campaign/Human/HA0.cs:231
  - [community] `damagearea($mountaintopflyer, 10, 10, -10, 20, 1000)` Desolation.cs:546 (/ {HM} Sabre -^)
  - [community] `damageArea(%vehicle, 0, 0, 0, %reactRad, %reactDam)` campaign/post-prometheus/PPcampaignStdLib.cs:609

## damageObject
- scripts: stock 23, dynamix 46, installs 1, community 132; calls: stock 67, dynamix 93, installs 1, community 431
- args: 2: stock 67, dynamix 93, installs 1, community 431
  - arg 1: `%vehicle` 86, `%object` 43, `%vehicleId` 35, `%v` 31, `%target` 15 ... 180 other values
  - arg 2: `50000` 116, `10000` 77, `5000` 47, `100000` 37, `1000` 30 ... 40 other values
  - [stock] `damageObject("MissionGroup\\rebelGroup2\\rebe1", 4500)` campaign/Human/cin_HB.cs:146
  - [stock] `damageObject("MissionGroup\\impBase1\\Herc1", 7600)` campaign/Cybrid (Advanced)/cin_CB.cs:84
  - [dynamix] `damageObject("MissionGroup\\rebelGroup2\\eman", 4500)` campaign/Human/cin_HB.cs:144
  - [installs] `damageobject(playermanager::playernumtovehicleid(2049), 50000)` Starsiege/Multiplayer/dm_avalanche.cs:58 (Chupie Doll & Youth in Asia)
  - [community] `damageObject("MissionGroup\\Titan\\cinSpacC1", 10000)` campaign/post-prometheus/cin_ab1.cs:57
  - [community] `damageObject("MissionGroup/ruinGroup/ruinGen", 6000)` MartianNight.cs:236

## dataRelease
- scripts: stock 1, dynamix 13, community 18; calls: stock 1, dynamix 32, community 37
- args: 2: stock 1, dynamix 32, community 37
  - arg 1: `0` 34, `%vehicle` 18, `%player` 12, `$king` 4, `%vid` 1 ... 1 other values
  - arg 2: `"hasFlag"` 18, `strcat(%playerNum, "isIt")` 8, `strcat(%playerNum, "choke")` 6, `strcat(%playerNum, "sack")` 6, `strcat(%playerNum, "snuff")` 6 ... 10 other values
  - [stock] `dataRelease(%vehicle, "hasFlag")` CTFstdLib.cs:248
  - [dynamix] `dataRelease(0, strcat(%playerNum, "friendlyKills"))` STARSIEG/SCRIPTS/TAGSTDLI.CS:230
  - [community] `dataRelease(0, strcat(%playerNum, "deaths"))` tagStdLib.cs:227
  - [community] `dataRelease(0, strcat(%playerNum, "snuff"))` SWARM_Mai_Lay_Dan.cs:326

## dataRetrieve
- scripts: stock 8, dynamix 16, installs 2, community 76; calls: stock 44, dynamix 199, installs 2, community 723
- args: 2: stock 44, dynamix 199, installs 2, community 723
  - arg 1: `0` 358, `%vehicle` 99, `weaponDatabase` 42, `%destroyed` 38, `armorDatabase` 36 ... 31 other values
  - arg 2: `"hasFlag"` 138, `%key` 96, `%collectedKey` 54, `%flagKey` 41, `strcat(%color, "FlagCarried")` 39 ... 102 other values
  - [stock] `dataRetrieve(0, strcat(%color, "FlagCarried"))` CTFstdLib.cs:107
  - [stock] `dataRetrieve(%attacker, "hasCountdownSpawned")` multiplayerStdLib.cs:878
  - [dynamix] `dataRetrieve(0, strcat(%playerNum, "friendlyKills"))` STARSIEG/SCRIPTS/TAGSTDLI.CS:264
  - [installs] `dataRetrieve(%playerId, %order)` missionstdlib.cs:1516
  - [community] `dataRetrieve(getNextObject("NamedGuiSet",0),"menuSet")` console.cs:10
  - [community] `dataRetrieve(turretDatabase, newturret_ @ $MLturr_arr)` Nova_Databases.cs:223

## dataStore
- scripts: stock 11, dynamix 19, community 75; calls: stock 79, dynamix 267, community 725
- args: 3: stock 79, dynamix 267, community 725
  - arg 1: `0` 589, `mountDatabase` 72, `%playerNum` 55, `%this` 38, `%attacker` 24 ... 37 other values
  - arg 2: `%flagCountKey` 77, `MLmnt_arr_id @ $MLmnt_arr++` 66, `"isActive"` 54, `%key` 52, `strcat(%color, "FlagCarried")` 37 ... 107 other values
  - arg 3: `0` 306, `1` 147, `%id` 108, `True` 49, `"Yes"` 43 ... 62 other values
  - [stock] `dataStore(0, %key, dataRetrieve(0, %key) + %amount)` CTFstdLib.cs:645
  - [stock] `dataStore(%offender, "hasCountdownSpawned", False)` multiplayerStdLib.cs:909
  - [dynamix] `dataStore(0, %tagKey, 1 + dataRetrieve(0, %tagKey))` STARSIEG/SCRIPTS/TAGSTDLI.CS:121
  - [community] `dataStore(HashTable, %file, String::toUpper(%crc))` Nova_start.cs:161
  - [community] `dataStore(0, strcat(%playerNum, "friendlyKills"), 0)` tagStdLib.cs:206

## dbecho
- scripts: stock 7, dynamix 23, installs 2, community 4; calls: stock 233, dynamix 650, installs 8, community 51
- args: 2: stock 205, dynamix 564, community 35; 4: stock 14, dynamix 43, installs 4, community 8; 9: stock 14, dynamix 43, installs 4, community 8
  - arg 1: `$LEVEL` 645, `1` 159, `5` 116, `3` 22
  - arg 2: `"DEBUG: Distance difference: "` 69, `"DEBUG: checkDistance ( "` 46, `"Object " @ %name @ " not found."` 24, `"init()"` 24, `"initFormations()"` 24 ... 141 other values
  - arg 3: `%obj1` 69, `%var` 69
  - arg 4: `"m"` 69, `" "` 63, `""` 6
  - arg 5: `%obj2` 69
  - arg 6: `" ) "` 69
  - arg 7: `%distance` 69
  - arg 8: `"m CALLBACK: "` 69
  - [stock] `dbecho($LEVEL, "missionFailed(" @ %reason @ ")")` campaign/Human/HC2.cs:772
  - [stock] `dbecho($LEVEL, "vehicle::onSpot() = " @ %target)` campaign/Cybrid (Advanced)/CA4.cs:349
  - [dynamix] `dbecho($LEVEL, "caravanTalks(" @ %channel @ ")")` campaign/Human/HC2.cs:632
  - [installs] `dbEcho(5, "DEBUG: Distance difference: ", %var, "m")` missionstdlib.cs:1112
  - [community] `dbecho($LEVEL, "onMissionStart(" @ %playerNum @ ")")` CA4.cs:80
  - [community] `dbEcho(3, "DEBUG: Distance difference: ", %var, "m")` sspw_mods/Krystal_Mod/missionStdLib.cs:1157

## debug
- scripts: dynamix 1; calls: dynamix 23; **also defined as a script function in the corpus**
- args: 1: dynamix 23
  - arg 1: `"POWER 1!"` 1, `"POWER 2!"` 1, `"Repair.id == " @ $repair.id` 1, `"TurretId = " @ %turretId` 1, `"beginExecutioner()"` 1 ... 18 other values
  - [dynamix] `debug("turrets onlined = " @ $repair.turretsOnlined)` STARSIEG/CAMPAIGN/HUMAN/HC3_CAGE.CS:582

## defaultMountables
- scripts: stock 71, dynamix 278, installs 143, community 575; calls: stock 71, dynamix 278, installs 143, community 575; **also defined as a script function in the corpus**
- args: 0: community 36; 2: stock 7, dynamix 10, installs 14, community 10; 3: stock 1, dynamix 1, installs 2, community 3; 4: stock 1, dynamix 4, installs 2, community 5; 5: stock 5, dynamix 19, installs 11, community 28; 6: stock 5, dynamix 17, installs 10, community 33; 7: dynamix 8, community 5; 8: stock 52, dynamix 219, installs 104, community 453; 9: community 2
  - arg 1: `102` 139, `101` 93, `110` 78, `143` 75, `108` 71 ... 29 other values
  - arg 2: `200` 221, `204` 186, `202` 147, `201` 92, `230` 91 ... 11 other values
  - arg 3: `801` 284, `800` 155, `806` 142, `802` 135, `0` 117 ... 9 other values
  - arg 4: `928` 150, `926` 140, `927` 89, `306` 87, `307` 48 ... 40 other values
  - arg 5: `927` 151, `411` 80, `926` 77, `930` 76, `400` 66 ... 36 other values
  - arg 6: `820` 96, `400` 88, `865` 71, `432` 56, `408` 47 ... 38 other values
  - arg 7: `830` 210, `810` 89, `820` 85, `865` 70, `812` 66 ... 30 other values
  - arg 8: `850` 137, `885` 130, `810` 87, `811` 59, `865` 52 ... 28 other values
  - [stock] `defaultMountables(101, 202, 801, 927 , 400, 885, 811, 865)` datTank_rb_aven.cs:81
  - [stock] `defaultMountables(108, 204, 801, 927, 400, 865, 830, 885)` datTank_pi_drea.cs:84
  - [dynamix] `defaultMountables(110, 204, 802, 928, 411, 810, 831, 885)` datTank_kn_pala.cs:79
  - [installs] `defaultMountables(143, 230, 806, 333, 927, 431, 812, 865)` datherc_mg_exec.cs:90
  - [community] `defaultMountables(102, 225, 807, 934 , 426, 820, 910, 914)` datTank_rb_aven2.cs:81
  - [community] `defaultMountables(111, 225, 806, 333, 932, 429, 850, 811)` datHerc_ca_basl2.cs:96

## defaultWeapons
- scripts: stock 54, dynamix 236, installs 109, community 542; calls: stock 54, dynamix 236, installs 109, community 542; **also defined as a script function in the corpus**
- args: 0: community 10; 1: stock 7, dynamix 19, installs 14, community 73; 2: stock 21, dynamix 100, installs 44, community 196; 3: stock 1, dynamix 5, installs 2, community 28; 4: stock 19, dynamix 91, installs 37, community 162; 5: community 4; 6: stock 6, dynamix 21, installs 12, community 66; 8: community 3
  - arg 1: `103` 59, `127` 57, `102` 56, `101` 52, `118` 49 ... 67 other values
  - arg 2: `103` 60, `107` 57, `127` 57, `101` 56, `102` 56 ... 61 other values
  - arg 3: `117` 78, `109` 38, `121` 34, `133` 29, `104` 26 ... 53 other values
  - arg 4: `117` 76, `121` 46, `109` 38, `125` 25, `116` 24 ... 47 other values
  - arg 5: `126` 40, `105` 29, `111` 13, `101` 4, `103` 3 ... 17 other values
  - arg 6: `126` 40, `105` 29, `118` 14, `101` 4, `103` 3 ... 15 other values
  - arg 7: `105` 1, `125` 1, `126` 1
  - arg 8: `105` 1, `125` 1, `126` 1
  - [stock] `defaultWeapons(102, 102, 117, 117, 126 , 126)` datHerc_kn_apoc.cs:95
  - [stock] `defaultWeapons(117, 117, 113, 107, 126 , 126)` datHerc_ha_apoc.cs:99
  - [dynamix] `defaultWeapons(102, 102, 116, 116, 126 , 126)` scripts/datHerc_tr_apoc.cs:95
  - [installs] `defaultWeapons(117, 117, 117, 117, 105, 105)` datherc_pi_apoc.cs:96
  - [community] `defaultWeapons(102, 102, 117, 117, 126 , 126, 126 , 126)` X ModSet 2/DatHerc_tr_apmi.cs:97
  - [community] `defaultWeapons(%weapon1, %weapon2, %weapon3, %weapon4)` MI_datHerc_cy_shep.cs:236

## defineKey
- scripts: stock 1, dynamix 3, installs 2, community 2; calls: stock 120, dynamix 360, installs 240, community 2
- args: 4: stock 120, dynamix 360, installs 240, community 2
  - arg 1: `KEY_DECIMAL` 8, `KEY_0` 6, `KEY_1` 6, `KEY_2` 6, `KEY_3` 6 ... 115 other values
  - arg 2: `""` 282, `","` 12, `"-"` 12, `"."` 12, `"0x0d"` 12 ... 71 other values
  - arg 3: `""` 282, `"*"` 12, `"0x0d"` 12, `"+"` 11, `"."` 10 ... 73 other values
  - arg 4: `""` 332, `"win"` 12, `"app"` 6, `"backspace"` 6, `"capslock"` 6 ... 64 other values
  - [stock] `defineKey(KEY_NUMPADCOMMA, ",", ",", "numpadcomma")` keyboardSetup.cs:126
  - [dynamix] `defineKey(KEY_NUMPADEQUALS, "=", "=", "numpadequals")` keyboardsetup.cs:115
  - [installs] `defineKey(KEY_BACK, "0x08", "0x08", "backspace")` keyboardsetup.cs:36
  - [community] `defineKey(KEY_DECIMAL, ".", ".", "numpaddecimal")` quickchat.cs:689

## deleteFunctions
- scripts: stock 2, dynamix 5, installs 4, community 150; calls: stock 18, dynamix 44, installs 36, community 8565
- args: 1: stock 18, dynamix 44, installs 36, community 8565
  - arg 1: `"*::structure::*"` 186, `"*::trigger::*"` 186, `"*::turret::*"` 186, `"*::vehicle::*"` 186, `"structure::*"` 186 ... 566 other values
  - [stock] `deleteFunctions("*::structure::*")` stdlib.cs:163
  - [stock] `deleteFunctions("onSPClientInit")` newMission.cs:98
  - [dynamix] `deleteFunctions("*::vehicle::*")` stdlib.cs:161
  - [installs] `deleteFunctions("*::trigger::*")` stdlib.cs:167
  - [community] `deleteFunctions("ZenTransporter2::trigger::onContact")` MP Campaigns  Version S16/Contents to Multiplayer Folder/SaltRiverCanyon.cs:651 (Slade & Filthy Clyde)
  - [community] `deleteFunctions("ZenTransporter1::trigger::onContact")` maps/starsiege/multiplayer/c_Arctic_Survey.cs:1310 (Slade)

## deleteObject
- scripts: stock 3, dynamix 11, installs 7, community 432; calls: stock 7, dynamix 22, installs 19, community 3186
- args: 1: stock 7, dynamix 22, installs 19, community 3179; 2: community 1; 7: community 6
  - arg 1: `"MissionGroup"` 252, `"MissionCleanup"` 251, `%player.group` 90, `EditControl` 64, `%player.bomb` 53 ... 571 other values
  - arg 2: `shellVol` 6, `%id` 1
  - arg 3: `darkstarVol` 6
  - arg 4: `editorVol` 6
  - arg 5: `gameObjectsVol` 6
  - arg 6: `soundVol` 6
  - arg 7: `scriptsVol` 6
  - [stock] `deleteObject("MissionCleanup")` stdlib.cs:151
  - [stock] `deleteObject(ConsoleScheduler)` newMission.cs:207
  - [dynamix] `deleteObject("MissionCleanupGroup")` scripts/stdlib.cs:156
  - [installs] `DeleteObject($ME::InspectObject)` editor.cs:162
  - [community] `deleteObject("NamedGuiSet\\" @ %id @ "\\scrollUpdater")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:582
  - [community] `deleteObject(getNextObject(%set,getNextObject(%set,0)))` console.cs:17

## deleteServer
- scripts: stock 3, dynamix 8, installs 6, community 22; calls: stock 4, dynamix 9, installs 8, community 35
- args: 0: stock 4, dynamix 9, installs 8, community 35
  - [stock] `deleteServer()` Server.cs:59

## deleteVariables
- scripts: stock 4, dynamix 22, installs 10, community 434; calls: stock 8, dynamix 41, installs 20, community 16689
- args: 0: community 18; 1: stock 8, dynamix 41, installs 20, community 16671
  - arg 1: `"arg*"` 320, `"$ScoreBoard::PlayerColumn*"` 315, `"$ScoreBoard::TeamColumn*"` 311, `$navAlpha` 190, `$navBravo` 170 ... 937 other values
  - [stock] `deleteVariables("$ScoreBoard::PlayerColumn*")` CTFstdLib.cs:790
  - [stock] `deleteVariables("$ScoreBoard::TeamColumn*")` multiplayer/WAR_Martian_Standoff.cs:319
  - [community] `deleteVariables("$List::"@%list@"_property_"@%elm@"*")` Presto/List.cs:158
  - [community] `deleteVariables("server::voteTotal" @ dataRetrieve(%IP,lastVoteArg))` Nova_NetLib.cs:1177

## disconnect
- scripts: stock 1, dynamix 2, installs 2, community 17; calls: stock 1, dynamix 2, installs 2, community 20
- args: 0: stock 1, dynamix 2, installs 2, community 20
  - [stock] `disconnect()` editor.cs:698

## dist
- scripts: stock 1, dynamix 3, community 1; calls: stock 1, dynamix 3, community 2; **also defined as a script function in the corpus**
- args: 2: stock 1, dynamix 3, community 2
  - arg 1: `$customLocation` 3, `$navStartLocation` 1, `%ai0.posx` 1, `%ai0.posy` 1
  - arg 2: `getPosition(getObjectId("MissionGroup/..` 4, `%ai[%i].posx` 1, `%ai[%i].posy` 1
  - [stock] `dist($customLocation, getPosition(getObjectId("MissionGroup/Turrets/Northern Defensive Turret")))` training/training2.cs:198
  - [dynamix] `dist($navStartLocation, getPosition(getObjectId("MissionGroup/Turrets/Northern Defensive Turret")))` training/training2.cs:426
  - [community] `dist(%ai0.posx,%ai[%i].posx)` GLUtil.cs:632

## droneAnim
- scripts: stock 8, dynamix 11, installs 16, community 15; calls: stock 8, dynamix 11, installs 16, community 15; **also defined as a script function in the corpus**
- args: 2: stock 8, dynamix 11, installs 16, community 15
  - arg 1: `2.0` 50
  - arg 2: `0.25` 50
  - [stock] `droneAnim(2.0, 0.25)` datDroneGeneric.cs:14

## droneBase
- scripts: stock 19, dynamix 21, installs 38, community 26; calls: stock 19, dynamix 21, installs 38, community 26; **also defined as a script function in the corpus**
- args: 8: stock 19, dynamix 21, installs 38, community 26
  - arg 1: `IDVEH_CY_OMNI` 7, `IDVEH_TR_UTIL_TRUCK` 7, `IDVEH_RB_THUM` 6, `IDVEH_TR_FLTB_FUEL` 6, `IDVEH_CY_JAMM` 5 ... 18 other values
  - arg 2: `"RBFLTB"` 14, `"TRBIGAMMO"` 12, `"TRFUEL"` 6, `"CYJAMM"` 5, `"CYPROT"` 5 ... 20 other values
  - arg 3: `"cy_omni.dts"` 7, `"tr_util.dts"` 7, `"rb_thum.dts"` 6, `"tr_fltb_fuel.dts"` 6, `"tr_sove.dts"` 6 ... 15 other values
  - arg 4: `5.00` 97, `10.00` 6, `4` 1
  - arg 5: `30.00` 97, `90.00` 6, `40` 1
  - arg 6: `0.85` 98, `2.00` 6
  - arg 7: `2` 97, `10` 6, `8` 1
  - arg 8: `1500` 103, `3600` 1
  - [stock] `droneBase(IDVEH_CY_PROT, "CYPROT", "cy_prot.dts", 5.00, 30.00 , 0.85, 2 , 1500)` datDrone_cy_prot.cs:4
  - [stock] `droneBase(IDVEH_TR_SURV, "TRSURV", "tr_surv.dts", 5.00, 30.00 , 0.85, 2 , 1500)` datDrone_tr_surv.cs:7
  - [dynamix] `droneBase(IDVEH_CY_OMNI, "CYOMNI", "cy_omni.dts", 5.00, 30.00 , 0.85, 2 , 1500)` STARSIEG/SCRIPTS/DATDRON1.CS:3
  - [installs] `droneBase(IDVEH_TR_SOVE, "SOVE", "tr_sove.dts", 5.00, 30.00 , 0.85, 2 , 1500)` datdrone_tr_sove.cs:4
  - [community] `droneBase(IDVEH_TA_LAZA, "LAZA", "ta_laza.dts", 4, 40, 0.85, 8, 3600)` datTank_ta_laza.cs:7
  - [community] `droneBase(IDVEH_RB_THUM, "THUM", "rb_thum.dts", 5.00, 30.00 , 0.85, 2 , 1500)` DatDrone_RB_THUM.cs:4

## droneColl
- scripts: stock 8, dynamix 11, installs 16, community 20; calls: stock 8, dynamix 11, installs 16, community 20; **also defined as a script function in the corpus**
- args: 4: stock 8, dynamix 11, installs 16, community 20
  - arg 1: `0.0` 50, `0` 5
  - arg 2: `0.0` 50, `0` 5
  - arg 3: `2.9` 27, `6.9` 8, `8.9` 8, `12.9` 5, `3.4` 5 ... 2 other values
  - arg 4: `3` 17, `7` 9, `9` 8, `35` 6, `13` 5 ... 3 other values
  - [stock] `droneColl(0.0, 0.0, 12.9, 13)` datDrone_rb_thum.cs:13
  - [stock] `droneColl(0.0, 0.0, 3.4, 3.5)` datDrone_tr_util.cs:11
  - [dynamix] `droneColl(0.0, 0.0, 2.9, 35)` datDrone_cy_omni.cs:12
  - [installs] `droneColl(0.0, 0.0, 2.9, 16)` datdrone_cy_jamm.cs:13
  - [community] `droneColl(0.0, 0.0, 8.9, 9)` scripts/scripts.vol/datDrone_tr_sove.cs:13
  - [community] `droneColl(0.0, 0.0, 2.9, 3)` scripts/scripts.vol/datDrone_cy_prot.cs:13

## droneExplosion
- scripts: stock 29, dynamix 41, installs 59, community 65; calls: stock 29, dynamix 41, installs 59, community 65; **also defined as a script function in the corpus**
- args: 2: stock 29, dynamix 41, installs 59, community 65
  - arg 1: `true` 189, `false` 5
  - arg 2: `25` 89, `15.0` 24, `50` 15, `20.0` 13, `25.0` 12 ... 12 other values
  - [stock] `droneExplosion(false, 20.0)` datDrone_tr_mino.cs:6
  - [stock] `droneExplosion(true, 25.0)` datDrone_tr_ammo.cs:7
  - [dynamix] `droneExplosion(true, 140.0)` STARSIEG/SCRIPTS/DATDRON3.CS:6
  - [installs] `droneExplosion(true, 13.0)` datdrone_tr_big_personnel.cs:6
  - [community] `droneExplosion(true, 15.0)` scripts/scripts.vol/datDrone_tr_sove.cs:40
  - [community] `droneExplosion(true, 10.0)` scripts/scripts.vol/datDrone_cy_jamm.cs:44

## dronePos
- scripts: stock 8, dynamix 11, installs 16, community 15; calls: stock 8, dynamix 11, installs 16, community 15; **also defined as a script function in the corpus**
- args: 4: stock 8, dynamix 11, installs 16, community 15
  - arg 1: `25.00` 21, `15.00` 16, `45.00` 13
  - arg 2: `3.00` 50
  - arg 3: `30.00` 50
  - arg 4: `-15.50` 29, `-25.50` 21
  - [stock] `dronePos(25.00, 3.00, 30.00 , -25.50)` datDroneGeneric.cs:5
  - [stock] `dronePos(15.00, 3.00, 30.00 , -15.50)` datDrone_cy_prot.cs:7
  - [dynamix] `dronePos(45.00, 3.00, 30.00 , -15.50)` STARSIEG/SCRIPTS/DATDRO03.CS:7

## droneRot
- scripts: stock 8, dynamix 11, installs 16, community 15; calls: stock 8, dynamix 11, installs 16, community 15; **also defined as a script function in the corpus**
- args: 4: stock 8, dynamix 11, installs 16, community 15
  - arg 1: `6.00` 50
  - arg 2: `35.00` 50
  - arg 3: `25.00` 50
  - arg 4: `65.00` 50
  - [stock] `droneRot(6.00, 35.00, 25.00, 65.00)` datDroneGeneric.cs:8

## droneSound
- scripts: stock 8, dynamix 11, installs 16, community 15; calls: stock 8, dynamix 11, installs 16, community 15; **also defined as a script function in the corpus**
- args: 2: stock 8, dynamix 11, installs 16, community 15
  - arg 1: `IDSFX_TANK_ENGINE_1` 50
  - arg 2: `TRUE` 50
  - [stock] `droneSound(IDSFX_TANK_ENGINE_1, TRUE)` datDroneGeneric.cs:17

## drop
- scripts: stock 1, dynamix 1, installs 2, community 3; calls: stock 1, dynamix 1, installs 2, community 3
- args: 0: stock 1, dynamix 1, installs 2, community 3
  - [stock] `drop()` newMission.cs:179

## dropPod
- scripts: stock 18, dynamix 30, community 185; calls: stock 96, dynamix 203, community 740
- args: 1: stock 33, dynamix 64, community 20; 2: stock 31, dynamix 51, community 14; 3: stock 6, dynamix 8, community 41; 4: stock 6, dynamix 20, community 27; 6: stock 17, dynamix 57, community 305; 7: stock 3, dynamix 3, community 333
  - arg 1: `%x` 140, `%scannerX` 67, `getObjectId("MissionGroup/podSpots/spo..` 64, `-686` 56, `-759` 56 ... 164 other values
  - arg 2: `%y` 141, `%scannerY` 67, `688` 28, `720` 28, `752` 28 ... 147 other values
  - arg 3: `117` 112, `%scannerZ` 67, `(%z + 1000)` 63, `%z` 57, `%spotterZ` 26 ... 85 other values
  - arg 4: `%x` 84, `%scannedX` 67, `-686` 56, `-759` 56, `%targetX` 26 ... 125 other values
  - arg 5: `%y` 78, `%scannedY` 67, `688` 28, `720` 28, `752` 28 ... 98 other values
  - arg 6: `117` 112, `%z` 72, `%scannedZ` 67, `%targetZ` 26, `116.7` 24 ... 69 other values
  - arg 7: `%herc` 56, `$Ob` 21, `$squad2Herc1` 21, `$squad2Herc2` 21, `$squad2Herc3` 21 ... 32 other values
  - [stock] `dropPod("MissionGroup/markers/marker1", $cybrid1)` campaign/Human/HE3.cs:164
  - [stock] `dropPod(getObjectId("MissionGroup/podSpots/spot1"))` campaign/Human/HD1.cs:380
  - [dynamix] `dropPod("MissionGroup/markers/marker2", $cybrid2)` campaign/Menschen/HE3.cs:166
  - [community] `dropPod((%x + 80), (%y + 40), %z @ %point1, $cy1)` 1on1.cs:571
  - [community] `dropPod(%x, %y, %z + 3000, %x, %y, %z+10, %clone)` RocksKlones.cs:541

## dumpDamage
- scripts: stock 1, dynamix 4, installs 2, community 8; calls: stock 1, dynamix 4, installs 2, community 8
- args: 1: stock 1, dynamix 4, installs 2, community 8
  - arg 1: `%targetId` 11, `%id` 2, `%vid` 2
  - [stock] `dumpDamage(%targetId)` missionStdLib.cs:1190
  - [community] `dumpDamage(%vid)` SQCGen.cs:562
  - [community] `dumpDamage(%id)` Nova_LibExt.cs:2025

## dynDataWriteClassType
- scripts: dynamix 9, community 8; calls: dynamix 9, community 16
- args: 2: dynamix 9, community 16
  - arg 1: `Droppoint` 16, `"ScanXEntry"` 5, `"EncyclopediaEntry"` 4
  - arg 2: `"modLoaderLog.html"` 8, `%file` 8, `"campaign\\human\\ScanX.ddb"` 5, `"campaign\\human\\Encyclopedia.ddb"` 3, `"Encyclopedia.ddb"` 1
  - [dynamix] `dynDataWriteClassType("EncyclopediaEntry", "Encyclopedia.ddb")` STARSIEG/CAMPAIGN/HUMAN/ENCYCLOP.CS:34
  - [community] `dynDataWriteClassType(Droppoint, "modLoaderLog.html")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:2334
  - [community] `dynDataWriteClassType(droppoint, %file)` Nova_Lib.cs:2328

## echo
- scripts: stock 26, dynamix 66, installs 21, community 356; calls: stock 99, dynamix 262, installs 157, community 2989
- args: 0: community 1; 1: stock 94, dynamix 241, installs 150, community 2442; 2: stock 4, dynamix 15, installs 7, community 138; 3: stock 1, dynamix 4, community 68; 4: dynamix 2, community 29; 5: community 3; 6: community 44; 7: community 4; 8: community 80; 9: community 7; 10: community 16; 11: community 4; 12: community 48; 13: community 24; 14: community 8; 16: community 5; 18: community 16; 20: community 4; 22: community 8; 24: community 8; 26: community 4; 38: community 4; 48: community 8; 50: community 8; 66: community 4; 70: community 4
  - arg 1: `%player@" "@getname(%player)@" purchas..` 438, `%errSelf` 48, `$CmdLineServerPrefs` 37, `"Could not locate specified file:"` 35, `%msg` 33 ... 1025 other values
  - arg 2: `$arg[%i++]` 268, `%id` 56, `$CmdLineServerPrefs` 37, `$pa[%i++]` 24, `*$arg[0]` 24 ... 36 other values
  - arg 3: `" "` 304, `" not found."` 30, `"] - "` 16, `" already exists in the NovaUI setting..` 8, `" ]"` 7 ... 21 other values
  - arg 4: `$arg[%i++]` 268, `$pa[%i++]` 24, `*$arg[%i++]` 20, `*$arg[1]` 8, `" <= salvage at "` 3 ... 11 other values
  - arg 5: `" "` 292, `%x` 6, `%start` 3, `%vehicle.ingPoint` 3, `"y."` 2 ... 5 other values
  - arg 6: `$arg[%i++]` 256, `$pa[%i++]` 24, `" "` 8, `$arg[2]` 8, `flt($arg[%i++])` 4 ... 4 other values
  - arg 7: `" "` 248, `%y` 6, `%stop` 3, `%what` 3, `%_5` 1 ... 3 other values
  - arg 8: `$arg[%i++]` 216, `$pa[%i++]` 24, `" "` 8, `$arg[3]` 8, `" T:"` 3 ... 1 other values
  - [stock] `echo("function dropAtTenYardLine(%vehicleId)")` multiplayer/Starsiege_Football.cs:254 (Brother Youth in Asia of the clan NHMK)
  - [stock] `echo("DEBUG: Cargo ship was not sliding...")` campaign/Human/HA2.cs:591
  - [dynamix] `echo("giveBallToTeam(%toOtherTeam, %message)")` multiplayer/Starsiege_Football.cs:615
  - [installs] `echo("--------- players AI[0] ", %player.AI[0])` Starsiege/Multiplayer/tdm_ai_2_die_4.cs:102 (Louie McCrady (Hercasaurus Rex/Tyranny)
  - [community] `echo("function destroyThisPlayer(%playerNum)")` multiplayer/Hawks_Home.cs:502 (IHI*IG*Black Hawk(t)
  - [community] `echo("modloader::setServerGameSpeed(0.05-5);")` Nova_NetLib.cs:841

## editActionMap
- scripts: stock 19, dynamix 11, community 17; calls: stock 20, dynamix 11, community 17
- args: 1: stock 20, dynamix 11, community 17
  - arg 1: `Herc` 47, `CameraOrbit` 1
  - [stock] `editActionMap(CameraOrbit)` keyMaps/MW.cs:20
  - [stock] `editActionMap(Herc)` keyMaps/_defJoystick.cs:9

## editBox
- scripts: community 4; calls: community 6
- args: 3: community 6
  - arg 1: `"Load Custom Shape"` 2, `"Animation Speed"` 1, `"AutoSave Time"` 1, `"Import which sequence?"` 1, `"Object Class"` 1
  - arg 2: `"Type in the name of the shape you wou..` 2, `"Enter AutoSave Interval in Minutes:"` 1, `"Enter Object Classname (ex. SimGui::S..` 1, `"Enter sequence #"` 1, `"Higher the number, faster the Animati..` 1
  - arg 3: `Guishapeview::shape` 2, `"GLEdit::AutoSaveTime"` 1, `"GLEdit::NewCtrl"` 1, `Show::seqNum` 1, `Simgame::Timescale` 1
  - [community] `editBox("Import which sequence?", "Enter sequence #", Show::seqNum)` dbshow/show2.cs:104
  - [community] `EditBox("AutoSave Time","Enter AutoSave Interval in Minutes:","GLEdit::AutoSaveTime")` GLToolbar.cs:92

## EncyclopediaFlush
- scripts: community 2; calls: community 4
- args: 0: community 4
  - [community] `encyclopediaFlush()` Mods/German.cs:38

## EncyclopediaLoad
- scripts: community 2; calls: community 4
- args: 1: community 4
  - arg 1: `"Mods\\French\\" @ $consoleWorld::appe..` 2, `"Mods\\german\\" @ $consoleWorld::appe..` 2
  - [community] `encyclopediaLoad("Mods\\german\\" @ $consoleWorld::appendedSearchPath @ "\\encyclopedia.ddb")` Mods/German.cs:39
  - [community] `encyclopediaLoad("Mods\\French\\" @ $consoleWorld::appendedSearchPath @ "\\encyclopedia.ddb")` Mods/French.cs:39

## EncyclopediaWrite
- scripts: stock 2, community 5; calls: stock 2, community 5
- args: 1: stock 2, community 5
  - arg 1: `"campaign\\cybrid (Advanced)\\Encyclop..` 2, `"campaign\\human\\Encyclopedia.ddb"` 2, `"campaign\\Humain\\Encyclopedia.ddb"` 1, `"campaign\\cybride\\Encyclopedia.ddb"` 1, `"campaign\\haunts\\Encyclopedia.ddb"` 1
  - [stock] `encyclopediaWrite("campaign\\human\\Encyclopedia.ddb")` campaign/Human/encyclopedia.cs:2835
  - [stock] `encyclopediaWrite("campaign\\cybrid (Advanced)\\Encyclopedia.ddb")` campaign/Cybrid (Advanced)/encyclopedia.cs:1177
  - [community] `encyclopediaWrite("campaign\\cybride\\Encyclopedia.ddb")` Mods/French/Campaign/Cybrid (Advanced)/encyclopedia.cs:1226
  - [community] `encyclopediaWrite("campaign\\Humain\\Encyclopedia.ddb")` Mods/French/Campaign/Human/encyclopedia.cs:2996

## engineInfo1
- scripts: stock 1, dynamix 4, installs 2, community 12; calls: stock 32, dynamix 116, installs 64, community 331; **also defined as a script function in the corpus**
- args: 6: community 20; 7: stock 32, dynamix 116, installs 64, community 311
  - arg 1: `IDENG_CYB1` 17, `IDENG_CYB10` 17, `IDENG_CYB2` 17, `IDENG_CYB3` 17, `IDENG_CYB4` 17 ... 75 other values
  - arg 2: `IDENG_CYB10_L` 17, `IDENG_CYB1_L` 17, `IDENG_CYB2_L` 17, `IDENG_CYB3_L` 17, `IDENG_CYB4_L` 17 ... 75 other values
  - arg 3: `"cyEngineL1_S.bmp"` 18, `"cyEngineL2_S.bmp"` 18, `"cyEngineL3_S.bmp"` 18, `"cyEngineM2_S.bmp"` 18, `"cyEngineM3_S.bmp"` 18 ... 28 other values
  - arg 4: `"cyEngineL1_SD.bmp"` 18, `"cyEngineL2_SD.bmp"` 18, `"cyEngineL3_SD.bmp"` 18, `"cyEngineM2_SD.bmp"` 18, `"cyEngineM3_SD.bmp"` 18 ... 28 other values
  - arg 5: `"cyEngineL1_L.bmp"` 18, `"cyEngineL2_L.bmp"` 18, `"cyEngineL3_L.bmp"` 18, `"cyEngineM2_L.bmp"` 18, `"cyEngineM3_L.bmp"` 18 ... 28 other values
  - arg 6: `"cyEngineL1_LD.bmp"` 18, `"cyEngineL2_LD.bmp"` 18, `"cyEngineL3_LD.bmp"` 18, `"cyEngineM2_LD.bmp"` 18, `"cyEngineM3_LD.bmp"` 18 ... 28 other values
  - arg 7: `IDCSPEC_ENG_CYB1` 16, `IDCSPEC_ENG_CYB10` 16, `IDCSPEC_ENG_CYB2` 16, `IDCSPEC_ENG_CYB3` 16, `IDCSPEC_ENG_CYB4` 16 ... 59 other values
  - [stock] `engineInfo1(IDENG_HUM1, IDENG_HUM1_L, "huEngineS1_S.bmp", "huEngineS1_SD.bmp", "huEngineS1_L.bmp", "huEngineS1_LD.bmp", IDCSPEC_ENG_HUM1)` datEngine.cs:30
  - [dynamix] `engineInfo1(IDENG_HUM2, IDENG_HUM2_L, "huEngineM1_S.bmp", "huEngineM1_SD.bmp", "huEngineM1_L.bmp", "huEngineM1_LD.bmp", IDCSPEC_ENG_HUM2)` STARSIEG/SCRIPTS/DATENGIN.CS:42
  - [installs] `engineInfo1(IDENG_HUM4, IDENG_HUM4_L, "huEngineS2_S.bmp", "huEngineS2_SD.bmp", "huEngineS2_L.bmp", "huEngineS2_LD.bmp", IDCSPEC_ENG_HUM2)` datengine.cs:42
  - [community] `engineInfo1(IDENG_HUM1, IDENG_HUM1_L, "huEngineS1_S.bmp", "huEngineS1_SD.bmp", "huEngineS1_L.bmp", "huEngineS1_LD.bmp")` datEngine.cs:30
  - [community] `engineInfo1(IDENG_HUM7, IDENG_HUM7_L, "huEngineS3_S.bmp", "huEngineS3_SD.bmp", "huEngineS3_L.bmp", "huEngineS3_LD.bmp", IDCSPEC_ENG_HUM3)` scripts/scripts.vol/datEngine.cs:54

## engineInfo2
- scripts: stock 1, dynamix 4, installs 2, community 12; calls: stock 32, dynamix 116, installs 64, community 331; **also defined as a script function in the corpus**
- args: 5: community 20; 6: stock 32, dynamix 116, installs 64, community 311
  - arg 1: `4` 113, `1` 94, `3` 75, `2` 71, `5` 71 ... 6 other values
  - arg 2: `H` 262, `C` 260, `824` 3, `369` 2, `1060` 1 ... 15 other values
  - arg 3: `620` 36, `1012` 24, `1073` 24, `506` 24, `716` 24 ... 97 other values
  - arg 4: `6.0` 44, `2.5` 35, `2.0` 33, `4.5` 30, `5.0` 30 ... 39 other values
  - arg 5: `x` 154, `M` 132, `L` 126, `S` 111, `1050` 3 ... 13 other values
  - arg 6: `1200` 43, `1600` 30, `800` 30, `2200` 26, `3200` 26 ... 42 other values
  - [stock] `engineInfo2(6 , H , 1012 , 10.0 , X , 3200)` datEngine.cs:190
  - [dynamix] `engineInfo2(10 , H , 2419 , 12.5 , X , 1800)` STARSIEG/SCRIPTS/DATENGIN.CS:201
  - [installs] `engineInfo2(7 , H , 1058 , 11.0 , X , 3500)` datengine.cs:202
  - [community] `engineInfo2(127 , H , 1131 , 16.5 , S , 4000)` datHiddenEquipment.cs:26
  - [community] `engineInfo2(10 , C , 1000 , 1.0 , S , 10000)` sspw_mods/xj9/DatEngine.cs:426

## eval
- scripts: stock 5, dynamix 14, installs 11, community 79; calls: stock 10, dynamix 20, installs 31, community 445
- args: 1: stock 10, dynamix 20, installs 31, community 445
  - arg 1: `"IDVEH_NET_IDENTITY = $arg[0], %identi..` 16, `"return " @ %var @ ";"` 16, `$Opengl::UpscaleProfile[$pref::GWC::SI..` 16, `strcat($ScoreBoard::PlayerColumnFuncti..` 15, `$Gui::OnErrScreen` 10 ... 138 other values
  - [stock] `eval(Terrain:: @ %world @ "::createGridFile();")` newMission.cs:130
  - [stock] `eval("Terrain::" @ %world @ "::setTypes();")` editor.cs:643
  - [dynamix] `eval("Terrain::" @ %world @ "::setRules();")` editor.cs:643
  - [installs] `eval("return $" @ %array @ "[" @ %slot @"];")` Starsiege/Scripts/arrayFunctions.cs:45 (:e: Drake)
  - [community] `eval("function " @ %gui @ "::handleOpenGL(){}")` Nova_start.cs:309
  - [community] `eval("function " @ %gui @ "::NovaFunction(){}")` Nova_start.cs:248

## exec
- scripts: stock 86, dynamix 133, installs 28, community 1728; calls: stock 211, dynamix 487, installs 134, community 4946
- args: 1: stock 211, dynamix 487, installs 134, community 4946
  - arg 1: `"multiplayerStdLib.cs"` 1358, `"DMstdLib.cs"` 1048, `serverLocation` 165, `%script` 118, `"NASHERCstdLib.cs"` 116 ... 400 other values
  - [stock] `exec("keymaps\\Key_Mouse_DigiJoy.cs")` training/training_fns.cs:55
  - [stock] `exec(strcat( %mission, ".cs" ))` stdlib.cs:180
  - [dynamix] `exec("keymaps\\Clavier_Souris_JoyNum.cs")` training/training_fns.cs:55
  - [installs] `exec("commonEditor.strings.cs")` console.cs:59
  - [community] `exec("RocksStuff\\DMServer\\ExampleDMAdmin.cs")` DMServer/ExampleDMServer.cs:76
  - [community] `exec("AI_CybriTron_Earth_Arena_fireworks.cs")` nightfall_v1.1/Multiplayer/AI_CybriTron_Earth_Arena.cs:43 (Nightfall[oAo] = = = = = = =)

## export
- scripts: stock 1, dynamix 6, installs 2, community 88; calls: stock 2, dynamix 12, installs 4, community 179
- args: 1: community 1; 2: stock 1, dynamix 6, installs 2, community 108; 3: stock 1, dynamix 6, installs 2, community 70
  - arg 1: `"$MIplaceHolder"` 41, `"client::*"` 32, `"pref::*"` 26, `"$modloader::*"` 23, `"$IRC::*"` 13 ... 20 other values
  - arg 2: `"defaultPrefs.cs"` 50, `"playerPrefs.cs"` 32, `"multiplayer\\MercsIncPlayerList.cs"` 31, `"Nova_Config.cs"` 30, `"multiplayer\\MercsIncMissionList.cs"` 7 ... 27 other values
  - arg 3: `overwrite` 50, `true` 22, `False` 7
  - [stock] `export("$IRC::*", "defaultPrefs.cs", true)` stdlib.cs:33
  - [dynamix] `export("$pref::*","defaultPrefs.cs")` scripts/stdlib.cs:32
  - [community] `Export('TargetInfo::*',"TargetInfoGL_Settings.cs")` TargetInfoGL.cs:17
  - [community] `export("$modloader::*", "modloaderConfig.cs")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/console_old.cs:468

## fadeEvent
- scripts: stock 24, dynamix 43, installs 9, community 157; calls: stock 139, dynamix 221, installs 18, community 592
- args: 6: stock 139, dynamix 221, installs 18, community 592
  - arg 1: `0` 786, `%playerNum` 44, `%player` 43, `%player2` 34, `%player3` 30 ... 7 other values
  - arg 2: `in` 539, `out` 410, `"out"` 16, `"in"` 5
  - arg 3: `1.0` 212, `0.5` 186, `1.5` 113, `0.3` 60, `2` 50 ... 30 other values
  - arg 4: `0` 475, `1` 256, `1.0` 116, `3` 58, `0.5` 23 ... 14 other values
  - arg 5: `0` 531, `1` 212, `1.0` 75, `3` 58, `0.0` 22 ... 16 other values
  - arg 6: `0` 587, `1` 218, `3` 59, `1.0` 35, `0.0` 22 ... 15 other values
  - [stock] `fadeEvent(%playerNum, out, 1.0, 1.0, 1.0, 1.0)` multiplayerStdLib.cs:130
  - [stock] `fadeEvent(%playerNum, out, 2.5, 0.5,0.0,0.0)` multiplayer/CTF_Titanic_Assault.cs:284 (Chupie Doll & Youth in Asia)
  - [dynamix] `fadeEvent(%curPlayerNum, out, 6.0, %r, %g, %b)` multiplayer/CTFstdLib.cs:280
  - [installs] `fadeEvent(0, out, 1.5, 1.0, 1.0, 0)` WAR_Improved_Martian_Standoff.cs:687
  - [community] `fadeEvent(%v.p, in, (%v.ocmCharge / 2), 1, 0, 0)` GSE_libMultiplayer.cs:801
  - [community] `fadeEvent(%x.p, in, (%v.ocmCharge / 2), 1, 1, 1)` 4101IntMounts.cs:67

## ffEvent
- scripts: community 16; calls: community 33
- args: 4: community 33
  - arg 1: `0` 27, `1.0` 2, `10.0` 1, `72.0` 1, `73.0` 1 ... 1 other values
  - arg 2: `0` 27, `0.0` 3, `1.5` 3
  - arg 3: `0` 27, `999999.0` 3, `20.0` 1, `30.0` 1, `35.0` 1
  - arg 4: `0` 26, `0.0` 3, `5.0` 3, `5` 1
  - [community] `ffEvent(73.0, 1.5, 999999.0, 0.0)` Starsiege/Recordings/No Guns 4U.cs:2
  - [community] `ffEvent(93.0, 1.5, 999999.0, 0.0)` Starsiege/Recordings/Village Vandal.cs:2

## fileWrite
- scripts: stock 1, dynamix 6, installs 2, community 109; calls: stock 2, dynamix 12, installs 4, community 685
- args: 3: community 631; 4: community 7; 5: community 9; 6: community 2; 7: community 21; 11: community 2; 12: stock 1, dynamix 6, installs 2, community 6; 14: stock 1, dynamix 6, installs 2, community 6; 17: community 1
  - arg 1: `"multiplayer\\MercsIncPlayerList.cs"` 165, `"multiplayer\\MercsIncMissionList.cs"` 90, `"multiplayer\\MercsIncMissionListMarsA..` 64, `"multiplayer\\serverlog.txt"` 54, `"multiplayer\\MercsIncMissionListEarth..` 48 ... 40 other values
  - arg 2: `append` 677, `overwrite` 26
  - arg 3: `""` 64, `%outputString` 45, `"$MIPlayerMoney[" @ %i @ "] = " @ $MIP..` 27, `"$MIPlayerPassword[" @ %i @ "] = \"" @..` 27, `"$MIPlayer[" @ %i @ "] = \"" @ $MIPlay..` 27 ... 109 other values
  - arg 4: `%_2` 16, `": "` 15, `"<html>"` 8, `" "` 6, `$GSEL::LogBackColor` 5 ... 18 other values
  - arg 5: `%_3` 16, `%_1` 15, `"<body style='background-color:#000000..` 8, `getTime()` 6, `">"` 5 ... 12 other values
  - arg 6: `%_4` 17, `%_2` 16, `"<h1 style=\"color:white;\">Modloader ..` 8, `" - "` 4, `" "` 3 ... 7 other values
  - arg 7: `%_5` 16, `%_3` 15, `"<h2 style=\"color:white;\">Version: <..` 8, `"</td>"` 5, `%text` 3 ... 5 other values
  - arg 8: `%_6` 16, `%_4` 15, `" - "` 2
  - [stock] `fileWrite($missionLogFile, append, %_1, %_2, %_3, %_4, %_5, %_6, %_7, %_8, %_9, %_10)` missionStdLib.cs:803
  - [dynamix] `fileWrite($missionLogFile, append, getDate(1), ": ", %_1, %_2, %_3, %_4, %_5, %_6, %_7, %_8, %_9, %_10)` STARSIEG/SCRIPTS/MISSIONS.CS:182
  - [community] `fileWrite($RocksBanFilename, append, "$BanCount++;")` RocksServerAdmin.cs:1745
  - [community] `fileWrite("TerrainExporter.log", append, %input)` Starsiege Tools 4/Tools - Terrain Exporter/TerrainExporter.cs:337

## floor
- scripts: community 145; calls: community 752
- args: 1: community 752
  - arg 1: `%number` 523, `%n` 24, `%distance+0.5` 20, `%dist+0.5` 13, `$OVwave/%wN` 10 ... 66 other values
  - [community] `floor(getDistance( %victimVeh, %destroyerVeh ))` scripting/recon/notes/s031/TDM_City_Scale.cs:213
  - [community] `floor((getSimTime()-$client::pingStart)*1000)` Nova_NetLib.cs:1444

## flushChannel
- scripts: stock 1, installs 2, community 37; calls: stock 1, installs 2, community 39
- args: 1: stock 1, installs 2, community 39
  - arg 1: `83` 33, `%source` 7, `%i` 2
  - [stock] `flushChannel(%source)` missionStdLib.cs:1306
  - [community] `flushChannel(83)` C&D Deepest Darkness.cs:2260 (Gen. Raven [M.I.B.])
  - [community] `flushChannel(%i)` SQCGen.cs:613

## flushConsoleScheduler
- scripts: stock 1, dynamix 2, installs 2, community 273; calls: stock 1, dynamix 2, installs 2, community 453
- args: 0: stock 1, dynamix 2, installs 2, community 453
  - [stock] `flushConsoleScheduler()` stdlib.cs:173

## flushDustManager
- scripts: stock 2, dynamix 3, installs 4, community 8; calls: stock 2, dynamix 3, installs 4, community 8
- args: 0: stock 2, dynamix 3, installs 4, community 8
  - [stock] `flushDustManager()` stdlib.cs:160

## FlushPilots
- scripts: stock 2, dynamix 8, installs 4, community 7; calls: stock 2, dynamix 8, installs 4, community 7
- args: 0: stock 2, dynamix 8, installs 4, community 7
  - [stock] `flushPilots()` stdlib.cs:159

## flushTextureCache
- scripts: stock 5, dynamix 12, installs 9, community 36; calls: stock 14, dynamix 28, installs 30, community 137
- args: 0: stock 12, dynamix 19, installs 26, community 110; 1: stock 2, dynamix 9, installs 4, community 27
  - arg 1: `"simCanvas"` 22, `simcanvas` 20
  - [stock] `flushTextureCache("simCanvas")` stdlib.cs:287
  - [stock] `flushTextureCache()` scripts/3dHardwareCard.cs:12
  - [community] `flushTextureCache(simcanvas)` Nova_OpenGL.cs:578

## flybyCamera
- scripts: community 1; calls: community 1
- args: 7: community 1
  - arg 1: `$bike` 1
  - arg 2: `5` 1
  - arg 3: `-6` 1
  - arg 4: `40` 1
  - arg 5: `2` 1
  - arg 6: `11` 1
  - arg 7: `3` 1
  - [community] `flybyCamera($bike, 5, -6, 40, 2, 11, 3)` MartianNight.cs:1936

## FlyerAI
- scripts: stock 11, dynamix 40, installs 24, community 62; calls: stock 11, dynamix 40, installs 24, community 62; **also defined as a script function in the corpus**
- args: 1: stock 11, dynamix 40, installs 24, community 58; 4: community 4
  - arg 1: `""` 133, `"tankFire.ai"` 4
  - arg 2: `"targetPart.ai"` 4
  - arg 3: `"flyerManeuver.ai"` 4
  - arg 4: `"tankRetreat.ai"` 4
  - [stock] `flyerAI("")` datFlyer_cy_advo.cs:23
  - [community] `flyerAI("tankFire.ai", "targetPart.ai", "flyerManeuver.ai", "tankRetreat.ai")` datFlyer_ta_qalm.cs:13

## FlyerBase
- scripts: stock 11, dynamix 40, installs 24, community 62; calls: stock 11, dynamix 40, installs 24, community 62; **also defined as a script function in the corpus**
- args: 8: stock 11, dynamix 40, installs 24, community 62
  - arg 1: `IDVEH_KN_BANS` 16, `IDVEH_TR_BANS` 15, `IDVEH_CY_ADVO` 14, `IDVEH_KN_DROP` 12, `IDVEH_TR_CONV` 11 ... 17 other values
  - arg 2: `"BANS"` 34, `"DROP"` 32, `"ADVO"` 18, `"CONV"` 11, `"CARG"` 10 ... 5 other values
  - arg 3: `"kn_bans.dts"` 17, `"cy_advo.dts"` 15, `"tr_bans.dts"` 15, `"kn_drop.dts"` 12, `"tr_conv.dts"` 11 ... 14 other values
  - arg 4: `20.00` 127, `8` 4, `4` 3, `16` 1, `20` 1 ... 1 other values
  - arg 5: `65.00` 126, `40` 3, `42` 2, `88` 2, `41` 1 ... 3 other values
  - arg 6: `0.90` 129, `0.8` 2, `0.82` 2, `0.40` 1, `0.44` 1 ... 2 other values
  - arg 7: `2` 127, `8` 4, `4` 2, `6` 2, `9` 2
  - arg 8: `1485` 126, `5600` 3, `15488` 1, `1655` 1, `2860` 1 ... 5 other values
  - [stock] `flyerBase(IDVEH_CY_ADVO, "ADVO", "cy_advo.dts" , 20.00 , 65.00 , 0.90 , 2 , 1485)` datFlyer_cy_advo.cs:8
  - [stock] `flyerBase(IDVEH_KN_BANS, "BANS", "kn_bans.dts" , 20.00 , 65.00 , 0.90 , 2 , 1485)` datFlyer_kn_bans.cs:8
  - [dynamix] `flyerBase(IDVEH_TR_CONS, "CONS", "cy_cons.dts" , 20.00 , 65.00 , 0.90 , 2 , 1485)` datFlyer_cy_cons.cs:8
  - [installs] `flyerBase(IDVEH_TR_DRAC, "DRAC", "tr_drac.dts" , 20.00 , 65.00 , 0.90 , 2 , 1485)` datflyer_tr_drac.cs:8
  - [community] `flyerBase(IDVEH_TA_QALM, "QALM", "ta_qalm.dts", 20, 88, 2, 8, 5600)` datFlyer_ta_qalm.cs:7
  - [community] `flyerBase(IDgXv_ghsire, "BANS", "31_sire.dts", 4, 40, 0.90, 4, 6000)` 31_sire.cs:4

## FlyerColl
- scripts: stock 11, dynamix 40, installs 24, community 62; calls: stock 11, dynamix 40, installs 24, community 62; **also defined as a script function in the corpus**
- args: 4: stock 11, dynamix 40, installs 24, community 62
  - arg 1: `0.0` 127, `0` 10
  - arg 2: `0.0` 127, `0` 10
  - arg 3: `0.0` 127, `0` 10
  - arg 4: `3` 135, `5` 1, `8` 1
  - [stock] `flyerColl(0.0, 0.0, 0.0, 3)` datFlyer_cy_advo.cs:20
  - [community] `flyerColl(0.0, 0.0, 0.0, 5)` datFlyer_tr_conv.cs:21
  - [community] `flyerColl(0, 0, 0, 3)` datFlyer_ta_qalm.cs:11

## FlyerCpit
- scripts: stock 11, dynamix 40, installs 24, community 62; calls: stock 11, dynamix 40, installs 24, community 62; **also defined as a script function in the corpus**
- args: 3: stock 11, dynamix 40, installs 24, community 62
  - arg 1: `0.0` 130, `0` 7
  - arg 2: `0.0` 130, `-2` 4, `0` 3
  - arg 3: `0` 133, `-0.6` 4
  - [stock] `flyerCpit(0.0, 0.0, 0)` datFlyer_cy_advo.cs:17
  - [community] `flyerCpit(0, -2, -0.6)` 30_advo.cs:19
  - [community] `flyerCpit(0, 0, 0)` 31_sire.cs:7

## FlyerExhaust
- scripts: stock 8, dynamix 31, installs 17, community 48; calls: stock 8, dynamix 31, installs 17, community 48; **also defined as a script function in the corpus**
- args: 2: community 1; 3: stock 8, dynamix 31, installs 17, community 47
  - arg 1: `"fx_bans_exh.dts"` 31, `"fx_carg_exh_t.dts"` 21, `"fx_conv_exhT.dts"` 12, `"fx_drop_exht.dts"` 12, `"fx_escape_exh_t.dts"` 10 ... 7 other values
  - arg 2: `"fx_bans_exhT.dts"` 29, `"fx_carg_exh.dts"` 21, `"fx_conv_exh.dts"` 12, `"fx_drop_exh.dts"` 12, `"fx_escape_exh.dts"` 10 ... 9 other values
  - arg 3: `2` 73, `4` 29, `3` 1
  - [stock] `flyerExhaust("fx_bans_exh.dts" , "fx_bans_exhT.dts" , 2)` datFlyer_kn_bans.cs:23
  - [stock] `flyerExhaust("fx_conv_exhT.dts" , "fx_conv_exh.dts" , 2)` datFlyer_tr_conv.cs:23
  - [dynamix] `flyerExhaust("fx_bans_exh.dts" , "fx_bans_exh.dts" , 2)` STARSIEG/SCRIPTS/DATFLYE9.CS:23
  - [installs] `flyerExhaust("fx_drop_exht.dts" , "fx_drop_exh.dts" , 2)` datflyer_kn_drop.cs:23
  - [community] `flyerExhaust("fx_conv_exhT.dts", "fx_conv_exh.dts", 3)` datFlyer_ta_shan.cs:11
  - [community] `flyerExhaust("fx_carg_exh_t.dts" , "fx_carg_exh.dts" , 4)` datFlyer_tr_carg.cs:23

## FlyerExhaustOffset
- scripts: stock 1, dynamix 3, installs 2, community 9; calls: stock 2, dynamix 6, installs 4, community 19; **also defined as a script function in the corpus**
- args: 4: stock 2, dynamix 6, installs 4, community 19
  - arg 1: `0` 15, `1` 15, `2` 1
  - arg 2: `-9.2` 12, `9.2` 12, `0` 7
  - arg 3: `0` 31
  - arg 4: `0` 25, `1` 6
  - [stock] `flyerExhaustOffset(0, -9.2 , 0 , 0)` datFlyer_tr_conv.cs:24
  - [dynamix] `flyerExhaustOffset(1, 9.2 , 0 , 0)` scripts/datFlyer_tr_conv.cs:25
  - [community] `flyerExhaustOffset(0, 0, 0, 1)` 30_advo.cs:22
  - [community] `flyerExhaustOffset(1, 0, 0, 1)` 01_amax.cs:21

## FlyerNav
- scripts: stock 11, dynamix 40, installs 24, community 61; calls: stock 11, dynamix 40, installs 24, community 61; **also defined as a script function in the corpus**
- args: 5: stock 11, dynamix 40, installs 24, community 61
  - arg 1: `0.4` 47, `0.25` 45, `0.15` 19, `0.3` 10, `0.30` 9 ... 3 other values
  - arg 2: `0.4` 50, `0.35` 43, `0.25` 12, `0.30` 11, `0.3` 10 ... 2 other values
  - arg 3: `150` 34, `0` 28, `800` 28, `200` 25, `300` 11 ... 1 other values
  - arg 4: `400` 57, `1600` 28, `500` 23, `800` 15, `700` 11 ... 1 other values
  - arg 5: `800` 70, `2400` 28, `1600` 15, `1500` 11, `700` 10 ... 1 other values
  - [stock] `flyerNav(0.15 , 0.15, 800, 1600, 2400)` datFlyer_tr_escape.cs:29
  - [stock] `flyerNav(0.25, 0.35, 800, 1600, 2400)` datFlyer_tr_conv.cs:32
  - [dynamix] `flyerNav(0.15 , 0.25, 800, 1600, 2400)` STARSIEG/SCRIPTS/DATFLYE0.CS:29
  - [installs] `flyerNav(0.25, 0.35, 400, 800, 1600)` datflyer_tr_drop.cs:30
  - [community] `flyerNav(0.25, 0.30, 300, 700, 1500)` datFlyer_kn_drop.cs:30
  - [community] `flyerNav(0.30, 0.35, 200, 400, 800)` datFlyer_tr_drac.cs:27

## FlyerPos
- scripts: stock 11, dynamix 40, installs 24, community 62; calls: stock 11, dynamix 40, installs 24, community 62; **also defined as a script function in the corpus**
- args: 6: stock 11, dynamix 40, installs 24, community 61; 7: community 1
  - arg 1: `275.0` 94, `100.0` 33, `70` 3, `120` 2, `40` 1 ... 4 other values
  - arg 2: `0.5` 76, `0.3` 52, `0.4` 3, `0.6` 2, `0.8` 2 ... 2 other values
  - arg 3: `40.00` 125, `80` 4, `40` 2, `-100.00` 1, `100` 1 ... 4 other values
  - arg 4: `-100.00` 126, `-80` 4, `-100` 3, `-87` 2, `-88` 1 ... 1 other values
  - arg 5: `70.00` 93, `55.00` 30, `141` 2, `55` 2, `85.00` 2 ... 8 other values
  - arg 6: `0.4` 60, `0.25` 40, `0.15` 18, `0.3` 17, `0.5` 1 ... 1 other values
  - arg 7: `10.0` 1
  - [stock] `flyerPos(275.0 , 0.5, 40.00 , -100.00 , 70.00 , 0.3)` datFlyer_tr_drac.cs:11
  - [stock] `flyerPos(275.0 , 0.3 , 40.00 , -100.00 , 70.00 , 0.4)` datFlyer_cy_advo.cs:11
  - [dynamix] `flyerPos(275.0 , 0.5, 40.00 , -100.00 , 70.00 , 0.15)` datFlyer_tr_carg.cs:11
  - [installs] `flyerPos(275.0 , 0.5, 40.00 , -100.00 , 70.00 , 0.25)` datflyer_tr_drop.cs:11
  - [community] `flyerPos(100.0 , 0.5 , 60.00 , -100.00 , 75.00 , 0.5)` sspw_mods/xj9/datFlyer_kn_bans.cs:11
  - [community] `flyerPos(100.0 , 0.3 , 40.00 , -100.00 , 55.00 , 0.4)` sspw_mods/Shadow_Army_Mod/datflyer_kn_bans.cs:12

## FlyerRot
- scripts: stock 11, dynamix 40, installs 24, community 62; calls: stock 11, dynamix 40, installs 24, community 62; **also defined as a script function in the corpus**
- args: 3: stock 11, dynamix 40, installs 24, community 62
  - arg 1: `25.00` 36, `10.00` 21, `20.00` 20, `30.00` 18, `15.00` 17 ... 12 other values
  - arg 2: `35.00` 36, `10.00` 21, `20.00` 20, `30.00` 18, `15.00` 17 ... 12 other values
  - arg 3: `30.00` 38, `10.00` 28, `5.00` 21, `15.00` 18, `20.00` 9 ... 11 other values
  - [stock] `flyerRot(25.00 , 35.00 , 30.00)` datFlyer_cy_advo.cs:14
  - [stock] `flyerRot(15.00 , 15.00 , 10.00)` datFlyer_tr_drac.cs:14
  - [dynamix] `flyerRot(15.00 , 15.00 , 20.00)` datFlyer_cy_cons.cs:14
  - [installs] `flyerRot(75.00 , 105.00 , 90.00)` datflyer_kn_bans.cs:15
  - [community] `flyerRot(55.00 , 75.00 , 70.00)` sspw_mods/xj9/datFlyer_kn_bans.cs:14
  - [community] `flyerRot(20.00 , 20.00 , 10.00)` sspw_mods/xj9/datFlyer_tr_conv.cs:14

## FlyerSound
- scripts: stock 11, installs 24, community 61; calls: stock 11, installs 24, community 61; **also defined as a script function in the corpus**
- args: 4: stock 11, installs 24, community 61
  - arg 1: `IDSFX_FLYER_ON` 96
  - arg 2: `IDSFX_FLYER_OFF` 96
  - arg 3: `IDSFX_FLYER_ENGINE` 90, `IDSFX_TARAZEDI_ENGINE1` 6
  - arg 4: `IDSFX_FLYER_DAMAGED` 90, `IDSFX_TARAZEDI_DAMAGED1` 6
  - [stock] `flyerSound(IDSFX_FLYER_ON, IDSFX_FLYER_OFF, IDSFX_FLYER_ENGINE, IDSFX_FLYER_DAMAGED)` datFlyer_cy_advo.cs:29
  - [community] `flyerSound(IDSFX_FLYER_ON, IDSFX_FLYER_OFF, IDSFX_TARAZEDI_ENGINE1, IDSFX_TARAZEDI_DAMAGED1)` datFlyer_ta_qalm.cs:15

## focus
- scripts: stock 2, dynamix 10, installs 4, community 8; calls: stock 4, dynamix 21, installs 8, community 13
- args: 1: stock 4, dynamix 21, installs 8, community 13
  - arg 1: `"TedObject"` 15, `MissionEditor` 14, `TedObject` 9, `"easyCamera"` 7, `easyCamera` 1
  - [stock] `focus(MissionEditor)` editor.cs:306
  - [stock] `focus("TedObject")` stdlib.cs:137
  - [dynamix] `focus("easyCamera")` scripts/stdlib.cs:252
  - [installs] `focus(TedObject)` editor.cs:439
  - [community] `focus(easyCamera)` stdlib.cs:169

## focusCamera
- scripts: stock 15, dynamix 23, community 47; calls: stock 73, dynamix 107, community 129
- args: 1: community 105; 2: stock 73, dynamix 107, community 24
  - arg 1: `splineCamera` 204, `player` 77, `8` 8, `%id` 6, `655` 6 ... 3 other values
  - arg 2: `path1` 47, `path2` 32, `path4` 32, `path3` 30, `path5` 23 ... 12 other values
  - [stock] `focusCamera(splineCamera, path2b)` campaign/Human/cin_HB.cs:82
  - [stock] `focusCamera(splineCamera, path1)` campaign/Human/cin_HD.cs:20
  - [dynamix] `focusCamera(splineCamera, path4c)` campaign/Human/cin_HB.cs:149
  - [community] `focusCamera(splineCamera, cameraPathRep1)` MartianNight.cs:220
  - [community] `focuscamera(splinecamera, endcamerapath)` SP_Dragonfly.cs:861 (/ {HM} Sabre -^)

## focusClient
- scripts: stock 8, dynamix 33, installs 11, community 102; calls: stock 18, dynamix 95, installs 32, community 345
- args: 0: stock 18, dynamix 95, installs 32, community 345
  - [stock] `focusClient()` stdlib.cs:285

## focusServer
- scripts: stock 8, dynamix 35, installs 11, community 105; calls: stock 18, dynamix 81, installs 31, community 294
- args: 0: stock 18, dynamix 81, installs 31, community 294
  - [stock] `focusServer()` stdlib.cs:210

## forceCommandPopup
- scripts: stock 5, dynamix 15, installs 2, community 6; calls: stock 8, dynamix 24, installs 2, community 9
- args: 0: stock 8, dynamix 24, installs 2, community 9
  - [stock] `forceCommandPopup()` campaign/Human/HC2.cs:526

## forceFrameRender
- scripts: stock 1, dynamix 9, installs 1, community 20; calls: stock 1, dynamix 9, installs 1, community 20
- args: 0: stock 1, dynamix 9, installs 1, community 13; 1: community 7
  - arg 1: `true` 7
  - [stock] `forceFrameRender()` console.cs:161
  - [community] `forceframerender(true)` Nova_OpenGL.cs:12

## forceScope
- scripts: stock 6, dynamix 11, community 3; calls: stock 48, dynamix 55, community 20
- args: 2: stock 48, dynamix 55, community 20
  - arg 1: `getObjectId( "MissionGroup/pickupTeam/..` 20, `"MissionGroup\\vehicles\\rebels\\artil..` 12, `getObjectId( $dropship )` 6, `"MissionGroup/impPatrol1/imp1"` 5, `"MissionGroup/impPatrol1/imp2"` 5 ... 38 other values
  - arg 2: `9999` 121, `99999` 2
  - [stock] `forceScope("MissionGroup/podStuff/rocks/rock1", 9999)` campaign/Cybrid (Advanced)/ca0.cs:112
  - [stock] `forceScope("MissionGroup/impPatrol1/imp1", 9999)` campaign/Human/HA2.cs:236
  - [dynamix] `forceScope("MissionGroup/impPatrol1/imp2", 9999)` campaign/Menschen/HA2.cs:237
  - [community] `forceScope("MissionGroup/podStuff/rocks/rock2", 9999)` ca0.cs:114
  - [community] `forceScope(getObjectId( $dropship ), 9999)` HA3.cs:245

## forceToDebrief
- scripts: stock 35, dynamix 75, community 31; calls: stock 146, dynamix 309, community 93
- args: 0: stock 105, dynamix 190, community 70; 1: stock 41, dynamix 119, community 23
  - arg 1: `*IDSTR_MISSION_FAILED` 89, `*IDSTR_MISSION_SUCCESSFUL` 61, `%msg` 7, `"You Win"` 5, `"Mission Successful!"` 2 ... 18 other values
  - [stock] `forceToDebrief(*IDSTR_MISSION_SUCCESSFUL)` campaign/Human/HA4.cs:794
  - [stock] `forceToDebrief(*IDSTR_MISSION_FAILED)` campaign/Human/HA2.cs:571
  - [dynamix] `forceToDebrief("You have failed to defend Sa Thauri!")` STARSIEG/CAMPAIGN/HUMAN/HC3_CAGE.CS:253
  - [community] `forceToDebrief()` campaign/post-prometheus/PPcampaignStdLib.cs:537

## ForceToShellRes
- scripts: stock 1, dynamix 9, installs 1, community 17; calls: stock 1, dynamix 9, installs 1, community 19; **also defined as a script function in the corpus**
- args: 0: stock 1, dynamix 9, installs 1, community 19
  - [stock] `ForceToShellRes()` console.cs:155

## fov
- scripts: community 15; calls: community 31
- args: 1: community 31
  - arg 1: `_($client::fov,68)` 15, `$client::fov` 8, `68` 8
  - [community] `fov(_($client::fov,68))` Nova_OpenGL.cs:658
  - [community] `fov($client::fov)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:764

## GameSetVehicle
- scripts: community 6; calls: community 24
- args: 2: community 24
  - arg 1: `0` 24
  - arg 2: `""` 12, `"Outrider Emancipator [ID-52].fvh"` 6, `"Seeker [ID-20].fvh"` 6
  - [community] `GameSetVehicle(0, "Outrider Emancipator [ID-52].fvh")` Nova_LibExt.cs:1125
  - [community] `GameSetVehicle(0, "Seeker [ID-20].fvh")` Nova_LibExt.cs:1232

## getCDRomDrive
- scripts: stock 1, dynamix 3, installs 1, community 14; calls: stock 1, dynamix 3, installs 1, community 16
- args: 0: stock 1, dynamix 3, installs 1, community 16
  - [stock] `getCDRomDrive()` console.cs:77

## getComponentCount
- scripts: stock 1, dynamix 5, installs 2, community 49; calls: stock 1, dynamix 5, installs 2, community 55
- args: 1: stock 1, dynamix 5, installs 2, community 55
  - arg 1: `%this` 30, `%vehicle` 10, `%id` 9, `$SEAI4::id[%slot]` 2, `$SEAI::id[%slot]` 2 ... 7 other values
  - [stock] `getComponentCount(%this)` missionStdLib.cs:973
  - [community] `getComponentCount($SEAIHuman::id[%slot])` generated/Campaign/Human/seai_human_shields.cs:54
  - [community] `getComponentCount($SEAI4::id[%slot])` generated/Campaign/Human/seai_ha4_shields.cs:54

## getComponentId
- scripts: stock 1, dynamix 5, installs 2, community 53; calls: stock 1, dynamix 5, installs 2, community 61
- args: 2: stock 1, dynamix 5, installs 2, community 61
  - arg 1: `%this` 30, `%vehicle` 13, `%id` 9, `$SEAI4::id[%slot]` 2, `$SEAI::id[%slot]` 2 ... 9 other values
  - arg 2: `%index` 34, `%i` 17, `%count` 6, `%iter++` 5, `%I` 3 ... 3 other values
  - [stock] `getComponentId(%this, %index)` missionStdLib.cs:977
  - [community] `getComponentId($SEAIHuman::id[%slot], %i)` generated/Campaign/Human/seai_human_shields.cs:57
  - [community] `getComponentId($SEAI4::id[%slot], %i)` generated/Campaign/Human/seai_ha4_shields.cs:57

## getConnectedClient
- scripts: stock 2, dynamix 2, community 4; calls: stock 2, dynamix 2, community 4
- args: 0: stock 2, dynamix 2, community 4
  - [stock] `getConnectedClient()` multiplayerStdLib.cs:201

## getConnection
- scripts: stock 1, dynamix 6, installs 2, community 91; calls: stock 5, dynamix 30, installs 10, community 165
- args: 1: stock 5, dynamix 30, installs 10, community 165
  - arg 1: `%player` 67, `%this` 36, `%i` 27, `%destroyedNum` 15, `%destroyerNum` 15 ... 13 other values
  - [stock] `getConnection(%destroyedNum)` missionStdLib.cs:1015
  - [dynamix] `getConnection(%destroyerNum)` STARSIEG/SCRIPTS/MISSIONS.CS:350
  - [installs] `getConnection(%playerNum)` missionstdlib.cs:885
  - [community] `getConnection(%player.rc_tp)` maps/DF_RemoteLib.cs:723
  - [community] `getConnection(%target.num)` BoPMaps/multiplayer/BoPstdlib.cs:606 (~BoP~Crow)

## getCurrentTargetID
- scripts: stock 2, dynamix 6, community 21; calls: stock 7, dynamix 16, community 56
- args: 1: stock 7, dynamix 16, community 56
  - arg 1: `%vehicle` 36, `$playerId` 23, `%v` 5, `$SEAIHA3::player` 3, `$SEAIHA4::player` 3 ... 4 other values
  - [stock] `getCurrentTargetID($playerId)` training/training4.cs:597
  - [community] `getCurrentTargetID($SEAIProbe::player)` mod/seai_probe.cs:114
  - [community] `getCurrentTargetID($SEAIHA3::player)` mod/seai_tactics.cs:145

## getCurrentTime
- scripts: stock 3, dynamix 5, community 174; calls: stock 5, dynamix 6, community 1300
- args: 0: stock 5, dynamix 6, community 1300
  - [stock] `getCurrentTime()` CTFstdLib.cs:557

## getDate
- scripts: stock 1, dynamix 6, installs 2, community 91; calls: stock 1, dynamix 6, installs 2, community 238
- args: 0: community 143; 1: stock 1, dynamix 6, installs 2, community 95
  - arg 1: `1` 104
  - [stock] `getDate(1)` missionStdLib.cs:815
  - [community] `getDate()` MercsIncMarsA.cs:268 (Orogogus)

## getDeaths
- scripts: stock 2, dynamix 10, community 132; calls: stock 2, dynamix 10, community 138; **also defined as a script function in the corpus**
- also named as a player scoreboard column (`$ScoreBoard::PlayerColumnFunctionN = "getDeaths";`) in 188 scripts, stock `CTFstdLib.cs`'s `initScoreBoard()` and `DMstdLib.cs`'s `initScoreBoard()` among them: the board, for every player row, calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getDeaths";`) in 4 scripts: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: stock 2, dynamix 10, community 138
  - arg 1: `%a` 93, `%player` 53, `%playernum` 2, `playermanager::vehicleidtoplayernum(%d)` 2
  - [stock] `getDeaths(%a)` CTFstdLib.cs:779
  - [dynamix] `getDeaths(%player)` multiplayer/KOTHstdLib.cs:280
  - [community] `getDeaths(playermanager::vehicleidtoplayernum(%d))` GhostStdLib.cs:43
  - [community] `getDeaths(%playernum)` archive/web.archive.org/csl.sri.com/users/hogsett/scan.cs:29 (~BoP~Crow)

## getDistance
- scripts: stock 32, dynamix 84, installs 2, community 307; calls: stock 148, dynamix 423, installs 6, community 1202; **also defined as a script function in the corpus**
- args: 2: stock 148, dynamix 423, installs 6, community 1202
  - arg 1: `%obj1` 377, `%scanner` 159, `$playerNum.id` 118, `$playerId` 114, `%thing` 111 ... 155 other values
  - arg 2: `%obj2` 287, `%playerVeh` 112, `%scanned` 100, `$playerId` 76, `getObjectId("MissionGroup/navMarkers/n..` 63 ... 227 other values
  - [stock] `getDistance("MissionGroup/NTDF/SgtCassell", $playerId)` campaign/Human/hd2.cs:253
  - [stock] `getDistance($convoyLeader,"MissionGroup/dShip/dShip2")` campaign/Human/HB4.CS:324
  - [dynamix] `getDistance("MissionGroup/CybridTransport", $playerId)` campaign/Menschen/hd2.cs:273
  - [installs] `getDistance(%playerId, %navToCycle)` missionstdlib.cs:1167
  - [community] `getDistance("MissionGroup/CenterPoint", %itVehicle)` SWARM_Mai_Lay_Dan.cs:554
  - [community] `getDistance($Sim::veh, "MissionGroup\\Sim\\Points\\q2")` Campaign/Haunts/gl5.cs:80

## getFancyDeathMessage
- scripts: stock 3, dynamix 6, installs 9, community 421; calls: stock 3, dynamix 6, installs 9, community 443
- args: 2: stock 3, dynamix 6, installs 9, community 443
  - arg 1: `getHUDName(%destroyed)` 218, `getHUDName(%this)` 190, `getHUDName(%victim)` 13, `getHUDName(%victimVeh)` 7, `getHUDName(%building)` 6 ... 11 other values
  - arg 2: `getHUDName(%destroyer)` 300, `getHUDName(%who)` 125, `getHUDName(%destroyerVeh)` 7, `getHUDName(%vehicle)` 6, `getVehicleHUDName(%destroyer)` 6 ... 9 other values
  - [stock] `getFancyDeathMessage(getHUDName(%this), getHUDName(%destroyer))` multiplayer/WAR_Martian_Standoff.cs:300
  - [stock] `getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer))` CTFstdLib.cs:213
  - [dynamix] `getFancyDeathMessage(getVehicleHUDName(%destroyed), getVehicleHUDName(%destroyer))` STARSIEG/SCRIPTS/MISSIONS.CS:359
  - [community] `getFancyDeathMessage(getHUDName(%loser), getHUDName(%winner))` KOTH_02/multiplayer/KOTHstdLib.cs:220 (RedPhoenix)
  - [community] `getFancyDeathMessage(getHUDName(%victim), getHUDName(%destroyer))` CandHstdLib.cs:90

## getGroup
- scripts: stock 15, dynamix 24, installs 3, community 50; calls: stock 65, dynamix 122, installs 3, community 169
- args: 1: stock 65, dynamix 122, installs 3, community 169
  - arg 1: `%this` 168, `%NovaMainFrame` 42, `%destroyer` 23, `%who` 19, `%destroyed` 18 ... 23 other values
  - [stock] `getGroup(getGroup(%this))` campaign/Cybrid (Advanced)/CC2.cs:511
  - [stock] `getGroup(%destroyer)` campaign/Human/HA4.cs:641
  - [dynamix] `getGroup(%destroyed)` campaign/Cybride/cd1.cs:535
  - [installs] `GetGroup($ME::InspectObject)` editor.cs:158
  - [community] `getGroup(getNextObject(%window,%iter))` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:2031
  - [community] `getGroup("NamedGuiSet\\NovaUImodular")` Nova_Lib.cs:2662

## getGroupDistance
- scripts: stock 1, installs 2, community 6; calls: stock 1, installs 2, community 6
- args: 2: stock 1, installs 2, community 6
  - arg 1: `%obj1` 9
  - arg 2: `%obj2` 9
  - [stock] `getGroupDistance(%obj1, %obj2)` missionStdLib.cs:1135

## getHUDName
- scripts: stock 3, installs 9, community 676; calls: stock 28, installs 238, community 3181
- args: 1: stock 28, installs 238, community 3181
  - arg 1: `%who` 1047, `%destroyer` 636, `%destroyed` 447, `%this` 353, `%vehicleId` 296 ... 70 other values
  - [stock] `getHUDName(%destroyed)` CTFstdLib.cs:213
  - [stock] `getHUDName(%destroyer)` multiplayer/WAR_Martian_Standoff.cs:300
  - [installs] `getHudName(%targetedPlayer)` mkswar.cs:783
  - [community] `getHUDName(%player.selectVehicle)` RocksServerAdmin.cs:2183
  - [community] `getHUDName($self.selectVehicle)` RocksSock.cs:343

## getKills
- scripts: stock 1, dynamix 9, community 203; calls: stock 1, dynamix 9, community 209; **also defined as a script function in the corpus**
- also named as a player scoreboard column (`$ScoreBoard::PlayerColumnFunctionN = "getKills";`) in 242 scripts, stock `DMstdLib.cs`'s `initScoreBoard()` among them: the board, for every player row, calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getKills";`) in 4 scripts: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: stock 1, dynamix 9, community 209
  - arg 1: `%player` 90, `%a` 67, `%playerId` 60, `%playernum` 2
  - [stock] `getKills(%a)` DMstdLib.cs:134
  - [dynamix] `getKills(%player)` multiplayer/KOTHstdLib.cs:280
  - [community] `getKills(%playernum)` archive/web.archive.org/csl.sri.com/users/hogsett/scan.cs:28 (~BoP~Crow)
  - [community] `getKills(%playerId)` RACE_WC_Talladega.cs:635

## GetLeader
- scripts: stock 4, dynamix 8; calls: stock 7, dynamix 14
- args: 1: stock 7, dynamix 14
  - arg 1: `$a` 4, `%group` 4, `$hs1` 3, `$hs2` 3, `$hs3` 3 ... 2 other values
  - [stock] `getLeader("MissionGroup/Metagens/Alpha")` campaign/Cybrid (Advanced)/CE2.cs:262
  - [stock] `getLeader(%group)` campaign/Human/HB3.cs:373
  - [dynamix] `getLeader($hs1)` campaign/Cybride/cd1.cs:288

## getName
- scripts: stock 3, dynamix 34, installs 2, community 332; calls: stock 14, dynamix 154, installs 10, community 2499
- args: 1: stock 14, dynamix 154, installs 10, community 2499
  - arg 1: `%player` 1895, `%this` 79, `%vehicle` 69, `%playerNum` 60, `%scanner` 58 ... 57 other values
  - [stock] `getName(%playerDestroyerNum)` multiplayer/Starsiege_Football.cs:212 (Brother Youth in Asia of the clan NHMK)
  - [stock] `getName(%destroyedNum)` missionStdLib.cs:1018
  - [dynamix] `getName(%destroyerNum)` multiplayer/SWARM_Mai_Lay_Dan.cs:279
  - [installs] `getName(%playerNum)` missionstdlib.cs:885
  - [community] `getName(grabData("duel::inDuel", %p.selected))` duelStdLib.cs:883 (:e: Drake)
  - [community] `getName(playerManager::getPlayerNum(0))` SSVote.cs:487

## getNavMarkerStatus
- scripts: stock 1, dynamix 1; calls: stock 2, dynamix 2
- args: 1: stock 2, dynamix 2
  - arg 1: `%arg` 2, `%nav_point` 2
  - [stock] `getNavMarkerStatus(%nav_point)` training/training_fns.cs:66
  - [dynamix] `getNavMarkerStatus(%arg)` training/training_fns.cs:165

## getNextObject
- scripts: stock 11, dynamix 19, installs 4, community 145; calls: stock 56, dynamix 123, installs 32, community 650
- args: 1: community 2; 2: stock 56, dynamix 123, installs 32, community 648
  - arg 1: `%group` 77, `squad` 70, `%player.group` 56, `%MOI` 48, `$playerSquad` 40 ... 76 other values
  - arg 2: `0` 347, `%obj` 84, `%iter` 50, `%liveHerc` 38, `%ob` 32 ... 54 other values
  - [stock] `GetNextObject($playerSquad, $playerSquad.num[%num - 1])` campaign/Human/HC2.cs:215
  - [stock] `getNextObject(getObjectId("PLAYERSQUAD"),%curMem)` campaign/Cybrid (Advanced)/ce4.cs:257
  - [dynamix] `GetNextObject($escapeRoute, $escapePoint)` campaign/Human/HB3.cs:797
  - [installs] `getNextObject(getObjectId("PLAYERSQUAD"),%cm)` missionstdlib.cs:1199
  - [community] `getNextObject(getObjectId("MissionGroup/Starters"), 0)` multiplayer/Starsiege_Hockey.cs:187 (Orogogus, Kore)
  - [community] `getNextObject("MainMenuGui",getNextObject("MainMenuGui",0))` console.cs:12

## getObjectId
- scripts: stock 52, dynamix 107, installs 10, community 830; calls: stock 791, dynamix 1468, installs 86, community 10570
- args: 1: stock 791, dynamix 1468, installs 86, community 10570
  - arg 1: `$navAlpha` 422, `$navBravo` 298, `"MissionGroup\\BlueBase\\Splash1"` 270, `"MissionGroup\\BlueBase\\Splash2"` 270, `"MissionGroup\\BlueBase\\Splash3"` 270 ... 3262 other values
  - [stock] `getObjectId("MissionGroup/Targets/Nav Bravo/Turret1")` training/training4.cs:601
  - [stock] `getObjectId("MissionGroup/Targets/Nav Charlie/Herc1")` training/training3.cs:364
  - [dynamix] `getObjectId("MissionGroup/vehicles/cybrid/art1Group")` campaign/Cybride/cd1.cs:133
  - [installs] `getObjectId("MissionGroup\\World\\terrainPal")` missionstdlib.cs:1441
  - [community] `getObjectID("MissionGroup/ShipInterior/Ships/Tship1")` maps/starsiege/multiplayer/c_Arctic_Survey.cs:761 (Slade)
  - [community] `getObjectId("MissionGroup\\AIPaths\\Nexus1\\marker4")` MTC MP1/MTC_Into_Thick_Air.cs:631

## getObjectName
- scripts: stock 13, dynamix 23, installs 2, community 111; calls: stock 27, dynamix 46, installs 2, community 467
- args: 1: stock 27, dynamix 46, installs 2, community 467
  - arg 1: `%trigger` 95, `%i` 76, `%object` 50, `%destroyed` 35, `%player.car` 33 ... 34 other values
  - [stock] `getObjectName($patrolA.start)` campaign/Human/ha6.cs:355
  - [stock] `getObjectName(getGroup(%id1))` campaign/Cybrid (Advanced)/cb3.cs:292
  - [dynamix] `getObjectName($patrolB.start)` campaign/Human/ha6.cs:388
  - [installs] `GetObjectName($ME::InspectObject)` editor.cs:160
  - [community] `getObjectName(getGroup(%destroyee))` campaign/post-prometheus/ab5.cs:1082
  - [community] `GetObjectName($Target[%cl])` SpoonHerc.cs:254

## getPathOf
- scripts: community 3; calls: community 6
- args: 1: community 6
  - arg 1: `"Ghost1.tmp"` 1, `"Ghost2.tmp"` 1, `"Ghost3.tmp"` 1, `"Monument.tmp"` 1, `"TargetDrone.tmp"` 1 ... 1 other values
  - [community] `getPathOf("TargetDrone.tmp")` ItemStdLib.cs:27
  - [community] `getPathOf("Monument.tmp")` GhostStdLib.cs:17

## getPing
- scripts: community 1; calls: community 1; **also defined as a script function in the corpus**
- also named as a player scoreboard column (`$ScoreBoard::PlayerColumnFunctionN = "getPing";`) in 30 scripts: the board, for every player row, calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: community 1
  - arg 1: `%person` 1
  - [community] `getPing(%person)` TDM_Forces.cs:37 (Stormtrooper, who did you think?)

## getPlanet
- scripts: stock 1, dynamix 3, installs 2, community 5; calls: stock 2, dynamix 6, installs 4, community 9
- args: 0: stock 2, dynamix 6, installs 4, community 9
  - [stock] `getPlanet()` missionStdLib.cs:980

## getPosition
- scripts: stock 18, dynamix 29, installs 4, community 510; calls: stock 102, dynamix 176, installs 15, community 7302
- args: 1: stock 1, dynamix 3, community 274; 2: stock 101, dynamix 173, installs 15, community 7026; 4: community 2
  - arg 1: `%attacked` 732, `%vehicleId` 623, `%nav` 575, `%object` 508, `%target` 429 ... 367 other values
  - arg 2: `y` 2832, `x` 2831, `z` 1403, `rot` 114, `r` 36 ... 7 other values
  - arg 3: `%y` 2
  - arg 4: `%z` 2
  - [stock] `getPosition(getObjectId("MissionGroup/impBase/cargoMarker"), x)` campaign/Human/HA2.cs:582
  - [stock] `getPosition($imperial.hs4.drop,x)` campaign/Cybrid (Advanced)/ca3.cs:403
  - [dynamix] `getPosition(getObjectId("MissionGroup/impBase/cargoMarker"), y)` campaign/Menschen/HA2.cs:582
  - [installs] `getPosition(%source, "x")` missionstdlib.cs:1342
  - [community] `getPosition(getObjectId("MissionGroup\\Harabec"),x)` MTC MP1/MTC_New_Turkhazakstan.cs:549
  - [community] `getPosition("MissionGroup/Paths/striker/marker1",x)` campaign/post-prometheus/ab3.cs:343

## getShieldDirStr
- scripts: stock 1, dynamix 3, community 3; calls: stock 1, dynamix 3, community 3
- args: 1: stock 1, dynamix 3, community 3
  - arg 1: `$playerId` 4, `%id` 3
  - [stock] `getShieldDirStr($playerId)` training/training4.cs:170
  - [community] `getShieldDirStr(%id)` generated/Campaign/Human/seai_ha4_shields.cs:235

## getSimTime
- scripts: community 17; calls: community 85
- args: 0: community 85
  - [community] `getSimTime()` RocksServerAdmin.cs:675

## getSquad
- scripts: community 22; calls: community 94
- also named as a player scoreboard column (`$ScoreBoard::PlayerColumnFunctionN = "getSquad";`) in 225 scripts, stock `DMstdLib.cs`'s `initScoreBoard()` among them: the board, for every player row, calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getSquad";`) in 4 scripts: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: community 94
  - arg 1: `%player` 40, `%vehicleId` 22, `%r` 14, `%target` 13, `%targeted` 2 ... 3 other values
  - [community] `getSquad(%vehicleId)` mills maps/DM_Nae&Mills_Place.cs:82 (*~Milliardo~*)
  - [community] `getSquad(%playerNum)` KOTH_02/multiplayer/KOTHstdLib.cs:476 (RedPhoenix)

## getTargetId
- scripts: stock 2, dynamix 6, installs 2, community 58; calls: stock 2, dynamix 6, installs 2, community 100
- args: 1: stock 2, dynamix 6, installs 2, community 100
  - arg 1: `%vehicleId` 47, `%playerVehId` 11, `%id` 10, `GetNextObject(Squad,0)` 7, `$SEAI4::id[%slot]` 3 ... 16 other values
  - [stock] `getTargetId($playerNum.id)` campaign/Cybrid (Advanced)/cd3.cs:327
  - [stock] `getTargetId(%playerVehId)` missionStdLib.cs:1186
  - [community] `getTargetId(playerManager::playerNumToVehicleId(%player))` SS_Sorcery.cs:1093 (Com. Sentinal [M.I.B.])
  - [community] `getTargetID(getNextObject("Squad", 0))` RocksSock.cs:239

## getTeam
- scripts: stock 31, dynamix 64, installs 11, community 622; calls: stock 147, dynamix 377, installs 76, community 4303; **also defined as a script function in the corpus**
- also named as a player scoreboard column (`$ScoreBoard::PlayerColumnFunctionN = "getTeam";`) in 197 scripts, stock `CTFstdLib.cs`'s `initScoreBoard()` and `DMstdLib.cs`'s `initScoreBoard()` among them: the board, for every player row, calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getTeam";`) in 4 scripts: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: stock 147, dynamix 377, installs 76, community 4303
  - arg 1: `%this` 899, `%player` 581, `%destroyer` 560, `%vehicleId` 503, `%destroyed` 428 ... 107 other values
  - [stock] `getTeam(playerManager::vehicleIdToPlayerNum(%this))` CTFstdLib.cs:100
  - [stock] `getTeam(%this == *IDSTR_TEAM_RED)` campaign/Cybrid (Advanced)/CC3.cs:243
  - [dynamix] `getTeam(playerManager::vehicleIdToPlayerNum(%destroyed))` STARSIEG/MULTIPLA/CTF_STAB.CS:76
  - [installs] `getTeam(%targetedPlayer)` mkswar.cs:805
  - [community] `getteam(getobjectid("MissionGroup\\Rocks\\Point"@$N))` Starsiege Tools 4/Files - CS/ROSupplementFunctions.cs:210
  - [community] `getTeam(playerManager::vehicleIdToPlayerNum(%vehicleId))` CTF_Scorched.cs:126 (Gen. Raven [M.I.B.])

## getTeamAvgPing
- scripts: community 1; calls: community 1
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getTeamAvgPing";`) in 9 scripts: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: community 1
  - arg 1: `%person` 1
  - [community] `getTeamAvgPing(%person)` TDM_Forces.cs:38 (Stormtrooper, who did you think?)

## getTeamColorFromBits
- scripts: community 17; calls: community 17
- args: 1: community 17
  - arg 1: `%a` 17
  - [community] `getTeamColorFromBits(%a)` C&D Deepest Darkness.cs:2706 (Gen. Raven [M.I.B.])

## getTeamDeaths
- scripts: stock 1, dynamix 7, community 66; calls: stock 1, dynamix 7, community 78; **also defined as a script function in the corpus**
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getTeamDeaths";`) in 153 scripts, stock `DMstdLib.cs`'s `initScoreBoard()` among them: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: stock 1, dynamix 7, community 78
  - arg 1: `%a` 66, `%team` 20
  - [stock] `getTeamDeaths(%a)` DMstdLib.cs:139
  - [community] `getTeamDeaths(%team)` sshmaps/OCC_Alpha_Construct.cs:455 (Temujin (rules text; the head is left ..)

## getTeamKills
- scripts: stock 1, dynamix 6, community 65; calls: stock 1, dynamix 6, community 78; **also defined as a script function in the corpus**
- also named as a team scoreboard column (`$ScoreBoard::TeamColumnFunctionN = "getTeamKills";`) in 221 scripts, stock `DMstdLib.cs`'s `initScoreBoard()` among them: the team board calls it by name, so every map whose chain sets that column calls it, and the counts above are low
- args: 1: stock 1, dynamix 6, community 78
  - arg 1: `%a` 63, `%team` 22
  - [stock] `getTeamKills(%a)` DMstdLib.cs:139
  - [community] `getTeamKills(%team)` sshmaps/OCC_Alpha_Construct.cs:470 (Temujin (rules text; the head is left ..)

## getTeamNameFromTeamId
- scripts: stock 5, dynamix 13, installs 11, community 72; calls: stock 7, dynamix 20, installs 20, community 199
- args: 1: stock 7, dynamix 20, installs 20, community 199
  - arg 1: `%team` 180, `%a` 40, `%bits` 11, `%teamId` 4, `%whatever` 2 ... 5 other values
  - [stock] `getTeamNameFromTeamId(%bits)` multiplayerStdLib.cs:227
  - [stock] `getTeamNameFromTeamId(%team)` multiplayer/WAR_Martian_Standoff.cs:359
  - [dynamix] `getTeamNameFromTeamId(%teamId)` multiplayer/KOTHstdLib.cs:325
  - [community] `getTeamNameFromTeamId(%whatever)` TDM_Bombardment.cs:2214 (/ {HM} Sabre -^)
  - [community] `getTeamNameFromTeamID(%color)` RocksServerAdmin.cs:1484

## getTerrainHeight
- scripts: stock 14, dynamix 21, community 381; calls: stock 26, dynamix 43, community 1623
- args: 2: stock 26, dynamix 43, community 1623
  - arg 1: `%x` 1109, `%x+30` 57, `%x-30` 57, `%destroyed.x` 45, `%x2` 38 ... 96 other values
  - arg 2: `%y` 1106, `%y+30` 57, `%y-30` 57, `%destroyed.y` 45, `%y2` 40 ... 98 other values
  - [stock] `getTerrainHeight(-1112.644531, 281.721679)` campaign/Human/HE1.cs:911
  - [stock] `getTerrainHeight(%endX, %endY)` multiplayerStdLib.cs:637
  - [dynamix] `getTerrainHeight(%x, %y)` campaign/Cybride/CC1.cs:901
  - [community] `getTerrainHeight(%x+%dx*200*%speed,%y+%dy*200*%speed)` maps/DF_RemoteLib.cs:910
  - [community] `getTerrainHeight($circle::xOffset, $circle::yOffset)` ss-mappingtools-master/ShapeLogics/circleStdLib.cs:309 (^TFW^ Wilzuun)

## getTime
- scripts: community 69; calls: community 226
- args: 0: community 226
  - [community] `getTime()` GSE_libMultiplayer.cs:141

## getVehicleAvailableMass
- scripts: community 13; calls: community 19
- args: 1: community 19
  - arg 1: `$Client_Target` 8, `%id` 6, `%what` 2, `$CI::InspectObject` 1, `%this` 1 ... 1 other values
  - [community] `getVehicleAvailableMass($CI::InspectObject)` GameInspector.cs:70
  - [community] `getVehicleAvailableMass($Client_Target)` scripts/targetinfogl.cs:22

## getVehicleHUDName
- scripts: stock 1, dynamix 6, community 10; calls: stock 11, dynamix 12, community 21
- args: 1: stock 11, dynamix 12, community 21
  - arg 1: `%vehicle` 11, `%destroyed` 6, `%destroyer` 6, `%veh` 4, `%this` 3 ... 9 other values
  - [stock] `getVehicleHudName(%vehicle)` campaign/Cybrid (Advanced)/CE2.cs:412
  - [dynamix] `getVehicleHUDName(%destroyed)` STARSIEG/SCRIPTS/MISSIONS.CS:359
  - [community] `GetVehicleHudName(GetTargetID(GetNextObject(Squad,0)))` scripts/targetinfogl.cs:11
  - [community] `GetVehicleHudName($VehicleCount[%num])` VirtualHud.cs:150

## getVehicleName
- scripts: dynamix 6, community 263; calls: dynamix 6, community 1454
- args: 1: dynamix 6, community 1454
  - arg 1: `%this` 238, `%object` 208, `%vehicleId` 143, `$AI2` 108, `$AI3` 108 ... 33 other values
  - [dynamix] `getVehicleName(%vehicle)` multiplayer/CTF_Titanic_Assault.cs:287
  - [community] `getVehicleName(playerManager::playerNumToVehicleId(%who))` MTC MP1/multiCampaignStdlib.cs:746
  - [community] `getVehicleName(playerManager::playerNumToVehicleId(%playerID))` Nova_NetLib.cs:864

## getVehicleNavMarkerId
- scripts: stock 1, dynamix 2, community 55; calls: stock 1, dynamix 3, community 604
- args: 1: stock 1, dynamix 3, community 604
  - arg 1: `%vehicleId` 506, `%scanner` 45, `%vehicle` 18, `%object` 16, `$playerId` 4 ... 7 other values
  - [stock] `getVehicleNavMarkerId($playerId)` training/training_fns.cs:97
  - [community] `getVehicleNavMarkerId(%destroyed.guarding)` Harvest_StdLib_26.cs:417
  - [community] `getVehicleNavMarkerId(%scanner.guarding)` Harvest_StdLib.cs:451

## getVehicleNavMarkerLocation
- scripts: stock 1, dynamix 3; calls: stock 3, dynamix 9
- args: 1: stock 3, dynamix 9
  - arg 1: `$playerId` 12
  - [stock] `getVehicleNavMarkerLocation($playerId)` training/training2.cs:186

## getVehicleTechBase
- scripts: stock 2, community 13; calls: stock 4, community 27
- args: 1: stock 4, community 27
  - arg 1: `%this` 26, `$VehicleCount[%num]` 4, `$ParentObject` 1
  - [stock] `getVehicleTechBase(%this)` multiplayer/CTF_Titanic_Assault.cs:102 (Chupie Doll & Youth in Asia)
  - [community] `GetVehicleTechBase($VehicleCount[%num])` VirtualHud.cs:132

## getWeaponCount
- scripts: stock 1, dynamix 5, installs 2, community 59; calls: stock 1, dynamix 5, installs 2, community 107
- args: 1: stock 1, dynamix 5, installs 2, community 107
  - arg 1: `%this` 35, `%vehicle` 14, `%destroyer` 13, `%target` 8, `%i` 6 ... 20 other values
  - [stock] `getWeaponCount(%this)` missionStdLib.cs:992
  - [community] `getWeaponCount($SEAIHuman::id[%slot])` generated/Campaign/Human/seai_human_tactics.cs:511
  - [community] `getWeaponCount($SEAIHuman::id[%s])` generated/Campaign/Human/seai_human_engagement.cs:540

## getWeaponId
- scripts: stock 1, dynamix 5, installs 2, community 56; calls: stock 1, dynamix 5, installs 2, community 83
- args: 2: stock 1, dynamix 5, installs 2, community 83
  - arg 1: `%this` 30, `%vehicle` 18, `%target` 8, `%i` 6, `%id` 4 ... 16 other values
  - arg 2: `%index` 37, `%i` 26, `%j` 8, `%coun2` 5, `%W` 3 ... 8 other values
  - [stock] `getWeaponId(%this, %index)` missionStdLib.cs:996
  - [community] `getWeaponId($SEAIHuman::id[%slot], %index)` generated/Campaign/Human/seai_human_tactics.cs:515
  - [community] `getWeaponId($SEAI4::id[%slot], %index)` generated/Campaign/Human/seai_ha4_tactics.cs:515

## GoFullWhenBoth640x480
- scripts: stock 1, dynamix 9, installs 1, community 17; calls: stock 1, dynamix 9, installs 1, community 19; **also defined as a script function in the corpus**
- args: 0: stock 1, dynamix 9, installs 1, community 19
  - [stock] `GoFullWhenBoth640x480()` console.cs:154

## GoToShellRes
- scripts: community 13; calls: community 13; **also defined as a script function in the corpus**
- args: 0: community 13
  - [community] `goToShellRes()` Nova_OpenGL.cs:450

## GuiEditMode
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 3, dynamix 18, installs 6, community 12
- args: 1: stock 3, dynamix 18, installs 6, community 12
  - arg 1: `"simCanvas"` 30, `simCanvas` 9
  - [stock] `GuiEditMode("simCanvas")` stdlib.cs:24
  - [stock] `GuiEditMode(simCanvas)` editor.cs:31

## GuiEditNewControl
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 1, dynamix 8, installs 2, community 6
- args: 2: stock 1, dynamix 8, installs 2, community 6
  - arg 1: `"simCanvas"` 15, `simCanvas` 2
  - arg 2: `%a` 16, `$GLEdit::NewCtrl` 1
  - [stock] `GuiEditNewControl("simCanvas", %a)` stdlib.cs:422
  - [community] `GuiEditNewControl(simCanvas, $GLEdit::NewCtrl)` GLToolbar.cs:110
  - [community] `GuiEditNewControl(simCanvas, %a)` stdlib.cs:395

## GuiInspect
- scripts: stock 2, dynamix 10, installs 4, community 8; calls: stock 3, dynamix 18, installs 6, community 13
- args: 1: stock 3, dynamix 18, installs 6, community 13
  - arg 1: `"simCanvas"` 30, `simCanvas` 10
  - [stock] `GuiInspect("simCanvas")` stdlib.cs:25
  - [stock] `GuiInspect(simCanvas)` editor.cs:32

## GuiLoadContentCtrl
- scripts: stock 4, dynamix 20, installs 8, community 38; calls: stock 9, dynamix 41, installs 21, community 97
- args: 2: stock 9, dynamix 41, installs 21, community 97
  - arg 1: `simCanvas` 88, `"simCanvas"` 80
  - arg 2: `"splash.gui"` 34, `"Play.gui"` 32, `"Splash.gui"` 24, `"play.gui"` 21, `%a` 16 ... 9 other values
  - [stock] `GuiLoadContentCtrl("simCanvas", "editor.gui")` editor.cs:485
  - [stock] `GuiLoadContentCtrl("simCanvas", "Play.gui")` stdlib.cs:236
  - [dynamix] `GuiLoadContentCtrl(simCanvas, "Splash.gui")` STARSIEG/SCRIPTS/CONSOLE.CS:104
  - [installs] `GuiLoadContentCtrl(simCanvas, *IDGUI_MAIN_MENU)` nocd.cs:29
  - [community] `guiLoadContentCtrl(simcanvas, "NovaLoading.gui")` Nova_start.cs:113
  - [community] `GuiLoadContentCtrl(simCanvas, *IDGUI_TUTORIAL)` console.cs:42

## GuiLoadSelection
- scripts: community 1; calls: community 1
- args: 2: community 1
  - arg 1: `simCanvas` 1
  - arg 2: `$GLEdit::File` 1
  - [community] `GuiLoadSelection(simCanvas, $GLEdit::File)` GLToolbar.cs:141

## GuiNewContentCtrl
- scripts: stock 2, dynamix 10, installs 4, community 9; calls: stock 2, dynamix 10, installs 4, community 9
- args: 2: stock 2, dynamix 10, installs 4, community 9
  - arg 1: `"simCanvas"` 15, `simCanvas` 6, `MainWindow` 4
  - arg 2: `%a` 16, `SimGui::TSControl` 8, `simGui::TSControl` 1
  - [stock] `GuiNewContentCtrl(simCanvas, SimGui::TSControl)` ted.cs:107
  - [stock] `GuiNewContentCtrl("simCanvas", %a)` stdlib.cs:404
  - [dynamix] `GuiNewContentCtrl(MainWindow, SimGui::TSControl)` STARSIEG/SCRIPTS/TED.CS:106
  - [community] `GuiNewContentCtrl(simCanvas, %a)` stdlib.cs:377

## GuiPopDialog
- scripts: stock 1, dynamix 1, installs 2, community 26; calls: stock 1, dynamix 1, installs 2, community 58
- args: 2: stock 1, dynamix 1, installs 2, community 58
  - arg 1: `simcanvas` 62
  - arg 2: `0` 62
  - [stock] `GuiPopDialog(simCanvas, 0)` newMission.cs:196

## GuiPushDialog
- scripts: stock 1, dynamix 1, installs 2, community 15; calls: stock 1, dynamix 1, installs 2, community 21
- args: 2: stock 1, dynamix 1, installs 2, community 21
  - arg 1: `simCanvas` 25
  - arg 2: `"NovaUI.dlg"` 8, `"newmission.gui"` 7, `"CDInterface.dlg"` 1, `"GameInspector.dlg"` 1, `"RIConfirmBox.dlg"` 1 ... 7 other values
  - [stock] `GuiPushDialog(simCanvas, "newmission.gui")` newMission.cs:246
  - [community] `guiPushDialog(simCanvas, "RIOptionEditBox.dlg")` remoteInteract.cs:425
  - [community] `GuiPushDialog(simcanvas,"GameInspector.dlg")` GameInspector.cs:137

## GuiSaveContentCtrl
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 1, dynamix 8, installs 2, community 7
- args: 2: stock 1, dynamix 8, installs 2, community 7
  - arg 1: `"simCanvas"` 15, `simCanvas` 3
  - arg 2: `%a` 16, `"~Autosave.gui"` 2
  - [stock] `GuiSaveContentCtrl("simCanvas", %a)` stdlib.cs:410
  - [community] `GuiSaveContentCtrl(simCanvas, "~Autosave.gui")` GLToolbar.cs:82
  - [community] `GuiSaveContentCtrl(simCanvas, %a)` stdlib.cs:383

## GuiSaveSelection
- scripts: community 1; calls: community 1
- args: 2: community 1
  - arg 1: `simCanvas` 1
  - arg 2: `$GLEdit::File` 1
  - [community] `GuiSaveSelection(simCanvas, $GLEdit::File)` GLToolbar.cs:150

## GuiSendRootMessage
- scripts: stock 1, dynamix 5, installs 2, community 2; calls: stock 1, dynamix 5, installs 2, community 2
- args: 2: stock 1, dynamix 5, installs 2, community 2
  - arg 1: `simCanvas` 10
  - arg 2: `110004` 10
  - [stock] `GuiSendRootMessage(simCanvas, 110004)` Server.cs:70

## GuiSendToBack
- scripts: community 2; calls: community 2
- args: 1: community 2
  - arg 1: `simcanvas` 2
  - [community] `guiSendToBack(simcanvas)` Nova_LibExt.cs:459

## GuiSetSelection
- scripts: community 2; calls: community 2
- args: 2: community 2
  - arg 1: `simcanvas` 2
  - arg 2: `"SPMAINGUI\\SP_BAR_POS\\SP_BAR"` 1, `$currentGUI @ "\\scriptGL"` 1
  - [community] `guiSetSelection(simcanvas, "SPMAINGUI\\SP_BAR_POS\\SP_BAR")` Nova_OpenGL.cs:679
  - [community] `guiSetSelection(simcanvas, $currentGUI @ "\\scriptGL")` Nova_LibExt.cs:458

## GuiToolbar
- scripts: stock 1, dynamix 8, installs 2, community 5; calls: stock 2, dynamix 16, installs 4, community 10
- args: 1: stock 2, dynamix 16, installs 4, community 10
  - arg 1: `"simCanvas"` 30, `simCanvas` 2
  - [stock] `GuiToolbar("simCanvas")` stdlib.cs:26
  - [community] `GuiToolbar(simCanvas)` stdlib.cs:26

## hardPointDamage
- scripts: stock 20, dynamix 78, installs 40, community 190; calls: stock 33, dynamix 127, installs 66, community 377; **also defined as a script function in the corpus**
- args: 1: stock 33, dynamix 127, installs 66, community 377
  - arg 1: `2000` 193, `3000` 160, `2500` 62, `5000` 49, `1000` 31 ... 13 other values
  - [stock] `HardPointDamage(2000)` datTank_pi_drea.cs:35
  - [stock] `HardPointDamage(5000)` datTank_superPred.cs:38
  - [dynamix] `HardPointDamage(1000)` scripts/datTank_ha_pred.cs:38
  - [installs] `HardPointDamage(3000)` dattank_tr_myrm.cs:35
  - [community] `hardpointdamage(10000)` 05_xeno.cs:12
  - [community] `HardPointDamage(12000)` datTank_tr_myrm.cs:35

## hardPointSpecial
- scripts: stock 9, dynamix 29, installs 18, community 125; calls: stock 12, dynamix 40, installs 24, community 226; **also defined as a script function in the corpus**
- args: 1: stock 12, dynamix 40, installs 24, community 226
  - arg 1: `3` 61, `21` 58, `10` 39, `11` 35, `1` 31 ... 17 other values
  - [stock] `HardPointSpecial(21)` datTank_rb_artl.cs:38
  - [stock] `hardPointSpecial(10)` datFlyer_kn_bans.cs:38
  - [dynamix] `hardPointSpecial(11)` STARSIEG/SCRIPTS/DATFLYE9.CS:37
  - [installs] `HardPointSpecial(20)` dattank_cy_artl.cs:38
  - [community] `hardPointSpecial(146)` Unleashed/Main/datHerc_kn_apoc.cs:39 (Sierra)
  - [community] `hardPointSpecial(166)` sspw_mods/Krystal_Mod/datTank_wp_myrm.cs:36

## healObject
- scripts: stock 10, dynamix 38, installs 2, community 605; calls: stock 21, dynamix 88, installs 2, community 3500
- args: 2: stock 21, dynamix 88, installs 2, community 3500
  - arg 1: `%object` 1048, `%who` 442, `%vehicleId` 394, `%destroyer` 393, `%attacked` 180 ... 168 other values
  - arg 2: `-10000` 693, `5000` 644, `50000` 504, `10000` 372, `-50000` 350 ... 92 other values
  - [stock] `healObject(getObjectId( $caanon ), 5000)` campaign/Human/HE3.cs:308
  - [stock] `healObject(%destroyer, -10000)` multiplayer/DM_Terran_Conquest.cs:35 (Chupie Doll & Youth in Asia)
  - [dynamix] `healObject(%curVehicle, %curDamage)` multiplayer/multiplayerStdLib.cs:280
  - [installs] `healObject(%object, 120.0)` missionstdlib.cs:1080
  - [community] `healObject("Missiongroup\\Ship\\DeadShip", -25000000)` TDM_Bombardment.cs:952 (/ {HM} Sabre -^)
  - [community] `healObject("MissionGroup\\redbase\\PB\\T1", 20*$HEALVAL)` sshmaps/DM_Psychotic_Night.cs:439 (Chupie Doll & Youth in Asia)

## hercAI
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 1: community 21; 3: stock 1, dynamix 5, installs 2, community 8; 4: stock 32, dynamix 146, installs 64, community 284
  - arg 1: `"hercFire.ai"` 563
  - arg 2: `"targetPart.ai"` 542
  - arg 3: `"hercManeuver.ai"` 542
  - arg 4: `"hercRetreat.ai"` 526
  - [stock] `hercAI("hercFire.ai", "targetPart.ai", "hercManeuver.ai")` datHerc_cy_prom.cs:26
  - [stock] `hercAI("hercFire.ai", "targetPart.ai","hercManeuver.ai","hercRetreat.ai")` datHerc_pl_exec2.cs:26
  - [community] `hercAI("hercFire.ai")` datHerc_tr_basl.cs:26

## hercAnim
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 4: stock 33, dynamix 151, installs 66, community 313
  - arg 1: `4.0` 507, `4` 48, `5` 7, `3.0` 1
  - arg 2: `10.0` 179, `13.0` 86, `8.0` 65, `9.0` 57, `14.0` 56 ... 11 other values
  - arg 3: `14.0` 120, `18.0` 96, `30.0` 52, `20.0` 46, `28.0` 43 ... 16 other values
  - arg 4: `30` 240, `36` 109, `41` 75, `20` 74, `50` 32 ... 5 other values
  - [stock] `hercAnim(4.0, 13.0, 18.0, 36)` datHerc_pi_eman.cs:17
  - [stock] `hercAnim(4.0, 10.0, 20.0, 36)` datHerc_mg_shep.cs:17
  - [dynamix] `hercAnim(4.0, 10.0, 18.0, 41)` STARSIEG/SCRIPTS/DATHER02.CS:17
  - [installs] `hercAnim(4.0, 15.0, 30.0, 50)` datherc_cy_seek.cs:17
  - [community] `hercAnim(4.0, 14.0, 28.0, 30)` datHerc_ca_basl2.cs:17
  - [community] `hercAnim(4.0, 10.0, 30.0, 30)` vehicles/DA80BB~1.CS:17

## hercBase
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 8: stock 33, dynamix 151, installs 66, community 313
  - arg 1: `IDVEH_PL_EXEC` 24, `IDVEH_PL_ADJU` 22, `IDVEH_CY_GOAD` 20, `IDVEH_KN_APOC` 17, `IDVEH_RB_EMAN` 17 ... 112 other values
  - arg 2: `"APOC"` 92, `"EXEC"` 55, `"JUDG"` 50, `"BASL"` 44, `"GOAD"` 40 ... 19 other values
  - arg 3: `"kn_apoc.dts"` 23, `"pl_exec.dts"` 23, `"cy_goad.dts"` 22, `"pl_JUDG.dts"` 20, `"rb_eman.dts"` 20 ... 77 other values
  - arg 4: `10.0` 64, `8.0` 62, `25.0` 36, `12.0` 30, `15.0` 30 ... 45 other values
  - arg 5: `60` 121, `40` 66, `90` 57, `30` 36, `35` 35 ... 35 other values
  - arg 6: `0.85` 125, `1.00` 104, `1.20` 81, `1.50` 61, `0.90` 35 ... 30 other values
  - arg 7: `1` 132, `3` 114, `4` 84, `2` 68, `5` 66 ... 6 other values
  - arg 8: `3600` 23, `1600` 22, `1730` 21, `1205` 20, `4000` 20 ... 160 other values
  - [stock] `hercBase(IDVEH_MG_SHEP,"SHEP", "mg_shep.dts", 8.0 , 48 , 1.00 , 2 , 1810)` datHerc_mg_shep.cs:8
  - [stock] `hercBase(IDVEH_RB_OLY, "OLYP", "rb_oly.dts", 15.0 , 75 , 1.35 , 2 , 3150)` datHerc_rb_oly.cs:8
  - [dynamix] `hercBase(IDVEH_RB_OLY, "OLYP", "rb_oly.dts", 15.0 , 75 , 1.50 , 2 , 9850)` scripts/datHerc_rb_oly.cs:8
  - [installs] `hercBase(IDVEH_CY_SEEK,"SEEK", "cy_seek.dts", 4.0 , 25 , 0.75 , 1 , 1205)` datherc_cy_seek.cs:8
  - [community] `hercBase(IDgXv_stxeno,"GOAD","05_stra.dts", 8, 86, 0.85, 1, 2000)` 05_stra.cs:25
  - [community] `hercBase(IDgXv_potalo, "TALO", "97_talo.dts", 4, 20, 1.20, 1, 800)` 97_talo.cs:2

## hercColl
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 4: stock 33, dynamix 151, installs 66, community 313
  - arg 1: `0.0` 516, `0` 47
  - arg 2: `0.0` 516, `0` 47
  - arg 3: `2.9` 392, `4.9` 101, `3.9` 69, `3.5` 1
  - arg 4: `3` 380, `5` 101, `4` 82
  - [stock] `hercColl(0.0, 0.0, 4.9, 5)` datHerc_pl_exec2.cs:23
  - [stock] `hercColl(0.0, 0.0, 3.9, 4)` datHerc_pi_eman.cs:23
  - [dynamix] `hercColl(0.0, 0.0, 2.9, 3)` STARSIEG/SCRIPTS/DATHER02.CS:23
  - [installs] `hercColl(0.0, 0.0, 2.9, 4)` datherc_cy_prom.cs:23
  - [community] `hercColl(0.0, 0.0, 3.5, 4)` datHerc_wtf_abob.cs:23
  - [community] `hercColl(0.0, 0.0, 3.9, 3)` sspw_mods/Krystal_Mod/datHerc_uf_basl.cs:27

## hercCpit
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 3: stock 33, dynamix 151, installs 66, community 313
  - arg 1: `0.0` 539, `0` 24
  - arg 2: `1.45` 90, `-0.1` 68, `0.5` 66, `3.4` 51, `3.0` 49 ... 25 other values
  - arg 3: `-0.65` 92, `1.55` 90, `0.2` 65, `-0.94` 59, `-1.5` 56 ... 17 other values
  - [stock] `hercCpit(0.0, 0.50, -0.65)` datHerc_mg_goad.cs:20
  - [stock] `hercCpit(0.0, -0.1, -0.94)` datHerc_cin_basl.cs:21
  - [dynamix] `hercCpit(0.0, 0.25, -0.65)` STARSIEG/SCRIPTS/DATHER00.CS:20
  - [installs] `hercCpit(0.0, 0.75, -0.65)` datherc_cy_goad.cs:20
  - [community] `hercCpit(0.0, 0.35, -0.65)` datHerc_cy_goad.cs:20
  - [community] `hercCpit(0.0, -0.2, -0.15)` datHerc_kn_mino.cs:20

## hercFootprint
- scripts: stock 6, installs 13, community 51; calls: stock 6, installs 13, community 51; **also defined as a script function in the corpus**
- args: 1: stock 6, installs 13, community 51
  - arg 1: `IDBMP_CY_FOOTPRINT_3` 39, `IDBMP_TR_FOOTPRINT_3` 31
  - [stock] `hercFootprint(IDBMP_TR_FOOTPRINT_3)` datHerc_pi_eman.cs:29
  - [stock] `hercFootprint(IDBMP_CY_FOOTPRINT_3)` datHerc_pl_adju2.cs:29

## hercPos
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 4: stock 33, dynamix 151, installs 66, community 313
  - arg 1: `14.00` 57, `13.00` 48, `20.00` 48, `15.00` 47, `7.50` 38 ... 63 other values
  - arg 2: `3.00` 480, `4` 41, `6.00` 17, `3` 14, `1.00` 4 ... 6 other values
  - arg 3: `30.00` 96, `25.00` 51, `40.00` 47, `32.00` 40, `27.50` 29 ... 73 other values
  - arg 4: `-12.00` 119, `-15.00` 109, `-9.00` 61, `-10.00` 49, `-25.00` 44 ... 35 other values
  - [stock] `hercPos(13.10 , 3.00 , 35.30 , -20.00)` datHerc_pi_eman.cs:11
  - [stock] `hercPos(15.50 , 3.00 , 32.00 , -15.00)` datHerc_mg_shep.cs:11
  - [dynamix] `hercPos(12.50 , 3.00 , 27.00 , -15.00)` STARSIEG/SCRIPTS/DATHER02.CS:11
  - [installs] `hercPos(22.50 , 3.00 , 45.00 , -25.00)` datherc_cy_seek.cs:11
  - [community] `hercPos(200.00 , 3.00 , 200.50 , -12.00)` 1.2 MAPS/1.2 MAPS/megazip/Editor/Editor/Hercs/datHerc_kn_apoc.cs:11
  - [community] `hercPos(203.00 , 3.00 , 55.50 , -112.00)` sspw_mods/Shadow_Army_Mod/datherc_gd_apoc.cs:11

## hercRot
- scripts: stock 33, dynamix 151, installs 66, community 313; calls: stock 33, dynamix 151, installs 66, community 313; **also defined as a script function in the corpus**
- args: 3: stock 33, dynamix 151, installs 66, community 313
  - arg 1: `6.00` 496, `4` 41, `6` 12, `5.00` 4, `2` 2 ... 8 other values
  - arg 2: `80.00` 69, `75.00` 53, `90.00` 47, `70.00` 44, `50.00` 41 ... 55 other values
  - arg 3: `30.00` 113, `25.00` 55, `20.00` 46, `45.00` 43, `60.00` 40 ... 57 other values
  - [stock] `hercRot(6.00 , 42.00 , 20.00)` datHerc_pl_exec2.cs:14
  - [stock] `hercRot(6.00 , 80.00 , 45.00)` datHerc_pi_eman.cs:14
  - [dynamix] `hercRot(12.00 , 160.00 , 60.00)` scripts/datHerc_cy_prom.cs:14
  - [installs] `hercRot(6.00 , 40.00 , 15.00)` datherc_mg_exec.cs:14
  - [community] `hercRot(6.00 , 120.00 , 120.00)` datHerc_cy_prom.cs:14
  - [community] `hercRot(6.00 , 210.00 , 150.00)` vehicles/DA9CDC~1.CS:14

## hideToolWin
- scripts: community 1; calls: community 2
- args: 1: community 2
  - arg 1: `DtsMenu` 1, `LightMenu` 1
  - [community] `hideToolWin(LightMenu)` dtsviewer.cs:236

## HTMLOpenAndGoWin
- scripts: community 3; calls: community 4
- args: 2: community 4
  - arg 1: `simCanvas` 4
  - arg 2: `"http://www.planettribes.com/alphablue..` 2, `"http://www.starsiegemods.com"` 1, `$RI::Website` 1
  - [community] `HTMLOpenAndGoWin(simCanvas,"http://www.starsiegemods.com")` dtsviewer.cs:257
  - [community] `HTMLopenAndGoWin(simCanvas, $RI::Website)` remoteInteract.cs:130

## icActionAllowed
- scripts: stock 1, dynamix 6, installs 2, community 2; calls: stock 76, dynamix 507, installs 152, community 153
- args: 1: stock 76, dynamix 507, installs 152, community 153
  - arg 1: `IDACTION_SPEED` 26, `IDACTION_YAW` 26, `IDACTION_MOVE_Y` 20, `IDACTION_LOOK_X` 16, `IDACTION_LOOK_Y` 16 ... 77 other values
  - [stock] `icActionAllowed(IDACTION_TARGET_CLOSEST_FRIENDLY)` actionTable.cs:282
  - [dynamix] `icActionAllowed(IDACTION_THERMAL_DIFFUSER_TOGGLE)` STARSIEG/SCRIPTS/ACTIONTA.CS:349
  - [installs] `icActionAllowed(IDACTION_USE_REACTOR_CAPACITOR)` actiontable.cs:276
  - [community] `icActionAllowed(IDACTION_ORDER_ALL_SQUADMATES)` actionTable.cs:273
  - [community] `icActionAllowed(IDACTION_USE_SHIELD_CAPACITOR)` scripts/scripts.vol/actionTable.cs:275

## icDefaultAxialAction
- scripts: stock 1, dynamix 6, installs 2, community 2; calls: stock 16, dynamix 222, installs 32, community 32
- args: 6: stock 16, dynamix 222, installs 32, community 32
  - arg 1: `IDACTION_LOOK_X` 11, `IDACTION_LOOK_Y` 11, `IDACTION_MOVE_X` 11, `IDACTION_MOVE_Y` 11, `IDACTION_MOVE_Z` 11 ... 74 other values
  - arg 2: `false` 280, `true` 22
  - arg 3: `0.1` 280, `0.0` 22
  - arg 4: `1.0` 258, `0.5` 44
  - arg 5: `false` 179, `true` 123
  - arg 6: `linear` 280, `squared` 22
  - [stock] `icDefaultAxialAction(IDACTION_YAW, false, 0.1, 1.0, true, squared)` actionTable.cs:84
  - [dynamix] `icDefaultAxialAction(IDACTION_SPOT, false, 0.1, 1.0, true, linear)` STARSIEG/SCRIPTS/ACTIONTA.CS:127
  - [installs] `icDefaultAxialAction(IDACTION_LOOK_X, true, 0.0, 0.5, true, linear)` actiontable.cs:58
  - [community] `icDefaultAxialAction(IDACTION_LOOK_Y, true, 0.0, 0.5, true, linear)` actionTable.cs:62
  - [community] `icDefaultAxialAction(IDACTION_ROLL, false, 0.1, 1.0, false, linear)` scripts/scripts.vol/actionTable.cs:88

## icDefaultButtonAction
- scripts: stock 1, dynamix 6, installs 2, community 2; calls: stock 123, dynamix 696, installs 246, community 246
- args: 4: stock 63, dynamix 363, installs 126, community 126; 5: stock 60, dynamix 333, installs 120, community 120
  - arg 1: `IDACTION_QUICKCHAT` 88, `IDACTION_WEAPON_GROUP_TOGGLE` 66, `IDACTION_WEAPON_SELECT` 66, `IDACTION_WEAPON_GROUP_SELECT` 33, `IDACTION_USE_SPECIAL` 32 ... 79 other values
  - arg 2: `false` 1056, `true` 255
  - arg 3: `1.0` 875, `-1.0` 148, `2.0` 52, `0.0` 41, `3.0` 41 ... 7 other values
  - arg 4: `0.0` 1292, `-1.0` 19
  - arg 5: `*IDSUB_ACTION_DECREASE_SPPED` 11, `*IDSUB_ACTION_INCREASE_SPEED` 11, `*IDSUB_ACTION_LOOK_DOWN` 11, `*IDSUB_ACTION_LOOK_LEFT` 11, `*IDSUB_ACTION_LOOK_RIGHT` 11 ... 55 other values
  - [stock] `icDefaultButtonAction(IDACTION_TARGET_SELECTED, false, 1.0, 0.0)` actionTable.cs:114
  - [dynamix] `icDefaultButtonAction(IDACTION_NAVPOINT_NEXT, false, 1.0, 0.0)` STARSIEG/SCRIPTS/ACTIONTA.CS:173
  - [installs] `icDefaultButtonAction(IDACTION_NAVPOINT_PREV, false, 1.0, 0.0)` actiontable.cs:154
  - [community] `icDefaultButtonAction(IDACTION_CENTER_TURRET, false, 1.0, 0.0)` actionTable.cs:192
  - [community] `icDefaultButtonAction(IDACTION_GENERAL_COMMAND, false, 1.0, 0.0)` scripts/scripts.vol/actionTable.cs:198

## icNewActionMapType
- scripts: stock 1, dynamix 6, installs 2, community 2; calls: stock 3, dynamix 22, installs 6, community 6
- args: 2: stock 3, dynamix 22, installs 6, community 6
  - arg 1: `*IDMAP_ACTION_GENERAL` 10, `*IDMAP_ACTION_ORBIT_CAMERA` 10, `*IDMAP_ACTION_VEHICLE` 10, `*IDMAP_ACTION_CAMERA` 3, `"Camera"` 1 ... 3 other values
  - arg 2: `"cameraOrbit.sae"` 11, `"gameActions.sae"` 11, `"herc.sae"` 11, `"camera.sae"` 4
  - [stock] `icNewActionMapType(*IDMAP_ACTION_GENERAL, "gameActions.sae")` actionTable.cs:320
  - [dynamix] `icNewActionMapType(*IDMAP_ACTION_ORBIT_CAMERA, "cameraOrbit.sae")` STARSIEG/SCRIPTS/ACTIONTA.CS:368
  - [installs] `icNewActionMapType(*IDMAP_ACTION_VEHICLE, "herc.sae")` actiontable.cs:247

## ignorePlayer
- scripts: community 3; calls: community 5
- args: 2: community 5
  - arg 1: `%player` 3, `%pid` 2
  - arg 2: `%state` 2, `%mute` 1, `false` 1, `true` 1
  - [community] `ignorePlayer(%player, false)` RocksSock.cs:267
  - [community] `ignorePlayer(%pid,%state)` SQCGen.cs:624

## initializeServer
- scripts: stock 2, dynamix 6, installs 4, community 11; calls: stock 2, dynamix 6, installs 4, community 11
- args: 0: stock 2, dynamix 6, installs 4, community 11
  - [stock] `initializeServer()` Server.cs:8

## inputActivate
- scripts: stock 2, dynamix 17, installs 3, community 30; calls: stock 3, dynamix 26, installs 4, community 63
- args: 1: stock 3, dynamix 26, installs 4, community 63
  - arg 1: `all` 78, `"mouse0"` 16, `keyboard0` 1, `mouse0` 1
  - [stock] `inputActivate("mouse0")` stdlib.cs:17
  - [stock] `inputActivate(all)` console.cs:153
  - [community] `inputActivate(keyboard0)` dbshow/show2.cs:374
  - [community] `inputActivate(mouse0)` stdlib.cs:17

## inputDeactivate
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 1, dynamix 8, installs 2, community 6
- args: 1: stock 1, dynamix 8, installs 2, community 6
  - arg 1: `"mouse0"` 16, `mouse0` 1
  - [stock] `inputDeactivate("mouse0")` stdlib.cs:11
  - [community] `inputDeactivate(mouse0)` stdlib.cs:11

## inspectObject
- scripts: community 6; calls: community 27
- args: 1: community 27
  - arg 1: `%id` 27
  - [community] `inspectObject(%id)` Nova_LibExt.cs:1422

## inventoryComponentAdjust
- scripts: stock 5, dynamix 14, installs 6, community 28; calls: stock 742, dynamix 1815, installs 1466, community 2937
- args: 3: stock 742, dynamix 1815, installs 1466, community 2937
  - arg 1: `venus` 1475, `mars` 1383, `pluto` 808, `titan` 652, `desert` 616 ... 7 other values
  - arg 2: `927` 421, `801` 419, `810` 259, `865` 248, `204` 243 ... 107 other values
  - arg 3: `1` 6353, `2` 570, `0` 16, `4` 13, `3` 4 ... 2 other values
  - [stock] `inventoryComponentAdjust(getPlanet(), %id, 1)` missionStdLib.cs:980
  - [stock] `InventoryComponentAdjust(temperate, 132, 2)` cy_planet_init.cs:921
  - [dynamix] `InventoryComponentAdjust(temperate, 228, 2)` cy_planet_init.cs:903
  - [installs] `InventoryComponentAdjust(temperate, 227, 2)` cy_planet_init.cs:922
  - [community] `inventoryComponentAdjust(Mercury, %item1, 1)` Campaign/Haunts/aa3.cs:276
  - [community] `inventoryComponentAdjust(Mercury, %item2, 1)` campaign/haunts/AA3.cs:275

## inventoryComponentSet
- scripts: stock 2, dynamix 5, installs 4, community 12; calls: stock 627, dynamix 1758, installs 1254, community 2589
- args: 3: stock 627, dynamix 1758, installs 1254, community 2589
  - arg 1: `titan` 1066, `mars` 872, `venus` 858, `pluto` 855, `temperate` 569 ... 6 other values
  - arg 2: `800` 84, `801` 84, `810` 84, `850` 84, `811` 83 ... 126 other values
  - arg 3: `2` 2165, `1` 1580, `0` 1576, `4` 580, `3` 176 ... 4 other values
  - [stock] `InventoryComponentSet(temperate, 225, 4)` cy_planet_init.cs:525
  - [stock] `InventoryComponentSet(venus, 200, 2)` hu_planet_init.cs:234
  - [dynamix] `InventoryComponentSet(temperate, 226, 4)` cy_planet_init.cs:522
  - [installs] `InventoryComponentSet(temperate, 227, 4)` cy_planet_init.cs:527
  - [community] `InventoryComponentSet(temperate, 228, 2)` cy_planet_init.cs:528
  - [community] `InventoryComponentSet(temperate, 229, 2)` cy_planet_init.cs:529

## inventoryPilotSet
- scripts: stock 3, dynamix 10, installs 6, community 21; calls: stock 129, dynamix 456, installs 258, community 542
- args: 3: stock 129, dynamix 456, installs 258, community 542
  - arg 1: `mars` 307, `titan` 200, `pluto` 165, `venus` 165, `temperate` 114 ... 8 other values
  - arg 2: `2` 114, `3` 112, `5` 112, `1` 110, `10` 109 ... 17 other values
  - arg 3: `TRUE` 780, `FALSE` 605
  - [stock] `InventoryPilotSet(temperate, 8, FALSE)` cy_planet_init.cs:616
  - [stock] `InventoryPilotSet(temperate, 8, TRUE)` missionStdLib.cs:699
  - [dynamix] `InventoryPilotSet(temperate, 10, FALSE)` cy_planet_init.cs:613
  - [installs] `InventoryPilotSet(temperate, 9, FALSE)` cy_planet_init.cs:617
  - [community] `InventoryPilotSet(temperate, 11, false)` campaign/post-prometheus/pp_planet_init.cs:527
  - [community] `InventoryPilotSet(temperate, 10, TRUE)` cy_planet_init.cs:618

## inventoryVehicleAdjust
- scripts: stock 4, dynamix 11, installs 6, community 24; calls: stock 91, dynamix 225, installs 180, community 381
- args: 2: dynamix 1; 3: stock 91, dynamix 224, installs 180, community 381
  - arg 1: `venus` 184, `mars` 168, `pluto` 101, `-1` 84, `titan` 82 ... 7 other values
  - arg 2: `21` 49, `22` 49, `30` 48, `33` 48, `25` 41 ... 27 other values
  - arg 3: `1` 796, `2` 77, `3` 2, `0` 1
  - [stock] `InventoryVehicleAdjust(temperate, 23, 1)` missionStdLib.cs:709
  - [stock] `InventoryVehicleAdjust(temperate, 21, 2)` cy_planet_init.cs:919
  - [dynamix] `InventoryVehicleAdjust(temperate, 20, 1)` cy_planet_init.cs:912
  - [installs] `InventoryVehicleAdjust(temperate, 25, 1)` cy_planet_init.cs:943
  - [community] `InventoryVehicleAdjust(temperate, 26, 2)` cy_planet_init.cs:954
  - [community] `InventoryVehicleAdjust(temperate, 22, 2)` cy_planet_init.cs:966

## inventoryVehicleSet
- scripts: dynamix 2, community 2; calls: dynamix 288, community 169
- args: 3: dynamix 288, community 169
  - arg 1: `titan` 155, `temperate` 83, `mars` 72, `pluto` 72, `venus` 72 ... 1 other values
  - arg 2: `10` 11, `4` 11, `5` 11, `1` 10, `11` 10 ... 78 other values
  - arg 3: `0` 440, `1` 17
  - [dynamix] `inventoryVehicleSet(venus, 20, 0)` STARSIEG/CAMPAIGN/HUMAN/CAMPAIGN.CS:1375
  - [community] `inventoryVehicleSet(temperate, 110, 0)` campaign/post-prometheus/pp_planet_init.cs:370
  - [community] `InventoryVehicleSet(-1, 4, 0)` QSS_libSequence_Haunts.cs:128

## inventoryWeaponAdjust
- scripts: stock 12, dynamix 29, installs 6, community 32; calls: stock 175, dynamix 430, installs 304, community 660
- args: 3: stock 175, dynamix 430, installs 304, community 660
  - arg 1: `-1` 376, `venus` 262, `mars` 203, `pluto` 178, `desert` 140 ... 5 other values
  - arg 2: `102` 126, `104` 123, `107` 107, `105` 92, `117` 86 ... 38 other values
  - arg 3: `2` 1249, `1` 187, `4` 131, `10` 1, `20` 1
  - [stock] `InventoryweaponAdjust(temperate, 121, 2)` missionStdLib.cs:710
  - [stock] `InventoryweaponAdjust(temperate, 102, 4)` cy_planet_init.cs:920
  - [dynamix] `InventoryweaponAdjust(temperate, 118, 4)` cy_planet_init.cs:901
  - [installs] `InventoryweaponAdjust(temperate, 117, 2)` cy_planet_init.cs:932
  - [community] `InventoryweaponAdjust(temperate, 111, 2)` cy_planet_init.cs:944
  - [community] `InventoryweaponAdjust(temperate, 104, 2)` cy_planet_init.cs:955

## inventoryWeaponSet
- scripts: stock 3, dynamix 5, installs 4, community 13; calls: stock 415, dynamix 966, installs 828, community 1683
- args: 3: stock 415, dynamix 966, installs 828, community 1683
  - arg 1: `titan` 635, `mars` 544, `venus` 539, `pluto` 506, `temperate` 368 ... 5 other values
  - arg 2: `101` 85, `106` 85, `107` 85, `115` 85, `105` 84 ... 75 other values
  - arg 3: `0` 1876, `2` 999, `4` 511, `1` 214, `6` 147 ... 11 other values
  - [stock] `InventoryWeaponSet(temperate, 101, 8)` cy_planet_init.cs:477
  - [stock] `InventoryWeaponSet(venus, 101, 2)` hu_planet_init.cs:186
  - [dynamix] `InventoryWeaponSet(temperate, 102, 4)` cy_planet_init.cs:474
  - [installs] `InventoryWeaponSet(temperate, 103, 0)` cy_planet_init.cs:479
  - [community] `InventoryWeaponSet(temperate, 104, 6)` cy_planet_init.cs:480
  - [community] `InventoryWeaponSet(temperate, 105, 2)` cy_planet_init.cs:481

## ircConnect
- scripts: community 1; calls: community 1
- args: 2: community 1
  - arg 1: `"irc.freenode.net"` 1
  - arg 2: `6667` 1
  - [community] `ircConnect("irc.freenode.net", 6667)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_IRC.cs:17

## ircSend
- scripts: community 1; calls: community 2
- args: 1: community 2
  - arg 1: `"/MODE #Nova-Starsiege +s"` 1, `"/join #Nova-Starsiege"` 1
  - [community] `ircSend("/MODE #Nova-Starsiege +s")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_IRC.cs:19

## isCloaked
- scripts: stock 1, dynamix 2; calls: stock 6, dynamix 12
- args: 1: stock 6, dynamix 12
  - arg 1: `$playerId` 18
  - [stock] `isCloaked($playerId)` training/training4.cs:244

## isEqualIP
- scripts: community 5; calls: community 9
- args: 2: community 9
  - arg 1: `%subnet` 3, `$BanIP[%i]` 2, `getConnection(%player)` 2, `%ip` 1, `%majnet` 1
  - arg 2: `%subnet` 3, `$BanIP[%i]` 2, `$banIP[%i]` 2, `$Qip[%i]` 1, `%majnet` 1
  - [community] `isEqualIp(getConnection(%player),$banIP[%i])` motd.cs:53
  - [community] `isEqualIP($BanIP[%i], %subnet)` RocksServerAdmin.cs:1705

## isFile
- scripts: stock 4, dynamix 24, installs 4, community 84; calls: stock 10, dynamix 84, installs 12, community 318
- args: 1: stock 10, dynamix 84, installs 12, community 318
  - arg 1: `"patch.vol"` 43, `"Missions.vol"` 37, `$CmdLineServerPrefs` 37, `"dbstarsiege.ilc"` 33, `"rbstarsiege.ilc"` 33 ... 63 other values
  - [stock] `isFile($CmdLineServerPrefs)` console.cs:200
  - [stock] `isFile("tempAddrBook.cs")` stdlib.cs:326
  - [dynamix] `isFile("defaultPrefs.cs")` scripts/autoexec.cs:5
  - [installs] `isFile("dbstarsiege.ilc")` console.cs:86
  - [community] `isFile(".\\mods\\scriptGL\\ScriptGL_reticle.zip")` Nova_OpenGL.cs:1255
  - [community] `isFile("mods\\" @ $modloader::mod[%mod,fileName])` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:328

## isFullscreenMode
- scripts: community 7; calls: community 7
- args: 1: community 7
  - arg 1: `simcanvas` 7
  - [community] `isFullscreenMode(simcanvas)` Nova_OpenGL.cs:523

## isGfxDriver
- scripts: community 15; calls: community 20
- args: 2: community 20
  - arg 1: `simcanvas` 19, `MainWindow` 1
  - arg 2: `Glide` 14, `OpenGL` 5, `"Glide"` 1
  - [community] `isGfxDriver(MainWindow, "Glide")` dbshow/show2.cs:255
  - [community] `isGfxDriver(simcanvas,OpenGL)` Nova_start.cs:84

## isGroupDestroyed
- scripts: stock 17, dynamix 40, community 221; calls: stock 80, dynamix 143, community 1437
- args: 1: stock 80, dynamix 143, community 1437
  - arg 1: `%playerVeh` 485, `"MissionGroup/squad1"` 62, `"MissionGroup/squad2"` 62, `"MissionGroup/squad3"` 62, `"MissionGroup/squad4"` 62 ... 205 other values
  - [stock] `isGroupDestroyed(myGetObjectId("MissionGroup/RebelEvac"))` campaign/Human/HA5.cs:289
  - [stock] `isGroupDestroyed("MissionGroup/CybridLandingZone/ComTower")` campaign/Human/hd2.cs:316
  - [dynamix] `isGroupDestroyed("MissionGroup/Artillery/Artillery"@%who)` campaign/Human/HA5.cs:355
  - [community] `isGroupDestroyed("MissionGroup/DestroyObjective/Cache2")` CA1.cs:208
  - [community] `isGroupDestroyed("MissionGroup/Alliance/Command/trail1")` campaign/post-prometheus/ab6.cs:736

## isMember
- scripts: community 59; calls: community 133
- args: 1: community 1; 2: community 132
  - arg 1: `$base` 28, `$reserve` 16, `$impPatrol1` 14, `$impPatrol2` 13, `$cybridA` 7 ... 11 other values
  - arg 2: `%this` 88, `%destroyed` 28, `%attacked` 9, `(getNextObject(%id, %object))` 6, `GetNextObject(625,$ParentObject)` 1
  - [community] `IsMember(625,GetNextObject(625,$ParentObject))` VirtualHud.cs:67
  - [community] `isMember(%id,(getNextObject(%id, %object)))` Nova_LibExt.cs:965

## isMultiplayer
- scripts: stock 1, dynamix 2, installs 2, community 4; calls: stock 4, dynamix 2, installs 8, community 16
- args: 0: stock 4, dynamix 2, installs 8, community 16
  - [stock] `isMultiplayer()` missionStdLib.cs:796

## isObject
- scripts: stock 3, dynamix 8, installs 6, community 89; calls: stock 5, dynamix 12, installs 10, community 1378
- args: 1: stock 5, dynamix 12, installs 10, community 1378
  - arg 1: `playGUI` 149, `waitroomGUI` 114, `editorGUI` 104, `mapviewGUI` 92, `%id` 80 ... 137 other values
  - [stock] `isObject(serverDelegate)` Server.cs:50
  - [stock] `isObject($ME::camera)` editor.cs:478
  - [dynamix] `isObject(EditorGui)` editor.cs:484
  - [community] `isObject("ModloaderDatabase\\serverMod" @ modIndex)` Nova_NetLib.cs:3773
  - [community] `isObject("NamedGuiSet\\CampaignFaceOverrideBox")` Nova_LibExt.cs:1177

## isSafe
- scripts: stock 25, dynamix 49, community 16; calls: stock 53, dynamix 93, community 38
- args: 2: dynamix 1; 3: stock 52, dynamix 89, community 37; 4: stock 1, dynamix 3, community 1
  - arg 1: `*IDSTR_TEAM_YELLOW` 166, `*IDSTR_TEAM_RED` 17, `"MissionGroup/pickupSite/dropShip1"` 1
  - arg 2: `$playerId` 54, `getObjectId($nav1)` 20, `$playerNum.id` 15, `getObjectId($navAlpha)` 12, `$missionObject.playerId` 11 ... 25 other values
  - arg 3: `1000` 44, `600` 13, `800` 13, `$missionObject.dist_safeDistance` 12, `1500` 11 ... 19 other values
  - arg 4: `true` 5
  - [stock] `isSafe(*IDSTR_TEAM_RED, getObjectId($nav1), 350)` campaign/Cybrid (Advanced)/CD4.cs:220
  - [stock] `isSafe(*IDSTR_TEAM_YELLOW, $playerNum.id, 1200)` campaign/Human/HA0.cs:220
  - [dynamix] `IsSafe(*IDSTR_TEAM_YELLOW, $playerId, 1000, true)` campaign/Cybride/CA4.cs:173
  - [community] `isSafe(*IDSTR_TEAM_YELLOW, $navCybrids, 1500)` campaign/post-prometheus/ab6.cs:1612
  - [community] `isSafe(*IDSTR_TEAM_YELLOW, getObjectId($nav1), 1000)` ca0.cs:377

## isShutdown
- scripts: stock 4, dynamix 11, installs 2, community 131; calls: stock 9, dynamix 18, installs 4, community 357
- args: 1: stock 9, dynamix 18, installs 4, community 357
  - arg 1: `%object` 196, `%vehicleId` 139, `%vehicle` 24, `%veh` 9, `%id` 7 ... 5 other values
  - [stock] `isShutdown(%object)` missionStdLib.cs:1078
  - [community] `isshutdown(%vehicleId)` C&D Deepest Darkness.cs:2620 (Gen. Raven [M.I.B.])
  - [community] `isShutdown($Sim::Veh)` Campaign/Traces/TA3.cs:195 (SoMeOnE)

## joinServer
- scripts: community 4; calls: community 4
- args: 2: community 4
  - arg 1: `$client::connectTo` 4
  - arg 2: `$client::Password` 2, `$client::password` 2
  - [community] `joinServer($client::connectTo,$client::Password)` quickchat.cs:2832

## killChannel
- scripts: stock 16, dynamix 38, community 21; calls: stock 36, dynamix 86, community 48
- args: 1: stock 36, dynamix 86, community 48
  - arg 1: `%this` 32, `%destroyee` 24, `$EvacChannel` 14, `$cnlChannel` 14, `200` 10 ... 18 other values
  - [stock] `killChannel(getObjectId( $prometheus ))` campaign/Human/HE3.cs:409
  - [stock] `killChannel($convoyChannel)` campaign/Human/HB4.CS:226
  - [dynamix] `killChannel(getObjectId( $caanon ))` campaign/Human/HE3.cs:196
  - [community] `killChannel($caravanChannel)` MTC MP1/MTC_Into_Thick_Air.cs:423
  - [community] `killChannel($EvacChannel)` maps/starsiege/multiplayer/h_rescue.cs:829

## lightTerrain
- scripts: stock 1, dynamix 8, installs 2, community 5; calls: stock 1, dynamix 8, installs 2, community 5
- args: 1: stock 1, dynamix 8, installs 2, community 5
  - arg 1: `"Terrain"` 15, `Terrain` 1
  - [stock] `lightTerrain("Terrain")` stdlib.cs:251
  - [community] `lightTerrain(Terrain)` stdlib.cs:324

## listDevices
- scripts: community 7; calls: community 7
- args: 0: community 7
  - [community] `listDevices()` Nova_start.cs:206

## loadExplosionTables
- scripts: stock 1, dynamix 9, installs 1, community 24; calls: stock 1, dynamix 9, installs 1, community 26
- args: 0: stock 1, dynamix 9, installs 1, community 26
  - [stock] `loadExplosionTables()` console.cs:174

## loadMissionSoundVolume
- scripts: stock 1, dynamix 6, installs 2, community 4; calls: stock 1, dynamix 6, installs 2, community 4
- args: 0: stock 1, dynamix 6, installs 2, community 4
  - [stock] `loadMissionSoundVolume()` stdlib.cs:181

## loadObject
- scripts: stock 1, dynamix 8, installs 4, community 139; calls: stock 1, dynamix 8, installs 4, community 628
- args: 1: community 1; 2: stock 1, dynamix 8, installs 4, community 627
  - arg 1: `"Veh"` 52, `%name` 41, `getObjectName(%object)` 41, `"ghost"` 38, `"Arena Prop"` 19 ... 75 other values
  - arg 2: `"copyObject.tmp"` 78, `"CopyObject2.tmp"` 20, `"ghostgoad1.gse"` 15, `"ghostgoad2.gse"` 15, `$server::MissionFileName` 14 ... 171 other values
  - [stock] `loadObject("MissionGroup", $server::MissionFileName)` stdlib.cs:183
  - [dynamix] `loadObject("MissionGroup", strcat(%path, strcat("\\", strcat( %mission, ".mis" ))))` STARSIEG/SCRIPTS/STDLIB.CS:103
  - [installs] `LoadObject($ObjectName,ObjectTmp)` editor.cs:163
  - [community] `loadObject(getObjectName(%object), "copyObject.tmp")` SS_Golf.cs:124 (Com. Sentinal [M.I.B.])
  - [community] `loadObject(%name @ "_footer", "label_footer.object")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:1914

## localMessageBox
- scripts: community 30; calls: community 143
- args: 1: community 143
  - arg 1: `*IDSTR_NOVA_MODE_INGAME_ERR` 14, `*IDSTR_NOVA_UPSCALED_OPENGL_RELOAD_NOT..` 14, `"---- VEHICLE ID CONFLICTS ----\n\nThe..` 8, `"Modloader is unable to locate this mo..` 8, `"Modloader was unable to find the foll..` 8 ... 34 other values
  - [community] `localMessageBox(*IDSTR_NOVA_UPSCALED_OPENGL_RELOAD_NOTIFY)` Nova_OpenGL.cs:274
  - [community] `localMessageBox("QC Additions: SayHi: Alt + Z,X (9/17)")` quickchat.cs:2811

## localNavIgnoreObject
- scripts: stock 1, dynamix 1; calls: stock 2, dynamix 2
- args: 1: stock 2, dynamix 2
  - arg 1: `$bigZedShape` 2, `$hut` 2
  - [stock] `localNavIgnoreObject($bigZedShape)` campaign/Human/HE3.cs:489
  - [dynamix] `localNavIgnoreObject($hut)` campaign/Menschen/HE3.cs:490

## lockUserInput
- scripts: stock 2, dynamix 2, community 5; calls: stock 4, dynamix 4, community 16
- args: 1: stock 4, dynamix 4, community 16
  - arg 1: `false` 12, `true` 11, `ture` 1
  - [stock] `lockUserInput(false)` campaign/Human/HE1.cs:919
  - [stock] `lockUserInput(true)` campaign/Cybrid (Advanced)/ca0.cs:247
  - [community] `lockUserInput(ture)` Campaign/Traces/TA0.cs:343 (SoMeOnE)

## lockWindowSize
- scripts: community 8; calls: community 8
- args: 0: community 7; 1: community 1
  - arg 1: `simcanvas` 1
  - [community] `lockwindowsize(simcanvas)` Loadpal.cs:5
  - [community] `lockWindowSize()` Nova_OpenGL.cs:526

## LS::addCommand
- scripts: stock 1, installs 2, community 5; calls: stock 55, installs 110, community 300
- args: 1: stock 55, installs 110, community 300
  - arg 1: `"normalize 0 600"` 52, `"seed " @ %seed` 49, `"smooth 0.005 5"` 44, `"clamp 1 0"` 38, `"clamp 2 2"` 38 ... 21 other values
  - [stock] `LS::addCommand("normalize 0 100")` terrains.cs:50
  - [installs] `LS::addCommand("normalize 0 600")` terrains.cs:63
  - [community] `LS::addCommand("load heightmap.bmp")` terrains.cs:192
  - [community] `LS::addCommand("normalize 250 750")` Starsiege Tools 4/Files - CS/terrains.cs:136

## LS::addRule
- scripts: dynamix 10, installs 10, community 1; calls: dynamix 41, installs 41, community 1
- args: 13: dynamix 41, installs 41, community 1
  - arg 1: `G` 21, `D` 14, `S` 12, `R` 10, `F` 6 ... 8 other values
  - arg 2: `0.0` 63, `150.0` 6, `100.0` 4, `200.0` 4, `400.0` 2 ... 2 other values
  - arg 3: `600.0` 61, `150.0` 6, `3000.0` 4, `000.0` 2, `100.0` 2 ... 4 other values
  - arg 4: `300.0` 16, `50.0` 11, `100.0` 8, `400.0` 8, `10.0` 6 ... 12 other values
  - arg 5: `0.50` 45, `0.60` 10, `0.30` 6, `0.40` 6, `0.70` 4 ... 5 other values
  - arg 6: `0.30` 32, `0.20` 24, `0.50` 14, `-1` 4, `0.25` 3 ... 3 other values
  - arg 7: `0` 67, `1` 16
  - arg 8: `0.00` 29, `0.01` 8, `0.05` 8, `0.20` 8, `0.35` 8 ... 8 other values
  - [dynamix] `LS::addRule(P, 0.0, 3000.0, 1500.0, 1.00,-1,0, 0, 4, 2, 1.0, -1, 0)` pluto.terrain.cs:27
  - [installs] `LS::addRule(T, 0.0, 3000.0, 1500.0, 1.00,-1,0, 0, 4, 2, 1.0, -1, 0)` pluto.terrain.cs:27
  - [community] `LS::addRule(G, 0.0, 600.0, 50.0, 0.50,0.25,0,0.00, 3.00, 0.05, 0.50,0.50, 0)` vr.terrain.cs:18

## LS::addTerrainTexture
- scripts: dynamix 10, installs 10, community 1; calls: dynamix 519, installs 519, community 9
- args: 7: dynamix 519, installs 519, community 9
  - arg 1: `"mercury.pave_landg.bmp"` 4, `"desert.DDDD.bmp"` 2, `"desert.DDDD2.bmp"` 2, `"desert.DDDD3.bmp"` 2, `"desert.DDDD4.bmp"` 2 ... 522 other values
  - arg 2: `SSSS` 224, `GGGG` 141, `DDDD` 106, `FFFF` 80, `RRRR` 46 ... 81 other values
  - arg 3: `$FALL` 558, `$FNONE` 300, `$FP|$FX|$FY|$FXY` 124, `$FP|FY` 56, `$FP|$FR|$FXY|$FXYR` 9
  - arg 4: `0` 367, `50` 296, `30` 38, `35` 34, `2` 30 ... 36 other values
  - arg 5: `$TERRAIN_EUROPA | $TS3_PackedEarthType` 136, `$TERRAIN_VENUS | $TS3_PackedEarthType` 104, `$TERRAIN_MARS | $TS3_PackedEarthType` 84, `$TERRAIN_MOON | $TS3_PackedEarthType` 82, `$TERRAIN_PLUTO | $TS3_PackedEarthType` 82 ... 17 other values
  - arg 6: `0.5` 1047
  - arg 7: `1.0` 1047
  - [dynamix] `LS::addTerrainTexture("ice.FFFF.bmp", FFFF, $FALL, 35, $TERRAIN_ICE | $TS3_IceType, 0.5, 1.0)` ice.terrain.cs:46
  - [installs] `LS::addTerrainTexture("ice.RRRR4.bmp", RRRR, $FALL, 8, $TERRAIN_ICE | $TS3_IceType, 0.5, 1.0)` ice.terrain.cs:55
  - [community] `LS::addTerrainTexture("vr.bbbb.BMP", GGGG, $FP|$FR|$FXY|$FXYR, 0, $TERRAIN_VR | $TS3_PackedEarthType, 0.5, 1.0)` vr.terrain.cs:32

## LS::addTerrainType
- scripts: dynamix 10, installs 10, community 1; calls: dynamix 38, installs 38, community 1
- args: 2: dynamix 38, installs 38, community 1
  - arg 1: `G` 17, `D` 14, `R` 10, `S` 10, `C` 6 ... 8 other values
  - arg 2: `"1 - Flat with craters"` 4, `" 1 FLAT ICE"` 2, `" 2 CREVASSES"` 2, `" 3 DARKER"` 2, `" 4 SMOOTH ICE, BUBBLES"` 2 ... 33 other values
  - [dynamix] `LS::addTerrainType(F, "2 - Omnidirectional Snow")` ice.terrain.cs:11
  - [installs] `LS::addTerrainType(R, "2 - Uneven with craters")` moon.terrain.cs:11
  - [community] `LS::addTerrainType(G, "1 - Green Floor")` vr.terrain.cs:10

## LS::ApplyLandScape
- scripts: stock 2, dynamix 3, installs 4, community 4; calls: stock 2, dynamix 3, installs 4, community 4
- args: 0: stock 2, dynamix 3, installs 4, community 4
  - [stock] `LS::ApplyLandscape()` newMission.cs:137

## LS::ApplyTextures
- scripts: stock 2, dynamix 3, installs 4, community 4; calls: stock 2, dynamix 3, installs 4, community 4
- args: 0: stock 2, dynamix 3, installs 4, community 4
  - [stock] `LS::ApplyTextures()` newMission.cs:138

## LS::Create
- scripts: stock 1, dynamix 1, installs 2, community 2; calls: stock 1, dynamix 1, installs 2, community 2
- args: 0: stock 1, dynamix 1, installs 2, community 2
  - [stock] `LS::Create()` newMission.cs:126

## LS::createGridFile
- scripts: dynamix 10, installs 10, community 1; calls: dynamix 10, installs 10, community 1
- args: 2: dynamix 10, installs 10, community 1
  - arg 1: `"Desert.grid.dat"` 2, `"Europa.grid.dat"` 2, `"Ice.grid.dat"` 2, `"Mars.grid.dat"` 2, `"Mercury.grid.dat"` 2 ... 6 other values
  - arg 2: `"Desert.terrain.dml"` 2, `"Europa.terrain.dml"` 2, `"Ice.terrain.dml"` 2, `"Mars.terrain.dml"` 2, `"Mercury.terrain.dml"` 2 ... 6 other values
  - [dynamix] `LS::createGridFile("Desert.grid.dat", "Desert.terrain.dml")` desert.terrain.cs:78
  - [installs] `LS::createGridFile("Mercury.grid.dat", "Mercury.terrain.dml")` mercury.terrain.cs:80
  - [community] `LS::createGridFile("VR.grid.dat", "VR.terrain.dml")` vr.terrain.cs:38

## LS::Editor
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `simCanvas` 7
  - [stock] `LS::Editor(simCanvas)` editor.cs:536

## LS::flushCommands
- scripts: stock 2, dynamix 3, installs 4, community 4; calls: stock 2, dynamix 3, installs 4, community 4
- args: 0: stock 2, dynamix 3, installs 4, community 4
  - [stock] `LS::flushCommands()` newMission.cs:127

## LS::flushRules
- scripts: dynamix 10, installs 10, community 1; calls: dynamix 10, installs 10, community 1
- args: 0: dynamix 10, installs 10, community 1
  - [dynamix] `LS::flushRules()` desert.terrain.cs:19

## LS::flushTextures
- scripts: dynamix 10, installs 10, community 1; calls: dynamix 10, installs 10, community 1
- args: 0: dynamix 10, installs 10, community 1
  - [dynamix] `LS::flushTextures()` desert.terrain.cs:8

## LS::flushTypes
- scripts: installs 10, community 1; calls: installs 10, community 1
- args: 0: installs 10, community 1
  - [installs] `LS::flushTypes()` mercury.terrain.cs:8

## LS::parseCommands
- scripts: stock 2, dynamix 3, installs 4, community 4; calls: stock 2, dynamix 3, installs 4, community 4
- args: 0: stock 2, dynamix 3, installs 4, community 4
  - [stock] `LS::parseCommands()` newMission.cs:136

## LS::Textures
- scripts: stock 1, dynamix 1, installs 2, community 2; calls: stock 1, dynamix 1, installs 2, community 2
- args: 2: stock 1, dynamix 1, installs 2, community 2
  - arg 1: `%dmlName` 6
  - arg 2: `%gridName` 6
  - [stock] `LS::Textures(%dmlName, %gridName)` newMission.cs:135

## ME::CameraToObject
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::CameraToObject()` editor.cs:43

## ME::CopySelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::CopySelection()` editor.cs:554

## ME::Create
- scripts: stock 1, installs 2, community 1; calls: stock 1, installs 2, community 1
- args: 1: stock 1, installs 2, community 1
  - arg 1: `simCanvas` 4
  - [stock] `ME::Create(simCanvas)` med.cs:4

## ME::CreateObject
- scripts: community 1; calls: community 1
- args: 4: community 1
  - arg 1: `Volume` 1
  - arg 2: `SimVolume` 1
  - arg 3: `%name` 1
  - arg 4: `true` 1
  - [community] `ME::CreateObject(Volume, SimVolume, %name, true)` RegisterObjects.cs:1117

## ME::CutSelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::CutSelection()` editor.cs:560

## ME::DeleteSelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::DeleteSelection()` editor.cs:546

## ME::DropSelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::DropSelection()` editor.cs:574

## ME::DuplicateSelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::DuplicateSelection()` editor.cs:582

## ME::GetConsoleOptions
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 3, dynamix 6, installs 6, community 6
- args: 0: stock 3, dynamix 6, installs 6, community 6
  - [stock] `ME::GetConsoleOptions()` editor.cs:201

## ME::ObjectToCamera
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::ObjectToCamera()` editor.cs:38

## ME::ObjectToSC
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::ObjectToSC()` editor.cs:48

## ME::onSelected
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 2: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%world` 7
  - arg 2: `%obj` 7
  - [stock] `ME::onSelected(%world, %obj)` editor.cs:145

## ME::onSelectionCleared
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::onSelectionCleared()` editor.cs:123

## ME::onUnselected
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 2: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%world` 7
  - arg 2: `%obj` 7
  - [stock] `ME::onUnselected(%world, %obj)` editor.cs:115

## ME::onUseTerrainGrid
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::onUseTerrainGrid()` editor.cs:179

## ME::PasteSelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::PasteSelection()` editor.cs:568

## ME::Redo
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::Redo()` editor.cs:598

## ME::SetDefaultPlaceMask
- scripts: stock 1, installs 2, community 1; calls: stock 1, installs 2, community 1
- args: 1: stock 1, installs 2, community 1
  - arg 1: `$ME::SimTerrain | $ME::SimInteriorObject` 4
  - [stock] `ME::SetDefaultPlaceMask($ME::SimTerrain | $ME::SimInteriorObject)` med.cs:37

## ME::SetGrabMask
- scripts: stock 1, installs 2, community 1; calls: stock 1, installs 2, community 1
- args: 1: stock 1, installs 2, community 1
  - arg 1: `~( $ME::SimTerrain | $ME::SimContainer..` 4
  - [stock] `ME::SetGrabMask(~( $ME::SimTerrain | $ME::SimContainerObject | $ME::SimDefaultObject ))` med.cs:34

## ME::Undo
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `ME::Undo()` editor.cs:590

## messageBox
- scripts: stock 5, dynamix 13, installs 9, community 577; calls: stock 6, dynamix 15, installs 18, community 1759
- args: 2: stock 6, dynamix 15, installs 18, community 1759
  - arg 1: `0` 532, `%player` 484, `%vehicleId` 257, `"Everybody"` 160, `%person` 63 ... 18 other values
  - arg 2: `"Mission Failed"` 141, `"This server is equipped with an anti-..` 127, `%txt` 121, `"Mission Completed, " @ %howmany @ " o..` 88, `"At least 2 players must be in the ser..` 66 ... 355 other values
  - [stock] `messageBox(%player, *IDMULT_CHAT_TEAM_KILL_WARN)` multiplayerStdLib.cs:220
  - [stock] `messageBox(0, %winMessage)` CTFstdLib.cs:422
  - [dynamix] `messageBox(%curPlayerNum, strcat("GAME OVER! \n", %Team, " won the game!"))` multiplayer/CTFstdLib.cs:279
  - [installs] `messageBox(0, %txt)` WAR_Improved_Martian_Standoff.cs:682
  - [community] `messageBox(%player, "WARNING: Mine Field detected!")` maps/Mars_Base.cs:77 (Some1 and pD!)
  - [community] `messagebox(%vehicleId,"óÂò = ][ónè~Ancient~ónè][")` starsparkle2/Gladiator_a][u_Mars_Systems.cs:374

## messageCanvasDevice
- scripts: stock 1, dynamix 9, installs 1, community 32; calls: stock 1, dynamix 9, installs 1, community 58
- args: 2: community 32; 3: stock 1, dynamix 9, installs 1, community 26
  - arg 1: `simcanvas` 69
  - arg 2: `enableCacheNoise` 37, `flushCache` 32
  - arg 3: `0.13` 30, `0` 7
  - [stock] `messageCanvasDevice(simCanvas, enableCacheNoise, 0.13)` console.cs:184
  - [community] `messageCanvasDevice(simcanvas, enableCacheNoise, 0)` Nova_OpenGL.cs:1251
  - [community] `messageCanvasDevice(simcanvas, flushCache)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:274

## MissionBriefFlush
- scripts: stock 1, dynamix 8, installs 2, community 4; calls: stock 1, dynamix 8, installs 2, community 4
- args: 0: stock 1, dynamix 8, installs 2, community 4
  - [stock] `MissionBriefFlush()` stdlib.cs:298

## MissionCreateObject
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 4: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `Volume` 7
  - arg 2: `SimVolume` 7
  - arg 3: `%name` 7
  - arg 4: `true` 7
  - [stock] `MissionCreateObject(Volume, SimVolume, %name, true)` editor.cs:58

## missionEndConditionMet
- scripts: stock 3, dynamix 12, installs 9, community 388; calls: stock 4, dynamix 12, installs 18, community 806
- args: 0: stock 4, dynamix 12, installs 18, community 806
  - [stock] `missionEndConditionMet()` CTFstdLib.cs:428

## missionLoadObjectPersist
- scripts: stock 1, dynamix 8, installs 2, community 4; calls: stock 1, dynamix 8, installs 2, community 4
- args: 2: stock 1, dynamix 8, installs 2, community 4
  - arg 1: `%objParentName` 15
  - arg 2: `%fileName` 15
  - [stock] `missionLoadObjectPersist(%objParentName, %fileName)` stdlib.cs:220

## MissionObjectList::AddDisplayGroup
- scripts: stock 1, dynamix 2, installs 2, community 3; calls: stock 2, dynamix 4, installs 4, community 7
- args: 2: stock 2, dynamix 4, installs 4, community 7
  - arg 1: `1` 15, `2` 2
  - arg 2: `"MissionCleanup"` 7, `"MissionGroup"` 7, `0` 3
  - [stock] `MissionObjectList::AddDisplayGroup(1, "MissionCleanup")` editor.cs:497
  - [dynamix] `MissionObjectList::AddDisplayGroup(1, "MissionGroup")` editor.cs:496
  - [community] `MissionObjectList::AddDisplayGroup(1, 0)` GameInspector.cs:117

## MissionObjectList::Apply
- scripts: stock 1, dynamix 2, installs 2, community 10; calls: stock 1, dynamix 2, installs 2, community 10
- args: 0: stock 1, dynamix 2, installs 2, community 10
  - [stock] `MissionObjectList::Apply()` editor.cs:150

## MissionObjectList::ClearDisplayGroups
- scripts: stock 2, dynamix 3, installs 4, community 6; calls: stock 2, dynamix 3, installs 4, community 8
- args: 0: stock 2, dynamix 3, installs 4, community 8
  - [stock] `MissionObjectList::ClearDisplayGroups()` newMission.cs:75

## MissionObjectList::Inspect
- scripts: stock 1, dynamix 2, installs 2, community 10; calls: stock 4, dynamix 8, installs 10, community 39
- args: 2: stock 4, dynamix 8, installs 10, community 39
  - arg 1: `1` 26, `$ME::InspectWorld` 17, `%env` 12, `2` 4, `$CI::InspectWorld` 1 ... 1 other values
  - arg 2: `-1` 23, `%id` 12, `$ME::InspectObject` 10, `%obj` 8, `8` 6 ... 2 other values
  - [stock] `MissionObjectList::Inspect($ME::InspectWorld, $ME::InspectObject)` editor.cs:165
  - [dynamix] `MissionObjectList::Inspect($ME::InspectWorld, %obj)` editor.cs:132
  - [installs] `MissionObjectList::Inspect(1, -1)` editor.cs:111
  - [community] `MissionObjectList::Inspect($CI::InspectWorld, %obj)` GameInspector.cs:17
  - [community] `MissionObjectList::Inspect(0,%nextObject)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1472

## MissionObjectList::SetSelMode
- scripts: stock 1, dynamix 2, installs 2, community 3; calls: stock 1, dynamix 2, installs 2, community 4
- args: 1: stock 1, dynamix 2, installs 2, community 4
  - arg 1: `1` 8, `2` 1
  - [stock] `MissionObjectList::SetSelMode(1)` editor.cs:498
  - [community] `MissionObjectList::SetSelMode(2)` GameInspector.cs:127

## missionObjStatus
- scripts: stock 3, dynamix 6, community 1; calls: stock 6, dynamix 6, community 1
- args: 0: stock 6, dynamix 6, community 1
  - [stock] `missionObjStatus()` campaign/Human/HA5.cs:404

## MissionRegObject
- scripts: stock 1, dynamix 7, installs 1, community 3; calls: stock 577, dynamix 3539, installs 577, community 1528
- args: 1: stock 4, dynamix 23, installs 4, community 12; 2: stock 39, dynamix 225, installs 39, community 106; 5: stock 18, dynamix 126, installs 18, community 54; 6: stock 292, dynamix 1723, installs 292, community 740; 7: stock 221, dynamix 1421, installs 221, community 607; 9: stock 2, dynamix 14, installs 2, community 6; 16: stock 1, dynamix 7, installs 1, community 3
  - arg 1: `"Mars Interior Shapes"` 439, `"Moon Shapes"` 418, `Turrets` 412, `"Desert Shapes"` 398, `"Venus Shapes"` 341 ... 30 other values
  - arg 2: `separator` 253, `$separator` 156, `"Landing Pad (ZED)"` 60, `"Ammo (ZED)"` 36, `"Heal (ZED)"` 36 ... 577 other values
  - arg 3: `MissionCreateObject` 5769
  - arg 4: `Herc` 356, `Tank` 229, `Drone` 162, `Flyer` 114, `Turret_H_M_LS` 48 ... 449 other values
  - arg 5: `StaticShape` 2568, `StaticInterior` 1718, `Tank` 391, `Turret` 370, `Herc` 356 ... 21 other values
  - arg 6: `true` 2065, `false` 405, `1` 48, `"hTroophouseE.dis"` 24, `"hammo2a.dis"` 24 ... 271 other values
  - arg 7: `0` 36, `"xMonument.dts"` 24, `"cBomberbay.dts"` 12, `"cComm.dts"` 12, `"cGenerator.dts"` 12 ... 230 other values
  - arg 8: `0` 24, `30` 12
  - [stock] `MissionRegObject("Mars Interior Shapes", $separator)` winMissionEditor.cs:497
  - [dynamix] `MissionRegObject("Mars Interior Shapes", separator)` scripts/RegisterObjects.cs:407
  - [installs] `MissionRegObject("Multiplayer Shapes", $separator)` winmissioneditor.cs:768
  - [community] `MissionRegObject(Environment, Sky, MissionCreateObject, sky, SimSky)` sspw_mods/Krystal_Mod/winMissionEditor.cs:119
  - [community] `MissionRegObject("Temperate Shapes", $separator)` scripts/scripts.vol/winMissionEditor.cs:592

## MissionRegTerrain
- scripts: stock 1, dynamix 7, installs 1, community 3; calls: stock 30, dynamix 210, installs 30, community 90
- args: 5: stock 30, dynamix 210, installs 30, community 90
  - arg 1: `Desert` 36, `Europa` 36, `Ice` 36, `Mars` 36, `Mercury` 36 ... 5 other values
  - arg 2: `Day` 120, `Dusk` 120, `Night` 120
  - arg 3: `newMission` 360
  - arg 4: `Desert` 36, `Europa` 36, `Ice` 36, `Mars` 36, `Mercury` 36 ... 5 other values
  - arg 5: `"Europa.d.ppl"` 12, `"Europa.n.ppl"` 12, `"Europa.t.ppl"` 12, `"Ice.d.ppl"` 12, `"Ice.n.ppl"` 12 ... 25 other values
  - [stock] `MissionRegTerrain(Ice, Night, newMission, Ice, "Ice.n.ppl")` winMissionEditor.cs:82
  - [dynamix] `MissionRegTerrain(Ice, Dusk, newMission, Ice, "Ice.t.ppl")` scripts/RegisterObjects.cs:675
  - [installs] `MissionRegTerrain(Mars, Day, newMission, Mars, "Mars.d.ppl")` winmissioneditor.cs:83
  - [community] `MissionRegTerrain(Moon, Day, newMission, Moon, "Moon.d.ppl")` sspw_mods/Krystal_Mod/winMissionEditor.cs:89
  - [community] `MissionRegTerrain(Ice, Day, newMission, Ice, "Ice.d.ppl")` RegisterObjects.cs:510

## MissionRegType
- scripts: stock 1, dynamix 7, installs 1, community 3; calls: stock 5, dynamix 35, installs 5, community 15
- args: 2: stock 5, dynamix 35, installs 5, community 15
  - arg 1: `BuildingObjectType` 12, `SimMarkerObjectType` 12, `SimMissionObjectType` 12, `SimTriggerObjectType` 12, `SimVehicleObjectType` 12
  - arg 2: `10` 24, `11` 12, `12` 12, `4` 12
  - [stock] `MissionRegType(SimTriggerObjectType, 11)` winMissionEditor.cs:42
  - [dynamix] `MissionRegType(SimVehicleObjectType, 12)` scripts/RegisterObjects.cs:44
  - [installs] `MissionRegType(SimMissionObjectType, 4)` winmissioneditor.cs:40
  - [community] `MissionRegType(SimMarkerObjectType, 10)` sspw_mods/Krystal_Mod/winMissionEditor.cs:41
  - [community] `MissionRegType(BuildingObjectType, 10)` RegisterObjects.cs:43

## missionSaveObjectPersist
- scripts: stock 1, dynamix 8, installs 2, community 4; calls: stock 1, dynamix 8, installs 2, community 4
- args: 2: stock 1, dynamix 8, installs 2, community 4
  - arg 1: `%objName` 15
  - arg 2: `%fileName` 15
  - [stock] `missionSaveObjectPersist(%objName, %fileName)` stdlib.cs:211

## missionSetAutoSaveInterval
- scripts: dynamix 7; calls: dynamix 7
- args: 1: dynamix 7
  - arg 1: `0` 7
  - [dynamix] `missionSetAutoSaveInterval(0)` scripts/stdlib.cs:257

## missionSetAutoSaveName
- scripts: dynamix 7; calls: dynamix 7
- args: 1: dynamix 7
  - arg 1: `"AUTO." @ $missionName @ ".mis"` 7
  - [dynamix] `missionSetAutoSaveName("AUTO." @ $missionName @ ".mis")` scripts/stdlib.cs:258

## mountInfo1
- scripts: stock 1, dynamix 5, installs 2, community 19; calls: stock 27, dynamix 129, installs 54, community 493; **also defined as a script function in the corpus**
- args: 6: community 29; 7: stock 27, dynamix 129, installs 54, community 464
  - arg 1: `IDMNT_LIFE` 25, `IDMNT_TBST` 25, `IDMNT_AGRV` 24, `IDMNT_CLK1` 24, `IDMNT_CLK2` 24 ... 96 other values
  - arg 2: `IDMNT_LIFE_L` 25, `IDMNT_TBST_L` 25, `IDMNT_AGRV_L` 24, `IDMNT_CLK1_L` 24, `IDMNT_CLK2_L` 24 ... 97 other values
  - arg 3: `"cuttlefishCloak_S.bmp"` 29, `"angellife_S.bmp"` 28, `"shieldModulater_S.bmp"` 28, `"agravGen_S.bmp"` 27, `"battery_S.bmp"` 27 ... 43 other values
  - arg 4: `"cuttlefishCloak_SD.bmp"` 29, `"angellife_SD.bmp"` 28, `"shieldModulater_SD.bmp"` 28, `"agravGen_SD.bmp"` 27, `"battery_SD.bmp"` 27 ... 43 other values
  - arg 5: `"shieldModulater_L.bmp"` 28, `"agravGen_L.bmp"` 27, `"battery_L.bmp"` 27, `"cuttlefishCloak_L.bmp"` 27, `"hu_computerM_L.BMP"` 27 ... 51 other values
  - arg 6: `"shieldModulater_LD.bmp"` 28, `"agravGen_LD.bmp"` 27, `"battery_LD.bmp"` 27, `"cuttlefishCloak_LD.bmp"` 27, `"hu_computerM_LD.BMP"` 27 ... 51 other values
  - arg 7: `IDSPEC_LIFE` 24, `IDSPEC_TBST` 24, `IDSPEC_AGRV` 23, `IDSPEC_CAP` 23, `IDSPEC_CLK1` 23 ... 88 other values
  - [stock] `mountInfo1(IDWEA_EHUL, IDWDESC_EHUL, "EHUL_S.bmp", "EHUL_SD.bmp", "EHUL_L.bmp", "EHUL_LD.bmp", IDSPEC_EHUL)` datIntMounts.cs:336
  - [dynamix] `mountInfo1(IDMNT_LTAD, IDMNT_LTAD_L, "Ltads_S.bmp", "Ltads_SD.bmp", "Ltads_L.bmp", "Ltads_LD.bmp", IDSPEC_LTAD)` STARSIEG/SCRIPTS/DATINTMO.CS:227
  - [installs] `mountInfo1(IDMNT_AMMOPACK, IDMNT_AMMOPACK_L, "LGB_S.bmp", "LGB_SD.bmp", "LGB_L.bmp", "LGB_LD.bmp", IDSPEC_AMMOPACK)` datintmounts.cs:348
  - [community] `mountInfo1(IDMNT_LTAD, IDMNT_LTAD_L, "Ltads_S.bmp", "Ltads_SD.bmp", "Ltads_L.bmp", "Ltads_LD.bmp")` datIntMounts.cs:163
  - [community] `mountInfo1(IDMNT_FLR, IDMNT_FLR_L, "flares_S.bmp", "flares_SD.bmp", "flares_L.bmp", "flares_LD.bmp")` datHiddenEquipment_Modified.cs:45

## mountInfo2
- scripts: stock 1, dynamix 5, installs 2, community 19; calls: stock 27, dynamix 129, installs 54, community 495; **also defined as a script function in the corpus**
- args: 5: community 28; 6: stock 27, dynamix 129, installs 54, community 467
  - arg 1: `1` 257, `5` 103, `3` 94, `2` 76, `4` 74 ... 5 other values
  - arg 2: `A` 336, `H` 143, `C` 117, `X` 81, `100` 15 ... 13 other values
  - arg 3: `500` 59, `1000` 52, `150` 38, `750` 32, `400` 28 ... 72 other values
  - arg 4: `1.0` 187, `2.0` 112, `1.5` 60, `3.0` 54, `0.5` 43 ... 38 other values
  - arg 5: `S` 407, `M` 135, `L` 131, `100` 26, `X` 4 ... 2 other values
  - arg 6: `500` 462, `400` 44, `450` 39, `800` 28, `3000` 20 ... 21 other values
  - [stock] `mountInfo2(10 , X , 1250 , -5.0 , L , 500)` datIntMounts.cs:327
  - [dynamix] `mountInfo2(10 , X , 2000 , -5.0 , L , 500)` datIntMounts.cs:327
  - [installs] `mountInfo2(8 , X , 3000 , 6.0 , L , 3000)` datintmounts.cs:303
  - [community] `mountInfo2(10 , X , 1000 , 1.0 , S , 100000)` sspw_mods/xj9/DatIntMounts.cs:314
  - [community] `mountInfo2(10 , X , 25000 , -10.0 , X , 500)` datIntMountsDLord.cs:579

## net::kick
- scripts: stock 1, dynamix 4, installs 2, community 8; calls: stock 1, dynamix 4, installs 2, community 10
- args: 2: stock 1, dynamix 4, installs 2, community 10
  - arg 1: `%playerId` 11, `%player` 5, `$ThisHolder` 1
  - arg 2: `%reason` 12, `%reason @ " - Permanent Ban."` 2, `%reason @ " - Temporary Ban for " @ $d..` 2, `"SERVER: Command to client check faile..` 1
  - [stock] `net::kick(%playerId, %reason)` stdlib.cs:339
  - [community] `net::kick(%player, %reason @ " - Permanent Ban.")` duelStdLib.cs:1275 (:e: Drake)
  - [community] `net::kick(%player, %reason)` RC_Rampage.cs:3087 (Gen. Raven [M.I.B.])

## newActionMap
- scripts: stock 10, dynamix 30, installs 5, community 50; calls: stock 11, dynamix 55, installs 7, community 110
- args: 1: stock 11, dynamix 55, installs 7, community 110
  - arg 1: `herc` 56, `cameraOrbit` 51, `gameActions` 51, `Camera` 16, `"editCamera.sae"` 6 ... 3 other values
  - [stock] `newActionMap("editCamera.sae")` move.cs:18
  - [stock] `newActionMap(CameraOrbit)` keyMaps/_tiltCamera.cs:7
  - [dynamix] `newActionMap(gameActions)` keyMaps/_defKeyboard.cs:145
  - [installs] `newActionMap(Camera)` easycamera.cs:4
  - [community] `newActionMap("SimGame.sae")` GameInspector.cs:3
  - [community] `newActionMap(quickChatMap)` quickChatMap.cs:2

## newAmplifier
- scripts: stock 1, dynamix 5, installs 2, community 16; calls: stock 1, dynamix 5, installs 2, community 18; **also defined as a script function in the corpus**
- args: 3: stock 1, dynamix 5, installs 2, community 18
  - arg 1: `850` 23, `851` 2, `946` 1
  - arg 2: `ShieldAmplifier` 26
  - arg 3: `1.25` 20, `2` 2, `1.5` 1, `1.50` 1, `1.75` 1 ... 1 other values
  - [stock] `newAmplifier(850 , ShieldAmplifier, 1.25)` datIntMounts.cs:212
  - [community] `newAmplifier(850 , ShieldAmplifier, 1.50)` X ModSet 1/datIntMounts.cs:211
  - [community] `newAmplifier(851 , ShieldAmplifier, 1.75)` sspw_mods/Krystal_Mod/datIntMounts.cs:293

## newArmor
- scripts: stock 1, dynamix 4, installs 2, community 14; calls: stock 6, dynamix 24, installs 12, community 117; **also defined as a script function in the corpus**
- args: 10: community 1; 11: stock 6, dynamix 24, installs 12, community 116
  - arg 1: `926` 20, `927` 20, `928` 20, `929` 20, `930` 20 ... 13 other values
  - arg 2: `Armor` 159
  - arg 3: `50` 47, `25` 41, `0` 23, `75` 19, `30` 4 ... 19 other values
  - arg 4: `50` 84, `25` 24, `100` 22, `0` 5, `15` 2 ... 18 other values
  - arg 5: `50` 76, `25` 30, `100` 21, `0` 7, `10` 2 ... 19 other values
  - arg 6: `1.00` 48, `0.90` 24, `1.50` 21, `1.20` 18, `1.10` 16 ... 14 other values
  - arg 7: `1.00` 80, `2.00` 16, `1.10` 14, `0.85` 7, `1` 7 ... 17 other values
  - arg 8: `1.00` 77, `0.70` 31, `1` 9, `0.90` 7, `0.85` 5 ... 15 other values
  - [stock] `newArmor(927 , Armor, 25 , 50 , 50 , 1.00 , 1.00 , 1.00 , 0.00 , 0 , 0)` datArmor.cs:28
  - [dynamix] `newArmor(929 , Armor, 0 , 50 , 50 , 0.90 , 3.00 , 1.00 , 0.00 , 0 , 0)` scripts/datArmor.cs:53
  - [installs] `newArmor(928 , Armor, 75 , 50 , 50 , 1.20 , 1.00 , 1.00 , 0.00 , 0 , 0)` datarmor.cs:39
  - [community] `newArmor(934, Armor, 100, 32, 44, 1, 1, 1, 0, 0, 0)` datComponentsTarazedi.cs:13
  - [community] `newArmor(928, Armor, 65, 35, 55, 1.5, 1, 1, 0, 0, 0)` 4101Armor.cs:31

## newBattery
- scripts: stock 1, dynamix 5, installs 2, community 16; calls: stock 1, dynamix 5, installs 2, community 20; **also defined as a script function in the corpus**
- args: 3: stock 1, dynamix 5, installs 2, community 20
  - arg 1: `865` 23, `866` 3, `867` 1, `947` 1
  - arg 2: `Battery` 28
  - arg 3: `1000` 15, `2000` 5, `500` 4, `1500` 2, `6000` 1 ... 1 other values
  - [stock] `newBattery(865 , Battery, 1000)` datIntMounts.cs:236
  - [dynamix] `newBattery(865 , Battery, 500)` STARSIEG/SCRIPTS/DATINTMO.CS:236
  - [community] `newBattery(865 , Battery, 6000)` X ModSet 2/DatIntMounts.cs:248
  - [community] `newBattery(865 , Battery, 1500)` X ModSet 1/datIntMounts.cs:235

## newBeam
- scripts: stock 1, dynamix 6, installs 3, community 27; calls: stock 14, dynamix 83, installs 46, community 365; **also defined as a script function in the corpus**
- args: 32: stock 9, dynamix 53, installs 31, community 237; 33: stock 5, dynamix 30, installs 15, community 126; 36: community 2
  - arg 1: `EHUL` 33, `LAS` 33, `NCAN` 33, `PBW` 33, `RAD` 33 ... 68 other values
  - arg 2: `1` 34, `15` 34, `2` 34, `42` 34, `12` 33 ... 38 other values
  - arg 3: `250` 68, `500` 66, `1000` 65, `900` 62, `750` 40 ... 28 other values
  - arg 4: `200` 41, `100` 39, `25` 39, `50` 37, `150` 36 ... 28 other values
  - arg 5: `5` 64, `1000` 63, `250` 61, `900` 55, `10` 36 ... 33 other values
  - arg 6: `F` 438, `T` 68, `%pa[%p++]` 2
  - arg 7: `1.00` 345, `0.00` 76, `0.99` 59, `0` 7, `0.98` 5 ... 10 other values
  - arg 8: `0.00` 376, `0.20` 38, `0.05` 36, `0.08` 22, `0.0` 11 ... 13 other values
  - [community] `NewBeam(PROB, 45, 250, 10, 250, F, 1, 0, 2, 0, 500, 0, 250, 1, 0, 0, 0, 1, 0, 1, 1, F, 0.10, 50, none, none, 0, 0, 0, 0.8, IDDTS_SHOCK_S, IDDTS_SHOCK_S, none)` 2797Projectile.cs:50

## newBomb
- scripts: stock 1, dynamix 6, installs 3, community 24; calls: stock 2, dynamix 12, installs 7, community 50; **also defined as a script function in the corpus**
- args: 19: stock 2, dynamix 12, installs 7, community 48; 25: community 2
  - arg 1: `LGB` 32, `HAD` 31, `%pa[%p++]` 2, `BAT` 1, `DOOM` 1 ... 4 other values
  - arg 2: `22` 32, `23` 31, `%pa[%p++]` 2, `36` 1, `43` 1 ... 4 other values
  - arg 3: `500` 68, `%pa[%p++]` 2, `2500` 1
  - arg 4: `300` 66, `1000` 3, `%pa[%p++]` 2
  - arg 5: `500` 33, `600` 32, `%pa[%p++]` 2, `10000` 1, `20000` 1 ... 2 other values
  - arg 6: `10` 32, `15` 32, `%pa[%p++]` 2, `150` 1, `200` 1 ... 3 other values
  - arg 7: `0.30` 34, `0.50` 32, `%pa[%p++]` 2, `0.40` 2, `0.75` 1
  - arg 8: `0.20` 33, `0.00` 32, `%pa[%p++]` 2, `0.10` 2, `0` 1 ... 1 other values
  - [stock] `newBomb(LGB, 22 , 500 , 300 , 600 , 10 , 0.50 , 0.00 , 0.50 , 0.00 , 0.00 , 0.00 , 0.50 , 1.00 , 0.25 , "pr_vip.dts", "pr_vipT.dts", IDDTS_EXP_L, IDDTS_EXP_L)` datProjectile.cs:68
  - [community] `newBomb(LGB, 22, 500, 300, 600, 10, 0.50, 0, 0.50, 0, 0, 0, 0.50, 1, 0.25, "pr_vip.dts", "pr_vipT.dts", IDDTS_EXP_L, IDDTS_EXP_L)` 4101Projectile.cs:48
  - [community] `newBomb(LGB, 22, 500, 300, 600, 10, 0.50, 0.00, 0.50, 0, 0, 0, 0.50, 1, 0.25, "pr_vip.dts", "pr_vipT.dts", IDDTS_EXP_L, IDDTS_EXP_L)` 2797Projectile.cs:47

## newBooster
- scripts: stock 1, dynamix 5, installs 2, community 16; calls: stock 2, dynamix 10, installs 4, community 36; **also defined as a script function in the corpus**
- args: 6: stock 2, dynamix 10, installs 4, community 36
  - arg 1: `880` 24, `885` 24, `881` 2, `882` 1, `949` 1
  - arg 2: `RocketBooster` 27, `TurbineBoost` 25
  - arg 3: `1.75` 21, `1.80` 18, `1.60` 3, `-1.5` 2, `1.25` 2 ... 5 other values
  - arg 4: `20` 21, `130` 17, `100` 4, `200` 3, `15` 2 ... 5 other values
  - arg 5: `8.0` 21, `15` 19, `20` 3, `10` 2, `150` 1 ... 6 other values
  - arg 6: `5` 23, `4` 21, `1` 3, `2` 1, `20` 1 ... 3 other values
  - [stock] `newBooster(880 , RocketBooster, 1.80 , 130 , 15 , 5)` datIntMounts.cs:272
  - [dynamix] `newBooster(880 , RocketBooster, 1.60 , 100 , 35 , 1)` STARSIEG/SCRIPTS/DATINTMO.CS:272
  - [installs] `newBooster(885 , TurbineBoost, 1.75 , 20 , 8.0 , 4)` datintmounts.cs:284
  - [community] `newBooster(881 , RocketBooster, 3.00 , 100 , 17 , 2)` sspw_mods/Shadow_Army_Mod/datIntMounts.cs:295
  - [community] `newBooster(880 , RocketBooster, 10.00 , 20 , 8.0 , 4)` sspw_mods/xj9/DatIntMounts.cs:283

## newBullet
- scripts: stock 1, dynamix 6, installs 3, community 26; calls: stock 6, dynamix 38, installs 19, community 167; **also defined as a script function in the corpus**
- args: 23: stock 4, dynamix 25, installs 12, community 103; 24: stock 2, dynamix 13, installs 7, community 62; 25: community 2
  - arg 1: `BC` 33, `ATC` 32, `HBC` 32, `ART` 31, `NIKE` 31 ... 40 other values
  - arg 2: `19` 35, `16` 34, `17` 34, `20` 33, `40` 32 ... 22 other values
  - arg 3: `300` 67, `350` 56, `200` 34, `500` 34, `100` 6 ... 21 other values
  - arg 4: `5000` 58, `900` 28, `500` 27, `1050` 24, `650` 22 ... 22 other values
  - arg 5: `20` 35, `200` 34, `400` 34, `500` 34, `10` 32 ... 20 other values
  - arg 6: `0` 209, `100` 3, `3` 3, `%pa[%p++]` 2, `10` 2 ... 9 other values
  - arg 7: `0` 209, `255` 14, `%pa[%p++]` 2, `150` 2, `90` 2 ... 1 other values
  - arg 8: `0` 210, `200` 4, `255` 4, `100` 3, `%pa[%p++]` 2 ... 4 other values
  - [community] `newBullet(BC, 19, 35, 105, 20, 0, 0, 0, 0, 30, 1, 0.6, 0.2, 0.2, 0, 0, 0, 0.3, 1, "pr_bc.dts", "pr_bcT.dts", IDDTS_IMP_M, IDDTS_SHIELD_SSR)` 4101Projectile.cs:46
  - [community] `newBullet(ART, 60, 200, 5000, 2000, 0, 0, 0, 0, 750, 12, 0.50, 0.50, 0, 0, 0.50, 0, 1, 1, "pr_hbc.dts", "pr_hbcT.dts", IDDTS_IMP_L, IDDTS_SHIELD_SSR)` 2797Projectile.cs:52

## newCapacitor
- scripts: stock 1, dynamix 5, installs 2, community 15; calls: stock 2, dynamix 10, installs 4, community 33; **also defined as a script function in the corpus**
- args: 5: stock 2, dynamix 10, installs 4, community 33
  - arg 1: `845` 23, `870` 23, `846` 3
  - arg 2: `ShieldCapacitor` 26, `Capacitor` 23
  - arg 3: `1500` 35, `100` 6, `2500` 2, `500` 2, `750` 2 ... 2 other values
  - arg 4: `25.00` 37, `0.50` 6, `50.00` 3, `10.00` 1, `15.00` 1 ... 1 other values
  - arg 5: `0.1` 40, `0.0` 5, `0.15` 1, `0.2` 1, `0.4` 1 ... 1 other values
  - [stock] `newCapacitor(845 , ShieldCapacitor, 1500 , 25.00 , 0.1)` datIntMounts.cs:200
  - [dynamix] `newCapacitor(845 , ShieldCapacitor, 750 , 25.00 , 0.1)` datIntMounts.cs:200
  - [installs] `newCapacitor(870 , Capacitor, 1500 , 25.00 , 0.1)` datintmounts.cs:248
  - [community] `newCapacitor(845 , ShieldCapacitor, 1500 , 25.00 , 0.0)` datIntMounts.cs:200
  - [community] `newCapacitor(845 , ShieldCapacitor, 1000 , 10.00 , 0.1)` datIntMounts.cs:200

## newCloak
- scripts: stock 1, dynamix 5, installs 2, community 16; calls: stock 2, dynamix 10, installs 4, community 35; **also defined as a script function in the corpus**
- args: 6: stock 2, dynamix 10, installs 4, community 35
  - arg 1: `830` 24, `831` 24, `832` 3
  - arg 2: `12000` 21, `16000` 21, `24000` 2, `4000` 2, `8000` 2 ... 3 other values
  - arg 3: `0.50` 50, `0.30` 1
  - arg 4: `1.00` 50, `0.50` 1
  - arg 5: `0.20` 49, `0.10` 2
  - arg 6: `5` 51
  - [stock] `newCloak(830 , 12000 , 0.50 , 1.00 , 0.20 , 5)` datIntMounts.cs:164
  - [dynamix] `newCloak(830 , 24000 , 0.50 , 1.00 , 0.20 , 5)` STARSIEG/SCRIPTS/DATINTMO.CS:164
  - [installs] `newCloak(831 , 16000 , 0.50 , 1.00 , 0.20 , 5)` datintmounts.cs:176
  - [community] `newCloak(832 , 30000 , 0.50 , 1.00 , 0.20 , 5)` X ModSet 2/DatIntMounts.cs:188
  - [community] `newCloak(832 , 14000 , 0.30 , 0.50 , 0.10 , 5)` sspw_mods/Krystal_Mod/datIntMounts.cs:228

## newComponent
- scripts: stock 72, dynamix 281, installs 146, community 595; calls: stock 765, dynamix 3168, installs 1549, community 6648; **also defined as a script function in the corpus**
- args: 5: stock 765, dynamix 3168, installs 1549, community 6648
  - arg 1: `Armor` 1049, `LeftServos` 960, `RightServos` 950, `Pilot` 880, `Head` 562 ... 56 other values
  - arg 2: `Armor` 1049, `LeftServos` 960, `RightServos` 950, `Pilot` 880, `Head` 562 ... 56 other values
  - arg 3: `none` 4794, `Body` 1460, `Head` 1152, `Pelvis` 1144, `LeftLeg` 903 ... 12 other values
  - arg 4: `300` 1161, `500` 663, `400` 408, `200` 376, `1000` 309 ... 318 other values
  - arg 5: `IDCOM_ARMOR` 1049, `IDCOM_HEAD` 1031, `IDCOM_PILOT` 880, `IDCOM_LEFT_FOOT` 657, `IDCOM_LEFT_LEG_SERVOS` 581 ... 28 other values
  - [stock] `newComponent(Bumper, Bumper, Body, 3000 ,IDCOM_BUMPER)` datTank_pi_drea.cs:64
  - [stock] `newComponent(Tail, Tail, FlyerBody, 100.0, IDCOM_TAIL)` datFlyer_cy_advo.cs:53
  - [dynamix] `newComponent(Pelvis, Pelvis, none, 1080 ,IDCOM_PELVIS)` datHerc_kn_apoc.cs:59
  - [installs] `newComponent(Pelvis, Pelvis, none, 860 , IDCOM_PELVIS)` datherc_cin_basl.cs:62
  - [community] `newComponent(Pelvis, Pelvis, none, 4800, IDCOM_PELVIS)` 06_basi.cs:40
  - [community] `newComponent(Tail, Tail, FlyerBody, 200.0, IDCOM_TAIL)` sspw_mods/xj9/datFlyer_kn_bans.cs:65

## newComputer
- scripts: stock 1, dynamix 2, installs 2, community 16; calls: stock 6, dynamix 12, installs 12, community 105; **also defined as a script function in the corpus**
- args: 8: stock 6, dynamix 12, installs 12, community 105
  - arg 1: `801` 20, `800` 19, `802` 19, `805` 19, `806` 17 ... 19 other values
  - arg 2: `Computer` 135
  - arg 3: `1` 83, `0.7` 32, `1.0` 7, `0.75` 4, `0.5` 3 ... 5 other values
  - arg 4: `300` 34, `150` 33, `500` 29, `800` 9, `2000` 4 ... 14 other values
  - arg 5: `t` 92, `f` 41, `0.5` 2
  - arg 6: `f` 76, `t` 57, `0.5` 2
  - arg 7: `t` 99, `f` 34, `0.5` 2
  - arg 8: `f` 87, `t` 46, `0.5` 2
  - [stock] `newComputer(800 , Computer, 0.7, 150 , f, f, f, f)` datIntMounts.cs:18
  - [dynamix] `newComputer(805 , Computer, 0.7, 150 , f, f, f, f)` datIntMounts.cs:54
  - [installs] `newComputer(801 , Computer, 1, 300 , t, f, t, f)` datintmounts.cs:30
  - [community] `newComputer(802, Computer, 0.9, 350, t, 0.5, 0.5, t)` 2797IntMounts.cs:27
  - [community] `newComputer(800 , Computer, 0.75, 300 , t, f, t, f)` datIntMounts.cs:18

## newConfiguration
- scripts: stock 71, dynamix 280, installs 144, community 591; calls: stock 756, dynamix 3245, installs 1529, community 6883; **also defined as a script function in the corpus**
- args: 3: stock 756, dynamix 3245, installs 1529, community 6883
  - arg 1: `Armor` 7891, `LeftServos` 2255, `RightServos` 2245, `Tail` 22
  - arg 2: `LeftLeg` 1118, `RightLeg` 1118, `LeftCalf` 1116, `LeftFoot` 1116, `RightCalf` 1116 ... 46 other values
  - arg 3: `0.35` 1666, `0.25` 1558, `0.3` 972, `0.10` 940, `0.1` 898 ... 61 other values
  - [stock] `newConfiguration(RightServos, RightTread, 1.00)` datTank_pi_drea.cs:81
  - [stock] `newConfiguration(RightServos, RightThigh, 0.25)` datHerc_cy_seek.cs:95
  - [dynamix] `newConfiguration(Armor, FlyerRightFoot1, 0.111)` scripts/datFlyer_cy_drop.cs:64
  - [installs] `newConfiguration(Armor, FlyerRightFoot2, 0.111)` datflyer_cy_drop.cs:69
  - [community] `newConfiguration(RightServos, RightEngine1, 0.50)` 31_sire.cs:57
  - [community] `newConfiguration(RightServos, RightEngine1, 1.00)` 30_advo.cs:66

## newDrone
- scripts: stock 1, dynamix 4, installs 2, community 22; calls: stock 1, dynamix 4, installs 2, community 22; **also defined as a script function in the corpus**
- args: 1: stock 1, dynamix 4, installs 2, community 21; 2: community 1
  - arg 1: `%id` 29
  - arg 2: `%techBase` 1
  - [stock] `newDrone(%id)` datVehicle.cs:16
  - [community] `newDrone(%id, %techBase)` datVehicleTarazedi.cs:15

## newECM
- scripts: stock 1, dynamix 5, installs 2, community 17; calls: stock 4, dynamix 20, installs 8, community 66; **also defined as a script function in the corpus**
- args: 3: community 4; 6: stock 4, dynamix 20, installs 8, community 62
  - arg 1: `810` 24, `811` 24, `812` 24, `813` 23, `809` 1 ... 2 other values
  - arg 2: `ECM` 98
  - arg 3: `1.2` 25, `0.9` 23, `1.3` 22, `0.75` 21, `1.6` 2 ... 5 other values
  - arg 4: `10` 49, `15` 36, `12` 4, `24` 4, `25` 1
  - arg 5: `1200` 20, `1000` 19, `1050` 19, `1250` 19, `200` 5 ... 7 other values
  - arg 6: `0.50` 18, `0.55` 18, `0.35` 17, `0.30` 16, `0.15` 7 ... 12 other values
  - [stock] `newECM(810 , ECM, 0.75 , 10 , 1000 , 0.30)` datIntMounts.cs:92
  - [dynamix] `newECM(810 , ECM, 0.75 , 10 , 1000 , 0.50)` scripts/datIntMounts.cs:92
  - [installs] `newECM(811 , ECM, 1.2 , 15 , 1200 , 0.50)` datintmounts.cs:104
  - [community] `newECM(812 , ECM, 0.9 , 10 , 1050 , 0.35)` datIntMounts.cs:116
  - [community] `newECM(813 , ECM, 1.3 , 15 , 1250 , 0.55)` scripts/scripts.vol/datIntMounts.cs:128

## newEnergy
- scripts: stock 1, dynamix 6, installs 3, community 27; calls: stock 9, dynamix 52, installs 27, community 244; **also defined as a script function in the corpus**
- args: 24: stock 6, dynamix 35, installs 18, community 155; 25: stock 3, dynamix 17, installs 9, community 89
  - arg 1: `DIS` 33, `EMP` 33, `BLAS` 32, `BLNK` 32, `NANO` 32 ... 47 other values
  - arg 2: `7` 35, `5` 34, `11` 33, `13` 33, `14` 33 ... 30 other values
  - arg 3: `700` 60, `400` 42, `300` 33, `500` 33, `600` 30 ... 23 other values
  - arg 4: `1000` 154, `1200` 33, `750` 31, `400` 26, `600` 25 ... 22 other values
  - arg 5: `0` 64, `100` 40, `10` 36, `300` 34, `30` 31 ... 22 other values
  - arg 6: `5` 257, `0` 33, `2` 8, `10` 4, `20` 4 ... 14 other values
  - arg 7: `100` 186, `0` 53, `50` 32, `25` 30, `255` 11 ... 14 other values
  - arg 8: `255` 144, `100` 99, `0` 40, `150` 31, `200` 3 ... 10 other values

## newEngine
- scripts: stock 1, dynamix 4, installs 2, community 12; calls: stock 32, dynamix 116, installs 64, community 331; **also defined as a script function in the corpus**
- args: 4: stock 32, dynamix 116, installs 64, community 331
  - arg 1: `100` 17, `101` 17, `102` 17, `103` 17, `104` 17 ... 60 other values
  - arg 2: `4000` 83, `6000` 71, `5000` 60, `3000` 47, `2000` 38 ... 20 other values
  - arg 3: `9000` 64, `3500` 58, `3000` 55, `2500` 50, `5000` 50 ... 24 other values
  - arg 4: `1.00` 488, `0.75` 28, `0.88` 21, `0.80` 6
  - [stock] `newEngine(100 , 1000 , 3000 , 1.00)` datEngine.cs:27
  - [dynamix] `newEngine(108 , 8500 , 10000 , 1.00)` STARSIEG/SCRIPTS/DATENGIN.CS:123
  - [installs] `newEngine(101 , 2000 , 2500 , 1.00)` datengine.cs:39
  - [community] `newEngine(125 , 10000 , 10000 , 1.00)` datHiddenEquipment_Modified.cs:20
  - [community] `newEngine(144 , 90000 , 90000 , 1.00)` sspw_mods/xj9/DatEngine.cs:420

## newFlyer
- scripts: stock 1, dynamix 4, installs 2, community 22; calls: stock 1, dynamix 4, installs 2, community 22; **also defined as a script function in the corpus**
- args: 1: stock 1, dynamix 4, installs 2, community 21; 2: community 1
  - arg 1: `%id` 29
  - arg 2: `%techBase` 1
  - [stock] `newFlyer(%id)` datVehicle.cs:22
  - [community] `newFlyer(%id, %techBase)` datVehicleTarazedi.cs:19

## newFormation
- scripts: stock 44, dynamix 84, installs 2, community 92; calls: stock 102, dynamix 195, installs 24, community 187
- args: 4: stock 1, dynamix 1, installs 2, community 4; 7: stock 4, dynamix 14, installs 2, community 5; 10: stock 33, dynamix 67, installs 2, community 27; 13: stock 49, dynamix 92, installs 2, community 122; 16: stock 7, dynamix 15, installs 2, community 3; 19: stock 2, dynamix 3, installs 2, community 3; 22: stock 2, dynamix 1, installs 4, community 5; 24: community 1; 25: stock 1, installs 2, community 5; 28: stock 2, dynamix 1, installs 4, community 2; 31: stock 1, dynamix 1, installs 2, community 10
  - arg 1: `Line` 110, `Delta` 91, `Wedge` 56, `wall` 22, `Follow` 16 ... 52 other values
  - arg 2: `0` 508
  - arg 3: `0` 467, `-40` 36, `-30` 5
  - arg 4: `0` 508
  - arg 5: `0` 156, `-60` 66, `-40` 58, `-30` 47, `20` 36 ... 17 other values
  - arg 6: `-40` 188, `0` 77, `-20` 73, `-60` 62, `-30` 49 ... 12 other values
  - arg 7: `0` 499, `0 -20` 1
  - arg 8: `0` 134, `40` 78, `60` 65, `30` 43, `20` 34 ... 18 other values
  - [stock] `newFormation(Nexus, 0,0,0, -60,60,0, 60,60,0, 0,-80,0)` campaign/Human/HE2.cs:91
  - [stock] `newFormation(Line, 0,0,0, 0,-40,0, 0,-80,0, 0,-120,0)` campaign/Human/HA2.cs:100
  - [dynamix] `newFormation(escort, 0,0,0, 0,-40,0, 10,45,0, 0,-80,0)` STARSIEG/TRAINING/TRAININ0.CS:13
  - [installs] `newFormation(Att3, 0,-40,0, -30,-40,0, 30,-40,0, -30,-10,0)` datformation.cs:7
  - [community] `newFormation(Line, 0,0,0, 0,-40,0, 0,-75,0, 0,-100,0)` MP Campaigns  Version S4/Contents to Multiplayer folder/assasination.cs:253 (Dolf Kooz)
  - [community] `newFormation(brokenDelta, 0,0,0, -60,-40,0, 30,-20,0)` campaign/post-prometheus/ab3.cs:169

## newHardPoint
- scripts: stock 55, dynamix 241, installs 111, community 559; calls: stock 167, dynamix 759, installs 336, community 1764; **also defined as a script function in the corpus**
- args: 11: stock 167, dynamix 759, installs 336, community 1764
  - arg 1: `0` 968, `1` 834, `2` 480, `3` 441, `4` 149 ... 4 other values
  - arg 2: `M` 1060, `X` 1028, `L` 586, `S` 347, `%size` 5
  - arg 3: `T` 1039, `R` 715, `L` 689, `I` 334, `B` 238 ... 2 other values
  - arg 4: `Head` 893, `LeftPod` 667, `RightPod` 611, `TankHead` 516, `TopPod` 51 ... 18 other values
  - arg 5: `-2.5` 271, `2.5` 271, `0.0` 249, `1.75` 162, `-1.5` 137 ... 120 other values
  - arg 6: `-2.0` 279, `0.5` 234, `0.0` 229, `-1.5` 193, `-0.75` 172 ... 75 other values
  - arg 7: `1.0` 207, `3.5` 200, `0.75` 192, `0.0` 188, `1.90` 162 ... 77 other values
  - arg 8: `-25.0` 790, `-45.0` 395, `-15.0` 282, `-60.0` 252, `-35.0` 242 ... 29 other values
  - [stock] `newHardPoint(0, X, T, TankHead, 0, 0.0, 0, -25.0, 45.0, -60.0, 60)` datTank_rb_bike.cs:37
  - [stock] `newHardPoint(0, X, T, Head, 0.0, 0.01, 2.2, -25.0, 60.0, -60.0, 60)` datHerc_pi_eman.cs:34
  - [dynamix] `newHardPoint(1, X, I, Head, 3.5, 0.4, 0.7, -60.0, 60.0,-60.0, 60)` STARSIEG/SCRIPTS/DATHER01.CS:32
  - [installs] `newHardPoint(0, M, T, Head, 0.0, -0.1, 1.3, -30.0, 40.0, -60.0, 60)` datherc_cy_goad.cs:31
  - [community] `newHardPoint(0, X, I, Body, 0, 0, 0, -25, 45, -60, 60)` datTank_ta_insp.cs:17
  - [community] `newHardPoint(1, L, I, Body, 1.5, 0, 0, -5, 85, -30, 60)` 01_laza.cs:26

## newHardPointExt
- scripts: stock 1, dynamix 3, installs 2, community 2; calls: stock 27, dynamix 78, installs 54, community 50; **also defined as a script function in the corpus**
- args: 11: stock 27, dynamix 78, installs 54, community 50
  - arg 1: `0` 57, `1` 24, `2` 16, `3` 16, `4` 16 ... 7 other values
  - arg 2: `L` 160, `X` 49
  - arg 3: `I` 160, `T` 49
  - arg 4: `head0` 209
  - arg 5: `0.00` 33, `-4.51` 8, `-6.20` 8, `-6.82` 8, `-7.07` 8 ... 18 other values
  - arg 6: `-5.45` 64, `-3.19` 48, `0.47` 48, `-1.7` 33, `3.324` 16
  - arg 7: `9.43` 33, `3.89` 16, `8.57` 16, `9.10` 16, `9.55` 16 ... 14 other values
  - arg 8: `0.0` 193, `-15.0` 16
  - [stock] `newHardPointExt(2, L, I, head0, 8.05, 0.47, 4.70, 0.0, 0.0, -30.0, 20.0)` datTurret.cs:70
  - [dynamix] `newHardPointExt(7, L, I, head0, 7.77, 0.47, 5.28, 0.0, 0.0, -30.0, 20.0)` scripts/datTurret.cs:76
  - [installs] `newHardPointExt(0, X, T, head0, 0.00, -1.7, 9.43, 0.0, 0.0, -30.0, 20.0)` datturret.cs:93
  - [community] `newHardPointExt(0, L, I, head0, 9.11, -5.45, 6.28, 0.0, 0.0, -30.0, 20.0)` scripts/scripts.vol/datTurret.cs:27
  - [community] `newHardPointExt(2, L, I, head0, 9.43, -5.45, 4.57, 0.0, 0.0, -30.0, 20.0)` datTurret.cs:30

## newHerc
- scripts: stock 1, dynamix 4, installs 2, community 23; calls: stock 1, dynamix 4, installs 2, community 23; **also defined as a script function in the corpus**
- args: 1: dynamix 3, community 1; 2: stock 1, dynamix 1, installs 2, community 22
  - arg 1: `%id` 30
  - arg 2: `%techBase` 26
  - [stock] `newHerc(%id, %techBase)` datVehicle.cs:4
  - [dynamix] `newHerc(%id)` scripts/datVehicle.cs:4

## newMine
- scripts: stock 1, dynamix 6, installs 3, community 25; calls: stock 2, dynamix 12, installs 7, community 54; **also defined as a script function in the corpus**
- args: 25: stock 2, dynamix 12, installs 7, community 48; 26: community 6
  - arg 1: `PROX` 31, `ARAC` 30, `%pa[%p++]` 2, `PDR` 2, `CRP` 1 ... 9 other values
  - arg 2: `31` 32, `32` 32, `%pa[%p++]` 2, `14` 1, `23` 1 ... 7 other values
  - arg 3: `50` 64, `10` 4, `%pa[%p++]` 2, `30` 2, `40` 2 ... 1 other values
  - arg 4: `50` 62, `%pa[%p++]` 2, `10` 2, `40` 2, `95` 2 ... 5 other values
  - arg 5: `0` 34, `10` 31, `15` 4, `20` 3, `%pa[%p++]` 2 ... 1 other values
  - arg 6: `30` 58, `300` 3, `60` 3, `%pa[%p++]` 2, `3000` 2 ... 7 other values
  - arg 7: `0` 37, `3` 30, `%pa[%p++]` 2, `8` 2, `0.1` 1 ... 3 other values
  - arg 8: `100` 61, `400` 3, `50` 3, `%pa[%p++]` 2, `200` 2 ... 4 other values

## newMissile
- scripts: stock 1, dynamix 6, installs 3, community 27; calls: stock 7, dynamix 42, installs 23, community 190; **also defined as a script function in the corpus**
- args: 33: community 2; 34: community 7; 35: stock 7, dynamix 42, installs 23, community 172; 36: community 9
  - arg 1: `SHRK` 33, `AML` 32, `APHID` 32, `MIN` 32, `SWRM` 32 ... 37 other values
  - arg 2: `25` 34, `27` 34, `24` 33, `26` 33, `28` 33 ... 25 other values
  - arg 3: `50` 104, `25` 95, `35` 31, `200` 5, `100` 4 ... 12 other values
  - arg 4: `400` 102, `500` 69, `300` 34, `450` 30, `200` 6 ... 13 other values
  - arg 5: `50` 227, `80` 6, `100` 5, `20` 3, `24` 3 ... 14 other values
  - arg 6: `800` 64, `1000` 37, `1200` 35, `3000` 33, `5000` 33 ... 21 other values
  - arg 7: `25` 64, `100` 36, `50` 34, `40` 31, `20` 30 ... 17 other values
  - arg 8: `250` 66, `100` 47, `300` 32, `400` 29, `350` 26 ... 15 other values

## newModulator
- scripts: stock 1, dynamix 5, installs 2, community 15; calls: stock 1, dynamix 5, installs 2, community 19; **also defined as a script function in the corpus**
- args: 3: stock 1, dynamix 5, installs 2, community 19
  - arg 1: `840` 23, `841` 3, `842` 1
  - arg 2: `ShieldModulator` 27
  - arg 3: `0.25` 15, `0.50` 3, `1` 3, `0.5` 2, `0.05` 1 ... 3 other values
  - [stock] `newModulator(840 , ShieldModulator, 0.25)` datIntMounts.cs:188
  - [dynamix] `newModulator(840 , ShieldModulator, 0.5)` STARSIEG/SCRIPTS/DATINTMO.CS:188
  - [community] `newModulator(840 , ShieldModulator, 0.50)` X ModSet 1/datIntMounts.cs:187
  - [community] `newModulator(841 , ShieldModulator, 0.50)` datIntMounts.cs:269

## newMountable
- scripts: stock 1, dynamix 5, installs 2, community 19; calls: stock 6, dynamix 42, installs 12, community 122; **also defined as a script function in the corpus**
- args: 2: stock 6, dynamix 42, installs 12, community 121; 3: community 1
  - arg 1: `875` 25, `900` 25, `910` 25, `860` 24, `912` 23 ... 27 other values
  - arg 2: `AgravGenerator` 28, `FieldStabilizer` 26, `LifeSupport` 25, `LaserTargeting` 24, `electroHull` 23 ... 13 other values
  - arg 3: `4.0` 1
  - [stock] `newMountable(875 , FieldStabilizer)` datIntMounts.cs:260
  - [dynamix] `newMountable(860 , LaserTargeting)` STARSIEG/SCRIPTS/DATINTMO.CS:224
  - [installs] `newMountable(910 , AgravGenerator)` datintmounts.cs:321
  - [community] `newMountable(840 , ShieldModulator)` datIntMounts.cs:124
  - [community] `newMountable(911 , AgravGenerator)` sspw_mods/Krystal_Mod/datIntMounts.cs:432

## newMountPoint
- scripts: stock 71, dynamix 280, installs 144, community 595; calls: stock 499, dynamix 2097, installs 1012, community 4604; **also defined as a script function in the corpus**
- args: 4: stock 356, dynamix 1482, installs 721, community 3102; 5: stock 14, dynamix 49, installs 30, community 85; 6: stock 7, dynamix 33, installs 14, community 156; 7: dynamix 57, community 34; 8: dynamix 80, community 53; 9: dynamix 28, community 30; 10: stock 1, dynamix 56, installs 1, community 72; 11: stock 1, dynamix 53, installs 1, community 16; 12: community 20; 13: community 23; 14: community 13; 15: dynamix 95, community 10; 16: stock 52, dynamix 14, installs 107, community 478; 17: stock 6, installs 12, community 57; 18: dynamix 150, community 14; 19: stock 62, installs 125, community 439; 20: installs 1, community 2
  - arg 1: `0` 1090, `1` 1090, `2` 1049, `3` 1042, `4` 1042 ... 5 other values
  - arg 2: `L` 3223, `M` 2937, `S` 1347, `X` 697, `XL` 8
  - arg 3: `Head` 1578, `Body` 1374, `TankHead` 954, `Pelvis` 919, `none` 903 ... 26 other values
  - arg 4: `ECM` 1720, `Engine` 1090, `Reactor` 1090, `Armor` 1043, `Computer` 1042 ... 17 other values
  - arg 5: `ThermalDiffuser` 1784, `ECM` 193, `Sensors` 119, `ShieldCapacitor` 118, `Battery` 43 ... 15 other values
  - arg 6: `LaserTargeting` 1656, `Sensors` 151, `ShieldAmplifier` 123, `ThermalDiffuser` 68, `NanoRepair` 63 ... 13 other values
  - arg 7: `NanoRepair` 1694, `Battery` 100, `Capacitor` 66, `FieldStabilizer` 55, `LaserTargeting` 50 ... 11 other values
  - arg 8: `Battery` 1629, `Cloak` 89, `LifeSupport` 79, `FieldStabilizer` 52, `LaserTargeting` 38 ... 12 other values
  - [stock] `newMountPoint(5, M, FlyerBody, thermalDiffuser, Sensors)` datFlyer_tr_conv.cs:43
  - [stock] `newMountPoint(4, S, FlyerBody, Cloak, ECM, Sensors)` datFlyer_kn_bans.cs:47
  - [dynamix] `newMountPoint(5, M, TankHead, Cloak, ThermalDiffuser, ECM)` scripts/datTank_ha_pred.cs:48
  - [installs] `newMountPoint(5, M, FlyerBody, Cloak, ECM, thermalDiffuser)` datflyer_kn_bans.cs:48
  - [community] `newMountPoint(1, S, FlyerHead, ECM, Battery, Capacitor)` 30_advo.cs:32
  - [community] `newMountPoint(6, S, FlyerHead, Shield, FieldStabilizer)` datFlyer_ta_amax.cs:25

## newObject
- scripts: stock 7, dynamix 37, installs 17, community 471; calls: stock 51, dynamix 378, installs 95, community 4254
- args: 2: stock 19, dynamix 146, installs 33, community 1017; 3: stock 20, dynamix 156, installs 39, community 2752; 4: stock 1, dynamix 10, installs 3, community 15; 5: stock 3, dynamix 14, installs 5, community 30; 6: community 267; 7: stock 1, dynamix 10, installs 1, community 26; 8: stock 1, dynamix 1, installs 2, community 109; 9: stock 2, dynamix 16, installs 4, community 16; 10: stock 1, dynamix 8, installs 2, community 7; 13: stock 1, dynamix 8, installs 2, community 8; 15: stock 2, dynamix 9, installs 4, community 7
  - arg 1: `"Veh"` 454, `%name` 438, `""` 197, `"Item"` 111, `"Drop Ship"` 88 ... 606 other values
  - arg 2: `SimGroup` 793, `SimVolume` 769, `Herc` 620, `"Herc"` 307, `Tank` 264 ... 79 other values
  - arg 3: `0` 153, `%which` 123, `10` 84, `%i` 83, `130` 82 ... 332 other values
  - arg 4: `0` 162, `1` 50, `-4` 39, `640` 34, `"LOOPBACK"` 32 ... 35 other values
  - arg 5: `245` 62, `250` 57, `0` 54, `12` 46, `1` 42 ... 28 other values
  - arg 6: `1` 46, `11` 38, `true` 34, `15` 32, `16` 32 ... 31 other values
  - arg 7: `""` 66, `0` 58, `1` 41, `%var` 32, `64` 22 ... 8 other values
  - arg 8: `0` 77, `"localMessageBox(*" @ %helpTag @ ");"` 32, `%function` 32, `1` 17, `"$ml::m=" @ %m @ ";modloadergui::updat..` 8 ... 9 other values
  - [stock] `newObject(cDel, ESCSDelegate, false, "LOOPBACK", 0)` console.cs:251
  - [stock] `newObject(cinematicVol, SimVolume, "cinematic.vol")` sound.cs:10
  - [dynamix] `newObject("serverDelegate", "ESCSDelegate", 28002)` scripts/stdlib.cs:467
  - [installs] `newObject(genericSoundVol, SimVolume, "generic.vol")` sound.cs:8
  - [community] `newObject("Scrap", StaticShape, "DEBRIS_LRG_1.DTS")` Harvest_StdLib_26.cs:1007
  - [community] `newObject("BattleGroup" @ $MIBattleGroup, SimGroup)` MI_SandD_StdLib.cs:484

## newReactor
- scripts: stock 1, dynamix 6, installs 2, community 12; calls: stock 12, dynamix 72, installs 24, community 150; **also defined as a script function in the corpus**
- args: 3: community 12; 4: stock 12, dynamix 72, installs 24, community 138
  - arg 1: `200` 20, `201` 20, `202` 20, `203` 20, `204` 20 ... 16 other values
  - arg 2: `65` 40, `60` 33, `70` 31, `80` 28, `75` 20 ... 23 other values
  - arg 3: `650` 34, `400` 24, `450` 24, `750` 21, `1000` 20 ... 22 other values
  - arg 4: `547.5` 21, `300` 14, `273.75` 12, `315` 12, `345` 12 ... 71 other values
  - [stock] `newReactor(205 , 110 , 1000 , 832.5)` datReactor.cs:66
  - [dynamix] `newReactor(205 , 85 , 1000 , 813.75)` scripts/datReactor.cs:66
  - [installs] `newReactor(201 , 65 , 450 , 386.25)` datreactor.cs:18
  - [community] `newReactor(231 , 250 , 2000 , 1000.25)` X ModSet 2/DatReactor.cs:90
  - [community] `newReactor(231 , 10000 , 10000 , 1000)` sspw_mods/xj9/DatReactor.cs:161

## newRedbook
- scripts: dynamix 3, community 2; calls: dynamix 3, community 2
- args: 2: dynamix 3, community 2
  - arg 1: `redBook` 5
  - arg 2: `1` 5
  - [dynamix] `newRedbook(redBook, 1)` STARSIEG/SCRIPTS/CONSOLE.CS:186

## newRepair
- scripts: stock 1, dynamix 5, installs 2, community 16; calls: stock 1, dynamix 5, installs 2, community 20; **also defined as a script function in the corpus**
- args: 4: stock 1, dynamix 5, installs 2, community 20
  - arg 1: `890` 24, `891` 2, `892` 1, `950` 1
  - arg 2: `NanoRepair` 28
  - arg 3: `30` 18, `25` 2, `300` 2, `50` 2, `10` 1 ... 3 other values
  - arg 4: `1.00` 21, `10` 2, `10.00` 2, `20` 1, `3.00` 1 ... 1 other values
  - [stock] `newRepair(890 , NanoRepair, 30 , 1.00)` datIntMounts.cs:297
  - [dynamix] `newRepair(890 , NanoRepair, 100 , 1.00)` STARSIEG/SCRIPTS/DATINTMO.CS:297
  - [community] `newRepair(890 , NanoRepair, 1000 , 1.00)` sspw_mods/xj9/DatIntMounts.cs:308
  - [community] `newRepair(890 , NanoRepair, 30 , 10.00)` datIntMountsDLord.cs:501

## newSensor
- scripts: stock 1, dynamix 5, installs 2, community 13; calls: stock 18, dynamix 90, installs 36, community 210; **also defined as a script function in the corpus**
- args: 2: stock 18, dynamix 90, installs 36, community 210
  - arg 1: `400` 19, `401` 19, `408` 19, `409` 19, `410` 19 ... 16 other values
  - arg 2: `1.50` 94, `2.00` 91, `2.50` 87, `3.00` 35, `3.50` 18 ... 14 other values
  - [stock] `newSensor(400 , 2.00)` datSensor.cs:8
  - [dynamix] `newSensor(401 , 3.00)` scripts/datSensor.cs:24
  - [installs] `newSensor(408 , 2.00)` datsensor.cs:40
  - [community] `newSensor(409 , 2.00)` scripts/scripts.vol/datSensor.cs:56
  - [community] `newSensor(425 , 1.50)` datHiddenEquipment_Modified.cs:53

## newServer
- scripts: stock 3, dynamix 14, installs 6, community 24; calls: stock 3, dynamix 14, installs 6, community 34
- args: 0: stock 3, dynamix 14, installs 6, community 34
  - [stock] `newServer()` stdlib.cs:269

## newSfx
- scripts: stock 1, dynamix 6, installs 2, community 7; calls: stock 1, dynamix 6, installs 2, community 7
- args: 0: stock 1, dynamix 6, installs 2, community 7
  - [stock] `newSfx()` sound.cs:5

## newShield
- scripts: stock 1, dynamix 6, installs 2, community 14; calls: stock 16, dynamix 96, installs 32, community 219; **also defined as a script function in the corpus**
- args: 5: stock 16, dynamix 96, installs 32, community 219
  - arg 1: `300` 22, `301` 22, `302` 22, `303` 22, `304` 22 ... 24 other values
  - arg 2: `1200` 50, `1000` 45, `1600` 28, `1500` 15, `1100` 14 ... 32 other values
  - arg 3: `35` 74, `30` 70, `25` 63, `20` 41, `40` 33 ... 15 other values
  - arg 4: `200` 91, `60` 34, `120` 19, `20` 17, `250` 16 ... 42 other values
  - arg 5: `1.8` 63, `1` 35, `2` 25, `1.95` 24, `1.5` 22 ... 36 other values
  - [stock] `newShield(302 , 1200 , 30 , 200 , 1.667)` datShield.cs:29
  - [dynamix] `newShield(328 , 1100 , 30 , 183 , 1.636)` datShield.cs:128
  - [installs] `newShield(304 , 1200 , 30 , 200 , 1.917)` datshield.cs:51
  - [community] `newShield(334 , 10000 , 5000 , 1000 , 20.0)` sspw_mods/xj9/DatShield.cs:194
  - [community] `newShield(331 , 1600 , 40 , 200 , 1.95)` sspw_mods/Shadow_Army_Mod/datShield.cs:161

## newTank
- scripts: stock 1, dynamix 4, installs 2, community 23; calls: stock 1, dynamix 4, installs 2, community 23; **also defined as a script function in the corpus**
- args: 1: dynamix 3, community 1; 2: stock 1, dynamix 1, installs 2, community 22
  - arg 1: `%id` 30
  - arg 2: `%techBase` 26
  - [stock] `newTank(%id, %techBase)` datVehicle.cs:10
  - [dynamix] `newTank(%id)` scripts/datVehicle.cs:10

## newThermal
- scripts: stock 1, dynamix 5, installs 2, community 17; calls: stock 1, dynamix 5, installs 2, community 19; **also defined as a script function in the corpus**
- args: 3: community 1; 6: stock 1, dynamix 5, installs 2, community 18
  - arg 1: `820` 24, `813` 1, `822` 1, `945` 1
  - arg 2: `ThermalDiffuser` 26, `ECM` 1
  - arg 3: `1` 22, `1.6` 4, `2.5` 1
  - arg 4: `10` 22, `20` 2, `40` 2
  - arg 5: `1000` 19, `1200` 2, `400` 2, `4000` 2, `20` 1
  - arg 6: `0.55` 17, `0.8` 3, `0.2` 2, `0.12` 1, `0.15` 1 ... 2 other values
  - [stock] `newThermal(820 , ThermalDiffuser, 1 , 10 , 1000 , 0.55)` datIntMounts.cs:140
  - [dynamix] `newThermal(820 , ThermalDiffuser, 1 , 10 , 400 , 0.12)` STARSIEG/SCRIPTS/DATINTMO.CS:140
  - [community] `newThermal(820, ThermalDiffuser, 1.6, 40, 4000, 0.8)` 4101IntMounts.cs:164
  - [community] `newThermal(945, ThermalDiffuser, 1.6, 40, 4000, 0.8)` datComponentsTarazedi.cs:55

## newToolWindow
- scripts: community 3; calls: community 4
- args: 2: community 3; 3: community 1
  - arg 1: `$GLEdit::Toolbar` 1, `DtsMenu` 1, `LightMenu` 1, `terrainBar` 1
  - arg 2: `simcanvas` 3, `MainWindow` 1
  - arg 3: `1` 1
  - [community] `NewToolWindow($GLEdit::Toolbar,SimCanvas,1)` GLToolbar.cs:183
  - [community] `newToolWindow(terrainBar, MainWindow)` dbshow/show2.cs:345

## newTurret
- scripts: stock 1, dynamix 3, installs 2, community 2; calls: stock 34, dynamix 92, installs 68, community 58; **also defined as a script function in the corpus**
- args: 1: stock 34, dynamix 92, installs 68, community 58
  - arg 1: `1` 8, `10` 8, `11` 8, `12` 8, `13` 8 ... 30 other values
  - [stock] `newTurret(27)` datTurret.cs:97
  - [dynamix] `newTurret(28)` scripts/datTurret.cs:103
  - [installs] `newTurret(10)` datturret.cs:145
  - [community] `newTurret(11)` scripts/scripts.vol/datTurret.cs:151
  - [community] `newTurret(12)` datTurret.cs:145

## newWeapon
- scripts: stock 1, dynamix 6, installs 2, community 37; calls: stock 53, dynamix 317, installs 106, community 1355; **also defined as a script function in the corpus**
- args: 1: community 5; 5: community 13; 6: stock 8, dynamix 47, installs 16, community 183; 7: stock 45, dynamix 270, installs 90, community 1154
  - arg 1: `101` 35, `105` 34, `107` 34, `102` 33, `127` 33 ... 121 other values
  - arg 2: `"wc_shrk.dts"` 131, `"wg_vip8.dts"` 104, `"wc_rail.dts"` 96, `"wc_pbw.dts"` 71, `"wg_min.dts"` 67 ... 101 other values
  - arg 3: `M` 638, `S` 446, `X` 423, `L` 284, `I` 33 ... 1 other values
  - arg 4: `IDSFX_HLAS` 100, `IDSFX_NIKE` 95, `IDSFX_PBW` 70, `IDSFX_MFAC` 68, `IDSFX_BC` 67 ... 94 other values
  - arg 5: `1000` 469, `800` 378, `1200` 344, `500` 111, `1050` 109 ... 33 other values
  - arg 6: `A` 854, `C` 397, `H` 342, `X` 217, `%techBase` 2 ... 1 other values
  - arg 7: `IDSPEC_WEA_BC` 90, `IDSPEC_WEA_LAS` 31, `IDSPEC_WEA_AML` 30, `IDSPEC_WEA_BLAS` 30, `IDSPEC_WEA_DIS` 30 ... 263 other values
  - [stock] `newWeapon(12 , "wx_artl.dts", X, IDSFX_HBC, 600, A)` datWeapon.cs:1224
  - [dynamix] `newWeapon(13 , "wc_pbw.dts", I, IDSFX_PBW, 1200, A)` datWeapon.cs:1248
  - [installs] `newWeapon(14 , "wx_gat.dts", X, IDSFX_HATC, 400, A)` datweapon.cs:1272
  - [community] `newWeapon(156 , "wx_can.dts", X, IDSFX_BC, 1200, A)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/mods/ExampleMod_TurretWeapons.cs:125
  - [community] `newWeapon(154, "wg_min.dts", L, IDSFX_MIN, 1000, A)` X ModSet 1/datWeapon.cs:1353

## notifyMissionEnd
- scripts: dynamix 1, community 4; calls: dynamix 1, community 4
- args: 0: dynamix 1, community 4
  - [dynamix] `notifyMissionEnd()` STARSIEG/SCRIPTS/TAGSTDLI.CS:217

## openFile
- scripts: community 4; calls: community 9
- args: 3: community 8; 5: community 1
  - arg 1: `Show::diskFile` 5, `"GLEdit::File"` 2, `Guishapeview::shape` 2
  - arg 2: `"Shape files"` 3, `"Data Transition Shape (*.dts)"` 2, `"Control Group (*.grp)"` 1, `"DTS shape files"` 1, `"GUI (*.gui)"` 1 ... 1 other values
  - arg 3: `"*.dts"` 6, `"*.grp"` 1, `"*.gui"` 1, `"*.ppl"` 1
  - arg 4: `"Dialog (*.dlg)"` 1
  - arg 5: `"*.dlg"` 1
  - [community] `openFile(Show::diskFile, "Palette files", "*.ppl")` dbshow/show2.cs:83
  - [community] `OpenFile("GLEdit::File","Control Group (*.grp)","*.grp")` GLToolbar.cs:138

## orbitCamera
- scripts: stock 1; calls: stock 1
- args: 3: stock 1
  - arg 1: `"MissionGroup/transports/ds4"` 1
  - arg 2: `120` 1
  - arg 3: `45` 1
  - [stock] `orbitCamera("MissionGroup/transports/ds4", 120, 45)` campaign/Cybrid (Advanced)/CC3.cs:273

## order
- scripts: stock 53, dynamix 103, installs 13, community 532; calls: stock 1591, dynamix 3357, installs 189, community 8421
- args: 2: stock 14, dynamix 26, community 151; 3: stock 1551, dynamix 3280, installs 187, community 8166; 4: stock 26, dynamix 51, installs 2, community 9; 5: community 95
  - arg 1: `%herc` 989, `%this` 354, `%player.group` 144, `$harabec` 128, `$squad1Herc1` 126 ... 1576 other values
  - arg 2: `guard` 4179, `speed` 2420, `attack` 2311, `shutdown` 1856, `Formation` 628 ... 24 other values
  - arg 3: `true` 2688, `high` 1937, `false` 919, `%target` 355, `Low` 226 ... 1135 other values
  - arg 4: `%y` 71, `600` 28, `%Ay` 9, `%param2` 6, `400` 6 ... 31 other values
  - arg 5: `%z` 66, `getterrainheight(%x, %y)` 10, `60` 6, `0` 4, `10` 3 ... 2 other values
  - [stock] `order($patrol1.lead, Attack, pick(playerSquad))` campaign/Human/HC2.cs:412
  - [stock] `order($harabec, Guard, "MissionGroup/harPath1")` campaign/Human/HA2.cs:233
  - [dynamix] `order("MissionGroup/CybridA", Formation, Wedge)` campaign/Menschen/hd2.cs:188
  - [installs] `order("MissionGroup/redBase/t1", shutdown, True)` WAR_Improved_Martian_Standoff.cs:397
  - [community] `order("MissionGroup/Alliance", attack, $Player)` campaign/post-prometheus/PPcampaignStdLib.cs:691
  - [community] `order("MissionGroup\\Harabec", shutDown, false)` MTC MP1/MTC_New_Turkhazakstan.cs:500

## orderSquadMate
- scripts: stock 2, dynamix 8, installs 2, community 4; calls: stock 21, dynamix 84, installs 24, community 55
- args: 2: stock 2, dynamix 6, installs 2, community 4; 3: stock 18, dynamix 75, installs 20, community 48; 5: stock 1, dynamix 3, installs 2, community 3
  - arg 1: `$Order::Recipient` 173, `$Sim::sandal3` 5, `$squadMate1Id` 3, `$squadMate2Id` 3
  - arg 2: `HoldPosition` 46, `HoldFire` 29, `Acknowledge` 22, `Formation` 19, `Guard` 19 ... 10 other values
  - arg 3: `True` 110, `$Order::Target` 26, `False` 16, `$Order::NavPosX` 8, `Delta` 2 ... 7 other values
  - arg 4: `$Order::NavPosY` 8, `$Order::PosY` 1
  - arg 5: `0` 9
  - [stock] `orderSquadMate($Order::Recipient, Guard, $Order::Target)` missionStdLib.cs:1576
  - [stock] `orderSquadMate($Order::Recipient, Attack, $Order::Target)` training/training4.cs:954
  - [dynamix] `orderSquadMate($Order::Recipient, "holdPosition", true)` STARSIEG/AUTOEXEC.CS:30
  - [installs] `orderSquadMate($Order::Recipient, HoldPosition, True)` missionstdlib.cs:1565
  - [community] `orderSquadMate($Order::Recipient, Acknowledge, False)` QSS_libSequence_Haunts.cs:266
  - [community] `orderSquadMate($Order::Recipient, Acknowledge, True)` scripts/scripts.vol/missionStdLib.cs:1577

## Pick
- scripts: stock 23, dynamix 44, community 14; calls: stock 151, dynamix 289, community 57
- args: 1: stock 138, dynamix 265, community 57; 2: stock 5, dynamix 6; 3: stock 3, dynamix 5; 5: stock 2, dynamix 6; 6: stock 3, dynamix 7
  - arg 1: `playerSquad` 357, `squad` 34, `$orphir` 29, `$base` 17, `"MissionGroup/city/primeGroup1"` 6 ... 16 other values
  - arg 2: `$utility` 12, `$art2` 6, `%target2` 6, `"MissionGrop/Convoy"` 4, `$upLink` 4 ... 4 other values
  - arg 3: `$shuttle` 12, `$art3` 6, `playerSquad` 4, `%target3` 3, `"playerSquad"` 1
  - arg 4: `$fuel` 12, `$art4` 6
  - arg 5: `$upLink` 12, `$art5` 6
  - arg 6: `$art6` 6, `playerSquad` 4
  - [stock] `pick($art1, $art2, $art3, $art4, $art5, $art6)` campaign/Cybrid (Advanced)/cd1.cs:390
  - [stock] `pick($base, $utility, $shuttle, $fuel, $upLink)` campaign/Human/HD1.cs:658
  - [dynamix] `pick(playerSquad, "MissionGrop/Convoy")` campaign/Human/HB4.CS:401
  - [community] `Pick("MissionGroup/imps")` HA3.cs:702
  - [community] `pick(playerSquad)` CA4.cs:644

## playAnimSequence
- scripts: stock 18, dynamix 25, community 361; calls: stock 57, dynamix 82, community 1717
- args: 2: stock 10, dynamix 23, community 69; 3: stock 47, dynamix 59, community 1648
  - arg 1: `getObjectId("MissionGroup\\BlueBase\\S..` 405, `getObjectId("MissionGroup\\Stuff\\Door..` 124, `getObjectId("MissionGroup\\Doors\\Door..` 92, `getObjectId("MissionGroup\\Triggers\\D..` 72, `getObjectId("MissionGroup\\spawnArea\\..` 31 ... 325 other values
  - arg 2: `0` 1661, `0.0` 60, `true` 54, `2` 47, `Sequence01` 28 ... 3 other values
  - arg 3: `true` 1156, `false` 480, `1.0` 78, `1` 23, `%bool` 4 ... 12 other values
  - [stock] `playAnimSequence("MissionGroup\\DiasIrae\\hTitanBeam1", 0, 1)` campaign/Human/cin_HD.cs:48
  - [stock] `playAnimSequence("MissionGroup\\CaTalk\\CaTalk", 0, 1)` campaign/Human/cin_HB.cs:160
  - [dynamix] `playAnimSequence("MissionGroup/Thumper/ThumpEffect1", 0)` campaign/Human/HB4.CS:339
  - [community] `playAnimSequence(getObjectId("MissionGroup\\ed"), 0, true)` multiplayer/IHI Fun.cs:264 (Com. Sentinal [M.I.B.])
  - [community] `playAnimSequence(getObjectId("MissionGroup\\D1"), 0, true)` multiplayer/IHI_Games.cs:111 (Com. Sentinal [M.I.B.])

## playDemo
- scripts: community 7; calls: community 7
- args: 1: community 7
  - arg 1: `"mods/ScriptGL/RenderContext"` 7
  - [community] `playDemo("mods/ScriptGL/RenderContext")` Nova_OpenGL.cs:701

## PlayerDropNavMarker
- scripts: dynamix 1, community 5; calls: dynamix 1, community 23
- args: 2: dynamix 1, community 23
  - arg 1: `%x` 18, `getPosition(%vid,x)` 4, `$Order::PosX` 1, `%vehicleID.x` 1
  - arg 2: `%y` 18, `getPosition(%vid,y)` 4, `$Order::PosY` 1, `%vehicleID.y` 1
  - [dynamix] `playerDropNavMarker($Order::PosX, $Order::PosY)` STARSIEG/AUTOEXEC.CS:33
  - [community] `playerDropNavMarker(getPosition(%vid,x),getPosition(%vid,y))` SQCGen.cs:430
  - [community] `playerDropNavMarker(%vehicleID.x, %vehicleID.y)` CnH_Testbed.cs:250

## playerFocusCamera
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 5, dynamix 10, installs 10, community 10
- args: 1: stock 5, dynamix 10, installs 10, community 10
  - arg 1: `$ME::camera` 28, `player` 7
  - [stock] `playerFocusCamera($ME::camera)` editor.cs:307
  - [dynamix] `playerFocusCamera(player)` editor.cs:513

## playerList
- scripts: community 4; calls: community 4
- args: 0: community 4
  - [community] `playerlist()` TDM_Bombardment.cs:2543 (/ {HM} Sabre -^)

## playerManager::getPlayer
- scripts: community 5; calls: community 15
- args: 1: community 15
  - arg 1: `%i` 10, `%iter` 5
  - [community] `playerManager::getPlayer(%iter)` Nova_NetLib.cs:1423
  - [community] `playerManager::getPlayer(%i)` Nova_NetLib.cs:19

## playerManager::getPlayerCount
- scripts: stock 6, dynamix 24, installs 12, community 522; calls: stock 12, dynamix 57, installs 12, community 2520
- args: 0: stock 12, dynamix 57, installs 12, community 2520
  - [stock] `playerManager::getPlayerCount()` missionStdLib.cs:883

## playerManager::getPlayerNum
- scripts: stock 6, dynamix 24, installs 12, community 514; calls: stock 13, dynamix 45, installs 12, community 2220
- args: 1: stock 13, dynamix 45, installs 12, community 2220
  - arg 1: `%i` 1458, `%p` 638, `randomInt( 0, playerManager::getPlayer..` 143, `0` 25, `%iter` 5 ... 14 other values
  - [stock] `playerManager::getPlayerNum(%i)` missionStdLib.cs:884
  - [stock] `playerManager::getPlayerNum(%p)` CTFstdLib.cs:351
  - [community] `playerManager::getPlayerNum(randomInt(0, playerManager::getPlayerCount()))` wilzuun-scripts-library-master/wilzuun/gameTypes/exterminate/ExtStdLib.cs:41 (^TFW^ Wilzuun)
  - [community] `playerManager::getPlayerNum(randomInt( 0, playerManager::getPlayerCount() - 1 ))` 1.MAPS/1.MAPS/WAR/pickplayer.cs:7

## playerManager::playerNumToVehicleId
- scripts: stock 30, dynamix 72, installs 5, community 396; calls: stock 44, dynamix 100, installs 6, community 1711
- args: 1: stock 44, dynamix 100, installs 6, community 1711
  - arg 1: `%player` 1475, `$playerNum` 97, `%player3` 61, `2049` 37, `%playerNum` 35 ... 25 other values
  - [stock] `playerManager::playerNumToVehicleId($missionObject.playerNum)` campaign/Cybrid (Advanced)/CB4.cs:95
  - [stock] `playerManager::playerNumToVehicleId(%curPlayerNum)` multiplayerStdLib.cs:555
  - [dynamix] `playerManager::playerNumToVehicleId(%destroyedNum)` multiplayer/SWARM_Mai_Lay_Dan.cs:250
  - [installs] `playerManager::playerNumToVehicleId(%player)` Starsiege/Multiplayer/tdm_ai_2_die_4.cs:213 (Louie McCrady (Hercasaurus Rex/Tyranny)
  - [community] `playerManager::playerNumToVehicleId($SEAIHumanBoot::playerNum)` mod/seai_human_support.cs:41
  - [community] `playerManager::playerNumToVehicleId(%player.selectPlayer)` RocksServerAdmin.cs:2361

## playerManager::vehicleIdToPlayerNum
- scripts: stock 37, dynamix 72, installs 13, community 884; calls: stock 90, dynamix 181, installs 136, community 6635
- args: 1: stock 90, dynamix 181, installs 136, community 6635
  - arg 1: `%vehicleId` 1549, `%object` 1499, `%scanner` 697, `%this` 611, `%who` 586 ... 63 other values
  - [stock] `playerManager::vehicleIdToPlayerNum(%attackerVehicleId)` multiplayer/Starsiege_Football.cs:274 (Brother Youth in Asia of the clan NHMK)
  - [stock] `playerManager::vehicleIdToPlayerNum(%trigger.special)` multiplayerStdLib.cs:439
  - [dynamix] `playerManager::vehicleIdToPlayerNum(%destroyerId)` STARSIEG/SCRIPTS/TAGSTDLI.CS:68
  - [installs] `playerManager::vehicleIdToPlayerNum(%destroyerVeh)` Starsiege/Multiplayer/tdm_ai_2_die_4.cs:157 (Louie McCrady (Hercasaurus Rex/Tyranny)
  - [community] `playerManager::vehicleIdToPlayerNum(%vehicle.guarding)` Harvest_StdLib_26.cs:1905
  - [community] `playerManager::vehicleIdToPlayerNum(%destroyed.clone)` RocksKlones.cs:844

## players
- scripts: community 2; calls: community 2
- args: 0: community 2
  - [community] `players()` quickchat.cs:2056

## playMovie
- scripts: dynamix 2; calls: dynamix 2; **also defined as a script function in the corpus**
- args: 0: dynamix 2
  - [dynamix] `playMovie()` STARSIEG/CAMPAIGN/HUMAN/HA1_THEO.CS:766

## playSound
- scripts: stock 12, dynamix 19, community 251; calls: stock 42, dynamix 49, community 1753
- args: 3: stock 37, dynamix 44, community 1674; 4: stock 3, dynamix 1, community 55; 6: stock 2, dynamix 4, community 24
  - arg 1: `0` 1173, `%player` 303, `%player2` 195, `%player1` 109, `%player3` 34 ... 10 other values
  - arg 2: `"sfx_quake.wav"` 282, `"sfx_electrical_bzzt.wav"` 233, `"explo3.wav"` 135, `"sfx_shrk.wav"` 128, `"sfx_fog.wav"` 123 ... 118 other values
  - arg 3: `IDPRF_2D` 1749, `IDPRF_NEAR` 44, `IDPRF_FIRE` 39, `IDPRF_FAR` 7, `"bullet_armor.wav"` 1 ... 4 other values
  - arg 4: `%x` 18, `$soundHigh` 14, `$soundLow` 14, `%object` 13, `1191` 10 ... 8 other values
  - arg 5: `%y` 18, `2429` 10, `$y` 1, `%Y` 1
  - arg 6: `%z` 18, `500` 10, `$z` 1, `%Z` 1
  - [stock] `playSound(0, IDSFX_TELEPORTER, IDPRF_NEAR, %object)` multiplayerStdLib.cs:125
  - [stock] `playSound(0, IDSFX_TELEPORTER, IDPRF_NEAR, %x, %y, %z)` multiplayer/multiplayerStdLib.cs:126
  - [dynamix] `playSound(0, "alarm2.wav", IDPRF_FIRE, 1191, 2429, 500)` campaign/Human/HA2.cs:484
  - [community] `playsound(%player, "Warn_Missl_lock.wav", IDPRF_2D)` TDM_Bombardment.cs:709 (/ {HM} Sabre -^)
  - [community] `playSound(%player2, "sfx_cybrid_com.wav", IDPRF_2D)` SS_Sorcery.cs:2054 (Com. Sentinal [M.I.B.])

## Popup::addLine
- scripts: stock 2, dynamix 3, installs 4, community 16; calls: stock 8, dynamix 13, installs 16, community 197
- args: 3: stock 8, dynamix 13, installs 16, community 197
  - arg 1: `HudElementSel` 96, `KeyPopup` 69, `%button` 7, `BrushDetail` 7, `MaterialList` 7 ... 10 other values
  - arg 2: `$terrainTypes[%i, description]` 14, `*IDSTR_NOVA_HUD_ALL` 8, `*IDSTR_NOVA_HUD_CHATBOX` 8, `*IDSTR_NOVA_HUD_CHATBOX_TEXT` 8, `*IDSTR_NOVA_HUD_DAMAGE_STATUS` 8 ... 95 other values
  - arg 3: `%p++` 96, `%i++` 69, `%i` 31, `%j` 28, `1` 2 ... 6 other values
  - [stock] `Popup::addLine(SkyType, $worldTypes[%wi, skyname, %i], %i)` newMission.cs:15
  - [stock] `Popup::addLine(MaterialList, Ted::getMaterialName(%j), %j)` editor.cs:397
  - [dynamix] `Popup::addLine(Terrains, $terrainTypes[%i, description], %i)` editor.cs:418
  - [installs] `Popup::addLine(WorldType, $worldTypes[%i, type], %i)` newmission.cs:8
  - [community] `Popup::addLine(HudElementSel, *IDSTR_NOVA_HUD_ALL, %p++)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:1220
  - [community] `Popup::addLine(HudElementSel, *IDSTR_NOVA_HUD_RADAR, %p++)` Nova_Lib.cs:1213

## Popup::clear
- scripts: stock 2, dynamix 3, installs 4, community 8; calls: stock 8, dynamix 13, installs 16, community 22
- args: 1: stock 8, dynamix 13, installs 16, community 22
  - arg 1: `%button` 7, `BrushDetail` 7, `MaterialList` 7, `SkyType` 7, `Terrains` 7 ... 6 other values
  - [stock] `Popup::clear(TerrainTypes)` editor.cs:376
  - [stock] `Popup::clear(TerrainType)` newMission.cs:19
  - [dynamix] `Popup::clear(MaterialList)` editor.cs:393
  - [installs] `Popup::clear(BrushDetail)` editor.cs:457
  - [community] `Popup::Clear(CatagoryItemPopup)` CDInterface.cs:216
  - [community] `Popup::clear(PlayerActions)` ServerAdmin.cs:135

## Popup::getSelected
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 3, dynamix 6, installs 6, community 6
- args: 1: stock 3, dynamix 6, installs 6, community 6
  - arg 1: `TEDModeOne` 7, `TEDModeTwo` 7, `Terrains` 7
  - [stock] `Popup::getSelected(TEDModeOne)` editor.cs:606
  - [dynamix] `Popup::getSelected(TEDModeTwo)` editor.cs:618
  - [installs] `Popup::getSelected(Terrains)` editor.cs:722

## Popup::setSelected
- scripts: stock 2, dynamix 3, installs 4, community 14; calls: stock 8, dynamix 13, installs 16, community 120
- args: 2: stock 8, dynamix 13, installs 16, community 120
  - arg 1: `HudElementSel` 96, `%button` 7, `BrushDetail` 7, `MaterialList` 7, `SkyType` 7 ... 8 other values
  - arg 2: `1` 12, `2` 9, `10` 8, `11` 8, `12` 8 ... 15 other values
  - [stock] `Popup::setSelected(MaterialList, Ted::getMaterialIndex())` editor.cs:398
  - [stock] `Popup::setSelected(TerrainType, $NM::terrainIndex)` newMission.cs:22
  - [dynamix] `Popup::setSelected(TerrainTypes, Ted::getTerrainType())` editor.cs:382
  - [installs] `Popup::setSelected(BrushDetail, Ted::getBrushDetail())` editor.cs:462
  - [community] `Popup::setSelected(WorldType, $NM::worldIndex)` scripts/scripts.vol/newMission.cs:9
  - [community] `Popup::SetSelected(KeybindModifierPopup,2)` CDInterface.cs:193

## PopupButton::makeCurrent
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `TEDModeOne` 7
  - [stock] `PopupButton::makeCurrent(TEDModeOne)` editor.cs:423

## postAction
- scripts: stock 1, dynamix 3, installs 4, community 29; calls: stock 4, dynamix 9, installs 14, community 86
- args: 2: community 2; 3: stock 4, dynamix 9, installs 14, community 84
  - arg 1: `EditorGui` 28, `%vehicleId` 18, `%vid` 16, `"PlayerSquad/SquadMate" @ %slot` 9, `"NamedGuiSet\\scriptGL_textureHasher"` 8 ... 11 other values
  - arg 2: `Attach` 28, `"Attach"` 21, `IDACTION_SHIELD_TRACK` 10, `IDACTION_ZOOM_ADJ` 8, `IDACTION_SHIELD_FOCUS_ADJ` 7 ... 14 other values
  - arg 3: `1` 41, `$ME::camera` 28, `655` 15, `-1` 8, `"+" @ %target` 6 ... 5 other values
  - [stock] `postAction(EditorGui, Attach, $ME::camera)` editor.cs:308
  - [dynamix] `postAction($playerId, IDACTION_STOP, 0.0)` training/training4.cs:374
  - [installs] `postAction($THIS, IDACTION_USE_SHIELD_CAPACITOR,1)` Starsiege/Multiplayer/MY SCRIPTS!!/IDEAS_txt.cs:4
  - [community] `postAction(%vehicleId, IDACTION_SHIELD_FOCUS_ADJ, 1)` duelStdLib.cs:855 (:e: Drake)
  - [community] `postAction($currentGUI @ "\\scriptGL", "Attach", 655)` Nova_LibExt.cs:537

## preLoad
- scripts: stock 2, dynamix 6, installs 4, community 7; calls: stock 2, dynamix 6, installs 4, community 7
- args: 0: stock 2, dynamix 6, installs 4, community 7
  - [stock] `preLoad()` stdlib.cs:187

## PreLoadExplosionTables
- scripts: stock 2, dynamix 6, installs 4, community 7; calls: stock 2, dynamix 6, installs 4, community 7
- args: 0: stock 2, dynamix 6, installs 4, community 7
  - [stock] `preLoadExplosionTables()` stdlib.cs:186

## preLoadFile
- scripts: stock 11, dynamix 12, community 1; calls: stock 62, dynamix 48, community 8
- args: 1: stock 62, dynamix 48, community 8
  - arg 1: `"cin_hb.ted#10.dtb"` 4, `"cin_hb.ted#11.dtb"` 4, `"cin_hb.ted#9.dtb"` 4, `"cin_HC.ted#13.dtb"` 3, `"cin_HC.ted#14.dtb"` 3 ... 59 other values
  - [stock] `preLoadFile("cin_hb3.ted#13.dtb")` campaign/Human/cin_HB3.cs:16
  - [stock] `preLoadFile("cin_he2.ted#11.dtb")` campaign/Human/CIN_HE2.cs:17
  - [dynamix] `preLoadFile("cin_hb3.ted#14.dtb")` campaign/Human/cin_HB3.cs:17
  - [community] `preLoadFile("mercury#13.dtb")` multiplayer/DUELS_11.cs:188

## preLoadMaterialList
- scripts: stock 1, dynamix 3; calls: stock 1, dynamix 3
- args: 1: stock 1, dynamix 3
  - arg 1: `*IDDML_SKY_MARS_DAY` 4
  - [stock] `preLoadMaterialList(*IDDML_SKY_MARS_DAY)` campaign/Human/cin_HB.cs:15

## purgeDebris
- scripts: stock 2, dynamix 5, installs 4, community 8; calls: stock 2, dynamix 5, installs 4, community 8
- args: 0: stock 2, dynamix 5, installs 4, community 8
  - [stock] `purgeDebris()` stdlib.cs:152

## purgeResources
- scripts: stock 1, dynamix 1, installs 2, community 19; calls: stock 2, dynamix 2, installs 4, community 106
- args: 0: stock 2, dynamix 2, installs 4, community 106
  - [stock] `purgeResources()` newMission.cs:84

## quit
- scripts: dynamix 1, community 2; calls: dynamix 4, community 4; **also defined as a script function in the corpus**
- args: 0: dynamix 4, community 4
  - [dynamix] `quit()` AUTOSTAR.CS:48

## randomfloat
- scripts: stock 6, dynamix 7, community 24; calls: stock 14, dynamix 23, community 73
- args: 2: stock 14, dynamix 23, community 73
  - arg 1: `0.2` 45, `0` 25, `0.0` 18, `0.75` 7, `0.5` 4 ... 4 other values
  - arg 2: `1.2` 45, `1.0` 12, `%when` 9, `0.1` 9, `2` 7 ... 8 other values
  - [stock] `randomFloat(0, %when)` multiplayerStdLib.cs:643
  - [stock] `randomFloat(0.0,0.1)` multiplayer/CTF_Titanic_Assault.cs:227 (Chupie Doll & Youth in Asia)
  - [dynamix] `randomFloat(0.2,1.2)` campaign/Human/HA5.cs:330
  - [community] `randomFloat(0.05,0.075)` RC_Rampage.cs:996 (Gen. Raven [M.I.B.])
  - [community] `randomFloat(0.0,1.0)` CTF_Titanic_Assault.cs:571

## randomInt
- scripts: stock 41, dynamix 76, installs 10, community 585; calls: stock 232, dynamix 374, installs 30, community 3765; **also defined as a script function in the corpus**
- args: 2: stock 232, dynamix 374, installs 30, community 3765
  - arg 1: `1` 1463, `0` 610, `20` 142, `%OVbaseX-%maxRange` 126, `%OVbaseY-%maxRange` 126 ... 250 other values
  - arg 2: `4` 308, `3` 205, `5` 196, `10` 194, `2` 179 ... 309 other values
  - [stock] `randomInt((0 - %source.range), %source.range)` missionStdLib.cs:1342
  - [stock] `randomInt(1, %playersOnField)` multiplayer/Starsiege_Football.cs:773 (Brother Youth in Asia of the clan NHMK)
  - [dynamix] `randomInt(-%dist/5,%dist/5)` campaign/Cybriden/cd3.cs:236
  - [installs] `randomInt(%source.minTime, %source.maxTime)` missionstdlib.cs:1353
  - [community] `randomInt(%x - $MImaxDistance, %x + $MImaxDistance)` MI_SandD_StdLib.cs:389
  - [community] `randomInt($AmbientChannelLow, $AmbientChannelHigh)` scripts/OVStdLib.cs:1076 (Orogogus, [OF] Pincushion, SDS Dolf Kooz)

## reactorInfo1
- scripts: stock 1, dynamix 6, installs 2, community 12; calls: stock 12, dynamix 72, installs 24, community 150; **also defined as a script function in the corpus**
- args: 6: community 12; 7: stock 12, dynamix 72, installs 24, community 138
  - arg 1: `IDREA_CYB4` 20, `IDREA_CYB1` 19, `IDREA_CYB2` 19, `IDREA_CYB3` 19, `IDREA_CYB5` 19 ... 33 other values
  - arg 2: `IDREA_CYB4_L` 20, `IDREA_CYB1_L` 19, `IDREA_CYB2_L` 19, `IDREA_CYB3_L` 19, `IDREA_CYB5_L` 19 ... 33 other values
  - arg 3: `"huReactorL2_S.bmp"` 24, `"cyReactorL2_S.bmp"` 22, `"cyReactorL1_S.bmp"` 21, `"cyReactorM1_S.bmp"` 21, `"cyReactorS2_S.bmp"` 21 ... 11 other values
  - arg 4: `"huReactorL2_SD.bmp"` 24, `"cyReactorL2_SD.bmp"` 22, `"cyReactorL1_SD.bmp"` 21, `"cyReactorM1_SD.bmp"` 21, `"cyReactorS2_SD.bmp"` 21 ... 11 other values
  - arg 5: `"huReactorL2_L.bmp"` 24, `"cyReactorL2_L.bmp"` 22, `"cyReactorL1_L.bmp"` 21, `"cyReactorM1_L.bmp"` 21, `"cyReactorS2_L.bmp"` 21 ... 12 other values
  - arg 6: `"huReactorL2_LD.bmp"` 24, `"cyReactorL2_LD.bmp"` 22, `"cyReactorL1_LD.bmp"` 21, `"cyReactorM1_LD.bmp"` 21, `"cyReactorS2_LD.bmp"` 21 ... 12 other values
  - arg 7: `IDCSPEC_REA_CYB4` 19, `IDCSPEC_REA_CYB1` 18, `IDCSPEC_REA_CYB2` 18, `IDCSPEC_REA_CYB3` 18, `IDCSPEC_REA_CYB5` 18 ... 33 other values
  - [stock] `reactorInfo1(IDREA_HUM1, IDREA_HUM1_L, "huReactorS1_S.bmp", "huReactorS1_SD.bmp", "huReactorS1_L.bmp", "huReactorS1_LD.bmp", IDCSPEC_REA_HUM1)` datReactor.cs:9
  - [dynamix] `reactorInfo1(IDREA_HUM5, IDREA_HUM5_L, "huReactorL1_S.bmp", "huReactorL1_SD.bmp", "huReactorL1_L.bmp", "huReactorL1_LD.bmp", IDCSPEC_REA_HUM5)` datReactor.cs:57
  - [installs] `reactorInfo1(IDREA_HUM6, IDREA_HUM6_L, "huReactorL2_S.bmp", "huReactorL2_SD.bmp", "huReactorL2_L.bmp", "huReactorL2_LD.bmp", IDCSPEC_REA_HUM6)` datreactor.cs:69
  - [community] `reactorInfo1(IDREA_HUM1, IDREA_HUM1_L, "huReactorS1_S.bmp", "huReactorS1_SD.bmp", "huReactorS1_L.bmp", "huReactorS1_LD.bmp")` datReactor.cs:9
  - [community] `reactorInfo1(IDREA_HUM24, IDREA_HUM24_L, "battery_S.bmp", "battery_SD.bmp", "battery_L.bmp", "battery_LD.bmp", IDCSPEC_REA_HUM24)` Unleashed/Main/datReactor.cs:50 ({[RS]}~RedPhoenix~)

## reactorInfo2
- scripts: stock 1, dynamix 6, installs 2, community 12; calls: stock 12, dynamix 72, installs 24, community 150; **also defined as a script function in the corpus**
- args: 5: community 12; 6: stock 12, dynamix 72, installs 24, community 138
  - arg 1: `1` 115, `2` 40, `5` 23, `3` 22, `6` 22 ... 5 other values
  - arg 2: `H` 122, `C` 119, `A` 3, `X` 2, `233` 1 ... 11 other values
  - arg 3: `588` 22, `845` 13, `438` 12, `450` 12, `575` 12 ... 82 other values
  - arg 4: `3.0` 32, `4.0` 32, `5.5` 30, `4.5` 16, `10.0` 15 ... 36 other values
  - arg 5: `s` 133, `m` 67, `L` 42, `X` 4, `1075` 1 ... 11 other values
  - arg 6: `730` 22, `365` 13, `1110` 12, `420` 12, `460` 12 ... 70 other values
  - [stock] `reactorInfo2(5 , H , 845 , 10.0 , L , 1110)` datReactor.cs:72
  - [dynamix] `reactorInfo2(5 , H , 2535 , 10.0 , L , 1110)` datReactor.cs:72
  - [installs] `reactorInfo2(1 , H , 410 , 3.0 , s , 460)` datreactor.cs:12
  - [community] `reactorInfo2(10 , C , 1000 , 1.0 , S , 10000)` sspw_mods/xj9/DatReactor.cs:167
  - [community] `reactorInfo2(8 , H , 1045 , 13.0 , L , 1220)` sspw_mods/Krystal_Mod/datReactor.cs:104

## reCalcCRC
- scripts: stock 1, dynamix 1, installs 2, community 3; calls: stock 2, dynamix 2, installs 4, community 6
- args: 0: stock 2, dynamix 2, installs 4, community 6
  - [stock] `reCalcCRC()` newMission.cs:142

## redrop
- scripts: stock 2, installs 8, community 253; calls: stock 4, installs 21, community 490
- args: 1: stock 4, installs 21, community 490
  - arg 1: `%this` 173, `%herc` 129, `%vehicle` 33, `%object` 25, `%v` 14 ... 74 other values
  - [stock] `redrop(%this)` multiplayer/CTF_Titanic_Assault.cs:106 (Chupie Doll & Youth in Asia)
  - [installs] `reDrop($randomVehicle)` Starsiege/Multiplayer/mkswar1.cs:813
  - [community] `reDrop(%randomVehicle)` Starsiege - Server (SSP 7-1-2021)/scripts/randomVehicleMaker.cs:78
  - [community] `redrop(%vehicleId)` SS_Millionaire.cs:92 (Com. Sentinal [M.I.B.])

## regEqual
- scripts: stock 1, dynamix 1, installs 2, community 5; calls: stock 1, dynamix 1, installs 2, community 5
- args: 3: stock 1, dynamix 1, installs 2, community 5
  - arg 1: `"/HKEY_LOCAL_MACHINE/Software/Dynamix/..` 9
  - arg 2: `"InstallType"` 9
  - arg 3: `"OEM"` 9
  - [stock] `regEqual("/HKEY_LOCAL_MACHINE/Software/Dynamix/Starsiege", "InstallType", "OEM")` Gui.Strings.cs:1170

## registerCdAudioTrack
- scripts: stock 1, dynamix 1, installs 2; calls: stock 12, dynamix 12, installs 34
- args: 2: stock 12, dynamix 12, installs 34
  - arg 1: `4` 7, `2` 6, `5` 6, `3` 5, `10` 3 ... 12 other values
  - arg 2: `"Cyberntx"` 4, `"Gnash"` 4, `"Mechsoul"` 4, `"Newtech"` 4, `"Purge"` 4 ... 13 other values
  - [stock] `registerCdAudioTrack(4, "CloudBurst")` CDAudioTracks.cs:24
  - [dynamix] `registerCdAudioTrack(4, "Mechsoul")` scripts/CDAudioTracks.cs:10
  - [installs] `registerCdAudioTrack(13, "Cyberntx")` cdaudiotracks.cs:16

## regOk
- scripts: stock 1, dynamix 3, community 8; calls: stock 1, dynamix 3, community 8
- args: 2: stock 1, dynamix 3, community 8
  - arg 1: `"/HKEY_LOCAL_MACHINE/Software/Dynamix/..` 12
  - arg 2: `"PATH"` 12
  - [stock] `regOk("/HKEY_LOCAL_MACHINE/Software/Dynamix/Starsiege", "PATH")` console.cs:168

## reloadObject
- scripts: stock 8, dynamix 30, installs 2, community 340; calls: stock 11, dynamix 42, installs 2, community 1309
- args: 2: stock 11, dynamix 42, installs 2, community 1309
  - arg 1: `%who` 382, `%object` 192, `%vehicleId` 128, `$hotseat` 120, `%destroyer` 95 ... 63 other values
  - arg 2: `5000` 533, `10000` 269, `50000` 129, `99999` 108, `100` 50 ... 40 other values
  - [stock] `reloadObject("MissionGroup/Imps/Artillery", 100)` campaign/Cybrid (Advanced)/CE2.cs:490
  - [stock] `reloadObject(%object, %ammoRate)` multiplayerStdLib.cs:389
  - [dynamix] `reloadObject($playerId, 10000)` campaign/Cybride/CC1.cs:28
  - [installs] `reloadObject(%object, 10.0)` missionstdlib.cs:1099
  - [community] `reloadObject("MissionGroup\\group"@%player, 5000)` C&D Deepest Darkness.cs:395 (Gen. Raven [M.I.B.])
  - [community] `reloadObject(%vid,$IAI::HumanReloadTrickle)` iai/iai.cs:142 ([OF] Pincushion)

## remoteEval
- scripts: community 24; calls: community 571
- args: 2: community 22; 3: community 349; 4: community 132; 5: community 26; 6: community 34; 7: community 2; 8: community 1; 9: community 1; 13: community 2; 33: community 1; 34: community 1
  - arg 1: `%cli` 397, `%playerID` 71, `2048` 43, `playerManager::getPlayerNum(%i)` 40, `%player` 10 ... 5 other values
  - arg 2: `"eval"` 14, `modloader::validateFile` 11, `modloader::setCockpitCameraPosition` 10, `modloader::newBeam` 9, `modloader::newBomb` 9 ... 138 other values
  - arg 3: `%netArgs` 316, `%id` 18, `%weaponID` 17, `%terrainFilePath` 11, `"ping"` 9 ... 44 other values
  - arg 4: `%shortTagString` 28, `%bool` 20, `%identityTagString` 16, `$Net::beamProjectileData[%i, impactTags]` 8, `$Net::bombProjectileData[%i, impactTags]` 8 ... 37 other values
  - arg 5: `%longTagString` 28, `%question` 6, `$cameraXYZ[2]` 5, `%xPos` 5, `%z` 5 ... 8 other values
  - arg 6: `%descriptionTagString` 24, `%yPos` 5, `%drone` 4, `%label1` 3, `%soundTAG` 2 ... 4 other values
  - arg 7: `%label2` 3, `%health` 2, `$SkirmishNplayers` 1, `$SkirmishPassword` 1, `%dat3` 1
  - arg 8: `%techBase` 2, `$SkirmishMission` 1, `$SkirmishPassword` 1, `%options` 1, `%options1` 1
  - [community] `remoteEval(2048, Net::requestServerMod, $modIndex++)` Nova_NetLib.cs:3544
  - [community] `remoteEval(%playerID, modloader::flushClientSounds)` Nova_NetLib.cs:1078

## removeGeneralOrder
- scripts: stock 11, dynamix 26, installs 2, community 15; calls: stock 38, dynamix 81, installs 38, community 112
- args: 1: stock 38, dynamix 81, installs 38, community 112
  - arg 1: `*IDSTR_ORDER_CD3_1` 16, `*IDSTR_ORDER_HB4_1` 14, `*IDSTR_ORDER_HB4_2` 14, `*IDSTR_ORDER_HC2_1` 14, `*IDSTR_ORDER_HC2_2` 14 ... 43 other values
  - [stock] `removeGeneralOrder(*IDSTR_ORDER_HA4_1)` campaign/Human/HA4.cs:746
  - [stock] `removeGeneralOrder(*IDSTR_ORDER_HC2_1)` campaign/Human/HC2.cs:538
  - [dynamix] `removeGeneralOrder("Online Turret" @ %orderNum)` STARSIEG/CAMPAIGN/HUMAN/HC3_CAGE.CS:665
  - [installs] `removeGeneralOrder(*IDSTR_ORDER_HA2_1)` missionstdlib.cs:1206
  - [community] `removeGeneralOrder("SEAI: Restore normal squad fire")` generated/Campaign/Human/seai_human_engagement_ui.cs:25
  - [community] `removeGeneralOrder($SEAIHumanEngageUI::yesLabel)` mod/seai_human_transition.cs:42

## removeSquadOrder
- scripts: stock 1, dynamix 1, installs 2, community 4; calls: stock 7, dynamix 20, installs 14, community 31
- args: 1: stock 7, dynamix 20, installs 14, community 31
  - arg 1: `*IDSTR_SQORDER_1` 7, `*IDSTR_SQORDER_2` 7, `*IDSTR_SQORDER_3` 7, `*IDSTR_SQORDER_4` 7, `*IDSTR_SQORDER_5` 7 ... 23 other values
  - [stock] `removeSquadOrder(*IDSTR_SQORDER_1)` missionStdLib.cs:1553
  - [dynamix] `removeSquadOrder("Formation (CUSTOM)")` AutoExec.cs:156
  - [installs] `removeSquadOrder(*IDSTR_SQORDER_2)` missionstdlib.cs:1554
  - [community] `removeSquadOrder(*IDSTR_SQORDER_3)` QSS_libSequence_Haunts.cs:256
  - [community] `removeSquadOrder(*IDSTR_SQORDER_4)` scripts/scripts.vol/missionStdLib.cs:1556

## renameObject
- scripts: installs 2, community 21; calls: installs 32, community 113
- args: 2: installs 32, community 113
  - arg 1: `Nova::findGuiTagControl($currentGUI, I..` 54, `%InspectTagListObject` 12, `getNextObject("NamedGuiSet\\HudDLGChat..` 7, `%object` 6, `Nova::findGuiTagControl(OptionsGUI, ID..` 6 ... 26 other values
  - arg 2: `"InspectTagListObject" @ %i++` 12, `"PrimaryButtons"` 12, `"HudDLGChatInput"` 7, `%name` 7, `OptionsGUI_fullscreenModeBox` 6 ... 32 other values
  - [installs] `RenameObject($ContextPosition,ContextPosition)` editor.cs:192
  - [community] `renameObject(%playerID, %playerID @ "_Net::PacketStream")` Nova_NetLib.cs:18
  - [community] `renameObject(getNextObject(ProfileGUI,0),"PrimaryButtons")` Nova_LibExt.cs:1162

## resetGhostManager
- scripts: stock 2, dynamix 9, installs 4, community 8; calls: stock 2, dynamix 9, installs 4, community 8
- args: 0: stock 2, dynamix 9, installs 4, community 8
  - [stock] `resetGhostManager()` stdlib.cs:188

## resetLastHitBy
- scripts: stock 2, dynamix 2, community 44; calls: stock 4, dynamix 4, community 46
- args: 1: stock 4, dynamix 4, community 46
  - arg 1: `%vehicleId` 27, `%curVehicle` 10, `%thisherc` 7, `%offender` 5, `%destroyer` 3 ... 2 other values
  - [stock] `resetLastHitBy(%curVehicle)` multiplayerStdLib.cs:569
  - [stock] `resetLastHitBy(%offender)` multiplayer/multiplayerStdLib.cs:197
  - [community] `resetLastHitBy(%vehicleId)` C&D Deepest Darkness.cs:2541 (Gen. Raven [M.I.B.])
  - [community] `resetLastHitBy(%destroyer)` Harvest_StdLib_26.cs:443

## resetPlayerManager
- scripts: stock 2, dynamix 9, installs 4, community 8; calls: stock 2, dynamix 9, installs 4, community 8
- args: 0: stock 2, dynamix 9, installs 4, community 8
  - [stock] `resetPlayerManager()` stdlib.cs:153

## resetSimTimer
- scripts: stock 1, dynamix 2, installs 2, community 4; calls: stock 1, dynamix 2, installs 2, community 4
- args: 0: stock 1, dynamix 2, installs 2, community 4
  - [stock] `resetSimTimer()` stdlib.cs:172

## saveFileAs
- scripts: community 2; calls: community 3
- args: 3: community 2; 5: community 1
  - arg 1: `"GLEdit::File"` 2, `Show::diskFile` 1
  - arg 2: `"Control Group (*.grp"` 1, `"DTS shape files"` 1, `"GUI (*.gui)"` 1
  - arg 3: `"*.dts"` 1, `"*.grp"` 1, `"*.gui"` 1
  - arg 4: `"Dialog (*.dlg)"` 1
  - arg 5: `"*.dlg"` 1
  - [community] `saveFileAs(Show::diskFile, "DTS shape files", "*.dts")` dbshow/show2.cs:92
  - [community] `SaveFileAs("GLEdit::File","Control Group (*.grp","*.grp")` GLToolbar.cs:147

## saveTerrain
- scripts: stock 2, dynamix 9, installs 4, community 7; calls: stock 2, dynamix 9, installs 4, community 7
- args: 2: stock 2, dynamix 9, installs 4, community 7
  - arg 1: `"Terrain"` 15, `"terrain"` 6, `Terrain` 1
  - arg 2: `$tedVol` 16, `%tedVol` 6
  - [stock] `saveTerrain("Terrain", $tedVol)` stdlib.cs:253
  - [stock] `saveTerrain("terrain", %tedVol)` newMission.cs:140
  - [community] `saveTerrain(Terrain, $tedVol)` stdlib.cs:326

## say
- scripts: stock 63, dynamix 136, installs 11, community 1284; calls: stock 500, dynamix 1217, installs 260, community 25094
- args: 1: community 1; 2: dynamix 5, community 40; 3: stock 237, dynamix 571, installs 44, community 18742; 4: stock 251, dynamix 601, installs 216, community 6310; 5: stock 9, dynamix 25; 6: stock 3, dynamix 6, community 1; 7: dynamix 9
  - arg 1: `%player` 8386, `0` 8145, `"Everybody"` 4989, `%this` 1143, `%playerId` 711 ... 108 other values
  - arg 2: `0` 8609, `%player` 6478, `1` 4909, `1234` 1350, `2` 897 ... 233 other values
  - arg 3: `""` 1379, `%txt` 988, `%message` 444, `"GEN_OC01.wav"` 252, `"The leader, " @ %object.name @ ", is ..` 240 ... 5983 other values
  - arg 4: `"friend_struct_des.wav"` 519, `"ene_struct_dest.wav"` 470, `"alarm2.wav"` 434, `"sfx_electrical_bzzt.wav"` 246, `"rules_violated.wav"` 142 ... 2121 other values
  - arg 5: `1` 21, `"HA3_1DS03.wav"` 6, `1.0` 6, `"GEN_HAR02.wav"` 3, `"GEN_HAR06.wav"` 3 ... 6 other values
  - arg 6: `"HA3_1DS04.wav"` 6, `"GEN_HAR03.wav"` 3, `"GEN_HAR07.wav"` 3, `1` 3, `"GEN_HAR04.wav"` 2 ... 1 other values
  - arg 7: `"GEN_HAR04.wav"` 3, `"GEN_HAR08.wav"` 3, `1` 3
  - [stock] `Say(0, 0, "WARNING: Meteor shower detected!")` multiplayer/DM_Impact.cs:80 (Chupie Doll & Youth in Asia)
  - [stock] `Say(%sayTo, %sayTo, *IDMULT_YOU_KILLED_BUDDHA)` multiplayer/DM_Terran_Conquest.cs:34 (Chupie Doll & Youth in Asia)
  - [dynamix] `Say(0, $king, getName( $king ) @ " is king.")` multiplayer/KOTHstdLib.cs:135
  - [installs] `say(%object, 0, "Entering repair area.")` missionstdlib.cs:1070
  - [community] `say(0,1,%a @ " wants to fight against " @ %p)` mills maps/DM_Mills_and_Snows_Place.cs:143 (*~Milliardo~* & TAO~Ldr. Snowman)
  - [community] `say(%player, 0, %description[%scanned.lobby])` MercsIncMarsA.cs:643 (Orogogus)

## say3D
- scripts: stock 1, installs 2, community 4; calls: stock 1, installs 2, community 4
- args: 8: stock 1, installs 2, community 4
  - arg 1: `0` 7
  - arg 2: `%source` 7
  - arg 3: `""` 7
  - arg 4: `%source.soundFile[%soundIndex]` 7
  - arg 5: `%source.soundProfile[%soundIndex]` 7
  - arg 6: `%x` 7
  - arg 7: `%y` 7
  - arg 8: `%z` 7
  - [stock] `say3D(0, %source, "", %source.soundFile[%soundIndex], %source.soundProfile[%soundIndex], %x, %y, %z)` missionStdLib.cs:1348

## scanXFlush
- scripts: community 2; calls: community 4
- args: 0: community 4
  - [community] `scanXFlush()` Mods/German.cs:35

## scanXLoad
- scripts: community 2; calls: community 4
- args: 1: community 4
  - arg 1: `"Mods\\French\\" @ $consoleWorld::appe..` 2, `"Mods\\german\\" @ $consoleWorld::appe..` 2
  - [community] `scanXLoad("Mods\\german\\" @ $consoleWorld::appendedSearchPath @ "\\scanX.ddb")` Mods/German.cs:36
  - [community] `scanXLoad("Mods\\French\\" @ $consoleWorld::appendedSearchPath @ "\\scanX.ddb")` Mods/French.cs:36

## scanXWrite
- scripts: stock 2, community 5; calls: stock 2, community 5
- args: 1: stock 2, community 5
  - arg 1: `"campaign\\cybrid (Advanced)\\ScanX.ddb"` 2, `"campaign\\human\\ScanX.ddb"` 2, `"ScanX.ddb"` 1, `"campaign\\Humain\\ScanX.ddb"` 1, `"campaign\\cybride\\ScanX.ddb"` 1
  - [stock] `scanxWrite("campaign\\cybrid (Advanced)\\ScanX.ddb")` campaign/Cybrid (Advanced)/scanX.cs:1393
  - [stock] `scanxWrite("campaign\\human\\ScanX.ddb")` campaign/Human/scanX.cs:2161
  - [community] `scanxWrite("campaign\\cybride\\ScanX.ddb")` Mods/French/Campaign/Cybrid (Advanced)/scanX.cs:1712
  - [community] `scanxWrite("campaign\\Humain\\ScanX.ddb")` Mods/French/Campaign/Human/scanX.cs:2507

## schedule
- scripts: stock 63, dynamix 131, installs 18, community 926; calls: stock 1536, dynamix 2936, installs 235, community 21435
- args: 1: stock 1, dynamix 2; 2: stock 1535, dynamix 2934, installs 235, community 21435
  - arg 1: `"goUp(" @ %scanner @ ");"` 588, `"missionEndConditionMet();"` 548, `"healObject("@%vehicleid@",50000);"` 400, `%func` 350, `"missionFailed();"` 242 ... 5221 other values
  - arg 2: `5` 1784, `1` 1760, `3` 1703, `10` 1466, `2` 1115 ... 729 other values
  - [stock] `schedule("fadeEvent( 0, in, 1.5, 0, 0, 0 );", 1.5)` campaign/Human/HA2.cs:382
  - [stock] `schedule("fadeEvent( 0, in, 0.5, 0, 0, 0 );", 4.5)` campaign/Human/cin_HB.cs:94
  - [dynamix] `schedule("turretOnlined(" @ %turretId @ ");",30.0)` campaign/Human/hc3.cs:599
  - [installs] `schedule(%globalVarName @ " = " @ %clone @ ";", 0)` Starsiege/Multiplayer/mkswar1.cs:740
  - [community] `schedule("fadeEvent("@%player2@",in,20,3,3,3);",1)` C&D Deepest Darkness.cs:709 (Gen. Raven [M.I.B.])
  - [community] `schedule("fadeEvent("@%player2@",in,20,3,3,3);",2)` C&D Antipode.cs:708 (Gen. Raven [M.I.B.])

## screenShot
- scripts: community 2; calls: community 2
- args: 1: community 2
  - arg 1: `simCanvas` 2
  - [community] `screenShot(simCanvas)` SQCGen.cs:609

## sensorInfo1
- scripts: stock 1, dynamix 5, installs 2, community 13; calls: stock 18, dynamix 90, installs 36, community 211; **also defined as a script function in the corpus**
- args: 6: community 18; 7: stock 18, dynamix 90, installs 36, community 193
  - arg 1: `IDSEN_CYB1` 19, `IDSEN_CYB2` 19, `IDSEN_CYB3` 19, `IDSEN_CYB9` 19, `IDSEN_HUM1` 19 ... 32 other values
  - arg 2: `IDSEN_CYB1_L` 19, `IDSEN_CYB2_L` 19, `IDSEN_CYB3_L` 19, `IDSEN_CYB9_L` 19, `IDSEN_HUM1_L` 19 ... 32 other values
  - arg 3: `"huSensor3_S.bmp"` 24, `"cyThermsensor_S.bmp"` 22, `"cySensorL1_S.bmp"` 20, `"huSensorM1_S.bmp"` 20, `"huSensorS1_S.bmp"` 20 ... 14 other values
  - arg 4: `"huSensor3_SD.bmp"` 24, `"cyThermsensor_SD.bmp"` 22, `"cySensorL1_SD.bmp"` 20, `"huSensorM1_SD.bmp"` 20, `"huSensorS1_SD.bmp"` 20 ... 14 other values
  - arg 5: `"huSensor3_L.bmp"` 24, `"cyThermsensor_L.bmp"` 22, `"cySensorL1_L.bmp"` 20, `"huSensorM1_L.bmp"` 20, `"huSensorS1_L.bmp"` 20 ... 15 other values
  - arg 6: `"huSensor3_LD.bmp"` 24, `"cyThermsensor_LD.bmp"` 22, `"cySensorL1_LD.bmp"` 20, `"huSensorM1_LD.bmp"` 20, `"huSensorS1_LD.bmp"` 20 ... 15 other values
  - arg 7: `IDCSPEC_SEN_CYB1` 18, `IDCSPEC_SEN_CYB2` 18, `IDCSPEC_SEN_CYB3` 18, `IDCSPEC_SEN_CYB9` 18, `IDCSPEC_SEN_HUM1` 18 ... 31 other values
  - [stock] `sensorInfo1(IDSEN_CYB7, IDSEN_CYB7_L, "cySensor3_S.bmp", "cySensor3_SD.bmp", "cySensor3_L.bmp", "cySensor3_LD.bmp", IDCSPEC_SEN_CYB7)` datSensor.cs:271
  - [dynamix] `sensorInfo1(IDSEN_CYB8, IDSEN_CYB8_L, "cySensor4_S.bmp", "cySensor4_SD.bmp", "cySensor4_L.bmp", "cySensor4_LD.bmp", IDCSPEC_SEN_CYB8)` scripts/datSensor.cs:287
  - [installs] `sensorInfo1(IDSEN_HUM13, IDSEN_HUM13_L, "huSensor3_S.bmp", "huSensor3_SD.bmp", "huSensor3_L.bmp", "huSensor3_LD.bmp", IDCSPEC_SEN_HUM7)` datsensor.cs:111
  - [community] `sensorInfo1(IDSEN_CYB7, IDSEN_CYB7_L, "cySensor3_S.bmp", "cySensor3_SD.bmp", "cySensor3_L.bmp", "cySensor3_LD.bmp")` datSensor.cs:271
  - [community] `sensorInfo1(IDSEN_TZD1, IDSEN_TZD1_L, "flares_S.bmp", "flares_SD.bmp", "gpsa_L.bmp", "gpsa_LD.bmp", IDCSPEC_SEN_TZD1)` datComponentsTarazedi.cs:88

## sensorInfo2
- scripts: stock 1, dynamix 5, installs 2, community 13; calls: stock 18, dynamix 90, installs 36, community 211; **also defined as a script function in the corpus**
- args: 5: community 18; 6: stock 18, dynamix 90, installs 36, community 193
  - arg 1: `3` 106, `2` 104, `4` 77, `1` 62, `10` 5 ... 1 other values
  - arg 2: `C` 162, `H` 161, `A` 7, `X` 7, `1121` 2 ... 8 other values
  - arg 3: `214` 24, `208` 13, `250` 13, `114` 12, `117` 12 ... 84 other values
  - arg 4: `2.5` 86, `1.5` 69, `1.0` 38, `0.5` 34, `2.0` 33 ... 16 other values
  - arg 5: `M` 146, `s` 146, `L` 39, `X` 6, `220` 2 ... 8 other values
  - arg 6: `1250` 39, `250` 28, `750` 28, `506` 27, `1000` 26 ... 61 other values
  - [stock] `sensorInfo2(3 , H , 143 , 2.5 , s , 1250)` datSensor.cs:34
  - [dynamix] `sensorInfo2(3 , H , 1054 , 3.5 , M , 1917)` scripts/datSensor.cs:82
  - [installs] `sensorInfo2(2 , H , 181 , 2.0 , s , 1000)` datsensor.cs:50
  - [community] `sensorInfo2(10 , C , 1000 , 1.0 , S , 10000)` sspw_mods/xj9/DatSensor.cs:322
  - [community] `sensorInfo2(10 , X , 1000 , 5.0 , X , 2500)` X ModSet 1/datSensor.cs:162

## sensorMode
- scripts: stock 1, dynamix 5, installs 2, community 13; calls: stock 36, dynamix 180, installs 72, community 420; **also defined as a script function in the corpus**
- args: 13: stock 36, dynamix 180, installs 72, community 420
  - arg 1: `a` 354, `p` 354
  - arg 2: `0.35` 131, `0.60` 93, `0.30` 74, `0.70` 74, `0.55` 73 ... 12 other values
  - arg 3: `500` 112, `1000` 84, `700` 71, `900` 61, `1200` 52 ... 29 other values
  - arg 4: `-0.10` 263, `-0.50` 186, `-0.30` 149, `-0.20` 46, `-0.70` 18 ... 6 other values
  - arg 5: `0.00` 290, `-0.30` 288, `-0.05` 39, `-0.20` 36, `-0.10` 21 ... 8 other values
  - arg 6: `-0.10` 325, `-0.20` 164, `0.00` 139, `-0.15` 41, `-0.30` 18 ... 6 other values
  - arg 7: `0.10` 270, `0.20` 181, `0.05` 93, `0.03` 39, `0.04` 39 ... 7 other values
  - arg 8: `0.20` 304, `0.30` 145, `0.10` 130, `0.50` 42, `0.40` 36 ... 8 other values
  - [stock] `sensorMode(p, 0.30 , 500 , -0.30 , 0.00 , -0.20 , 0.20 , 0.40 , 0.70 , -0.60 , 0.30 , 0.20 , -0.60)` datSensor.cs:12
  - [dynamix] `sensorMode(p, 0.30 , 500 , -0.50 , 0.00 , -0.20 , 0.10 , 0.20 , 0.50 , -0.60 , 0.20 , 0.10 , -0.40)` scripts/datSensor.cs:28
  - [installs] `sensorMode(p, 0.35 , 700 , -0.50 , 0.00 , -0.20 , 0.20 , 0.30 , 0.60 , -0.60 , 0.30 , 0.20 , -0.40)` datsensor.cs:44
  - [community] `sensorMode(p, 0.60, 3200, -0.2, 0.0, -0.2, 0.2, 0.4, 0.6, -4.0, 0.2, 0.2, -0.4)` datComponentsTarazedi.cs:87
  - [community] `sensorMode(p, 0.30, 600, -0.50, 0.00, -0.10, 0.20, 0.30, 0.60, -0.60, 0.20, 0.20, -0.40)` Unleashed/Main/datSensor.cs:41 ({[RS]}~RedPhoenix~)

## serverInitScoreBoard
- scripts: stock 4, dynamix 22, installs 11, community 281; calls: stock 4, dynamix 22, installs 11, community 281
- args: 0: stock 4, dynamix 22, installs 11, community 281
  - [stock] `serverInitScoreBoard()` CTFstdLib.cs:822

## serverResetScores
- scripts: stock 2, dynamix 9, installs 4, community 8; calls: stock 2, dynamix 9, installs 4, community 8
- args: 0: stock 2, dynamix 9, installs 4, community 8
  - [stock] `serverResetScores()` stdlib.cs:190

## setAnimSequence
- scripts: stock 2, dynamix 3, community 3; calls: stock 4, dynamix 6, community 3
- args: 3: stock 4, dynamix 6, community 3
  - arg 1: `"MissionGroup\\dropship\\dropship1"` 6, `"MissionGroup/Thumper/ThumpEffect1"` 2, `"MissionGroup/Thumper/ThumpEffect2"` 2, `$d3` 1, `$s1` 1 ... 1 other values
  - arg 2: `0` 7, `0.0` 6
  - arg 3: `0` 4, `0.4` 3, `1.0` 3, `false` 3
  - [stock] `setAnimSequence("MissionGroup/Thumper/ThumpEffect1",0,0)` campaign/Human/HB4.CS:415
  - [stock] `setAnimSequence("MissionGroup\\dropship\\dropship1", 0.0, 0.4)` campaign/Human/cin_HB3.cs:27
  - [dynamix] `setAnimSequence("MissionGroup/Thumper/ThumpEffect2",0,0)` campaign/Menschen/HB4.CS:416
  - [community] `setAnimSequence($zGen, 0, false)` multiplayer/IHI_CARGO.cs:127
  - [community] `setAnimSequence($s1,0,false)` multiplayer/TDM_City_on_Edge.cs:717

## setButtonHelp
- scripts: community 3; calls: community 29
- args: 3: community 29
  - arg 1: `$GLEdit::Toolbar` 19, `DtsMenu` 4, `LightMenu` 4, `terrainBar` 2
  - arg 2: `"Add Blue Light"` 1, `"Add Green Light"` 1, `"Add Light"` 1, `"Add Red Light"` 1, `"Animation Speed"` 1 ... 24 other values
  - arg 3: `"Add Blue Light"` 1, `"Add Green Light"` 1, `"Add Light"` 1, `"Add Red Light"` 1, `"Align bottoms of controls."` 1 ... 24 other values
  - [community] `setButtonHelp(LightMenu, "Add Red Light", "Add Red Light")` dtsviewer.cs:136
  - [community] `setButtonHelp(terrainBar, MarsTerrain, "Mars Day")` dbshow/show2.cs:349

## setCombatCamera
- scripts: dynamix 1, community 10; calls: dynamix 1, community 14
- args: 4: dynamix 1, community 14
  - arg 1: `$reinforcement1` 7, `%who` 2, `$CAN` 1, `$Forward` 1, `$ship` 1 ... 3 other values
  - arg 2: `$reinforcement2` 7, `%destroyer` 2, `%who` 2, `$Brid6` 1, `$CY1` 1 ... 2 other values
  - arg 3: `L` 14, `R` 1
  - arg 4: `45` 8, `60` 7
  - [dynamix] `setCombatCamera($CAN,$CY1, R, 60)` campaign/Human/cin_HEb.cs:141
  - [community] `setCombatCamera($reinforcement1, $reinforcement2, L, 45)` maps/starsiege/multiplayer/h_MIB_Defend_Alexandria.cs:875 (Com. Sentinal [M.I.B.])
  - [community] `setCombatCamera($vehicle, %destroyer, L, 60)` SP_Dragonfly.cs:1120 (/ {HM} Sabre -^)

## setCursor
- scripts: stock 1, dynamix 9, installs 1, community 26; calls: stock 1, dynamix 9, installs 1, community 42
- args: 2: stock 1, dynamix 9, installs 1, community 42
  - arg 1: `simCanvas` 52, `MainWindow` 1
  - arg 2: `"cursor.bmp"` 52, `"Arrow.bmp"` 1
  - [stock] `setCursor(simCanvas, "cursor.bmp")` console.cs:232
  - [community] `setCursor(MainWindow, "Arrow.bmp")` dbshow/show2.cs:166

## setDominantCamera
- scripts: stock 12, dynamix 34, community 39; calls: stock 16, dynamix 46, community 92
- args: 2: stock 12, dynamix 39, community 54; 5: stock 4, dynamix 7, community 38
  - arg 1: `$reinforcement1` 21, `%destroyer` 12, `$Caanon` 7, `$emperor` 7, `%destroyed` 7 ... 45 other values
  - arg 2: `$emperor` 14, `%who` 12, `%destroyer` 11, `$Sim::veh` 9, `%destroyed` 9 ... 38 other values
  - arg 3: `0` 26, `-200` 9, `-25` 7, `100` 7
  - arg 4: `-100` 20, `-200` 9, `-10` 7, `-25` 7, `0` 3 ... 3 other values
  - arg 5: `15` 10, `10` 7, `3` 7, `30` 7, `50` 7 ... 5 other values
  - [stock] `setDominantCamera(getObjectId($drop), $thePlayer, -200,-200,15)` campaign/Cybrid (Advanced)/ca0.cs:676
  - [stock] `setDominantCamera($thePlayer, getObjectId($cage), -200,-200, 30)` campaign/Human/HA4.cs:638
  - [dynamix] `setDominantCamera($Caanon, "MissionGroup/Misc/Shep")` campaign/Human/HE2.cs:278
  - [community] `setDominantCamera($emperor, $reinforcement1, 100, -100, 50)` maps/starsiege/multiplayer/h_MIB_Defend_Alexandria.cs:879 (Com. Sentinal [M.I.B.])
  - [community] `setDominantCamera($reinforcement1, $emperor, 0, -100, 15)` sshmaps/Defend_Alexandria.cs:928 (Com. Sentinal [M.I.B.])

## setDropPodParams
- scripts: stock 6, dynamix 8, community 2; calls: stock 6, dynamix 11, community 2
- args: 4: stock 3, dynamix 9; 6: stock 3, dynamix 2, community 2
  - arg 1: `0.25` 14, `0` 4, `0.15` 1
  - arg 2: `0.25` 14, `0` 4, `0.55` 1
  - arg 3: `-0.935` 12, `-0.7` 7
  - arg 4: `5000` 7, `( (getTerrainHeight(%x, %y) ) + 1000 )` 4, `( (getTerrainHeight(%x, %y) ) + 500 )` 3, `( (getTerrainHeight(%x, %y) ) + 2000 )` 2, `2000.0` 2 ... 1 other values
  - arg 5: `300` 4, `500` 3
  - arg 6: `2000` 7
  - [stock] `setDropPodParams(0.25,0.25,-0.7, 5000, 300, 2000)` campaign/Cybrid (Advanced)/CE3.cs:61
  - [stock] `setDropPodParams(0.25,0.25,-0.7, 5000, 500, 2000)` campaign/Cybrid (Advanced)/ca0.cs:97
  - [dynamix] `setDropPodParams(0, 0, -0.935, ( (getTerrainHeight(%x, %y) ) + 500 ))` campaign/Human/HB4.CS:628
  - [community] `setDropPodParams(0.15,0.55,-0.7, 5000, 500, 2000)` 1on1.cs:513

## setFlybyCamera
- scripts: stock 8, dynamix 19, community 134; calls: stock 11, dynamix 28, community 188
- args: 1: dynamix 1, community 39; 4: stock 11, dynamix 27, community 147; 7: community 2
  - arg 1: `%object` 81, `$reinforcement1` 28, `%vehicleId` 8, `$Technician` 7, `$genLeader` 7 ... 32 other values
  - arg 2: `-15` 73, `-50` 37, `0` 17, `-100` 13, `-150` 7 ... 15 other values
  - arg 3: `0` 69, `50` 38, `150` 21, `60` 18, `40` 14 ... 8 other values
  - arg 4: `15` 69, `50` 46, `190` 12, `0` 8, `100` 8 ... 12 other values
  - arg 5: `0` 1, `20` 1
  - arg 6: `0` 1, `11` 1
  - arg 7: `3` 1, `5` 1
  - [stock] `setFlybyCamera("MissionGroup/pickupTeam/reb4", -20, 80, 30)` campaign/Human/HA2.cs:483
  - [stock] `setFlybyCamera($THerc1, cameraOffset -10, 40, -2)` campaign/Human/cin_HB3.cs:80
  - [dynamix] `setFlybyCamera("MissionGroup/impBase/cargoShip", -100, 60, 190)` campaign/Menschen/HA2.cs:543
  - [community] `setFlybyCamera("MissionGroup\\eH\\cD", -100, 0, 100)` Canyon_Crusade_SE.cs:324 (GM Mad Dog^WP^)
  - [community] `setFlyByCamera($Sim::HERC.Drn6, -6, 40, 2, 0, 0, 5)` Campaign/Traces/TA0.cs:344 (SoMeOnE)

## setFSResolution
- scripts: community 4; calls: community 8
- args: 2: community 8
  - arg 1: `simcanvas` 8
  - arg 2: `"640x480"` 6, `"1280x1024"` 2
  - [community] `setFSResolution(simcanvas, "1280x1024")` dtsviewer.cs:13
  - [community] `setFSresolution(simcanvas, "640x480")` quickchat.cs:862

## setFullscreenDevice
- scripts: stock 1, dynamix 9, installs 1, community 25; calls: stock 1, dynamix 9, installs 1, community 38
- args: 2: stock 1, dynamix 9, installs 1, community 38
  - arg 1: `simCanvas` 47, `MainWindow` 2
  - arg 2: `Glide` 37, `OpenGL` 7, `Software` 3, `$NoCD::fullScreenType` 2
  - [stock] `setFullscreenDevice(simCanvas, Glide)` console.cs:151
  - [community] `setFullscreenDevice(simCanvas, $NoCD::fullScreenType)` console.cs:243
  - [community] `setFullscreenDevice(MainWindow, Software)` dbshow/show2.cs:262

## setFullscreenMode
- scripts: community 8; calls: community 15
- args: 2: community 15
  - arg 1: `simcanvas` 15
  - arg 2: `false` 8, `true` 7
  - [community] `setFullscreenMode(simcanvas,false)` Nova_start.cs:530
  - [community] `setFullscreenMode(simcanvas,true)` Nova_start.cs:456

## setGameInfo
- scripts: stock 9, dynamix 20, installs 13, community 589; calls: stock 9, dynamix 23, installs 13, community 599
- args: 1: stock 9, dynamix 23, installs 13, community 599
  - arg 1: `%rules` 201, `$textMsg @ %history` 86, `"<F2>GAME TYPE:<F0> NASHERC Racing\n\n..` 61, `"<F2>GAME TYPE:<F0> MIB Multiplayer Ca..` 42, `"<F2>GAME TYPE:<F0> DeathMatch\n\n<F2>..` 29 ... 59 other values
  - [stock] `setGameInfo(%rules)` CTFstdLib.cs:76
  - [stock] `setGameInfo("")` stdlib.cs:154
  - [community] `setGameInfo(%information1 @ $MissionHistorical @ %information2)` MTC MP1/multiCampaignStdlib.cs:56
  - [community] `setGameInfo(%ausgabe1 @ %ausgabe2)` mills maps/DM_Mills_and_Snows_Place.cs:102 (*~Milliardo~* & TAO~Ldr. Snowman)

## setHercOwner
- scripts: stock 16, dynamix 32, community 37; calls: stock 49, dynamix 62, community 329
- args: 2: stock 49, dynamix 62, community 328; 3: community 1
  - arg 1: `%player.group` 309, `$playerId` 32, `$playerSquad.num[%num]` 20, `getObjectId( $harabec )` 5, `playerSquad` 5 ... 33 other values
  - arg 2: `%vehicleId` 104, `%player.group` 103, `%player.turgroup` 103, `$artillery` 21, `$art` 12 ... 41 other values
  - arg 3: `$Artil2` 1
  - [stock] `setHercOwner(playerSquad, "MissionGroup/CybridTransport")` campaign/Human/hd2.cs:181
  - [stock] `setHercOwner("playerSquad/squadMate1", $artillery)` campaign/Cybrid (Advanced)/CE3.cs:256
  - [dynamix] `setHercOwner($playerSquad.num[%num], $transportGroup)` campaign/Human/HB3.cs:184
  - [community] `setHercOwner("MissionGroup/Cybrids","MissionGroup/Neutral")` campaign/post-prometheus/ab5.cs:656
  - [community] `setHercOwner("MissionGroup\\vehicles\\imperials\\guard", $art)` starsparkle2/Predator_Cage.cs:409

## setHostile
- scripts: stock 9, dynamix 31, community 17; calls: stock 22, dynamix 72, community 52
- args: 1: stock 8, dynamix 25, community 16; 2: stock 14, dynamix 47, community 30; 3: community 4; 5: community 2
  - arg 1: `*IDSTR_TEAM_PURPLE` 42, `*IDSTR_TEAM_RED` 37, `*IDSTR_TEAM_YELLOW` 37, `"Red Team"` 5, `"Yellow Team"` 5 ... 9 other values
  - arg 2: `*IDSTR_TEAM_RED` 48, `*IDSTR_TEAM_YELLOW` 30, `"Purple Team"` 6, `"Red Team"` 3, `*IDSTR_TEAM_BLUE` 3 ... 5 other values
  - arg 3: `*IDSTR_TEAM_PURPLE` 2, `*IDSTR_TEAM_YELLOW` 2, `*IDSTR_TEAM_BLUE` 1, `*IDSTR_TEAM_RED` 1
  - arg 4: `*IDSTR_TEAM_BLUE` 2
  - arg 5: `*IDSTR_TEAM_PURPLE` 2
  - [stock] `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED)` campaign/Human/HA1.cs:131
  - [stock] `setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW)` campaign/Human/HC2.cs:119
  - [dynamix] `setHostile(*IDSTR_TEAM_PURPLE, *IDSTR_TEAM_RED)` multiplayer/KOTHstdLib.cs:168
  - [community] `setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_PURPLE)` DM_Rude_Awakening.cs:81 (Gen. Stormtrooper)
  - [community] `setHostile(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_BLUE)` DM_Outpost_Terra.cs:32 (Gen. Stormtrooper [M.I.B.])

## setHudChatDisplayType
- scripts: stock 1, dynamix 1; calls: stock 1, dynamix 1
- args: 1: stock 1, dynamix 1
  - arg 1: `1` 2
  - [stock] `setHudChatDisplayType(1)` training/training_fns.cs:100

## setHudLabel
- scripts: community 16; calls: community 49
- args: 5: community 49
  - arg 1: `0` 22, `1` 22, `%index` 5
  - arg 2: `0` 12, `""` 10, `%string` 5, `"WEAPON LOADOUT (" @ %weaponCount @ ")..` 4, `%txt` 4 ... 8 other values
  - arg 3: `0` 22, `0.075` 18, `%xPos` 5, `$qcHUDx` 4
  - arg 4: `0` 22, `0.535` 9, `0.56` 8, `%yPos` 5, `$qcHUDy` 2 ... 2 other values
  - arg 5: `true` 27, `0` 12, `false` 10
  - [community] `setHudLabel(1, "Climb/Decent:", 0.075, 0.555, True)` Altimiter_HUD.cs:141
  - [community] `sethudlabel(1, "WEAPON LOADOUT: N/A", 0.075, 0.56, true)` quickchat.cs:3146

## setHudMapViewOffset
- scripts: stock 2, dynamix 8, installs 4, community 16; calls: stock 2, dynamix 8, installs 4, community 23
- args: 2: stock 2, dynamix 8, installs 4, community 23
  - arg 1: `$server::HudMapViewOffsetX` 21, `GetPosition(getNextObject(squad,0),X)` 14, `-8500` 1, `8352` 1
  - arg 2: `$server::HudMapViewOffsetY` 21, `GetPosition(getNextObject(squad,0),Y)` 14, `-512` 1, `0` 1
  - [stock] `setHudMapViewOffset($server::HudMapViewOffsetX, $server::HudMapViewOffsetY)` stdlib.cs:182
  - [community] `setHUDMapViewOffSet(8352,-512)` SS_Mega_Arena.cs:1313 (Gen. Powio [MIB])
  - [community] `setHUDMapViewOffSet(-8500,0)` DM_Dookie_Land.cs:43 (Gen. Powio [MIB])

## setHudTimer
- scripts: stock 10, dynamix 18, community 255; calls: stock 22, dynamix 41, community 841
- args: 4: stock 19, dynamix 35, community 185; 5: stock 3, dynamix 6, community 656
  - arg 1: `0` 186, `$timeLeft` 134, `180` 88, `10` 75, `90` 72 ... 44 other values
  - arg 2: `-1` 756, `0` 84, `1` 39, `down` 12, `%increment` 10 ... 1 other values
  - arg 3: `"Race begins in:"` 193, `""` 171, `"Ion Cannon Recharging"` 65, `"Stasis Field:"` 57, `*IDSTR_TIMER_HC3_1` 30 ... 107 other values
  - arg 4: `1` 498, `2` 225, `3` 149, `-1` 12, `%channel` 11 ... 3 other values
  - arg 5: `%player` 384, `%vehicleId` 122, `%everybody` 78, `%player2` 62, `0` 6 ... 6 other values
  - [stock] `setHudTimer($missionObject.timer, -1, "Time Remaining", 1)` campaign/Cybrid (Advanced)/CB1.cs:155
  - [stock] `setHudTimer($flagTime, -1, %title, 1, %player)` CTFstdLib.cs:522
  - [dynamix] `setHudTimer(60, -1, "Penalty Over in:", 1, %playerNum)` multiplayer/Starsiege_Football.cs:355
  - [community] `setHudTimer(60, -1, "Game begins in:", 1, %everybody)` SS_Millionaire.cs:1119 (Com. Sentinal [M.I.B.])
  - [community] `sethudtimer(10, -1, "PURPLE CYBRITRON SPAWNS IN:", 1)` nightfall_v1.1/Multiplayer/AI_CybriTron_Venus_systems.cs:580 (Nightfall[oAo] = = = = = = =)

## setMainWindow
- scripts: stock 2, dynamix 10, installs 4, community 20; calls: stock 2, dynamix 10, installs 4, community 22
- args: 1: stock 2, dynamix 10, installs 4, community 22
  - arg 1: `$Ted::mainWindow` 23, `simcanvas` 14, `MainWindow` 1
  - [stock] `setMainWindow($Ted::mainWindow)` stdlib.cs:140
  - [community] `setMainWindow(MainWindow)` dbshow/show2.cs:153
  - [community] `setmainwindow(simcanvas)` Nova_start.cs:122

## setMissionButtonChecked
- scripts: dynamix 7; calls: dynamix 7
- args: 2: dynamix 7
  - arg 1: `Pause` 7
  - arg 2: `true` 7
  - [dynamix] `setMissionButtonChecked(Pause, true)` scripts/stdlib.cs:262

## setNavMarker
- scripts: stock 39, dynamix 84, installs 11, community 277; calls: stock 164, dynamix 312, installs 30, community 1062
- args: 2: stock 59, dynamix 101, installs 6, community 102; 3: stock 105, dynamix 211, installs 24, community 960
  - arg 1: `$navAlpha` 186, `$navBravo` 183, `$navDelta` 77, `$navEcho` 59, `$nav001` 41 ... 180 other values
  - arg 2: `true` 1039, `false` 528, `%status` 1
  - arg 3: `-1` 388, `%vehicleId` 354, `%playerVeh` 228, `%this` 161, `%vehicle` 42 ... 11 other values
  - [stock] `setNavMarker("MissionGroup/NavPoints/NavAlpha", False)` campaign/Human/HA2.cs:501
  - [stock] `setNavMarker("MissionGroup/NavPoints/NavBravo", False)` campaign/Human/HA3.cs:414
  - [dynamix] `setNavMarker("MissionGroup/NAV/NavCharlie", true, -1)` campaign/Menschen/hd2.cs:357
  - [installs] `setNavMarker("MissionGroup/YellowBase/n1", true, %this)` WAR_Improved_Martian_Standoff.cs:187
  - [community] `setNavMarker("MissionGroup/nav/yellowNav", true, %this)` war.7z/WAR_SearStrip.cs:221
  - [community] `setNavMarker("MissionGroup/navMarkers/NavOne", True, 2)` nightfall_v1.1/Multiplayer/CTF_Balance_of_Power_Revision.cs:160 (Nightfall[oAo] = = = = = = =)

## setOrbitCamera
- scripts: stock 5, dynamix 13, community 7; calls: stock 6, dynamix 13, community 12
- args: 1: stock 2, dynamix 6, community 5; 3: stock 2, dynamix 3; 4: stock 2, dynamix 4, community 7
  - arg 1: `$dropship` 6, `%who` 5, `$patrolA.leader` 4, `$hut` 2, `"MissionGroup\\db"` 1 ... 13 other values
  - arg 2: `100` 5, `205` 3, `15` 2, `45` 2, `50` 2 ... 4 other values
  - arg 3: `140` 3, `20` 3, `90.6` 3, `10` 2, `90` 2 ... 5 other values
  - arg 4: `0` 5, `50` 3, `20` 2, `10` 1, `200` 1 ... 1 other values
  - [stock] `setOrbitCamera($missionObject.omniCrawler, 100, 45)` campaign/Cybrid (Advanced)/CC3.cs:227
  - [stock] `setOrbitCamera($dropship, 205, 140, 50)` campaign/Human/HA3.cs:514
  - [dynamix] `setOrbitCamera(myGetObjectId("MissionGroup/Imps/Artillery"), 70, 10, 20)` campaign/Human/HA5.cs:391
  - [community] `setOrbitCamera(getObjectId("MissionGroup/scene2/Caanon"), 15, 150, 0)` campaign/post-prometheus/cin_ab2.cs:64
  - [community] `setOrbitCamera("MissionGroup\\db",50,0,10)` multiplayer/Europa Cut.cs:276

## setPilotId
- scripts: installs 10, community 329; calls: installs 18, community 1613
- args: 2: installs 18, community 1613
  - arg 1: `%herc` 967, `%veh` 68, `$hercD` 37, `%this` 23, `$squad1Herc1` 21 ... 226 other values
  - arg 2: `28` 551, `29` 252, `30` 183, `31` 89, `%pilotID` 63 ... 82 other values
  - [installs] `setPilotId($randomVehicle, 30)` Starsiege/Multiplayer/mkswar1.cs:816
  - [community] `setpilotid("MissionGroup\\yellowlead",30)` S&S Check Your Seals.cs:68
  - [community] `setPilotId(%herc, MercsAIList::GetPilot($MImissionParameter[2]))` MI_SandD_StdLib.cs:497

## setPlayerCamera
- scripts: stock 8, dynamix 21, community 29; calls: stock 8, dynamix 22, community 47
- args: 0: stock 8, dynamix 22, community 47
  - [stock] `setPlayerCamera()` campaign/Human/HA4.cs:386

## setPosition
- scripts: stock 28, dynamix 72, installs 14, community 840; calls: stock 108, dynamix 275, installs 15, community 6127
- args: 4: stock 108, dynamix 263, installs 15, community 4692; 5: community 963; 6: dynamix 2, community 463; 7: dynamix 10, community 9
  - arg 1: `%object` 1299, `%vehicleId` 541, `%herc` 449, `%attacked` 240, `%trig` 112 ... 806 other values
  - arg 2: `%x` 2135, `10000` 195, `0` 151, `900` 122, `$checkpoint1x` 81 ... 1281 other values
  - arg 3: `%y` 2118, `10000` 192, `900` 127, `0` 121, `$checkpoint1y` 81 ... 1291 other values
  - arg 4: `%z` 1640, `-500` 203, `-1000` 105, `%z2` 96, `%z4` 86 ... 1046 other values
  - arg 5: `0` 258, `%rot` 245, `90` 169, `180` 117, `$checkpoint1rot` 66 ... 64 other values
  - arg 6: `180` 292, `0` 66, `-90` 33, `177` 12, `90` 12 ... 28 other values
  - arg 7: `0` 3, `144` 3, `145` 3, `148` 3, `150` 3 ... 4 other values
  - [stock] `setPosition(%squad, %x, %y, getTerrainHeight(%x, %y))` campaign/Cybrid (Advanced)/CC1.cs:935
  - [stock] `setPosition(getObjectId( $olympian ), 168, 2426, 455)` campaign/Human/HA3.cs:218
  - [dynamix] `setPosition(getObjectId( $olympian ), 168, 2426, 450)` campaign/Human/HA3.cs:211
  - [installs] `SetPosition($ME::InspectObject,-999999,-999999,-999999)` editor.cs:157
  - [community] `setPosition("MissionGroup\\AT",-304,-625,244,180,180)` multiplayer/Europa Cut.cs:136
  - [community] `setPosition(%target, %newTPosX, %newTPosY, %newTPosZ)` starsparkle2/Lumberjack.cs:174 (Orogogus)

## setShapeVisibility
- scripts: stock 8, dynamix 14, community 229; calls: stock 24, dynamix 57, community 1157
- args: 2: stock 24, dynamix 57, community 1157
  - arg 1: `getObjectId("MissionGroup\\BlueBase\\S..` 405, `getObjectId(strcat("MissionGroup\\Fire..` 52, `getObjectId("MissionGroup\\Arena\\Effe..` 48, `getObjectId(strcat("MissionGroup\\Beam..` 44, `getObjectId("MissionGroup\\Stonehenge\..` 40 ... 148 other values
  - arg 2: `true` 772, `false` 462, `%a` 3, `%status` 1
  - [stock] `setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash1"), true)` multiplayer/CTF_City_on_the_Edge.cs:53 (Chupie Doll & Youth in Asia)
  - [stock] `setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash2"), true)` multiplayer/DM_City_on_the_Edge.cs:47 (Chupie Doll & Youth in Asia)
  - [dynamix] `setShapeVisibility(getObjectId("MissionGroup\\redBase\\redFlag"), false)` multiplayer/CTFstdLib.cs:245
  - [community] `setShapeVisibility(getObjectId("MissionGroup/Stuff/f1"), %a)` Harvester Maps/Harv_Desert_of_Ice.cs:453
  - [community] `setShapeVisibility(getObjectId("MissionGroup\\B1\\Splash1"), true)` maps/DOE_Water_Rights.cs:64 (=DOE= Ditto)

## setSkyMaterialListTag
- scripts: stock 4, dynamix 5; calls: stock 8, dynamix 11
- args: 1: stock 8, dynamix 11
  - arg 1: `0` 10, `IDDML_SKY_MARS_DAY` 4, `IDDML_SKY_PLUTO_DAY` 3, `IDDML_SKY_DESERT_DAY` 1, `IDDML_SKY_TEMPERATE_DAY` 1
  - [stock] `setSkyMaterialListTag(IDDML_SKY_TEMPERATE_DAY)` campaign/Cybrid (Advanced)/cin_CD.cs:141
  - [stock] `setSkyMaterialListTag(IDDML_SKY_DESERT_DAY)` campaign/Cybrid (Advanced)/cin_CE.cs:51
  - [dynamix] `setSkyMaterialListTag(IDDML_SKY_PLUTO_DAY)` campaign/Humain/HE1.cs:879

## setStarsVisibility
- scripts: stock 3, dynamix 3; calls: stock 8, dynamix 9
- args: 1: stock 8, dynamix 9
  - arg 1: `true` 10, `false` 7
  - [stock] `setStarsVisibility(false)` campaign/Human/cin_HB.cs:72
  - [stock] `setStarsVisibility(true)` campaign/Cybrid (Advanced)/cin_CD.cs:100

## setStaticShapeLongName
- scripts: stock 1, dynamix 2, community 10; calls: stock 1, dynamix 2, community 35
- args: 2: stock 1, dynamix 2, community 35
  - arg 1: `$SafeHouse` 9, `$SafeHouse1` 5, `$SafeHouse2` 5, `$SafeHouse3` 5, `$SafeHouse4` 5 ... 5 other values
  - arg 2: `"Apartment House"` 10, `"Dignitary Captive"` 6, `"Liquor Supply"` 5, `"Meeting Hall"` 5, `"Munitions"` 5 ... 4 other values
  - [stock] `setStaticShapeLongName($SafeHouse, "IDSTR_HA5_SCN2")` campaign/Human/HA5.cs:170
  - [community] `setStaticShapeLongName(%player.ball, getName(%player) @ "'s Ball")` SS_Golf.cs:101 (Com. Sentinal [M.I.B.])
  - [community] `setStaticShapeLongName(%ghost, "Ghost of " @ getName(%player))` SS_Sorcery.cs:1944 (Com. Sentinal [M.I.B.])

## setStaticShapeShortName
- scripts: stock 2, dynamix 3, community 40; calls: stock 8, dynamix 12, community 355
- args: 2: stock 8, dynamix 12, community 355
  - arg 1: `%tur` 280, `%player.car` 12, `$blueMatch` 8, `$redMatch` 8, `myGetObjectId("MissionGroup/Enterance/..` 8 ... 24 other values
  - arg 2: `*IDACS_C_NOPOWERTURRET` 28, `getName(%player)@"'s Artillery Turret"` 28, `getName(%player)@"'s EMP Turret"` 26, `getName(%player)@"'s HLAS Turret"` 26, `getName(%player)@"'s MFAC Turret"` 26 ... 55 other values
  - [stock] `setStaticShapeShortName($turret1, *IDACS_C_NOPOWERTURRET)` campaign/Cybrid (Advanced)/CA4.cs:255
  - [stock] `setStaticShapeShortName(myGetObjectId("MissionGroup/Enterance/Turrets/T1"), *IDACS_C_NOPOWERTURRET)` campaign/Cybrid (Advanced)/CA1.cs:183
  - [dynamix] `setStaticShapeShortName($turret2, *IDACS_C_NOPOWERTURRET)` campaign/Cybride/CA4.cs:256
  - [community] `setStaticShapeShortName(%tur,getName(%player)@"'s Nanite Turret")` C&D Deepest Darkness.cs:1773 (Gen. Raven [M.I.B.])
  - [community] `setStaticShapeShortName(%tur,getName(%player)@"'s Shrike Turret")` C&D Antipode.cs:1782 (Gen. Raven [M.I.B.])

## setTeam
- scripts: stock 11, dynamix 33, installs 10, community 500; calls: stock 33, dynamix 103, installs 28, community 2758
- args: 2: stock 33, dynamix 103, installs 28, community 2758
  - arg 1: `%herc` 968, `%this` 282, `%vehicleId` 115, `%vehicle` 62, `%tur` 42 ... 517 other values
  - arg 2: `*IDSTR_TEAM_RED` 992, `*IDSTR_TEAM_YELLOW` 651, `%team` 310, `*IDSTR_TEAM_NEUTRAL` 149, `*IDSTR_TEAM_PURPLE` 139 ... 54 other values
  - [stock] `setTeam("MissionGroup\\CenterStructures\\T1", %team)` multiplayer/CTF_Circular_Logic.cs:124 (Cupie Doll & Youth in Asia)
  - [stock] `setTeam("MissionGroup/mfac/turret1", *IDSTR_TEAM_NEUTRAL)` campaign/Human/hc3.cs:172
  - [dynamix] `setTeam("MissionGroup/rebelGroup2/rebel1", RED)` campaign/Human/cin_HB.cs:172
  - [installs] `setTeam($randomVehicle, *IDSTR_YELLOW_TEAM)` mkswar.cs:815
  - [community] `setTeam("MissionGroup\\Stuff\\wGen", "Blue Team")` multiplayer/TDM_Starsiege_Football.cs:39
  - [community] `setTeam("MissionGroup\\Bases\\NavZenEcho", %team)` CnH_City_on_the_Edge.cs:467 (Orogogus, Kore, and Buckaroo Banzai)

## setTerrainContainer
- scripts: installs 2; calls: installs 2
- args: 4: installs 2
  - arg 1: `$VAR_TerrainName` 2
  - arg 2: `$VAR_Gravity` 2
  - arg 3: `$VAR_Drag` 2
  - arg 4: `$VAR_Height` 2
  - [installs] `setTerrainContainer($VAR_TerrainName,$VAR_Gravity,$VAR_Drag,$VAR_Height)` editor.cs:221

## setTerrainDetail
- scripts: stock 2, dynamix 9, installs 6, community 8; calls: stock 2, dynamix 16, installs 6, community 11
- args: 3: stock 2, dynamix 16, installs 6, community 11
  - arg 1: `"Terrain"` 15, `"MissionGroup\\World\\Terrain"` 8, `"terrain"` 7, `$VAR_TerrainName` 2, `"terrain2"` 1 ... 2 other values
  - arg 2: `120.0` 33, `$VAR_PerspectiveDist` 2
  - arg 3: `0.1` 24, `140` 9, `$VAR_ScrnSize` 2
  - [stock] `setTerrainDetail("Terrain", 120.0, 0.1)` stdlib.cs:238
  - [stock] `setTerrainDetail("terrain", 120.0, 140)` newMission.cs:149
  - [dynamix] `setTerrainDetail("MissionGroup\\World\\Terrain", 120.0, 0.1)` scripts/stdlib.cs:323
  - [installs] `setTerrainDetail($VAR_TerrainName,$VAR_PerspectiveDist,$VAR_ScrnSize)` editor.cs:220
  - [community] `setTerrainDetail("terrain3", 120.0, 140)` newMission.cs:262
  - [community] `setTerrainDetail(Terrain, 120.0, 0.1)` stdlib.cs:311

## setTerrainVisibility
- scripts: stock 1, dynamix 1, installs 4, community 17; calls: stock 1, dynamix 1, installs 4, community 19
- args: 5: stock 1, dynamix 1, installs 4, community 19
  - arg 1: `8` 14, `"terrain"` 7, `$VAR_TerrainName` 2, `"terrain2"` 1, `"terrain3"` 1
  - arg 2: `_($pref::terrainVisDist,2000)` 14, `$terrainTypes[%ti, visDistance]` 6, `$visibleDistance` 3, `$VAR_VisDistance` 2
  - arg 3: `_($pref::terrainVisDist*0.4725,1750)` 14, `$terrainTypes[%ti, hazeDistance]` 6, `$hazeDistance` 3, `$VAR_HazeDistance` 2
  - arg 4: `0` 14, `1000` 9, `$VAR_HazeVertMin` 2
  - arg 5: `0` 14, `2000` 9, `$VAR_HazeVertMax` 2
  - [stock] `setTerrainVisibility("terrain", $terrainTypes[%ti, visDistance], $terrainTypes[%ti, hazeDistance], 1000, 2000)` newMission.cs:150
  - [installs] `setTerrainVisibility($VAR_TerrainName,$VAR_VisDistance,$VAR_HazeDistance,$VAR_HazeVertMin,$VAR_HazeVertMax)` editor.cs:219
  - [community] `setTerrainVisibility("terrain", $visibleDistance, $hazeDistance, 1000, 2000)` newMission.cs:267
  - [community] `setTerrainVisibility(8, _($pref::terrainVisDist,2000), _($pref::terrainVisDist*0.4725,1750), 0, 0)` Nova_LibExt.cs:1636

## setToolCommand
- scripts: installs 1, community 3; calls: installs 11, community 29
- args: 3: installs 11, community 28; 4: community 1
  - arg 1: `$GLEdit::Toolbar` 19, `GuiEditBar` 11, `DtsMenu` 4, `LightMenu` 4, `terrainBar` 2
  - arg 2: `AutoHSpace` 2, `AutoVSpace` 2, `BottomAlign` 2, `BringToFront` 2, `CenterJustify` 2 ... 24 other values
  - arg 3: `"GLEdit::AutoSaveToggle();"` 1, `"GLEdit::LoadGroup();"` 1, `"GLEdit::LoadGui();"` 1, `"GLEdit::NewCtrl();"` 1, `"GLEdit::NewGui();"` 1 ... 35 other values
  - arg 4: `"GLEdit::AutoSaveToggle();"` 1
  - [installs] `setToolCommand(GuiEditBar, KillBar, "deleteObject(GuiEditBar);")` guitbsetup.cs:48
  - [community] `setToolCommand(LightMenu, "Add Red Light", "redlight();")` dtsviewer.cs:137
  - [community] `setToolCommand(terrainBar, IceTerrain, "terr( \"Ice\" );")` dbshow/show2.cs:354

## setToolWinPos
- scripts: community 1; calls: community 1
- args: 3: community 1
  - arg 1: `terrainBar` 1
  - arg 2: `600` 1
  - arg 3: `600` 1
  - [community] `setToolWinPos(terrainBar, 600, 600)` dbshow/show2.cs:357

## setTowerCamera
- scripts: stock 6, dynamix 11, community 15; calls: stock 8, dynamix 13, community 30
- args: 4: stock 7, dynamix 10, community 30; 7: stock 1, dynamix 3
  - arg 1: `$cameraMarker` 7, `$reinforcement1` 7, `"MissionGroup\\vehicles\\rebels\\artil..` 4, `$knight1` 4, `getObjectId($upLink)` 4 ... 18 other values
  - arg 2: `-342.52` 7, `-835` 7, `-717` 4, `cameraPosition -285` 4, `-2549` 3 ... 20 other values
  - arg 3: `1351.67` 7, `1450` 7, `1640` 4, `485` 4, `-47` 3 ... 20 other values
  - arg 4: `249.846` 7, `450` 7, `57.5` 4, `89` 4, `1150` 3 ... 19 other values
  - arg 5: `20` 4
  - arg 6: `0` 4
  - arg 7: `70` 4
  - [stock] `setTowerCamera($CYHERC, cameraPosition -2350, -820, 820)` campaign/Human/CIN_HE2.cs:87
  - [stock] `setTowerCamera($knight1, cameraPosition -285, 1640, 57.5)` campaign/Human/cin_HB.cs:93
  - [dynamix] `setTowerCamera(getObjectId($upLink), -717,485,89, 20,0,70)` campaign/Menschen/HD1.cs:1136
  - [community] `setTowerCamera($cameraMarker, -342.52, 1351.67, 249.846)` maps/starsiege/multiplayer/h_MIB_Defend_Alexandria.cs:881 (Com. Sentinal [M.I.B.])
  - [community] `setTowerCamera($valleyLander, -20.246, 1732.64, 120.4768)` MartianNight.cs:1537

## setTurretOwner
- scripts: dynamix 4, community 30; calls: dynamix 25, community 319
- args: 2: dynamix 25, community 319
  - arg 1: `%player.turgroup` 309, `$turret1` 8, `$turret2` 8, `$turret3` 8, `$turret4` 8 ... 3 other values
  - arg 2: `%player.group` 103, `%player.turgroup` 103, `%vehicleId` 103, `$king` 16, `0` 16 ... 2 other values
  - [dynamix] `setTurretOwner($turrets, %owner)` multiplayer/KOTHstdLib.cs:136
  - [community] `setTurretOwner(%player.turgroup, %player.turgroup)` C&D Deepest Darkness.cs:380 (Gen. Raven [M.I.B.])
  - [community] `setTurretOwner(%player.turgroup, %player.group)` C&D Antipode.cs:378 (Gen. Raven [M.I.B.])

## setVehicleRadarVisible
- scripts: stock 8, dynamix 12, community 130; calls: stock 71, dynamix 163, community 1449
- args: 2: stock 71, dynamix 163, community 1449
  - arg 1: `$squad2Herc1` 84, `$squad2Herc2` 84, `$squad2Herc3` 84, `$squad3Herc1` 84, `$squad3Herc2` 84 ... 157 other values
  - arg 2: `false` 883, `true` 800
  - [stock] `setVehicleRadarVisible(getObjectId( "MissionGroup/stuff/v1" ), False)` campaign/Human/HA3.cs:237
  - [stock] `setVehicleRadarVisible(getObjectId( "MissionGroup/impPatrol2/imp1" ), True)` campaign/Human/HB1.cs:135
  - [dynamix] `setVehicleRadarvisible("MissionGroup/Artillery/Artillery1", false)` campaign/Human/HA5.cs:189
  - [community] `setVehicleRadarVisible(getObjectId($Sim::HERC.pir05), false)` Campaign/Traces/TA4.cs:120 (SoMeOnE)
  - [community] `setVehicleRadarVisible(getObjectId( "MissionGroup/stuff/v2" ), False)` HA3.cs:250

## setVehicleSpecialIdentity
- scripts: stock 4, dynamix 23, community 95; calls: stock 6, dynamix 46, community 273
- args: 2: stock 2, dynamix 13, community 70; 3: stock 4, dynamix 33, community 203
  - arg 1: `%vehicleId` 47, `%vehicle` 42, `%flashed` 28, `%scanned` 28, `%object` 12 ... 35 other values
  - arg 2: `true` 204, `false` 87, `on` 33, `%bool` 1
  - arg 3: `Red` 66, `"Yellow"` 56, `*IDSTR_TEAM_PURPLE` 25, `%color` 24, `*IDSTR_TEAM_RED` 16 ... 13 other values
  - [stock] `setVehicleSpecialIdentity(%vehicleId, true, *IDSTR_TEAM_PURPLE)` multiplayer/Starsiege_Football.cs:692 (Brother Youth in Asia of the clan NHMK)
  - [stock] `setVehicleSpecialIdentity($nexus, true, *IDSTR_TEAM_RED)` campaign/Human/HC2.cs:514
  - [dynamix] `setVehicleSpecialIdentity(%destroyerId, true, *IDSTR_TEAM_RED)` multiplayer/SWARM_Mai_Lay_Dan.cs:184
  - [community] `setVehicleSpecialIdentity($RocksFarmer, on, $RocksTurkeyTeamColor)` 1.2 MAPS/1.2 MAPS/RocksTurkeyShoot/RocksTurkeys.cs:412
  - [community] `setVehicleSpecialIdentity(%vehicleId, true, $impactFlashGlowColor)` STUN_Heavens_Peak.cs:344

## setWidescreen
- scripts: stock 16, dynamix 15, community 12; calls: stock 20, dynamix 23, community 26
- args: 1: stock 20, dynamix 23, community 26
  - arg 1: `true` 50, `False` 19
  - [stock] `setWidescreen(False)` campaign/Human/HE1.cs:922
  - [stock] `setWidescreen(true)` campaign/Human/cin_HD.cs:19

## setWindowSize
- scripts: community 14; calls: community 51
- args: 3: community 51
  - arg 1: `simcanvas` 51
  - arg 2: `640` 28, `854` 14, `_($pref::GWC::SIM_FS_WIDTH,640)` 9
  - arg 3: `480` 42, `_($pref::GWC::SIM_FS_HEIGHT,480)` 9
  - [community] `setWindowSize(simcanvas, 640, 480)` Nova_OpenGL.cs:459
  - [community] `setWindowSize(simcanvas, 854,480)` Nova_start.cs:104

## setWindowTitle
- scripts: stock 1, dynamix 9, installs 1, community 22; calls: stock 1, dynamix 9, installs 1, community 31
- args: 1: stock 1, dynamix 9, installs 1, community 24; 2: community 7
  - arg 1: `"Starsiege [ port " @ $server::UDPPort..` 35, `simcanvas` 7
  - arg 2: `"Starsiege [Nova]"` 7
  - [stock] `setWindowTitle("Starsiege [ port " @ $server::UDPPortNumber @ " : " @ $cargv2 @ " ]")` console.cs:215
  - [community] `setWindowTitle(simcanvas, "Starsiege [Nova]")` Nova_start.cs:123

## sfxAdd2DProfile
- scripts: stock 1, dynamix 6, installs 2, community 6; calls: stock 4, dynamix 18, installs 8, community 22
- args: 2: stock 2, dynamix 12, installs 4, community 12; 3: stock 1, dynamix 5, installs 2, community 5; 4: stock 1, dynamix 1, installs 2, community 5
  - arg 1: `IDPRF_2D` 15, `IDPRF_COMP` 14, `IDPRF_2D_LOOPING` 13, `IDPRF_STREAMING` 9, `IDPRF_CVOICE` 1
  - arg 2: `0.0` 52
  - arg 3: `SFX_IS_LOOPING` 22
  - arg 4: `SFX_IS_STREAMING` 9
  - [stock] `sfxAdd2Dprofile(IDPRF_2D_LOOPING, 0.0, SFX_IS_LOOPING)` sound.cs:19
  - [dynamix] `sfxAdd2Dprofile(IDPRF_STREAMING, 0.0, SFX_IS_LOOPING, SFX_IS_STREAMING)` sound.cs:31
  - [installs] `sfxAdd2Dprofile(IDPRF_COMP, 0.0)` sound.cs:20
  - [community] `sfxAdd2Dprofile(IDPRF_CVOICE, 0.0)` sound.cs:16
  - [community] `sfxAdd2Dprofile(IDPRF_2D, 0.0)` sound.cs:18

## sfxAdd3DProfile
- scripts: stock 1, dynamix 6, installs 2, community 6; calls: stock 12, dynamix 58, installs 24, community 69
- args: 4: stock 8, dynamix 42, installs 16, community 33; 5: stock 4, dynamix 16, installs 8, community 36
  - arg 1: `IDPRF_EXP_LRG` 15, `IDPRF_EXP_MED` 15, `IDPRF_EXP_SM` 15, `IDPRF_FAR` 15, `IDPRF_FIRE` 15 ... 7 other values
  - arg 2: `0.0` 163
  - arg 3: `10.0` 60, `20.0` 45, `5.0` 43, `30.0` 15
  - arg 4: `1000.0` 46, `200.0` 30, `100.0` 15, `150.0` 15, `500.0` 15 ... 4 other values
  - arg 5: `SFX_IS_LOOPING` 50, `SFX_IS_PITCHING` 14
  - [stock] `sfxAdd3Dprofile(IDPRF_TANK, 0.0, 5.0, 200.0, SFX_IS_LOOPING)` sound.cs:29
  - [dynamix] `sfxAdd3Dprofile(IDPRF_FIRE, 0.0, 20.0, 150.0, SFX_IS_LOOPING)` sound.cs:25
  - [installs] `sfxAdd3Dprofile(IDPRF_ALARM, 0.0, 5.0, 3500.0, SFX_IS_LOOPING)` sound.cs:32
  - [community] `sfxAdd3Dprofile(IDPRF_NEAR, 0.0, 10.0, 100.0, SFX_IS_PITCHING)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/sound.cs:22
  - [community] `sfxAdd3Dprofile(IDPRF_FAR, 0.0, 10.0, 1000.0, SFX_IS_PITCHING)` sound.cs:24

## sfxAddPair
- scripts: stock 1, dynamix 6, installs 2, community 29; calls: stock 228, dynamix 774, installs 456, community 1370; **also defined as a script function in the corpus**
- args: 3: stock 228, dynamix 774, installs 456, community 1196; 4: community 174
  - arg 1: `IDSFX_REACTOR_OFF` 33, `IDSFX_REACTOR_ON` 33, `IDSFX_ROLLOVER` 31, `IDCV_LOW_ENERGY` 15, `IDSFX_AML` 15 ... 315 other values
  - arg 2: `IDPRF_COMP` 1009, `IDPRF_WEAPON` 770, `IDPRF_2D` 529, `IDPRF_NEAR` 156, `IDPRF_TANK` 93 ... 13 other values
  - arg 3: `"sfx_ara.wav"` 39, `"sfx_cmd.wav"` 39, `"sfx_prx.wav"` 39, `"mous_ovr.wav"` 31, `"button_down.wav"` 30 ... 337 other values
  - arg 4: `1` 174
  - [stock] `sfxAddPair(IDSFX_HLAS, IDPRF_WEAPON, "sfx_hlas.wav")` sound.cs:37
  - [dynamix] `sfxAddPair(IDSFX_CLAS, IDPRF_WEAPON, "sfx_clas.wav")` sound.cs:36
  - [installs] `sfxAddPair(IDSFX_TLAS, IDPRF_WEAPON, "sfx_tlas.wav")` sound.cs:39
  - [community] `sfxAddPair(IDSFX_ROLLOVER, IDPRF_2D, "mous_ovr.wav")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:1356
  - [community] `sfxAddPair(IDSFX_CLAS, IDPRF_WEAPON, "laser1.1.wav")` sound.cs:30

## sfxClose
- scripts: community 11; calls: community 15
- args: 0: community 15
  - [community] `sfxClose()` Nova_NetLib.cs:1090

## sfxOpen
- scripts: community 13; calls: community 17
- args: 0: community 17
  - [community] `sfxOpen()` Nova_NetLib.cs:1091

## sfxSetFormat
- scripts: stock 1, dynamix 6, installs 2, community 6; calls: stock 1, dynamix 6, installs 2, community 6
- args: 3: stock 1, dynamix 6, installs 2, community 6
  - arg 1: `22050` 15
  - arg 2: `16` 13, `32` 2
  - arg 3: `1` 15
  - [stock] `sfxSetFormat(22050, 16, 1)` sound.cs:6
  - [community] `sfxSetFormat(22050, 32, 1)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/sound.cs:6

## shieldInfo1
- scripts: stock 1, dynamix 6, installs 2, community 14; calls: stock 16, dynamix 96, installs 32, community 219; **also defined as a script function in the corpus**
- args: 6: community 16; 7: stock 16, dynamix 96, installs 32, community 203
  - arg 1: `IDSHL_CYB1` 20, `IDSHL_CYB2` 20, `IDSHL_CYB3` 20, `IDSHL_CYB4` 20, `IDSHL_CYB5` 20 ... 47 other values
  - arg 2: `IDSHL_CYB1_L` 20, `IDSHL_CYB2_L` 20, `IDSHL_CYB3_L` 20, `IDSHL_CYB4_L` 20, `IDSHL_CYB5_L` 20 ... 47 other values
  - arg 3: `"huShieldgenL2_S.bmp"` 27, `"cyShieldgenL2_S.bmp"` 24, `"cyShieldgenS1_S.bmp"` 23, `"huShieldgen4_S.bmp"` 23, `"huShieldgenS1_S.bmp"` 23 ... 12 other values
  - arg 4: `"huShieldgenL2_SD.bmp"` 27, `"cyShieldgenL2_SD.bmp"` 24, `"cyShieldgenL1_SD.bmp"` 23, `"cyShieldgenS1_SD.bmp"` 23, `"huShieldgen4_SD.bmp"` 23 ... 11 other values
  - arg 5: `"cyShieldgenS1_L.bmp"` 23, `"huShieldgen4_L.bmp"` 23, `"huShieldgenL2_L.bmp"` 23, `"huShieldgenS1_L.bmp"` 23, `"cyShieldgen3_L.bmp"` 22 ... 14 other values
  - arg 6: `"huShieldgenL2_LD.bmp"` 27, `"cyShieldgenL2_LD.bmp"` 24, `"cyShieldgenL1_LD.bmp"` 23, `"cyShieldgenS1_LD.bmp"` 23, `"huShieldgen4_LD.bmp"` 23 ... 11 other values
  - arg 7: `IDCSPEC_SHL_CYB1` 19, `IDCSPEC_SHL_CYB2` 19, `IDCSPEC_SHL_CYB3` 19, `IDCSPEC_SHL_CYB4` 19, `IDCSPEC_SHL_CYB5` 19 ... 47 other values
  - [stock] `shieldInfo1(IDSHL_HUM6, IDSHL_HUM6_L, "huShieldgen3_S.bmp", "huShieldgen3_SD.bmp", "huShieldgen3_L.bmp", "huShieldgen3_LD.bmp", IDCSPEC_SHL_HUM6)` datShield.cs:65
  - [dynamix] `shieldInfo1(IDSHL_HUM7, IDSHL_HUM7_L, "huShieldgen4_S.bmp", "huShieldgen4_SD.bmp", "huShieldgen4_L.bmp", "huShieldgen4_LD.bmp", IDCSPEC_SHL_HUM7)` scripts/datShield.cs:76
  - [installs] `shieldInfo1(IDSHL_CYB6, IDSHL_CYB6_L, "cyShieldgen3_S.bmp", "cyShieldgen3_SD.bmp", "cyShieldgen3_L.bmp", "cyShieldgen3_LD.bmp", IDCSPEC_SHL_CYB6)` datshield.cs:164
  - [community] `shieldInfo1(IDSHL_HUM6, IDSHL_HUM6_L, "huShieldgen3_S.bmp", "huShieldgen3_SD.bmp", "huShieldgen3_L.bmp", "huShieldgen3_LD.bmp")` datShield.cs:65
  - [community] `shieldInfo1(IDSHL_EX1, IDSHL_EX1_L, "cyShieldgen4_S.bmp", "cyShieldgen4_SD.bmp", "cyShieldgen4_L.bmp", "cyShieldgen4_LD.bmp", IDCSPEC_SHL_EX1)` 4101Shield.cs:126

## shieldInfo2
- scripts: stock 1, dynamix 6, installs 2, community 14; calls: stock 16, dynamix 96, installs 32, community 219; **also defined as a script function in the corpus**
- args: 5: community 16; 6: stock 16, dynamix 96, installs 32, community 203
  - arg 1: `1` 85, `4` 58, `3` 53, `2` 41, `5` 41 ... 6 other values
  - arg 2: `H` 166, `C` 165, `A` 8, `X` 8, `300` 2 ... 12 other values
  - arg 3: `639` 22, `1025` 11, `1045` 11, `1119` 11, `1161` 11 ... 127 other values
  - arg 4: `3.5` 36, `4.0` 35, `2.5` 31, `1.5` 26, `3.0` 23 ... 42 other values
  - arg 5: `M` 127, `s` 126, `L` 88, `X` 6, `270` 2 ... 13 other values
  - arg 6: `492` 35, `410` 23, `452` 12, `494` 12, `534` 12 ... 67 other values
  - [stock] `shieldInfo2(4 , H , 1161 , 4.0 , M , 360)` datShield.cs:46
  - [dynamix] `shieldInfo2(1 , H , 1008 , 1.5 , s , 1030)` scripts/datShield.cs:13
  - [installs] `shieldInfo2(4 , H , 1163 , 5.0 , L , 654)` datshield.cs:68
  - [community] `shieldInfo2(127 , X , 2981 , 10.0 , s , 1620)` sspw_mods/Shadow_Army_Mod/datShield.cs:101
  - [community] `shieldInfo2(127 , X , 2981 , 10.0 , M , 1620)` X ModSet 1/datShield.cs:101

## showVersion
- scripts: stock 1, dynamix 9, installs 1, community 24; calls: stock 1, dynamix 9, installs 1, community 26
- args: 0: stock 1, dynamix 9, installs 1, community 26
  - [stock] `showVersion()` console.cs:256

## simTreeAddSet
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 2, dynamix 16, installs 4, community 11
- args: 2: stock 2, dynamix 16, installs 4, community 11
  - arg 1: `"clientList"` 15, `"serverList"` 15, `"GLTree"` 1, `clientList` 1, `serverList` 1
  - arg 2: `"manager"` 30, `manager` 2, `"NamedGuiSet"` 1
  - [stock] `simTreeAddSet("clientList", "manager")` stdlib.cs:473
  - [dynamix] `simTreeAddSet("serverList", "manager")` scripts/stdlib.cs:571
  - [community] `SimTreeAddSet("GLTree","NamedGuiSet")` GLToolbar.cs:72
  - [community] `simTreeAddSet(clientList, manager)` stdlib.cs:446

## simTreeCreate
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 2, dynamix 16, installs 4, community 11
- args: 2: stock 1, dynamix 8, installs 2, community 6; 3: stock 1, dynamix 8, installs 2, community 5
  - arg 1: `"clientList"` 15, `"serverList"` 15, `$GLEdit::Tree` 1, `clientList` 1, `serverList` 1
  - arg 2: `"simCanvas"` 30, `simCanvas` 2, `$GLEdit::Canvas` 1
  - arg 3: `"server"` 15, `server` 1
  - [stock] `simTreeCreate("serverList", "simCanvas", "server")` stdlib.cs:480
  - [dynamix] `simTreeCreate("clientList", "simCanvas")` scripts/stdlib.cs:554
  - [community] `simTreeCreate(serverList, simCanvas, server)` stdlib.cs:454
  - [community] `SimTreeCreate($GLEdit::Tree,$GLEdit::Canvas)` GLToolbar.cs:49

## simTreeRegBitmaps
- scripts: stock 2, dynamix 15, installs 3, community 9; calls: stock 10, dynamix 75, installs 15, community 46
- args: 3: stock 10, dynamix 75, installs 15, community 46
  - arg 1: `%cs` 80, `MissionEditor` 60, `$GLEdit::Tree` 6
  - arg 2: `"GUI.bmp"` 29, `"Herc.bmp"` 29, `"dropPt.bmp"` 29, `"interior.bmp"` 29, `"static.bmp"` 29 ... 1 other values
  - arg 3: `"GUIOpen.bmp"` 29, `"HercOpen.bmp"` 29, `"dropPtOpen.bmp"` 29, `"interiorOpen.bmp"` 29, `"staticOpen.bmp"` 29 ... 1 other values
  - [stock] `simTreeRegBitmaps(%cs, "interior.bmp", "interiorOpen.bmp")` stdlib.cs:441
  - [stock] `simTreeRegBitmaps(MissionEditor, "Herc.bmp", "HercOpen.bmp")` winMissionEditor.cs:16
  - [dynamix] `simTreeRegBitmaps(MissionEditor, "GUI.bmp", "GUIOpen.bmp")` scripts/RegisterObjects.cs:20
  - [installs] `simTreeRegBitmaps(MissionEditor, "static.bmp", "staticOpen.bmp")` winmissioneditor.cs:17
  - [community] `SimTreeRegBitmaps($GLEdit::Tree,"Herc.bmp","HercOpen.bmp")` GLToolbar.cs:52
  - [community] `simTreeRegBitmaps(%cs, "static.bmp", "staticOpen.bmp")` stdlib.cs:413

## simTreeRegClass
- scripts: stock 2, dynamix 15, installs 3, community 9; calls: stock 10, dynamix 75, installs 15, community 47
- args: 4: stock 10, dynamix 75, installs 15, community 47
  - arg 1: `%cs` 80, `MissionEditor` 60, `$GLEdit::Tree` 7
  - arg 2: `"DropPoint"` 16, `"Herc"` 16, `"StaticInterior"` 16, `"StaticShape"` 16, `"SimGui::Responder"` 15 ... 9 other values
  - arg 3: `10` 29, `12` 29, `14` 29, `8` 29, `6` 16 ... 2 other values
  - arg 4: `11` 29, `13` 29, `15` 29, `9` 29, `7` 16 ... 2 other values
  - [stock] `simTreeRegClass(MissionEditor, SimGui::Responder, 16, 17)` winMissionEditor.cs:31
  - [stock] `simTreeRegClass(%cs, "SimGui::Responder", 14, 15)` stdlib.cs:454
  - [dynamix] `simTreeRegClass(MissionEditor, StaticInterior, 12, 13)` scripts/RegisterObjects.cs:29
  - [installs] `simTreeRegClass(MissionEditor, SimDropPoint, 14, 15)` winmissioneditor.cs:30
  - [community] `SimTreeRegClass($GLEdit::Tree,"StaticInterior",12,13)` GLToolbar.cs:57
  - [community] `simTreeRegClass(MissionEditor, StaticShape, 10, 11)` sspw_mods/Krystal_Mod/winMissionEditor.cs:28

## simTreeRegScript
- scripts: stock 1, dynamix 7, installs 1, community 4; calls: stock 16, dynamix 112, installs 16, community 49
- args: 1: stock 2, dynamix 14, installs 2, community 6; 3: stock 14, dynamix 98, installs 14, community 43
  - arg 1: `MissionEditor` 168, `separator` 16, `$separator` 8, `$GLEdit::Tree` 1
  - arg 2: `"Camera Speed Fast"` 12, `"Camera Speed Slow"` 12, `"Camera Speed Turbo"` 12, `"Debug"` 12, `"Focus TedObject"` 12 ... 10 other values
  - arg 3: `"$easyCameraSpeed = 1000;"` 12, `"$easyCameraSpeed = 2000;"` 12, `"$easyCameraSpeed = 500;"` 12, `"Ted(simCanvas);"` 12, `"debug();"` 12 ... 11 other values
  - [stock] `simTreeRegScript(MissionEditor, "showGfx", "showGfx();")` winMissionEditor.cs:53
  - [dynamix] `simTreeRegScript(MissionEditor, "Run TED", "Ted(simCanvas);")` scripts/RegisterObjects.cs:653
  - [installs] `simTreeRegScript(MissionEditor, "Debug", "debug();")` winmissioneditor.cs:62
  - [community] `simTreeRegScript(MissionEditor, "showGfx Software", "showGfxSW();")` sspw_mods/Krystal_Mod/winMissionEditor.cs:54
  - [community] `simTreeRegScript(MissionEditor, "showGfx Hardware", "showGfxHW();")` RegisterObjects.cs:485

## smoothCameraPath
- scripts: community 4; calls: community 5
- args: 0: community 5
  - [community] `smoothCameraPath()` Campaign/Haunts/cin_gl5.cs:22

## snow
- scripts: community 5; calls: community 13
- args: 1: community 4; 3: community 9
  - arg 1: `0` 6, `5` 6, `7` 1
  - arg 2: `0` 7, `5` 2
  - arg 3: `0` 7, `5` 2
  - [community] `snow(5, 5, 0)` DM_Elements.cs:82 (Gen. Stormtrooper MIB)
  - [community] `snow(5, 0, 0)` DM_Frostbite.cs:33 (Gen. Stormtrooper [M.I.B.])

## sqrt
- scripts: stock 2, dynamix 1, community 147; calls: stock 2, dynamix 1, community 390
- args: 1: stock 2, dynamix 1, community 390
  - arg 1: `(%deltaX*%deltaX) + (%deltaY*%deltaY)` 126, `%temp` 63, `(%deltaX * %deltaX) + (%deltaY * %delt..` 52, `(%hyp * %hyp) + (%deltaZ * %deltaZ)` 26, `%dx*%dx+%dy*%dy` 20 ... 23 other values
  - [stock] `sqrt(%timeDrop)` multiplayerStdLib.cs:670
  - [community] `sqrt((%deltaX * %deltaX) + (%deltaY * %deltaY))` SS_Golf.cs:680 (Com. Sentinal [M.I.B.])
  - [community] `sqrt((%sidex * %sidex) + (%sidey * %sidey))` GhostStdLib.cs:180

## squawkChatEnabled
- scripts: stock 1, dynamix 2; calls: stock 1, dynamix 2
- args: 1: stock 1, dynamix 2
  - arg 1: `false` 3
  - [stock] `squawkChatEnabled(false)` training/training4.cs:766

## squawkEnabled
- scripts: stock 4, dynamix 4, installs 2, community 5; calls: stock 8, dynamix 12, installs 2, community 12
- args: 1: stock 6, dynamix 12, community 2; 2: stock 2, installs 2, community 10
  - arg 1: `false` 13, `%cm` 7, `true` 7, `$SquadMateOne` 2, `$SquadMateThree` 2 ... 2 other values
  - arg 2: `%bool` 7, `false` 4, `true` 3
  - [stock] `squawkEnabled(%vehicle, false)` campaign/Cybrid (Advanced)/CE2.cs:469
  - [stock] `squawkEnabled(%cm,%bool)` missionStdLib.cs:1200
  - [dynamix] `squawkEnabled(false)` training/training4.cs:746
  - [community] `squawkEnabled($SquadMateThree, true)` campaign/post-prometheus/ab2.cs:398

## stopAnimSequence
- scripts: stock 3, dynamix 6, community 13; calls: stock 11, dynamix 26, community 60
- args: 2: stock 11, dynamix 26, community 58; 3: community 2
  - arg 1: `$OVeSpawn` 10, `$OVnSpawn` 10, `$OVsSpawn` 10, `$OVwSpawn` 10, `myGetObjectId("MissionGroup/CommTowers..` 6 ... 22 other values
  - arg 2: `0` 78, `Sequence01` 11, `2` 8
  - arg 3: `false` 2
  - [stock] `stopAnimSequence("MissionGroup/Thumper/Thump1", 2)` campaign/Human/HB4.CS:366
  - [stock] `stopAnimSequence(myGetObjectId("MissionGroup/CommTowers/Comm1"), 0)` campaign/Cybrid (Advanced)/CA2.cs:246
  - [dynamix] `stopAnimSequence("MissionGroup/Thumper/ThumpEffect1", 0)` campaign/Human/HB4.CS:353
  - [community] `stopAnimSequence("MissionGroup\\Extra\\cygenflm1", Sequence01)` Canyon_Crusade_SE.cs:261 (GM Mad Dog^WP^)
  - [community] `stopAnimSequence("MissionGroup\\RedBase\\film\\movie", Sequence01)` Asteroid_Assault.cs:328 (GM Mad Dog^WP^)

## stopPlayerVehicle
- scripts: stock 1, dynamix 2, community 4; calls: stock 2, dynamix 4, community 10
- args: 1: stock 2, dynamix 4, community 10
  - arg 1: `$playerId` 11, `%vehicleId` 3, `%object` 2
  - [stock] `stopPlayerVehicle($playerId)` training/training2.cs:72
  - [community] `stopPlayerVehicle(%vehicleId)` nightfall_v1.1/Multiplayer/TDM_Earth_Arena_systems.cs:1074 (Nightfall[oAo] = = = = = = =)
  - [community] `stopPlayerVehicle(%object)` nightfall_v1.1/Multiplayer/CTF_Balance_of_Power_Revision.cs:2363 (Nightfall[oAo] = = = = = = =)

## storeObject
- scripts: installs 2, community 78; calls: installs 2, community 172
- args: 2: installs 2, community 172
  - arg 1: `%object` 42, `_dummyVehicle` 24, `628` 7, `$LargePadTrigger` 6, `%vehicle` 6 ... 56 other values
  - arg 2: `"copyObject.tmp"` 41, `"CopyObject2.tmp"` 20, `"mods\\session\\" @ *$zzmodloader::veh..` 12, `"mods\\session\\[" @ $zzmodloader::veh..` 12, `'temp\\\\clip.tmp'` 7 ... 43 other values
  - [installs] `StoreObject($ME::InspectObject,ObjectTmp)` editor.cs:161
  - [community] `storeobject("MissionGroup\\Ghosts\\merc", "merc.gse")` C&D Into The Light.cs:242 (Gen. Raven [M.I.B.])
  - [community] `StoreObject("Playgui\\RearViewWindow", RearViewWindow)` RearView.cs:98

## strAlign
- scripts: stock 1, dynamix 6, installs 2, community 221; calls: stock 6, dynamix 36, installs 12, community 767
- args: 3: stock 6, dynamix 36, installs 12, community 767
  - arg 1: `1` 373, `3` 122, `strlen($modloader::mod[%m,fileName])-4` 62, `20` 61, `%strlen-3` 30 ... 32 other values
  - arg 2: `left` 396, `l` 393, `r` 30, `"left"` 2
  - arg 3: `getname(%player)` 268, `$modloader::mod[%m,fileName]` 70, `%name` 55, `%str` 33, `%script` 30 ... 66 other values
  - [stock] `strAlign(20, l, getConnection(%playerNum))` missionStdLib.cs:885
  - [dynamix] `strAlign(%widths[%column], r, %score)` STARSIEG/SCRIPTS/MISSIONS.CS:242
  - [installs] `strAlign(20, l, getName(%playerNum))` missionstdlib.cs:885
  - [community] `strAlign(strlen($BanIP[%i]), left, "A" @ %subnet)` RocksServerAdmin.cs:1684
  - [community] `strAlign(strlen($BanIP[%i]), left, "S" @ %subnet)` RocksServerAdmin.cs:2330

## strcat
- scripts: stock 34, dynamix 65, installs 6, community 227; calls: stock 109, dynamix 513, installs 56, community 1182
- args: 1: dynamix 2, community 192; 2: stock 68, dynamix 393, installs 40, community 662; 3: stock 35, dynamix 65, installs 12, community 234; 4: stock 1, dynamix 9, installs 2, community 30; 5: stock 2, dynamix 24, community 33; 6: dynamix 10, community 6; 8: dynamix 1, community 5; 9: stock 2, dynamix 3, community 14; 12: stock 1, dynamix 6, installs 2, community 6
  - arg 1: `%color` 219, `%a` 128, `%playerNum` 115, `$Location` 103, `%nextMeteorite` 100 ... 179 other values
  - arg 2: `"FlagCount"` 129, `"isIt"` 91, `"CarriersKilled"` 86, `"FlagCarried"` 78, `"FlagsCollected"` 72 ... 186 other values
  - arg 3: `", "` 97, `"Base\\"` 48, `");"` 45, `","` 22, `%playerNum` 17 ... 46 other values
  - arg 4: `%color` 48, `", "` 27, `%x` 19, `");"` 15, `" flag"` 12 ... 11 other values
  - arg 5: `"Flag"` 44, `","` 19, `%c0` 15, `getName(%this)` 12, `"!"` 6 ... 6 other values
  - arg 6: `%y` 19, `") killed by "` 15, `"!"` 12, `" needs "` 6, `$chokeValue` 4
  - arg 7: `","` 19, `getName(%destroyer)` 15, `%needMore` 6
  - arg 8: `%z` 19, `" ("` 15, `" more to win"` 6
  - [stock] `strcat($Ted::currPath, %missionName, ".ted.vol")` newMission.cs:66
  - [stock] `strcat(%do1, ", *IDMULT_FOOTY_TOO_MANY_FOULS);")` multiplayer/Starsiege_Football.cs:809 (Brother Youth in Asia of the clan NHMK)
  - [dynamix] `strcat("GAME OVER! \n", %Team, " won the game!")` multiplayer/CTFstdLib.cs:279
  - [installs] `strcat($Ted::currPath, %missionName @ ".mis")` newmission.cs:68
  - [community] `strcat("damageObject(", %vehicleId, ", 10000);")` nightfall_v1.1/Multiplayer/TDM_Earth_Arena_systems.cs:1803 (Nightfall[oAo] = = = = = = =)
  - [community] `strcat(%do2, "\" @ *IDMULT_FOOTY_PENALTY_BOX);")` multiplayer/Hawks_Home.cs:818 (IHI*IG*Black Hawk(t)

## strlen
- scripts: stock 1, dynamix 6, installs 2, community 78; calls: stock 1, dynamix 6, installs 2, community 2119
- args: 1: stock 1, dynamix 6, installs 2, community 2119
  - arg 1: `$modloader::mod[%m,fileName]` 70, `%string` 47, `%len` 42, `$modloader::mod[%m++,fileName]` 41, `%playerID` 40 ... 334 other values
  - [stock] `strlen($ScoreBoard::PlayerColumnHeader[%column])` missionStdLib.cs:873
  - [community] `strlen($Net::flyer[%i, flyerExhaustOffset, %ii])` Nova_NetLib.cs:479
  - [community] `StrLen(Control::GetText($CDMenu::CounterName[%c]))` CDInterface.cs:83

## tankAI
- scripts: stock 19, dynamix 78, installs 38, community 204; calls: stock 19, dynamix 78, installs 38, community 204; **also defined as a script function in the corpus**
- args: 1: community 8; 4: stock 19, dynamix 78, installs 38, community 196
  - arg 1: `"tankFire.ai"` 339
  - arg 2: `"targetPart.ai"` 331
  - arg 3: `"tankManeuver.ai"` 331
  - arg 4: `"tankRetreat.ai"` 331
  - [stock] `tankAI("tankFire.ai", "targetPart.ai","tankManeuver.ai","tankRetreat.ai")` datTank_pi_drea.cs:29
  - [community] `tankAI("tankFire.ai")` datTank_tr_disr.cs:29

## tankAnim
- scripts: stock 19, dynamix 78, installs 38, community 205; calls: stock 19, dynamix 78, installs 38, community 205; **also defined as a script function in the corpus**
- args: 2: stock 19, dynamix 78, installs 38, community 202; 4: community 3
  - arg 1: `2.0` 320, `2` 17, `4` 3
  - arg 2: `0.5` 198, `0.25` 138, `8` 3, `0.55` 1
  - arg 3: `16` 3
  - arg 4: `28` 3
  - [stock] `tankAnim(2.0, 0.25)` datTank_pi_drea.cs:23
  - [stock] `tankAnim(2.0, 0.5)` datTank_rb_artl.cs:25
  - [community] `tankAnim(4, 8, 16, 28)` 97_icec.cs:28
  - [community] `tankAnim(2.0, 0.55)` sspw_mods/Krystal_Mod/datTank_wp_disr.cs:23

## TankBase
- scripts: stock 19, dynamix 78, installs 38, community 204; calls: stock 19, dynamix 78, installs 38, community 204; **also defined as a script function in the corpus**
- args: 8: stock 19, dynamix 78, installs 38, community 204
  - arg 1: `IDVEH_CY_BOLO` 17, `IDVEH_KN_MYRM` 17, `IDVEH_RB_DREA` 17, `IDVEH_TR_DISR` 17, `IDVEH_TR_MYRM` 17 ... 71 other values
  - arg 2: `"MYRM"` 38, `"PALA"` 38, `"DREA"` 35, `"DISR"` 34, `"PRED"` 24 ... 31 other values
  - arg 3: `"ha_pred.dts"` 30, `"kn_myrm.dts"` 19, `"kn_pala.dts"` 19, `"rb_drea.dts"` 19, `"cy_bolo.dts"` 18 ... 42 other values
  - arg 4: `1.00` 29, `15.00` 29, `36.0` 28, `18.00` 26, `40.0` 25 ... 34 other values
  - arg 5: `90.0` 87, `60.00` 50, `45.00` 30, `30.00` 28, `55.00` 25 ... 38 other values
  - arg 6: `0.95` 90, `0.90` 54, `0.85` 43, `0.55` 35, `0.70` 20 ... 25 other values
  - arg 7: `4` 104, `2` 85, `1` 54, `5` 38, `3` 33 ... 5 other values
  - arg 8: `3000` 32, `3215` 28, `2215` 20, `1200` 15, `6000` 14 ... 74 other values
  - [stock] `tankBase(IDVEH_TR_SUPR, TRUPSR, "tr_supr.dts", 5.0, 60.0, 0.9, 2 , 2000)` datTank_tr_supr.cs:10
  - [stock] `tankBase(IDVEH_RB_ARTL, RBARTL, "rb_artl.dts", 20.0 ,90.0 , 0.95 , 4 , 3000)` datTank_rb_artl.cs:10
  - [dynamix] `tankBase(IDVEH_TR_SUPR, TRUPSR, "tr_supr.dts", 5.0, 60.0, 0.9, 2 , 3325)` datTank_tr_supr.cs:10
  - [installs] `tankBase(IDVEH_TR_SUPR, "SUPR", "tr_supr.dts", 5.0, 60.0, 0.9, 2 , 2000)` dattank_tr_supr.cs:10
  - [community] `tankBase(IDgXv_ghfant,"PRED","31_fant.dts", 5, 50, 0.50, 6, 3000)` 31_fant.cs:2
  - [community] `tankBase(IDgXv_pipoun, "BIKE", "23_poun.dts", 6, 25, 0.40, 4, 625)` 23_poun.cs:2

## TankColl
- scripts: stock 19, dynamix 78, installs 38, community 200; calls: stock 19, dynamix 78, installs 38, community 200; **also defined as a script function in the corpus**
- args: 4: stock 19, dynamix 78, installs 38, community 200
  - arg 1: `0.0` 316, `0` 19
  - arg 2: `0.0` 316, `0` 19
  - arg 3: `2.9` 218, `6.9` 97, `5.9` 13, `4.4` 2, `2.6` 1 ... 4 other values
  - arg 4: `3` 218, `7` 97, `6` 13, `4.5` 2, `10` 1 ... 4 other values
  - [stock] `tankColl(0.0, 0.0, 2.9, 3)` datTank_pi_drea.cs:20
  - [stock] `tankColl(0.0, 0.0, 6.9, 7)` datTank_rb_artl.cs:22
  - [installs] `tankColl(0.0, 0.0, 5.9, 6)` dattank_tr_supr.cs:22
  - [community] `tankColl(0.0, 0.0, 3.1, 3.2)` datTank_tr_myrm.cs:20
  - [community] `tankColl(0.0, 0.0, 4.4, 4.5)` dattank_kn_myrm.cs:20

## TankCpit
- scripts: stock 19, dynamix 78, installs 38, community 208; calls: stock 19, dynamix 78, installs 38, community 208; **also defined as a script function in the corpus**
- args: 3: stock 19, dynamix 78, installs 38, community 208
  - arg 1: `0.0` 321, `0` 21, `0.01` 1
  - arg 2: `0.0` 251, `0.15` 32, `0.75` 21, `0` 19, `0.5` 14 ... 6 other values
  - arg 3: `0` 209, `0.0` 94, `-0.3` 32, `0.5` 2, `-0.7` 1 ... 5 other values
  - [stock] `tankCpit(0.0, 0.15, -0.3)` datTank_kn_disr.cs:17
  - [stock] `tankCpit(0.0, 0.0, 0.0)` datTank_rb_artl.cs:19
  - [dynamix] `tankCpit(0.0, 0.75, 0)` datTank_rb_bike.cs:17
  - [installs] `tankCpit(0.0, 0.0, 0)` dattank_rb_drea.cs:17
  - [community] `tankCpit(0.01, 0.0, -1.0)` X ModSet 2/DatTank_tr_snkc.cs:17
  - [community] `tankCpit(0.0, 5.0, -0.7)` sspw_mods/Shadow_Army_Mod/datTank_cy_artl.cs:19

## TankPos
- scripts: stock 19, dynamix 78, installs 38, community 205; calls: stock 19, dynamix 78, installs 38, community 205; **also defined as a script function in the corpus**
- args: 4: stock 19, dynamix 78, installs 38, community 205
  - arg 1: `15.00` 87, `25.00` 83, `30.00` 51, `20.00` 48, `20.0` 11 ... 30 other values
  - arg 2: `3.00` 284, `4` 22, `3.0` 12, `6.00` 8, `1.00` 5 ... 4 other values
  - arg 3: `27.00` 63, `30.00` 63, `36.00` 26, `28.00` 22, `38.00` 17 ... 53 other values
  - arg 4: `-22.95` 90, `-25.50` 77, `-27.20` 30, `-30.60` 25, `-27.63` 24 ... 44 other values
  - [stock] `tankPos(25.00 , 3.00 , 30.00 , -25.50)` datTank_pi_drea.cs:11
  - [stock] `tankPos(15.00 , 3.00 , 27.00 , -22.95)` datTank_rb_artl.cs:13
  - [dynamix] `tankPos(20.00 , 3.00 , 31.00 , -25.50)` datTank_kn_pala.cs:11
  - [installs] `tankPos(15.00 , 3.00 , 28.00 , -22.95)` dattank_ss_bus.cs:11
  - [community] `tankPos(15.00 , 3.00 , 128.00 , -22.95)` sspw_mods/Shadow_Army_Mod/datTank_ss_bus.cs:11
  - [community] `tankPos(55.00 , 5.00 , 120.00 , -50.95)` sspw_mods/xj9/dattank_tr_myrm.cs:11

## TankRot
- scripts: stock 19, dynamix 78, installs 38, community 205; calls: stock 19, dynamix 78, installs 38, community 205; **also defined as a script function in the corpus**
- args: 4: stock 19, dynamix 78, installs 38, community 205
  - arg 1: `6.00` 135, `3.00` 89, `4.50` 31, `5.00` 21, `2.00` 17 ... 13 other values
  - arg 2: `75.00` 97, `55.00` 89, `90.00` 78, `82.50` 16, `75.0` 12 ... 28 other values
  - arg 3: `45.00` 94, `25.00` 90, `35.00` 50, `55.00` 44, `35.0` 12 ... 23 other values
  - arg 4: `45.00` 65, `90.00` 63, `50.00` 60, `10.00` 37, `75.00` 37 ... 26 other values
  - [stock] `tankRot(4.50 , 90.00 , 45.00 , 50.00)` datTank_pi_drea.cs:14
  - [stock] `tankRot(3.00 , 55.00 , 25.00 , 10.00)` datTank_rb_artl.cs:16
  - [dynamix] `tankRot(6.00 , 75.00 , 35.00 , 75.00)` datTank_kn_pala.cs:14
  - [installs] `tankRot(3.00 , 55.00 , 25.00 , 45.00)` dattank_tr_myrm.cs:14
  - [community] `tankRot(6.00 , 180.00 , 110.00 , 180.00)` vehicles/DA6A9B~1.CS:14
  - [community] `tankRot(6.00 , 108.00 , 66.00 , 108.00)` vehicles/DATTAN~3.CS:14

## tankSlide
- scripts: stock 3, dynamix 7, installs 6, community 51; calls: stock 3, dynamix 7, installs 6, community 51; **also defined as a script function in the corpus**
- args: 1: stock 3, dynamix 7, installs 6, community 51
  - arg 1: `0.5` 45, `0` 10, `1` 3, `1.0` 3, `0.6` 2 ... 3 other values
  - [stock] `tankSlide(0.5)` datTank_superPred.cs:29
  - [community] `tankSlide(0.75)` dattank_cy_bolo.cs:29
  - [community] `tankSlide(0.85)` dattank_cy_recl.cs:29

## tankSound
- scripts: stock 19, dynamix 78, installs 38, community 202; calls: stock 19, dynamix 78, installs 38, community 202; **also defined as a script function in the corpus**
- args: 1: community 1; 2: stock 19, dynamix 78, installs 38, community 201
  - arg 1: `IDSFX_TANK_ENGINE_1` 94, `IDSFX_TANK_ENGINE_0` 74, `IDSFX_TANK_ENGINE_3` 74, `IDSFX_TANK_ENGINE_4` 63, `IDSFX_TANK_ENGINE_2` 29 ... 2 other values
  - arg 2: `TRUE` 327, `FALSE` 9
  - [stock] `tankSound(IDSFX_TANK_ENGINE_0, TRUE)` datTank_pi_drea.cs:26
  - [stock] `tankSound(IDSFX_TANK_ENGINE_3, TRUE)` datTank_rb_artl.cs:28
  - [dynamix] `tankSound(IDSFX_TANK_ENGINE_1, TRUE)` datTank_kn_pala.cs:26
  - [installs] `tankSound(IDSFX_TANK_ENGINE_4, TRUE)` dattank_ss_bus.cs:26
  - [community] `tankSound(IDSFX_TARAZEDI_ENGINE1, TRUE)` 01_navi.cs:21
  - [community] `tankSound(IDSFX_PARADIGM_ENGINE1, TRUE)` 04_vanq.cs:21

## Ted::attachToTerrain
- scripts: stock 3, dynamix 12, installs 6, community 9; calls: stock 3, dynamix 12, installs 6, community 9
- args: 0: stock 3, dynamix 12, installs 6, community 9
  - [stock] `Ted::attachToTerrain()` stdlib.cs:109

## Ted::copy
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::copy()` editor.cs:552

## Ted::floatPaste
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::floatPaste()` editor.cs:566

## Ted::floatSelection
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::floatSelection()` editor.cs:580

## Ted::getActionName
- scripts: stock 2, dynamix 2, installs 4, community 3; calls: stock 6, dynamix 10, installs 12, community 11
- args: 1: stock 6, dynamix 10, installs 12, community 11
  - arg 1: `%j` 14, `%level` 7, `Popup::getSelected( TEDModeOne )` 7, `Popup::getSelected( TEDModeTwo )` 7, `Ted::getLButtonActionIndex()` 4
  - [stock] `Ted::getActionName(Popup::getSelected( TEDModeOne ))` editor.cs:606
  - [stock] `Ted::getActionName(Ted::getLButtonActionIndex())` editorConfig.cs:12
  - [dynamix] `Ted::getActionName(Popup::getSelected( TEDModeTwo ))` editor.cs:618
  - [installs] `Ted::getActionName(%level)` editor.cs:745
  - [community] `Ted::getActionName(%j)` editor.cs:458

## Ted::getBrushDetail
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getBrushDetail()` editor.cs:390

## Ted::GetConsoleOptions
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::GetConsoleOptions()` editor.cs:215

## Ted::getLButtonActionIndex
- scripts: stock 1, installs 2, community 1; calls: stock 1, installs 2, community 1
- args: 0: stock 1, installs 2, community 1
  - [stock] `Ted::getLButtonActionIndex()` editorConfig.cs:12

## Ted::getMaterialCount
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getMaterialCount()` editor.cs:394

## Ted::getMaterialIndex
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getMaterialIndex()` editor.cs:398

## Ted::getMaterialName
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%j` 7
  - [stock] `Ted::getMaterialName(%j)` editor.cs:397

## Ted::getMaxBrushDetail
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getMaxBrushDetail()` editor.cs:386

## Ted::getNumActions
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getNumActions()` editor.cs:447

## Ted::getNumTerrainTypes
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getNumTerrainTypes()` editor.cs:377

## Ted::getTerrainType
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getTerrainType()` editor.cs:382

## Ted::getTerrainTypeName
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%j` 7
  - [stock] `Ted::getTerrainTypeName(%j)` editor.cs:380

## Ted::getWorldName
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::getWorldName()` editor.cs:638

## Ted::initTed
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 0: stock 2, dynamix 10, installs 4, community 7
  - [stock] `Ted::initTed()` stdlib.cs:108

## Ted::isActionMouseable
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%j` 7
  - [stock] `Ted::isActionMouseable(%j)` editor.cs:452

## Ted::processAction
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `Ted::getActionName( %level )` 7
  - [stock] `Ted::processAction(Ted::getActionName( %level ))` editor.cs:673

## Ted::redo
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::redo()` editor.cs:596

## Ted::setAdjustVal
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::adjustVal` 20, `$Ted::heightInc` 3
  - [stock] `Ted::setAdjustVal($TED::adjustVal)` stdlib.cs:115
  - [dynamix] `Ted::setAdjustVal($Ted::heightInc)` STARSIEG/SCRIPTS/STDLIB.CS:66

## Ted::setBlockOutline
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::blockDisplayOutline` 20
  - [stock] `Ted::setBlockOutline($TED::blockDisplayOutline)` stdlib.cs:135

## Ted::setBrushDetail
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%level` 7
  - [stock] `Ted::setBrushDetail(%level)` editor.cs:686

## Ted::setFeather
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::brushFeather` 20
  - [stock] `Ted::setFeather($TED::brushFeather)` stdlib.cs:133

## Ted::setHeightVal
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::heightVal` 20, `$Ted::heightVal` 3
  - [stock] `Ted::setHeightVal($TED::heightVal)` stdlib.cs:114

## Ted::setHilightFillColor
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::hilightColorFill` 20, `$Ted::hilightFill` 3
  - [stock] `Ted::setHilightFillColor($TED::hilightColorFill)` stdlib.cs:127
  - [dynamix] `Ted::setHilightFillColor($Ted::hilightFill)` STARSIEG/SCRIPTS/STDLIB.CS:72

## Ted::setHilightFrameColor
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::hilightColorFrame` 20, `$Ted::hilightFrame` 3
  - [stock] `Ted::setHilightFrameColor($TED::hilightColorFrame)` stdlib.cs:126
  - [dynamix] `Ted::setHilightFrameColor($Ted::hilightFrame)` STARSIEG/SCRIPTS/STDLIB.CS:71

## Ted::setHilightShow
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: dynamix 1, community 2; 3: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::hilightDisplayFrame` 20, `$Ted::hilightShow` 3
  - arg 2: `$TED::hilightDisplayFill` 20
  - arg 3: `$TED::hilightDisplayOutline` 20
  - [stock] `Ted::setHilightShow($TED::hilightDisplayFrame, $TED::hilightDisplayFill, $TED::hilightDisplayOutline)` stdlib.cs:125
  - [dynamix] `Ted::setHilightShow($Ted::hilightShow)` STARSIEG/SCRIPTS/STDLIB.CS:70

## Ted::setLButtonAction
- scripts: stock 2, dynamix 2, installs 4, community 3; calls: stock 6, dynamix 8, installs 12, community 10
- args: 1: stock 6, dynamix 8, installs 12, community 10
  - arg 1: `%string` 14, `Ted::getActionName( Popup::getSelected..` 14, `$prevMouseAction` 4, `%action` 4
  - [stock] `Ted::setLButtonAction(Ted::getActionName( Popup::getSelected( TEDModeOne ) ))` editor.cs:606
  - [stock] `Ted::setLButtonAction($prevMouseAction)` editorConfig.cs:18
  - [dynamix] `Ted::setLButtonAction(Ted::getActionName( Popup::getSelected( TEDModeTwo ) ))` editor.cs:618
  - [installs] `Ted::setLButtonAction(%action)` editorconfig.cs:13
  - [community] `Ted::setLButtonAction(%string)` editor.cs:617

## Ted::setMatIndexVal
- scripts: stock 3, dynamix 11, installs 6, community 7; calls: stock 3, dynamix 11, installs 6, community 7
- args: 1: stock 3, dynamix 11, installs 6, community 7
  - arg 1: `$TED::matIndexVal` 20, `%level` 7
  - [stock] `Ted::setMatIndexVal($TED::matIndexVal)` stdlib.cs:120
  - [stock] `Ted::setMatIndexVal(%level)` editor.cs:691

## Ted::setPinDetailMax
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::pinMaxVal` 20
  - [stock] `Ted::setPinDetailMax($TED::pinMaxVal)` stdlib.cs:118

## Ted::setPinDetailVal
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::pinDetailVal` 20
  - [stock] `Ted::setPinDetailVal($TED::pinDetailVal)` stdlib.cs:117

## Ted::setRButtonAction
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 5, dynamix 10, installs 10, community 10
- args: 1: stock 5, dynamix 10, installs 10, community 10
  - arg 1: `""` 35
  - [stock] `TED::setRButtonAction("")` editor.cs:373

## Ted::setScaleVal
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::scaleVal` 20
  - [stock] `Ted::setScaleVal($TED::scaleVal)` stdlib.cs:116

## Ted::setSelectFillColor
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::selectionColorFill` 20, `$Ted::selectFill` 3
  - [stock] `Ted::setSelectFillColor($TED::selectionColorFill)` stdlib.cs:124
  - [dynamix] `Ted::setSelectFillColor($Ted::selectFill)` STARSIEG/SCRIPTS/STDLIB.CS:69

## Ted::setSelectFrameColor
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::selectionColorFrame` 20, `$Ted::selectFrame` 3
  - [stock] `Ted::setSelectFrameColor($TED::selectionColorFrame)` stdlib.cs:123
  - [dynamix] `Ted::setSelectFrameColor($Ted::selectFrame)` STARSIEG/SCRIPTS/STDLIB.CS:68

## Ted::setSelectShow
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: dynamix 1, community 2; 3: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::selectionDisplayFrame` 20, `$Ted::selectShow` 3
  - arg 2: `$TED::selectionDisplayFill` 20
  - arg 3: `$TED::selectionDisplayOutline` 20
  - [stock] `Ted::setSelectShow($TED::selectionDisplayFrame, $TED::selectionDisplayFill, $TED::selectionDisplayOutline)` stdlib.cs:122
  - [dynamix] `Ted::setSelectShow($Ted::selectShow)` STARSIEG/SCRIPTS/STDLIB.CS:67

## Ted::setShadowFillColor
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::shadowColorFill` 20, `$Ted::shadowFill` 3
  - [stock] `Ted::setShadowFillColor($TED::shadowColorFill)` stdlib.cs:130
  - [dynamix] `Ted::setShadowFillColor($Ted::shadowFill)` STARSIEG/SCRIPTS/STDLIB.CS:75

## Ted::setShadowFrameColor
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$TED::shadowColorFrame` 20, `$Ted::shadowFrame` 3
  - [stock] `Ted::setShadowFrameColor($TED::shadowColorFrame)` stdlib.cs:129
  - [dynamix] `Ted::setShadowFrameColor($Ted::shadowFrame)` STARSIEG/SCRIPTS/STDLIB.CS:74

## Ted::setShadowShow
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: dynamix 1, community 2; 3: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::shadowDisplayFrame` 20, `$Ted::shadowShow` 3
  - arg 2: `$TED::shadowDisplayFill` 20
  - arg 3: `$TED::shadowDisplayOutline` 20
  - [stock] `Ted::setShadowShow($TED::shadowDisplayFrame, $TED::shadowDisplayFill, $TED::shadowDisplayOutline)` stdlib.cs:128
  - [dynamix] `Ted::setShadowShow($Ted::shadowShow)` STARSIEG/SCRIPTS/STDLIB.CS:73

## Ted::setSmoothVal
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::smoothVal` 20
  - [stock] `Ted::setSmoothVal($TED::smoothVal)` stdlib.cs:119

## Ted::setSnap
- scripts: stock 2, dynamix 9, installs 4, community 5; calls: stock 2, dynamix 9, installs 4, community 5
- args: 1: stock 2, dynamix 9, installs 4, community 5
  - arg 1: `$TED::brushSnap` 20
  - [stock] `Ted::setSnap($TED::brushSnap)` stdlib.cs:132

## Ted::setTerrainType
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 1: stock 1, dynamix 2, installs 2, community 2
  - arg 1: `%level` 7
  - [stock] `TED::setTerrainType(%level)` editor.cs:681

## Ted::undo
- scripts: stock 1, dynamix 2, installs 2, community 2; calls: stock 1, dynamix 2, installs 2, community 2
- args: 0: stock 1, dynamix 2, installs 2, community 2
  - [stock] `Ted::undo()` editor.cs:588

## Ted::window
- scripts: stock 2, dynamix 10, installs 4, community 7; calls: stock 2, dynamix 10, installs 4, community 7
- args: 1: stock 2, dynamix 10, installs 4, community 7
  - arg 1: `$Ted::mainWindow` 23
  - [stock] `Ted::window($Ted::mainWindow)` stdlib.cs:138

## TextList::AddLine
- scripts: stock 1, dynamix 2, installs 2, community 12; calls: stock 2, dynamix 4, installs 4, community 27
- args: 2: stock 2, dynamix 4, installs 4, community 27
  - arg 1: `"FileList"` 19, `"GroupList"` 7, `"NameList"` 7, `"Catagory"@%i@"List"` 2, `Internal_Info` 1 ... 1 other values
  - arg 2: `%fileName` 13, `$ME::Group[%group, %i]` 7, `$ME::Group[%i]` 7, `%modName @ " (" @ %fileName @ ")"` 6, `$CDMenu::ButtonText[%i,%d]@$CDMenu::Bu..` 2 ... 2 other values
  - [stock] `TextList::AddLine("NameList", $ME::Group[%group, %i])` editor.cs:97
  - [dynamix] `TextList::AddLine("GroupList", $ME::Group[%i])` editor.cs:323
  - [community] `textList::AddLine("FileList", %modName @ " (" @ %fileName @ ")")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:562
  - [community] `TextList::AddLine(Internal_Info, $TarComponent[%I])` TargetInfo.cs:84

## TextList::Clear
- scripts: stock 1, dynamix 2, installs 2, community 11; calls: stock 3, dynamix 6, installs 6, community 18
- args: 1: stock 3, dynamix 6, installs 6, community 18
  - arg 1: `"NameList"` 14, `"FileList"` 8, `"GroupList"` 7, `Internal_Info` 2, `Weapon_Info` 2
  - [stock] `TextList::clear("GroupList")` editor.cs:319
  - [dynamix] `TextList::clear("NameList")` editor.cs:92
  - [community] `TextList::Clear(Internal_Info)` TargetInfo.cs:32
  - [community] `textList::clear("FileList")` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:537

## translucentCockpit
- scripts: stock 2, dynamix 2, installs 3, community 20; calls: stock 2, dynamix 2, installs 3, community 32; **also defined as a script function in the corpus**
- args: 0: stock 2, dynamix 2, installs 3, community 32
  - [stock] `translucentCockpit()` datHerc_cin_apoc.cs:30

## TRForceToDebrief
- scripts: stock 1, dynamix 1; calls: stock 1, dynamix 1
- args: 1: stock 1, dynamix 1
  - arg 1: `%string` 2
  - [stock] `TRForceToDebrief(%string)` training/training_fns.cs:23

## turretAI
- scripts: stock 1, dynamix 3, installs 2, community 2; calls: stock 10, dynamix 25, installs 20, community 16; **also defined as a script function in the corpus**
- args: 1: stock 10, dynamix 25, installs 20, community 16
  - arg 1: `"turretFire.ai"` 71
  - [stock] `turretAI("turretFire.ai")` datTurret.cs:10

## turretBase
- scripts: stock 1, dynamix 3, installs 2, community 2; calls: stock 34, dynamix 92, installs 68, community 58; **also defined as a script function in the corpus**
- args: 10: stock 34, dynamix 92, installs 68, community 58
  - arg 1: `IDTRT_C_LAS` 12, `IDTRT_H_DESERT_LAS_SHORT` 12, `IDTRT_H_TITAN_LAS_SHORT` 12, `IDTRT_T_CANNON` 11, `IDTRT_C_MSSL` 8 ... 26 other values
  - arg 2: `"cLaserTurret.dts"` 12, `"hDesertLaserShort.dts"` 12, `"hTitanLaserShort.dts"` 12, `"hTrooperCannon.dts"` 11, `"cMissleTurret.dts"` 8 ... 26 other values
  - arg 3: `"HULK_10X10.DTS"` 252
  - arg 4: `1.0` 252
  - arg 5: `500.0` 252
  - arg 6: `1.0` 252
  - arg 7: `0.2` 252
  - arg 8: `-1` 238, `1` 14
  - [stock] `turretBase(IDTRT_H_CANNON, "hCannon.dts", "HULK_10X10.DTS", 1.0, 500.0, 1.0, 0.2, -1, 2, 0)` datTurret.cs:86
  - [dynamix] `turretBase(IDTRT_R_GUN, "hRebelARTL.dts", "HULK_10X10.DTS", 1.0, 500.0, 1.0, 0.2, 1, 1, 0)` STARSIEG/SCRIPTS/DATTURRE.CS:242
  - [installs] `turretBase(IDTRT_C_LAS, "cLaserTurret.dts", "HULK_10X10.DTS", 1.0, 500.0, 1.0, 0.2, 1, 1, 0)` datturret.cs:47
  - [community] `turretBase(IDTRT_C_LAS, "cLaserTurret.dts", "HULK_10X10.DTS", 1.0, 500.0, 1.0, 0.2, 1, 1, 1)` scripts/scripts.vol/datTurret.cs:302
  - [community] `turretBase(IDTRT_C_MSSL, "cMissleTurret.dts", "HULK_10X10.DTS", 1.0, 500.0, 1.0, 0.2, -1, 12, 1)` datTurret.cs:60

## unbind
- scripts: stock 1, dynamix 2, community 11; calls: stock 2, dynamix 4, community 28
- args: 3: stock 2, dynamix 4, community 18; 4: community 9; 5: community 1
  - arg 1: `keyboard0` 27, `keyboard` 6, `joystick0` 1
  - arg 2: `make` 34
  - arg 3: `escape` 16, `control` 8, `m` 3, `space` 3, `$CDMenu::KeybindKey` 1 ... 3 other values
  - arg 4: `"r"` 8, `$CDMenu::KeybindKey` 1, `shift` 1
  - arg 5: `"J"` 1
  - [stock] `unbind(keyboard, make, space)` training/training2.cs:60
  - [dynamix] `unbind(keyboard, make, m)` training/training2.cs:27
  - [community] `unbind(keyboard0,make,$CDMenu::KeybindKey)` CDInterface.cs:453
  - [community] `unbind(keyboard0, make, alt, shift, "J")` RocksServerAdmin.cs:3569

## unfocus
- scripts: stock 2, dynamix 3, installs 4, community 8; calls: stock 7, dynamix 12, installs 14, community 19
- args: 0: community 3; 1: stock 7, dynamix 12, installs 14, community 16
  - arg 1: `TedObject` 28, `MissionEditor` 21
  - [stock] `unfocus(MissionEditor)` newMission.cs:73
  - [stock] `unfocus(TedObject)` editor.cs:305
  - [community] `unfocus()` Harv_Desert_of_Ice-1.5.cs:133

## unFocusCamera
- scripts: stock 1, dynamix 1, installs 2, community 3; calls: stock 1, dynamix 1, installs 2, community 3
- args: 1: stock 1, dynamix 1, installs 2, community 3
  - arg 1: `$ME::camera` 7
  - [stock] `UnFocusCamera($ME::camera)` newMission.cs:71

## unlockWindowSize
- scripts: community 17; calls: community 17
- args: 1: community 17
  - arg 1: `simcanvas` 17
  - [community] `unlockWindowSize(simcanvas)` Nova_start.cs:97

## vehicleArtillery
- scripts: stock 3, dynamix 7, installs 6, community 19; calls: stock 3, dynamix 7, installs 6, community 19; **also defined as a script function in the corpus**
- args: 1: stock 3, dynamix 7, installs 6, community 19
  - arg 1: `true` 35
  - [stock] `vehicleArtillery(true)` datTank_rb_artl.cs:7

## vehiclePilotable
- scripts: stock 18, dynamix 46, installs 36, community 135; calls: stock 18, dynamix 46, installs 36, community 177; **also defined as a script function in the corpus**
- args: 0: community 2; 1: stock 18, dynamix 46, installs 36, community 175
  - arg 1: `false` 166, `true` 109
  - [stock] `vehiclePilotable(false)` datTank_pi_drea.cs:6
  - [installs] `vehiclePilotable(true)` datflyer_kn_bans.cs:6
  - [community] `vehiclePilotable()` mod Vehicle Pack/dattank_ss_bus.cs:6

## violate
- scripts: stock 2, dynamix 1, community 11; calls: stock 2, dynamix 1, community 19
- args: 1: stock 2, dynamix 1, community 19
  - arg 1: `%d` 9, `%attacker` 8, `%guy` 2, `%vehicle` 2, `%player.rc_tv` 1
  - [stock] `violate(%attacker)` multiplayerStdLib.cs:886
  - [community] `violate(%player.rc_tv)` maps/DF_RemoteLib.cs:412
  - [community] `violate(%vehicle)` RocksServerAdmin.cs:433

## weaponAmmo
- scripts: stock 1, dynamix 6, installs 2, community 30; calls: stock 32, dynamix 191, installs 64, community 788; **also defined as a script function in the corpus**
- args: 4: stock 32, dynamix 191, installs 64, community 788
  - arg 1: `24` 90, `32` 87, `31` 86, `19` 69, `25` 66 ... 53 other values
  - arg 2: `10` 171, `30` 121, `6` 98, `8` 90, `25` 80 ... 54 other values
  - arg 3: `10` 171, `30` 122, `6` 98, `8` 90, `25` 80 ... 53 other values
  - arg 4: `1` 922, `21` 77, `31` 23, `3` 18, `2` 11 ... 11 other values
  - [stock] `weaponAmmo(16 , 9000 , 9000 , 31)` datWeapon.cs:394
  - [dynamix] `weaponAmmo(17 , 4000 , 4000 , 21)` datWeapon.cs:418
  - [installs] `weaponAmmo(18 , 5000 , 5000 , 21)` datweapon.cs:442
  - [community] `weaponAmmo(%projectileID, %maxAmmo, %startAmmo, %roundsPerVolley)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1268
  - [community] `weaponAmmo(16 , 15000 , 15000 , 12)` X ModSet 1/datWeapon.cs:396

## weaponEnergy
- scripts: stock 1, dynamix 6, installs 2, community 32; calls: stock 21, dynamix 126, installs 42, community 562; **also defined as a script function in the corpus**
- args: 3: stock 21, dynamix 126, installs 42, community 562
  - arg 1: `2` 96, `13` 65, `9` 65, `12` 36, `1` 35 ... 44 other values
  - arg 2: `100` 70, `30` 70, `155` 49, `20` 49, `200` 35 ... 71 other values
  - arg 3: `50.00` 180, `15.00` 101, `20.00` 85, `25.00` 62, `45.00` 57 ... 56 other values
  - [stock] `weaponEnergy(10 , 110 , 50.00)` datWeapon.cs:247
  - [dynamix] `weaponEnergy(12 , 140 , 60.00)` datWeapon.cs:295
  - [installs] `weaponEnergy(13 , 155 , 50.00)` datweapon.cs:319
  - [community] `weaponEnergy(%projectileID, %chargeLimit, %chargeRate)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1282
  - [community] `weaponEnergy(34 , 18.75, 150.00)` datWeapon.cs:297

## weaponGeneral
- scripts: stock 1, dynamix 6, installs 2, community 32; calls: stock 53, dynamix 317, installs 106, community 1349; **also defined as a script function in the corpus**
- args: 3: stock 53, dynamix 317, installs 106, community 1349
  - arg 1: `2.0` 332, `1.0` 285, `1.5` 221, `3.0` 104, `4.0` 102 ... 67 other values
  - arg 2: `0.0` 1267, `3.0` 187, `4.0` 89, `2.0` 73, `0.00` 36 ... 24 other values
  - arg 3: `T` 1230, `F` 593, `%converge` 2
  - [stock] `weaponGeneral(1.20 , 0.00 , T)` datWeapon.cs:508
  - [dynamix] `weaponGeneral(5.0 , 10.0 , F)` datWeapon.cs:925
  - [installs] `weaponGeneral(1.0 , 0.0 , T)` datweapon.cs:23
  - [community] `weaponGeneral(%reloadTime, %lockTime, %converge)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1266
  - [community] `weaponGeneral(150.00 ,45.00 , T)` datWeaponDLord.cs:956

## weaponInfo1
- scripts: stock 1, dynamix 6, installs 2, community 32; calls: stock 53, dynamix 317, installs 106, community 1350; **also defined as a script function in the corpus**
- args: 6: stock 53, dynamix 317, installs 106, community 1350
  - arg 1: `IDWEA_TUR_CAN` 34, `IDWEA_TUR_ISENT` 33, `IDWEA_LAS` 32, `IDWEA_TUR_IVIP1` 32, `IDWEA_BLAS` 31 ... 279 other values
  - arg 2: `IDWDESC_TUR_CAN` 34, `IDWDESC_TUR_ISENT` 33, `IDWDESC_LAS` 32, `IDWDESC_TUR_IVIP1` 32, `IDWDESC_BLAS` 31 ... 278 other values
  - arg 3: `"HBC_S.bmp"` 162, `"HLAS_S.bmp"` 135, `"VIP_S.bmp"` 95, `"ARA_S.bmp"` 88, `"PRX_S.bmp"` 87 ... 62 other values
  - arg 4: `"HBC_SD.bmp"` 160, `"HLAS_SD.bmp"` 135, `"VIP_SD.bmp"` 93, `"ARA_SD.bmp"` 85, `"PRX_SD.bmp"` 84 ... 54 other values
  - arg 5: `"HBC_L.bmp"` 161, `"HLAS_L.bmp"` 135, `"VIP_L.bmp"` 95, `"ARA_L.bmp"` 88, `"PRX_L.bmp"` 87 ... 75 other values
  - arg 6: `"HBC_LD.bmp"` 161, `"HLAS_LD.bmp"` 135, `"VIP_LD.bmp"` 95, `"ARA_LD.bmp"` 88, `"PRX_LD.bmp"` 87 ... 76 other values
  - [stock] `weaponInfo1(IDWEA_BC, IDWDESC_BC, "BC_S.bmp", "BC_SD.bmp", "BC_L.bmp", "BC_LD.bmp")` datWeapon.cs:451
  - [dynamix] `weaponInfo1(IDWEA_LAS, IDWDESC_LAS, "LAS_S.bmp", "LAS_SD.bmp", "LAS_L.bmp", "LAS_LD.bmp")` datWeapon.cs:14
  - [installs] `weaponInfo1(IDWEA_EMP, IDWDESC_EMP, "EMP_S.bmp", "EMP_SD.bmp", "EMP_L.bmp", "EMP_LD.bmp")` datweapon.cs:110
  - [community] `weaponInfo1(IDWEA_MBC, IDWDESC_MBC, "BC_S.bmp", "BC_SD.bmp", "BC_L.bmp", "BC_LD.bmp")` datWeapon.cs:110
  - [community] `weaponInfo1(IDWEA_QTS, IDWDESC_QTS, "BC_S.bmp", "BC_SD.bmp", "BC_L.bmp", "BC_LD.bmp")` 4101Weapon.cs:549

## weaponInfo2
- scripts: stock 1, dynamix 6, installs 2, community 32; calls: stock 53, dynamix 317, installs 106, community 1351; **also defined as a script function in the corpus**
- args: 3: stock 53, dynamix 317, installs 106, community 1350; 4: community 1
  - arg 1: `5` 497, `4` 267, `2` 258, `3` 248, `6` 175 ... 7 other values
  - arg 2: `1000` 158, `150` 137, `500` 86, `900` 61, `700` 56 ... 223 other values
  - arg 3: `5.00` 307, `3.00` 236, `4.00` 173, `10.00` 135, `2.00` 124 ... 78 other values
  - arg 4: `7.00` 1
  - [stock] `weaponInfo2(8 , 1225 , 10.50)` datWeapon.cs:307
  - [dynamix] `weaponInfo2(8 , 4250 , 10.50)` datWeapon.cs:307
  - [installs] `weaponInfo2(5 , 1015 , 10.00)` datweapon.cs:478
  - [community] `weaponInfo2(%techLevel, %combatValue, %mass)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1264
  - [community] `weaponInfo2(5 , 490 , 6.00 , 7.00)` sspw_mods/xj9/datWeapon.cs:585

## weaponIsInPlanetInventory
- scripts: stock 1, dynamix 5, installs 2, community 4; calls: stock 1, dynamix 5, installs 2, community 4
- args: 1: stock 1, dynamix 5, installs 2, community 4
  - arg 1: `%id` 12
  - [stock] `weaponIsInPlanetInventory(%id)` missionStdLib.cs:997

## weaponMuzzle
- scripts: stock 1, dynamix 6, installs 2, community 30; calls: stock 42, dynamix 243, installs 84, community 1107; **also defined as a script function in the corpus**
- args: 7: stock 42, dynamix 243, installs 84, community 1107
  - arg 1: `"mz_smok.dts"` 268, `"mz_rail.dts"` 232, `"mz_las.dts"` 192, `"mz_blas.dts"` 170, `"mz_plas.dts"` 111 ... 23 other values
  - arg 2: `"mz_smokT.dts"` 268, `"mz_railT.dts"` 232, `"mz_blasT.dts"` 204, `"mz_lasT.dts"` 159, `"mz_plasT.dts"` 111 ... 21 other values
  - arg 3: `T` 1163, `F` 311, `%faceCamera` 2
  - arg 4: `255` 407, `72` 301, `0` 287, `112` 239, `239` 160 ... 20 other values
  - arg 5: `208` 380, `150` 308, `0` 294, `246` 239, `90` 129 ... 22 other values
  - arg 6: `255` 386, `62` 380, `0` 270, `116` 240, `90` 159 ... 19 other values
  - arg 7: `2.5` 1119, `0` 248, `4` 31, `100` 24, `5.0` 8 ... 21 other values
  - [stock] `weaponMuzzle("mz_smok.dts", "mz_smokT.dts", T, 0 , 0 , 0 , 0)` datWeapon.cs:577
  - [dynamix] `weaponMuzzle("mz_las.dts", "mz_lasT.dts", T, 239 , 90 , 90 , 2.5)` datWeapon.cs:20
  - [installs] `weaponMuzzle("mz_las.dts", "mz_lasT.dts", T, 239 , 160 , 90 , 2.5)` datweapon.cs:44
  - [community] `weaponMuzzle("mz_las.dts", "mz_lasT.dts", T, 0, 0, 0, 0)` datWeaponTarazedi.cs:122
  - [community] `weaponMuzzle("mz_las.dts", "mz_lasT.dts", T, 255, 0, 0, 2)` 4101Weapon.cs:164

## weaponShot
- scripts: stock 1, dynamix 6, installs 2, community 32; calls: stock 57, dynamix 336, installs 114, community 1658; **also defined as a script function in the corpus**
- args: 3: stock 54, dynamix 323, installs 108, community 1395; 4: stock 3, dynamix 13, installs 6, community 263
  - arg 1: `0.00` 2042, `0.0` 37, `0` 32, `-0.80` 4, `0.30` 4 ... 29 other values
  - arg 2: `2.00` 373, `1.00` 280, `2.20` 212, `3.20` 151, `1.50` 121 ... 54 other values
  - arg 3: `1.00` 746, `0.00` 207, `0.80` 184, `1.50` 164, `0.60` 148 ... 47 other values
  - arg 4: `0.0` 62, `0.2` 62, `0.4` 43, `0.3` 31, `0.1` 26 ... 27 other values
  - [stock] `weaponShot(0.00 , 2.20 , 0.80 , 0.2)` datWeapon.cs:75
  - [dynamix] `weaponShot(0.00 , 1.90 , 0.40 , 0.17)` STARSIEG/SCRIPTS/DATWEAPO.CS:99
  - [installs] `weaponShot(0.00 , 2.20 , 0.80 , 0.4)` datweapon.cs:76
  - [community] `weaponShot(%fireOffsetX, %fireOffsetY, %fireOffsetZ)` github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1267
  - [community] `weaponShot(-300.00 , -500.00 , 500.0 , 2.0)` datWeaponDLord.cs:983

## windowsMouseDisable
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 1, dynamix 8, installs 2, community 6
- args: 1: stock 1, dynamix 8, installs 2, community 6
  - arg 1: `"simCanvas"` 15, `$GLEdit::Canvas` 1, `simCanvas` 1
  - [stock] `windowsMouseDisable("simCanvas")` stdlib.cs:18
  - [community] `windowsMouseDisable($GLEdit::Canvas)` GLToolbar.cs:37
  - [community] `windowsMouseDisable(simCanvas)` stdlib.cs:18

## windowsMouseEnable
- scripts: stock 1, dynamix 8, installs 2, community 6; calls: stock 1, dynamix 8, installs 2, community 6
- args: 1: stock 1, dynamix 8, installs 2, community 6
  - arg 1: `"simCanvas"` 15, `$GLEdit::Canvas` 1, `simCanvas` 1
  - [stock] `windowsMouseEnable("simCanvas")` stdlib.cs:12
  - [community] `windowsMouseEnable($GLEdit::Canvas)` GLToolbar.cs:28
  - [community] `windowsMouseEnable(simCanvas)` stdlib.cs:12

