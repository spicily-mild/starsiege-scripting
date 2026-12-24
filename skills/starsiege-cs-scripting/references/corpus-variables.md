# `$Namespace::variables` in the scripts

Counted from 4812 Starsiege scripts (stock 293, dynamix 782, installs 364, community 3373): **stock** are the scripts shipped with the game, **dynamix** the scripts of Dynamix's other discs (the betas, the German and French discs), **installs** scripts found in players' installs that are not stock, **community** the rest.
Every `$server::` name, and the 60 most used names of each other namespace (the rest counted in its last row): the
scripts using it (stock / dynamix / installs / community), how often it is assigned, and one stock assignment. Plain `$name`
globals are left out (too many, script-private).

## $server::  (64 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$server::TeamPlay` | stock 66, dynamix 105, installs 18, community 1466 | 1584 | `$server::TeamPlay = true;` |
| `$server::AllowTeamRed` | stock 43, dynamix 49, installs 16, community 1326 | 1431 | `$server::AllowTeamRed = false;` |
| `$server::AllowTeamYellow` | stock 43, dynamix 49, installs 16, community 1323 | 1428 | `$server::AllowTeamYellow = false;` |
| `$server::AllowTeamPurple` | stock 43, dynamix 49, installs 16, community 1319 | 1428 | `$server::AllowTeamPurple = true;` |
| `$server::AllowTeamBlue` | stock 43, dynamix 49, installs 16, community 1317 | 1427 | `$server::AllowTeamBlue = true;` |
| `$server::AllowDeathmatch` | stock 26, dynamix 35, installs 15, community 1293 | 1370 | `$server::AllowDeathmatch = false;` |
| `$server::AllowTeamPlay` | stock 26, dynamix 22, installs 15, community 1283 | 1347 | `$server::AllowTeamPlay = true;` |
| `$server::disableTeamRed` | stock 11, dynamix 2, installs 14, community 1110 | 1138 | `$server::disableTeamRed = true;` |
| `$server::disableTeamYellow` | stock 11, dynamix 2, installs 14, community 1110 | 1143 | `$server::disableTeamYellow = true;` |
| `$server::disableTeamBlue` | stock 11, dynamix 2, installs 14, community 1108 | 1136 | `$server::disableTeamBlue = false;` |
| `$server::disableTeamPurple` | stock 11, dynamix 2, installs 14, community 1106 | 1134 | `$server::disableTeamPurple = false;` |
| `$server::TimeLimit` | stock 26, dynamix 42, installs 4, community 286 | 319 | `$server::TimeLimit =                               20;` |
| `$server::HudMapViewOffsetX` | stock 20, dynamix 34, installs 4, community 296 | 351 | `$server::HudMapViewOffsetX = 0;` |
| `$server::HudMapViewOffsetY` | stock 20, dynamix 34, installs 4, community 296 | 351 | `$server::HudMapViewOffsetY = 0;` |
| `$server::MaxPlayers` | stock 25, dynamix 40, installs 3, community 245 | 290 | `$server::MaxPlayers =                              16;` |
| `$server::Mission` | stock 28, dynamix 54, installs 9, community 190 | 375 | `$server::Mission = %mission;` |
| `$server::MassLimit` | stock 25, dynamix 40, installs 2, community 186 | 543 | `$server::MassLimit =                                0;` |
| `$server::Password` | stock 25, dynamix 43, installs 1, community 149 | 182 | `$server::Password =                                 "";` |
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
| `$server::UDPPortNumber` | stock 3, dynamix 24, installs 6, community 37 | 43 | `$server::UDPPortNumber = 29001;` |
| `$server::Dedicated` | stock 1, dynamix 9, installs 1, community 27 | 38 | `$server::Dedicated = true;` |
| `$server::PasswordSet` | stock 1, dynamix 9, installs 1, community 24 | 74 | `$server::PasswordSet = false;` |
| `$server::MissionFileName` | stock 2, dynamix 8, installs 4, community 16 | 21 | `$server::MissionFileName = %mission @ ".mis";` |
| `$server::SpawnLimit` | stock 1, dynamix 6, installs 2, community 6 | 0 |  |
| `$server::enforceNova` | community 13 | 0 |  |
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

## $pref::  (162 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$pref::PacketRate` | stock 8, dynamix 37, installs 11, community 50 | 131 | `$pref::PacketRate = 10;` |
| `$pref::Display::gammaValue` | stock 8, dynamix 37, installs 11, community 44 | 97 | `$pref::Display::gammaValue = 1.0;` |
| `$pref::vehicleDetail` | stock 7, dynamix 28, installs 10, community 21 | 66 | `$pref::vehicleDetail = "0.45";` |
| `$pref::softwareTranslucency` | stock 7, dynamix 28, installs 10, community 21 | 66 | `$pref::softwareTranslucency = "False";` |
| `$pref::PromptToRecord` | stock 7, dynamix 28, installs 10, community 19 | 58 | `$pref::PromptToRecord = "False";` |
| `$pref::chatCensor` | stock 7, dynamix 28, installs 10, community 17 | 62 | `$pref::chatCensor = "False";` |
| `$pref::backturnReversed` | stock 7, dynamix 28, installs 10, community 14 | 59 | `$pref::backturnReversed = "False";` |
| `$pref::RecordTimeOut` | stock 7, dynamix 28, installs 10, community 12 | 57 | `$pref::RecordTimeOut = "0";` |
| `$pref::preLoad` | stock 7, dynamix 21, installs 9, community 18 | 55 | `$pref::preLoad = "True";` |
| `$pref::PlayRecCinematic` | stock 7, dynamix 28, installs 9, community 10 | 54 | `$pref::PlayRecCinematic = "True";` |
| `$pref::waitForVSync` | stock 7, dynamix 21, installs 10, community 13 | 51 | `$pref::waitForVSync = "False";` |
| `$pref::canvasCursorTrapped` | stock 1, dynamix 9, installs 2, community 37 | 43 | `$pref::canvasCursorTrapped=false;` |
| `$pref::terrainDetail` | dynamix 21, community 24 | 37 |  |
| `$pref::sceneryDetail` | stock 8, dynamix 10, installs 10, community 14 | 37 | `$pref::sceneryDetail = "0.45";` |
| `$pref::fxDetail` | stock 8, dynamix 10, installs 10, community 14 | 52 | `$pref::fxDetail = "0.45";` |
| `$pref::neverDrawShadows` | stock 7, installs 10, community 21 | 30 | `$pref::neverDrawShadows = "False";` |
| `$pref::autoDetail` | stock 7, dynamix 7, installs 10, community 13 | 37 | `$pref::autoDetail = "0.1";` |
| `$pref::CDAudioOn` | stock 7, dynamix 7, installs 10, community 13 | 37 | `$pref::CDAudioOn = "True";` |
| `$pref::CDAudioVolume` | stock 7, dynamix 7, installs 10, community 13 | 37 | `$pref::CDAudioVolume = "0.5";` |
| `$pref::GWC::SIM_FS_MODE` | community 35 | 29 |  |
| `$pref::GWC::SIM_FS_DEVICE` | installs 1, community 33 | 31 |  |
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
| `$pref::GWC::SIM_FS_HEIGHT` | installs 1, community 26 | 19 |  |
| `$pref::requestTimeoutTime` | stock 1, dynamix 5, installs 3, community 18 | 27 | `$pref::requestTimeoutTime = 3000;` |
| `$pref::GWC::SIM_FS_WIDTH` | installs 1, community 25 | 19 |  |
| `$pref::packetSize` | installs 1, community 25 | 57 |  |
| `$pref::maxConcurrentPings` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::maxConcurrentPings = 20;` |
| `$pref::pingTimeoutTime` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::pingTimeoutTime = 1500;` |
| `$pref::pingRetryCount` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::pingRetryCount = 2;` |
| `$pref::maxConcurrentRequests` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::maxConcurrentRequests = 10;` |
| `$pref::requestRetryCount` | stock 1, dynamix 5, installs 3, community 16 | 25 | `$pref::requestRetryCount = 2;` |
| `$pref::enforceModloader` | community 23 | 3 |  |
| `$pref::customTerrainVisbility` | community 22 | 13 |  |
| `$pref::shellScriptGL` | community 21 | 7 |  |
| `$pref::renderLensFlare` | dynamix 21 | 21 |  |
| `$pref::showDroneVehicles` | community 18 | 6 |  |
| `$pref::spawnFadein` | community 16 | 27 |  |
| `$pref::hudScale::retical` | community 16 | 1 |  |
| `$pref::windowBorder` | community 15 | 8 |  |
| `$pref::hudScale::chat` | community 15 | 1 |  |
| `$pref::hudScale::text` | community 15 | 1 |  |
| `$pref::hudScale::internals` | community 15 | 1 |  |
| `$pref::hudScale::orders` | community 15 | 1 |  |
| `$pref::hudScale::radar` | community 15 | 1 |  |
| ... 102 more | | | |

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
| `$client::Name` | installs 1, community 27 | 17 |  |
| `$client::ConnectTo` | installs 1, community 20 | 6 |  |
| `$client::fov` | community 16 | 1 |  |
| `$client::ping` | community 12 | 5 |  |
| `$client::SquadName` | installs 1, community 11 | 16 |  |
| `$client::Vehicle` | installs 1, community 11 | 6 |  |
| `$Client::InCommandMenu` | stock 1, dynamix 3, installs 1, community 5 | 3 |  |
| `$Client::TrainingMissionStatus` | stock 2, dynamix 7, community 1 | 18 | `$Client::TrainingMissionStatus = "ONE_OR_MORE_FAILED";` |
| `$client::pingStart` | community 10 | 10 |  |
| `$Client::Camera` | stock 1, dynamix 3, installs 1, community 3 | 7 | `$Client::Camera           = "player";` |
| `$client::tempPlayerName` | community 8 | 12 |  |
| `$client::tempPlayerSquadName` | community 8 | 12 |  |
| `$Client::InMapView` | stock 1, dynamix 3, installs 1, community 3 | 7 | `$Client::InMapView = false;` |
| `$client::Password` | dynamix 1, community 7 | 4 |  |
| `$client::DropPointName` | stock 1, dynamix 3, installs 1, community 2 | 3 |  |
| `$Client::WeaponGroup1Mode` | stock 1, dynamix 3, installs 1, community 2 | 3 |  |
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
| `$me::enableMissionEditor` | stock 2, dynamix 2, installs 1, community 30 | 30 | `$me::enableMissionEditor = true;` |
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

