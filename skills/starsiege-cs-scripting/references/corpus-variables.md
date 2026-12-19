# `$Namespace::variables` in the scripts

Counted from 4747 Starsiege scripts (stock 293, dynamix 782, installs 364, community 3308): **stock** are the scripts shipped with the game, **dynamix** the scripts of Dynamix's other discs (the betas, the German and French discs), **installs** scripts found in players' installs that are not stock, **community** the rest.
Every `$server::` name, and the 60 most used names of each other namespace (the rest counted in its last row): the
scripts using it (stock / dynamix / installs / community), how often it is assigned, and one stock assignment. Plain `$name`
globals are left out (too many, script-private).

## $server::  (64 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$server::TeamPlay` | stock 66, dynamix 105, installs 18, community 1465 | 1583 | `$server::TeamPlay = true;` |
| `$server::AllowTeamRed` | stock 43, dynamix 49, installs 16, community 1325 | 1430 | `$server::AllowTeamRed = false;` |
| `$server::AllowTeamYellow` | stock 43, dynamix 49, installs 16, community 1322 | 1427 | `$server::AllowTeamYellow = false;` |
| `$server::AllowTeamPurple` | stock 43, dynamix 49, installs 16, community 1318 | 1427 | `$server::AllowTeamPurple = true;` |
| `$server::AllowTeamBlue` | stock 43, dynamix 49, installs 16, community 1316 | 1426 | `$server::AllowTeamBlue = true;` |
| `$server::AllowDeathmatch` | stock 26, dynamix 35, installs 15, community 1292 | 1369 | `$server::AllowDeathmatch = false;` |
| `$server::AllowTeamPlay` | stock 26, dynamix 22, installs 15, community 1282 | 1346 | `$server::AllowTeamPlay = true;` |
| `$server::disableTeamRed` | stock 11, dynamix 2, installs 14, community 1109 | 1137 | `$server::disableTeamRed = true;` |
| `$server::disableTeamYellow` | stock 11, dynamix 2, installs 14, community 1109 | 1142 | `$server::disableTeamYellow = true;` |
| `$server::disableTeamBlue` | stock 11, dynamix 2, installs 14, community 1107 | 1135 | `$server::disableTeamBlue = false;` |
| `$server::disableTeamPurple` | stock 11, dynamix 2, installs 14, community 1105 | 1133 | `$server::disableTeamPurple = false;` |
| `$server::TimeLimit` | stock 26, dynamix 42, installs 4, community 286 | 319 | `$server::TimeLimit =                               20;` |
| `$server::HudMapViewOffsetX` | stock 20, dynamix 34, installs 4, community 291 | 346 | `$server::HudMapViewOffsetX = 0;` |
| `$server::HudMapViewOffsetY` | stock 20, dynamix 34, installs 4, community 291 | 346 | `$server::HudMapViewOffsetY = 0;` |
| `$server::MaxPlayers` | stock 25, dynamix 40, installs 3, community 245 | 290 | `$server::MaxPlayers =                              16;` |
| `$server::Mission` | stock 28, dynamix 54, installs 9, community 183 | 375 | `$server::Mission = %mission;` |
| `$server::MassLimit` | stock 25, dynamix 40, installs 2, community 186 | 543 | `$server::MassLimit =                                0;` |
| `$server::Password` | stock 25, dynamix 43, installs 1, community 148 | 182 | `$server::Password =                                 "";` |
| `$server::AllowMixedTech` | stock 20, dynamix 10, installs 1, community 183 | 519 | `$server::AllowMixedTech =                            TRUE  ;` |
| `$server::TeamDamage` | community 204 | 209 |  |
| `$server::FragLimit` | stock 25, dynamix 40, installs 2, community 135 | 186 | `$server::FragLimit =                               0;` |
| `$server::HostName` | stock 24, dynamix 34, installs 1, community 141 | 193 | `$server::Hostname =                                strcat($Location, ": CTF Al..` |
| `$server::DropInProgress` | stock 25, dynamix 40, installs 3, community 124 | 177 | `$server::DropInProgress =                            TRUE  ;` |
| `$server::CombatValueLimit` | stock 25, dynamix 40, installs 2, community 120 | 172 | `$server::CombatValueLimit =                         0;` |
| `$server::TeamMassLimit` | stock 25, dynamix 40, installs 2, community 120 | 172 | `$server::TeamMassLimit =                            0;` |
| `$server::TeamCombatValueLimit` | stock 25, dynamix 40, installs 2, community 120 | 172 | `$server::TeamCombatValueLimit =                     0;` |
| `$server::TechLevelLimit` | stock 25, dynamix 40, installs 2, community 120 | 172 | `$server::TechLevelLimit =                          0;` |
| `$server::FactoryVehOnly` | stock 20, dynamix 10, installs 1, community 116 | 147 | `$server::FactoryVehOnly =                           FALSE  ;` |
| `$server::UDPPortNumber` | stock 3, dynamix 24, installs 6, community 36 | 43 | `$server::UDPPortNumber = 29001;` |
| `$server::Dedicated` | stock 1, dynamix 9, installs 1, community 26 | 37 | `$server::Dedicated = true;` |
| `$server::PasswordSet` | stock 1, dynamix 9, installs 1, community 23 | 72 | `$server::PasswordSet = false;` |
| `$server::MissionFileName` | stock 2, dynamix 8, installs 4, community 9 | 21 | `$server::MissionFileName = %mission @ ".mis";` |
| `$server::SpawnLimit` | stock 1, dynamix 6, installs 2, community 6 | 0 |  |
| `$server::enforceNova` | community 12 | 0 |  |
| `$server::AllowHercs` | dynamix 12 | 12 |  |
| `$server::AllowTanks` | dynamix 12 | 12 |  |
| `$server::AllowFlyers` | dynamix 12 | 12 |  |
| `$server::NoneDedicatedPlayerLimit` | stock 2, installs 1, community 6 | 9 | `$server::NoneDedicatedPlayerLimit = 16;` |
| `$server::timescale` | community 8 | 10 |  |
| `$server::logFile` | dynamix 5, community 1 | 6 |  |
| `$server::logVerbose` | dynamix 5, community 1 | 6 |  |
| `$server::IPXPortNumber` | installs 1, community 4 | 5 |  |
| `$server::votingOpen` | community 5 | 5 |  |
| `$server::voteTotal` | community 5 | 0 |  |
| `$server::IPXActivate` | installs 1, community 3 | 4 |  |
| `$server::UDPActivate` | installs 1, community 3 | 4 |  |
| `$server::sendWeaponData` | community 4 | 0 |  |
| `$server::sendMountData` | community 4 | 0 |  |
| `$server::sendVehicleData` | community 4 | 0 |  |
| `$server::droneSlots` | community 4 | 1 |  |
| `$server::maxFileSize` | community 3 | 0 |  |
| `$Server::HostPublicGame` | community 3 | 3 |  |
| `$Server::loopWaitMs` | community 3 | 3 |  |
| `$Server::PortNumber` | community 2 | 0 |  |
| `$server::HoardMode` | community 2 | 1 |  |
| `$server::PointLimit` | community 2 | 3 |  |
| `$server::Respawn` | community 1 | 3 |  |
| `$server::AutoShuffle` | community 1 | 1 |  |
| `$server::maxDownloadSize` | community 1 | 0 |  |
| `$server::disableTeamYello` | community 1 | 1 |  |
| `$server::disableTeamPuple` | community 1 | 1 |  |
| `$server::ConnectViaTCPIP` | community 1 | 1 |  |
| `$server::HudMapViewOffset` | community 1 | 0 |  |
| `$server::GreedMode` | community 1 | 0 |  |

## $ScoreBoard::  (35 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ScoreBoard::PlayerColumn` | stock 4, dynamix 22, installs 11, community 281 | 0 |  |
| `$ScoreBoard::PlayerColumnHeader1` | stock 4, dynamix 22, installs 12, community 280 | 509 | `$ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_TEAM;` |
| `$ScoreBoard::PlayerColumnFunction1` | stock 4, dynamix 22, installs 12, community 280 | 509 | `$ScoreBoard::PlayerColumnFunction1 = "getTeam";` |
| `$ScoreBoard::PlayerColumnHeader2` | stock 4, dynamix 22, installs 12, community 278 | 506 | `$ScoreBoard::PlayerColumnHeader2 = *IDMULT_SCORE_SCORE;` |
| `$ScoreBoard::PlayerColumnFunction2` | stock 4, dynamix 22, installs 12, community 278 | 506 | `$ScoreBoard::PlayerColumnFunction2 = "getPlayerScore";` |
| `$ScoreBoard::TeamColumn` | stock 4, dynamix 19, installs 11, community 279 | 0 |  |
| `$ScoreBoard::TeamColumnHeader1` | stock 4, dynamix 17, installs 12, community 264 | 297 | `$ScoreBoard::TeamColumnHeader1 = *IDMULT_SCORE_SCORE;` |
| `$ScoreBoard::TeamColumnFunction1` | stock 4, dynamix 17, installs 12, community 264 | 297 | `$ScoreBoard::TeamColumnFunction1 = "getTeamScore";` |
| `$ScoreBoard::PlayerColumnHeader3` | stock 4, dynamix 22, installs 10, community 259 | 484 | `$ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_FLAGS;` |
| `$ScoreBoard::PlayerColumnFunction3` | stock 4, dynamix 22, installs 10, community 259 | 484 | `$ScoreBoard::PlayerColumnFunction3 = "getPlayerFlags";` |
| `$ScoreBoard::TeamColumnHeader2` | stock 3, dynamix 13, installs 10, community 242 | 268 | `$ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;` |
| `$ScoreBoard::TeamColumnFunction2` | stock 3, dynamix 13, installs 10, community 242 | 268 | `$ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";` |
| `$ScoreBoard::PlayerColumnHeader4` | stock 3, dynamix 22, community 226 | 403 | `$ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_CARRIER_KILLS;` |
| `$ScoreBoard::PlayerColumnFunction4` | stock 3, dynamix 22, community 226 | 403 | `$ScoreBoard::PlayerColumnFunction4 = "getPlayerCarriersKilled";` |
| `$ScoreBoard::TeamColumnHeader3` | stock 2, dynamix 13, community 214 | 229 | `$ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_FLAGS;` |
| `$ScoreBoard::TeamColumnFunction3` | stock 2, dynamix 13, community 214 | 229 | `$ScoreBoard::TeamColumnFunction3 = "getTeamFlags";` |
| `$ScoreBoard::PlayerColumnHeader5` | stock 3, dynamix 21, community 185 | 316 | `$ScoreBoard::PlayerColumnHeader5 = *IDMULT_SCORE_KILLS;` |
| `$ScoreBoard::PlayerColumnFunction5` | stock 3, dynamix 21, community 185 | 316 | `$ScoreBoard::PlayerColumnFunction5 = "getPlayerGenericKills";` |
| `$ScoreBoard::TeamColumnHeader4` | stock 1, dynamix 7, community 159 | 167 | `$ScoreBoard::TeamColumnHeader4 = *IDMULT_SCORE_DEATHS;` |
| `$ScoreBoard::TeamColumnFunction4` | stock 1, dynamix 7, community 159 | 167 | `$ScoreBoard::TeamColumnFunction4 = "getTeamDeaths";` |
| `$ScoreBoard::PlayerColumnHeader6` | stock 2, dynamix 14, community 122 | 169 | `$ScoreBoard::PlayerColumnHeader6 = *IDMULT_SCORE_DEATHS;` |
| `$ScoreBoard::PlayerColumnFunction6` | stock 2, dynamix 14, community 122 | 169 | `$ScoreBoard::PlayerColumnFunction6 = "getDeaths";` |
| `$ScoreBoard::PlayerColumnHeader7` | stock 1, dynamix 3, community 103 | 109 | `$ScoreBoard::PlayerColumnHeader7 = *IDMULT_FOOTY_NUM_FUMBLES;` |
| `$ScoreBoard::PlayerColumnFunction7` | stock 1, dynamix 3, community 103 | 109 | `$ScoreBoard::PlayerColumnFunction7 = "getFumbles";` |
| `$ScoreBoard::PlayerColumnHeader8` | community 69 | 71 |  |
| `$ScoreBoard::PlayerColumnFunction8` | community 69 | 71 |  |
| `$ScoreBoard::TeamColumnHeader5` | dynamix 2, community 16 | 18 |  |
| `$ScoreBoard::TeamColumnFunction5` | dynamix 2, community 16 | 18 |  |
| `$ScoreBoard::PlayerColumnHeader` | stock 1, dynamix 6, installs 2, community 9 | 0 |  |
| `$ScoreBoard::PlayerColumnFunction` | stock 1, dynamix 6, installs 2, community 9 | 0 |  |
| `$ScoreBoard::TeamColumnHeader6` | community 7 | 7 |  |
| `$ScoreBoard::TeamColumnFunction6` | community 7 | 7 |  |
| `$ScoreBoard::TeamColumnHeader7` | community 1 | 1 |  |
| `$ScoreBoard::TeamColumnFunction7` | community 1 | 1 |  |
| `$Scoreboard::Team` | community 1 | 0 |  |

