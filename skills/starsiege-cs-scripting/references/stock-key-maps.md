# The keys the stock key maps bind (generated)

Home of: which keyboard key, with which modifiers, each stock `keyMaps\*.cs` file binds, and to what; the keys
no stock line binds. Not here: what an action then does in play, and how binding works
(`client-server.md`, section 4). Made from the stock `keyMaps\` files and `keyboardSetup.cs` of the
game's install; every row names its file and line [S]. A `make` line binds the press, a
`break` line the release; only keyboard lines are listed (joystick and mouse lines are in the files).

Action-map names are written in lower case here (names are not case-sensitive).

Which file runs: the one the options screen chose (`$client::InputConfig`); each of the 18 selectable maps below execs shared files first, so their lines run first and a later line on the same key, modifiers and map replaces theirs (`client-server.md` 4).

## 1. The shared files' keyboard lines

| Map | Key | Modifiers | Event | Action | Value | File:line |
|---|---|---|---|---|---|---|
| cameraorbit | `left` | - | make | IDACTION_YAW | -0.75 | _defCamera.cs:26 |
| cameraorbit | `left` | - | break | IDACTION_YAW | 0.0 | _defCamera.cs:27 |
| cameraorbit | `right` | - | make | IDACTION_YAW | 0.75 | _defCamera.cs:28 |
| cameraorbit | `right` | - | break | IDACTION_YAW | 0.0 | _defCamera.cs:29 |
| cameraorbit | `left` | shift | make | IDACTION_YAW | -0.75 | _defCamera.cs:31 |
| cameraorbit | `left` | shift | break | IDACTION_YAW | 0.0 | _defCamera.cs:32 |
| cameraorbit | `right` | shift | make | IDACTION_YAW | 0.75 | _defCamera.cs:33 |
| cameraorbit | `right` | shift | break | IDACTION_YAW | 0.0 | _defCamera.cs:34 |
| cameraorbit | `up` | - | make | IDACTION_PITCH | 0.5 | _defCamera.cs:37 |
| cameraorbit | `up` | - | break | IDACTION_PITCH | 0.0 | _defCamera.cs:38 |
| cameraorbit | `down` | - | make | IDACTION_PITCH | -0.5 | _defCamera.cs:39 |
| cameraorbit | `down` | - | break | IDACTION_PITCH | 0.0 | _defCamera.cs:40 |
| cameraorbit | `prior` | - | make | IDACTION_MOVE_Y | -0.5 | _defCamera.cs:43 |
| cameraorbit | `prior` | - | break | IDACTION_MOVE_Y | 0.0 | _defCamera.cs:44 |
| cameraorbit | `next` | - | make | IDACTION_MOVE_Y | 0.5 | _defCamera.cs:45 |
| cameraorbit | `next` | - | break | IDACTION_MOVE_Y | 0.0 | _defCamera.cs:46 |
| cameraorbit | `up` | shift | make | IDACTION_MOVE_Y | -0.5 | _defCamera.cs:48 |
| cameraorbit | `up` | shift | break | IDACTION_MOVE_Y | 0.0 | _defCamera.cs:49 |
| cameraorbit | `down` | shift | make | IDACTION_MOVE_Y | 0.5 | _defCamera.cs:50 |
| cameraorbit | `down` | shift | break | IDACTION_MOVE_Y | 0.0 | _defCamera.cs:51 |
| cameraorbit | `home` | - | make | IDACTION_NEXT |  | _defCamera.cs:54 |
| cameraorbit | `end` | - | make | IDACTION_PREV |  | _defCamera.cs:55 |
| herc | `numpad4` | - | make | IDACTION_YAW | +1.0 | _defKeyboard.cs:13 |
| herc | `numpad4` | - | break | IDACTION_YAW | 0 | _defKeyboard.cs:14 |
| herc | `numpad6` | - | make | IDACTION_YAW | -1.0 | _defKeyboard.cs:15 |
| herc | `numpad6` | - | break | IDACTION_YAW | 0 | _defKeyboard.cs:16 |
| herc | `numpad8` | - | make | IDACTION_SPEED | +1.0 | _defKeyboard.cs:17 |
| herc | `numpad8` | - | break | IDACTION_SPEED | 0 | _defKeyboard.cs:18 |
| herc | `numpad2` | - | make | IDACTION_SPEED | -1.0 | _defKeyboard.cs:19 |
| herc | `numpad2` | - | break | IDACTION_SPEED | 0 | _defKeyboard.cs:20 |
| herc | `numpad0` | - | make | IDACTION_REVERSE_THROTTLE |  | _defKeyboard.cs:21 |
| herc | `numpad5` | - | make | IDACTION_STOP |  | _defKeyboard.cs:22 |
| herc | `left` | - | make | IDACTION_YAW | +1.0 | _defKeyboard.cs:24 |
| herc | `left` | - | break | IDACTION_YAW | 0 | _defKeyboard.cs:25 |
| herc | `right` | - | make | IDACTION_YAW | -1.0 | _defKeyboard.cs:26 |
| herc | `right` | - | break | IDACTION_YAW | 0 | _defKeyboard.cs:27 |
| herc | `up` | - | make | IDACTION_SPEED | +1.0 | _defKeyboard.cs:28 |
| herc | `up` | - | break | IDACTION_SPEED | 0 | _defKeyboard.cs:29 |
| herc | `down` | - | make | IDACTION_SPEED | -1.0 | _defKeyboard.cs:30 |
| herc | `down` | - | break | IDACTION_SPEED | 0 | _defKeyboard.cs:31 |
| herc | `backspace` | - | make | IDACTION_STOP |  | _defKeyboard.cs:32 |
| herc | `[` | - | make | IDACTION_CENTER_TURRET |  | _defKeyboard.cs:34 |
| herc | `]` | - | make | IDACTION_CENTER_BODY |  | _defKeyboard.cs:35 |
| herc | `c` | - | make | IDACTION_CROUCH |  | _defKeyboard.cs:36 |
| herc | `numpadenter` | - | make | IDACTION_REACTOR |  | _defKeyboard.cs:37 |
| herc | `1` | control | make | IDACTION_WEAPON_SELECT | 0 | _defKeyboard.cs:42 |
| herc | `2` | control | make | IDACTION_WEAPON_SELECT | 1 | _defKeyboard.cs:43 |
| herc | `3` | control | make | IDACTION_WEAPON_SELECT | 2 | _defKeyboard.cs:44 |
| herc | `4` | control | make | IDACTION_WEAPON_SELECT | 3 | _defKeyboard.cs:45 |
| herc | `5` | control | make | IDACTION_WEAPON_SELECT | 4 | _defKeyboard.cs:46 |
| herc | `6` | control | make | IDACTION_WEAPON_SELECT | 5 | _defKeyboard.cs:47 |
| herc | `1` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 0 | _defKeyboard.cs:48 |
| herc | `2` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 1 | _defKeyboard.cs:49 |
| herc | `3` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 2 | _defKeyboard.cs:50 |
| herc | `4` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 3 | _defKeyboard.cs:51 |
| herc | `5` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 4 | _defKeyboard.cs:52 |
| herc | `6` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 5 | _defKeyboard.cs:53 |
| herc | `tab` | - | make | IDACTION_WEAPON_MODE_SELECT |  | _defKeyboard.cs:54 |
| herc | `l` | - | make | IDACTION_WEAPON_MODE_SELECT |  | _defKeyboard.cs:55 |
| herc | `numpad+` | - | make | IDACTION_WEAPON_MODE_SELECT |  | _defKeyboard.cs:56 |
| herc | `=` | - | make | IDACTION_WEAPON_GROUP_ADJ | 1 | _defKeyboard.cs:57 |
| herc | `-` | - | make | IDACTION_WEAPON_GROUP_ADJ | -1.0 | _defKeyboard.cs:58 |
| herc | `1` | - | make | IDACTION_WEAPON_GROUP_SELECT | 0 | _defKeyboard.cs:59 |
| herc | `2` | - | make | IDACTION_WEAPON_GROUP_SELECT | 1 | _defKeyboard.cs:60 |
| herc | `3` | - | make | IDACTION_WEAPON_GROUP_SELECT | 2 | _defKeyboard.cs:61 |
| herc | `space` | - | make | IDACTION_FIRE | 1 | _defKeyboard.cs:63 |
| herc | `space` | - | break | IDACTION_FIRE | 0 | _defKeyboard.cs:64 |
| herc | `t` | - | make | IDACTION_TARGET_CLOSEST_ENEMY |  | _defKeyboard.cs:69 |
| herc | `y` | - | make | IDACTION_TARGET_ADJ_ENEMY | +1.0 | _defKeyboard.cs:70 |
| herc | `y` | shift | make | IDACTION_TARGET_ADJ_ENEMY | -1.0 | _defKeyboard.cs:71 |
| herc | `f` | - | make | IDACTION_TARGET_CLOSEST_FRIENDLY |  | _defKeyboard.cs:73 |
| herc | `g` | - | make | IDACTION_TARGET_ADJ_FRIENDLY | +1.0 | _defKeyboard.cs:74 |
| herc | `g` | shift | make | IDACTION_TARGET_ADJ_FRIENDLY | -1.0 | _defKeyboard.cs:75 |
| herc | `i` | - | make | IDACTION_SCAN_TARGET |  | _defKeyboard.cs:77 |
| herc | `s` | - | make | IDACTION_SPOT | 1 | _defKeyboard.cs:78 |
| herc | `s` | - | break | IDACTION_SPOT | -1 | _defKeyboard.cs:79 |
| herc | `n` | - | make | IDACTION_NAVPOINT_NEXT |  | _defKeyboard.cs:81 |
| herc | `n` | shift | make | IDACTION_NAVPOINT_PREV |  | _defKeyboard.cs:82 |
| herc | `comma` | - | make | IDACTION_NAVPOINT_SET | -1 | _defKeyboard.cs:83 |
| herc | `m` | - | make | IDACTION_DROP_MARKER |  | _defKeyboard.cs:84 |
| herc | `home` | - | make | IDACTION_SHIELD |  | _defKeyboard.cs:89 |
| herc | `insert` | - | make | IDACTION_SHIELD_TRACK |  | _defKeyboard.cs:90 |
| herc | `prior` | - | make | IDACTION_SHIELD_FOCUS_ADJ | 0.2 | _defKeyboard.cs:91 |
| herc | `next` | - | make | IDACTION_SHIELD_FOCUS_ADJ | -0.2 | _defKeyboard.cs:92 |
| herc | `delete` | - | make | IDACTION_SHIELD_ROTATION_ADJ | 0.125 | _defKeyboard.cs:93 |
| herc | `end` | - | make | IDACTION_SHIELD_ROTATION_ADJ | -0.125 | _defKeyboard.cs:94 |
| herc | `f1` | - | make | IDACTION_ORDER_SQUADMATE_1 | 0 | _defKeyboard.cs:99 |
| herc | `f2` | - | make | IDACTION_ORDER_SQUADMATE_2 | 0 | _defKeyboard.cs:100 |
| herc | `f3` | - | make | IDACTION_ORDER_SQUADMATE_3 | 0 | _defKeyboard.cs:101 |
| herc | `f4` | - | make | IDACTION_ORDER_ALL_SQUADMATES | 0 | _defKeyboard.cs:102 |
| herc | `f1` | shift | make | IDACTION_GENERAL_COMMAND | 0 | _defKeyboard.cs:103 |
| herc | `r` | shift | make | IDACTION_SENSOR_RANGE_TOGGLE |  | _defKeyboard.cs:108 |
| herc | `r` | - | make | IDACTION_SENSOR_MODE_TOGGLE |  | _defKeyboard.cs:109 |
| herc | `z` | - | make | IDACTION_ZOOM_ADJ | 1 | _defKeyboard.cs:110 |
| herc | `z` | - | break | IDACTION_ZOOM_ADJ | -1.0 | _defKeyboard.cs:111 |
| herc | `numpad/` | - | make | IDACTION_ZOOM_ADJ | 1 | _defKeyboard.cs:112 |
| herc | `numpad/` | - | break | IDACTION_ZOOM_ADJ | -1.0 | _defKeyboard.cs:113 |
| herc | `enter` | - | make | IDACTION_MAP_VIEW | 0 | _defKeyboard.cs:115 |
| herc | `;` | - | make | IDACTION_TOGGLE_NAME_TAG | 0 | _defKeyboard.cs:117 |
| herc | `'` | - | make | IDACTION_SET_NAME_TAG | 1 | _defKeyboard.cs:118 |
| herc | `'` | - | break | IDACTION_SET_NAME_TAG | 0 | _defKeyboard.cs:119 |
| herc | `x` | control | make | IDACTION_CAMOUFLAGE |  | _defKeyboard.cs:124 |
| herc | `b` | control | make | IDACTION_TURBO |  | _defKeyboard.cs:125 |
| herc | `s` | control | make | IDACTION_USE_SHIELD_CAPACITOR |  | _defKeyboard.cs:126 |
| herc | `r` | control | make | IDACTION_USE_REACTOR_CAPACITOR |  | _defKeyboard.cs:127 |
| herc | `j` | control | make | IDACTION_ECM_TOGGLE |  | _defKeyboard.cs:128 |
| herc | `t` | control | make | IDACTION_THERMAL_DIFFUSER_TOGGLE |  | _defKeyboard.cs:129 |
| herc | `7` | - | make | IDACTION_USE_SPECIAL | 0 | _defKeyboard.cs:131 |
| herc | `8` | - | make | IDACTION_USE_SPECIAL | 1 | _defKeyboard.cs:132 |
| herc | `9` | - | make | IDACTION_USE_SPECIAL | 2 | _defKeyboard.cs:133 |
| herc | `0` | - | make | IDACTION_USE_SPECIAL | 3 | _defKeyboard.cs:134 |
| gameactions | `space` | - | make | IDACTION_RESPAWN |  | _gameActions.cs:12 |
| gameactions | `r` | alt | make | IDACTION_RESPAWN |  | _gameActions.cs:13 |
| gameactions | `c` | control | make | IDACTION_PILOT_CAMERA |  | _gameActions.cs:18 |
| gameactions | `o` | control | make | IDACTION_ORBIT_CAMERA |  | _gameActions.cs:19 |
| gameactions | `v` | control | make | IDACTION_ORBIT_CAMERA |  | _gameActions.cs:20 |
| gameactions | `f5` | - | make | IDACTION_TOGGLE_CHAT_DISPLAY |  | _gameActions.cs:25 |
| gameactions | `f6` | - | make | IDACTION_TELL_ALL |  | _gameActions.cs:26 |
| gameactions | `f7` | - | make | IDACTION_TELL_TEAM |  | _gameActions.cs:27 |
| gameactions | `f8` | - | make | IDACTION_TELL_TARGET |  | _gameActions.cs:28 |
| gameactions | `f1` | control | make | IDACTION_QUICKCHAT | 1.000000 | _gameActions.cs:29 |
| gameactions | `f2` | control | make | IDACTION_QUICKCHAT | 2.000000 | _gameActions.cs:30 |
| gameactions | `f3` | control | make | IDACTION_QUICKCHAT | 3.000000 | _gameActions.cs:31 |
| gameactions | `f4` | control | make | IDACTION_QUICKCHAT | 4.000000 | _gameActions.cs:32 |
| gameactions | `f5` | control | make | IDACTION_QUICKCHAT | 5.000000 | _gameActions.cs:33 |
| gameactions | `f6` | control | make | IDACTION_QUICKCHAT | 6.000000 | _gameActions.cs:34 |
| gameactions | `f7` | control | make | IDACTION_QUICKCHAT | 7.000000 | _gameActions.cs:35 |
| gameactions | `f8` | control | make | IDACTION_QUICKCHAT | 8.000000 | _gameActions.cs:36 |
| gameactions | `f9` | control | make | IDACTION_QUICKCHAT | 9.000000 | _gameActions.cs:37 |
| gameactions | `f10` | control | make | IDACTION_QUICKCHAT | 10.000000 | _gameActions.cs:38 |
| gameactions | `f11` | control | make | IDACTION_QUICKCHAT | 11.000000 | _gameActions.cs:39 |
| gameactions | `f12` | control | make | IDACTION_QUICKCHAT | 12.000000 | _gameActions.cs:40 |
| gameactions | `numlock` | - | make | IDACTION_PAUSE |  | _gameActions.cs:45 |
| gameactions | `f9` | shift | make | IDACTION_COLLISION_DETAIL |  | _gameActions.cs:50 |
| gameactions | `f11` | shift | make | IDACTION_OUTLINE |  | _gameActions.cs:51 |
| gameactions | `f9` | - | make | IDACTION_TOGGLE_HUD_CONFIG |  | _gameActions.cs:57 |
| gameactions | `f11` | - | make | IDACTION_TOGGLE_PREF_CONFIG |  | _gameActions.cs:58 |
| gameactions | `f12` | - | make | IDACTION_TOGGLE_SCOREBOARD |  | _gameActions.cs:59 |
| herc | `down` | - | make | IDACTION_SPEED | -1.000000 | _newKeyMap.cs:2 |
| herc | `up` | - | make | IDACTION_SPEED | 1.000000 | _newKeyMap.cs:4 |
| herc | `backspace` | - | make | IDACTION_STOP |  | _newKeyMap.cs:7 |
| herc | `left` | - | make | IDACTION_YAW | 1.000000 | _newKeyMap.cs:9 |
| herc | `right` | - | make | IDACTION_YAW | -1.000000 | _newKeyMap.cs:10 |
| herc | `right` | - | break | IDACTION_YAW | 0.000000 | _newKeyMap.cs:11 |
| herc | `up` | - | break | IDACTION_SPEED | 0.000000 | _newKeyMap.cs:12 |
| herc | `left` | - | break | IDACTION_YAW | 0.000000 | _newKeyMap.cs:13 |
| herc | `down` | - | break | IDACTION_SPEED | 0.000000 | _newKeyMap.cs:14 |
| cameraorbit | `n` | - | make | IDACTION_NEXT |  | _newKeyMap.cs:19 |
| cameraorbit | `p` | - | make | IDACTION_PREV |  | _newKeyMap.cs:20 |
| cameraorbit | `up` | - | make | IDACTION_SPEED | 0.500000 | _newKeyMap.cs:21 |
| cameraorbit | `down` | - | make | IDACTION_SPEED | -0.500000 | _newKeyMap.cs:22 |
| cameraorbit | `left` | - | make | IDACTION_YAW | -0.750000 | _newKeyMap.cs:23 |
| cameraorbit | `right` | - | make | IDACTION_YAW | 0.750000 | _newKeyMap.cs:24 |
| cameraorbit | `up` | - | break | IDACTION_SPEED | 0.000000 | _newKeyMap.cs:25 |
| cameraorbit | `right` | - | break | IDACTION_YAW | 0.000000 | _newKeyMap.cs:26 |
| cameraorbit | `left` | - | break | IDACTION_YAW | 0.000000 | _newKeyMap.cs:27 |
| cameraorbit | `down` | - | break | IDACTION_SPEED | 0.000000 | _newKeyMap.cs:28 |
| cameraorbit | `left` | - | make | IDACTION_YAW | -0.75 | _rage3DCamera.cs:18 |
| cameraorbit | `right` | - | make | IDACTION_YAW | +0.75 | _rage3DCamera.cs:19 |
| cameraorbit | `left` | - | break | IDACTION_YAW | 0.0 | _rage3DCamera.cs:20 |
| cameraorbit | `right` | - | break | IDACTION_YAW | 0.0 | _rage3DCamera.cs:21 |
| cameraorbit | `up` | - | make | IDACTION_PITCH | 0.5 | _rage3DCamera.cs:24 |
| cameraorbit | `up` | - | break | IDACTION_PITCH | 0.0 | _rage3DCamera.cs:25 |
| cameraorbit | `down` | - | make | IDACTION_PITCH | -0.5 | _rage3DCamera.cs:26 |
| cameraorbit | `down` | - | break | IDACTION_PITCH | 0.0 | _rage3DCamera.cs:27 |
| cameraorbit | `up` | shift | make | IDACTION_MOVE_Y | -0.5 | _rage3DCamera.cs:30 |
| cameraorbit | `up` | shift | break | IDACTION_MOVE_Y | 0.0 | _rage3DCamera.cs:31 |
| cameraorbit | `down` | shift | make | IDACTION_MOVE_Y | 0.5 | _rage3DCamera.cs:32 |
| cameraorbit | `down` | shift | break | IDACTION_MOVE_Y | 0.0 | _rage3DCamera.cs:33 |
| cameraorbit | `left` | - | make | IDACTION_YAW | -0.75 | _tiltCamera.cs:20 |
| cameraorbit | `right` | - | make | IDACTION_YAW | 0.75 | _tiltCamera.cs:21 |
| cameraorbit | `left` | - | break | IDACTION_YAW | 0.0 | _tiltCamera.cs:22 |
| cameraorbit | `right` | - | break | IDACTION_YAW | 0.0 | _tiltCamera.cs:23 |
| cameraorbit | `up` | - | make | IDACTION_PITCH | 0.5 | _tiltCamera.cs:26 |
| cameraorbit | `up` | - | break | IDACTION_PITCH | 0.0 | _tiltCamera.cs:27 |
| cameraorbit | `down` | - | make | IDACTION_PITCH | -0.5 | _tiltCamera.cs:28 |
| cameraorbit | `down` | - | break | IDACTION_PITCH | 0.0 | _tiltCamera.cs:29 |
| cameraorbit | `up` | shift | make | IDACTION_MOVE_Y | -0.5 | _tiltCamera.cs:32 |
| cameraorbit | `up` | shift | break | IDACTION_MOVE_Y | 0.0 | _tiltCamera.cs:33 |
| cameraorbit | `down` | shift | make | IDACTION_MOVE_Y | 0.5 | _tiltCamera.cs:34 |
| cameraorbit | `down` | shift | break | IDACTION_MOVE_Y | 0.0 | _tiltCamera.cs:35 |