## $Nova::  (29 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Nova::totalWeapons` | community 19 | 5 |  |
| `$Nova::totalComponents` | community 19 | 80 |  |
| `$Nova::totalVehicles` | community 19 | 20 |  |
| `$Nova::OpenGLDevice` | community 16 | 7 |  |
| `$Nova::GlideDevice` | community 16 | 0 |  |
| `$Nova::textureHashing` | community 14 | 16 |  |
| `$Nova::textureCRC` | community 14 | 8 |  |
| `$Nova::Version` | community 14 | 8 |  |
| `$Nova::memCommit` | community 14 | 8 |  |
| `$Nova::cursorLocX` | community 8 | 0 |  |
| `$Nova::cursorLocY` | community 8 | 0 |  |
| `$Nova::hudSelection` | community 8 | 96 |  |
| `$Nova::textureName` | community 8 | 16 |  |
| `$Nova::capturingTextureCRC` | community 8 | 24 |  |
| `$Nova::textureHashFunction` | community 8 | 0 |  |
| `$Nova::tempTextureCRC` | community 8 | 8 |  |
| `$Nova::SystemResolution` | community 7 | 7 |  |
| `$Nova::opengl::info` | community 7 | 0 |  |
| `$Nova::Opengl::ResolutionList` | community 7 | 7 |  |
| `$Nova::bayesLoadedAlready` | community 7 | 0 |  |
| `$Nova::CurrentVehicleDir` | community 6 | 30 |  |
| `$Nova::foundTagControl` | community 6 | 12 |  |
| `$Nova::buildingTurret` | community 5 | 25 |  |
| `$Nova::buildingHerc` | community 5 | 25 |  |
| `$Nova::buildingTank` | community 5 | 25 |  |
| `$Nova::buildingFlyer` | community 5 | 25 |  |
| `$Nova::buildingDrone` | community 5 | 25 |  |
| `$Nova::HashTable` | community 2 | 1 |  |
| `$Nova::SoftwareDevice` | community 1 | 0 |  |

## $Console::  (10 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Console::Prompt` | stock 3, dynamix 14, installs 2, community 30 | 50 | `$Console::Prompt        = "% ";` |
| `$Console::History` | stock 3, dynamix 14, installs 2, community 28 | 49 | `$Console::History       = 25;` |
| `$Console::LastLineTimeout` | stock 1, dynamix 9, installs 1, community 24 | 74 | `$Console::LastLineTimeout = 3000;` |
| `$Console::GFXFont` | stock 1, dynamix 9, installs 1, community 18 | 31 | `$Console::GFXFont = "console.pft";` |
| `$Console::FontTag` | stock 1, dynamix 9, installs 1, community 15 | 27 | `$Console::FontTag = IDFNT_LUCIDA_9_1;` |
| `$console::printlevel` | community 23 | 115 |  |
| `$Console::CursorType` | stock 2, dynamix 5, installs 1, community 6 | 14 | `$Console::CursorType    = "VERTICAL";` |
| `$Console::CursorLines` | stock 2, dynamix 5, installs 1, community 6 | 14 | `$Console::CursorLines   = 1;` |
| `$Console::RepeatsPerSec` | stock 2, dynamix 5, installs 1, community 6 | 14 | `$Console::RepeatsPerSec = 5;` |
| `$Console::LogMode` | community 1 | 2 |  |

## $GFXMetrics::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GFXMetrics::EmittedPolys` | stock 2, dynamix 9, installs 3, community 27 | 0 |  |
| `$GFXMetrics::RenderedPolys` | stock 2, dynamix 9, installs 3, community 27 | 0 |  |
| `$GFXMetrics::textureSpaceUsed` | stock 2, dynamix 9, installs 3, community 27 | 0 |  |
| `$GFXMetrics::UsedSpans` | stock 1, dynamix 9, installs 1, community 26 | 0 |  |
| `$GFXMetrics::RecachedPolys` | community 1 | 0 |  |
| `$GFXMetrics::numTexturesDownloaded` | community 1 | 0 |  |
| `$GFXMetrics::numTexturesScavenged` | community 1 | 0 |  |
| `$GFXMetrics::textureBytesDownloaded` | community 1 | 0 |  |

## $consoleWorld::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$consoleWorld::frameRate` | stock 2, dynamix 9, installs 3, community 42 | 16 |  |
| `$consoleWorld::defaultSearchPath` | stock 2, dynamix 10, installs 4, community 40 | 143 | `$consoleWorld::defaultSearchPath = $basePath;` |
| `$ConsoleWorld::Eval` | stock 1, dynamix 9, installs 1, community 25 | 38 | `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::Em..` |
| `$consoleWorld::appendedSearchPath` | community 9 | 0 |  |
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

## $Opengl::  (42 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Opengl::Active` | community 28 | 7 |  |
| `$Opengl::scaler::RenderScale` | community 22 | 325 |  |
| `$Opengl::scaler::Rendershift` | community 22 | 325 |  |
| `$Opengl::UpscaleProfile` | community 13 | 0 |  |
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

## $GUI::  (14 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Gui::ServerCreated` | stock 2, dynamix 6, installs 4, community 7 | 29 | `$Gui::ServerCreated = true;` |
| `$Gui::OnErrScreen` | stock 1, dynamix 6, installs 2, community 6 | 3 |  |
| `$GUI::noPalTrans` | community 13 | 19 |  |
| `$Gui::PrepCinematics` | stock 1, dynamix 8 | 9 | `$Gui::PrepCinematics = True;` |
| `$Gui::widescreen` | stock 1, dynamix 8 | 9 | `$Gui::widescreen = True;` |
| `$Gui::OnGameExit` | dynamix 1, community 7 | 8 |  |
| `$GUI::NoAutoCreate` | community 8 | 0 |  |
| `$Gui::LoadingFromJoin` | community 7 | 6 |  |
| `$Gui::InputConfigFromSim` | community 6 | 12 |  |
| `$Gui::AllStaticsGhosted` | community 5 | 0 |  |
| `$Gui::MainMenuTab` | installs 1, community 3 | 8 |  |
| `$Gui::WaitRoomCancelText` | dynamix 1, community 2 | 3 |  |
| `$Gui::OnSimExit` | community 2 | 2 |  |
| `$Gui::OnExitWaitRoom` | community 2 | 2 |  |

