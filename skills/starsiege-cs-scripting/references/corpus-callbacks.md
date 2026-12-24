# Callbacks the scripts define

Counted from 4812 Starsiege scripts (stock 293, dynamix 782, installs 364, community 3373): **stock** are the scripts shipped with the game, **dynamix** the scripts of Dynamix's other discs (the betas, the German and French discs), **installs** scripts found in players' installs that are not stock, **community** the rest.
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
- scripts: stock 62, dynamix 128, installs 14, community 1338; definitions: 1562 (0 bound to a name or class, 1562 general)
- parameters: `()` 1520; `(%playernum)` 30; `(%this)` 12

### structure::onDestroyed
- scripts: stock 38, dynamix 67, installs 11, community 422; definitions: 1454 (1118 bound to a name or class, 336 general)
- parameters: `(%this,%who)` 670; `(%destroyed,%destroyer)` 312; `(%this,%attackerid)` 149; `(%this,%destroyer)` 77; `(%this,%vehicleid)` 66
- commonest prefixes: `yellowGen1` 31, `yellowGen2` 31, `redHQ` 31, `yellowHQ` 31, `redGen1` 30, `redGen2` 30, `yellowGen3` 30, `yellowGen4` 30 ... 370 more

### setDefaultMissionOptions
- scripts: stock 39, dynamix 68, installs 15, community 1282; definitions: 1405 (0 bound to a name or class, 1405 general)
- parameters: `()` 1405

### onMissionLoad
- scripts: stock 27, dynamix 9, installs 14, community 1269; definitions: 1327 (0 bound to a name or class, 1327 general)
- parameters: `()` 1327

### player::onAdd
- scripts: stock 52, dynamix 116, installs 11, community 1093; definitions: 1279 (1 bound to a name or class, 1278 general)
- parameters: `(%this)` 759; `(%player)` 376; `(%playerid)` 62; `(%playernum)` 44; `(%who)` 22
- commonest prefixes: `wilzuun` 1

### vehicle::onDestroyed
- scripts: stock 45, dynamix 114, installs 11, community 661; definitions: 1271 (493 bound to a name or class, 778 general)
- parameters: `(%destroyed,%destroyer)` 545; `(%this,%who)` 402; `(%this,%destroyer)` 94; `()` 57; `(%destroyee,%destroyer)` 56
- commonest prefixes: `cybrid` 16, `flyer` 16, `transport` 14, `technician` 14, `a` 12, `b` 12, `c` 12, `Cybrid` 12 ... 148 more

### structure::onScan
- scripts: stock 7, dynamix 21, installs 2, community 285; definitions: 1108 (1015 bound to a name or class, 93 general)
- parameters: `(%scanned,%scanner)` 523; `(%this,%vehicleid)` 243; `(%this,%scanner)` 76; `(%scanned,%scanner,%string)` 36; `(%this,%object,%string)` 35
- commonest prefixes: `vehicles` 28, `turrets` 28, `items` 28, `buyveh` 28, `buyturret` 28, `buyitem` 27, `missionSelect` 13, `Abandoned` 10 ... 497 more

### vehicle::onAdd
- scripts: stock 37, dynamix 77, installs 14, community 794; definitions: 947 (18 bound to a name or class, 929 general)
- parameters: `(%vehicleid)` 423; `(%this)` 395; `(%vehicle)` 77; `(%v)` 24; `(%what)` 19
- commonest prefixes: `glitchchicken` 4, `glitchdogpile` 4, `harabec` 2, `wilzuun` 2, `bolo` 1, `police` 1, `redHeal` 1, `yellowHeal` 1 ... 2 more

### trigger::onLeave
- scripts: stock 6, dynamix 19, installs 2, community 237; definitions: 695 (653 bound to a name or class, 42 general)
- parameters: `(%this,%object)` 355; `(%this,%vehicleid)` 257; `(%trigger,%vehicleid)` 43; `(%t,%v)` 10; `(%trigger,%vehicle)` 8
- commonest prefixes: `door1` 40, `door2` 33, `BombZen` 28, `Door1` 27, `BombHeal` 27, `BombAmmo` 27, `ZenAll` 20, `explosives` 20 ... 169 more

### vehicle::onAttacked
- scripts: stock 32, dynamix 70, installs 2, community 318; definitions: 611 (271 bound to a name or class, 340 general)
- parameters: `(%attacked,%attacker)` 240; `(%this,%who)` 194; `(%this,%attacker)` 54; `(%v,%w)` 43; `(%attackee,%attacker)` 28
- commonest prefixes: `cybrid` 13, `flyer` 12, `guard` 11, `patrol` 9, `convoy` 8, `transport` 8, `nexus` 7, `human` 6 ... 100 more