## 2. Each selectable key map: the shared files it runs, and its own keyboard lines

A line here is one of the map's own (not from a shared file), run after the shared files' lines. The last column
names the line it replaces when a shared file the map runs bound the same key, modifiers, event and map before
("same as" when the action and value are the same).

### Cyberman2.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### Digital_Millenium3D.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### Digital_Rage3D.cs

Runs: `_gameActions.cs`, `_rage3DCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### EarthSiege2.cs

Runs: `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Line 178: `newActionMap( gameactions )` starts a `gameactions` map of its own (no shared file it runs filled one).

| Map | Key | Modifiers | Event | Action | Value | Line | Earlier line on this key |
|---|---|---|---|---|---|---|---|
| herc | `f2` | - | make | IDACTION_ORDER_ALL_SQUADMATES | 0 | 57 | replaces _defKeyboard.cs:100 |
| herc | `f3` | - | make | IDACTION_MAP_VIEW | 0 | 58 | replaces _defKeyboard.cs:101 |
| herc | `f4` | - | make | IDACTION_SENSOR_RANGE_TOGGLE |  | 60 | replaces _defKeyboard.cs:102 |
| herc | `f5` | - | make | IDACTION_SCAN_TARGET |  | 61 |  |
| herc | `f7` | - | make | IDACTION_GENERAL_COMMAND | 0 | 62 |  |
| herc | `f1` | control | make | IDACTION_ORDER_SQUADMATE_1 | 0 | 71 |  |
| herc | `f2` | control | make | IDACTION_ORDER_SQUADMATE_2 | 0 | 72 |  |
| herc | `f3` | control | make | IDACTION_ORDER_SQUADMATE_3 | 0 | 73 |  |
| herc | `f4` | control | make | IDACTION_ORDER_ALL_SQUADMATES | 0 | 74 |  |
| herc | `f1` | alt | make | IDACTION_GENERAL_COMMAND | 0 | 75 |  |
| herc | `i` | - | make | IDACTION_LOOK_Y | +1.0 | 80 | replaces _defKeyboard.cs:77 |
| herc | `m` | - | make | IDACTION_LOOK_Y | -1.0 | 81 | replaces _defKeyboard.cs:84 |
| herc | `i` | - | break | IDACTION_LOOK_Y | 0.0 | 82 |  |
| herc | `m` | - | break | IDACTION_LOOK_Y | 0.0 | 83 |  |
| herc | `j` | - | make | IDACTION_LOOK_X | +1.0 | 84 |  |
| herc | `k` | - | make | IDACTION_LOOK_X | -1.0 | 85 |  |
| herc | `j` | - | break | IDACTION_LOOK_X | 0.0 | 86 |  |
| herc | `k` | - | break | IDACTION_LOOK_X | 0.0 | 87 |  |
| herc | `numpad8` | - | make | IDACTION_SPEED | +1.0 | 93 | same as _defKeyboard.cs:17 |
| herc | `numpad8` | - | break | IDACTION_SPEED | 0.0 | 94 | same as _defKeyboard.cs:18 |
| herc | `numpad7` | - | make | IDACTION_SHIELD_ROTATION_ADJ | +0.125 | 95 |  |
| herc | `numpad9` | - | make | IDACTION_SHIELD_ROTATION_ADJ | -0.125 | 96 |  |
| herc | `numpad4` | - | make | IDACTION_YAW | +1.0 | 97 | same as _defKeyboard.cs:13 |
| herc | `numpad4` | - | break | IDACTION_YAW | 0.0 | 98 | same as _defKeyboard.cs:14 |
| herc | `numpad2` | - | make | IDACTION_SPEED | -1.0 | 99 | same as _defKeyboard.cs:19 |
| herc | `numpad2` | - | break | IDACTION_SPEED | 0.0 | 100 | same as _defKeyboard.cs:20 |
| herc | `numpad6` | - | make | IDACTION_YAW | -1.0 | 101 | same as _defKeyboard.cs:15 |
| herc | `numpad6` | - | break | IDACTION_YAW | 0.0 | 102 | same as _defKeyboard.cs:16 |
| herc | `numpad0` | - | make | IDACTION_SHIELD |  | 103 | replaces _defKeyboard.cs:21 |
| herc | `numpad1` | - | make | IDACTION_SHIELD_FOCUS_ADJ | -0.125 | 104 |  |
| herc | `numpad3` | - | make | IDACTION_SHIELD_FOCUS_ADJ | 0.125 | 105 |  |
| herc | `numpad5` | - | make | IDACTION_STOP |  | 106 | same as _defKeyboard.cs:22 |
| herc | `numpad-` | - | make | IDACTION_SPEED | -1.0 | 107 |  |
| herc | `numpad-` | - | break | IDACTION_SPEED | 0.0 | 108 |  |
| herc | `numpad+` | - | make | IDACTION_SPEED | 1.0 | 109 | replaces _defKeyboard.cs:56 |
| herc | `up` | - | make | IDACTION_SPEED | +1.0 | 111 | same as _defKeyboard.cs:28 |
| herc | `up` | - | break | IDACTION_SPEED | 0.0 | 112 | same as _defKeyboard.cs:29 |
| herc | `down` | - | make | IDACTION_SPEED | -1.0 | 113 | same as _defKeyboard.cs:30 |
| herc | `down` | - | break | IDACTION_SPEED | 0.0 | 114 | same as _defKeyboard.cs:31 |
| herc | `left` | - | make | IDACTION_YAW | +1.0 | 115 | same as _defKeyboard.cs:24 |
| herc | `left` | - | break | IDACTION_YAW | 0.0 | 116 | same as _defKeyboard.cs:25 |
| herc | `right` | - | make | IDACTION_YAW | -1.0 | 117 | same as _defKeyboard.cs:26 |
| herc | `right` | - | break | IDACTION_YAW | 0.0 | 118 | same as _defKeyboard.cs:27 |
| herc | `n` | - | make | IDACTION_TARGET_ADJ_ENEMY | +1.0 | 123 | replaces _defKeyboard.cs:81 |
| herc | `y` | - | make | IDACTION_TARGET_ADJ_ENEMY | -1.0 | 124 | replaces _defKeyboard.cs:70 |
| herc | `quote` | - | make | IDACTION_TARGET_CLOSEST_ENEMY |  | 125 |  |
| herc | `enter` | - | make | IDACTION_TARGET_SELECTED |  | 126 | replaces _defKeyboard.cs:115 |
| herc | `1` | - | make | IDACTION_WEAPON_SELECT | 0.0 | 128 | replaces _defKeyboard.cs:59 |
| herc | `2` | - | make | IDACTION_WEAPON_SELECT | 1.0 | 129 | replaces _defKeyboard.cs:60 |
| herc | `3` | - | make | IDACTION_WEAPON_SELECT | 2.0 | 130 | replaces _defKeyboard.cs:61 |
| herc | `4` | - | make | IDACTION_WEAPON_SELECT | 3.0 | 131 |  |
| herc | `5` | - | make | IDACTION_WEAPON_SELECT | 4.0 | 132 |  |
| herc | `6` | - | make | IDACTION_WEAPON_SELECT | 5.0 | 133 |  |
| herc | `w` | - | make | IDACTION_WEAPON_ADJ | +1.0 | 135 |  |
| herc | `w` | alt | make | IDACTION_WEAPON_ADJ | -1.0 | 136 |  |
| herc | `l` | - | make | IDACTION_WEAPON_MODE_SELECT |  | 137 | same as _defKeyboard.cs:55 |
| herc | `space` | - | make | IDACTION_FIRE | 1.0 | 139 | same as _defKeyboard.cs:63 |
| herc | `space` | - | break | IDACTION_FIRE | 0.0 | 140 | same as _defKeyboard.cs:64 |
| herc | `1` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 0 | 142 |  |
| herc | `2` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 1 | 143 |  |
| herc | `3` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 2 | 144 |  |
| herc | `c` | - | make | IDACTION_CAMOUFLAGE |  | 150 | replaces _defKeyboard.cs:36 |
| herc | `p` | - | make | IDACTION_REACTOR |  | 151 |  |
| herc | `s` | - | make | IDACTION_CROUCH | 1.0 | 152 | replaces _defKeyboard.cs:78 |
| herc | `s` | - | break | IDACTION_CROUCH | 0.0 | 153 | replaces _defKeyboard.cs:79 |
| herc | `numpad0` | - | make | IDACTION_SHIELD | 0.0 | 155 | same as EarthSiege2.cs:103 |
| herc | `t` | - | make | IDACTION_SHIELD_TRACK |  | 156 | replaces _defKeyboard.cs:69 |
| herc | `backspace` | - | make | IDACTION_CENTER_TURRET |  | 158 | replaces _defKeyboard.cs:32 |
| herc | `\\` | - | make | IDACTION_CENTER_BODY |  | 159 |  |
| herc | `[` | - | make | IDACTION_SHIELD_FOCUS_ADJ | 0.2 | 161 | replaces _defKeyboard.cs:34 |
| herc | `]` | - | make | IDACTION_SHIELD_FOCUS_ADJ | -0.2 | 162 | replaces _defKeyboard.cs:35 |
| herc | `r` | shift | make | IDACTION_SENSOR_RANGE_TOGGLE |  | 164 | same as _defKeyboard.cs:108 |
| herc | `r` | - | make | IDACTION_SENSOR_MODE_TOGGLE |  | 165 | same as _defKeyboard.cs:109 |
| herc | `r` | alt | make | IDACTION_SENSOR_RANGE_SET | 1.0 | 166 |  |
| herc | `r` | alt | break | IDACTION_SENSOR_RANGE_SET | 0.0 | 167 |  |
| herc | `v` | - | make | orbitPlayer(20,   0, 10); |  | 170 |  |
| gameactions | `numpad1` | control | make | IDACTION_QUICKCHAT | 1.000000 | 183 |  |
| gameactions | `numpad2` | control | make | IDACTION_QUICKCHAT | 2.000000 | 184 |  |
| gameactions | `numpad3` | control | make | IDACTION_QUICKCHAT | 3.000000 | 185 |  |
| gameactions | `numpad4` | control | make | IDACTION_QUICKCHAT | 4.000000 | 186 |  |
| gameactions | `numpad5` | control | make | IDACTION_QUICKCHAT | 5.000000 | 187 |  |
| gameactions | `numpad6` | control | make | IDACTION_QUICKCHAT | 6.000000 | 188 |  |
| gameactions | `numpad7` | control | make | IDACTION_QUICKCHAT | 7.000000 | 189 |  |
| gameactions | `numpad8` | control | make | IDACTION_QUICKCHAT | 8.000000 | 190 |  |
| gameactions | `numpad9` | control | make | IDACTION_QUICKCHAT | 9.000000 | 191 |  |
| gameactions | `numpad0` | control | make | IDACTION_QUICKCHAT | 10.000000 | 192 |  |
| gameactions | `numpad-` | control | make | IDACTION_QUICKCHAT | 11.000000 | 193 |  |
| gameactions | `numpad+` | control | make | IDACTION_QUICKCHAT | 12.000000 | 194 |  |
| gameactions | `f5` | control | make | IDACTION_TOGGLE_CHAT_DISPLAY |  | 202 |  |
| gameactions | `f6` | control | make | IDACTION_TELL_ALL |  | 203 |  |
| gameactions | `f7` | control | make | IDACTION_TELL_TEAM |  | 204 |  |
| gameactions | `f8` | control | make | IDACTION_TELL_TARGET |  | 205 |  |
| gameactions | `f1` | - | make | IDACTION_TOGGLE_HUD_CONFIG |  | 208 |  |
| gameactions | `space` | - | make | IDACTION_RESPAWN |  | 213 |  |
| gameactions | `r` | alt | make | IDACTION_RESPAWN |  | 214 |  |
| gameactions | `c` | control | make | IDACTION_PILOT_CAMERA |  | 219 |  |
| gameactions | `o` | control | make | IDACTION_ORBIT_CAMERA |  | 220 |  |
| gameactions | `v` | control | make | IDACTION_ORBIT_CAMERA |  | 221 |  |
| gameactions | `b` | - | make | IDACTION_PILOT_CAMERA |  | 222 |  |
| gameactions | `numlock` | - | make | IDACTION_PAUSE |  | 228 |  |
| gameactions | `f9` | - | make | IDACTION_TOGGLE_HUD_CONFIG |  | 233 |  |
| gameactions | `f11` | - | make | IDACTION_TOGGLE_PREF_CONFIG |  | 234 |  |
| gameactions | `f12` | - | make | IDACTION_TOGGLE_SCOREBOARD |  | 235 |  |

