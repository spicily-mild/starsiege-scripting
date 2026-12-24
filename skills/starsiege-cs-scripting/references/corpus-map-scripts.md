# What real map scripts are made of

Counted from every Starsiege script whose file name starts with a game-type prefix.
Per kind: how many scripts (stock among them), the files they `exec`, the functions they define and the commands and
library functions they call, each with the share of scripts doing so. `<x>::` stands for an object name or script class.
A share above 100% means several such definitions per script on average. Shares count what the map's own file
writes; a callback the file does not define is its library's (`stock-callbacks.md`). The skeleton of a map:
`script-kinds.md`, section 10.

The prefix of a map's file name says what the map is meant for: usually its game type, and so the library it is
built on; sometimes the clan, league or server it was made for. Read it first, with the map's own
`setGameInfo("... GAME TYPE: ...")` line, its welcome line and its `exec` lines, before reviewing or changing the script.
Every prefix that at least 5 maps carry (maps: scripts that exec `multiplayerStdLib.cs`) has a section below.

## Deathmatch (DM_)

300 scripts (stock 17, dynamix 8, installs 1, community 274); median size 1944 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "DeathMatch" 5, "DeathMatch or Team DeathMatch" 2, "Burst Deathmatch" 1
- **scoreboard:** 1% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerScore`, `getAdjKills`, `getDeaths` (1); `getSquad`, `getScore`, `getKills`, `getDeaths` (1)
- **the maps' welcome line** (commonest): "<f5><jc>Welcome to TDM Advanced Warforms." 8; "Welcome to Mill and Snowy's Place\n" 3
- **the authors' comments at the head of the file** (commonest): "Stealth Detection - Set to true & players with a "/" in front of their" 13; "will be detected when they join or leave the server." 13; "some constants used" 9; "these two lines should begin every dm/tdm script file" 9
- **exec:** `multiplayerstdlib.cs` 100%, `dmstdlib.cs` 99%, `bopstdlib.cs` 6%, `defaultvehicles` 2%
- **defines:** `<x>::trigger::onenter` 151%, `onmissionstart` 96%, `setdefaultmissionoptions` 94%, `<x>::trigger::oncontact` 91%, `onmissionload` 89%, `player::onadd` 60%, `<x>::structure::onscan` 33%, `<x>::trigger::onleave` 28%, `<x>::structure::onattacked` 23%, `structure::ondestroyed` 18%, `vehicle::onadd` 16%, `<x>::structure::ondestroyed` 8%, `vehicle::ondestroyed` 7%, `player::onremove` 5%, `vehicle::onscan` 5%, `maponmissionstart` 5%
- **calls:** `cdaudiocycle` 89%, `say` 69%, `getobjectid` 38%, `marssounds` 35%, `setposition` 31%, `playanimsequence` 28%, `schedule` 24%, `playermanager::vehicleidtoplayernum` 22%, `healobject` 21%, `setshapevisibility` 19%, `gethudname` 17%, `zen::work` 17%, `randomint` 16%, `zen::onenter` 14%, `messagebox` 13%, `temperatesounds` 11%, `titansounds` 11%, `getposition` 10%, `setgameinfo` 10%, `order` 9%, `icesounds` 8%, `getname` 8%, `setteam` 8%, `playsound` 7%, `desertsounds` 6%, `getterrainheight` 6%, `stralign` 6%, `getteam` 6%, `droppod` 6%, `redrop` 6%, `reloadobject` 5%
- **sets:** `$missionname` 97%, `$server::allowdeathmatch` 94%, `$server::teamplay` 94%, `$server::allowteamblue` 91%, `$server::allowteampurple` 91%, `$server::allowteamred` 91%, `$server::allowteamyellow` 91%, `$server::allowteamplay` 91%, `$server::disableteamblue` 74%, `$server::disableteampurple` 74%, `$server::disableteamred` 74%, `$server::disableteamyellow` 74%, `$healrate` 20%, `$ammorate` 20%, `$server::hudmapviewoffsetx` 19%, `$server::hudmapviewoffsety` 19%, `$padwaittime` 18%, `$zenwaittime` 17%, `$hercsatdoor1` 8%

## Race (RACE_)

176 scripts (community 176); median size 7338 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "NASHERC Racing" 60
- **scoreboard:** 34% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerScore`, `getLapsLed`, `getFastestLap`, `getStandings`, `getKills`, `getDeaths`, `getVehicle` (60); `getTeam`, `getSquad`, `getPlayerScore`, `getKills`, `getDeaths` (60)
- **the maps' welcome line** (commonest): "Welcome to NASHERC's " 120; "\n\nWelcome to NASHERC's " 60
- **the authors' comments at the head of the file** (commonest): "Be sure to fill these out if you're making a custom track." 176; "Checkpoint #1 coordinates" 176; "Checkpoint #2 coordinates" 176; "Different series allow different vehicles, weapons, components," 176
- **exec:** `multiplayerstdlib.cs` 100%, `dmstdlib.cs` 65%, `nashercstdlib.cs` 65%
- **defines:** `<x>::trigger::onenter` 236%, `nasherccheckpoint1onarrived` 65%, `nasherccheckpoint2onarrived` 65%, `nashercfinishlineonarrived` 65%, `nasherconfinishrace` 65%, `nasherconmissionload` 65%, `nasherconmissionstart` 65%, `nasherconstartcountdown` 65%, `nasherconstartrace` 65%, `nashercpitroadonenter` 65%, `nashercpitroadonleave` 65%, `nashercplayeronadd` 65%, `nashercplayeronremove` 65%, `nashercvehicleonadd` 65%, `nashercvehicleonattacked` 65%, `nashercvehicleondestroyed` 65%, `vehicle::onadd` 36%, `countdown` 34%, `countdowntimer` 34%, `getfastestlap` 34%, `getlapsled` 34%, `getplayerscore` 34%, `getstandings` 34%, `getvehicle` 34%, `initscoreboard` 34%, `onmissionload` 34%
- **calls:** `cdaudiocycle` 100%, `say` 56%, `setposition` 54%, `playermanager::vehicleidtoplayernum` 53%, `healobject` 51%, `schedule` 43%, `messagebox` 39%, `getobjectid` 37%, `allowcomponent` 36%, `countdown` 36%, `getcurrenttime` 36%, `getstandings` 36%, `getvehiclename` 36%, `missionendconditionmet` 36%, `playermanager::getplayercount` 36%, `playermanager::getplayernum` 36%, `setflybycamera` 36%, `sethudtimer` 36%, `startrace` 36%, `timedifference` 36%, `allowvehicle` 34%, `allowweapon` 34%, `countdowntimer` 34%, `deletevariables` 34%, `gethudname` 34%, `getkills` 34%, `serverinitscoreboard` 34%, `setgameinfo` 34%, `temperatesounds` 28%, `marssounds` 22%, `getname` 19%, `plutosounds` 14%, `earthquakesounds` 9%, `desertsounds` 8%, `titansounds` 6%, `droppod` 5%, `icesounds` 5%, `moonsounds` 5%, `stormsounds` 5%
- **sets:** `$checkpoint1rot` 100%, `$checkpoint1x` 100%, `$checkpoint1y` 100%, `$checkpoint1z` 100%, `$checkpoint2rot` 100%, `$checkpoint2x` 100%, `$checkpoint2y` 100%, `$checkpoint2z` 100%, `$downloadmessage` 100%, `$missioncreator` 100%, `$missionname` 100%, `$series` 100%, `$seriesabbreviation` 100%, `$countdown` 36%, `$countdownstarttime` 36%, `$leader1` 36%, `$leader2` 36%, `$leader3` 36%, `$leader4` 36%, `$leader5` 36%, `$thirtysecondsleft` 36%, `$timeleft` 36%

## Team deathmatch (TDM_)