## $pref::  (160 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$pref::PacketRate` | stock 8, dynamix 37, installs 11, community 48 | 126 | `$pref::PacketRate = 10;` |
| `$pref::Display::gammaValue` | stock 8, dynamix 37, installs 11, community 43 | 96 | `$pref::Display::gammaValue = 1.0;` |
| `$pref::vehicleDetail` | stock 7, dynamix 28, installs 10, community 21 | 66 | `$pref::vehicleDetail = "0.45";` |
| `$pref::softwareTranslucency` | stock 7, dynamix 28, installs 10, community 21 | 66 | `$pref::softwareTranslucency = "False";` |
| `$pref::PromptToRecord` | stock 7, dynamix 28, installs 10, community 19 | 58 | `$pref::PromptToRecord = "False";` |
| `$pref::chatCensor` | stock 7, dynamix 28, installs 10, community 17 | 62 | `$pref::chatCensor = "False";` |
| `$pref::backturnReversed` | stock 7, dynamix 28, installs 10, community 14 | 59 | `$pref::backturnReversed = "False";` |
| `$pref::RecordTimeOut` | stock 7, dynamix 28, installs 10, community 12 | 57 | `$pref::RecordTimeOut = "0";` |
| `$pref::preLoad` | stock 7, dynamix 21, installs 9, community 17 | 54 | `$pref::preLoad = "True";` |
| `$pref::PlayRecCinematic` | stock 7, dynamix 28, installs 9, community 10 | 54 | `$pref::PlayRecCinematic = "True";` |
| `$pref::waitForVSync` | stock 7, dynamix 21, installs 10, community 13 | 51 | `$pref::waitForVSync = "False";` |
| `$pref::canvasCursorTrapped` | stock 1, dynamix 9, installs 2, community 35 | 42 | `$pref::canvasCursorTrapped=false;` |
| `$pref::terrainDetail` | dynamix 21, community 22 | 36 |  |
| `$pref::sceneryDetail` | stock 8, dynamix 10, installs 10, community 13 | 37 | `$pref::sceneryDetail = "0.45";` |
| `$pref::fxDetail` | stock 8, dynamix 10, installs 10, community 13 | 49 | `$pref::fxDetail = "0.45";` |
| `$pref::autoDetail` | stock 7, dynamix 7, installs 10, community 13 | 37 | `$pref::autoDetail = "0.1";` |
| `$pref::CDAudioOn` | stock 7, dynamix 7, installs 10, community 13 | 37 | `$pref::CDAudioOn = "True";` |
| `$pref::CDAudioVolume` | stock 7, dynamix 7, installs 10, community 13 | 37 | `$pref::CDAudioVolume = "0.5";` |
| `$pref::neverDrawShadows` | stock 7, installs 10, community 20 | 30 | `$pref::neverDrawShadows = "False";` |
| `$pref::GWC::SIM_FS_MODE` | community 31 | 25 |  |
| `$pref::GWC::SIM_FS_DEVICE` | installs 1, community 30 | 27 |  |
| `$pref::playShellMusic` | stock 7, installs 10, community 13 | 30 | `$pref::playShellMusic = "True";` |
| `$pref::buildingDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::buildingPerspective` | dynamix 21, community 8 | 29 |  |
| `$pref::buildingShadowDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::debrisDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::explosionDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::lightExplosion` | dynamix 21, community 8 | 29 |  |
| `$pref::lightFire` | dynamix 21, community 8 | 29 |  |
| `$pref::lightWeapon` | dynamix 21, community 8 | 29 |  |
| `$pref::projectileTrailDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::skyDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::stars` | dynamix 21, community 8 | 29 |  |
| `$pref::terrainPerspective` | dynamix 21, community 8 | 29 |  |
| `$pref::terrainTextureDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::terrainVisibility` | dynamix 21, community 8 | 29 |  |
| `$pref::vehicleCockpitDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::vehicleShadowDetail` | dynamix 21, community 8 | 29 |  |
| `$pref::requestTimeoutTime` | stock 1, dynamix 5, installs 3, community 18 | 27 | `$pref::requestTimeoutTime = 3000;` |
| `$pref::GWC::SIM_FS_HEIGHT` | installs 1, community 24 | 17 |  |
| `$pref::maxConcurrentPings` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::maxConcurrentPings = 20;` |
| `$pref::pingTimeoutTime` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::pingTimeoutTime = 1500;` |
| `$pref::pingRetryCount` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::pingRetryCount = 2;` |
| `$pref::maxConcurrentRequests` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::maxConcurrentRequests = 10;` |
| `$pref::requestRetryCount` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::requestRetryCount = 2;` |
| `$pref::GWC::SIM_FS_WIDTH` | installs 1, community 23 | 17 |  |
| `$pref::packetSize` | installs 1, community 23 | 51 |  |
| `$pref::renderLensFlare` | dynamix 21 | 21 |  |
| `$pref::enforceModloader` | community 21 | 3 |  |
| `$pref::customTerrainVisbility` | community 20 | 10 |  |
| `$pref::shellScriptGL` | community 19 | 6 |  |
| `$pref::showDroneVehicles` | community 17 | 6 |  |
| `$pref::useHardware3Dsound` | stock 1, dynamix 6, installs 2, community 6 | 0 |  |
| `$pref::spawnFadein` | community 14 | 22 |  |
| `$pref::hudScale::retical` | community 14 | 1 |  |
| `$pref::novaNotifyText` | community 14 | 1 |  |
| `$pref::hiresShadows` | community 14 | 1 |  |
| `$pref::cursorSensitivity` | community 14 | 1 |  |
| `$pref::mapviewSmoothTerrain` | community 14 | 1 |  |
| `$pref::useCDAudio` | dynamix 14 | 14 |  |
| ... 100 more | | | |

## $MissionCycling::  (52 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MissionCycling::Stage0` | stock 24, dynamix 34, community 193 | 332 | `$MissionCycling::Stage0 =                          "CTF_Winter_Wasteland";` |
| `$MissionCycling::Stage1` | stock 20, dynamix 32, community 82 | 165 | `$MissionCycling::Stage1 =                          "CTF_Circular_Logic";` |
| `$MissionCycling::Stage2` | stock 16, dynamix 24, community 73 | 115 | `$MissionCycling::Stage2 =                          "CTF_Balance_of_Power";` |
| `$MissionCycling::Stage3` | stock 16, dynamix 20, community 70 | 106 | `$MissionCycling::Stage3 =                          "CTF_City_on_the_Edge";` |
| `$MissionCycling::Stage4` | stock 10, dynamix 17, community 63 | 90 | `$MissionCycling::Stage4 =                          "DM_Cold_Titan_Night";` |
| `$MissionCycling::Stage5` | stock 10, dynamix 14, community 56 | 80 | `$MissionCycling::Stage5 =                          "DM_Fear_in_Isolation";` |
| `$MissionCycling::Stage6` | stock 10, dynamix 13, community 48 | 71 | `$MissionCycling::Stage6 =                          "DM_Heavens_Peak";` |
| `$MissionCycling::Stage7` | stock 10, dynamix 12, community 40 | 62 | `$MissionCycling::Stage7 =                          "DM_Impact";` |
| `$MissionCycling::Stage8` | stock 10, dynamix 5, community 39 | 54 | `$MissionCycling::Stage8 =                          "DM_Lunacy";` |
| `$MissionCycling::Stage9` | stock 10, dynamix 5, community 35 | 50 | `$MissionCycling::Stage9 =                          "DM_Mercury_Rising";` |
| `$MissionCycling::Stage10` | stock 10, dynamix 5, community 33 | 48 | `$MissionCycling::Stage10 =                         "DM_Moonstrike";` |
| `$MissionCycling::Stage11` | stock 10, dynamix 5, community 31 | 46 | `$MissionCycling::Stage11 =                         "DM_Requiem_for_Gen_Lanz";` |
| `$MissionCycling::Stage12` | stock 10, dynamix 5, community 26 | 41 | `$MissionCycling::Stage12 =                         "DM_Sacrifice_to_Bast";` |
| `$MissionCycling::Stage13` | stock 10, dynamix 5, community 25 | 40 | `$MissionCycling::Stage13 =                         "DM_State_of_Confusion";` |
| `$MissionCycling::Stage14` | stock 10, dynamix 5, community 24 | 39 | `$MissionCycling::Stage14 =                         "DM_The_Guardian";` |
| `$MissionCycling::Stage15` | stock 10, dynamix 5, community 23 | 38 | `$MissionCycling::Stage15 =                         "DM_Twin_Siege";` |
| `$MissionCycling::Stage16` | community 19 | 19 |  |
| `$MissionCycling::Stage17` | community 19 | 19 |  |
| `$MissionCycling::Stage18` | community 18 | 18 |  |
| `$MissionCycling::Stage19` | community 18 | 18 |  |
| `$MissionCycling::Stage20` | community 7 | 7 |  |
| `$MissionCycling::Stage21` | community 6 | 6 |  |
| `$MissionCycling::Stage22` | community 6 | 6 |  |
| `$MissionCycling::Stage23` | community 6 | 6 |  |
| `$MissionCycling::Stage24` | community 6 | 6 |  |
| `$MissionCycling::Stage` | community 5 | 0 |  |
| `$MissionCycling::Stage25` | community 5 | 5 |  |
| `$MissionCycling::Stage26` | community 5 | 5 |  |
| `$MissionCycling::Stage27` | community 5 | 5 |  |
| `$MissionCycling::Stage28` | community 5 | 5 |  |
| `$MissionCycling::Stage29` | community 5 | 5 |  |
| `$MissionCycling::Stage30` | community 5 | 5 |  |
| `$MissionCycling::Stage31` | community 5 | 5 |  |
| `$MissionCycling::Stage32` | community 5 | 5 |  |
| `$MissionCycling::Stage33` | community 5 | 3 |  |
| `$MissionCycling::Stage34` | community 3 | 3 |  |
| `$MissionCycling::Stage35` | community 3 | 3 |  |
| `$MissionCycling::Stage36` | community 3 | 3 |  |
| `$MissionCycling::Stage37` | community 3 | 3 |  |
| `$MissionCycling::Stage38` | community 3 | 3 |  |
| `$MissionCycling::Stage39` | community 3 | 3 |  |
| `$MissionCycling::Stage40` | community 3 | 3 |  |
| `$MissionCycling::Stage41` | community 3 | 3 |  |
| `$MissionCycling::Stage42` | community 3 | 3 |  |
| `$MissionCycling::Stage43` | community 2 | 2 |  |
| `$MissionCycling::Stage44` | community 2 | 2 |  |
| `$MissionCycling::Stage45` | community 2 | 2 |  |
| `$MissionCycling::Stage46` | community 2 | 2 |  |
| `$MissionCycling::Stage47` | community 2 | 2 |  |
| `$MissionCycling::Stage48` | community 2 | 2 |  |
| `$MissionCycling::Stage49` | community 1 | 1 |  |
| `$MissionCycling::Stage50` | community 1 | 0 |  |