### HG.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Line 18: `newActionMap( cameraorbit )` empties the `cameraorbit` map: the lines `_defCamera.cs` put in it are gone.

| Map | Key | Modifiers | Event | Action | Value | Line | Earlier line on this key |
|---|---|---|---|---|---|---|---|
| cameraorbit | `z` | - | make | IDACTION_SPEED | -1.0 | 24 |  |
| cameraorbit | `z` | - | break | IDACTION_SPEED | 0.0 | 25 |  |
| cameraorbit | `z` | shift | make | IDACTION_SPEED | +1.0 | 26 |  |
| cameraorbit | `z` | shift | break | IDACTION_SPEED | 0.0 | 27 |  |
| cameraorbit | `left` | control | make | IDACTION_YAW | +1.0 | 28 |  |
| cameraorbit | `right` | control | make | IDACTION_YAW | -1.0 | 29 |  |
| cameraorbit | `left` | control | break | IDACTION_YAW | 0.0 | 30 |  |
| cameraorbit | `right` | control | break | IDACTION_YAW | 0.0 | 31 |  |
| herc | `up` | - | make | IDACTION_SPEED | 1.0 | 70 | same as _defKeyboard.cs:28 |
| herc | `up` | - | break | IDACTION_SPEED | 0.0 | 71 | same as _defKeyboard.cs:29 |
| herc | `down` | - | make | IDACTION_SPEED | -1.0 | 72 | same as _defKeyboard.cs:30 |
| herc | `down` | - | break | IDACTION_SPEED | 0.0 | 73 | same as _defKeyboard.cs:31 |
| herc | `left` | - | make | IDACTION_YAW | +1.0 | 74 | same as _defKeyboard.cs:24 |
| herc | `left` | - | break | IDACTION_YAW | 0.0 | 75 | same as _defKeyboard.cs:25 |
| herc | `right` | - | make | IDACTION_YAW | -1.0 | 76 | same as _defKeyboard.cs:26 |
| herc | `right` | - | break | IDACTION_YAW | 0.0 | 77 | same as _defKeyboard.cs:27 |
| herc | `1` | - | make | IDACTION_STOP |  | 79 | replaces _defKeyboard.cs:59 |
| herc | `2` | - | make | IDACTION_SPEED | 0.2 | 80 | replaces _defKeyboard.cs:60 |
| herc | `3` | - | make | IDACTION_SPEED | 0.3 | 81 | replaces _defKeyboard.cs:61 |
| herc | `4` | - | make | IDACTION_SPEED | 0.4 | 82 |  |
| herc | `5` | - | make | IDACTION_SPEED | 0.5 | 83 |  |
| herc | `6` | - | make | IDACTION_SPEED | 0.6 | 84 |  |
| herc | `7` | - | make | IDACTION_SPEED | 0.7 | 85 | replaces _defKeyboard.cs:131 |
| herc | `8` | - | make | IDACTION_SPEED | 0.8 | 86 | replaces _defKeyboard.cs:132 |
| herc | `9` | - | make | IDACTION_SPEED | 0.9 | 87 | replaces _defKeyboard.cs:133 |
| herc | `0` | - | make | IDACTION_SPEED | 1.0 | 88 | replaces _defKeyboard.cs:134 |
| herc | `=` | - | make | IDACTION_SPEED | 1.0 | 89 | replaces _defKeyboard.cs:57 |
| herc | `=` | - | break | IDACTION_SPEED | 0.0 | 90 |  |
| herc | `-` | - | make | IDACTION_SPEED | -1.0 | 91 | replaces _defKeyboard.cs:58 |
| herc | `-` | - | break | IDACTION_SPEED | 0.0 | 92 |  |
| herc | `p` | - | make | IDACTION_REACTOR |  | 93 |  |
| herc | `left` | control | make | IDACTION_LOOK_X | 1.0 | 95 |  |
| herc | `left` | control | break | IDACTION_LOOK_X | 0.0 | 96 |  |
| herc | `right` | control | make | IDACTION_LOOK_X | -1.0 | 97 |  |
| herc | `right` | control | break | IDACTION_LOOK_X | 0.0 | 98 |  |
| herc | `up` | control | make | IDACTION_LOOK_Y | 1.0 | 99 |  |
| herc | `up` | control | break | IDACTION_LOOK_Y | 0.0 | 100 |  |
| herc | `down` | control | make | IDACTION_LOOK_Y | -1.0 | 101 |  |
| herc | `down` | control | break | IDACTION_LOOK_Y | 0.0 | 102 |  |
| herc | `enter` | - | make | IDACTION_WEAPON_ADJ | 1.0 | 107 | replaces _defKeyboard.cs:115 |
| herc | `space` | - | make | IDACTION_FIRE | 1.0 | 108 | same as _defKeyboard.cs:63 |
| herc | `space` | - | break | IDACTION_FIRE | 0.0 | 109 | same as _defKeyboard.cs:64 |
| herc | `\\` | - | make | IDACTION_WEAPON_MODE_SELECT |  | 110 |  |
| herc | `f` | - | make | IDACTION_TARGET_ADJ_FRIENDLY | +1.0 | 112 | replaces _defKeyboard.cs:73 |
| herc | `t` | - | make | IDACTION_TARGET_ADJ_ENEMY | 1.0 | 113 | replaces _defKeyboard.cs:69 |
| herc | `t` | shift | make | IDACTION_TARGET_ADJ_ENEMY | -1.0 | 114 |  |
| herc | `e` | - | make | IDACTION_TARGET_CLOSEST_ENEMY |  | 115 |  |
| herc | `1` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 0 | 117 |  |
| herc | `2` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 1 | 118 |  |
| herc | `3` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 2 | 119 |  |
| herc | `numpad8` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.000 | 124 | replaces _defKeyboard.cs:17 |
| herc | `numpad7` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.125 | 125 |  |
| herc | `numpad4` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.25 | 126 | replaces _defKeyboard.cs:13 |
| herc | `numpad1` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.375 | 127 |  |
| herc | `numpad2` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.5 | 128 | replaces _defKeyboard.cs:19 |
| herc | `numpad3` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.625 | 129 |  |
| herc | `numpad6` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.75 | 130 | replaces _defKeyboard.cs:15 |
| herc | `numpad9` | - | make | IDACTION_SHIELD_ROTATION_SET | 0.875 | 131 |  |
| herc | `numpad0` | - | make | IDACTION_SHIELD |  | 132 | replaces _defKeyboard.cs:21 |
| herc | `prior` | - | make | IDACTION_SHIELD_TRACK | 0.0 | 134 | replaces _defKeyboard.cs:91 |
| herc | `numpad5` | - | make | IDACTION_SHIELD_FOCUS_SET |  | 135 | replaces _defKeyboard.cs:22 |
| herc | `home` | - | make | IDACTION_SHIELD_FOCUS_ADJ | 0.1 | 136 | replaces _defKeyboard.cs:89 |
| herc | `end` | - | make | IDACTION_SHIELD_FOCUS_ADJ | -0.1 | 137 | replaces _defKeyboard.cs:94 |
| herc | `delete` | - | make | IDACTION_SHIELD_ROTATION_ADJ | 0.125 | 138 | same as _defKeyboard.cs:93 |
| herc | `insert` | - | make | IDACTION_SHIELD_ROTATION_ADJ | -0.125 | 139 | replaces _defKeyboard.cs:90 |
| herc | `r` | - | make | IDACTION_SENSOR_RANGE_TOGGLE |  | 145 | replaces _defKeyboard.cs:109 |
| herc | `n` | - | make | IDACTION_NAVPOINT_NEXT |  | 146 | same as _defKeyboard.cs:81 |
| herc | `n` | shift | make | IDACTION_NAVPOINT_PREV |  | 147 | same as _defKeyboard.cs:82 |
| herc | `tab` | - | make | IDACTION_CROUCH | 1.0 | 149 | replaces _defKeyboard.cs:54 |
| herc | `tab` | - | break | IDACTION_CROUCH | 0.0 | 150 |  |
| herc | `7` | alt | make | IDACTION_USE_SPECIAL | 0 | 152 |  |
| herc | `8` | alt | make | IDACTION_USE_SPECIAL | 1 | 153 |  |
| herc | `9` | alt | make | IDACTION_USE_SPECIAL | 2 | 154 |  |
| herc | `0` | alt | make | IDACTION_USE_SPECIAL | 3 | 155 |  |

