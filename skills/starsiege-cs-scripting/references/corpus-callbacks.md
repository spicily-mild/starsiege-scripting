# Callbacks the scripts define

Counted from 4747 Starsiege scripts (stock 293, dynamix 782, installs 364, community 3308): **stock** are the scripts shipped with the game, **dynamix** the scripts of Dynamix's other discs (the betas, the German and French discs), **installs** scripts found in players' installs that are not stock, **community** the rest.
Per event: scripts defining it (stock / dynamix / installs / community),
how many definitions are bound to an object name or script class (`X::vehicle::onDestroyed`) and how many are the
general handler, the parameter lists scripts write (the names are free; the order is what matters), and the
commonest prefixes. An event in the last table is defined by scripts but is not in the checker's list of events the engine fires.
Stock library helpers, which the stock scripts call and the engine does not fire: `player::onAddLog()`, `player::onRemoveLog()`, `vehicle::onDestroyedLog()`.

## Events the engine fires (as the checker knows them)

### trigger::onEnter
- scripts: stock 18, dynamix 55, installs 12, community 748; definitions: 3526 (3476 bound to a name or class, 50 general)
- parameters: `(%this,%object)` 2370; `(%this,%vehicleid)` 743; `(%trigger,%vehicleid)` 229; `(%this,%who)` 65; `(%t,%v)` 36
- commonest prefixes: `ZenHeal` 170, `ZenAmmo` 170, `ZenAll` 151, `checkpoint1` 66, `checkpoint2` 66, `finishline` 66, `pitroad` 61, `exitpitroad` 61 ... 881 more

### trigger::onContact
- scripts: stock 12, dynamix 38, installs 12, community 497; definitions: 1922 (1895 bound to a name or class, 27 general)
- parameters: `(%this,%object)` 1676; `(%trigger,%vehicleid)` 109; `(%this,%vehicleid)` 43; `(%this,%who)` 16; `(%v,%object)` 15
- commonest prefixes: `ZenHeal` 172, `ZenAmmo` 172, `ZenAll` 144, `ZenTransporter` 58, `ZenTransporter2` 55, `ZenTransporter3` 35, `race` 32, `ZenTransporter4` 31 ... 359 more

### onMissionStart
- scripts: stock 62, dynamix 128, installs 14, community 1330; definitions: 1554 (0 bound to a name or class, 1554 general)
- parameters: `()` 1513; `(%playernum)` 29; `(%this)` 12

### structure::onDestroyed
- scripts: stock 38, dynamix 67, installs 11, community 416; definitions: 1444 (1109 bound to a name or class, 335 general)
- parameters: `(%this,%who)` 667; `(%destroyed,%destroyer)` 310; `(%this,%attackerid)` 149; `(%this,%destroyer)` 77; `(%this,%vehicleid)` 66
- commonest prefixes: `yellowGen1` 31, `yellowGen2` 31, `redHQ` 31, `yellowHQ` 31, `redGen1` 30, `redGen2` 30, `yellowGen3` 30, `yellowGen4` 30 ... 370 more

### setDefaultMissionOptions
- scripts: stock 39, dynamix 68, installs 15, community 1281; definitions: 1404 (0 bound to a name or class, 1404 general)
- parameters: `()` 1404

### onMissionLoad
- scripts: stock 27, dynamix 9, installs 14, community 1268; definitions: 1326 (0 bound to a name or class, 1326 general)
- parameters: `()` 1326

### player::onAdd
- scripts: stock 52, dynamix 116, installs 11, community 1086; definitions: 1272 (1 bound to a name or class, 1271 general)
- parameters: `(%this)` 753; `(%player)` 376; `(%playerid)` 62; `(%playernum)` 43; `(%who)` 22
- commonest prefixes: `wilzuun` 1

### vehicle::onDestroyed
- scripts: stock 45, dynamix 114, installs 11, community 654; definitions: 1253 (479 bound to a name or class, 774 general)
- parameters: `(%destroyed,%destroyer)` 540; `(%this,%who)` 392; `(%this,%destroyer)` 94; `(%destroyee,%destroyer)` 56; `()` 54
- commonest prefixes: `cybrid` 15, `flyer` 14, `transport` 14, `technician` 14, `Cybrid` 12, `imp` 12, `a` 11, `b` 11 ... 148 more

### structure::onScan
- scripts: stock 7, dynamix 21, installs 2, community 284; definitions: 1107 (1014 bound to a name or class, 93 general)
- parameters: `(%scanned,%scanner)` 523; `(%this,%vehicleid)` 243; `(%this,%scanner)` 76; `(%scanned,%scanner,%string)` 36; `(%this,%object,%string)` 35
- commonest prefixes: `vehicles` 28, `turrets` 28, `items` 28, `buyveh` 28, `buyturret` 28, `buyitem` 27, `missionSelect` 13, `Abandoned` 10 ... 497 more