## $TED::  (81 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$TED::currFile` | stock 2, dynamix 9, installs 12, community 11 | 20 | `$TED::currFile                   = "";` |
| `$TED::success` | stock 3, dynamix 11, installs 6, community 7 | 20 | `$TED::success                    = false;` |
| `$TED::currPath` | stock 3, dynamix 10, installs 6, community 8 | 20 | `$TED::currPath                   = "";` |
| `$TED::mainWindow` | stock 2, dynamix 10, installs 5, community 8 | 46 | `$TED::mainWindow = "simCanvas";` |
| `$TED::heightVal` | stock 2, dynamix 10, installs 4, community 7 | 23 | `$TED::heightVal                  = 50;` |
| `$TED::diskName` | stock 2, dynamix 9, installs 5, community 6 | 20 | `$TED::diskName                   = "";` |
| `$TED::terrainExt` | stock 2, dynamix 9, installs 4, community 6 | 21 | `$TED::terrainExt                 = "ted.vol";` |
| `$TED::flagCorner` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagCorner                 = false;` |
| `$TED::flagEdit` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagEdit                   = false;` |
| `$TED::flagEmpty1` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagEmpty1                 = false;` |
| `$TED::flagEmpty2` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagEmpty2                 = false;` |
| `$TED::flagEmpty3` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagEmpty3                 = false;` |
| `$TED::flagFlipX` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagFlipX                  = false;` |
| `$TED::flagFlipY` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagFlipY                  = false;` |
| `$TED::flagRotate` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::flagRotate                 = false;` |
| `$TED::pasteMaterial` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::pasteMaterial              = true;` |
| `$TED::pasteHeight` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::pasteHeight                = true;` |
| `$TED::adjustVal` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::adjustVal                  = 5;` |
| `$TED::scaleVal` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::scaleVal                   = 1;` |
| `$TED::pinDetailVal` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::pinDetailVal               = 0;` |
| `$TED::pinMaxVal` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::pinMaxVal                  = 6;` |
| `$TED::matIndexVal` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::matIndexVal                = 0;` |
| `$TED::smoothVal` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::smoothVal                  = 0.5;` |
| `$TED::selectionDisplayFrame` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::selectionDisplayFrame      = true;` |
| `$TED::selectionDisplayOutline` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::selectionDisplayOutline    = false;` |
| `$TED::selectionDisplayFill` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::selectionDisplayFill       = true;` |
| `$TED::selectionColorFrame` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::selectionColorFrame        = 3;` |
| `$TED::selectionColorFill` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::selectionColorFill         = 4;` |
| `$TED::hilightDisplayFrame` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::hilightDisplayFrame        = true;` |
| `$TED::hilightDisplayOutline` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::hilightDisplayOutline      = false;` |
| `$TED::hilightDisplayFill` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::hilightDisplayFill         = true;` |
| `$TED::hilightColorFrame` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::hilightColorFrame          = 2;` |
| `$TED::hilightColorFill` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::hilightColorFill           = 8;` |
| `$TED::shadowDisplayFrame` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::shadowDisplayFrame         = true;` |
| `$TED::shadowDisplayOutline` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::shadowDisplayOutline       = false;` |
| `$TED::shadowDisplayFill` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::shadowDisplayFill          = true;` |
| `$TED::shadowColorFrame` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::shadowColorFrame           = 6;` |
| `$TED::shadowColorFill` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::shadowColorFill            = 12;` |
| `$TED::blockDisplayOutline` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::blockDisplayOutline        = false;` |
| `$TED::brushSnap` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::brushSnap                  = true;` |
| `$TED::brushFeather` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::brushFeather               = true;` |
| `$TED::terrainNameChange` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::terrainNameChange          = false;` |
| `$TED::editValue` | stock 2, dynamix 9, installs 4, community 5 | 20 | `$TED::editValue                  = "";` |
| `$TED::castInteriorShadows` | stock 2, dynamix 7, installs 4, community 5 | 18 | `$TED::castInteriorShadows        = true;` |
| `$Ted::selectionName` | installs 3, community 3 | 0 |  |
| `$Ted::blockName` | installs 3, community 2 | 0 |  |
| `$Ted::GroundScale` | installs 2, community 2 | 0 |  |
| `$Ted::diskFile` | installs 2, community 2 | 0 |  |
| `$Ted::bW` | installs 2, community 2 | 0 |  |
| `$Ted::bH` | installs 2, community 2 | 0 |  |
| `$Ted::iDetail` | installs 3, community 1 | 0 |  |
| `$Ted::flags` | installs 2, community 2 | 0 |  |
| `$Ted::heightInc` | dynamix 1, community 2 | 3 |  |
| `$Ted::selectShow` | dynamix 1, community 2 | 3 |  |
| `$Ted::selectFrame` | dynamix 1, community 2 | 3 |  |
| `$Ted::selectFill` | dynamix 1, community 2 | 3 |  |
| `$Ted::hilightShow` | dynamix 1, community 2 | 3 |  |
| `$Ted::hilightFrame` | dynamix 1, community 2 | 3 |  |
| `$Ted::hilightFill` | dynamix 1, community 2 | 3 |  |
| `$Ted::shadowShow` | dynamix 1, community 2 | 3 |  |
| ... 21 more | | | |

## $client::  (193 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$client::Name` | installs 1, community 26 | 15 |  |
| `$client::ConnectTo` | installs 1, community 20 | 6 |  |
| `$client::fov` | community 14 | 1 |  |
| `$client::Vehicle` | installs 1, community 11 | 6 |  |
| `$client::ping` | community 11 | 5 |  |
| `$client::SquadName` | installs 1, community 10 | 14 |  |
| `$client::pingStart` | community 10 | 10 |  |
| `$Client::TrainingMissionStatus` | stock 2, dynamix 7 | 18 | `$Client::TrainingMissionStatus = "ONE_OR_MORE_FAILED";` |
| `$Client::Camera` | stock 1, dynamix 3, installs 1, community 3 | 7 | `$Client::Camera           = "player";` |
| `$Client::InMapView` | stock 1, dynamix 3, installs 1, community 3 | 7 | `$Client::InMapView = false;` |
| `$client::Password` | dynamix 1, community 7 | 4 |  |
| `$client::DropPointName` | stock 1, dynamix 3, installs 1, community 2 | 3 |  |
| `$Client::WeaponGroup1Mode` | stock 1, dynamix 3, installs 1, community 2 | 3 |  |
| `$Client::InCommandMenu` | stock 1, dynamix 3, installs 1, community 2 | 3 |  |
| `$client::tempPlayerName` | community 7 | 10 |  |
| `$client::tempPlayerSquadName` | community 7 | 10 |  |
| `$Client::WeaponGroup0Mode` | installs 1, community 5 | 6 |  |
| `$client::InputConfig` | installs 1, community 4 | 5 |  |
| `$client::Team` | installs 1, community 4 | 5 |  |
| `$Client::Weapon0InGroup0` | stock 1, dynamix 3, installs 1 | 5 | `$Client::Weapon0InGroup0  = true;` |
| `$Client::Weapon1InGroup0` | stock 1, dynamix 3, installs 1 | 5 | `$Client::Weapon1InGroup0  = true;` |
| `$Client::Weapon0InGroup1` | stock 1, dynamix 3, installs 1 | 4 | `$Client::Weapon0InGroup1  = true;` |
| `$Client::Weapon1InGroup1` | stock 1, dynamix 3, installs 1 | 4 | `$Client::Weapon1InGroup1  = true;` |
| `$client::ConnectionType` | installs 1, community 3 | 4 |  |
| `$client::GFLPhoneList0` | installs 1, community 3 | 4 |  |
| `$client::GFLPhoneList1` | installs 1, community 3 | 4 |  |
| `$client::GFLPlayerScoreShell0` | installs 1, community 3 | 4 |  |
| `$client::GFLPlayerScoreShell1` | installs 1, community 3 | 4 |  |
| `$client::GFLPlayerScoreShell2` | installs 1, community 3 | 4 |  |
| `$client::GFLPlayerScoreShell3` | installs 1, community 3 | 4 |  |
| `$client::GFLPlayerScoreShell4` | installs 1, community 3 | 4 |  |
| `$client::GFLPlayerScoreShell5` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo0` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo1` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo2` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo3` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo4` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo5` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo6` | installs 1, community 3 | 4 |  |
| `$client::GFLServerInfo7` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList0` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList1` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList2` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList3` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList4` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList5` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList6` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList7` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList8` | installs 1, community 3 | 4 |  |
| `$client::GFLServerList9` | installs 1, community 3 | 4 |  |
| `$client::GFLTeamScoreShell0` | installs 1, community 3 | 4 |  |
| `$client::GFLTeamScoreShell1` | installs 1, community 3 | 4 |  |
| `$client::GFLTeamScoreShell2` | installs 1, community 3 | 4 |  |
| `$client::GFLTeamScoreShell3` | installs 1, community 3 | 4 |  |
| `$Client::Weapon2InGroup0` | stock 1, dynamix 3 | 3 | `$Client::Weapon2InGroup0  = true;` |
| `$Client::Weapon3InGroup0` | stock 1, dynamix 3 | 3 | `$Client::Weapon3InGroup0  = true;` |
| `$client::IRCServerList0` | installs 1, community 3 | 4 |  |
| `$client::IRCServerList1` | installs 1, community 3 | 4 |  |
| `$client::IRCServerListPos0` | installs 1, community 3 | 4 |  |
| `$client::IRCServerListPos1` | installs 1, community 3 | 4 |  |
| ... 133 more | | | |

## $ME::  (68 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$me::enableMissionEditor` | stock 2, dynamix 2, installs 1, community 29 | 29 | `$me::enableMissionEditor = true;` |
| `$ME::Loaded` | stock 5, dynamix 5, installs 10, community 10 | 15 | `$ME::Loaded=false;` |
| `$ME::camera` | stock 3, dynamix 3, installs 6, community 6 | 11 | `$ME::camera = "editCamera";` |
| `$ME::terrainSeed` | stock 2, dynamix 2, installs 4, community 7 | 14 | `$ME::terrainSeed = randomInt(0,65535);` |
| `$ME::UsePlaneMovement` | stock 1, dynamix 2, installs 2, community 4 | 23 | `$ME::UsePlaneMovement = false;` |
| `$ME::varsInitialized` | stock 1, dynamix 2, installs 2, community 3 | 7 | `$ME::varsInitialized = true;` |
| `$ME::NumGroups` | stock 1, dynamix 2, installs 2, community 2 | 14 | `$ME::NumGroups = 0;` |
| `$ME::Group` | stock 1, dynamix 2, installs 2, community 2 | 0 |  |
| `$ME::GroupEC` | stock 1, dynamix 2, installs 2, community 2 | 0 |  |
| `$ME::Func` | stock 1, dynamix 2, installs 2, community 2 | 0 |  |
| `$ME::curGroup` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::curGroup = %group;` |
| `$ME::InspectObject` | stock 1, dynamix 2, installs 2, community 2 | 28 | `$ME::InspectObject = "";` |
| `$ME::InspectWorld` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::InspectWorld = %world;` |
| `$ME::SnapToGrid` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::SnapToGrid = false;` |
| `$ME::XGridSnap` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::XGridSnap = 1;` |
| `$ME::YGridSnap` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::YGridSnap = 1;` |
| `$ME::ZGridSnap` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ZGridSnap = 0.001;` |
| `$ME::SnapRotations` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::SnapRotations = false;` |
| `$ME::InMEMode` | stock 1, dynamix 2, installs 2, community 2 | 14 | `$ME::InMEMode = true;` |
| `$ME::genRandSeed` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::genRandSeed = true;` |
| `$ME::ShowEditObjects` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ShowEditObjects = true;` |
| `$ME::ShowGrabHandles` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ShowGrabHandles = true;` |
| `$ME::ConstrainX` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ConstrainX = false;` |
| `$ME::ConstrainY` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ConstrainY = false;` |
| `$ME::ConstrainZ` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ConstrainZ = false;` |
| `$ME::RotateXAxis` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::RotateXAxis = false;` |
| `$ME::RotateYAxis` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::RotateYAxis = false;` |
| `$ME::RotateZAxis` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::RotateZAxis = true;` |
| `$ME::RotationSnap` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::RotationSnap = 90.0;` |
| `$ME::DropAtCamera` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::DropAtCamera = false;` |
| `$ME::DropWithRotAtCamera` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::DropWithRotAtCamera = false;` |
| `$ME::DropBelowCamera` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::DropBelowCamera = false;` |
| `$ME::DropToScreenCenter` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::DropToScreenCenter = true;` |
| `$ME::DropToSelectedObject` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::DropToSelectedObject = false;` |
| `$ME::ObjectsSnapToTerrain` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::ObjectsSnapToTerrain = false;` |
| `$ME::LightQuick` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::LightQuick = false;` |
| `$ME::newVolFile` | stock 1, dynamix 2, installs 2, community 2 | 7 | `$ME::newVolFile = "";` |
| `$ME::CameraMoveSpeed` | stock 1, installs 2, community 3 | 6 | `$ME::CameraMoveSpeed   = %speed;` |
| `$ME::CameraRotateSpeed` | stock 1, installs 2, community 3 | 6 | `$ME::CameraRotateSpeed = %rot;` |
| `$ME::CameraTurboSpeed` | stock 1, installs 2, community 3 | 6 | `$ME::CameraTurboSpeed  = %turbo;` |
| `$ME::SimDefaultObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimDefaultObject         = 1 << 0;` |
| `$ME::SimTerrain` | stock 1, installs 2, community 1 | 4 | `$ME::SimTerrain               = 1 << 1;` |
| `$ME::SimInteriorObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimInteriorObject        = 1 << 2;` |
| `$ME::SimCameraObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimCameraObject          = 1 << 3;` |
| `$ME::SimMissionObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimMissionObject         = 1 << 4;` |
| `$ME::SimShapeObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimShapeObject           = 1 << 5;` |
| `$ME::SimContainerObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimContainerObject       = 1 << 6;` |
| `$ME::SimPlayerObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::SimPlayerObjectType      = 1 << 7;` |
| `$ME::SimProjectileObject` | stock 1, installs 2, community 1 | 4 | `$ME::SimProjectileObject      = 1 << 8;` |
| `$ME::SimVehicleObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::SimVehicleObjectType     = 1 << 9;` |
| `$ME::FearItemObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearItemObjectType       = 1 << 31;` |
| `$ME::FearPlayerObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearPlayerObjectType     = 1 << 30;` |
| `$ME::FearTeleportObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearTeleportObjectType   = 1 << 29;` |
| `$ME::FearCorpseObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearCorpseObjectType     = 1 << 28;` |
| `$ME::StationObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::StationObjectType        = 1 << 27;` |
| `$ME::FearMineObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearMineObjectType       = 1 << 26;` |
| `$ME::FearMoveableObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearMoveableObjectType   = 1 << 25;` |
| `$ME::FearVehicleObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::FearVehicleObjectType    = 1 << 24;` |
| `$ME::StaticObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::StaticObjectType         = 1 << 23;` |
| `$ME::MoveableBaseObjectType` | stock 1, installs 2, community 1 | 4 | `$ME::MoveableBaseObjectType   = 1 << 22;` |
| ... 8 more | | | |