### Joystick.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### Key_Mouse_DigiJoy.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### Keyboard.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.

| Map | Key | Modifiers | Event | Action | Value | Line | Earlier line on this key |
|---|---|---|---|---|---|---|---|
| herc | `w` | - | make | IDACTION_LOOK_Y | +1.0 | 23 |  |
| herc | `s` | - | make | IDACTION_LOOK_Y | -1.0 | 24 | replaces _defKeyboard.cs:78 |
| herc | `w` | - | break | IDACTION_LOOK_Y | 0.0 | 25 |  |
| herc | `s` | - | break | IDACTION_LOOK_Y | 0.0 | 26 | replaces _defKeyboard.cs:79 |
| herc | `a` | - | make | IDACTION_LOOK_X | +1.0 | 27 |  |
| herc | `d` | - | make | IDACTION_LOOK_X | -1.0 | 28 |  |
| herc | `a` | - | break | IDACTION_LOOK_X | 0.0 | 29 |  |
| herc | `d` | - | break | IDACTION_LOOK_X | 0.0 | 30 |  |
| herc | `s` | shift | make | IDACTION_SPOT | 1 | 32 |  |
| herc | `s` | shift | break | IDACTION_SPOT | -1 | 33 |  |
| herc | `e` | - | make | IDACTION_TARGET_SELECTED |  | 35 |  |
| herc | `up` | - | make | IDACTION_LOOK_Y | +1.0 | 38 | replaces _defKeyboard.cs:28 |
| herc | `down` | - | make | IDACTION_LOOK_Y | -1.0 | 39 | replaces _defKeyboard.cs:30 |
| herc | `up` | - | break | IDACTION_LOOK_Y | 0.0 | 40 | replaces _defKeyboard.cs:29 |
| herc | `down` | - | break | IDACTION_LOOK_Y | 0.0 | 41 | replaces _defKeyboard.cs:31 |
| herc | `left` | - | make | IDACTION_LOOK_X | +1.0 | 42 | replaces _defKeyboard.cs:24 |
| herc | `right` | - | make | IDACTION_LOOK_X | -1.0 | 43 | replaces _defKeyboard.cs:26 |
| herc | `left` | - | break | IDACTION_LOOK_X | 0.0 | 44 | replaces _defKeyboard.cs:25 |
| herc | `right` | - | break | IDACTION_LOOK_X | 0.0 | 45 | replaces _defKeyboard.cs:27 |