97 scripts (dynamix 8, installs 2, community 87); median size 2786 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "DeathMatch or Team DeathMatch" 5, "Team DeathMatch" 4, "Nuclear Team DeathMatch" 3
- **scoreboard:** 4% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getTeam2`, `getKills` (3); `getSquad`, `getTeam`, `getStatus`, `getAllKills`, `getDeaths` (1)
- **the maps' welcome line** (commonest): "<F2>GAME TYPE:<F0>  Team DeathMatch\n\n<F2>MISSION:<F0>  TDM_AI_TagTeam\n\nWelcome to Team DeathMatch AI TagTeam! An AI " 2; "<F2>GAME TYPE:<F0>  Team DeathMatch\n\n<F2>MISSION:<F0>  TDM_Capture_The_AI\n\n Welcome to Team DeathMatch Capture The A" 2
- **the authors' comments at the head of the file** (commonest): "these two lines should begin every dm/tdm script file" 11; "some constants used" 7; "Zen Healing & Ammo pad functionality" 5; "001: MISSION NAME" 4
- **exec:** `multiplayerstdlib.cs` 100%, `dmstdlib.cs` 94%, `nfx-sound_strings.cs` 5%, `tdm_cybritron_venus_rules.cs` 2%, `tdm_cybritron_venus_scores.cs` 2%, `tdm_cybritron_venus_systems.cs` 2%
- **defines:** `<x>::trigger::onenter` 290%, `<x>::trigger::oncontact` 259%, `<x>::structure::ondestroyed` 124%, `onmissionstart` 100%, `setdefaultmissionoptions` 97%, `onmissionload` 78%, `player::onadd` 59%, `<x>::trigger::onleave` 52%, `<x>::structure::onattacked` 41%, `<x>::structure::onscan` 39%, `vehicle::onadd` 39%, `vehicle::ondestroyed` 21%, `player::onremove` 19%, `onmissionend` 16%, `structure::ondestroyed` 12%, `<x>::vehicle::onarrived` 7%, `setdefaultmissionitems` 6%, `transporttobluebase` 6%, `transporttoredbase` 6%, `setenemynavpoint` 5%, `transporttohomebase` 5%, `transporttomountain` 5%, `transporttopurplebase` 5%, `transporttoyellowbase` 5%, `vehicle::onspot` 5%, `vehicle::ontargeted` 5%
- **calls:** `cdaudiocycle` 72%, `say` 60%, `setposition` 55%, `getteam` 43%, `schedule` 40%, `zen::work` 39%, `getobjectid` 38%, `playermanager::vehicleidtoplayernum` 34%, `zen::onenter` 32%, `marssounds` 31%, `setteam` 30%, `gethudname` 27%, `playanimsequence` 24%, `randomint` 24%, `order` 21%, `setgameinfo` 21%, `healobject` 17%, `setshapevisibility` 17%, `getname` 16%, `newobject` 16%, `getposition` 15%, `messagebox` 14%, `deleteobject` 13%, `getfancydeathmessage` 13%, `stralign` 13%, `echo` 12%, `getcurrenttime` 12%, `sethudtimer` 12%, `missionendconditionmet` 11%, `vehicle::ondestroyedlog` 11%, `antiteamkill` 10%, `playermanager::getplayercount` 10%, `playermanager::playernumtovehicleid` 10%, `reloadobject` 10%, `setpilotid` 10%, `titansounds` 10%, `isshutdown` 9%, `playermanager::getplayernum` 9%, `damagearea` 8%, `damageobject` 8%, `flushconsolescheduler` 8%, `getvehiclename` 8%, `processpods` 8%, `zen::onleave` 8%
- **sets:** `$server::allowdeathmatch` 97%, `$server::teamplay` 92%, `$server::allowteamblue` 90%, `$server::allowteampurple` 90%, `$server::allowteamred` 90%, `$server::allowteamyellow` 90%, `$missionname` 87%, `$server::allowteamplay` 84%, `$server::disableteamred` 69%, `$server::disableteamyellow` 69%, `$server::disableteamblue` 64%, `$server::disableteampurple` 64%, `$padwaittime` 31%, `$server::hudmapviewoffsetx` 25%, `$server::hudmapviewoffsety` 25%, `$healrate` 24%, `$ammorate` 23%, `$zenwaittime` 17%, `$hercsatdoor1` 10%, `$hercsatdoor2` 9%

## Capture the flag (CTF_)

85 scripts (stock 7, dynamix 9, community 69); median size 3408 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Energy Field Capture the Flag" 4, "Spyder Mine CTF" 3, "Capture the Flag" 2
- **scoreboard:** 7% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getTeam`, `getPlayerScore`, `getPlayerFlags`, `getSteals`, `getSuccessRate`, `getPlayerCarriersKilled`, `getPlayerGenericKills`, `getDeaths` (5); `getTeam`, `getPlayerScore`, `getPlayerFlags`, `getPlayerCarriersKilled`, `getPlayerGenericKills`, `getDeaths` (1)
- **the maps' welcome line** (commonest): "Welcome to CTF Egyptian! The flags are on the roofs of the buildings, but watch out for the turrets! You can download th" 5; "Welcome to Energy Field CTF! Your vehicle is equipped with an energy field generator when you spawn. Shut down to set an" 4
- **the authors' comments at the head of the file** (commonest): "Stealth Detection - Set to true & players with a "/" in front of their" 30; "will be detected when they join or leave the server." 30; "some constants used" 7; "Defaulted off since im *hoping* ancients will run this and they already" 6
- **exec:** `multiplayerstdlib.cs` 100%, `ctfstdlib.cs` 98%
- **defines:** `<x>::trigger::onenter` 355%, `<x>::trigger::oncontact` 175%, `onmissionstart` 100%, `setdefaultmissionoptions` 98%, `<x>::trigger::onleave` 95%, `onmissionload` 84%, `<x>::structure::ondestroyed` 65%, `player::onadd` 57%, `player::onremove` 36%, `vehicle::onadd` 25%, `vehicle::ondestroyed` 21%, `<x>::structure::onattacked` 18%, `<x>::structure::onscan` 17%, `structure::ondestroyed` 17%, `onmissionend` 12%, `structure::onscan` 12%, `<x>::vehicle::onarrived` 11%, `deathdelay` 10%, `spawndelay` 10%, `vehicle::onscan` 10%, `<x>::trigger::onadd` 9%, `setdefaultmissionitems` 9%, `checkflagretrieved` 7%, `giveblueturretstothisguy` 7%, `giveredturretstothisguy` 7%, `initscoreboard` 7%
- **calls:** `initglobalvars` 94%, `cdaudiocycle` 84%, `say` 71%, `playermanager::vehicleidtoplayernum` 43%, `messagebox` 38%, `getname` 37%, `stralign` 37%, `getteam` 35%, `setposition` 35%, `getobjectid` 32%, `schedule` 32%, `zen::onenter` 32%, `zen::work` 32%, `playanimsequence` 28%, `strcat` 28%, `dataretrieve` 27%, `temperatesounds` 25%, `adjteamcount` 24%, `setflag` 24%, `teamtocolor` 24%, `echo` 23%, `gethudname` 23%, `datastore` 22%, `setshapevisibility` 22%, `getfancydeathmessage` 21%, `marssounds` 21%, `antiteamkill` 20%, `colortoteam` 20%, `getposition` 20%, `getteamplayercount` 20%, `playerdropsflag` 20%, `vehicle::ondestroyedlog` 20%, `playermanager::getplayercount` 18%, `setgameinfo` 18%, `deleteobject` 17%, `playermanager::getplayernum` 17%, `randomint` 17%, `setteam` 17%, `healobject` 16%, `playsound` 16%, `isshutdown` 15%, `getobjectname` 12%, `newobject` 12%, `sethudtimer` 12%
- **sets:** `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::teamplay` 100%, `$maxflagcount` 96%, `$carriervalue` 95%, `$flagvalue` 95%, `$flagtime` 91%, `$server::disableteamblue` 90%, `$server::disableteampurple` 90%, `$server::disableteamred` 90%, `$server::disableteamyellow` 90%, `$missionname` 88%, `$deathpoints` 87%, `$killpoints` 87%, `$stealthdetect` 25%, `$padwaittime` 15%, `$secondstogain` 11%, `$server::hudmapviewoffsetx` 11%

## SSL_

31 scripts (community 31); median size 1417 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to Mars!\n" 2; "Welcome to Ariel. This map was made by Odipherous for the Starsiege League. Have fun and please watch the language." 1
- **the authors' comments at the head of the file** (commonest): "moving the map center" 4; "Based On:      Campaign map, CMer02, Mercury" 2; "Based On:      Campaign map, CinDes03, Earth" 2; "Based On:      City on the Edge by Chupie Doll & Yough in Asia" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `onmissionload` 96%, `<x>::trigger::onenter` 22%, `<x>::trigger::onleave` 19%, `<x>::structure::ondestroyed` 6%, `lowerboom` 6%
- **calls:** `say` 100%, `cdaudiocycle` 96%, `getobjectid` 12%, `marssounds` 12%, `playanimsequence` 12%, `venussounds` 12%, `earthquakesounds` 9%, `schedule` 9%, `blast` 6%, `getposition` 6%, `moonsounds` 6%, `setposition` 6%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$server::hudmapviewoffsetx` 67%, `$server::hudmapviewoffsety` 67%, `$bluehealrate` 61%, `$padwaittime` 61%, `$purplehealrate` 61%, `$redhealrate` 61%, `$yellowhealrate` 61%, `$zenwaittime` 61%, `$damage` 9%, `$radius` 9%

## Command & Destroy (C&D_)

28 scripts (community 28); median size 81393 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Command & Destroy" 28
- **scoreboard:** 100% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getCredits`, `getPlayerScore`, `getAllKills`, `getDeaths`, `getAIcount` (17); `getTeam`, `getCredits`, `getPlayerScore`, `getAllKills`, `getDeaths`, `getAIcount`, `getSquad` (17)
- **the maps' welcome line** (commonest): "Welcome to Command & Destroy (C&D)! Earn credits by destroying enemy vehicles and turrets. Then scan the target drone ba" 26; "Welcome to Command & Destroy (C&D) by Raven.  In this gametype you earn credits (credits) for destroying enemies and can" 1
- **the authors' comments at the head of the file** (commonest): "Players are invincible for 10 seconds after spawning" 28; "Stealth Detection - Set to true & players with a "/" in front of their" 28; "will be detected when they join or leave the server." 28; "If true...the above MUST also be set to true" 18
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::structure::onscan` 625%, `<x>::trigger::oncontact` 117%, `<x>::vehicle::onattacked` 114%, `buyturret` 100%, `buyveh` 100%, `copyobject` 100%, `deathdelay` 100%, `empfix` 100%, `hasmoney` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `player::onremove` 100%, `remoteboostswitch` 100%, `remotecancelswitch` 100%, `remoteforwardswitch` 100%, `remotehoverswitch` 100%, `resetattack` 100%, `setdefaultmissionoptions` 100%, `toggleitem` 100%, `toggleturret` 100%, `toggleveh` 100%, `vehicle::onadd` 100%, `vehicle::onattacked` 100%, `vehicle::ondestroyed` 100%, `vehicle::onmessage` 100%
- **calls:** `addtoset` 100%, `antiteamkill` 100%, `buyturret` 100%, `buyveh` 100%, `cdaudiocycle` 100%, `cleanupdeadturrets` 100%, `copyobject` 100%, `deleteobject` 100%, `droppod` 100%, `echo` 100%, `fadeevent` 100%, `getdistance` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getname` 100%, `getnextobject` 100%, `getobjectid` 100%, `getobjectname` 100%, `getposition` 100%, `gettargetid` 100%, `getteam` 100%, `getterrainheight` 100%, `getvehiclename` 100%, `getvehiclenavmarkerid` 100%, `hasmoney` 100%, `healobject` 100%, `loadobject` 100%, `messagebox` 100%, `newobject` 100%, `order` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::playernumtovehicleid` 100%, `playermanager::vehicleidtoplayernum` 100%, `playsound` 100%, `randomint` 100%, `randomtransport` 100%, `reloadobject` 100%, `say` 100%, `schedule` 100%, `setgameinfo` 100%, `sethercowner` 100%, `sethudtimer` 100%, `setpilotid` 100%
- **sets:** `$antispawnkill` 100%, `$itemammo` 100%, `$itemfield` 100%, `$itemheal` 100%, `$itemmine` 100%, `$itemprox` 100%, `$itemstasis` 100%, `$itemwave` 100%, `$itemzen` 100%, `$ksatbeam` 100%, `$lastksat` 100%, `$missionname` 100%, `$navblue` 100%, `$navpurple` 100%, `$navred` 100%, `$navyellow` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%

## IHI_

28 scripts (community 28); median size 3153 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to IHI Docking Ship!" 2; "Welcome to IHI Training!" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::oncontact` 492%, `<x>::trigger::onenter` 428%, `onmissionstart` 114%, `<x>::trigger::onleave` 107%, `vehicle::onadd` 103%, `onmissionload` 100%, `setdefaultmissionoptions` 96%, `player::onadd` 92%, `<x>::structure::onscan` 25%, `aliensounds` 14%, `vehicle::onscan` 10%
- **calls:** `cdaudiocycle` 92%, `say` 92%, `healobject` 89%, `setposition` 89%, `gethudname` 82%, `titansounds` 75%, `getobjectid` 53%, `playanimsequence` 32%, `playermanager::vehicleidtoplayernum` 21%, `setteam` 21%, `order` 17%, `reloadobject` 17%, `addtoambientsoundsource` 14%, `aliensounds` 14%, `createambientsoundsource` 14%, `messagebox` 10%, `clonevehicle` 7%, `getteam` 7%, `marssounds` 7%, `playsound` 7%, `redrop` 7%, `schedule` 7%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 96%, `$server::allowteamblue` 96%, `$server::allowteamplay` 96%, `$server::allowteampurple` 96%, `$server::allowteamred` 96%, `$server::allowteamyellow` 96%, `$server::disableteamblue` 96%, `$server::disableteampurple` 96%, `$server::disableteamred` 96%, `$server::disableteamyellow` 96%, `$server::teamplay` 96%, `$ammorate` 78%, `$healrate` 78%, `$padwaittime` 78%, `$zenwaittime` 78%, `$deathpoints` 75%, `$killpoints` 75%, `$hercsatdoor1` 42%, `$hercsatdoor2` 25%

## War (WAR_)