## $deathMessage::  (95 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$deathMessage::genericCount` | stock 1, dynamix 3, community 5 | 9 | `$deathMessage::genericCount   = 1;` |
| `$deathMessage::generic0` | stock 1, dynamix 3, community 5 | 9 | `$deathMessage::generic0    = "%s died.";` |
| `$deathMessage::activeCount` | stock 1, dynamix 3, community 5 | 9 | `$deathMessage::activeCount    = 18;` |
| `$deathMessage::active0` | stock 1, dynamix 3, community 5 | 9 | `$deathMessage::active0     = "%s ventilated %s.";` |
| `$deathMessage::passiveCount` | stock 1, dynamix 3, community 5 | 9 | `$deathMessage::passiveCount   = 22;` |
| `$deathMessage::passive0` | stock 1, dynamix 3, community 5 | 9 | `$deathMessage::passive0    = "%s is chewed up and spit out by %s";` |
| `$deathMessage::active1` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active1     = "%s donated %s's body to science.";` |
| `$deathMessage::active2` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active2     = "%s introduces %s to the agony of defeat.";` |
| `$deathMessage::active3` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active3     = "%s punched %s's ticket.";` |
| `$deathMessage::active4` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active4     = "%s demonstrates death without dignity to %s.";` |
| `$deathMessage::active5` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active5     = "%s invites %s to explore the past tense of being..` |
| `$deathMessage::active6` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active6     = "%s offs %s.";` |
| `$deathMessage::active7` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active7     = "%s gives %s an out of body experience. ";` |
| `$deathMessage::active8` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active8     = "%s burns %s to smelly jelly.";` |
| `$deathMessage::active9` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active9     = "%s makes a righteous mess of %s.";` |
| `$deathMessage::active10` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active10    = "%s composts %s.";` |
| `$deathMessage::active11` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::active11    = "%s invites %s to join the scenery.";` |
| `$deathMessage::passive1` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::passive1    = "%s got curb stomped by %s";` |
| `$deathMessage::passive2` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::passive2    = "%s gets the Vulcan Nerve Pinch from %s";` |
| `$deathMessage::passive3` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::passive3    = "%s felt the burn from %s.";` |
| `$deathMessage::passive4` | stock 1, dynamix 3, community 4 | 8 | `$deathMessage::passive4    = "%s took it hard and hot from %s";` |
| `$deathMessage::active12` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::active12    = "%s gets medieval on %s.";` |
| `$deathMessage::active13` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::active13    = "%s wipes the floor with %s.";` |
| `$deathMessage::active14` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::active14    = "%s parties down on %s.";` |
| `$deathMessage::active15` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::active15    = "%s opens a can of whoopaz on %s.";` |
| `$deathMessage::active16` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::active16    = "%s massacred %s.";` |
| `$deathMessage::active17` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::active17    = "%s inflicts a coup de grace on %s.";` |
| `$deathMessage::passive5` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive5    = "%s is now a crispy lawn ornament in %s's yard.";` |
| `$deathMessage::passive6` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive6    = "%s brought a knife to the gun fight with %s.";` |
| `$deathMessage::passive7` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive7    = "%s is snuffed by %s.";` |
| `$deathMessage::passive8` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive8    = "%s gets a flying wedgie from %s.";` |
| `$deathMessage::passive9` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive9    = "%s gets a nice wet vivisection from %s.";` |
| `$deathMessage::passive10` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive10   = "%s's ticket was punched by %s.";` |
| `$deathMessage::passive11` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive11   = "%s's personal space was violated by %s.";` |
| `$deathMessage::passive12` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive12   = "%s is curb stomped by %s.";` |
| `$deathMessage::passive13` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive13   = "%s makes an unsuccessful pass at %s.";` |
| `$deathMessage::passive14` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive14   = "%s gets a little chin music from %s.";` |
| `$deathMessage::passive15` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive15   = "%s receives a Chicago Overcoat from %s.";` |
| `$deathMessage::passive16` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive16   = "%s is cut down in the prime of life by %s.";` |
| `$deathMessage::passive17` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive17   = "%s gets drilled by %s.";` |
| `$deathMessage::passive18` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive18   = "%s got eighty-sixed by %s.";` |
| `$deathMessage::passive19` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive19   = "%s plays tackling dummy for %s.";` |
| `$deathMessage::passive20` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive20   = "%s got slaughtered by %s.";` |
| `$deathMessage::passive21` | stock 1, dynamix 3, community 3 | 7 | `$deathMessage::passive21   = "%s is annihilated by a lucky shot from %s.";` |
| `$deathMessage::generic1` | community 3 | 3 |  |
| `$deathMessage::generic2` | community 2 | 2 |  |
| `$deathMessage::generic3` | community 2 | 2 |  |
| `$deathMessage::generic4` | community 2 | 2 |  |
| `$deathMessage::generic5` | community 2 | 2 |  |
| `$deathMessage::generic6` | community 1 | 1 |  |
| `$deathMessage::generic7` | community 1 | 1 |  |
| `$deathMessage::generic8` | community 1 | 1 |  |
| `$deathMessage::generic9` | community 1 | 1 |  |
| `$deathMessage::generic10` | community 1 | 1 |  |
| `$deathMessage::generic11` | community 1 | 1 |  |
| `$deathMessage::generic12` | community 1 | 1 |  |
| `$deathMessage::generic13` | community 1 | 1 |  |
| `$deathMessage::active18` | community 1 | 1 |  |
| `$deathMessage::active19` | community 1 | 1 |  |
| `$deathMessage::active20` | community 1 | 1 |  |
| ... 35 more | | | |

## $addrbook::  (72 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$addrbook::address0` | installs 2, community 7 | 9 |  |
| `$addrbook::favorite0` | installs 2, community 7 | 9 |  |
| `$addrbook::name0` | installs 2, community 7 | 9 |  |
| `$addrbook::address1` | installs 2, community 6 | 8 |  |
| `$addrbook::address2` | installs 2, community 6 | 8 |  |
| `$addrbook::address3` | installs 2, community 6 | 8 |  |
| `$addrbook::address4` | installs 2, community 6 | 8 |  |
| `$addrbook::address5` | installs 2, community 6 | 8 |  |
| `$addrbook::favorite1` | installs 2, community 6 | 8 |  |
| `$addrbook::favorite2` | installs 2, community 6 | 8 |  |
| `$addrbook::favorite3` | installs 2, community 6 | 8 |  |
| `$addrbook::favorite4` | installs 2, community 6 | 8 |  |
| `$addrbook::favorite5` | installs 2, community 6 | 8 |  |
| `$addrbook::name1` | installs 2, community 6 | 8 |  |
| `$addrbook::name2` | installs 2, community 6 | 8 |  |
| `$addrbook::name3` | installs 2, community 6 | 8 |  |
| `$addrbook::name4` | installs 2, community 6 | 8 |  |
| `$addrbook::name5` | installs 2, community 6 | 8 |  |
| `$addrbook::address6` | installs 2, community 5 | 7 |  |
| `$addrbook::favorite6` | installs 2, community 5 | 7 |  |
| `$addrbook::name6` | installs 2, community 5 | 7 |  |
| `$addrbook::address10` | installs 1, community 5 | 6 |  |
| `$addrbook::address7` | installs 1, community 5 | 6 |  |
| `$addrbook::address8` | installs 1, community 5 | 6 |  |
| `$addrbook::address9` | installs 1, community 5 | 6 |  |
| `$addrbook::favorite10` | installs 1, community 5 | 6 |  |
| `$addrbook::favorite7` | installs 1, community 5 | 6 |  |
| `$addrbook::favorite8` | installs 1, community 5 | 6 |  |
| `$addrbook::favorite9` | installs 1, community 5 | 6 |  |
| `$addrbook::name10` | installs 1, community 5 | 6 |  |
| `$addrbook::name7` | installs 1, community 5 | 6 |  |
| `$addrbook::name8` | installs 1, community 5 | 6 |  |
| `$addrbook::name9` | installs 1, community 5 | 6 |  |
| `$addrbook::address11` | installs 1, community 4 | 5 |  |
| `$addrbook::favorite11` | installs 1, community 4 | 5 |  |
| `$addrbook::name11` | installs 1, community 4 | 5 |  |
| `$addrbook::address12` | installs 1, community 3 | 4 |  |
| `$addrbook::address13` | installs 1, community 3 | 4 |  |
| `$addrbook::address14` | installs 1, community 3 | 4 |  |
| `$addrbook::address15` | installs 1, community 3 | 4 |  |
| `$addrbook::address16` | installs 1, community 3 | 4 |  |
| `$addrbook::address17` | installs 1, community 3 | 4 |  |
| `$addrbook::address18` | installs 1, community 3 | 4 |  |
| `$addrbook::address19` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite12` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite13` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite14` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite15` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite16` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite17` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite18` | installs 1, community 3 | 4 |  |
| `$addrbook::favorite19` | installs 1, community 3 | 4 |  |
| `$addrbook::name12` | installs 1, community 3 | 4 |  |
| `$addrbook::name13` | installs 1, community 3 | 4 |  |
| `$addrbook::name14` | installs 1, community 3 | 4 |  |
| `$addrbook::name15` | installs 1, community 3 | 4 |  |
| `$addrbook::name16` | installs 1, community 3 | 4 |  |
| `$addrbook::name17` | installs 1, community 3 | 4 |  |
| `$addrbook::name18` | installs 1, community 3 | 4 |  |
| `$addrbook::name19` | installs 1, community 3 | 4 |  |
| ... 12 more | | | |

## $Sim::  (111 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Sim::mission` | community 18 | 15 |  |
| `$Sim::salvage` | community 18 | 15 |  |
| `$Sim::actors` | community 18 | 19 |  |
| `$Sim::counts` | community 18 | 19 |  |
| `$Sim::patrols` | community 18 | 19 |  |
| `$Sim::Veh` | community 18 | 4 |  |
| `$Sim::count1goal` | community 13 | 10 |  |
| `$Sim::count1` | community 11 | 15 |  |
| `$Sim::time` | community 10 | 9 |  |
| `$Sim::q4` | community 10 | 9 |  |
| `$Sim::q1` | community 9 | 9 |  |
| `$Sim::q2` | community 9 | 9 |  |
| `$Sim::q3` | community 9 | 9 |  |
| `$Sim::count2goal` | community 8 | 5 |  |
| `$Sim::fr` | community 8 | 8 |  |
| `$Sim::HERC` | community 7 | 6 |  |
| `$Sim::count2` | community 7 | 11 |  |
| `$Sim::sandal3` | community 7 | 6 |  |
| `$Sim::count3` | community 6 | 10 |  |
| `$Sim::count3goal` | community 6 | 3 |  |
| `$Sim::boundLast` | community 6 | 12 |  |
| `$Sim::paths` | community 6 | 6 |  |
| `$Sim::count4` | community 5 | 9 |  |
| `$Sim::count4goal` | community 5 | 2 |  |
| `$Sim::boundWarn` | community 5 | 5 |  |
| `$Sim::path1` | community 5 | 5 |  |
| `$Sim::path2` | community 5 | 5 |  |
| `$Sim::path3` | community 5 | 5 |  |
| `$Sim::cli` | community 4 | 3 |  |
| `$Sim::end` | community 4 | 4 |  |
| `$Sim::cliAlive` | community 3 | 3 |  |
| `$Sim::path4` | community 3 | 3 |  |
| `$Sim::attackers` | community 3 | 12 |  |
| `$Sim::maria` | community 3 | 3 |  |
| `$Sim::home` | community 3 | 3 |  |
| `$Sim::nEcho` | community 2 | 2 |  |
| `$Sim::Scanned` | community 2 | 4 |  |
| `$Sim::Pir1` | community 2 | 4 |  |
| `$Sim::Pir2` | community 2 | 4 |  |
| `$Sim::Pir3` | community 2 | 4 |  |
| `$Sim::path5` | community 2 | 2 |  |
| `$Sim::path6` | community 2 | 2 |  |
| `$Sim::path7` | community 2 | 2 |  |
| `$Sim::path8` | community 2 | 2 |  |
| `$Sim::path9` | community 2 | 2 |  |
| `$Sim::path0` | community 2 | 2 |  |
| `$Sim::Enemy` | community 2 | 2 |  |
| `$Sim::ConvoyCount` | community 2 | 2 |  |
| `$Sim::path` | community 2 | 2 |  |
| `$Sim::contacts` | community 2 | 12 |  |
| `$Sim::bveh` | community 2 | 0 |  |
| `$Sim::boundaryWarn` | community 1 | 1 |  |
| `$Sim::PunishNum` | community 1 | 7 |  |
| `$Sim::Pir0` | community 1 | 1 |  |
| `$Sim::Jam` | community 1 | 2 |  |
| `$Sim::Jammer` | community 1 | 1 |  |
| `$Sim::Heal` | community 1 | 2 |  |
| `$Sim::Good` | community 1 | 2 |  |
| `$Sim::trigger` | community 1 | 1 |  |
| `$Sim::nKilo` | community 1 | 1 |  |
| ... 51 more | | | |

## $Net::  (47 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Net::bulletProjectileData` | community 10 | 0 |  |
| `$Net::missileProjectileData` | community 10 | 0 |  |
| `$Net::energyProjectileData` | community 10 | 0 |  |
| `$Net::beamProjectileData` | community 10 | 0 |  |
| `$Net::mineProjectileData` | community 10 | 0 |  |
| `$Net::bombProjectileData` | community 10 | 0 |  |
| `$Net::serverCacheDirectory` | community 10 | 10 |  |
| `$Net::weapon` | community 9 | 0 |  |
| `$Net::turret` | community 9 | 0 |  |
| `$Net::sensor` | community 9 | 0 |  |
| `$Net::reactor` | community 9 | 0 |  |
| `$Net::shield` | community 9 | 0 |  |
| `$Net::engine` | community 9 | 0 |  |
| `$Net::armor` | community 9 | 0 |  |
| `$Net::computer` | community 9 | 0 |  |
| `$Net::mountInfo1` | community 9 | 0 |  |
| `$Net::mountInfo2` | community 9 | 0 |  |
| `$Net::ECM` | community 9 | 0 |  |
| `$Net::thermal` | community 9 | 0 |  |
| `$Net::cloak` | community 9 | 0 |  |
| `$Net::modulator` | community 9 | 0 |  |
| `$Net::capacitor` | community 9 | 0 |  |
| `$Net::amplifier` | community 9 | 0 |  |
| `$Net::mountable` | community 9 | 0 |  |
| `$Net::booster` | community 9 | 0 |  |
| `$Net::repair` | community 9 | 0 |  |
| `$Net::battery` | community 9 | 0 |  |
| `$Net::herc` | community 9 | 0 |  |
| `$Net::tank` | community 9 | 0 |  |
| `$Net::flyer` | community 9 | 0 |  |
| `$Net::drone` | community 9 | 0 |  |
| `$Net::projectile` | community 9 | 0 |  |
| `$Net::soundTag` | community 9 | 0 |  |
| `$Net::currentWeaponIndex` | community 5 | 5 |  |
| `$Net::currentTurretIndex` | community 5 | 5 |  |
| `$Net::currentVehicleID` | community 5 | 20 |  |
| `$Net::currentSensorIndex` | community 5 | 5 |  |
| `$Net::currentReactorIndex` | community 5 | 5 |  |
| `$Net::currentShieldIndex` | community 5 | 5 |  |
| `$Net::currentEngineIndex` | community 5 | 5 |  |
| `$Net::currentComputerIndex` | community 5 | 5 |  |
| `$Net::currentComponentID` | community 5 | 60 |  |
| `$Net::currentArmorIndex` | community 5 | 5 |  |
| `$Net::vehicleID` | community 5 | 20 |  |
| `$Net::ghostStats` | community 3 | 3 |  |
| `$Net::maxPacketRate` | community 3 | 3 |  |
| `$Net::maxPacketSize` | community 3 | 3 |  |