### Keyboard_Mouse.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, `_defJoystick.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### MW.cs

Runs: `_gameActions.cs`, `_defKeyboard.cs`, `_defCamera.cs`, then its own lines.

| Map | Key | Modifiers | Event | Action | Value | Line | Earlier line on this key |
|---|---|---|---|---|---|---|---|
| cameraorbit | `z` | - | make | IDACTION_SPEED | -1.0 | 26 |  |
| cameraorbit | `z` | - | break | IDACTION_SPEED | 0.0 | 27 |  |
| cameraorbit | `z` | shift | make | IDACTION_SPEED | +1.0 | 28 |  |
| cameraorbit | `z` | shift | break | IDACTION_SPEED | 0.0 | 29 |  |
| cameraorbit | `left` | control | make | IDACTION_YAW | +1.0 | 30 |  |
| cameraorbit | `right` | control | make | IDACTION_YAW | -1.0 | 31 |  |
| cameraorbit | `left` | control | break | IDACTION_YAW | 0.0 | 32 |  |
| cameraorbit | `right` | control | break | IDACTION_YAW | 0.0 | 33 |  |
| herc | `up` | - | make | IDACTION_LOOK_Y | -1.0 | 73 | replaces _defKeyboard.cs:28 |
| herc | `up` | - | break | IDACTION_LOOK_Y | 0.0 | 74 | replaces _defKeyboard.cs:29 |
| herc | `down` | - | make | IDACTION_LOOK_Y | +1.0 | 75 | replaces _defKeyboard.cs:30 |
| herc | `down` | - | break | IDACTION_LOOK_Y | 0.0 | 76 | replaces _defKeyboard.cs:31 |
| herc | `left` | - | make | IDACTION_YAW | +1.0 | 77 | same as _defKeyboard.cs:24 |
| herc | `left` | - | break | IDACTION_YAW | 0.0 | 78 | same as _defKeyboard.cs:25 |
| herc | `right` | - | make | IDACTION_YAW | -1.0 | 79 | same as _defKeyboard.cs:26 |
| herc | `right` | - | break | IDACTION_YAW | 0.0 | 80 | same as _defKeyboard.cs:27 |
| herc | `tab` | - | make | IDACTION_CROUCH | 1.0 | 82 | replaces _defKeyboard.cs:54 |
| herc | `tab` | - | break | IDACTION_CROUCH | 0.0 | 83 |  |
| herc | `enter` | - | make | IDACTION_WEAPON_ADJ | 1.0 | 85 | replaces _defKeyboard.cs:115 |
| herc | `space` | - | make | IDACTION_FIRE | 1.0 | 86 | same as _defKeyboard.cs:63 |
| herc | `space` | - | break | IDACTION_FIRE | 0.0 | 87 | same as _defKeyboard.cs:64 |
| herc | `\\` | - | make | IDACTION_WEAPON_MODE_SELECT |  | 88 |  |
| herc | `1` | - | make | IDACTION_STOP |  | 90 | replaces _defKeyboard.cs:59 |
| herc | `2` | - | make | IDACTION_SPEED | 0.2 | 91 | replaces _defKeyboard.cs:60 |
| herc | `3` | - | make | IDACTION_SPEED | 0.3 | 92 | replaces _defKeyboard.cs:61 |
| herc | `4` | - | make | IDACTION_SPEED | 0.4 | 93 |  |
| herc | `5` | - | make | IDACTION_SPEED | 0.5 | 94 |  |
| herc | `6` | - | make | IDACTION_SPEED | 0.6 | 95 |  |
| herc | `7` | - | make | IDACTION_SPEED | 0.7 | 96 | replaces _defKeyboard.cs:131 |
| herc | `8` | - | make | IDACTION_SPEED | 0.8 | 97 | replaces _defKeyboard.cs:132 |
| herc | `9` | - | make | IDACTION_SPEED | 0.9 | 98 | replaces _defKeyboard.cs:133 |
| herc | `0` | - | make | IDACTION_SPEED | 1.0 | 99 | replaces _defKeyboard.cs:134 |
| herc | `=` | - | make | IDACTION_SPEED | +1.0 | 100 | replaces _defKeyboard.cs:57 |
| herc | `=` | - | break | IDACTION_SPEED | 0.0 | 101 |  |
| herc | `-` | - | make | IDACTION_SPEED | -1.0 | 102 | replaces _defKeyboard.cs:58 |
| herc | `-` | - | break | IDACTION_SPEED | 0.0 | 103 |  |
| herc | `s` | - | make | IDACTION_REACTOR |  | 104 | replaces _defKeyboard.cs:78 |
| herc | `prior` | - | make | IDACTION_SHIELD_TRACK | 0.0 | 111 | replaces _defKeyboard.cs:91 |
| herc | `numpad5` | - | make | IDACTION_SHIELD_FOCUS_SET |  | 112 | replaces _defKeyboard.cs:22 |
| herc | `home` | - | make | IDACTION_SHIELD_FOCUS_ADJ | 0.125 | 113 | replaces _defKeyboard.cs:89 |
| herc | `insert` | - | make | IDACTION_SHIELD_FOCUS_ADJ | -0.125 | 114 | replaces _defKeyboard.cs:90 |
| herc | `end` | - | make | IDACTION_SHIELD_ROTATION_ADJ | 0.125 | 115 | replaces _defKeyboard.cs:94 |
| herc | `delete` | - | make | IDACTION_SHIELD_ROTATION_ADJ | -0.125 | 116 | replaces _defKeyboard.cs:93 |
| herc | `numpad0` | - | make | IDACTION_SHIELD |  | 117 | replaces _defKeyboard.cs:21 |
| herc | `1` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 0 | 122 |  |
| herc | `2` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 1 | 123 |  |
| herc | `3` | alt | make | IDACTION_WEAPON_GROUP_SELECT | 2 | 124 |  |
| herc | `t` | - | make | IDACTION_TARGET_ADJ_ENEMY | 1.0 | 126 | replaces _defKeyboard.cs:69 |
| herc | `r` | - | make | IDACTION_TARGET_ADJ_ENEMY | -1.0 | 127 | replaces _defKeyboard.cs:109 |
| herc | `e` | - | make | IDACTION_TARGET_CLOSEST_ENEMY |  | 128 |  |
| herc | `q` | - | make | IDACTION_TARGET_SELECTED |  | 129 |  |
| herc | `r` | shift | make | IDACTION_SENSOR_RANGE_TOGGLE |  | 130 | same as _defKeyboard.cs:108 |
| herc | `n` | - | make | IDACTION_NAVPOINT_NEXT |  | 135 | same as _defKeyboard.cs:81 |
| herc | `v` | - | make | IDACTION_NAVPOINT_PREV |  | 136 |  |
| herc | `b` | - | make | IDACTION_NAVPOINT_SET | -1 | 137 |  |
| herc | `7` | alt | make | IDACTION_USE_SPECIAL | 0 | 138 |  |
| herc | `8` | alt | make | IDACTION_USE_SPECIAL | 1 | 139 |  |
| herc | `9` | alt | make | IDACTION_USE_SPECIAL | 2 | 140 |  |
| herc | `0` | alt | make | IDACTION_USE_SPECIAL | 3 | 141 |  |