23 scripts (stock 1, installs 2, community 20); median size 23062 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 100% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getTeam2`, `getKills`, `getBuildingsDestroyed` (23)
- **the maps' welcome line** (commonest): "Welcome to WAR! You can download War_Is_All & other missions made by Maj. Deathrow [M.I.B.] in the \" 2; "Welcome to 4-Team WAR!" 1
- **the authors' comments at the head of the file** (commonest): "File: War_Is_All.cs" 2; "base defender attributes" 2; "how many humans before AI assasins attack" 2
- **exec:** `multiplayerstdlib.cs` 100%, `dmstdlib.cs` 8%
- **defines:** `<x>::structure::ondestroyed` 1447%, `<x>::trigger::onenter` 334%, `<x>::trigger::oncontact` 239%, `player::onadd` 104%, `getbuildingsdestroyed` 100%, `getkills` 100%, `getteam2` 100%, `getteamkills` 100%, `initglobalvars` 100%, `initscoreboard` 100%, `onmissionload` 100%, `onmissionstart` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `checkforwin` 91%, `getremainingstructures` 91%, `setenemynavpoint` 91%, `trevorsclonevehicle` 91%, `setdefaultmissionitems` 86%, `<x>::trigger::onleave` 47%, `pickplayer` 21%, `<x>::structure::onattacked` 17%, `<x>::trigger::onadd` 17%, `makeaiguards` 17%, `dropassasin` 13%
- **calls:** `cdaudiocycle` 100%, `deletevariables` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getteam` 100%, `getteamnamefromteamid` 100%, `missionendconditionmet` 100%, `order` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::vehicleidtoplayernum` 100%, `say` 100%, `schedule` 100%, `serverinitscoreboard` 100%, `setgameinfo` 100%, `timedifference` 100%, `addtoset` 95%, `clonevehicle` 95%, `getobjectid` 95%, `initglobalvars` 95%, `setposition` 95%, `checkforwin` 91%, `fadeevent` 91%, `messagebox` 91%, `setnavmarker` 91%, `zen::onenter` 86%, `zen::work` 86%, `antiteamkill` 82%, `vehicle::ondestroyedlog` 82%, `marssounds` 73%, `windsounds` 73%, `allowcomponent` 52%, `setteam` 39%, `randomint` 34%, `echo` 30%, `setpilotid` 26%, `newobject` 21%, `pickplayer` 21%, `playermanager::playernumtovehicleid` 21%, `deleteobject` 17%, `getposition` 17%, `makeaiguards` 17%, `randomtransport` 17%, `redrop` 17%
- **sets:** `$missionname` 100%, `$respawndelay` 100%, `$respawndelaynohq` 100%, `$scoringfreeze` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$ammorate` 95%, `$buildings_to_destroy` 95%, `$healrate` 95%, `$padwaittime` 95%, `$redbuildingsdestroyed` 95%, `$redkills` 95%, `$yellowbuildingsdestroyed` 95%

## DOE_

23 scripts (community 23); median size 1272 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to the =DOE= ROCKS server. No profanity or flaming while you are here please. To join DOE, go to http://www.clhn" 6; "Welcome to =DOE= Beach Head. This map was made by =DOE= Ditto. Have fun and please watch the language." 1
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `onmissionload` 100%, `onmissionstart` 100%, `setdefaultmissionoptions` 100%, `player::onadd` 91%, `<x>::trigger::onenter` 78%, `<x>::trigger::oncontact` 60%, `<x>::turret::onadd` 52%, `<x>::structure::onattacked` 26%, `vehicle::onadd` 26%, `structure::ondestroyed` 21%, `giveblueturretstothisguy` 8%
- **calls:** `cdaudiocycle` 100%, `say` 95%, `getobjectid` 34%, `temperatesounds` 30%, `marssounds` 26%, `order` 26%, `gethudname` 21%, `getteam` 21%, `playanimsequence` 21%, `setshapevisibility` 21%, `zen::onenter` 21%, `zen::work` 21%, `healobject` 17%, `setteam` 17%, `titansounds` 17%, `player::onaddlog` 13%, `desertsounds` 8%, `earthquakesounds` 8%, `giveblueturretstothisguy` 8%, `initglobalvars` 8%, `isshutdown` 8%, `playermanager::vehicleidtoplayernum` 8%, `setposition` 8%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::teamplay` 100%, `$server::disableteamblue` 82%, `$server::disableteampurple` 82%, `$server::disableteamred` 82%, `$server::disableteamyellow` 82%, `$turret1` 21%, `$turret2` 21%, `$zenwaittime` 17%, `$ammorate` 13%, `$healrate` 13%, `$padwaittime` 13%, `$server::hudmapviewoffsetx` 13%, `$server::hudmapviewoffsety` 13%, `$lastvehicleonbluezen` 8%, `$secondstogainbluezen` 8%

## MI_ (community)

21 scripts (community 21); median size 10847 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the authors' comments at the head of the file** (commonest): "0 = number of targets" 10; "1 = types of targets" 10; "Mission parameters" 10; "2 = AI Pilot strength" 5
- **exec:** `miconfigcosts.cs` 85%, `mercsincmultiplayerstdlib.cs` 76%, `mercsincunitlist.cs` 38%, `mercsincailist.cs` 23%, `multiplayerstdlib.cs` 23%, `dmstdlib.cs` 14%
- **defines:** `onmissionload` 100%, `setdefaultmissionoptions` 100%, `mercs::addmoney` 85%, `mercs::endmission` 85%, `mercs::keepvehicleshutdown` 85%, `mercs::payouts` 85%, `mercs::startcheck` 85%, `mercs::startmission` 85%, `player::onadd` 85%, `player::onremove` 85%, `remotemercs::login` 85%, `vehicle::onadd` 85%, `vehicle::ondestroyed` 85%, `mercs::inscribeplayers` 76%, `onmissionstart` 76%, `round` 47%, `mercs::round` 38%, `remotemercs::statusreport` 38%, `<x>::trigger::oncontact` 33%, `mercs::movemarker` 33%, `mercs::spawnbattlegroup` 33%, `mercs::statroll` 23%, `mercs::vehiclesinmission` 23%, `abortplayer` 19%, `remotemercs::abortmission` 19%, `mercs::confirmdrones` 14%
- **calls:** `setposition` 100%, `order` 90%, `damageobject` 85%, `export` 85%, `floor` 85%, `getname` 85%, `getposition` 85%, `getterrainheight` 85%, `mercs::addmoney` 85%, `mercs::endmission` 85%, `mercs::keepvehicleshutdown` 85%, `mercs::payouts` 85%, `mercs::startcheck` 85%, `mercs::startmission` 85%, `messagebox` 85%, `miconfigcosts::checkvalue` 85%, `missionendconditionmet` 85%, `newobject` 85%, `playermanager::getplayercount` 85%, `playermanager::getplayernum` 85%, `playermanager::playernumtovehicleid` 85%, `playermanager::vehicleidtoplayernum` 85%, `randomint` 85%, `redrop` 85%, `say` 85%, `schedule` 85%, `setpilotid` 85%, `setteam` 85%, `sqrt` 85%, `filewrite` 76%, `mercs::inscribeplayers` 76%, `addtoset` 47%, `deleteobject` 47%, `isshutdown` 47%, `round` 47%, `getdistance` 38%, `getnextobject` 38%, `getobjectid` 38%, `getobjectname` 38%, `mercs::round` 38%, `mercs::movemarker` 33%, `mercs::spawnbattlegroup` 33%, `plutosounds` 33%, `echo` 28%
- **sets:** `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::teamplay` 100%, `$mibountypercent` 85%, `$miingameplayers` 85%, `$mitargets` 85%, `$mitotalpay` 85%, `$mitransportpercent` 85%, `$mistateofmission` 80%, `$miplaceholder` 76%, `$miplayers` 76%, `$missionname` 76%, `$marker` 33%, `$mimaxdistance` 23%, `$mimindistance` 23%, `$mispawnpoint` 23%, `$playermarker` 23%, `$server::teamdamage` 23%

## Overrun (OV_)

19 scripts (community 19); median size 1209 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the authors' comments at the head of the file** (commonest): "0=N, 1=NE, 2=E, 3=SE, 4=S, 5=SW, 6=W, 7=NW" 18; "3 out of 4 drops to be north of the base." 18; "AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed." 18; "Drop zones. Set an entry to 0 to disable drops from that direction." 18
- **exec:** `multiplayerstdlib.cs` 100%, `ovstdlib.cs` 100%
- **defines:** `onmissionload` 100%, `onmissionstart` 100%, `<x>::structure::onattacked` 5%, `<x>::trigger::oncontact` 5%, `<x>::trigger::onenter` 5%, `player::onadd` 5%
- **calls:** `ovmissionload` 100%, `ovmissionstart` 100%, `cdaudiocycle` 94%, `titansounds` 26%, `plutosounds` 15%, `venussounds` 15%, `getobjectid` 10%, `getposition` 10%, `icesounds` 10%, `setposition` 10%, `desertsounds` 5%, `marssounds` 5%, `mercurysounds` 5%, `order` 5%, `playanimsequence` 5%, `player::onaddlog` 5%, `playsound` 5%, `randomint` 5%, `say` 5%, `temperatesounds` 5%, `windsounds` 5%
- **sets:** `$missionname` 100%, `$ovattackertech` 100%

## DED_ (MIB Multiplayer Campaign)

18 scripts (community 18); median size 38330 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "MIB Multiplayer Campaign" 18
- **scoreboard:** 100% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerStatus`, `getKills` (12); `getSquad`, `getPlayerStatus`, `getKills`, `getPlayerVehicle` (12)
- **the authors' comments at the head of the file** (commonest): "Allows the missions to cycle (defaulted to false for dedicated servers)" 18; "VERSION:       2.2" 18; "A precaution just in case the mission doesn't end (timer)" 9; "bump up AI by 7 - Slade" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 550%, `<x>::vehicle::onarrived` 100%, `checkforplayersdead` 100%, `enddropzonetimer` 100%, `getactiveplayers` 100%, `getplayerstatus` 100%, `getplayervehicle` 100%, `initscoreboard` 100%, `missionfailed` 100%, `missionsuccessful` 100%, `onmissionend` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `player::onremove` 100%, `setdefaultmissionoptions` 100%, `squad3` 100%, `startdropzonetimer` 100%, `startmessage` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `<x>::trigger::oncontact` 83%, `dropextracybrids` 83%, `randomcybveh` 83%, `basedestroyed` 66%
- **calls:** `addtoset` 100%, `antiteamkill` 100%, `cdaudiocycle` 100%, `checkforplayersdead` 100%, `deletefunctions` 100%, `deleteobject` 100%, `deletevariables` 100%, `enddropzonetimer` 100%, `flushconsolescheduler` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getobjectid` 100%, `getteam` 100%, `getterrainheight` 100%, `getvehiclename` 100%, `healobject` 100%, `isgroupdestroyed` 100%, `loadobject` 100%, `messagebox` 100%, `missionendconditionmet` 100%, `missionfailed` 100%, `missionsuccessful` 100%, `newobject` 100%, `order` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::playernumtovehicleid` 100%, `playermanager::vehicleidtoplayernum` 100%, `playsound` 100%, `randomint` 100%, `redrop` 100%, `reloadobject` 100%, `say` 100%, `schedule` 100%, `serverinitscoreboard` 100%, `setflybycamera` 100%, `setgameinfo` 100%, `setnavmarker` 100%, `setpilotid` 100%, `setposition` 100%, `setteam` 100%, `setvehicleradarvisible` 100%, `squad3` 100%, `startdropzonetimer` 100%
- **sets:** `$aihercs` 100%, `$currentactiveplayers` 100%, `$currentpath` 100%, `$cyclemissions` 100%, `$dropzonetime` 100%, `$dropzonetimer` 100%, `$globalwarningmsg` 100%, `$missionloaded` 100%, `$missionname` 100%, `$missionstarted` 100%, `$playersnotlate` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::maxplayers` 100%

## DUEL_

17 scripts (community 17); median size 1110 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the authors' comments at the head of the file** (commonest): "MODIFIED BY: :e: Drake" 16; "MODIFIED FOR: duelStdlib.cs" 16
- **exec:** `duelstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 117%, `onmissionend` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `vehicle::onadd` 100%, `vehicle::onattacked` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `vehicle::ontargeted` 100%, `<x>::trigger::oncontact` 52%, `<x>::trigger::onleave` 47%, `<x>::structure::onattacked` 29%, `<x>::structure::ondestroyed` 11%, `turret::onadd` 11%, `deathmatchtransport` 5%, `endthetrip` 5%, `explosion1` 5%, `explosion2` 5%, `explosion3` 5%, `explosion4` 5%, `player::onremove` 5%, `randomdeathstorm` 5%, `transporttobluebase` 5%, `transporttohomebase` 5%, `transporttomountain` 5%
- **calls:** `duel::onmissionend` 100%, `duel::onmissionload` 100%, `duel::onmissionstart` 100%, `duelplayer::onadd` 100%, `duelvehicle::onadd` 100%, `duelvehicle::onattacked` 100%, `duelvehicle::ondestroyed` 100%, `duelvehicle::onscan` 100%, `duelvehicle::ontargeted` 100%, `say` 23%, `playermanager::vehicleidtoplayernum` 17%, `titansounds` 17%, `zen::work` 17%, `getobjectid` 11%, `icesounds` 11%, `marssounds` 11%, `moonsounds` 11%, `playanimsequence` 11%, `randomint` 11%, `randomtransport` 11%, `schedule` 11%, `setteam` 11%, `temperatesounds` 11%, `zen::onenter` 11%, `blast` 5%, `cdaudiocycle` 5%, `damageobject` 5%, `deathmatchtransport` 5%, `desertsounds` 5%, `dropmeteor` 5%, `droppod` 5%, `duelplayer::onremove` 5%, `echo` 5%, `europasounds` 5%, `explosion1` 5%, `explosion2` 5%, `explosion3` 5%, `explosion4` 5%, `getteam` 5%, `healobject` 5%, `mercurysounds` 5%, `plutosounds` 5%, `randomdeathstorm` 5%, `setposition` 5%
- **sets:** `$server::hudmapviewoffsetx` 17%, `$server::hudmapviewoffsety` 17%, `$ammorate` 11%, `$healrate` 11%, `$padwaittime` 11%, `$zenwaittime` 11%