## $Console::  (10 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Console::Prompt` | stock 3, dynamix 14, installs 2, community 29 | 49 | `$Console::Prompt        = "% ";` |
| `$Console::History` | stock 3, dynamix 14, installs 2, community 27 | 48 | `$Console::History       = 25;` |
| `$Console::LastLineTimeout` | stock 1, dynamix 9, installs 1, community 23 | 72 | `$Console::LastLineTimeout = 3000;` |
| `$Console::GFXFont` | stock 1, dynamix 9, installs 1, community 18 | 31 | `$Console::GFXFont = "console.pft";` |
| `$Console::FontTag` | stock 1, dynamix 9, installs 1, community 15 | 27 | `$Console::FontTag = IDFNT_LUCIDA_9_1;` |
| `$console::printlevel` | community 22 | 112 |  |
| `$Console::CursorType` | stock 2, dynamix 5, installs 1, community 6 | 14 | `$Console::CursorType    = "VERTICAL";` |
| `$Console::CursorLines` | stock 2, dynamix 5, installs 1, community 6 | 14 | `$Console::CursorLines   = 1;` |
| `$Console::RepeatsPerSec` | stock 2, dynamix 5, installs 1, community 6 | 14 | `$Console::RepeatsPerSec = 5;` |
| `$Console::LogMode` | community 1 | 2 |  |

## $Nova::  (29 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Nova::totalWeapons` | community 18 | 5 |  |
| `$Nova::totalComponents` | community 18 | 80 |  |
| `$Nova::totalVehicles` | community 18 | 20 |  |
| `$Nova::OpenGLDevice` | community 14 | 6 |  |
| `$Nova::GlideDevice` | community 14 | 0 |  |
| `$Nova::textureHashing` | community 13 | 14 |  |
| `$Nova::textureCRC` | community 13 | 7 |  |
| `$Nova::Version` | community 13 | 7 |  |
| `$Nova::memCommit` | community 13 | 7 |  |
| `$Nova::hudSelection` | community 7 | 84 |  |
| `$Nova::textureName` | community 7 | 14 |  |
| `$Nova::capturingTextureCRC` | community 7 | 21 |  |
| `$Nova::textureHashFunction` | community 7 | 0 |  |
| `$Nova::tempTextureCRC` | community 7 | 7 |  |
| `$Nova::bayesLoadedAlready` | community 7 | 0 |  |
| `$Nova::SystemResolution` | community 6 | 6 |  |
| `$Nova::cursorLocX` | community 6 | 0 |  |
| `$Nova::cursorLocY` | community 6 | 0 |  |
| `$Nova::opengl::info` | community 6 | 0 |  |
| `$Nova::Opengl::ResolutionList` | community 6 | 6 |  |
| `$Nova::CurrentVehicleDir` | community 6 | 30 |  |
| `$Nova::foundTagControl` | community 6 | 12 |  |
| `$Nova::buildingTurret` | community 5 | 25 |  |
| `$Nova::buildingHerc` | community 5 | 25 |  |
| `$Nova::buildingTank` | community 5 | 25 |  |
| `$Nova::buildingFlyer` | community 5 | 25 |  |
| `$Nova::buildingDrone` | community 5 | 25 |  |
| `$Nova::HashTable` | community 2 | 1 |  |
| `$Nova::SoftwareDevice` | community 1 | 0 |  |

## $GFXMetrics::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GFXMetrics::EmittedPolys` | stock 2, dynamix 9, installs 3, community 26 | 0 |  |
| `$GFXMetrics::RenderedPolys` | stock 2, dynamix 9, installs 3, community 26 | 0 |  |
| `$GFXMetrics::textureSpaceUsed` | stock 2, dynamix 9, installs 3, community 26 | 0 |  |
| `$GFXMetrics::UsedSpans` | stock 1, dynamix 9, installs 1, community 25 | 0 |  |
| `$GFXMetrics::RecachedPolys` | community 1 | 0 |  |
| `$GFXMetrics::numTexturesDownloaded` | community 1 | 0 |  |
| `$GFXMetrics::numTexturesScavenged` | community 1 | 0 |  |
| `$GFXMetrics::textureBytesDownloaded` | community 1 | 0 |  |

## $consoleWorld::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$consoleWorld::defaultSearchPath` | stock 2, dynamix 10, installs 4, community 39 | 132 | `$consoleWorld::defaultSearchPath = $basePath;` |
| `$consoleWorld::frameRate` | stock 2, dynamix 9, installs 3, community 39 | 14 |  |
| `$ConsoleWorld::Eval` | stock 1, dynamix 9, installs 1, community 24 | 37 | `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::Em..` |
| `$consoleWorld::appendedSearchPath` | community 8 | 0 |  |
| `$ConsoleWorld::msecsPerFrame` | community 1 | 0 |  |

## $censor::  (33 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$censor::word0` | stock 1, installs 1, community 7 | 10 | `$censor::word0    = "bitch";` |
| `$censor::word1` | stock 1, installs 1, community 6 | 9 | `$censor::word1    = "cocksucker";` |
| `$censor::word2` | stock 1, installs 1, community 5 | 8 | `$censor::word2    = "cock";` |
| `$censor::word3` | stock 1, installs 1, community 5 | 8 | `$censor::word3    = "cunt";` |
| `$censor::word4` | stock 1, installs 1, community 4 | 7 | `$censor::word4    = "damn";` |
| `$censor::word5` | stock 1, community 3 | 5 | `$censor::word5    = "dick";` |
| `$censor::word6` | stock 1, community 3 | 6 | `$censor::word6    = "douchebag";` |
| `$censor::word7` | stock 1, community 3 | 4 | `$censor::word7    = "faggot";` |
| `$censor::word8` | stock 1, community 3 | 4 | `$censor::word8    = "asshole";` |
| `$censor::word9` | stock 1, community 3 | 4 | `$censor::word9    = "motherfucker";` |
| `$censor::word10` | stock 1, community 3 | 4 | `$censor::word10   = "fuck";` |
| `$censor::word11` | stock 1, community 3 | 4 | `$censor::word11   = "nigger";` |
| `$censor::word12` | stock 1, community 3 | 4 | `$censor::word12   = "piss";` |
| `$censor::word13` | stock 1, community 3 | 4 | `$censor::word13   = "prick";` |
| `$censor::word14` | stock 1, community 3 | 4 | `$censor::word14   = "pussy";` |
| `$censor::word15` | stock 1, community 3 | 4 | `$censor::word15   = "rape";` |
| `$censor::word16` | stock 1, community 3 | 4 | `$censor::word16   = "shit";` |
| `$censor::word17` | stock 1, community 3 | 4 | `$censor::word17   = "vagina";` |
| `$censor::word18` | stock 1, community 3 | 4 | `$censor::word18   = "vulva";` |
| `$censor::word19` | stock 1, community 3 | 4 | `$censor::word19   = "anus";` |
| `$censor::word20` | stock 1, community 3 | 4 | `$censor::word20   = "anal";` |
| `$censor::word21` | stock 1, community 3 | 4 | `$censor::word21   = "crap";` |
| `$censor::word22` | stock 1, community 3 | 4 | `$censor::word22   = "kike";` |
| `$censor::word23` | stock 1, community 3 | 4 | `$censor::word23   = "penis";` |
| `$censor::word24` | stock 1, community 3 | 4 | `$censor::word24   = "poop";` |
| `$censor::word25` | stock 1, community 3 | 4 | `$censor::word25   = "rectum";` |
| `$censor::word26` | stock 1, community 3 | 4 | `$censor::word26   = "semen";` |
| `$censor::word27` | stock 1, community 3 | 4 | `$censor::word27   = "sperm";` |
| `$censor::word28` | community 3 | 3 |  |
| `$censor::word29` | community 3 | 3 |  |
| `$censor::word30` | community 2 | 2 |  |
| `$censor::word31` | community 2 | 2 |  |
| `$censor::word32` | community 2 | 2 |  |

## $IRC::  (14 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$IRC::serverPort` | stock 1, dynamix 5, installs 3, community 8 | 17 | `$IRC::ServerPort     = 6667;` |
| `$IRC::realname` | stock 1, dynamix 5, installs 3, community 8 | 17 | `$IRC::RealName       = "Starsiege Player";` |
| `$IRC::autoReconnect` | stock 1, dynamix 5, installs 3, community 8 | 17 | `$IRC::AutoReconnect  = true;` |
| `$IRC::server` | stock 1, dynamix 5, installs 3, community 6 | 15 | `$IRC::Server         = "";` |
| `$IRC::nickname` | stock 1, dynamix 5, installs 2, community 7 | 15 | `$IRC::NickName       = "";` |
| `$IRC::ShowJoinLeave` | stock 1, dynamix 4, installs 3, community 7 | 15 | `$IRC::ShowJoinLeave  = true;` |
| `$IRC::MsgHistory` | installs 1, community 4 | 5 |  |
| `$IRC::Server1` | installs 1, community 4 | 5 |  |
| `$IRC::OnInSim` | installs 1, community 3 | 4 |  |
| `$IRC::Port1` | installs 1, community 3 | 4 |  |
| `$IRC::Server2` | community 3 | 3 |  |
| `$IRC::presetChannels` | dynamix 2 | 2 |  |
| `$IRC::channelKey` | community 1 | 1 |  |
| `$IRC::Port2` | community 1 | 1 |  |

## $Opengl::  (42 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Opengl::Active` | community 25 | 6 |  |
| `$Opengl::scaler::RenderScale` | community 20 | 285 |  |
| `$Opengl::scaler::Rendershift` | community 20 | 285 |  |
| `$Opengl::UpscaleProfile` | community 12 | 0 |  |
| `$Opengl::UpscaleProfile1024_768` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1152_864` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1152_870` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1152_872` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1280_1024` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1280_720` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1280_800` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1280_960` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1366_768` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1400_1050` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1440_1080` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1440_900` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1600_1024` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1600_1200` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1600_900` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1680_1050` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1680_720` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1920_1080` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1920_1200` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1920_1440` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile1920_820` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile2100_990` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile2310_990` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile2560_1080` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile2560_1440` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile3024_1296` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile3200_1800` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile3440_1440` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile3840_1620` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile3840_2160` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile5160_2160` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile640_480` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile6880_2880` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile720_400` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile720_480` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile720_576` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile800_600` | community 1 | 1 |  |
| `$Opengl::UpscaleProfile832_624` | community 1 | 1 |  |

## $GUI::  (14 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Gui::ServerCreated` | stock 2, dynamix 6, installs 4, community 7 | 29 | `$Gui::ServerCreated = true;` |
| `$Gui::OnErrScreen` | stock 1, dynamix 6, installs 2, community 6 | 3 |  |
| `$GUI::noPalTrans` | community 12 | 18 |  |
| `$Gui::PrepCinematics` | stock 1, dynamix 8 | 9 | `$Gui::PrepCinematics = True;` |
| `$Gui::widescreen` | stock 1, dynamix 8 | 9 | `$Gui::widescreen = True;` |
| `$Gui::OnGameExit` | dynamix 1, community 7 | 8 |  |
| `$Gui::LoadingFromJoin` | community 7 | 6 |  |
| `$GUI::NoAutoCreate` | community 7 | 0 |  |
| `$Gui::InputConfigFromSim` | community 5 | 10 |  |
| `$Gui::AllStaticsGhosted` | community 5 | 0 |  |
| `$Gui::MainMenuTab` | installs 1, community 3 | 8 |  |
| `$Gui::WaitRoomCancelText` | dynamix 1, community 2 | 3 |  |
| `$Gui::OnSimExit` | community 2 | 2 |  |
| `$Gui::OnExitWaitRoom` | community 2 | 2 |  |

## $Inet::  (11 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Inet::Master1` | stock 1, dynamix 4, installs 2, community 11 | 20 | `$Inet::Master1 = "IP:ss1m1.masters.dynamix.com:29000";` |
| `$Inet::Master2` | stock 1, dynamix 3, installs 2, community 11 | 17 | `$Inet::Master2 = "IP:ss1m2.masters.dynamix.com:29000";` |
| `$Inet::Master3` | stock 1, dynamix 3, installs 2, community 10 | 16 | `$Inet::Master3 = "IP:ss1m3.masters.dynamix.com:29000";` |
| `$inet::IPBroadcast1` | stock 1, dynamix 4, installs 2, community 8 | 15 | `$inet::IPBroadcast1 = "IP:broadcast:29001";` |
| `$inet::IPXBroadcast1` | stock 1, dynamix 4, installs 2, community 8 | 15 | `$inet::IPXBroadcast1 = "IPX:broadcast:29001";` |
| `$Inet::Master4` | installs 1, community 6 | 7 |  |
| `$Inet::Master5` | installs 1, community 3 | 4 |  |
| `$Inet::Master6` | community 3 | 3 |  |
| `$Inet::Master7` | community 3 | 3 |  |
| `$Inet::Master8` | community 3 | 3 |  |
| `$Inet::Master` | community 3 | 0 |  |