## $modloader::  (17 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$modloader::mod` | community 26 | 0 |  |
| `$modloader::load` | community 19 | 27 |  |
| `$modloader::crashFail` | community 19 | 32 |  |
| `$modloader::serverDataDirectory` | community 9 | 10 |  |
| `$modloader::vehicleDirectory` | community 8 | 98 |  |
| `$modloader::missingFiles` | community 8 | 0 |  |
| `$modloader::pref::handshakeTimeout` | community 7 | 7 |  |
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

## $SEAIHumanEngage::  (89 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanEngage::active` | community 3 | 4 |  |
| `$SEAIHumanEngage::observedCount` | community 3 | 3 |  |
| `$SEAIHumanEngage::observedId` | community 3 | 0 |  |
| `$SEAIHumanEngage::assigned` | community 3 | 0 |  |
| `$SEAIHumanEngage::frame` | community 3 | 5 |  |
| `$SEAIHumanEngage::managedSet` | community 3 | 5 |  |
| `$SEAIHumanEngage::pending` | community 2 | 8 |  |
| `$SEAIHumanEngage::epoch` | community 2 | 2 |  |
| `$SEAIHumanEngage::selectedKey` | community 2 | 0 |  |
| `$SEAIHumanEngage::positionHolding` | community 1 | 0 |  |
| `$SEAIHumanEngage::positionTarget` | community 1 | 0 |  |
| `$SEAIHumanEngage::positionRefresh` | community 1 | 0 |  |
| `$SEAIHumanEngage::disabled` | community 1 | 2 |  |
| `$SEAIHumanEngage::linkFault` | community 1 | 5 |  |
| `$SEAIHumanEngage::attemptSequence` | community 1 | 3 |  |
| `$SEAIHumanEngage::attemptEcho` | community 1 | 3 |  |
| `$SEAIHumanEngage::frameReject` | community 1 | 9 |  |
| `$SEAIHumanEngage::previousRequest` | community 1 | 2 |  |
| `$SEAIHumanEngage::previousSlot` | community 1 | 2 |  |
| `$SEAIHumanEngage::sequence` | community 1 | 2 |  |
| `$SEAIHumanEngage::lastFrame` | community 1 | 2 |  |
| `$SEAIHumanEngage::count` | community 1 | 3 |  |
| `$SEAIHumanEngage::earlyCount` | community 1 | 3 |  |
| `$SEAIHumanEngage::pendingEarly` | community 1 | 2 |  |
| `$SEAIHumanEngage::priority` | community 1 | 3 |  |
| `$SEAIHumanEngage::priorityKey` | community 1 | 3 |  |
| `$SEAIHumanEngage::prioritySeen` | community 1 | 3 |  |
| `$SEAIHumanEngage::prioritySince` | community 1 | 2 |  |
| `$SEAIHumanEngage::challenger` | community 1 | 6 |  |
| `$SEAIHumanEngage::challengerSince` | community 1 | 2 |  |
| `$SEAIHumanEngage::sessionDecision` | community 1 | 6 |  |
| `$SEAIHumanEngage::defending` | community 1 | 3 |  |
| `$SEAIHumanEngage::battle` | community 1 | 2 |  |
| `$SEAIHumanEngage::quietSince` | community 1 | 6 |  |
| `$SEAIHumanEngage::quietSeconds` | community 1 | 1 |  |
| `$SEAIHumanEngage::lastIncoming` | community 1 | 2 |  |
| `$SEAIHumanEngage::combatObserved` | community 1 | 3 |  |
| `$SEAIHumanEngage::nextDiagnostic` | community 1 | 2 |  |
| `$SEAIHumanEngage::received` | community 1 | 3 |  |
| `$SEAIHumanEngage::objectRejected` | community 1 | 3 |  |
| `$SEAIHumanEngage::targetRejected` | community 1 | 3 |  |
| `$SEAIHumanEngage::waiting` | community 1 | 4 |  |
| `$SEAIHumanEngage::challenge` | community 1 | 1 |  |
| `$SEAIHumanEngage::cleanup` | community 1 | 1 |  |
| `$SEAIHumanEngage::lastEligible` | community 1 | 0 |  |
| `$SEAIHumanEngage::allowed` | community 1 | 0 |  |
| `$SEAIHumanEngage::positionSet` | community 1 | 0 |  |
| `$SEAIHumanEngage::attackedTick` | community 1 | 0 |  |
| `$SEAIHumanEngage::consumedRequest` | community 1 | 1 |  |
| `$SEAIHumanEngage::observedDirection` | community 1 | 0 |  |
| `$SEAIHumanEngage::authorizedBattle` | community 1 | 0 |  |
| `$SEAIHumanEngage::known` | community 1 | 0 |  |
| `$SEAIHumanEngage::decisionBattle` | community 1 | 0 |  |
| `$SEAIHumanEngage::decision` | community 1 | 0 |  |
| `$SEAIHumanEngage::defense` | community 1 | 0 |  |
| `$SEAIHumanEngage::qualified` | community 1 | 0 |  |
| `$SEAIHumanEngage::since` | community 1 | 0 |  |
| `$SEAIHumanEngage::seen` | community 1 | 0 |  |
| `$SEAIHumanEngage::target` | community 1 | 0 |  |
| `$SEAIHumanEngage::ids` | community 1 | 0 |  |
| ... 29 more | | | |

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

## $SEAIEngage::  (89 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIEngage::active` | community 3 | 4 |  |
| `$SEAIEngage::frame` | community 3 | 5 |  |
| `$SEAIEngage::observedCount` | community 3 | 3 |  |
| `$SEAIEngage::observedId` | community 3 | 0 |  |
| `$SEAIEngage::assigned` | community 3 | 0 |  |
| `$SEAIEngage::pending` | community 2 | 8 |  |
| `$SEAIEngage::epoch` | community 2 | 2 |  |
| `$SEAIEngage::selectedKey` | community 2 | 0 |  |
| `$SEAIEngage::positionHolding` | community 1 | 0 |  |
| `$SEAIEngage::positionTarget` | community 1 | 0 |  |
| `$SEAIEngage::positionRefresh` | community 1 | 0 |  |
| `$SEAIEngage::managedSet` | community 1 | 3 |  |
| `$SEAIEngage::disabled` | community 1 | 2 |  |
| `$SEAIEngage::linkFault` | community 1 | 5 |  |
| `$SEAIEngage::attemptSequence` | community 1 | 3 |  |
| `$SEAIEngage::attemptEcho` | community 1 | 3 |  |
| `$SEAIEngage::frameReject` | community 1 | 9 |  |
| `$SEAIEngage::previousRequest` | community 1 | 2 |  |
| `$SEAIEngage::previousSlot` | community 1 | 2 |  |
| `$SEAIEngage::sequence` | community 1 | 2 |  |
| `$SEAIEngage::lastFrame` | community 1 | 2 |  |
| `$SEAIEngage::count` | community 1 | 3 |  |
| `$SEAIEngage::earlyCount` | community 1 | 3 |  |
| `$SEAIEngage::pendingEarly` | community 1 | 2 |  |
| `$SEAIEngage::priority` | community 1 | 3 |  |
| `$SEAIEngage::priorityKey` | community 1 | 3 |  |
| `$SEAIEngage::prioritySeen` | community 1 | 3 |  |
| `$SEAIEngage::prioritySince` | community 1 | 2 |  |
| `$SEAIEngage::challenger` | community 1 | 6 |  |
| `$SEAIEngage::challengerSince` | community 1 | 2 |  |
| `$SEAIEngage::sessionDecision` | community 1 | 6 |  |
| `$SEAIEngage::defending` | community 1 | 3 |  |
| `$SEAIEngage::battle` | community 1 | 2 |  |
| `$SEAIEngage::quietSince` | community 1 | 6 |  |
| `$SEAIEngage::quietSeconds` | community 1 | 1 |  |
| `$SEAIEngage::lastIncoming` | community 1 | 2 |  |
| `$SEAIEngage::combatObserved` | community 1 | 3 |  |
| `$SEAIEngage::nextDiagnostic` | community 1 | 2 |  |
| `$SEAIEngage::received` | community 1 | 3 |  |
| `$SEAIEngage::objectRejected` | community 1 | 3 |  |
| `$SEAIEngage::targetRejected` | community 1 | 3 |  |
| `$SEAIEngage::waiting` | community 1 | 4 |  |
| `$SEAIEngage::challenge` | community 1 | 1 |  |
| `$SEAIEngage::cleanup` | community 1 | 1 |  |
| `$SEAIEngage::lastEligible` | community 1 | 0 |  |
| `$SEAIEngage::allowed` | community 1 | 0 |  |
| `$SEAIEngage::positionSet` | community 1 | 0 |  |
| `$SEAIEngage::attackedTick` | community 1 | 0 |  |
| `$SEAIEngage::consumedRequest` | community 1 | 1 |  |
| `$SEAIEngage::observedDirection` | community 1 | 0 |  |
| `$SEAIEngage::authorizedBattle` | community 1 | 0 |  |
| `$SEAIEngage::known` | community 1 | 0 |  |
| `$SEAIEngage::decisionBattle` | community 1 | 0 |  |
| `$SEAIEngage::decision` | community 1 | 0 |  |
| `$SEAIEngage::defense` | community 1 | 0 |  |
| `$SEAIEngage::qualified` | community 1 | 0 |  |
| `$SEAIEngage::since` | community 1 | 0 |  |
| `$SEAIEngage::seen` | community 1 | 0 |  |
| `$SEAIEngage::target` | community 1 | 0 |  |
| `$SEAIEngage::ids` | community 1 | 0 |  |
| ... 29 more | | | |