### structure::onAttacked
- scripts: stock 15, dynamix 28, installs 2, community 181; definitions: 474 (426 bound to a name or class, 48 general)
- parameters: `(%this,%attacker)` 172; `(%attacked,%attacker)` 119; `(%this,%who)` 63; `(%this,%object)` 27; `(%target,%attacker)` 22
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
- scripts: stock 14, dynamix 21, community 8; definitions: 298 (298 bound to a name or class, 0 general)
- parameters: `(%this)` 213; `()` 85
- commonest prefixes: `path1` 61, `path3` 55, `path2` 46, `path4` 43, `path5` 27, `path6` 14, `cameraPathRep1` 12, `path7` 9 ... 8 more

### vehicle::onArrived
- scripts: stock 18, dynamix 48, community 105; definitions: 287 (213 bound to a name or class, 74 general)
- parameters: `(%this,%where)` 107; `(%who,%where)` 90; `(%vehicleid,%where)` 72; `()` 13; `(%vehicle,%where)` 4
- commonest prefixes: `transport` 14, `technician` 14, `drone` 12, `flyer` 9, `squad4Herc1` 7, `squad4Herc2` 7, `squad4Herc3` 7, `squad4Herc4` 7 ... 66 more

### setDefaultMissionItems
- scripts: stock 5, dynamix 2, installs 4, community 227; definitions: 238 (0 bound to a name or class, 238 general)
- parameters: `()` 238

### onMissionEnd
- scripts: stock 1, dynamix 9, installs 2, community 205; definitions: 217 (0 bound to a name or class, 217 general)
- parameters: `()` 217

### vehicle::onMessage
- scripts: stock 10, dynamix 22, installs 2, community 133; definitions: 176 (15 bound to a name or class, 161 general)
- parameters: `(%this,%message,%_1,%_2,%_3,%_4,%_5,%_6,%_7,%_8,%_9)` 104; `(%destroyer,%message,%target)` 28; `(%this,%message)` 19; `(%this,%message,%a,%b,%c,%d,%e,%f,%g,%h,%i)` 9; `(%this,%msg)` 8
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
- scripts: stock 36, dynamix 36, community 20; definitions: 92 (0 bound to a name or class, 92 general)
- parameters: `()` 92

### vehicle::onSpot
- scripts: stock 3, dynamix 8, community 67; definitions: 78 (0 bound to a name or class, 78 general)
- parameters: `(%spotter,%target)` 68; `(%this,%target)` 8; `(%this,%object)` 2

### turret::onDestroyed
- scripts: stock 12, dynamix 20, community 34; definitions: 77 (40 bound to a name or class, 37 general)
- parameters: `(%this,%who)` 48; `(%destroyed,%destroyer)` 14; `(%destroyee,%destroyer)` 4; `(%v,%d)` 3; `(%this,%destroyer)` 2
- commonest prefixes: `mfac` 11, `turret1` 4, `turret2` 4, `base` 3, `c` 3, `e` 3, `tur` 2, `Exterior` 2 ... 8 more

### vehicle::onNewLeader
- scripts: stock 10, dynamix 29, installs 1, community 7; definitions: 74 (52 bound to a name or class, 22 general)
- parameters: `(%this)` 43; `(%newleader)` 24; `(%who)` 4; `(%leader)` 2; `(%vehicle)` 1
- commonest prefixes: `patrol` 7, `Evac` 4, `a` 4, `b` 4, `c` 4, `d` 4, `e` 4, `con` 4 ... 14 more

### onMissionPreload
- scripts: stock 12, dynamix 9, installs 2, community 9; definitions: 32 (0 bound to a name or class, 32 general)
- parameters: `()` 32

### onCinematicStart
- scripts: stock 13, dynamix 9, installs 2, community 5; definitions: 29 (0 bound to a name or class, 29 general)
- parameters: `()` 29

### turret::onAttacked
- scripts: stock 5, dynamix 13, community 7; definitions: 28 (9 bound to a name or class, 19 general)
- parameters: `(%this,%who)` 19; `(%attd,%attr)` 5; `(%this,%attacker)` 3; `(%t)` 1
- commonest prefixes: `c` 3, `e` 3, `tur` 2, `base` 1

### structure::onAdd
- scripts: stock 1, dynamix 6, installs 2, community 12; definitions: 21 (6 bound to a name or class, 15 general)
- parameters: `(%this)` 19; `(%vid)` 2
- commonest prefixes: `target` 5, `boom` 1

### structure::onDisabled
- scripts: stock 1, dynamix 6, installs 2, community 6; definitions: 15 (0 bound to a name or class, 15 general)
- parameters: `(%this)` 15

### vehicle::onDisabled
- scripts: stock 3, dynamix 4, community 5; definitions: 13 (13 bound to a name or class, 0 general)
- parameters: `()` 10; `(%who)` 2; `(%this)` 1
- commonest prefixes: `cargoShip` 6, `Cargo` 2, `flyer1` 1, `flyer2` 1, `transport` 1, `Dropship` 1, `artOne` 1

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