### PantherXL.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.

| Map | Key | Modifiers | Event | Action | Value | Line | Earlier line on this key |
|---|---|---|---|---|---|---|---|
| herc | `1` | - | make | IDACTION_WEAPON_SELECT | 0.0 | 21 | replaces _defKeyboard.cs:59 |
| herc | `2` | - | make | IDACTION_WEAPON_SELECT | 1.0 | 22 | replaces _defKeyboard.cs:60 |
| herc | `3` | - | make | IDACTION_WEAPON_SELECT | 2.0 | 23 | replaces _defKeyboard.cs:61 |
| herc | `4` | - | make | IDACTION_WEAPON_SELECT | 3.0 | 24 |  |
| herc | `5` | - | make | IDACTION_WEAPON_SELECT | 4.0 | 25 |  |
| herc | `6` | - | make | IDACTION_WEAPON_SELECT | 5.0 | 26 |  |
| herc | `1` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 0.0 | 27 | same as _defKeyboard.cs:48 |
| herc | `2` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 1.0 | 28 | same as _defKeyboard.cs:49 |
| herc | `3` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 2.0 | 29 | same as _defKeyboard.cs:50 |
| herc | `4` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 3.0 | 30 | same as _defKeyboard.cs:51 |
| herc | `5` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 4.0 | 31 | same as _defKeyboard.cs:52 |
| herc | `6` | shift | make | IDACTION_WEAPON_GROUP_TOGGLE | 5.0 | 32 | same as _defKeyboard.cs:53 |
| herc | `w` | - | make | IDACTION_WEAPON_ADJ | +1.0 | 34 |  |
| herc | `w` | alt | make | IDACTION_WEAPON_ADJ | -1.0 | 35 |  |
| herc | `l` | - | make | IDACTION_WEAPON_MODE_SELECT | 0 | 36 | same as _defKeyboard.cs:55 |
| herc | `z` | - | make | IDACTION_WEAPON_GROUP_SELECT | 0 | 37 | replaces _defKeyboard.cs:110 |
| herc | `x` | - | make | IDACTION_WEAPON_GROUP_SELECT | 1 | 38 |  |
| herc | `c` | - | make | IDACTION_WEAPON_GROUP_SELECT | 2 | 39 | replaces _defKeyboard.cs:36 |