## H&S_ (Hide & Seek)

17 scripts (community 17); median size 6789 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Hide & Seek" 17
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to Hide & Seek (H&S)! Find other players & \" 16; "<F2>GAME TYPE:<F0>  Hide & Seek\n\n<F2>MISSION:<F0>  H&S_Mineshaft\n\nWelcome to Hide & Seek (H&S)! Find other players &" 3
- **the authors' comments at the head of the file** (commonest): "RANDOM QUOTE: "Please get out of here."" 2; "vehicle::onDestroyedLog(%destroyed, %destroyer);" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%, `booststdlib.cs` 5%
- **defines:** `<x>::trigger::onenter` 300%, `<x>::trigger::oncontact` 258%, `getplayerscore` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionitems` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `<x>::structure::onscan` 82%, `<x>::trigger::onleave` 52%, `<x>::turret::onadd` 35%, `<x>::structure::ondestroyed` 23%, `<x>::structure::onattacked` 17%, `godown` 11%, `goup` 11%, `deactivateturrets` 5%, `hover2` 5%, `jump` 5%, `structure::onscan` 5%, `trevorsclonevehicle` 5%
- **calls:** `allowcomponent` 100%, `antiteamkill` 100%, `cdaudiocycle` 100%, `getdeaths` 100%, `gethudname` 100%, `getkills` 100%, `getteam` 100%, `healobject` 100%, `playermanager::vehicleidtoplayernum` 100%, `say` 100%, `setgameinfo` 100%, `playermanager::getplayercount` 76%, `playermanager::getplayernum` 76%, `setvehicleradarvisible` 76%, `zen::onenter` 64%, `zen::work` 64%, `getobjectid` 47%, `marssounds` 47%, `setposition` 35%, `order` 29%, `schedule` 23%, `getposition` 17%, `playanimsequence` 17%, `titansounds` 17%, `godown` 11%, `goup` 11%, `icesounds` 11%, `plutosounds` 11%, `addtoset` 5%, `blast` 5%, `clonevehicle` 5%, `deactivateturrets` 5%, `desertsounds` 5%, `initglobalvars` 5%, `jump` 5%, `redrop` 5%, `setteam` 5%, `temperatesounds` 5%
- **sets:** `$deathpoints` 100%, `$killpoints` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$ammorate` 76%, `$healrate` 76%, `$padwaittime` 76%, `$zenwaittime` 76%, `$turret1` 23%, `$turret2` 23%, `$hercsatdoor1` 17%, `$boostpad1ready` 11%

## EDM_

16 scripts (community 16); median size 1111 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **exec:** `dmstdlib.cs` 100%, `elimination.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 168%, `<x>::trigger::oncontact` 100%, `onmissionload` 100%, `onmissionstart` 100%, `setdefaultmissionoptions` 100%, `<x>::trigger::onleave` 50%, `<x>::structure::onattacked` 37%, `<x>::structure::ondestroyed` 12%, `<x>::turret::onadd` 12%, `turret::onadd` 12%, `deathmatchtransport` 6%, `endthetrip` 6%, `explosion1` 6%, `explosion2` 6%, `explosion3` 6%, `explosion4` 6%, `randomdeathstorm` 6%, `structure::ondestroyed` 6%, `transporttobluebase` 6%, `transporttohomebase` 6%, `transporttomountain` 6%, `transporttopurplebase` 6%, `transporttoredbase` 6%, `transporttoyellowbase` 6%
- **calls:** `cdaudiocycle` 100%, `edmonmissionstart` 100%, `zen::work` 37%, `zen::onenter` 31%, `getobjectid` 25%, `say` 25%, `playanimsequence` 18%, `playermanager::vehicleidtoplayernum` 18%, `titansounds` 18%, `healobject` 12%, `icesounds` 12%, `marssounds` 12%, `moonsounds` 12%, `randomint` 12%, `randomtransport` 12%, `schedule` 12%, `setteam` 12%, `temperatesounds` 12%, `blast` 6%, `damageobject` 6%, `deathmatchtransport` 6%, `desertsounds` 6%, `dropmeteor` 6%, `droppod` 6%, `echo` 6%, `europasounds` 6%, `explosion1` 6%, `explosion2` 6%, `explosion3` 6%, `explosion4` 6%, `getteam` 6%, `mercurysounds` 6%, `order` 6%, `plutosounds` 6%, `randomdeathstorm` 6%, `setgameinfo` 6%, `setposition` 6%, `setshapevisibility` 6%, `strcat` 6%, `transporttobluebase` 6%, `transporttohomebase` 6%, `transporttomountain` 6%, `transporttopurplebase` 6%, `transporttoredbase` 6%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamplay` 100%, `$server::teamplay` 100%, `$server::allowteamblue` 93%, `$server::allowteampurple` 93%, `$server::allowteamred` 93%, `$server::allowteamyellow` 93%, `$ammorate` 31%, `$healrate` 31%, `$zenwaittime` 31%, `$padwaittime` 25%, `$server::hudmapviewoffsetx` 25%, `$server::hudmapviewoffsety` 25%

## AI_ (AI Training)

15 scripts (community 15); median size 8942 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "AI Training" 1
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to AI Rebellion! You can download this & other missions made by Gen. Raven [M.I.B.] in the \" 2; "Welcome to Koyote's Iron City Training!" 2
- **the authors' comments at the head of the file** (commonest): "VISIT:       STARSIEGENIGHTFALL.WORDPRESS.COM           =    =     =     =     =    =" 4; "001: MISSION NAME" 3; "MISSION .CS FILES                                     //" 3; "002: MISSION .CS FILES" 2
- **exec:** `multiplayerstdlib.cs` 100%, `dmstdlib.cs` 66%, `nfx-sound_strings.cs` 26%, `ai_cybritron_blue_world_rules.cs` 6%, `ai_cybritron_blue_world_scores.cs` 6%, `ai_cybritron_blue_world_systems.cs` 6%, `ai_cybritron_earth_arena_fireworks.cs` 6%, `ai_cybritron_earth_arena_rules.cs` 6%
- **defines:** `<x>::structure::onscan` 220%, `<x>::trigger::onenter` 140%, `<x>::trigger::oncontact` 133%, `onmissionstart` 120%, `onmissionload` 100%, `vehicle::ondestroyed` 100%, `player::onadd` 93%, `setdefaultmissionoptions` 93%, `vehicle::onadd` 93%, `player::onremove` 60%, `onmissionend` 40%, `<x>::structure::onattacked` 26%, `adjustimports` 26%, `cleaners` 26%, `dropnewvehicle` 26%, `endofgame` 26%, `getordinal` 26%, `getrandomai` 26%, `respawnvehicle` 26%, `savescores` 26%, `setdefaultmissionitems` 26%, `structure::ondestroyed` 26%, `vehicle::ontargeted` 26%, `music` 20%, `puttarget` 20%, `strike` 20%
- **calls:** `getobjectid` 100%, `say` 100%, `schedule` 100%, `cdaudiocycle` 93%, `getteam` 93%, `playermanager::vehicleidtoplayernum` 93%, `setposition` 93%, `setteam` 86%, `deleteobject` 73%, `gethudname` 73%, `setpilotid` 73%, `clonevehicle` 66%, `order` 66%, `playermanager::playernumtovehicleid` 60%, `randomint` 60%, `addtoset` 53%, `healobject` 46%, `marssounds` 46%, `getfancydeathmessage` 40%, `newobject` 40%, `setshapevisibility` 40%, `zen::onenter` 40%, `zen::work` 40%, `getname` 33%, `getposition` 33%, `playanimsequence` 33%, `redrop` 33%, `stralign` 33%, `vehicle::ondestroyedlog` 33%, `adjustimports` 26%, `allowcomponent` 26%, `allowvehicle` 26%, `allowweapon` 26%, `cleaners` 26%, `echo` 26%, `endofgame` 26%, `export` 26%, `fadeevent` 26%, `focusclient` 26%, `focusserver` 26%, `getcurrenttime` 26%, `getobjectname` 26%, `getordinal` 26%, `getrandomai` 26%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 93%, `$server::allowteamblue` 93%, `$server::allowteamplay` 93%, `$server::allowteampurple` 93%, `$server::allowteamred` 93%, `$server::allowteamyellow` 93%, `$server::teamplay` 93%, `$server::disableteamblue` 86%, `$server::disableteampurple` 86%, `$server::disableteamred` 86%, `$server::disableteamyellow` 86%, `$padwaittime` 46%, `$zenwaittime` 40%, `$arenas` 26%, `$check` 26%, `$healrate` 26%, `$maxlisting` 26%, `$maxpersonalbest` 26%, `$nameofthegame` 26%, `$server::teamdamage` 26%, `$starttime` 26%

## CNH_