### vehicle::onAdd
- scripts: stock 37, dynamix 77, installs 14, community 788; definitions: 941 (18 bound to a name or class, 923 general)
- parameters: `(%vehicleid)` 423; `(%this)` 389; `(%vehicle)` 77; `(%v)` 24; `(%what)` 19
- commonest prefixes: `glitchchicken` 4, `glitchdogpile` 4, `harabec` 2, `wilzuun` 2, `bolo` 1, `police` 1, `redHeal` 1, `yellowHeal` 1 ... 2 more

### trigger::onLeave
- scripts: stock 6, dynamix 19, installs 2, community 237; definitions: 695 (653 bound to a name or class, 42 general)
- parameters: `(%this,%object)` 355; `(%this,%vehicleid)` 257; `(%trigger,%vehicleid)` 43; `(%t,%v)` 10; `(%trigger,%vehicle)` 8
- commonest prefixes: `door1` 40, `door2` 33, `BombZen` 28, `Door1` 27, `BombHeal` 27, `BombAmmo` 27, `ZenAll` 20, `explosives` 20 ... 169 more

### vehicle::onAttacked
- scripts: stock 32, dynamix 70, installs 2, community 311; definitions: 598 (260 bound to a name or class, 338 general)
- parameters: `(%attacked,%attacker)` 236; `(%this,%who)` 188; `(%this,%attacker)` 53; `(%v,%w)` 43; `(%attackee,%attacker)` 28
- commonest prefixes: `cybrid` 12, `flyer` 11, `guard` 10, `convoy` 8, `transport` 8, `patrol` 8, `nexus` 7, `human` 6 ... 100 more

### structure::onAttacked
- scripts: stock 15, dynamix 28, installs 2, community 178; definitions: 470 (422 bound to a name or class, 48 general)
- parameters: `(%this,%attacker)` 172; `(%attacked,%attacker)` 117; `(%this,%who)` 62; `(%this,%object)` 27; `(%target,%attacker)` 22
- commonest prefixes: `Frosty` 18, `ball1` 17, `ball2` 17, `ball3` 17, `ball4` 17, `Buddha` 16, `missionSelect` 13, `power` 12 ... 192 more

### vehicle::onScan
- scripts: stock 3, dynamix 11, installs 2, community 326; definitions: 366 (13 bound to a name or class, 353 general)
- parameters: `(%scanned,%scanner)` 281; `(%scanned,%scanner,%string)` 31; `(%this,%object,%string)` 19; `(%this,%scanner)` 14; `(%scannee,%scanner)` 6
- commonest prefixes: `caravan` 5, `flyer` 2, `AI_HarabecWeathers_01` 1, `AI_CaanonWeathers_01` 1, `redHeal` 1, `yellowHeal` 1, `barkeep` 1, `gorgon` 1

### player::onRemove
- scripts: stock 4, dynamix 13, installs 4, community 335; definitions: 357 (1 bound to a name or class, 356 general)
- parameters: `(%player)` 239; `(%playerid)` 60; `(%this)` 37; `(%playernum)` 12; `()` 5
- commonest prefixes: `wilzuun` 1

### camera::waypointN (waypoint1, waypoint2, ...)
- scripts: stock 14, dynamix 21, community 7; definitions: 296 (296 bound to a name or class, 0 general)
- parameters: `(%this)` 213; `()` 83
- commonest prefixes: `path1` 59, `path3` 55, `path2` 46, `path4` 43, `path5` 27, `path6` 14, `cameraPathRep1` 12, `path7` 9 ... 8 more

### vehicle::onArrived
- scripts: stock 18, dynamix 48, community 102; definitions: 284 (211 bound to a name or class, 73 general)
- parameters: `(%this,%where)` 106; `(%who,%where)` 88; `(%vehicleid,%where)` 72; `()` 13; `(%vehicle,%where)` 4
- commonest prefixes: `transport` 14, `technician` 14, `drone` 11, `flyer` 9, `squad4Herc1` 7, `squad4Herc2` 7, `squad4Herc3` 7, `squad4Herc4` 7 ... 66 more

### setDefaultMissionItems
- scripts: stock 5, dynamix 2, installs 4, community 227; definitions: 238 (0 bound to a name or class, 238 general)
- parameters: `()` 238

### onMissionEnd
- scripts: stock 1, dynamix 9, installs 2, community 205; definitions: 217 (0 bound to a name or class, 217 general)
- parameters: `()` 217

### vehicle::onMessage
- scripts: stock 10, dynamix 22, installs 2, community 132; definitions: 175 (15 bound to a name or class, 160 general)
- parameters: `(%this,%message,%_1,%_2,%_3,%_4,%_5,%_6,%_7,%_8,%_9)` 104; `(%destroyer,%message,%target)` 28; `(%this,%message)` 19; `(%this,%message,%a,%b,%c,%d,%e,%f,%g,%h,%i)` 9; `(%this,%msg)` 7
- commonest prefixes: `impPatrol1` 3, `impPatrol2` 3, `impPatrol3` 2, `impPatrol4` 2, `impPatrol5` 2, `AIherc` 1, `Artillery` 1, `artTwo` 1