## $modloader::  (17 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$modloader::mod` | community 25 | 0 |  |
| `$modloader::load` | community 17 | 24 |  |
| `$modloader::crashFail` | community 17 | 28 |  |
| `$modloader::vehicleDirectory` | community 8 | 98 |  |
| `$modloader::serverDataDirectory` | community 8 | 9 |  |
| `$modloader::pref::handshakeTimeout` | community 7 | 7 |  |
| `$modloader::missingFiles` | community 7 | 0 |  |
| `$modloader::connectTo` | community 1 | 1 |  |
| `$modloader::hardPointMode` | community 1 | 1 |  |
| `$modloader::loadFromMain` | community 1 | 1 |  |
| `$modloader::mod1_description` | community 1 | 1 |  |
| `$modloader::mod1_enabled` | community 1 | 1 |  |
| `$modloader::mod1_filename` | community 1 | 1 |  |
| `$modloader::mod1_modName` | community 1 | 1 |  |
| `$modloader::mod1_version` | community 1 | 1 |  |
| `$modloader::pref::enforceModloader` | community 1 | 1 |  |
| `$modloader::restartWithServerDatabase` | community 1 | 1 |  |

## $duel::  (30 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$duel::missionName` | community 19 | 21 |  |
| `$duel::author` | community 19 | 21 |  |
| `$duel::arenaCount` | community 3 | 3 |  |
| `$duel::names` | community 2 | 1 |  |
| `$duel::libVersion` | community 2 | 2 |  |
| `$duel::playerLog` | community 2 | 2 |  |
| `$duel::gameTimer` | community 2 | 2 |  |
| `$duel::enableHook` | community 2 | 2 |  |
| `$duel::processHook` | community 2 | 2 |  |
| `$duel::antiCheat` | community 2 | 2 |  |
| `$duel::ranked` | community 2 | 2 |  |
| `$duel::AI` | community 2 | 2 |  |
| `$duel::maxAI` | community 2 | 2 |  |
| `$duel::AIRange` | community 2 | 2 |  |
| `$duel::betting` | community 2 | 2 |  |
| `$duel::startCash` | community 2 | 2 |  |
| `$duel::wageIncrement` | community 2 | 2 |  |
| `$duel::minWage` | community 2 | 2 |  |
| `$duel::penaltyEnabled` | community 2 | 2 |  |
| `$duel::maxWarnings` | community 2 | 2 |  |
| `$duel::autoKickClearTime` | community 2 | 4 |  |
| `$duel::arenaDrops` | community 2 | 0 |  |
| `$duel::modeColor` | community 2 | 0 |  |
| `$duel::serverUpTime` | community 2 | 4 |  |
| `$duel::kickTime` | community 2 | 0 |  |
| `$duel::warnedAmount` | community 2 | 0 |  |
| `$duel::eventsCheck` | community 2 | 0 |  |
| `$duel::eventReady` | community 2 | 0 |  |
| `$duel::nameCount` | community 1 | 1 |  |
| `$duel::aiNames` | community 1 | 0 |  |

## $IAI::  (47 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$IAI::VehN` | community 6 | 6 |  |
| `$IAI::Veh` | community 6 | 0 |  |
| `$IAI::TeamSize` | community 3 | 3 |  |
| `$IAI::GameType` | community 2 | 3 |  |
| `$IAI::ArtyPerTeam` | community 2 | 1 |  |
| `$IAI::EnableLTADS` | community 2 | 1 |  |
| `$IAI::VehicleFile` | community 2 | 2 |  |
| `$IAI::PilotFile` | community 2 | 1 |  |
| `$IAI::ScrambleDropPoints` | community 2 | 1 |  |
| `$IAI::AIReloadTrickle` | community 2 | 1 |  |
| `$IAI::AIHealTrickle` | community 2 | 1 |  |
| `$IAI::HumanReloadTrickle` | community 2 | 1 |  |
| `$IAI::HumanHealTrickle` | community 2 | 1 |  |
| `$IAI::ScanReload` | community 2 | 1 |  |
| `$IAI::ScanHeal` | community 2 | 1 |  |
| `$IAI::PathBeam` | community 2 | 1 |  |
| `$IAI::ModifyHostname` | community 2 | 1 |  |
| `$IAI::Stats` | community 2 | 1 |  |
| `$IAI::CloneConfigs` | community 2 | 1 |  |
| `$IAI::AIGroup` | community 2 | 1 |  |
| `$IAI::MinPilot` | community 2 | 1 |  |
| `$IAI::MaxPilot` | community 2 | 1 |  |
| `$IAI::VehFile` | community 1 | 1 |  |
| `$IAI::VehKill` | community 1 | 0 |  |
| `$IAI::VehDeath` | community 1 | 0 |  |
| `$IAI::VehSpawn` | community 1 | 0 |  |
| `$IAI::Version` | community 1 | 1 |  |
| `$IAI::Folder` | community 1 | 1 |  |
| `$IAI::TID2Team` | community 1 | 0 |  |
| `$IAI::Team2TID` | community 1 | 0 |  |
| `$IAI::TID2Color` | community 1 | 0 |  |
| `$IAI::TID2CCC` | community 1 | 0 |  |
| `$IAI::AIcnt` | community 1 | 2 |  |
| `$IAI::MaxPlayers` | community 1 | 0 |  |
| `$IAI::NTeams` | community 1 | 2 |  |
| `$IAI::PilotVID` | community 1 | 0 |  |
| `$IAI::Hostname` | community 1 | 1 |  |
| `$IAI::NHuman` | community 1 | 0 |  |
| `$IAI::NAI` | community 1 | 0 |  |
| `$IAI::NArty` | community 1 | 0 |  |
| `$IAI::CenterX` | community 1 | 3 |  |
| `$IAI::CenterY` | community 1 | 3 |  |
| `$IAI::CenterN` | community 1 | 2 |  |
| `$IAI::CenterZ` | community 1 | 1 |  |
| `$IAI::LTADSMap` | community 1 | 2 |  |
| `$IAI::DP` | community 1 | 0 |  |
| `$IAI::NDP` | community 1 | 2 |  |

## $zzmodloader::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$zzmodloader::builtFactoryList` | community 13 | 31 |  |
| `$zzmodloader::haltIDVars` | community 13 | 28 |  |
| `$zzmodloader::vehicle` | community 12 | 0 |  |
| `$zzmodloader::missingFiles` | community 7 | 7 |  |
| `$zzmodloader::weaponID` | community 6 | 0 |  |
| `$zzmodloader::turretID` | community 6 | 0 |  |
| `$zzmodloader::componentID` | community 6 | 0 |  |
| `$zzmodloader::vehicleID` | community 6 | 0 |  |
| `$zzmodloader::modloaderServer` | community 1 | 1 |  |

## $Order::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Order::Recipient` | stock 2, dynamix 8, installs 2, community 5 | 0 |  |
| `$Order::Target` | stock 2, dynamix 8, installs 2, community 4 | 0 |  |
| `$Order::NavPosSet` | stock 1, dynamix 2, installs 2, community 4 | 0 |  |
| `$Order::NavPosX` | stock 1, dynamix 2, installs 2, community 4 | 0 |  |
| `$Order::NavPosY` | stock 1, dynamix 2, installs 2, community 4 | 0 |  |
| `$Order::PosX` | dynamix 1 | 0 |  |
| `$Order::PosY` | dynamix 1 | 0 |  |

## $engine::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$engine::testButtonFillColor` | community 11 | 17 |  |
| `$engine::testButtonBorderColor` | community 11 | 17 |  |
| `$engine::testButtonSelectColor` | community 11 | 17 |  |
| `$engine::testButtonFillOpacity` | community 11 | 17 |  |
| `$engine::campaignFace` | community 6 | 0 |  |
| `$engine::GuiBitmapCtrl::DefaultImage` | community 6 | 6 |  |
| `$engine::sliderTabColor` | community 6 | 12 |  |

## $mod::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$mod::version` | community 13 | 6 |  |
| `$mod::modName` | community 13 | 6 |  |
| `$mod::description` | community 13 | 6 |  |
| `$mod::author` | community 13 | 6 |  |
| `$mod::buttonFunction` | community 7 | 0 |  |

## $map::  (10 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$map::name` | community 16 | 15 |  |
| `$map::data` | community 16 | 15 |  |
| `$map::Envi` | community 16 | 15 |  |
| `$map::alert` | community 1 | 0 |  |
| `$map::players` | community 1 | 4 |  |
| `$map::threshold` | community 1 | 1 |  |
| `$map::set` | community 1 | 0 |  |
| `$MAP::mapEmail` | community 1 | 1 |  |
| `$MAP::mapURL` | community 1 | 1 |  |
| `$Map::Count` | community 1 | 1 |  |

## $Mission::  (21 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Mission::ChangeTime` | stock 1, dynamix 9, installs 1, community 23 | 36 | `$Mission::ChangeTime = 9;` |
| `$Mission::Campaign` | community 1 | 1 |  |
| `$Mission::Name` | community 1 | 1 |  |
| `$Mission::Planet` | community 1 | 1 |  |
| `$Mission::Location` | community 1 | 1 |  |
| `$Mission::Date` | community 1 | 1 |  |
| `$Mission::BriefingTxtShort` | community 1 | 1 |  |
| `$Mission::BriefingTxtLong` | community 1 | 1 |  |
| `$Mission::BriefingMedia` | community 1 | 1 |  |
| `$Mission::PrimaryObjTxtLong1` | community 1 | 1 |  |
| `$Mission::PrimaryObjTxtShort1` | community 1 | 1 |  |
| `$Mission::PrimaryObjMedia1` | community 1 | 1 |  |
| `$Mission::PrimaryObjTxtLong2` | community 1 | 1 |  |
| `$Mission::PrimaryObjTxtShort2` | community 1 | 1 |  |
| `$Mission::SecondaryObjTxtLong1` | community 1 | 1 |  |
| `$Mission::SecondaryObjTxtShort1` | community 1 | 1 |  |
| `$Mission::SecondaryObjMedia1` | community 1 | 1 |  |
| `$Mission::Objective1` | community 1 | 2 |  |
| `$Mission::Objective2` | community 1 | 2 |  |
| `$Mission::Objective2::Timer` | community 1 | 2 |  |
| `$mission::suppliesDestroyed` | stock 1 | 2 | `$mission::suppliesDestroyed = 0;` |

## $MED::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MED::camera` | stock 1, dynamix 9, installs 1, community 23 | 36 | `$MED::camera = easyCamera;` |
| `$MED::loadedObj` | stock 1, dynamix 8, installs 2, community 4 | 15 | `$MED::loadedObj = "";` |

## $NM::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$NM::worldIndex` | stock 1, dynamix 1, installs 2, community 3 | 14 | `$NM::worldIndex = %level;` |
| `$NM::skyIndex` | stock 1, dynamix 1, installs 2, community 3 | 21 | `$NM::skyIndex = 0;` |
| `$NM::terrainIndex` | stock 1, dynamix 1, installs 2, community 3 | 14 | `$NM::terrainIndex = %level;` |
| `$NM::missionName` | stock 1, dynamix 1, installs 2, community 3 | 14 | `$NM::missionName = $NewMissionName;` |
| `$NM::cursorOn` | stock 1, dynamix 1, installs 2, community 3 | 7 | `$NM::cursorOn = isCursorOn(simCanvas);` |
| `$NM::missionIndex` | stock 1, dynamix 1, installs 2, community 3 | 7 | `$NM::missionIndex       = 0;` |
| `$NM::terrainSeed` | stock 1, dynamix 1, installs 2, community 3 | 7 | `$NM::terrainSeed        = 0;` |

## $modloaderLogger::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$modloaderLogger::BuildVehicleID` | community 6 | 0 |  |
| `$modloaderLogger::weaponID` | community 6 | 0 |  |
| `$modloaderLogger::projectileID` | community 6 | 0 |  |
| `$modloaderLogger::sensorID` | community 6 | 0 |  |
| `$modloaderLogger::reactorID` | community 6 | 0 |  |
| `$modloaderLogger::shieldID` | community 6 | 0 |  |
| `$modloaderLogger::engineID` | community 6 | 0 |  |
| `$modloaderLogger::mountID` | community 6 | 0 |  |

## $TerrainExporter::  (12 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$TerrainExporter::zMax` | community 4 | 12 |  |
| `$TerrainExporter::zMin` | community 4 | 12 |  |
| `$TerrainExporter::LogInfo` | community 4 | 8 |  |
| `$TerrainExporter::increment` | community 4 | 4 |  |
| `$TerrainExporter::xStart` | community 4 | 16 |  |
| `$TerrainExporter::yStart` | community 4 | 16 |  |
| `$TerrainExporter::xEnd` | community 4 | 7 |  |
| `$TerrainExporter::yEnd` | community 4 | 7 |  |
| `$TerrainExporter::CustomZMin` | community 4 | 0 |  |
| `$TerrainExporter::CustomZMax` | community 4 | 0 |  |
| `$TerrainExporter::CustomX` | community 3 | 0 |  |
| `$TerrainExporter::CustomY` | community 3 | 0 |  |

## $inspector::  (11 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$inspector::vehicleSkin` | community 6 | 0 |  |
| `$inspector::vehicleMass` | community 6 | 0 |  |
| `$inspector::ObjectRotX` | community 6 | 0 |  |
| `$inspector::ObjectRotY` | community 6 | 0 |  |
| `$inspector::ObjectRotZ` | community 6 | 0 |  |
| `$inspector::objectTeam` | community 6 | 0 |  |
| `$inspector::gObjectX` | community 1 | 0 |  |
| `$inspector::gObjectY` | community 1 | 0 |  |
| `$inspector::gObjectXext` | community 1 | 0 |  |
| `$inspector::gObjectYext` | community 1 | 0 |  |
| `$inspector::gObjectControlID` | community 1 | 0 |  |