14 scripts (community 14); median size 3524 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 21% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getTeam`, `getSquad`, `getPlayerScore`, `getKills`, `getDeaths`, `getSeizures` (3)
- **the maps' welcome line** (commonest): "<F1>Welcome to C&H! Check the Game Info tab for rules and scoring information." 3; "Welcome to Stonehenge. This map was made by *SLA* Ditto =DOE=. Capture Alpha or Bravo Base for Points, and use the snipe" 1
- **exec:** `multiplayerstdlib.cs` 100%, `cnhstdlib.cs` 78%
- **defines:** `<x>::trigger::onenter` 142%, `<x>::trigger::oncontact` 121%, `onmissionload` 100%, `onmissionstart` 100%, `setdefaultmissionoptions` 100%, `player::onadd` 42%, `vehicle::onadd` 28%, `<x>::trigger::onleave` 21%, `alphascore` 21%, `bravoscore` 21%, `charliescore` 21%, `deltascore` 21%, `echoscore` 21%, `getbases` 21%, `getplayerscore` 21%, `getseizures` 21%, `getteamscore` 21%, `givealphaturretstothisguy` 21%, `givebravoturretstothisguy` 21%, `givecharlieturretstothisguy` 21%, `givedeltaturretstothisguy` 21%, `giveechoturretstothisguy` 21%, `initscoreboard` 21%, `setdefaultmissionitems` 21%, `setrules` 21%, `vehicle::ondestroyed` 21%
- **calls:** `cdaudiocycle` 100%, `getobjectid` 78%, `say` 50%, `windsounds` 50%, `playermanager::vehicleidtoplayernum` 42%, `gethudname` 35%, `getteam` 35%, `schedule` 28%, `temperatesounds` 28%, `titansounds` 28%, `allowcomponent` 21%, `antiteamkill` 21%, `deletevariables` 21%, `getdeaths` 21%, `getfancydeathmessage` 21%, `getkills` 21%, `getteamdeaths` 21%, `getteamkills` 21%, `getteamnamefromteamid` 21%, `givealphaturretstothisguy` 21%, `givebravoturretstothisguy` 21%, `givecharlieturretstothisguy` 21%, `givedeltaturretstothisguy` 21%, `giveechoturretstothisguy` 21%, `initglobalvars` 21%, `isshutdown` 21%, `mercurysounds` 21%, `missionendconditionmet` 21%, `order` 21%, `player::onaddlog` 21%, `playermanager::getplayercount` 21%, `serverinitscoreboard` 21%, `setgameinfo` 21%, `setposition` 21%, `setrules` 21%, `setteam` 21%, `stormsounds` 21%, `zen::onenter` 21%, `zen::work` 21%, `getposition` 14%, `getterrainheight` 14%, `randomint` 14%, `redrop` 14%, `stralign` 14%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$nameofthegame` 42%, `$bailers` 28%, `$basepoints` 28%, `$deathpoints` 28%, `$killpoints` 28%, `$server::hudmapviewoffsetx` 28%, `$server::hudmapviewoffsety` 28%, `$zenammorate` 28%, `$zenhealrate` 28%, `$zenwaittime` 28%

## ION_ (DeathMatch)

13 scripts (community 13); median size 13500 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "DeathMatch" 13
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to Ion Cannon Deathmatch! You can fire your Ion Cannon by scanning vehicles or structures, or by spotting them w" 24; "<F2>GAME TYPE:<F0>  DeathMatch\n\n<F2>MISSION:<F0>  ION_Ancient_Temple\n\nWelcome to Ion Cannon Deathmatch! You can fire" 1
- **the authors' comments at the head of the file** (commonest): "Stealth Detection - Set to true & players with a "/" in front of their" 13; "will be detected when they join or leave the server." 13; "reset the boomkills" 10
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 146%, `<x>::structure::ondestroyed` 130%, `getplayerscore` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `player::onremove` 100%, `ready` 100%, `ready2` 100%, `setdefaultmissionoptions` 100%, `structure::onscan` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `vehicle::onspot` 100%, `<x>::trigger::oncontact` 84%, `<x>::trigger::onleave` 38%, `<x>::turret::onadd` 15%, `<x>::structure::onattacked` 7%, `endthetrip` 7%, `explosion1` 7%, `explosion2` 7%, `explosion3` 7%, `explosion4` 7%, `loop` 7%, `setalive` 7%
- **calls:** `antiteamkill` 100%, `cdaudiocycle` 100%, `droppod` 100%, `getcurrenttime` 100%, `getdeaths` 100%, `getdistance` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getkills` 100%, `getname` 100%, `getposition` 100%, `getteam` 100%, `messagebox` 100%, `playermanager::vehicleidtoplayernum` 100%, `playsound` 100%, `randomint` 100%, `say` 100%, `schedule` 100%, `setgameinfo` 100%, `sethudtimer` 100%, `stralign` 100%, `vehicle::ondestroyedlog` 100%, `playermanager::getplayercount` 92%, `playermanager::getplayernum` 92%, `desertsounds` 23%, `zen::onenter` 23%, `zen::work` 23%, `getobjectid` 15%, `mercurysounds` 15%, `order` 15%, `playanimsequence` 15%, `titansounds` 15%, `blast` 7%, `damagearea` 7%, `damageobject` 7%, `deleteobject` 7%, `explosion1` 7%, `explosion2` 7%, `explosion3` 7%, `explosion4` 7%, `getterrainheight` 7%, `getvehiclename` 7%, `healobject` 7%, `icesounds` 7%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$stealthdetect` 100%, `$ammorate` 23%, `$healrate` 23%, `$padwaittime` 23%, `$zenwaittime` 23%, `$server::hudmapviewoffsetx` 15%, `$server::hudmapviewoffsety` 15%

## SS_

12 scripts (community 12); median size 60349 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Starsiege: Who Wants To Be A Millionaire" 2, "HyperBall" 1, "Starsiege Chess" 1
- **scoreboard:** 58% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getTotalMoney`, `getWinnings`, `getLifeLines`, `getAudience`, `getClone`, `getFifty`, `getKills` (4); `getSquad` (2)
- **the maps' welcome line** (commonest): "Welcome to Starsiege: Who Wants To Be A Millionaire! Check the game info tab for the rules. You can download this & othe" 2; "<F2>GAME TYPE:<F0>  HyperBall\n\n<F2>MISSION:<F0>  SS_HyperBall\n\n<F2>CREATOR:<F0>  Com. Sentinal [M.I.B.]\n\nWelcome t" 1
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 566%, `<x>::trigger::oncontact` 350%, `<x>::structure::onscan` 241%, `<x>::trigger::onleave` 116%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 83%, `vehicle::ondestroyed` 75%, `initscoreboard` 58%, `onmissionend` 58%, `setdefaultmissionitems` 50%, `player::onremove` 41%, `abs` 33%, `round` 33%, `vehicle::onattacked` 33%, `adjustangle` 25%, `copyobject` 25%, `cos` 25%, `radtodeg` 25%, `sin` 25%, `<x>::structure::ondestroyed` 16%, `apoc125000` 16%, `basilisk8000` 16%, `deleteais` 16%
- **calls:** `say` 100%, `setposition` 100%, `cdaudiocycle` 91%, `gethudname` 83%, `healobject` 83%, `playermanager::vehicleidtoplayernum` 83%, `schedule` 83%, `randomint` 75%, `setgameinfo` 75%, `deletevariables` 66%, `getobjectid` 66%, `getteam` 66%, `playermanager::getplayercount` 66%, `playermanager::getplayernum` 66%, `serverinitscoreboard` 66%, `deleteobject` 58%, `flushconsolescheduler` 58%, `getposition` 58%, `playsound` 58%, `allowcomponent` 50%, `allowvehicle` 50%, `allowweapon` 50%, `playermanager::playernumtovehicleid` 50%, `reloadobject` 50%, `sethudtimer` 50%, `setteam` 50%, `getfancydeathmessage` 41%, `getname` 41%, `getterrainheight` 41%, `newobject` 41%, `order` 41%, `antiteamkill` 33%, `floor` 33%, `getdistance` 33%, `getobjectname` 33%, `isshutdown` 33%, `loadobject` 33%, `marssounds` 33%, `messagebox` 33%, `redrop` 33%, `storeobject` 33%, `temperatesounds` 33%, `vehicle::ondestroyedlog` 33%, `abs` 25%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamplay` 100%, `$server::teamplay` 100%, `$server::allowteamblue` 91%, `$server::allowteampurple` 91%, `$server::allowteamred` 91%, `$server::allowteamyellow` 91%, `$server::disableteamblue` 91%, `$server::disableteampurple` 91%, `$server::disableteamred` 91%, `$server::disableteamyellow` 91%, `$ammorate` 33%, `$healrate` 33%, `$padwaittime` 33%, `$zenwaittime` 33%, `$cos0` 25%, `$cos1` 25%, `$cos10` 25%, `$cos100` 25%, `$cos101` 25%, `$cos102` 25%

## Cybrids vs humans (CVH_)

11 scripts (community 11); median size 1822 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to Cybrid Vs. Human Team DeathMatch! Cybrids must be on blue team, Humans must be on yellow team. You can downlo" 3
- **the authors' comments at the head of the file** (commonest): "Cybrid vs Humans ... Cybrids must be blue, Humans must be yellow" 3; "From this line to the next line is the script needed for Cybrid Vs. Human" 3; "heres what I added -JR" 3
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%, `cvh_stdlib.cs` 63%
- **defines:** `onmissionload` 100%, `onmissionstart` 100%, `setdefaultmissionoptions` 100%, `structure::ondestroyed` 63%, `vehicle::onadd` 36%, `player::onadd` 27%, `setdefaultmissionitems` 27%, `<x>::structure::onscan` 9%, `movebluecity` 9%, `movecity` 9%, `movedpg` 9%, `movedpg2` 9%, `movedpg3` 9%, `movegens` 9%, `moveredcity` 9%, `movetriggers` 9%, `randomdeathstorm` 9%
- **calls:** `cdaudiocycle` 100%, `getobjectid` 63%, `playanimsequence` 63%, `setshapevisibility` 63%, `say` 45%, `getteam` 36%, `getvehicletechbase` 36%, `playermanager::vehicleidtoplayernum` 36%, `redrop` 36%, `setteam` 36%, `allowcomponent` 27%, `allowvehicle` 27%, `allowweapon` 27%, `icesounds` 27%, `schedule` 18%, `venussounds` 18%, `desertsounds` 9%, `dropmeteor` 9%, `europasounds` 9%, `getnextobject` 9%, `getposition` 9%, `getterrainheight` 9%, `mercurysounds` 9%, `meteorsounds` 9%, `moonsounds` 9%, `randomdeathstorm` 9%, `randomint` 9%, `setposition` 9%, `stormsounds` 9%, `temperatesounds` 9%, `titansounds` 9%, `windsounds` 9%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$server::hudmapviewoffsetx` 63%, `$server::hudmapviewoffsety` 63%, `$basex` 9%, `$basey` 9%, `$basez` 9%

## DF_

9 scripts (community 9); median size 5003 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 11% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getTeam2`, `getKills`, `getBuildingsDestroyed` (1)
- **the maps' welcome line** (commonest): "Welcome to the 'Nightmare'! This map is for EXPERTS and DANGERSEEKERS only!\n\n" 2; "Welcome!" 2
- **the authors' comments at the head of the file** (commonest): "by Dangerfreak" 2; "keine sensoren erlaubt" 2
- **exec:** `df_remotelib.cs` 100%, `multiplayerstdlib.cs` 100%, `dmstdlib.cs` 88%
- **defines:** `onmissionload` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 88%, `player::onadd` 77%, `setdefaultmissionitems` 77%, `onmissionstart` 66%, `vehicle::ondestroyed` 55%, `<x>::trigger::onenter` 44%, `vehicle::onattacked` 44%, `<x>::structure::onattacked` 33%, `<x>::trigger::oncontact` 33%, `interrupt` 33%, `vehicle::onscan` 33%, `<x>::structure::onscan` 22%, `endthetrip` 22%, `lost` 22%, `makeai` 22%, `abs` 11%, `ballhit` 11%, `clear` 11%, `countliveplayers` 11%, `countredai` 11%, `deleteall` 11%, `gameended` 11%, `getbuildingsdestroyed` 11%, `getkills` 11%
- **calls:** `setgameinfo` 100%, `say` 88%, `antistealth` 77%, `playermanager::vehicleidtoplayernum` 77%, `allowcomponent` 66%, `cdaudiocycle` 66%, `gethudname` 66%, `messagebox` 66%, `nocheapweapons` 66%, `schedule` 66%, `getobjectid` 55%, `getcurrenttime` 44%, `healobject` 44%, `setteam` 44%, `deleteobject` 33%, `fullheal` 33%, `getposition` 33%, `getteam` 33%, `interrupt` 33%, `newobject` 33%, `order` 33%, `playermanager::playernumtovehicleid` 33%, `randomint` 33%, `reloadobject` 33%, `setposition` 33%, `addtoambientsoundsource` 22%, `createambientsoundsource` 22%, `makeai` 22%, `playermanager::getplayercount` 22%, `playermanager::getplayernum` 22%, `randomtransport` 22%, `redrop` 22%, `sethudtimer` 22%, `setpilotid` 22%, `stormsounds` 22%, `strcat` 22%, `abs` 11%, `addtoset` 11%, `allowweapon` 11%, `ballhit` 11%, `clear` 11%, `clonevehicle` 11%, `countliveplayers` 11%, `countredai` 11%
- **sets:** `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$missionname` 88%, `$server::teamdamage` 55%, `$irq` 44%, `$enemies` 22%, `$server::hudmapviewoffsetx` 22%, `$server::hudmapviewoffsety` 22%, `$version` 22%, `$aidroppoint` 11%, `$aimade` 11%, `$ammorate` 11%, `$autoheal` 11%

