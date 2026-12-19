# How scripts build the text they give to `schedule()` and `eval()`

Counted from 26285 calls in Starsiege scripts (stock 1546, dynamix 2956, installs 266, community 21517). The rules behind the reading: `schedule` and `eval` take script text and
work the same, `schedule` only adds the seconds; `eval` runs the text at once in the caller, `schedule` later with no
function running, so a `%local` named inside scheduled text is empty then [R, 1.003r]; escape quotes inside the text with
backslashes; a call inside the text ends with `;`. A `$global` named inside is read when the text runs [R, 1.003r].
A call can show several forms at once. The unusual forms at the bottom of the table are the ones to test in the game.

| form | what it is | calls (stock / dynamix / installs / community) |
|---|---|---|
| plain | text with no variable in it | stock 961, dynamix 2003, installs 23, community 8355 |
| local inside the quotes | `"f(%v);"`: in `eval` text the local is the caller's; in `schedule` text it is empty when the text runs [R, 1.003r] | stock 2, community 485 |
| global inside the quotes | `"f($g);"`: the global is named in the text | stock 368, dynamix 527, installs 148, community 3383 |
| local concatenated | `"f(" @ %v @ ");"` | stock 121, dynamix 181, installs 197, community 9421 |
| global concatenated | `"f(" @ $g @ ");"`: the global's value at the time of the call is pasted in | stock 68, dynamix 172, installs 7, community 450 |
| built with strcat | `strcat("f(", %v, ");")` | stock 7, dynamix 16, installs 2, community 61 |
| text held in a variable | `schedule(%text, 5)`: the text was built elsewhere | stock 44, dynamix 83, installs 10, community 564 |
| escaped quotes \" | one layer of text inside the text | stock 430, dynamix 744, installs 84, community 4872 |
| doubly escaped quotes \\\" | two layers | community 3 |
| single quotes around an inner string | `"say(0,4,'x.wav');"` | community 57 |
| schedule/eval/remoteEval inside the text | nested script text | community 10 |
| same local both inside the quotes and concatenated | two ways of passing one value in one text | community 8 |
| same global both inside the quotes and concatenated | one read now, one read later | 0 |
| text does not end with ; or } | a call inside the text needs its own `;` | installs 2, community 5 |
| no seconds given | `schedule("f();");`, below the 2-3 arguments `schedule` takes (`command-index.md`); not known: what the engine does with it | stock 1, dynamix 2 |

## Locals and globals: inside the quotes or concatenated

How the scripts write `$globalVars` and `%localVars` in relation to concatenation.

**In script text: the first argument of `schedule` and `eval`**

| | named inside the quotes | concatenated with `@` or `strcat` |
|---|---|---|
| `%local` | stock 2, community 485 | stock 121, dynamix 181, installs 197, community 9421 |
| `$global` | stock 368, dynamix 527, installs 148, community 3383 | stock 68, dynamix 172, installs 7, community 450 |

**In ordinary text: `say`, `echo`, `messageBox`, `setHudTimer`, `setGameInfo`**

| | named inside the quotes | concatenated with `@` or `strcat` |
|---|---|---|
| `%local` | stock 22, dynamix 22, installs 9, community 86 | stock 62, dynamix 282, installs 287, community 18507 |
| `$global` | installs 4, community 31 | stock 119, dynamix 359, installs 27, community 2658 |

What the counts show:
- **Script text:** Dynamix names a `$global` inside the quotes (the text is script; the global is read when the text runs) and
  concatenates a `%local` (its value is pasted in when the line runs). The M.I.B. tutorial states the same habit: "Concatenation
  is only necessary with local variables". The exceptions are few and are the things to test: a local left inside the quotes
  (two stock calls: `ca3.cs` `"order($cybrid.guard, Attack, %who);"`, `CE3.cs` `"initArtAttack(%this);"`; in scheduled text
  such a local is empty when the text runs [R, 1.003r]), and a global concatenated, which stock does to paste the value it has *now* (an object id:
  `"order(" @ $adjudicator1 @ ", Attack, pick(playerSquad) );"`) or to build a name (`Terrain:: @ $terrainTypes[%ti, type] @ "::create();"`).
- **Ordinary text:** both kinds are concatenated to show their value. A name inside the quotes there is just text: stock
  `Starsiege_Football.cs` traces with `echo("function vehicle::onAdd(%vehicleId)")`, and a community script labels its values
  with `echo("%numAI, %maxAI, $maxAI, %playerCount = " @ %numAI @ " " @ %maxAI @ " " @ $maxAI @ " " @ %playerCount)`.
- **A third form** (Gen. Raven, Console Stuff): the `@` itself inside the scheduled text, `schedule("say(0,0,\"<f3>Bunny: \" @ $text);",6);`,
  so the global is joined on when the text runs.


## Examples