## $sphere::  (20 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$sphere::GroupName` | community 3 | 2 |  |
| `$sphere::subterrain` | community 2 | 2 |  |
| `$sphere::xOffset` | community 2 | 2 |  |
| `$sphere::yOffset` | community 2 | 2 |  |
| `$sphere::zOffset` | community 2 | 2 |  |
| `$sphere::markCenter` | community 2 | 2 |  |
| `$sphere::marker` | community 2 | 2 |  |
| `$sphere::radius` | community 2 | 2 |  |
| `$sphere::spawnVerical` | community 2 | 2 |  |
| `$sphere::spawnHorizontal` | community 2 | 2 |  |
| `$sphere::xRotate` | community 2 | 2 |  |
| `$sphere::zRotate` | community 2 | 2 |  |
| `$sphere::xRotMod` | community 2 | 2 |  |
| `$sphere::zRotMod` | community 2 | 2 |  |
| `$sphere::underground` | community 2 | 2 |  |
| `$sphere::group` | community 2 | 2 |  |
| `$sphere::init` | community 2 | 3 |  |
| `$sphere::array::orbs` | community 1 | 0 |  |
| `$sphere::int::count` | community 1 | 3 |  |
| `$sphere::object` | community 1 | 0 |  |

## $SimGame::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SimGame::TimeScale` | stock 1, dynamix 8, installs 2, community 17 | 186 | `bind( "keyboard", "make", 1, "TO", "$SimGame::TimeScale = 0.0;"  );` |

## $circle::  (19 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$circle::zCenter` | community 2 | 2 |  |
| `$circle::zRotate` | community 2 | 2 |  |
| `$circle::xRotate` | community 2 | 2 |  |
| `$circle::zRotMod` | community 2 | 2 |  |
| `$circle::xRotMod` | community 2 | 2 |  |
| `$circle::markCenter` | community 2 | 2 |  |
| `$circle::plane` | community 2 | 3 |  |
| `$circle::underground` | community 2 | 2 |  |
| `$circle::marker` | community 2 | 1 |  |
| `$circle::onGround` | community 1 | 1 |  |
| `$circle::GroupName` | community 1 | 1 |  |
| `$circle::count` | community 1 | 3 |  |
| `$circle::mode` | community 1 | 2 |  |
| `$circle::orbs` | community 1 | 0 |  |
| `$circle::radius` | community 1 | 3 |  |
| `$circle::spawnCount` | community 1 | 5 |  |
| `$circle::xOffset` | community 1 | 2 |  |
| `$circle::yOffset` | community 1 | 2 |  |
| `$circle::zOffset` | community 1 | 1 |  |

## $REMOTE::  (28 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$REMOTE::AdminFile` | community 1 | 1 |  |
| `$REMOTE::AdminJoinText1` | community 1 | 1 |  |
| `$REMOTE::AdminJoinText2` | community 1 | 1 |  |
| `$REMOTE::RKickText1` | community 1 | 1 |  |
| `$REMOTE::RKickText2` | community 1 | 1 |  |
| `$REMOTE::RKickedText` | community 1 | 1 |  |
| `$REMOTE::RKickDeniedText` | community 1 | 1 |  |
| `$REMOTE::RKickIsAdmin` | community 1 | 1 |  |
| `$REMOTE::RKickIsNotPlayer` | community 1 | 1 |  |
| `$REMOTE::RKickNoTarget` | community 1 | 1 |  |
| `$REMOTE::RKickSound` | community 1 | 1 |  |
| `$REMOTE::RKickDeniedSound` | community 1 | 1 |  |
| `$REMOTE::RBanText1` | community 1 | 1 |  |
| `$REMOTE::RBanText2` | community 1 | 1 |  |
| `$REMOTE::RBannedText` | community 1 | 1 |  |
| `$REMOTE::RBanDeniedText` | community 1 | 1 |  |
| `$REMOTE::RBanIsAdmin` | community 1 | 1 |  |
| `$REMOTE::RBanIsNotPlayer` | community 1 | 1 |  |
| `$REMOTE::RBanNoTarget` | community 1 | 1 |  |
| `$REMOTE::RBanSound` | community 1 | 1 |  |
| `$REMOTE::RBanDeniedSound` | community 1 | 1 |  |
| `$REMOTE::REndText` | community 1 | 1 |  |
| `$REMOTE::REndDeniedText` | community 1 | 1 |  |
| `$REMOTE::MissionInitInProgressText` | community 1 | 1 |  |
| `$REMOTE::EndMissionMustBeDedicated` | community 1 | 1 |  |
| `$REMOTE::REndDeniedSound` | community 1 | 1 |  |
| `$REMOTE::REndDelay` | community 1 | 1 |  |
| `$REMOTE::MissionInitDelay` | community 1 | 1 |  |

## $HercNS::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$HercNS::last` | stock 1, installs 1, community 3 | 0 |  |
| `$HercNS::min` | stock 1, installs 1, community 3 | 0 |  |
| `$HercNS::max` | stock 1, installs 1, community 3 | 0 |  |
| `$HercNS::avg` | stock 1, installs 1, community 3 | 0 |  |
| `$HercNS::count` | stock 1, installs 1, community 3 | 0 |  |

## $vehicle::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$vehicle::reticleXPosition` | community 6 | 0 |  |
| `$vehicle::reticleYPosition` | community 6 | 0 |  |
| `$vehicle::reticleOnTarget` | community 6 | 6 |  |
| `$vehicle::reticleMissilesLocked` | community 6 | 6 |  |

## $qcx::  (12 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$qcx::selectPid` | community 2 | 4 |  |
| `$qcx::ignore` | community 2 | 0 |  |
| `$qcx::w` | community 2 | 0 |  |
| `$qcx::wr` | community 2 | 0 |  |
| `$qcx::navVid` | community 2 | 6 |  |
| `$qcx::navTime` | community 2 | 2 |  |
| `$qcx::daemonFreq` | community 2 | 2 |  |
| `$qcx::daemonTime` | community 2 | 4 |  |
| `$qcx::capturing` | community 2 | 8 |  |
| `$qcx::capTime` | community 2 | 4 |  |
| `$qcx::maxFrame` | community 2 | 2 |  |
| `$qcx::sayTime` | community 2 | 4 |  |

## $CDMenu::  (13 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$CDMenu::SellButton` | community 2 | 2 |  |
| `$CDMenu::CounterImage` | community 2 | 0 |  |
| `$CDMenu::CatagoryText` | community 2 | 0 |  |
| `$CDMenu::CatagoryImage` | community 2 | 0 |  |
| `$CDMenu::ButtonText` | community 2 | 0 |  |
| `$CDMenu::ButtonCost` | community 2 | 0 |  |
| `$CDMenu::ButtonScript` | community 2 | 0 |  |
| `$CDMenu::KeybindText` | community 2 | 2 |  |
| `$CDMenu::KeybindModifier` | community 2 | 2 |  |
| `$CDMenu::KeybindKey` | community 2 | 2 |  |
| `$CDMenu::var` | community 1 | 0 |  |
| `$CDMenu::CounterName` | community 1 | 0 |  |
| `$CDMenu::ButtonNumber` | community 1 | 0 |  |

## $zzclient::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$zzclient::weapons` | community 6 | 6 |  |
| `$zzclient::components` | community 6 | 96 |  |
| `$zzclient::vehicles` | community 6 | 24 |  |
| `$zzclient::downloadedData` | community 1 | 1 |  |
| `$zzclient::downloadedMods` | community 1 | 3 |  |
| `$zzclient::downloadedTerrain` | community 1 | 4 |  |
| `$zzclient::requiredNoDownloads` | community 1 | 4 |  |

## $SimTerrain::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SimTerrain::InteriorMask` | stock 1, dynamix 7, installs 2, community 10 | 20 | `$SimTerrain::InteriorMask        = ( 1 << 13 );` |

## $GSE::  (12 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GSE::versionExport` | community 5 | 10 |  |
| `$GSE::vehVol` | community 3 | 1 |  |
| `$GSE::basV` | community 1 | 1 |  |
| `$GSE::newV` | community 1 | 1 |  |
| `$GSE::oldV` | community 1 | 1 |  |
| `$GSE::basW` | community 1 | 1 |  |
| `$GSE::newW` | community 1 | 1 |  |
| `$GSE::oldW` | community 1 | 1 |  |
| `$GSE::newC` | community 1 | 1 |  |
| `$GSE::oldC` | community 1 | 1 |  |
| `$GSE::loadedVehicleInfo` | community 1 | 1 |  |
| `$GSE::loaded` | community 1 | 1 |  |

## $BOP::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$BOP::BoPMap` | community 11 | 10 |  |
| `$BOP::warpFadeRed` | community 2 | 8 |  |
| `$BOP::warpFadeGreen` | community 2 | 8 |  |
| `$BOP::warpFadeBlue` | community 2 | 8 |  |

## $CONF::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$CONF::matchEmail` | community 2 | 2 |  |
| `$CONF::scanRequiresAuth` | community 2 | 5 |  |
| `$CONF::logEnabled` | community 2 | 2 |  |
| `$CONF::timeZone` | community 2 | 3 |  |
| `$CONF::scanAuthTag` | community 2 | 2 |  |
| `$CONF::scanAuthSquad` | community 2 | 2 |  |
| `$CONF::scanAuthScheme` | community 2 | 3 |  |
| `$CONF::scanShowNetAddr` | community 2 | 2 |  |
| `$CONF::file` | community 1 | 1 |  |

## $QS::  (12 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$QS::serverTimeText` | community 2 | 0 |  |
| `$QS::serverTimeZone` | community 2 | 0 |  |
| `$QS::serverHost` | community 2 | 0 |  |
| `$QS::serverLocation` | community 2 | 0 |  |
| `$QS::BannedText` | community 1 | 0 |  |
| `$QS::RKickEnabled` | community 1 | 0 |  |
| `$QS::RKickDeniedSound` | community 1 | 0 |  |
| `$QS::RKickSound` | community 1 | 0 |  |
| `$QS::REndEnabled` | community 1 | 0 |  |
| `$QS::MissionInitDelay` | community 1 | 0 |  |
| `$QS::REndDelay` | community 1 | 0 |  |
| `$QS::REndDeniedSound` | community 1 | 0 |  |

## $ESBasePlugin::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ESBasePlugin::postProduction` | stock 1, dynamix 8, installs 2, community 5 | 32 | `$ESBasePlugin::postProduction = true;` |

## $TargetInfo::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$TargetInfo::Alpha` | community 2 | 1 |  |
| `$TargetInfo::BackgroundOpacity` | community 2 | 1 |  |
| `$TargetInfo::Font` | community 2 | 1 |  |
| `$TargetInfo::Horizontal` | community 2 | 1 |  |
| `$TargetInfo::TextColor` | community 2 | 1 |  |
| `$TargetInfo::TextGlow` | community 2 | 1 |  |
| `$TargetInfo::TextSize` | community 2 | 1 |  |
| `$TargetInfo::Vertical` | community 2 | 1 |  |

## $line::  (16 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$line::radius` | community 1 | 1 |  |
| `$line::underground` | community 1 | 1 |  |
| `$line::xOffset` | community 1 | 1 |  |
| `$line::yOffset` | community 1 | 1 |  |
| `$line::zOffset` | community 1 | 1 |  |
| `$line::zCenter` | community 1 | 1 |  |
| `$line::zRotate` | community 1 | 1 |  |
| `$line::xRotate` | community 1 | 1 |  |
| `$line::zRotMod` | community 1 | 1 |  |
| `$line::xRotMod` | community 1 | 1 |  |
| `$line::markCenter` | community 1 | 1 |  |
| `$line::marker` | community 1 | 1 |  |
| `$line::sides` | community 1 | 1 |  |
| `$line::Object` | community 1 | 1 |  |
| `$line::GroupName` | community 1 | 1 |  |
| `$line::spacing` | community 1 | 0 |  |

## $scriptGL::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ScriptGL::Latency` | community 9 | 9 |  |
| `$scriptGL::hudColor` | community 6 | 0 |  |

## $wilzuun::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$wilzuun::City` | community 2 | 0 |  |
| `$wilzuun::Sphere` | community 2 | 0 |  |
| `$wilzuun::Cube` | community 2 | 0 |  |
| `$wilzuun::Circle` | community 2 | 0 |  |
| `$wilzuun::Line` | community 2 | 0 |  |
| `$wilzuun::Path` | community 2 | 0 |  |
| `$wilzuun::GameType` | community 2 | 1 |  |
| `$wilzuun::dov` | community 1 | 0 |  |

## $SimGui::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SimGui::firstPreRender` | stock 1, dynamix 2, installs 2, community 8 | 13 | `$SimGui::firstPreRender = true;` |
| `$SimGui::TBRoot` | installs 1 | 0 |  |

## $GSED::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GSED::component` | community 11 | 0 |  |
| `$GSED::weapon` | community 3 | 0 |  |

## $hudTitleWin::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$hudTitleWin::opacity` | community 7 | 7 |  |
| `$hudTitleWin::colorIndex` | community 7 | 7 |  |

## $ml::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ml::m` | community 7 | 28 |  |
| `$ml::BuildVehicle` | community 6 | 12 |  |

## $dyn::  (12 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$dyn::City::ClearAll` | community 2 | 0 |  |
| `$dyn::Path::Enabled` | community 1 | 1 |  |
| `$dyn::Path::Links` | community 1 | 1 |  |
| `$dyn::Path::Distance` | community 1 | 1 |  |
| `$dyn::Path::Jitter` | community 1 | 1 |  |
| `$dyn::Path::Variance` | community 1 | 1 |  |
| `$dyn::Path::origin` | community 1 | 0 |  |
| `$dyn::City::Enabled` | community 1 | 1 |  |
| `$dyn::City::Shape0` | community 1 | 1 |  |
| `$dyn::City::Size` | community 1 | 1 |  |
| `$dyn::City::xOffset` | community 1 | 1 |  |
| `$dyn::City::yOffset` | community 1 | 1 |  |