## BOP_

8 scripts (community 8); median size 2023 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "<F1>Budda welcomes you." 1
- **exec:** `bopstdlib.cs` 100%, `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 762%, `<x>::trigger::onleave` 100%, `maponmissionstart` 100%, `setdefaultmissionoptions` 37%, `<x>::structure::onattacked` 25%, `randomdeathstorm` 12%
- **calls:** `warp::transv` 75%, `windsounds` 75%, `playermanager::vehicleidtoplayernum` 50%, `randomint` 25%, `say` 25%, `temperatesounds` 25%, `damageobject` 12%, `dropmeteor` 12%, `echo` 12%, `getcurrenttime` 12%, `getname` 12%, `getobjectid` 12%, `healobject` 12%, `metawarp` 12%, `playanimsequence` 12%, `randomdeathstorm` 12%, `reloadobject` 12%, `schedule` 12%, `sethudtimer` 12%, `strcat` 12%, `warp::trans` 12%
- **sets:** `$missionname` 100%, `$missionversion` 100%, `$server::allowdeathmatch` 37%, `$server::allowteamblue` 37%, `$server::allowteamplay` 37%, `$server::allowteampurple` 37%, `$server::allowteamred` 37%, `$server::allowteamyellow` 37%, `$server::disableteamblue` 37%, `$server::disableteampurple` 37%, `$server::disableteamred` 37%, `$server::disableteamyellow` 37%, `$server::teamplay` 37%, `$buddainterval` 12%, `$hercsatdoor1` 12%, `$hercsatdoor2` 12%, `$hercsatdoor3` 12%, `$hercsatdoor4` 12%, `$hercsatdoor5` 12%, `$hercsatdoor6` 12%, `$hercsatdoor7` 12%, `$hercsatdoor8` 12%

## H_ (MIB Multiplayer Campaign)

7 scripts (community 7); median size 31778 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "MIB Multiplayer Campaign" 6
- **scoreboard:** 85% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerStatus`, `getKills` (6); `getSquad`, `getPlayerStatus`, `getKills`, `getPlayerVehicle` (6)
- **the authors' comments at the head of the file** (commonest): "Allows the missions to cycle (defaulted to true)" 6
- **exec:** `dmstdlib.cs` 85%, `multiplayerstdlib.cs` 85%, `multiplayerstdlib` 14%
- **defines:** `<x>::trigger::onenter` 614%, `<x>::trigger::oncontact` 100%, `<x>::trigger::onleave` 100%, `checkforplayersdead` 100%, `missionfailed` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `<x>::vehicle::onarrived` 85%, `getactiveplayers` 85%, `getplayerstatus` 85%, `getplayervehicle` 85%, `initscoreboard` 85%, `missionsuccessful` 85%, `onmissionend` 85%, `squad3` 85%, `startmessage` 85%, `dropextracybrids` 71%, `randomcybveh` 71%, `structure::ondestroyed` 71%, `<x>::structure::ondestroyed` 57%, `basedestroyed` 57%
- **calls:** `addtoset` 100%, `cdaudiocycle` 100%, `checkforplayersdead` 100%, `console::enable` 100%, `flushconsolescheduler` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getobjectid` 100%, `getteam` 100%, `getterrainheight` 100%, `isgroupdestroyed` 100%, `messagebox` 100%, `missionendconditionmet` 100%, `missionfailed` 100%, `newobject` 100%, `order` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::playernumtovehicleid` 100%, `playermanager::vehicleidtoplayernum` 100%, `randomint` 100%, `reloadobject` 100%, `say` 100%, `schedule` 100%, `setgameinfo` 100%, `setnavmarker` 100%, `setpilotid` 100%, `setposition` 100%, `setteam` 100%, `antiteamkill` 85%, `deleteobject` 85%, `deletevariables` 85%, `droppod` 85%, `getvehiclename` 85%, `missionsuccessful` 85%, `playsound` 85%, `serverinitscoreboard` 85%, `setflybycamera` 85%, `setvehicleradarvisible` 85%, `squad3` 85%, `startmessage` 85%, `vehicle::ondestroyedlog` 85%, `dropextracybrids` 71%, `getposition` 71%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::mission` 100%, `$server::teamplay` 100%, `$aihercs` 85%, `$currentactiveplayers` 85%, `$currentpath` 85%, `$cyclemissions` 85%, `$missionloaded` 85%, `$missionstarted` 85%, `$navbravo` 85%, `$playersnotlate` 85%, `$server::maxplayers` 85%

## S&S_

7 scripts (community 7); median size 9762 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 100% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerScore`, `getHitsTaken`, `getKills`, `getDeaths`, `getHitsDealt` (7); `getTeam`, `getPlayerScore`, `getHitsTaken`, `getKills`, `getDeaths`, `getHitsDealt`, `getSquad` (7)
- **the maps' welcome line** (commonest): "Welcome to S&S " 7
- **the authors' comments at the head of the file** (commonest): "www.sunandshadows.com" 7
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::structure::ondestroyed` 300%, `<x>::structure::onscan` 185%, `<x>::trigger::onenter` 171%, `<x>::trigger::oncontact` 100%, `gethitsdealt` 100%, `gethitstaken` 100%, `getplayerscore` 100%, `getteamscore` 100%, `initscoreboard` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `setrules` 100%, `vehicle::onadd` 100%, `vehicle::onattacked` 100%, `<x>::vehicle::onadd` 85%, `<x>::vehicle::ondestroyed` 85%, `<x>::vehicle::onattacked` 57%, `<x>::trigger::onleave` 42%, `outerplanetsounds` 42%, `round` 42%, `<x>::vehicle::onscan` 28%, `randomdrop` 28%, `animatepower` 14%, `copyobject` 14%
- **calls:** `cdaudiocycle` 100%, `deletevariables` 100%, `getdeaths` 100%, `getkills` 100%, `getname` 100%, `getteam` 100%, `getteamdeaths` 100%, `getteamkills` 100%, `messagebox` 100%, `playermanager::vehicleidtoplayernum` 100%, `say` 100%, `serverinitscoreboard` 100%, `setgameinfo` 100%, `setrules` 100%, `setteam` 100%, `stralign` 100%, `damageobject` 85%, `getobjectid` 71%, `order` 71%, `addtoambientsoundsource` 57%, `createambientsoundsource` 57%, `healobject` 57%, `meteorsounds` 57%, `randomint` 57%, `setposition` 57%, `damagearea` 42%, `floor` 42%, `gethudname` 42%, `getterrainheight` 42%, `loadobject` 42%, `outerplanetsounds` 42%, `schedule` 42%, `storeobject` 42%, `deleteobject` 28%, `droppod` 28%, `echo` 28%, `fadeevent` 28%, `getposition` 28%, `getvehicletechbase` 28%, `isshutdown` 28%, `playsound` 28%, `randomdrop` 28%, `reloadobject` 28%, `setpilotid` 28%
- **sets:** `$deathpoints` 100%, `$killpoints` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::hudmapviewoffsetx` 100%, `$server::hudmapviewoffsety` 100%, `$server::teamdamage` 100%, `$server::teamplay` 100%, `$enableteamhittingpenalty` 28%, `$a` 14%, `$b` 14%, `$beamtrigger` 14%, `$c` 14%, `$dpn` 14%, `$itemwave` 14%, `$ksatbeam` 14%, `$lastksat` 14%

## C_ (MIB Multiplayer Campaign)

7 scripts (community 7); median size 31763 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "MIB Multiplayer Campaign" 6
- **scoreboard:** 85% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerStatus`, `getKills` (6); `getSquad`, `getPlayerStatus`, `getKills`, `getPlayerVehicle` (6)
- **the authors' comments at the head of the file** (commonest): "Allows the missions to cycle (defaulted to true)" 6
- **exec:** `dmstdlib.cs` 85%, `multiplayerstdlib.cs` 85%, `multiplayerstdlib` 14%
- **defines:** `<x>::trigger::onenter` 614%, `<x>::trigger::oncontact` 100%, `<x>::trigger::onleave` 100%, `checkforplayersdead` 100%, `missionfailed` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `<x>::vehicle::onarrived` 85%, `getactiveplayers` 85%, `getplayerstatus` 85%, `getplayervehicle` 85%, `initscoreboard` 85%, `missionsuccessful` 85%, `onmissionend` 85%, `squad3` 85%, `startmessage` 85%, `dropextracybrids` 71%, `randomcybveh` 71%, `structure::ondestroyed` 71%, `<x>::structure::ondestroyed` 57%, `basedestroyed` 57%
- **calls:** `addtoset` 100%, `cdaudiocycle` 100%, `checkforplayersdead` 100%, `console::enable` 100%, `flushconsolescheduler` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getobjectid` 100%, `getteam` 100%, `getterrainheight` 100%, `healobject` 100%, `isgroupdestroyed` 100%, `messagebox` 100%, `missionendconditionmet` 100%, `missionfailed` 100%, `newobject` 100%, `order` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::playernumtovehicleid` 100%, `playermanager::vehicleidtoplayernum` 100%, `randomint` 100%, `reloadobject` 100%, `say` 100%, `schedule` 100%, `setgameinfo` 100%, `setnavmarker` 100%, `setpilotid` 100%, `setposition` 100%, `setteam` 100%, `antiteamkill` 85%, `deleteobject` 85%, `deletevariables` 85%, `droppod` 85%, `getvehiclename` 85%, `missionsuccessful` 85%, `playsound` 85%, `serverinitscoreboard` 85%, `setflybycamera` 85%, `setvehicleradarvisible` 85%, `squad3` 85%, `startmessage` 85%, `vehicle::ondestroyedlog` 85%, `dropextracybrids` 71%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::mission` 100%, `$server::teamplay` 100%, `$aihercs` 85%, `$currentactiveplayers` 85%, `$currentpath` 85%, `$cyclemissions` 85%, `$missionloaded` 85%, `$missionstarted` 85%, `$navbravo` 85%, `$playersnotlate` 85%, `$server::maxplayers` 85%