### turret::onAdd
- scripts: stock 4, dynamix 13, installs 2, community 52; definitions: 108 (64 bound to a name or class, 44 general)
- parameters: `(%this)` 108
- commonest prefixes: `tur1` 23, `tur2` 23, `redturret` 4, `purpleturret` 4, `yellowturret` 4, `blueturret` 4, `tur3` 2

### trigger::onAdd
- scripts: stock 2, dynamix 8, community 14; definitions: 107 (107 bound to a name or class, 0 general)
- parameters: `(%this)` 98; `(%this,%object)` 9
- commonest prefixes: `blueFlagTrigger` 18, `purpleFlagTrigger` 18, `yellowFlagTrigger` 17, `redFlagTrigger` 17, `vanishTrigger1` 9, `vanishTrigger2` 9, `vanishTrigger3` 9, `teleportTrigger` 9 ... 1 more

### vehicle::onTargeted
- scripts: stock 6, dynamix 19, installs 2, community 61; definitions: 93 (19 bound to a name or class, 74 general)
- parameters: `(%targeted,%targeter)` 45; `(%target,%vehicleid)` 17; `(%this,%who)` 13; `(%target,%targetter)` 8; `(%targd,%targr)` 4
- commonest prefixes: `nexus` 4, `a` 4, `BadAssHerc1` 3, `cybrids` 3, `alli` 3, `drone1` 1, `artillery` 1

### onSPClientInit
- scripts: stock 36, dynamix 36, community 13; definitions: 85 (0 bound to a name or class, 85 general)
- parameters: `()` 85

### vehicle::onSpot
- scripts: stock 3, dynamix 8, community 66; definitions: 77 (0 bound to a name or class, 77 general)
- parameters: `(%spotter,%target)` 68; `(%this,%target)` 7; `(%this,%object)` 2

### turret::onDestroyed
- scripts: stock 12, dynamix 20, community 32; definitions: 75 (39 bound to a name or class, 36 general)
- parameters: `(%this,%who)` 47; `(%destroyed,%destroyer)` 13; `(%destroyee,%destroyer)` 4; `(%v,%d)` 3; `(%this,%destroyer)` 2
- commonest prefixes: `mfac` 11, `turret1` 4, `turret2` 4, `base` 3, `c` 3, `e` 3, `tur` 2, `prime` 1 ... 8 more

### vehicle::onNewLeader
- scripts: stock 10, dynamix 29, installs 1, community 5; definitions: 72 (51 bound to a name or class, 21 general)
- parameters: `(%this)` 41; `(%newleader)` 24; `(%who)` 4; `(%leader)` 2; `(%vehicle)` 1
- commonest prefixes: `patrol` 6, `Evac` 4, `a` 4, `b` 4, `c` 4, `d` 4, `e` 4, `con` 4 ... 14 more

### onMissionPreload
- scripts: stock 12, dynamix 9, installs 2, community 9; definitions: 32 (0 bound to a name or class, 32 general)
- parameters: `()` 32

### onCinematicStart
- scripts: stock 13, dynamix 9, installs 2, community 5; definitions: 29 (0 bound to a name or class, 29 general)
- parameters: `()` 29

### turret::onAttacked
- scripts: stock 5, dynamix 13, community 6; definitions: 27 (9 bound to a name or class, 18 general)
- parameters: `(%this,%who)` 18; `(%attd,%attr)` 5; `(%this,%attacker)` 3; `(%t)` 1
- commonest prefixes: `c` 3, `e` 3, `tur` 2, `base` 1

### structure::onAdd
- scripts: stock 1, dynamix 6, installs 2, community 12; definitions: 21 (6 bound to a name or class, 15 general)
- parameters: `(%this)` 19; `(%vid)` 2
- commonest prefixes: `target` 5, `boom` 1

### structure::onDisabled
- scripts: stock 1, dynamix 6, installs 2, community 6; definitions: 15 (0 bound to a name or class, 15 general)
- parameters: `(%this)` 15

### vehicle::onDisabled
- scripts: stock 3, dynamix 4, community 4; definitions: 12 (12 bound to a name or class, 0 general)
- parameters: `()` 10; `(%this)` 1; `(%who)` 1
- commonest prefixes: `cargoShip` 6, `flyer1` 1, `flyer2` 1, `transport` 1, `Dropship` 1, `Cargo` 1, `artOne` 1

### vehicle::onAction
- scripts: stock 1, installs 2, community 3; definitions: 6 (0 bound to a name or class, 6 general)
- parameters: `(%action,%param1,%param2)` 6

## Defined by scripts, not in the checker's list

### player::onLeave
- scripts: community 3; definitions: 4 (0 bound to a name or class, 4 general)
- parameters: `(%p)` 3; `()` 1

### player::onDestroyed
- scripts: community 1; definitions: 1 (0 bound to a name or class, 1 general)
- parameters: `(%destroyee,%destroyer)` 1