## $RI::  (13 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$RI::Vol` | community 1 | 1 |  |
| `$RI::dlgCount` | community 1 | 7 |  |
| `$RI::Message` | community 1 | 1 |  |
| `$RI::Website` | community 1 | 1 |  |
| `$RI::dlgVar1` | community 1 | 3 |  |
| `$RI::dlgVar2` | community 1 | 3 |  |
| `$RI::DlgTitle` | community 1 | 6 |  |
| `$RI::DlgQuestion` | community 1 | 6 |  |
| `$RI::Dlglabel1` | community 1 | 3 |  |
| `$RI::Dlglabel2` | community 1 | 3 |  |
| `$RI::Options` | community 1 | 0 |  |
| `$RI::DlgStackSize` | community 1 | 3 |  |
| `$RI::DlgID` | community 1 | 0 |  |

## $GuiEdit::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GuiEdit::GridSnapX` | community 6 | 6 |  |
| `$GuiEdit::GridSnapY` | community 6 | 6 |  |

## $canvas::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$canvas::Xaxis` | community 6 | 6 |  |
| `$canvas::Yaxis` | community 6 | 6 |  |

## $dps::  (6 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$dps::origin` | community 2 | 0 |  |
| `$dps::links` | community 2 | 2 |  |
| `$dps::space` | community 2 | 0 |  |
| `$dps::jitter` | community 2 | 2 |  |
| `$dps::enabled` | community 2 | 2 |  |
| `$dps::quad` | community 2 | 0 |  |

## $NoCD::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$NoCD::enableMEsoftware` | installs 1, community 3 | 4 |  |
| `$NoCD::fullScreenType` | installs 1, community 3 | 4 |  |
| `$NoCD::installPath` | community 2 | 2 |  |
| `$NoCD::enableNoCDpatch` | community 2 | 2 |  |

## $scale::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$scale::total` | community 4 | 4 |  |
| `$scale::picks` | community 1 | 0 |  |
| `$scale::refused` | community 1 | 2 |  |
| `$scale::clones` | community 1 | 2 |  |
| `$scale::repicks` | community 1 | 2 |  |
| `$scale::respawns` | community 1 | 2 |  |
| `$scale::have` | community 1 | 2 |  |
| `$scale::k` | community 1 | 0 |  |
| `$scale::failed` | community 1 | 2 |  |

## $Localize::  (6 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Localize::HudPrefOffset_LR` | dynamix 2 | 2 |  |
| `$Localize::HudPrefOffset_HR` | dynamix 2 | 2 |  |
| `$Localize::HudPrefExtent_LR` | dynamix 2 | 2 |  |
| `$Localize::HudPrefExtent_HR` | dynamix 2 | 2 |  |
| `$Localize::HudWeapDispSlack_LR` | dynamix 2 | 2 |  |
| `$Localize::HudWeapDispSlack_HR` | dynamix 2 | 2 |  |

## $cube::  (11 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$cube::GroupBase` | community 1 | 1 |  |
| `$cube::width` | community 1 | 1 |  |
| `$cube::height` | community 1 | 1 |  |
| `$cube::depth` | community 1 | 1 |  |
| `$cube::xOffset` | community 1 | 1 |  |
| `$cube::yOffset` | community 1 | 1 |  |
| `$cube::zOffset` | community 1 | 1 |  |
| `$cube::underground` | community 1 | 1 |  |
| `$cube::outline` | community 1 | 1 |  |
| `$cube::unit` | community 1 | 1 |  |
| `$cube::volume` | community 1 | 1 |  |

## $LOG::  (10 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$LOG::file` | community 1 | 1 |  |
| `$LOG::isEnabled` | community 1 | 1 |  |
| `$LOG::useTimeStamp` | community 1 | 1 |  |
| `$log::hour` | community 1 | 0 |  |
| `$log::minute` | community 1 | 0 |  |
| `$log::seconds` | community 1 | 0 |  |
| `$LOG::logFile` | community 1 | 1 |  |
| `$log::year` | community 1 | 0 |  |
| `$log::month` | community 1 | 0 |  |
| `$log::day` | community 1 | 0 |  |

## $GLEdit::  (10 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GLEdit::Running` | community 1 | 1 |  |
| `$GLEdit::Canvas` | community 1 | 1 |  |
| `$GLEdit::Tree` | community 1 | 1 |  |
| `$GLEdit::AutoSaveTime` | community 1 | 2 |  |
| `$GLEdit::AutoSave` | community 1 | 3 |  |
| `$GLEdit::NewCtrl` | community 1 | 0 |  |
| `$GLEdit::File` | community 1 | 0 |  |
| `$GLEdit::Scheduler` | community 1 | 1 |  |
| `$GLEdit::Toolbar` | community 1 | 1 |  |
| `$GLEdit::ToolIcons` | community 1 | 1 |  |

## $GSEL::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GSEL::Versions` | community 2 | 0 |  |
| `$GSEL::LogTextColor` | community 2 | 5 |  |
| `$GSEL::LogEchoDisable` | community 1 | 1 |  |
| `$GSEL::LogWriteDisable` | community 1 | 1 |  |
| `$GSEL::default` | community 1 | 1 |  |
| `$GSEL::LogBackColor` | community 1 | 3 |  |
| `$GSEL::defaultBG` | community 1 | 1 |  |

## $Dlg::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Dlg::PriorityMesg` | community 6 | 6 |  |
| `$Dlg::Exit` | community 2 | 2 |  |
| `$dlg::result` | community 1 | 1 |  |

## $Banned::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Banned::name` | community 1 | 0 |  |
| `$Banned::addr` | community 1 | 0 |  |
| `$Banned::name0` | community 1 | 1 |  |
| `$Banned::name1` | community 1 | 1 |  |
| `$Banned::name2` | community 1 | 1 |  |
| `$Banned::name3` | community 1 | 1 |  |
| `$Banned::name4` | community 1 | 1 |  |
| `$Banned::name5` | community 1 | 1 |  |
| `$Banned::name6` | community 1 | 1 |  |

## $download::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$download::totalSize` | community 8 | 8 |  |

## $SimRouter::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SimRouter::sendCount` | community 1 | 0 |  |
| `$SimRouter::sendLastSize` | community 1 | 0 |  |
| `$SimRouter::sendTotalSize` | community 1 | 0 |  |
| `$SimRouter::sendErrors` | community 1 | 0 |  |
| `$SimRouter::recvCount` | community 1 | 0 |  |
| `$SimRouter::recvLastSize` | community 1 | 0 |  |
| `$SimRouter::recvTotalSize` | community 1 | 0 |  |
| `$SimRouter::recvErrors` | community 1 | 0 |  |

## $SSVote::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SSVote::PlayerToKick` | community 1 | 2 |  |
| `$SSVote::VoteInProgress` | community 1 | 6 |  |
| `$SSVote::CurrentMeasure` | community 1 | 2 |  |
| `$SSVote::VoteTimeOutSecs` | community 1 | 1 |  |
| `$SSVote::GameState` | community 1 | 10 |  |
| `$SSVote::settings` | community 1 | 1 |  |
| `$SSVote::Votestamp` | community 1 | 5 |  |

## $MLIST::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MLIST::Count` | community 1 | 2 |  |
| `$MLIST::TypeCount` | community 1 | 2 |  |
| `$MLIST::Type` | community 1 | 0 |  |
| `$MLIST::MissionList` | community 1 | 0 |  |
| `$MLIST::EType` | community 1 | 0 |  |
| `$MLIST::EName` | community 1 | 0 |  |
| `$MLIST::EText` | community 1 | 0 |  |

## $MEtextList::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MEtextList::hlColorIndex` | community 7 | 14 |  |

## $repath::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$repath::dir` | community 7 | 0 |  |

## $AI::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$AI::stats` | community 3 | 3 |  |
| `$AI::orderStats` | community 3 | 3 |  |
| `$AI::Why` | community 1 | 1 |  |

## $SFXMetrics::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SFXMetrics::msTimerPeriod` | community 1 | 0 |  |
| `$SFXMetrics::nHardwareMixed` | community 1 | 0 |  |
| `$SFXMetrics::nSoftwareMixed` | community 1 | 0 |  |
| `$SFXMetrics::nStreaming` | community 1 | 0 |  |
| `$SFXMetrics::nStarved` | community 1 | 0 |  |
| `$SFXMetrics::nBuffers` | community 1 | 0 |  |
| `$SFXMetrics::channels` | community 1 | 0 |  |

## $String::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$String::Explode` | community 6 | 0 |  |

## $_pref::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$_pref::spawnFadein` | community 6 | 12 |  |

## $mute::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$mute::pushConsole::process` | community 6 | 18 |  |

## $novaUI::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$novaUI::slideSpeed` | community 6 | 6 |  |

## $Redbook::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Redbook::Track` | dynamix 3, community 2 | 5 |  |

## $ServerAdmin::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ServerAdmin::Action` | community 1 | 1 |  |
| `$ServerAdmin::Player` | community 1 | 2 |  |
| `$ServerAdmin::EditBox` | community 1 | 2 |  |
| `$ServerAdmin::HostName` | community 1 | 2 |  |
| `$ServerAdmin::Password` | community 1 | 2 |  |

## $WARP::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$WARP::fadeDuration` | community 1 | 1 |  |
| `$WARP::fadeRed` | community 1 | 1 |  |
| `$WARP::fadeGreen` | community 1 | 1 |  |
| `$WARP::fadeBlue` | community 1 | 1 |  |
| `$WARP::sound` | community 1 | 1 |  |

## $admin::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$admin::level` | community 1 | 0 |  |
| `$admin::levels` | community 1 | 2 |  |
| `$admin::levelpermissions` | community 1 | 2 |  |
| `$admin::levelname` | community 1 | 0 |  |
| `$admin::levelpermissionlist` | community 1 | 0 |  |

## $SCAN::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SCAN::component` | community 2 | 0 |  |
| `$SCAN::weapon` | community 2 | 0 |  |

## $cv::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$cv::dir` | community 1 | 1 |  |
| `$cv::n` | community 1 | 1 |  |
| `$cv::pilotable` | community 1 | 0 |  |
| `$cv::file` | community 1 | 0 |  |

## $Admins::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Admins::name` | community 2 | 0 |  |
| `$Admins::password` | community 2 | 0 |  |

## $LIB::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$LIB::libName` | community 1 | 1 |  |
| `$LIB::libVersion` | community 1 | 1 |  |
| `$LIB::libEmail` | community 1 | 1 |  |
| `$LIB::libURL` | community 1 | 1 |  |

## $MDESC::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MDESC::Type` | community 1 | 1 |  |
| `$MDESC::Name` | community 1 | 1 |  |
| `$MDESC::Text` | community 1 | 1 |  |

## $QSSP::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$QSSP::zen` | community 3 | 3 |  |

## $CD::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$CD::Keybind` | community 1 | 0 |  |
| `$CD::text` | community 1 | 1 |  |
| `$CD::track` | community 1 | 0 |  |

## $BAN::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$BAN::bannedMsg` | community 1 | 1 |  |
| `$BAN::file` | community 1 | 1 |  |
| `$BAN::checkText` | community 1 | 1 |  |

## $Showcam::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Showcam::zInc` | community 1 | 6 |  |
| `$Showcam::xInc` | community 1 | 4 |  |
| `$Showcam::dInc` | community 1 | 4 |  |

## $GridMetrics::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GridMetrics::VisibleSquares` | community 1 | 0 |  |
| `$GridMetrics::TransformedVertices` | community 1 | 0 |  |
| `$GridMetrics::RenderedPolys` | community 1 | 0 |  |

## $Event::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Event::MaxIndex` | community 1 | 4 |  |
| `$Event::Enabled` | community 1 | 0 |  |
| `$Event::Command` | community 1 | 0 |  |

## $ServerRandomizer::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ServerRandomizer::Version` | community 1 | 1 |  |
| `$ServerRandomizer::GameLength` | community 1 | 1 |  |

## $TerrainExporet::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$TerrainExporet::CustomX` | community 1 | 0 |  |
| `$TerrainExporet::CustomY` | community 1 | 0 |  |

## $Guishapeview::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Guishapeview::shape` | community 1 | 3 |  |
| `$GuiShapeView::DrawBBox` | community 1 | 1 |  |

## $PERSIST::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$PERSIST::EndMissionTime` | community 2 | 3 |  |

## $TIME::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$TIME::interval` | community 1 | 1 |  |
| `$TIME::text` | community 1 | 1 |  |

## $Show::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Show::diskFile` | community 1 | 0 |  |
| `$Show::seqNum` | community 1 | 0 |  |

## $SM::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SM::charCount` | community 1 | 1 |  |
| `$SM::char_array` | community 1 | 0 |  |

## $ITRMetrics::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ITRMetrics::NumRenderedInteriors` | community 1 | 0 |  |
| `$ITRMetrics::OutsideBits` | community 1 | 0 |  |

## $DUAL::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$DUAL::Arrays` | community 1 | 0 |  |
| `$DUAL::Array_Level` | community 1 | 0 |  |

## $CI::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$CI::InspectObject` | community 1 | 3 |  |
| `$CI::InspectWorld` | community 1 | 1 |  |

## $SSX::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SSX::pass` | community 1 | 2 |  |
| `$SSX::fail` | community 1 | 2 |  |

## $dpref::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$dpref::enableMusic` | community 1 | 1 |  |

## $ssm::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ssm::music` | community 1 | 0 |  |

## $Stack::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Stack::Result` | community 1 | 4 |  |

## $last::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$last::y` | dynamix 1 | 2 |  |

## $QSS::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$QSS::loadLibrary` | community 1 | 1 |  |

## $STS::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$STS::MOD` | community 1 | 2 |  |

## $Perf::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Perf::params` | community 1 | 0 |  |

## $AIWar::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$AIWar::Period` | community 1 | 1 |  |