## $SEAI4Engage::  (89 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Engage::active` | community 3 | 4 |  |
| `$SEAI4Engage::frame` | community 3 | 5 |  |
| `$SEAI4Engage::observedCount` | community 3 | 3 |  |
| `$SEAI4Engage::assigned` | community 3 | 0 |  |
| `$SEAI4Engage::observedId` | community 3 | 0 |  |
| `$SEAI4Engage::pending` | community 2 | 8 |  |
| `$SEAI4Engage::epoch` | community 2 | 2 |  |
| `$SEAI4Engage::selectedKey` | community 2 | 0 |  |
| `$SEAI4Engage::positionHolding` | community 1 | 0 |  |
| `$SEAI4Engage::positionTarget` | community 1 | 0 |  |
| `$SEAI4Engage::positionRefresh` | community 1 | 0 |  |
| `$SEAI4Engage::managedSet` | community 1 | 3 |  |
| `$SEAI4Engage::disabled` | community 1 | 2 |  |
| `$SEAI4Engage::linkFault` | community 1 | 5 |  |
| `$SEAI4Engage::attemptSequence` | community 1 | 3 |  |
| `$SEAI4Engage::attemptEcho` | community 1 | 3 |  |
| `$SEAI4Engage::frameReject` | community 1 | 9 |  |
| `$SEAI4Engage::previousRequest` | community 1 | 2 |  |
| `$SEAI4Engage::previousSlot` | community 1 | 2 |  |
| `$SEAI4Engage::sequence` | community 1 | 2 |  |
| `$SEAI4Engage::lastFrame` | community 1 | 2 |  |
| `$SEAI4Engage::count` | community 1 | 3 |  |
| `$SEAI4Engage::earlyCount` | community 1 | 3 |  |
| `$SEAI4Engage::pendingEarly` | community 1 | 2 |  |
| `$SEAI4Engage::priority` | community 1 | 3 |  |
| `$SEAI4Engage::priorityKey` | community 1 | 3 |  |
| `$SEAI4Engage::prioritySeen` | community 1 | 3 |  |
| `$SEAI4Engage::prioritySince` | community 1 | 2 |  |
| `$SEAI4Engage::challenger` | community 1 | 6 |  |
| `$SEAI4Engage::challengerSince` | community 1 | 2 |  |
| `$SEAI4Engage::sessionDecision` | community 1 | 6 |  |
| `$SEAI4Engage::defending` | community 1 | 3 |  |
| `$SEAI4Engage::battle` | community 1 | 2 |  |
| `$SEAI4Engage::quietSince` | community 1 | 6 |  |
| `$SEAI4Engage::quietSeconds` | community 1 | 1 |  |
| `$SEAI4Engage::lastIncoming` | community 1 | 2 |  |
| `$SEAI4Engage::combatObserved` | community 1 | 3 |  |
| `$SEAI4Engage::nextDiagnostic` | community 1 | 2 |  |
| `$SEAI4Engage::received` | community 1 | 3 |  |
| `$SEAI4Engage::objectRejected` | community 1 | 3 |  |
| `$SEAI4Engage::targetRejected` | community 1 | 3 |  |
| `$SEAI4Engage::waiting` | community 1 | 4 |  |
| `$SEAI4Engage::challenge` | community 1 | 1 |  |
| `$SEAI4Engage::cleanup` | community 1 | 1 |  |
| `$SEAI4Engage::lastEligible` | community 1 | 0 |  |
| `$SEAI4Engage::allowed` | community 1 | 0 |  |
| `$SEAI4Engage::positionSet` | community 1 | 0 |  |
| `$SEAI4Engage::attackedTick` | community 1 | 0 |  |
| `$SEAI4Engage::consumedRequest` | community 1 | 1 |  |
| `$SEAI4Engage::observedDirection` | community 1 | 0 |  |
| `$SEAI4Engage::authorizedBattle` | community 1 | 0 |  |
| `$SEAI4Engage::known` | community 1 | 0 |  |
| `$SEAI4Engage::decisionBattle` | community 1 | 0 |  |
| `$SEAI4Engage::decision` | community 1 | 0 |  |
| `$SEAI4Engage::defense` | community 1 | 0 |  |
| `$SEAI4Engage::qualified` | community 1 | 0 |  |
| `$SEAI4Engage::since` | community 1 | 0 |  |
| `$SEAI4Engage::seen` | community 1 | 0 |  |
| `$SEAI4Engage::target` | community 1 | 0 |  |
| `$SEAI4Engage::ids` | community 1 | 0 |  |
| ... 29 more | | | |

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
| `$zzmodloader::builtFactoryList` | community 14 | 32 |  |
| `$zzmodloader::haltIDVars` | community 14 | 32 |  |
| `$zzmodloader::vehicle` | community 12 | 0 |  |
| `$zzmodloader::missingFiles` | community 8 | 8 |  |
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
| `$Order::NavPosSet` | stock 1, dynamix 2, installs 2, community 7 | 0 |  |
| `$Order::NavPosX` | stock 1, dynamix 2, installs 2, community 7 | 0 |  |
| `$Order::NavPosY` | stock 1, dynamix 2, installs 2, community 7 | 0 |  |
| `$Order::PosX` | dynamix 1 | 0 |  |
| `$Order::PosY` | dynamix 1 | 0 |  |

## $engine::  (7 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$engine::testButtonFillColor` | community 13 | 20 |  |
| `$engine::testButtonBorderColor` | community 13 | 20 |  |
| `$engine::testButtonSelectColor` | community 13 | 20 |  |
| `$engine::testButtonFillOpacity` | community 13 | 20 |  |
| `$engine::sliderTabColor` | community 7 | 14 |  |
| `$engine::campaignFace` | community 6 | 0 |  |
| `$engine::GuiBitmapCtrl::DefaultImage` | community 6 | 6 |  |

## $mod::  (5 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$mod::version` | community 14 | 6 |  |
| `$mod::modName` | community 14 | 6 |  |
| `$mod::description` | community 14 | 6 |  |
| `$mod::author` | community 14 | 6 |  |
| `$mod::buttonFunction` | community 8 | 0 |  |

## $SEAIHuman::  (29 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHuman::id` | community 7 | 0 |  |
| `$SEAIHuman::clock` | community 6 | 2 |  |
| `$SEAIHuman::safetyHold` | community 5 | 0 |  |
| `$SEAIHuman::manualHold` | community 5 | 0 |  |
| `$SEAIHuman::active` | community 4 | 5 |  |
| `$SEAIHuman::generation` | community 3 | 4 |  |
| `$SEAIHuman::weaponBlast` | community 2 | 0 |  |
| `$SEAIHuman::stillTicks` | community 2 | 0 |  |
| `$SEAIHuman::mode` | community 2 | 0 |  |
| `$SEAIHuman::serial` | community 1 | 0 |  |
| `$SEAIHuman::candidate` | community 1 | 0 |  |
| `$SEAIHuman::assigned` | community 1 | 0 |  |
| `$SEAIHuman::assignedDead` | community 1 | 0 |  |
| `$SEAIHuman::cooldown` | community 1 | 0 |  |
| `$SEAIHuman::retries` | community 1 | 0 |  |
| `$SEAIHuman::havePosition` | community 1 | 0 |  |
| `$SEAIHuman::suspended` | community 1 | 0 |  |
| `$SEAIHuman::lastAction` | community 1 | 0 |  |
| `$SEAIHuman::threat` | community 1 | 3 |  |
| `$SEAIHuman::threatTick` | community 1 | 2 |  |
| `$SEAIHuman::missileScope` | community 1 | 2 |  |
| `$SEAIHuman::missileCleanup` | community 1 | 2 |  |
| `$SEAIHuman::x` | community 1 | 0 |  |
| `$SEAIHuman::y` | community 1 | 0 |  |
| `$SEAIHuman::z` | community 1 | 0 |  |
| `$SEAIHuman::unknownWeapons` | community 1 | 0 |  |
| `$SEAIHuman::weaponRange` | community 1 | 0 |  |
| `$SEAIHuman::knownWeapons` | community 1 | 0 |  |
| `$SEAIHuman::weaponMinimum` | community 1 | 0 |  |