## DUELS_

7 scripts (community 7); median size 5168 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to D.I! (script version 1.2)\n" 7
- **the authors' comments at the head of the file** (commonest): "$server::wonnet = true;" 7; "by D.I Juice" 7; "URL: Devastation-incorporated.cityslide.com" 5; "URL: starsiegekod.cjb.net" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 185%, `endthetrip` 100%, `interrupt` 100%, `onmissionload` 100%, `player::onadd` 100%, `setdefaultmissionitems` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 100%, `vehicle::onattacked` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `<x>::trigger::oncontact` 42%, `onmissionstart` 28%
- **calls:** `allowcomponent` 100%, `allowweapon` 100%, `cdaudiocycle` 100%, `gethudname` 100%, `healobject` 100%, `interrupt` 100%, `messagebox` 100%, `playermanager::vehicleidtoplayernum` 100%, `randomtransport` 100%, `reloadobject` 100%, `say` 100%, `schedule` 100%, `setgameinfo` 100%, `strcat` 100%, `preloadfile` 14%, `redrop` 14%, `venussounds` 14%, `zen::onenter` 14%, `zen::work` 14%
- **sets:** `$irq` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamdamage` 100%, `$server::teamplay` 100%, `$server::wonnet` 100%, `$time` 100%

## OVC_

6 scripts (community 6); median size 693 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the authors' comments at the head of the file** (commonest): "AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed." 6
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%, `ovcstdlib.cs` 100%, `defaultvehicles` 16%
- **defines:** `onmissionload` 100%, `onmissionstart` 100%, `<x>::structure::onattacked` 16%, `<x>::trigger::onenter` 16%, `<x>::trigger::onleave` 16%, `setdefaultmissionitems` 16%, `structure::ondestroyed` 16%
- **calls:** `cdaudiocycle` 100%, `ocvonmissionstart` 100%, `ovconmissionload` 100%, `getobjectid` 33%, `icesounds` 33%, `playanimsequence` 33%, `temperatesounds` 33%, `allowcomponent` 16%, `allowweapon` 16%, `healobject` 16%, `marssounds` 16%, `playermanager::vehicleidtoplayernum` 16%, `say` 16%, `setshapevisibility` 16%, `titansounds` 16%
- **sets:** `$missionname` 100%, `$numrocks` 100%, `$ovattackertech` 100%, `$ovconvoytech` 100%, `$rock1` 50%, `$rock2` 50%, `$rock3` 50%, `$server::hudmapviewoffsetx` 16%, `$server::hudmapviewoffsety` 16%

## OCC_

6 scripts (community 6); median size 21605 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 100% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: `getSquad`, `getPlayerScore`, `getKills`, `getDeaths` (6); `getTeam`, `getSquad`, `getPlayerScore`, `getKills`, `getDeaths`, `getOccKills`, `getOccPoints` (6)
- **the maps' welcome line** (commonest): "Welcome to " 6
- **the authors' comments at the head of the file** (commonest): "Ensure that occPoints and occKills stay with the player if they switch teams..." 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 366%, `<x>::structure::onscan` 266%, `<x>::trigger::oncontact` 100%, `<x>::trigger::onleave` 100%, `getadjkills` 100%, `getadjteamkills` 100%, `getocckills` 100%, `getoccpoints` 100%, `getplayerscore` 100%, `getteamocckills` 100%, `getteamscore` 100%, `getteamturretkills` 100%, `giveturretstothisguy` 100%, `initscoreboard` 100%, `maketurretsneutral` 100%, `neutralizefort` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `rejectvehicle` 100%, `setdefaultmissionoptions` 100%, `setrules` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `extendbridge` 66%, `movebridge` 66%
- **calls:** `antiteamkill` 100%, `cdaudiocycle` 100%, `deletevariables` 100%, `getadjkills` 100%, `getadjteamkills` 100%, `getdeaths` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getkills` 100%, `getobjectid` 100%, `getposition` 100%, `getteam` 100%, `getteamdeaths` 100%, `getteamkills` 100%, `getteamnamefromteamid` 100%, `giveturretstothisguy` 100%, `initglobalvars` 100%, `maketurretsneutral` 100%, `neutralizefort` 100%, `order` 100%, `playermanager::vehicleidtoplayernum` 100%, `rejectvehicle` 100%, `say` 100%, `schedule` 100%, `serverinitscoreboard` 100%, `setgameinfo` 100%, `setposition` 100%, `setrules` 100%, `setteam` 100%, `vehicle::ondestroyedlog` 100%, `extendbridge` 66%, `healobject` 66%, `moveit` 66%, `randomint` 66%, `retractbridge` 66%, `playermanager::getplayercount` 50%, `playermanager::getplayernum` 50%, `lowerbase` 33%, `playanimsequence` 33%, `raisepod` 33%, `temperatesounds` 33%, `titansounds` 33%, `venussounds` 33%, `zen::work` 33%
- **sets:** `$bluebonus` 100%, `$blueocckills` 100%, `$bluetk` 100%, `$deathpoints` 100%, `$fortowner` 100%, `$killpoints` 100%, `$missionname` 100%, `$occkillpoints` 100%, `$occpoints` 100%, `$padwaittime` 100%, `$redbonus` 100%, `$redocckills` 100%, `$redtk` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%

## EXP_ (DeathMatch)

6 scripts (community 6); median size 15023 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "DeathMatch" 6
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to Explosive DeathMatch! Check the game info tab for the rules. You can download EXP_Twilights_Hammer & other mi" 3; "Welcome to Explosive DeathMatch! Check the game info tab for the rules. You can download EXP_City_on_the_Edge & other mi" 2
- **the authors' comments at the head of the file** (commonest): "Stealth Detection - Set to true & players with a "/" in front of their" 5; "will be detected when they join or leave the server." 5
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 850%, `<x>::trigger::oncontact` 450%, `<x>::trigger::onleave` 366%, `<x>::structure::ondestroyed` 266%, `deathdelay` 100%, `deleteitall` 100%, `explode` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `player::onremove` 100%, `setdefaultmissionitems` 100%, `setdefaultmissionoptions` 100%, `setexplosives` 100%, `spawndelay` 100%, `structure::onscan` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `onmissionend` 83%, `<x>::structure::onadd` 16%, `dead` 16%, `meltdown` 16%
- **calls:** `allowweapon` 100%, `antiteamkill` 100%, `cdaudiocycle` 100%, `damagearea` 100%, `deleteobject` 100%, `getcurrenttime` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getposition` 100%, `getteam` 100%, `isshutdown` 100%, `newobject` 100%, `playanimsequence` 100%, `playermanager::playernumtovehicleid` 100%, `playermanager::vehicleidtoplayernum` 100%, `say` 100%, `schedule` 100%, `setexplosives` 100%, `setgameinfo` 100%, `sethudtimer` 100%, `setposition` 100%, `setshapevisibility` 100%, `vehicle::ondestroyedlog` 100%, `zen::onenter` 100%, `zen::work` 100%, `getname` 83%, `getterrainheight` 83%, `messagebox` 83%, `playermanager::getplayercount` 83%, `playermanager::getplayernum` 83%, `stralign` 83%, `marssounds` 33%, `blast` 16%, `clone` 16%, `dead` 16%, `desertsounds` 16%, `earthquakesounds` 16%, `healobject` 16%, `meltdown` 16%, `mercurysounds` 16%, `order` 16%, `temperatesounds` 16%, `titansounds` 16%
- **sets:** `$explosivessupply1` 100%, `$explosivessupply2` 100%, `$explosivessupply3` 100%, `$explosivessupply4` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$stealthdetect` 83%, `$explosivessupply5` 66%, `$ban` 16%, `$boom1` 16%, `$boom10` 16%, `$boom11` 16%

## SIEGE_

6 scripts (community 6); median size 3538 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to " 6
- **the authors' comments at the head of the file** (commonest): "HeavyHercs == 1 & 2, LightHercs == 3 & 4, Tanks == 5 & 6" 6; "Herc X/Y coordinates must be defined for where they respawn." 6; "DESIGNER:      Temujin" 5
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%, `siege.cs` 100%
- **defines:** `<x>::structure::ondestroyed` 100%, `lowerfields` 100%, `onmissionend` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `lower` 66%, `lower90` 66%, `lower45` 33%, `<x>::structure::onattacked` 16%, `lower135` 16%, `lower40` 16%, `lower50` 16%
- **calls:** `deletefunctions` 100%, `deleteobject` 100%, `deletevariables` 100%, `getobjectid` 100%, `getposition` 100%, `initglobalvars` 100%, `lowerfields` 100%, `playermanager::vehicleidtoplayernum` 100%, `say` 100%, `schedule` 100%, `setposition` 100%, `lower` 66%, `lower90` 66%, `marssounds` 66%, `lower45` 33%, `desertsounds` 16%, `europasounds` 16%, `flushconsolescheduler` 16%, `healobject` 16%, `lower135` 16%, `lower40` 16%, `lower50` 16%, `meteorsounds` 16%
- **sets:** `$herc1x` 100%, `$herc1y` 100%, `$herc2x` 100%, `$herc2y` 100%, `$herc3x` 100%, `$herc3y` 100%, `$herc4x` 100%, `$herc4y` 100%, `$herc5x` 100%, `$herc5y` 100%, `$herc6x` 100%, `$herc6y` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%

## FTAG_ (Flag Tag)