### Sidewinder.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### Sidewinder3DPro.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.

| Map | Key | Modifiers | Event | Action | Value | Line | Earlier line on this key |
|---|---|---|---|---|---|---|---|
| herc | `p` | - | make | IDACTION_REACTOR |  | 46 |  |

### ThunderPad.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### URGear.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### WingExtreme_Digital.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### WingmanLight.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

### WingmanWarrior.cs

Runs: `_gameActions.cs`, `_defCamera.cs`, `_defKeyboard.cs`, then its own lines.
 Its own lines bind no keyboard key (joystick, mouse or other devices only).

## 3. Keys no stock key-map line binds

Keys as `keyboardSetup.cs` names them (its name, or its lower-case character), against every keyboard line of
the 25 files, in any action map. A key is listed under a modifier when no stock line binds it with exactly that
modifier; stock `autoexec.cs`'s `alt` lines (section 4) are counted too. What the engine does with a key that
a line binds once without modifiers when it is pressed with one is not read here. A bare digit or sign in a
stock line (`7`, `"-"`) is counted as the main keyboard's key, not the numeric pad's (the pad's keys are
written `numpad7`, `numpad-` in the stock files).

| Modifier | Keys no stock line binds |
|---|---|
| - | `u` `o` `h` `` ` `` `\` `period` `/` `numpad*` `capslock` `f10` `scroll` the pad's `.` (`KEY_DECIMAL`, no name of its own) `f13` `f14` `f15` `numpadequals` `numpadcomma` `sysreq` |
| shift | `7` `8` `9` `0` `-` `=` `backspace` `tab` `q` `w` `e` `u` `i` `o` `p` `[` `]` `enter` `a` `d` `f` `h` `j` `k` `l` `;` `quote` `` ` `` `\` `x` `c` `v` `b` `m` `comma` `period` `/` `numpad*` `space` `capslock` `f2` `f3` `f4` `f5` `f6` `f7` `f8` `f10` `numlock` `scroll` `numpad7` `numpad8` `numpad9` `numpad-` `numpad4` `numpad5` `numpad6` `numpad+` `numpad1` `numpad2` `numpad3` `numpad0` the pad's `.` (`KEY_DECIMAL`, no name of its own) `f12` `f13` `f14` `f15` `numpadequals` `numpadenter` `numpadcomma` `numpad/` `sysreq` `home` `prior` `end` `next` `insert` `delete` |
| control | `7` `8` `9` `0` `-` `=` `backspace` `tab` `q` `w` `e` `y` `u` `i` `p` `[` `]` `enter` `a` `d` `f` `g` `h` `k` `l` `;` `quote` `` ` `` `\` `z` `n` `m` `comma` `period` `/` `numpad*` `space` `capslock` `numlock` `scroll` the pad's `.` (`KEY_DECIMAL`, no name of its own) `f13` `f14` `f15` `numpadequals` `numpadenter` `numpadcomma` `numpad/` `sysreq` `home` `prior` `end` `next` `insert` `delete` |
| alt | `-` `=` `backspace` `tab` `q` `e` `t` `y` `u` `i` `o` `p` `[` `]` `enter` `a` `s` `d` `f` `g` `h` `j` `k` `l` `;` `quote` `` ` `` `\` `z` `x` `c` `v` `b` `n` `m` `comma` `period` `/` `numpad*` `space` `capslock` `f2` `f3` `f4` `f6` `f7` `f8` `f9` `f10` `numlock` `scroll` `numpad7` `numpad8` `numpad9` `numpad-` `numpad4` `numpad5` `numpad6` `numpad+` `numpad1` `numpad2` `numpad3` `numpad0` the pad's `.` (`KEY_DECIMAL`, no name of its own) `f11` `f12` `f13` `f14` `f15` `numpadequals` `numpadenter` `numpadcomma` `numpad/` `sysreq` `home` `up` `prior` `left` `right` `end` `down` `next` `insert` `delete` |

Key words in stock lines that `keyboardSetup.cs` does not name: `\\`.

Left out of the list: the modifier keys themselves, `escape`, the Windows keys and the keys of Japanese
keyboards (`KEY_KANA` ... `KEY_STOP` in `keyboardSetup.cs`). `` ` `` (with `~`) is the key that opens the
console (`client-server.md` 3).

## 4. Stock `autoexec.cs`: key binds to script text

They run before any key map (`script-kinds.md` 4). The lines are 1.004's file; retail 1.000's has the same nine
`alt` camera binds three lines higher (31-39) and no `alt f5` line [S].

| Key | Modifiers | Event | Script text | Line |
|---|---|---|---|---|
| `1` | alt | make | `flybyCamera(5, -6, 40, 2);` | 34 |
| `2` | alt | make | `targetPrimaryCamera(-25, 12);` | 35 |
| `3` | alt | make | `targetSecondaryCamera(-25, 12);` | 36 |
| `4` | alt | make | `combatCamera(L, 50);` | 37 |
| `5` | alt | make | `orbitPlayer(20, 180, 20);` | 38 |
| `6` | alt | make | `orbitPlayer(20,   0, 20);` | 39 |
| `7` | alt | make | `orbitPlayer(20,  90, 20);` | 40 |
| `8` | alt | make | `orbitPlayer(20, 270, 20);` | 41 |
| `9` | alt | make | `focusCamera(player);` | 42 |
| `f5` | alt | make | `meModetoggle();` | 44 |