## $Mission::  (21 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Mission::ChangeTime` | stock 1, dynamix 9, installs 1, community 24 | 37 | `$Mission::ChangeTime = 9;` |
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

## $SEAI::  (29 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI::clock` | community 7 | 2 |  |
| `$SEAI::id` | community 5 | 0 |  |
| `$SEAI::active` | community 4 | 5 |  |
| `$SEAI::generation` | community 3 | 4 |  |
| `$SEAI::manualHold` | community 3 | 0 |  |
| `$SEAI::safetyHold` | community 3 | 0 |  |
| `$SEAI::mode` | community 2 | 0 |  |
| `$SEAI::stillTicks` | community 2 | 0 |  |
| `$SEAI::weaponBlast` | community 2 | 0 |  |
| `$SEAI::serial` | community 1 | 0 |  |
| `$SEAI::candidate` | community 1 | 0 |  |
| `$SEAI::assigned` | community 1 | 0 |  |
| `$SEAI::assignedDead` | community 1 | 0 |  |
| `$SEAI::cooldown` | community 1 | 0 |  |
| `$SEAI::retries` | community 1 | 0 |  |
| `$SEAI::havePosition` | community 1 | 0 |  |
| `$SEAI::suspended` | community 1 | 0 |  |
| `$SEAI::lastAction` | community 1 | 0 |  |
| `$SEAI::threat` | community 1 | 3 |  |
| `$SEAI::threatTick` | community 1 | 2 |  |
| `$SEAI::missileScope` | community 1 | 2 |  |
| `$SEAI::missileCleanup` | community 1 | 2 |  |
| `$SEAI::x` | community 1 | 0 |  |
| `$SEAI::y` | community 1 | 0 |  |
| `$SEAI::z` | community 1 | 0 |  |
| `$SEAI::unknownWeapons` | community 1 | 0 |  |
| `$SEAI::weaponRange` | community 1 | 0 |  |
| `$SEAI::knownWeapons` | community 1 | 0 |  |
| `$SEAI::weaponMinimum` | community 1 | 0 |  |

## $MED::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MED::camera` | stock 1, dynamix 9, installs 1, community 24 | 37 | `$MED::camera = easyCamera;` |
| `$MED::loadedObj` | stock 1, dynamix 8, installs 2, community 4 | 15 | `$MED::loadedObj = "";` |

## $SEAI4::  (29 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4::clock` | community 6 | 2 |  |
| `$SEAI4::id` | community 5 | 0 |  |
| `$SEAI4::active` | community 4 | 5 |  |
| `$SEAI4::generation` | community 3 | 4 |  |
| `$SEAI4::manualHold` | community 3 | 0 |  |
| `$SEAI4::safetyHold` | community 3 | 0 |  |
| `$SEAI4::mode` | community 2 | 0 |  |
| `$SEAI4::weaponBlast` | community 2 | 0 |  |
| `$SEAI4::stillTicks` | community 2 | 0 |  |
| `$SEAI4::serial` | community 1 | 0 |  |
| `$SEAI4::candidate` | community 1 | 0 |  |
| `$SEAI4::assigned` | community 1 | 0 |  |
| `$SEAI4::assignedDead` | community 1 | 0 |  |
| `$SEAI4::cooldown` | community 1 | 0 |  |
| `$SEAI4::retries` | community 1 | 0 |  |
| `$SEAI4::havePosition` | community 1 | 0 |  |
| `$SEAI4::suspended` | community 1 | 0 |  |
| `$SEAI4::lastAction` | community 1 | 0 |  |
| `$SEAI4::threat` | community 1 | 3 |  |
| `$SEAI4::threatTick` | community 1 | 2 |  |
| `$SEAI4::missileScope` | community 1 | 2 |  |
| `$SEAI4::missileCleanup` | community 1 | 2 |  |
| `$SEAI4::x` | community 1 | 0 |  |
| `$SEAI4::y` | community 1 | 0 |  |
| `$SEAI4::z` | community 1 | 0 |  |
| `$SEAI4::unknownWeapons` | community 1 | 0 |  |
| `$SEAI4::weaponRange` | community 1 | 0 |  |
| `$SEAI4::knownWeapons` | community 1 | 0 |  |
| `$SEAI4::weaponMinimum` | community 1 | 0 |  |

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

## $SEAIHumanConfig::  (20 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanConfig::Mode` | community 4 | 1 |  |
| `$SEAIHumanConfig::FireLaneRadius` | community 3 | 1 |  |
| `$SEAIHumanConfig::FireLaneHysteresis` | community 3 | 1 |  |
| `$SEAIHumanConfig::SplashAvoidance` | community 3 | 1 |  |
| `$SEAIHumanConfig::ShieldManagement` | community 3 | 1 |  |
| `$SEAIHumanConfig::ShieldCapacitor` | community 2 | 1 |  |
| `$SEAIHumanConfig::ShieldFocus` | community 2 | 1 |  |
| `$SEAIHumanConfig::Enabled` | community 2 | 1 |  |
| `$SEAIHumanConfig::SmoothMovement` | community 2 | 1 |  |
| `$SEAIHumanConfig::FriendlyFireAvoidance` | community 2 | 1 |  |
| `$SEAIHumanConfig::PostKillRegroup` | community 2 | 1 |  |
| `$SEAIHumanConfig::FollowRecovery` | community 2 | 1 |  |
| `$SEAIHumanConfig::ProtectPlayer` | community 2 | 1 |  |
| `$SEAIHumanConfig::LoadoutRangeSupport` | community 2 | 1 |  |
| `$SEAIHumanConfig::RegroupDistance` | community 2 | 1 |  |
| `$SEAIHumanConfig::StuckSeconds` | community 2 | 1 |  |
| `$SEAIHumanConfig::QuietSeconds` | community 2 | 1 |  |
| `$SEAIHumanConfig::RecoveryCooldown` | community 2 | 1 |  |
| `$SEAIHumanConfig::MaxRecoveryRetries` | community 2 | 1 |  |
| `$SEAIHumanConfig::SupportDistance` | community 2 | 1 |  |

## $SEAI4Config::  (20 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Config::Mode` | community 4 | 1 |  |
| `$SEAI4Config::ShieldManagement` | community 3 | 1 |  |
| `$SEAI4Config::FireLaneRadius` | community 3 | 1 |  |
| `$SEAI4Config::FireLaneHysteresis` | community 3 | 1 |  |
| `$SEAI4Config::SplashAvoidance` | community 3 | 1 |  |
| `$SEAI4Config::ShieldCapacitor` | community 2 | 1 |  |
| `$SEAI4Config::ShieldFocus` | community 2 | 1 |  |
| `$SEAI4Config::Enabled` | community 2 | 1 |  |
| `$SEAI4Config::SmoothMovement` | community 2 | 1 |  |
| `$SEAI4Config::FriendlyFireAvoidance` | community 2 | 1 |  |
| `$SEAI4Config::PostKillRegroup` | community 2 | 1 |  |
| `$SEAI4Config::FollowRecovery` | community 2 | 1 |  |
| `$SEAI4Config::ProtectPlayer` | community 2 | 1 |  |
| `$SEAI4Config::LoadoutRangeSupport` | community 2 | 1 |  |
| `$SEAI4Config::RegroupDistance` | community 2 | 1 |  |
| `$SEAI4Config::StuckSeconds` | community 2 | 1 |  |
| `$SEAI4Config::QuietSeconds` | community 2 | 1 |  |
| `$SEAI4Config::RecoveryCooldown` | community 2 | 1 |  |
| `$SEAI4Config::MaxRecoveryRetries` | community 2 | 1 |  |
| `$SEAI4Config::SupportDistance` | community 2 | 1 |  |