6 scripts (community 6); median size 9476 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Flag Tag" 6
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "<F2>GAME TYPE:<F0>  Flag Tag\n\n<F2>MISSION:<F0>  FTAG_Death_Platform\n\nWelcome to Flag Tag (FTAG)! After there is at l" 1; "<F2>GAME TYPE:<F0>  Flag Tag\n\n<F2>MISSION:<F0>  FTAG_Lunar_Crater\n\nWelcome to Flag Tag (FTAG)! After there is at lea" 1
- **the authors' comments at the head of the file** (commonest): "Stealth Detection - Set to true & players with a "/" in front of their" 2; "will be detected when they join or leave the server." 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 283%, `<x>::trigger::oncontact` 166%, `vehicle::ondestroyed` 116%, `getplayerscore` 100%, `onmissionend` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `player::onremove` 100%, `scoreflagholder` 100%, `setdefaultmissionitems` 100%, `setdefaultmissionoptions` 100%, `vehicle::onadd` 100%, `<x>::trigger::onleave` 16%, `animate` 16%, `calrocks` 16%, `dropmeteor` 16%, `droprock` 16%, `eruption` 16%, `firerock` 16%, `randomdeathstorm` 16%, `readyenergy` 16%, `storm` 16%, `strike` 16%, `strikerod` 16%, `unanimate` 16%
- **calls:** `allowvehicle` 100%, `allowweapon` 100%, `cdaudiocycle` 100%, `flushconsolescheduler` 100%, `getcurrenttime` 100%, `getdistance` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getobjectid` 100%, `healobject` 100%, `messagebox` 100%, `missionendconditionmet` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::vehicleidtoplayernum` 100%, `say` 100%, `schedule` 100%, `scoreflagholder` 100%, `setgameinfo` 100%, `sethudtimer` 100%, `setshapevisibility` 100%, `setvehiclespecialidentity` 100%, `vehicle::ondestroyedlog` 100%, `antiteamkill` 83%, `getteam` 83%, `randomint` 50%, `zen::onenter` 50%, `zen::work` 50%, `droppod` 33%, `getname` 33%, `getposition` 33%, `getterrainheight` 33%, `playsound` 33%, `setposition` 33%, `sqrt` 33%, `stralign` 33%, `temperatesounds` 33%, `animate` 16%, `calrocks` 16%, `damagearea` 16%, `damageobject` 16%, `dropmeteor` 16%, `echo` 16%, `eruption` 16%
- **sets:** `$centernav` 100%, `$flag` 100%, `$flagholder` 100%, `$gamestart` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$server::timelimit` 100%, `$starttime` 100%, `$triggeron` 100%, `$ammorate` 50%, `$healrate` 50%, `$padwaittime` 50%

## HUNT_

6 scripts (community 6); median size 2345 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **exec:** `hunterstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::oncontact` 166%, `<x>::trigger::onenter` 166%, `onmissionload` 100%, `setdefaultmissionoptions` 100%, `<x>::structure::onattacked` 83%, `<x>::turret::onadd` 33%, `<x>::structure::ondestroyed` 16%, `deathmatchtransport` 16%, `giveblueturretstothisguy` 16%, `giveredturretstothisguy` 16%, `giveturretstothisguy` 16%, `setnexus` 16%, `transporttobluebase` 16%, `transporttohomebase` 16%, `transporttomountain` 16%, `transporttopurplebase` 16%, `transporttoredbase` 16%, `transporttoyellowbase` 16%, `turret::onadd` 16%
- **calls:** `cdaudiocycle` 100%, `zen::work` 66%, `getteam` 33%, `order` 33%, `setteam` 33%, `temperatesounds` 33%, `titansounds` 33%, `zen::onenter` 33%, `damagearea` 16%, `deathmatchtransport` 16%, `echo` 16%, `flagstopoints` 16%, `getobjectid` 16%, `giveblueturretstothisguy` 16%, `giveredturretstothisguy` 16%, `giveturretstothisguy` 16%, `healobject` 16%, `icesounds` 16%, `isshutdown` 16%, `istimelimit` 16%, `playanimsequence` 16%, `plutosounds` 16%, `randomint` 16%, `randomtransport` 16%, `setgameinfo` 16%, `setposition` 16%, `timedifference` 16%, `transporttobluebase` 16%, `transporttohomebase` 16%, `transporttomountain` 16%, `transporttopurplebase` 16%, `transporttoredbase` 16%, `transporttoyellowbase` 16%
- **sets:** `$greedenabled` 100%, `$hoardenabled` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::teamplay` 100%, `$ammorate` 33%, `$healrate` 33%, `$padwaittime` 33%, `$server::disableteamblue` 33%, `$server::disableteampurple` 33%, `$server::disableteamred` 33%, `$server::disableteamyellow` 33%, `$zenwaittime` 33%, `$blastdamage` 16%, `$blastradius` 16%, `$lastvehicleonbluezen` 16%, `$lastvehicleonredzen` 16%

## MIB_ (Command Center)

6 scripts (community 6); median size 6453 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Command Center" 1
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to the M.I.B. Arena! You can download this & other missions made by Com. Sentinal [M.I.B.] in the \" 2; "Welcome to the M.I.B. Training Map! Choose different teams for different types of training. Yellow team is target practi" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::structure::onattacked` 483%, `<x>::trigger::onenter` 200%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `<x>::trigger::oncontact` 50%, `deathmatchtransport` 50%, `transporttobluebase` 50%, `transporttohomebase` 50%, `transporttomountain` 50%, `transporttopurplebase` 50%, `transporttoredbase` 50%, `transporttoyellowbase` 50%, `turret::onadd` 50%, `vehicle::onadd` 16%
- **calls:** `cdaudiocycle` 100%, `say` 100%, `setgameinfo` 66%, `deathmatchtransport` 50%, `echo` 50%, `getteam` 50%, `icesounds` 50%, `marssounds` 50%, `randomint` 50%, `randomtransport` 50%, `setposition` 50%, `setteam` 50%, `transporttobluebase` 50%, `transporttohomebase` 50%, `transporttomountain` 50%, `transporttopurplebase` 50%, `transporttoredbase` 50%, `transporttoyellowbase` 50%, `zen::work` 50%, `gethudname` 16%, `messagebox` 16%, `missionendconditionmet` 16%, `schedule` 16%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$blastdamage` 50%, `$blastradius` 50%, `$help` 16%, `$nameofthegame` 16%, `$server::mission` 16%, `$server::timelimit` 16%, `$shoot` 16%

## PB_ (Paintball)

6 scripts (community 6); median size 1894 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Paintball" 1
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to PB (PaintBall) City on the Edge. This mission was made by :e: PyRo. You can download this and other missions " 1; "Welcome to PB (PaintBall) Guardian Walkway this map by :e: PyRo. You can download this and other missions by :e: PyRo at" 1
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%, `pbstdlib.cs` 100%
- **defines:** `onmissionload` 100%, `onmissionstart` 100%, `setdefaultmissionoptions` 100%, `player::onadd` 83%, `structure::ondestroyed` 83%, `vehicle::onattacked` 16%
- **calls:** `cdaudiocycle` 100%, `marssounds` 100%, `getobjectid` 83%, `playanimsequence` 83%, `say` 83%, `setshapevisibility` 83%, `healobject` 16%, `setgameinfo` 16%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%

## GTDM_

5 scripts (community 5); median size 1482 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): none of them says
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "Welcome to gTDM_Arctic_Terror, a Ghosts Starsiege Expansion Multiplayer map. This map runs a custom terrian that" 2; "Welcome to gTDM_Crossroads, a Ghosts Starsiege Expansion Multiplayer map. This map runs a custom terrian that" 2
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 280%, `<x>::trigger::onleave` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `setdefaultmissionoptions` 100%, `deathsounds` 20%, `setvehiclepos` 20%
- **calls:** `cdaudiocycle` 100%, `player::onaddlog` 100%, `say` 100%, `earthquakesounds` 40%, `getobjectid` 40%, `marssounds` 40%, `playanimsequence` 40%, `addtoambientsoundsource` 20%, `createambientsoundsource` 20%, `deathsounds` 20%, `gethudname` 20%, `getposition` 20%, `healobject` 20%, `icesounds` 20%, `setposition` 20%, `setvehiclepos` 20%
- **sets:** `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamplay` 100%, `$server::teamplay` 100%, `$server::allowteamblue` 60%, `$server::allowteampurple` 60%, `$server::allowteamred` 60%, `$server::allowteamyellow` 60%, `$server::disableteamblue` 60%, `$server::disableteampurple` 60%, `$server::disableteamred` 60%, `$server::disableteamyellow` 60%, `$hercsatdoor1` 40%, `$hercsatdoor2` 20%, `$hercsatdoor3` 20%, `$hercsatdoor4` 20%, `$server::hudmapviewoffsetx` 20%, `$server::hudmapviewoffsety` 20%

## SPYDER_ (Spyder Mine DeathMatch)

5 scripts (community 5); median size 28740 bytes.

- **game type in the maps' own words** (`setGameInfo`, "GAME TYPE:"): "Spyder Mine DeathMatch" 5
- **scoreboard:** 0% define their own `initScoreBoard()` (the others take their library's); commonest player column layouts: none set
- **the maps' welcome line** (commonest): "<F2>GAME TYPE:<F0>  Spyder Mine DeathMatch\n\n<F2>MISSION:<F0>  SPYDER_City_on_the_Edge\n\nWelcome to Spyder Mine Deathm" 1; "<F2>GAME TYPE:<F0>  Spyder Mine DeathMatch\n\n<F2>MISSION:<F0>  SPYDER_First_World\n\nWelcome to Spyder Mine Deathmatch!" 1
- **the authors' comments at the head of the file** (commonest): "Stealth Detection - Set to true & players with a "/" in front of their" 5; "will be detected when they join or leave the server." 5; "reset the boomkills" 4
- **exec:** `dmstdlib.cs` 100%, `multiplayerstdlib.cs` 100%
- **defines:** `<x>::trigger::onenter` 920%, `<x>::trigger::onleave` 420%, `<x>::trigger::oncontact` 400%, `<x>::structure::ondestroyed` 300%, `deathdelay` 100%, `deleteitall` 100%, `deletemine` 100%, `deployspyder` 100%, `explodemine` 100%, `getplayerscore` 100%, `laymines` 100%, `onmissionend` 100%, `onmissionload` 100%, `onmissionstart` 100%, `player::onadd` 100%, `player::onremove` 100%, `repulse` 100%, `setdefaultmissionoptions` 100%, `spawndelay` 100%, `structure::onscan` 100%, `trigger::onenter` 100%, `vehicle::onadd` 100%, `vehicle::ondestroyed` 100%, `vehicle::onscan` 100%, `victimsurvived` 100%
- **calls:** `addtoset` 100%, `antiteamkill` 100%, `cdaudiocycle` 100%, `damagearea` 100%, `deleteitall` 100%, `deleteobject` 100%, `deployspyder` 100%, `explodemine` 100%, `getdeaths` 100%, `getdistance` 100%, `getfancydeathmessage` 100%, `gethudname` 100%, `getkills` 100%, `getname` 100%, `getobjectname` 100%, `getposition` 100%, `getteam` 100%, `getterrainheight` 100%, `getvehiclenavmarkerid` 100%, `isshutdown` 100%, `laymines` 100%, `messagebox` 100%, `newobject` 100%, `playanimsequence` 100%, `playermanager::getplayercount` 100%, `playermanager::getplayernum` 100%, `playermanager::vehicleidtoplayernum` 100%, `playsound` 100%, `randomint` 100%, `say` 100%, `schedule` 100%, `setgameinfo` 100%, `setposition` 100%, `setshapevisibility` 100%, `stralign` 100%, `vehicle::ondestroyedlog` 100%, `zen::onenter` 100%, `zen::work` 100%, `desertsounds` 20%, `marssounds` 20%, `mercurysounds` 20%, `temperatesounds` 20%, `titansounds` 20%
- **sets:** `$explosivessupply1` 100%, `$explosivessupply2` 100%, `$explosivessupply3` 100%, `$explosivessupply4` 100%, `$explosivessupply5` 100%, `$mines` 100%, `$missionname` 100%, `$server::allowdeathmatch` 100%, `$server::allowteamblue` 100%, `$server::allowteamplay` 100%, `$server::allowteampurple` 100%, `$server::allowteamred` 100%, `$server::allowteamyellow` 100%, `$server::disableteamblue` 100%, `$server::disableteampurple` 100%, `$server::disableteamred` 100%, `$server::disableteamyellow` 100%, `$server::teamplay` 100%, `$stealthdetect` 100%, `$boom1` 20%, `$boom10` 20%, `$boom11` 20%