### plain
- [stock] campaign/Human/HA4.cs:252
  `schedule("droneStart();", 30.0)`
- [stock] campaign/Human/HA4.cs:271
  `schedule("distanceChecks();", 2)`
- [community] Nova_NetLib.cs:685
  `eval("\x72\x65\x6d\x6f\x74\x65\x45\x76\x61\x6c\x28\x32\x30\x34\x38\x2c\x20\x6d\x6f\x64\x6c\x6f\x61" @ "\x64\x65\x72\x3a\x3a\x63\x6c\x69\x65\x6e\x74\x48\x61\x6e\x64\x73\x68\x61\x6b\x65\x5f\x43\x..)`
- [community] Nova_NetLib.cs:675
  `eval("\x72\x65\x6d\x6f\x74\x65\x45\x76\x61\x6c\x28\x32\x30\x34\x38\x2c\x20\x6d\x6f\x64\x6c\x6f\x61" @ "\x64\x65\x72\x3a\x3a\x63\x6c\x69\x65\x6e\x74\x48\x61\x6e\x64\x73\x68\x61\x6b\x65\x5f\x43\x..)`

### local inside the quotes
- [stock] campaign/Cybrid (Advanced)/CE3.cs:481
  `schedule("initArtAttack(%this);", 2)`
- [stock] campaign/Cybrid (Advanced)/ca3.cs:284
  `schedule("order($cybrid.guard, Attack, %who);",3.0)`
- [community] cdMusic.cs:51
  `eval("return %var" @ %vC @ ";")`
- [community] RocksServerAdmin.cs:573
  `eval("$ascii[%i] = \"\\x" @ $hex[%hi] @ $hex[%lo] @ "\";")`
- [community] Nova_NetLib.cs:1593
  `eval("IDNET_TAG_STRING_SHORT = %shortTagID, %shortTagString;")`

### global inside the quotes
- [stock] campaign/Human/HA4.cs:455
  `schedule("order($imp1, attack, playerSquad);", 1)`
- [stock] campaign/Human/HA4.cs:463
  `schedule("order($imp1, attack, playerSquad);", 1)`
- [community] RocksServerAdmin.cs:573
  `eval("$ascii[%i] = \"\\x" @ $hex[%hi] @ $hex[%lo] @ "\";")`
- [community] Nova_NetLib.cs:2722
  `eval("IDVEH_NET_IDENTITY = $arg[0], %identityTagString;")`
- [community] CDInterface.cs:208
  `Eval("function Catagory"@%i@"List::onAction(){Eval($CDMenu::ButtonScript["@%i@",GetCDItemNumber("@%i@")]);}")`

### local concatenated
- [stock] missionStdLib.cs:887
  `eval(strcat($ScoreBoard::PlayerColumnFunction[%column], "(", %playerNum, ");"))`
- [stock] newMission.cs:130
  `eval(Terrain:: @ %world @ "::createGridFile();")`
- [installs] editor.cs:715
  `eval("Terrain::" @ %world @ "::setTypes();")`
- [community] cdMusic.cs:51
  `eval("return %var" @ %vC @ ";")`
- [community] arrayFunctions.cs:37 (:e: Drake)
  `eval("$" @ %array @ "[0] = \"\";")`

### global concatenated
- [stock] missionStdLib.cs:887
  `eval(strcat($ScoreBoard::PlayerColumnFunction[%column], "(", %playerNum, ");"))`
- [stock] newMission.cs:132
  `eval(Terrain:: @ $terrainTypes[%ti, type] @ "::create();")`
- [installs] editor.cs:728
  `eval(Terrain:: @ $terrainTypes[%tt, type] @ "::create(" @ $ME::terrainSeed @ ");")`
- [community] RocksServerAdmin.cs:573
  `eval("$ascii[%i] = \"\\x" @ $hex[%hi] @ $hex[%lo] @ "\";")`
- [community] github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_Lib.cs:404
  `eval("function player::onAdd::" @ $zzmodfile[0] @ "(){}")`

### built with strcat
- [stock] missionStdLib.cs:887
  `eval(strcat($ScoreBoard::PlayerColumnFunction[%column], "(", %playerNum, ");"))`
- [stock] multiplayerStdLib.cs:131
  `schedule(strcat("fadeEvent(", %playerNum, ",in, 1.0, 1.0, 1.0, 1.0);"), 1.2)`
- [dynamix] STARSIEG/SCRIPTS/MISSIONS.CS:241
  `eval(strcat($ScoreBoard::PlayerColumnFunction[%column], "(", %playerNum, ");"))`
- [dynamix] STARSIEG/SCRIPTS/MISSIONS.CS:463
  `eval(strcat($ScoreBoard::PlayerColumnFunction[%column], "(", %playerNum, ");"))`
- [community] missionStdLib.cs:77
  `eval(strcat($ScoreBoard::PlayerColumnFunction[%column], "(", %playerNum, ");"))`