## $SEAIConfig::  (20 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIConfig::Mode` | community 4 | 1 |  |
| `$SEAIConfig::SplashAvoidance` | community 3 | 1 |  |
| `$SEAIConfig::ShieldManagement` | community 3 | 1 |  |
| `$SEAIConfig::FireLaneRadius` | community 3 | 1 |  |
| `$SEAIConfig::FireLaneHysteresis` | community 3 | 1 |  |
| `$SEAIConfig::Enabled` | community 2 | 1 |  |
| `$SEAIConfig::SmoothMovement` | community 2 | 1 |  |
| `$SEAIConfig::FriendlyFireAvoidance` | community 2 | 1 |  |
| `$SEAIConfig::PostKillRegroup` | community 2 | 1 |  |
| `$SEAIConfig::FollowRecovery` | community 2 | 1 |  |
| `$SEAIConfig::ProtectPlayer` | community 2 | 1 |  |
| `$SEAIConfig::LoadoutRangeSupport` | community 2 | 1 |  |
| `$SEAIConfig::ShieldCapacitor` | community 2 | 1 |  |
| `$SEAIConfig::ShieldFocus` | community 2 | 1 |  |
| `$SEAIConfig::RegroupDistance` | community 2 | 1 |  |
| `$SEAIConfig::StuckSeconds` | community 2 | 1 |  |
| `$SEAIConfig::QuietSeconds` | community 2 | 1 |  |
| `$SEAIConfig::RecoveryCooldown` | community 2 | 1 |  |
| `$SEAIConfig::MaxRecoveryRetries` | community 2 | 1 |  |
| `$SEAIConfig::SupportDistance` | community 2 | 1 |  |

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

## $SEAIHumanBoot::  (14 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanBoot::pending` | community 3 | 17 |  |
| `$SEAIHumanBoot::generation` | community 3 | 5 |  |
| `$SEAIHumanBoot::allyCount` | community 3 | 4 |  |
| `$SEAIHumanBoot::finished` | community 3 | 4 |  |
| `$SEAIHumanBoot::player` | community 3 | 4 |  |
| `$SEAIHumanBoot::code` | community 3 | 0 |  |
| `$SEAIHumanBoot::playerReady` | community 2 | 4 |  |
| `$SEAIHumanBoot::released` | community 2 | 4 |  |
| `$SEAIHumanBoot::playerNum` | community 2 | 2 |  |
| `$SEAIHumanBoot::mission` | community 2 | 2 |  |
| `$SEAIHumanBoot::file` | community 2 | 2 |  |
| `$SEAIHumanBoot::seen` | community 2 | 0 |  |
| `$SEAIHumanBoot::actors` | community 2 | 0 |  |
| `$SEAIHumanBoot::dead` | community 2 | 0 |  |

## $SEAIHC::  (16 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHC::player` | community 8 | 1 |  |
| `$SEAIHC::mate` | community 4 | 0 |  |
| `$SEAIHC::cleanupGroup` | community 3 | 1 |  |
| `$SEAIHC::active` | community 2 | 4 |  |
| `$SEAIHC::generation` | community 2 | 3 |  |
| `$SEAIHC::mission` | community 2 | 1 |  |
| `$SEAIHC::squadGroup` | community 2 | 1 |  |
| `$SEAIHC::logFile` | community 1 | 1 |  |
| `$SEAIHC::deadGeneration` | community 1 | 0 |  |
| `$SEAIHC::missionFile` | community 1 | 1 |  |
| `$SEAIHC::missionGroup` | community 1 | 1 |  |
| `$SEAIHC::count` | community 1 | 0 |  |
| `$SEAIHC::lastTarget` | community 1 | 0 |  |
| `$SEAIHC::samples` | community 1 | 2 |  |
| `$SEAIHC::sequence` | community 1 | 2 |  |
| `$SEAIHC::spacingMode` | community 1 | 0 |  |

## $SEAIHA4::  (16 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHA4::player` | community 7 | 1 |  |
| `$SEAIHA4::cleanupGroup` | community 3 | 1 |  |
| `$SEAIHA4::mate` | community 3 | 0 |  |
| `$SEAIHA4::active` | community 2 | 4 |  |
| `$SEAIHA4::generation` | community 2 | 3 |  |
| `$SEAIHA4::mission` | community 2 | 1 |  |
| `$SEAIHA4::squadGroup` | community 2 | 1 |  |
| `$SEAIHA4::logFile` | community 1 | 1 |  |
| `$SEAIHA4::deadGeneration` | community 1 | 0 |  |
| `$SEAIHA4::missionFile` | community 1 | 1 |  |
| `$SEAIHA4::missionGroup` | community 1 | 1 |  |
| `$SEAIHA4::count` | community 1 | 0 |  |
| `$SEAIHA4::lastTarget` | community 1 | 0 |  |
| `$SEAIHA4::samples` | community 1 | 2 |  |
| `$SEAIHA4::sequence` | community 1 | 2 |  |
| `$SEAIHA4::spacingMode` | community 1 | 0 |  |

## $SEAIHA3::  (16 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHA3::player` | community 6 | 1 |  |
| `$SEAIHA3::mate` | community 3 | 0 |  |
| `$SEAIHA3::cleanupGroup` | community 3 | 1 |  |
| `$SEAIHA3::active` | community 2 | 4 |  |
| `$SEAIHA3::generation` | community 2 | 3 |  |
| `$SEAIHA3::mission` | community 2 | 1 |  |
| `$SEAIHA3::squadGroup` | community 2 | 1 |  |
| `$SEAIHA3::logFile` | community 1 | 1 |  |
| `$SEAIHA3::deadGeneration` | community 1 | 0 |  |
| `$SEAIHA3::missionFile` | community 1 | 1 |  |
| `$SEAIHA3::missionGroup` | community 1 | 1 |  |
| `$SEAIHA3::count` | community 1 | 0 |  |
| `$SEAIHA3::lastTarget` | community 1 | 0 |  |
| `$SEAIHA3::samples` | community 1 | 2 |  |
| `$SEAIHA3::sequence` | community 1 | 2 |  |
| `$SEAIHA3::spacingMode` | community 1 | 0 |  |

## $vehicle::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$vehicle::reticleXPosition` | community 7 | 0 |  |
| `$vehicle::reticleYPosition` | community 7 | 0 |  |
| `$vehicle::reticleOnTarget` | community 7 | 7 |  |
| `$vehicle::reticleMissilesLocked` | community 7 | 7 |  |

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

## $SEAIHumanLane::  (18 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanLane::active` | community 3 | 0 |  |
| `$SEAIHumanLane::activeSlot` | community 2 | 3 |  |
| `$SEAIHumanLane::nextMove` | community 2 | 2 |  |
| `$SEAIHumanLane::target` | community 1 | 0 |  |
| `$SEAIHumanLane::blockedSince` | community 1 | 0 |  |
| `$SEAIHumanLane::clearSince` | community 1 | 0 |  |
| `$SEAIHumanLane::retryAt` | community 1 | 0 |  |
| `$SEAIHumanLane::attempts` | community 1 | 0 |  |
| `$SEAIHumanLane::candidateZ` | community 1 | 1 |  |
| `$SEAIHumanLane::destX` | community 1 | 0 |  |
| `$SEAIHumanLane::destY` | community 1 | 0 |  |
| `$SEAIHumanLane::activeId` | community 1 | 0 |  |
| `$SEAIHumanLane::targetKey` | community 1 | 0 |  |
| `$SEAIHumanLane::startX` | community 1 | 0 |  |
| `$SEAIHumanLane::startY` | community 1 | 0 |  |
| `$SEAIHumanLane::started` | community 1 | 0 |  |
| `$SEAIHumanLane::progressDistance` | community 1 | 0 |  |
| `$SEAIHumanLane::progressTick` | community 1 | 0 |  |

## $SEAI4Shield::  (22 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Shield::capacitorId` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorSample` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorUsedSample` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorSeen` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorTick` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorPending` | community 1 | 0 |  |
| `$SEAI4Shield::owned` | community 1 | 0 |  |
| `$SEAI4Shield::pending` | community 1 | 0 |  |
| `$SEAI4Shield::disabled` | community 1 | 0 |  |
| `$SEAI4Shield::failures` | community 1 | 0 |  |
| `$SEAI4Shield::target` | community 1 | 0 |  |
| `$SEAI4Shield::balanceUntil` | community 1 | 0 |  |
| `$SEAI4Shield::overflowUntil` | community 1 | 0 |  |
| `$SEAI4Shield::lastWanted` | community 1 | 0 |  |
| `$SEAI4Shield::lastVerified` | community 1 | 0 |  |
| `$SEAI4Shield::attacker` | community 1 | 0 |  |
| `$SEAI4Shield::hitTick` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorCharge` | community 1 | 0 |  |
| `$SEAI4Shield::capacitorReady` | community 1 | 0 |  |
| `$SEAI4Shield::hitX` | community 1 | 0 |  |
| `$SEAI4Shield::hitY` | community 1 | 0 |  |
| `$SEAI4Shield::expected` | community 1 | 0 |  |

## $SEAIHumanShield::  (22 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanShield::capacitorId` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorSample` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorUsedSample` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorSeen` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorTick` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorPending` | community 1 | 0 |  |
| `$SEAIHumanShield::owned` | community 1 | 0 |  |
| `$SEAIHumanShield::pending` | community 1 | 0 |  |
| `$SEAIHumanShield::disabled` | community 1 | 0 |  |
| `$SEAIHumanShield::failures` | community 1 | 0 |  |
| `$SEAIHumanShield::target` | community 1 | 0 |  |
| `$SEAIHumanShield::balanceUntil` | community 1 | 0 |  |
| `$SEAIHumanShield::overflowUntil` | community 1 | 0 |  |
| `$SEAIHumanShield::lastWanted` | community 1 | 0 |  |
| `$SEAIHumanShield::lastVerified` | community 1 | 0 |  |
| `$SEAIHumanShield::attacker` | community 1 | 0 |  |
| `$SEAIHumanShield::hitTick` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorCharge` | community 1 | 0 |  |
| `$SEAIHumanShield::capacitorReady` | community 1 | 0 |  |
| `$SEAIHumanShield::hitX` | community 1 | 0 |  |
| `$SEAIHumanShield::hitY` | community 1 | 0 |  |
| `$SEAIHumanShield::expected` | community 1 | 0 |  |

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

## $SEAI4Lane::  (18 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Lane::active` | community 3 | 0 |  |
| `$SEAI4Lane::activeSlot` | community 2 | 3 |  |
| `$SEAI4Lane::nextMove` | community 2 | 2 |  |
| `$SEAI4Lane::target` | community 1 | 0 |  |
| `$SEAI4Lane::blockedSince` | community 1 | 0 |  |
| `$SEAI4Lane::clearSince` | community 1 | 0 |  |
| `$SEAI4Lane::retryAt` | community 1 | 0 |  |
| `$SEAI4Lane::attempts` | community 1 | 0 |  |
| `$SEAI4Lane::candidateZ` | community 1 | 1 |  |
| `$SEAI4Lane::destX` | community 1 | 0 |  |
| `$SEAI4Lane::destY` | community 1 | 0 |  |
| `$SEAI4Lane::activeId` | community 1 | 0 |  |
| `$SEAI4Lane::targetKey` | community 1 | 0 |  |
| `$SEAI4Lane::startX` | community 1 | 0 |  |
| `$SEAI4Lane::startY` | community 1 | 0 |  |
| `$SEAI4Lane::started` | community 1 | 0 |  |
| `$SEAI4Lane::progressDistance` | community 1 | 0 |  |
| `$SEAI4Lane::progressTick` | community 1 | 0 |  |

## $SEAILane::  (18 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAILane::active` | community 3 | 0 |  |
| `$SEAILane::activeSlot` | community 2 | 3 |  |
| `$SEAILane::nextMove` | community 2 | 2 |  |
| `$SEAILane::target` | community 1 | 0 |  |
| `$SEAILane::blockedSince` | community 1 | 0 |  |
| `$SEAILane::clearSince` | community 1 | 0 |  |
| `$SEAILane::retryAt` | community 1 | 0 |  |
| `$SEAILane::attempts` | community 1 | 0 |  |
| `$SEAILane::candidateZ` | community 1 | 1 |  |
| `$SEAILane::destX` | community 1 | 0 |  |
| `$SEAILane::destY` | community 1 | 0 |  |
| `$SEAILane::activeId` | community 1 | 0 |  |
| `$SEAILane::targetKey` | community 1 | 0 |  |
| `$SEAILane::startX` | community 1 | 0 |  |
| `$SEAILane::startY` | community 1 | 0 |  |
| `$SEAILane::started` | community 1 | 0 |  |
| `$SEAILane::progressDistance` | community 1 | 0 |  |
| `$SEAILane::progressTick` | community 1 | 0 |  |

## $SEAIShield::  (22 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIShield::capacitorId` | community 1 | 0 |  |
| `$SEAIShield::capacitorSample` | community 1 | 0 |  |
| `$SEAIShield::capacitorUsedSample` | community 1 | 0 |  |
| `$SEAIShield::capacitorSeen` | community 1 | 0 |  |
| `$SEAIShield::capacitorTick` | community 1 | 0 |  |
| `$SEAIShield::capacitorPending` | community 1 | 0 |  |
| `$SEAIShield::owned` | community 1 | 0 |  |
| `$SEAIShield::pending` | community 1 | 0 |  |
| `$SEAIShield::disabled` | community 1 | 0 |  |
| `$SEAIShield::failures` | community 1 | 0 |  |
| `$SEAIShield::target` | community 1 | 0 |  |
| `$SEAIShield::balanceUntil` | community 1 | 0 |  |
| `$SEAIShield::overflowUntil` | community 1 | 0 |  |
| `$SEAIShield::lastWanted` | community 1 | 0 |  |
| `$SEAIShield::lastVerified` | community 1 | 0 |  |
| `$SEAIShield::attacker` | community 1 | 0 |  |
| `$SEAIShield::hitTick` | community 1 | 0 |  |
| `$SEAIShield::capacitorCharge` | community 1 | 0 |  |
| `$SEAIShield::capacitorReady` | community 1 | 0 |  |
| `$SEAIShield::hitX` | community 1 | 0 |  |
| `$SEAIShield::hitY` | community 1 | 0 |  |
| `$SEAIShield::expected` | community 1 | 0 |  |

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

## $SEAIThreat::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIThreat::cached` | community 2 | 0 |  |
| `$SEAIThreat::refresh` | community 2 | 0 |  |
| `$SEAIThreat::chassis` | community 2 | 0 |  |
| `$SEAIThreat::chassisKnown` | community 2 | 0 |  |
| `$SEAIThreat::weapons` | community 2 | 0 |  |
| `$SEAIThreat::weaponsKnown` | community 2 | 0 |  |
| `$SEAIThreat::components` | community 2 | 0 |  |
| `$SEAIThreat::componentsKnown` | community 2 | 0 |  |
| `$SEAIThreat::value` | community 2 | 0 |  |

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

## $scriptGL::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ScriptGL::Latency` | community 9 | 9 |  |
| `$scriptGL::hudColor` | community 7 | 0 |  |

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

## $hudTitleWin::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$hudTitleWin::opacity` | community 8 | 8 |  |
| `$hudTitleWin::colorIndex` | community 8 | 8 |  |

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

## $SimGui::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SimGui::firstPreRender` | stock 1, dynamix 2, installs 2, community 9 | 14 | `$SimGui::firstPreRender = true;` |
| `$SimGui::TBRoot` | installs 1 | 0 |  |

## $SEAISurvival::  (11 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAISurvival::protecting` | community 3 | 0 |  |
| `$SEAISurvival::movement` | community 2 | 0 |  |
| `$SEAISurvival::nextMove` | community 2 | 0 |  |
| `$SEAISurvival::id` | community 1 | 0 |  |
| `$SEAISurvival::sample` | community 1 | 0 |  |
| `$SEAISurvival::seen` | community 1 | 0 |  |
| `$SEAISurvival::low` | community 1 | 0 |  |
| `$SEAISurvival::healthy` | community 1 | 0 |  |
| `$SEAISurvival::structure` | community 1 | 0 |  |
| `$SEAISurvival::core` | community 1 | 0 |  |
| `$SEAISurvival::until` | community 1 | 0 |  |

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

## $SEAI4Survival::  (11 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Survival::protecting` | community 3 | 0 |  |
| `$SEAI4Survival::movement` | community 2 | 0 |  |
| `$SEAI4Survival::nextMove` | community 2 | 0 |  |
| `$SEAI4Survival::id` | community 1 | 0 |  |
| `$SEAI4Survival::sample` | community 1 | 0 |  |
| `$SEAI4Survival::seen` | community 1 | 0 |  |
| `$SEAI4Survival::low` | community 1 | 0 |  |
| `$SEAI4Survival::healthy` | community 1 | 0 |  |
| `$SEAI4Survival::structure` | community 1 | 0 |  |
| `$SEAI4Survival::core` | community 1 | 0 |  |
| `$SEAI4Survival::until` | community 1 | 0 |  |