### text held in a variable
- [stock] Server.cs:67
  `eval($Gui::OnErrScreen)`
- [stock] editor.cs:104
  `eval(%func)`
- [community] Server_IAI.cs:267
  `eval(%cmd)`
- [community] Server.cs:47
  `eval($Gui::OnErrScreen)`

### escaped quotes \"
- [stock] campaign/Human/HA4.cs:274
  `schedule("artTalks( *IDSTR_GEN_AR11, \"GEN_1ARB01.WAV\");", 15)`
- [stock] campaign/Human/HA4.cs:390
  `schedule("imp1Talks( *IDSTR_GEN_ICC3, \"GEN_ICCA03.WAV\" );", randomInt(3,10))`
- [community] arrayFunctions.cs:37 (:e: Drake)
  `eval("$" @ %array @ "[0] = \"\";")`
- [community] RocksServerAdmin.cs:573
  `eval("$ascii[%i] = \"\\x" @ $hex[%hi] @ $hex[%lo] @ "\";")`
- [community] ClientScript.cs:493
  `eval("%tmp3=\"\\x"@strcat(%tmp1,%tmp2)@"\";")`

### doubly escaped quotes \\\"
- [community] GLUtil.cs:241
  `eval(%write@"\\\";\");")`
- [community] RC_Rampage.cs:1814 (Gen. Raven [M.I.B.])
  `schedule("say(0,2,\"<f5>Shut down your vehicle, scan an RC car, or scan the \\\"Fire Weapon\\\" ball to fire your RC vehicle's weapon. Be sure to aim your RC vehicle directly at its target before f..)`

### single quotes around an inner string
- [community] Nova_NetLib.cs:1243
  `eval(%tagName @ "=" @ %tagID @ ",'" @ %resource @ "';")`
- [community] Nova_NetLib.cs:1200
  `eval(%tagName @ "=" @ %tagID @ ",'" @ %resource @ "';")`
- [community] github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:1208
  `eval(%tagName @ "=" @ %tagID @ ",'" @ %resource @ "';")`

### schedule/eval/remoteEval inside the text
- [community] CDInterface.cs:208
  `Eval("function Catagory"@%i@"List::onAction(){Eval($CDMenu::ButtonScript["@%i@",GetCDItemNumber("@%i@")]);}")`
- [community] Nova_OpenGL.cs:68
  `schedule("eval($Opengl::UpscaleProfile[$pref::GWC::SIM_FS_WIDTH, $pref::GWC::SIM_FS_HEIGHT]);",0)`
- [community] Nova_NetLib.cs:3576
  `schedule("remoteEval(2048, modloader::transferServerFile,\"" @ %fullPath @ "\",'" @ %sha @ "','" @ $zzclientToken @ "');",0.1)`
- [community] github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:736
  `schedule("remoteEval(2048, modloader::transferServerFile," @ %file @ "," @ %sha @ ");",0.1)`

### same local both inside the quotes and concatenated
- [community] RocksServerAdmin.cs:577
  `eval("$upper[%i] = \"\\x" @ 41+%i @ "\";")`
- [community] RocksServerAdmin.cs:631
  `eval("$upper[%i] = \"\\x" @ 41+%i @ "\";")`

### text does not end with ; or }
- [community] Nova_NetLib.cs:685
  `eval("\x72\x65\x6d\x6f\x74\x65\x45\x76\x61\x6c\x28\x32\x30\x34\x38\x2c\x20\x6d\x6f\x64\x6c\x6f\x61" @ "\x64\x65\x72\x3a\x3a\x63\x6c\x69\x65\x6e\x74\x48\x61\x6e\x64\x73\x68\x61\x6b\x65\x5f\x43\x..)`
- [community] Nova_NetLib.cs:675
  `eval("\x72\x65\x6d\x6f\x74\x65\x45\x76\x61\x6c\x28\x32\x30\x34\x38\x2c\x20\x6d\x6f\x64\x6c\x6f\x61" @ "\x64\x65\x72\x3a\x3a\x63\x6c\x69\x65\x6e\x74\x48\x61\x6e\x64\x73\x68\x61\x6b\x65\x5f\x43\x..)`
- [community] github/PlagueDog_memstar/NOVA_CLIENT_PACKER/Nova_NetLib_OLD.cs:78
  `eval("\x72\x65\x6d\x6f\x74\x65\x45\x76\x61\x6c\x28\x32\x30\x34\x38\x2c\x20\x6d\x6f\x64\x6c\x6f\x61" @ "\x64\x65\x72\x3a\x3a\x63\x6c\x69\x65\x6e\x74\x48\x61\x6e\x64\x73\x68\x61\x6b\x65\x5f\x43\x..)`

### no seconds given
- [stock] campaign/Cybrid (Advanced)/cd3.cs:279
  `schedule("checkWin();")`