## $SEAIHumanSurvival::  (11 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanSurvival::protecting` | community 3 | 0 |  |
| `$SEAIHumanSurvival::movement` | community 2 | 0 |  |
| `$SEAIHumanSurvival::nextMove` | community 2 | 0 |  |
| `$SEAIHumanSurvival::id` | community 1 | 0 |  |
| `$SEAIHumanSurvival::sample` | community 1 | 0 |  |
| `$SEAIHumanSurvival::seen` | community 1 | 0 |  |
| `$SEAIHumanSurvival::low` | community 1 | 0 |  |
| `$SEAIHumanSurvival::healthy` | community 1 | 0 |  |
| `$SEAIHumanSurvival::structure` | community 1 | 0 |  |
| `$SEAIHumanSurvival::core` | community 1 | 0 |  |
| `$SEAIHumanSurvival::until` | community 1 | 0 |  |

## $GuiEdit::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GuiEdit::GridSnapX` | community 7 | 7 |  |
| `$GuiEdit::GridSnapY` | community 7 | 7 |  |

## $canvas::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$canvas::Xaxis` | community 7 | 7 |  |
| `$canvas::Yaxis` | community 7 | 7 |  |

## $GSED::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$GSED::component` | community 11 | 0 |  |
| `$GSED::weapon` | community 3 | 0 |  |

## $ml::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$ml::m` | community 8 | 32 |  |
| `$ml::BuildVehicle` | community 6 | 12 |  |

## $SEAIProbe::  (14 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIProbe::active` | community 1 | 3 |  |
| `$SEAIProbe::generation` | community 1 | 2 |  |
| `$SEAIProbe::logFile` | community 1 | 1 |  |
| `$SEAIProbe::samples` | community 1 | 2 |  |
| `$SEAIProbe::mission` | community 1 | 1 |  |
| `$SEAIProbe::missionFile` | community 1 | 1 |  |
| `$SEAIProbe::missionGroup` | community 1 | 1 |  |
| `$SEAIProbe::cleanupGroup` | community 1 | 1 |  |
| `$SEAIProbe::squadGroup` | community 1 | 1 |  |
| `$SEAIProbe::player` | community 1 | 1 |  |
| `$SEAIProbe::mate1` | community 1 | 1 |  |
| `$SEAIProbe::mate2` | community 1 | 1 |  |
| `$SEAIProbe::dead` | community 1 | 0 |  |
| `$SEAIProbe::events` | community 1 | 3 |  |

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

## $dps::  (6 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$dps::origin` | community 2 | 0 |  |
| `$dps::links` | community 2 | 2 |  |
| `$dps::space` | community 2 | 0 |  |
| `$dps::jitter` | community 2 | 2 |  |
| `$dps::enabled` | community 2 | 2 |  |
| `$dps::quad` | community 2 | 0 |  |

## $SEAIEngageUI::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIEngageUI::active` | community 2 | 3 |  |
| `$SEAIEngageUI::yesLabel` | community 2 | 4 |  |
| `$SEAIEngageUI::noLabel` | community 2 | 4 |  |
| `$SEAIEngageUI::token` | community 2 | 3 |  |
| `$SEAIEngageUI::statusVisible` | community 1 | 1 |  |
| `$SEAIEngageUI::statusLabel` | community 1 | 0 |  |
| `$SEAIEngageUI::linkWarning` | community 1 | 2 |  |
| `$SEAIEngageUI::lastToken` | community 1 | 1 |  |

## $SEAI4EngageUI::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4EngageUI::active` | community 2 | 3 |  |
| `$SEAI4EngageUI::yesLabel` | community 2 | 4 |  |
| `$SEAI4EngageUI::noLabel` | community 2 | 4 |  |
| `$SEAI4EngageUI::token` | community 2 | 3 |  |
| `$SEAI4EngageUI::statusVisible` | community 1 | 1 |  |
| `$SEAI4EngageUI::statusLabel` | community 1 | 0 |  |
| `$SEAI4EngageUI::linkWarning` | community 1 | 2 |  |
| `$SEAI4EngageUI::lastToken` | community 1 | 1 |  |

## $SEAIHumanEngageUI::  (8 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanEngageUI::active` | community 2 | 3 |  |
| `$SEAIHumanEngageUI::yesLabel` | community 2 | 4 |  |
| `$SEAIHumanEngageUI::noLabel` | community 2 | 4 |  |
| `$SEAIHumanEngageUI::token` | community 2 | 3 |  |
| `$SEAIHumanEngageUI::statusVisible` | community 1 | 1 |  |
| `$SEAIHumanEngageUI::statusLabel` | community 1 | 0 |  |
| `$SEAIHumanEngageUI::linkWarning` | community 1 | 2 |  |
| `$SEAIHumanEngageUI::lastToken` | community 1 | 1 |  |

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

## $Dlg::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Dlg::PriorityMesg` | community 6 | 6 |  |
| `$Dlg::Exit` | community 2 | 2 |  |
| `$dlg::result` | community 2 | 1 |  |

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

## $SEAI4Threat::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Threat::chassis` | community 1 | 0 |  |
| `$SEAI4Threat::chassisKnown` | community 1 | 0 |  |
| `$SEAI4Threat::weapons` | community 1 | 0 |  |
| `$SEAI4Threat::weaponsKnown` | community 1 | 0 |  |
| `$SEAI4Threat::components` | community 1 | 0 |  |
| `$SEAI4Threat::componentsKnown` | community 1 | 0 |  |
| `$SEAI4Threat::cached` | community 1 | 0 |  |
| `$SEAI4Threat::refresh` | community 1 | 0 |  |
| `$SEAI4Threat::value` | community 1 | 0 |  |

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

## $SEAIHumanThreat::  (9 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanThreat::chassis` | community 1 | 0 |  |
| `$SEAIHumanThreat::chassisKnown` | community 1 | 0 |  |
| `$SEAIHumanThreat::weapons` | community 1 | 0 |  |
| `$SEAIHumanThreat::weaponsKnown` | community 1 | 0 |  |
| `$SEAIHumanThreat::components` | community 1 | 0 |  |
| `$SEAIHumanThreat::componentsKnown` | community 1 | 0 |  |
| `$SEAIHumanThreat::cached` | community 1 | 0 |  |
| `$SEAIHumanThreat::refresh` | community 1 | 0 |  |
| `$SEAIHumanThreat::value` | community 1 | 0 |  |

## $download::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$download::totalSize` | community 8 | 8 |  |

## $MEtextList::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$MEtextList::hlColorIndex` | community 8 | 16 |  |

## $repath::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$repath::dir` | community 8 | 0 |  |

## $SEAI4Range::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Range::maximum` | community 3 | 0 |  |
| `$SEAI4Range::minimum` | community 3 | 0 |  |
| `$SEAI4Range::blast` | community 2 | 0 |  |

## $SEAIRange::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIRange::maximum` | community 3 | 0 |  |
| `$SEAIRange::minimum` | community 3 | 0 |  |
| `$SEAIRange::blast` | community 2 | 0 |  |

## $SEAIHumanRange::  (3 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIHumanRange::maximum` | community 3 | 0 |  |
| `$SEAIHumanRange::minimum` | community 3 | 0 |  |
| `$SEAIHumanRange::blast` | community 2 | 0 |  |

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

## $String::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$String::Explode` | community 7 | 0 |  |

## $_pref::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$_pref::spawnFadein` | community 7 | 14 |  |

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

## $novaUI::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$novaUI::slideSpeed` | community 7 | 7 |  |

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

## $SEAI4Boot::  (4 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Boot::pending` | community 2 | 7 |  |
| `$SEAI4Boot::generation` | community 2 | 4 |  |
| `$SEAI4Boot::mission` | community 1 | 1 |  |
| `$SEAI4Boot::file` | community 1 | 1 |  |

## $mute::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$mute::pushConsole::process` | community 6 | 18 |  |

## $SEAISensorMailbox::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAISensorMailbox::request` | community 3 | 6 |  |
| `$SEAISensorMailbox::slot` | community 3 | 9 |  |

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

## $Guishapeview::  (2 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$Guishapeview::shape` | community 2 | 7 |  |
| `$GuiShapeView::DrawBBox` | community 2 | 2 |  |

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

## $SEAIRepairHA4::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAIRepairHA4::used` | community 1 | 1 |  |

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

## $SEAI4Rewards::  (1 names)

| variable | scripts | assigned | example |
|---|---|---|---|
| `$SEAI4Rewards::granted` | community 1 | 2 |  |

