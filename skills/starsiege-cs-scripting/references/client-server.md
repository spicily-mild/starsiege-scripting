# Client, server, console and GUI

**Home of:** everything that depends on which machine runs the line: `remoteEval`, joining and the drop, the console,
key binds, GUI. **Not here:** the mission lifecycle and running a server (`servers-and-lifecycle.md`).

Evidence tags as in SKILL.md. Almost everything here was worked out by the player community
after release (no stock script uses `remoteEval`), so most of it is [C]; the parts read from the
executable are marked [E].

## 1. Which side runs what

| Setup | Server | Client |
|---|---|---|
| Dedicated server (`$CmdLineServer` true) | yes | no |
| Hosted game | yes | yes, same process |
| Joined player | no | yes |

- Map scripts, callbacks, `order`, `setTeam`, spawning and scoring are server work.
- Quick chat, key binds, GUI code and the console run on the client. On a hosted game the console
  and binds start in client context, so wrap server work in `focusServer(); …; focusClient();`.
  Leaving out `focusClient()` leaves the host unable to chat or use the function keys.
  A map's `.cs` needs no `focusServer()` around its allows: stock maps call `allowVehicle("all", true)` bare, in
  `setDefaultMissionItems()` (`DM_City_on_the_Edge.cs`) [S]; the community's `focusserver(); ...; focusclient();` lines
  are typed at a host's console (`console_basics.txt`: "After typing focusServer(); You must type focusClient();") or
  written for both uses (`enableFlyers.cs`, run "at the top of your map's script" or from the console) [C].
- Tests a script can make:

| Test | Meaning |
|---|---|
| `$CmdLineServer` | dedicated server |
| `isObject(2048)` | true on a client (2048 is the server connection) [C]; not run on a server, where `getObjectId(0)` is 2048 too [R], so it may not tell the two apart |
| `isObject(MissionGroup)` false, `isObject(Ghostgroup)` true | a pure client joined to someone else |
| `getConnection(%player) == "LOOPBACK"` | that player is the host |
| `$server::MissionFileName == ""` | no mission loaded yet |

- Client identity: `getConnectedClient()` gives the client's own player number;
  `getNextObject("Squad", 0)` its own vehicle. `playerManager::playerNumToVehicleId` does not
  work on a pure client. A joined client does not know the server's map (`$missionName` is its own) [R, 1.003r].
  It has no `MissionGroup` either (the table above), and `getObjectId()` of a path under it froze the client
  (`patterns.md`, section 8): a path that is not there hangs a client, which is why a client script tests
  `isObject(MissionGroup)` (or the path) before it names one.
  The quick-chat scripts work round the missing command the other way: `playerManager::vehicleIdToPlayerNum()` does
  answer on the client, so `qcx::pidVid()` loops `for(%vid=8000;%vid<11000;%vid++)` until it gives the player number
  ("clientside playerNumToVehicleId doesn't work, loop instead", credited to Raven); a player who has left reads
  `getName(%pid) == "unknown"`; the client's own target is `getTargetId(getNextObject("squad", 0))` [C, [OF]Pincushion's
  `SQCGen.cs` 4.0, 1999-2002]. The same script finds its own player number by matching `getName()` with
  `$client::name` over `playerManager::getPlayerNum(%i)`, and notes the flaw itself: "what if someone else has your
  exact name?" [C].
- What the client runs when [R, 1.003r client, 2026-11-21]: at a join (the wait room, every entry to the vehicle bay)
  `loadPlayerPref()` and `InitQuickChat()`; at each spawn, and again when the map view closes, the engine calls
  `onCinematicStart()`. Joining is not spawning: vehicle actions wait for the spawn.
- The chat flood guard is the sender's own client [E, a reading of retail 1.000; R, 1.000 server, 1.003r client]: each chat sent by a chat hot key (and, by the reading, each typed one) is counted against `$chat::numConsecutiveAllowed` (5), `$chat::consecutiveThreshold` (5 s) and `$chat::mutePenalty` (15 s). In the run five quick-chat presses 0.6 s apart were sent; the sixth was not, and the chat showed `You will be muted for 15 secs for flooding the chat system`; a press 7 s later showed `... muted for 8 secs ...` (the time left: a press inside the mute does not lengthen it); one 18 s after the sixth was sent. A client that set `$chat::numConsecutiveAllowed = 100;` before the join sent all eight presses with no mute. The three variables read `""` until a script sets them: the defaults are the exe's own. Ten `say()` calls from a script in one loop all reached the chat: a script's `say()` does not pass through the guard. No stock script sets the three. What a server does with chat that arrives fast: not run, not read.
- Console commands typed on someone else's server affect only your own client; defining server
  callbacks there does nothing or crashes.

## 2. `remoteEval`

`remoteEval(target, Name, arg1, …)`, as the runs showed it [R, a 1.003r and a retail 1.000 server, a 1.003r client,
the same lines; in the wait room and after the drop alike]:

| Direction | Call | What runs on the other machine |
|---|---|---|
| client → server | `remoteEval(2048, Name, a, b)` | `remoteName(%senderPlayerNumber, a, b)` |
| server → client | `remoteEval(%player, Name, a, b)` | `remoteName(2048, a, b)` |

- The receiving side runs `remote` + `Name` (any `::` in `Name` is kept: `"RI::Thing"` ran `remoteRI::Thing`), with
  the sender's id first, then the arguments; a function named plain `Name` never runs, and with no `remoteName` the
  receiver's console prints `remoteName: Unknown command.` The handler runs after the sender's own script has
  returned, not inside the call; `remoteEval` returns `True` whether or not anything runs [R].
- [E] The receiving side builds the name the same way in the exe reading. The sender's `remoteEval` accepts the name plus
  at most 30 arguments, 512 bytes in all counting one terminator each; over either limit the call
  is **silently dropped**. Each string is cut to 255 characters on the wire
  (the M.I.B. ClientScript readme tells its users to split a longer script over two arguments [C]). A target of 0 or your
  own id prints `bad managerId`: on the server, `remoteEval(2048, ...)` and `remoteEval(0, ...)` printed
  `remoteEval: bad managerId.` and ran no handler, a player id with nobody connected printed nothing; every call
  returned `True` [R, 1.000, 1.003r and 1.004]; on a client, `remoteEval(0, ...)` and its own number print the same.
- The form `remoteEval(target, "eval", "Fn", args)` (the quick chats, Rock's ping) came back to the sender: the server's
  `remoteEval(2049, "eval", "ClaudeD", 9)` printed `remoteClaudeD: Unknown command.` on the **server's** console, and a
  client's `remoteEval(2048, "eval", "ClaudeC")` the same on the client's; neither side's `ClaudeC`/`ClaudeD` ran [R].
  The target's `remote` + `eval` is `remoteEval` itself, which sends `Fn` back: Rock's `remoteEval(%player, "eval",
  "PingReturn", %admin)` went to the client and came back to run the server's own `remotePingReturn`, and the quick
  chats' `remoteeval(2048, "eval", "ping")` ran the client's own `remoteping` [R, 1.003r and 1.004].
- Only `remote` + the word is ever looked up: with a plain `ClaudeP` alone on the receiver it printed
  `remoteClaudeP: Unknown command.`; the word `remoteClaudeQ` looked for `remoteremoteClaudeQ`; engine commands are not
  reached either (`say`, `echo`: `remotesay: Unknown command.`) [R, 1.003r and 1.004]. The word may be written bare,
  quoted, in lower case, in a variable, built with `@` or returned by a function: all six reached `RemoteClaudeCase` [R].
- The community's pairs work as written, each side holding its script: `Base_Command_to_Server.cs` /
  `Base_Command_to_Client.cs` (`RemoteCommandCheck` -> `RemoteRemoteCommandCheck` on the client, which answers with
  `CommandCheckPassed`), Rock's ping, the quick chats' ping, and Presto's `remoteEval(2048, say, 0, text)` once the server
  defines `remoteSay` [R, 1.003r and 1.004]. No script of the corpus defines that `remoteSay` [C].
- `Name` may be a bare word or a string; case does not matter.
- There is no "all clients" target. Loop over players to broadcast.
- Only the receiving side needs the function; the caller needs nothing installed.
- **Security** (caution that holds whatever the mechanism turns out to be). In the reading above any client can call
  any server function whose name starts with `remote`, with arguments of its choosing, as often as it likes. So in
  every server-side `remote…` function:
  1. check `%sender` is a real player (`%sender > 2048`) and, for anything privileged, that it
     passed a password check or is on an admin list kept on the server;
  2. never pass an argument into `eval`, `schedule`, `exec`, `export`, `fileWrite` or a file name
     unchecked: a crafted argument becomes code on the server;
  3. never define a `remoteEval`-reachable wrapper around `eval` itself;
  4. log failed attempts (`fileWrite`) and count them per player with `dataStore`.
  Client-side `remote…` functions should start with `if (%sender != 2048) return;`.
- Engine commands are reachable too: `remoteEval(2048, eval, "ping")` makes the server run
  `remoteEval(<sender>, "ping")` back, which calls the client's `remoteping()`. This round trip is
  the community's ping measurement (time it with `getSimTime()`).

Typical admin command, server side:

```
function remoteAdminKick(%sender, %password, %target)
{
   if (%sender <= 2048 || %password != $Admin::Password)
   {
      fileWrite("admin.log", append, getDate(), " ", getTime(), " bad admin password from ", getName(%sender));
      return;
   }
   if (%target > 2048 && getName(%target) != "")
      kick(%target, "Kicked by admin");
}
```

Client side, from a key bind: `remoteEval(2048, AdminKick, $myAdminPassword, $kickTarget);`.

## 3. The console

- **Enable it**: on the main menu click the small white mark under the decimal point of the
  version number (1.004), or put `console::enable(true);` in `autoexec.cs`. `~` toggles it. Ctrl+E and Ctrl+F (`IDACTION_EASY_CAMERA`, `IDACTION_FLY_CAMERA`): retail's
  `keyMaps\_gameActions.cs` binds neither (its camera keys are Ctrl+C, Ctrl+O and Ctrl+V: `stock-key-maps.md`); the
  betas' `_gameActions.cs` do (Oct 28 1998, lines 9-10; Jan 11 1999, lines 19-20; Oct 28's `_defKeyboard.cs` marks both
  `#debug only`), and so do key maps written in the `..., None);` form (the same two lines in 19 community and
  player files, a player's 12 KB `keyboard_mouse.cs` among them, lines 171-172) [S, pre-release; C]. In play on a 1.003r client they changed nothing, with the console enabled or never enabled, where Ctrl+J switched the ECM in the same run
  [R, 1.000 server]; in the same run Ctrl+V (`IDACTION_ORBIT_CAMERA`) gave the orbit camera and Ctrl+C
  (`IDACTION_PILOT_CAMERA`) the cockpit again, and Ctrl+E and Ctrl+F after them still changed nothing [R, 1.000 server,
  1.003r client]; a client with no key map of its own was not run.
- Input is one line: a whole `function name(%a) { … }` can be typed on one line and replaces the
  function at once. An empty body (`function vehicle::onAdd(%v) {}`) switches a handler off.
- `%locals` typed at the console live for that line only.
- Useful commands: `playerList();` (players and numbers), `allowWeapon(display, true);` (weapon
  id list, under `focusServer`), `echo(...)`, `exec("file.cs")`, `me();` (mission editor, on a
  hosted game: a community guide's advice [C]; `ME();` is called in stock `stdlib.cs` and is not in the command table). Page Up/Down scrolls.
- `$Console::logMode = 1;` writes the console to `console.log` in the game folder (it appends across launches)
  [R, 1.004, 2026-11-19]. `$Console::printLevel`, `$Console::Prompt`, `$Console::History` shape the console.
  Stock `console.cs` sets `$Console::History = 150;`, `$Console::Prompt = "% ";` and `$Console::LastLineTimeout = 3000;`
  for a command-line server, and `$Console::LastLineTimeout = 0;` near the end of every start-up [S]; by its name the
  time the newest console line stays on the screen (not run). An `echo()` goes to the console and the log.
- Loose `.cs` files in the game folder override the copies in `scripts.vol` [R, 1.004]; extract a stock
  file to change it.
- A client's own script goes in `Starsiege\scripts\` (where stock retail keeps `autoexec.cs` and `master.cs` loose [S])
  or in the main `Starsiege\` folder (where stock keeps the `Server_*.cs` files): community readmes use both
  (RocksSock.cs, GameInspector.cs in `scripts\`; RearView.cs, CDMenu.cs in the main folder; TerrainExporter.cs: "Copy
  this script to Starsiege's scripts folder, or its main directory") [C]; run it with `exec("name.cs");` from
  `autoexec.cs` or the console.
- `createSSMutex();` (stock `console.cs` calls it for every start that is not `-s`) makes a Windows mutex named `StarSiege`; when it exists already (another client is running) the game ends at once with exit code 1, before any window or further script line [E, retail 1.000]: one client per desktop. A dedicated server (`-s`) does not call it.

## 4. Key binding

Read from `SimInputPlugin` (cases from 0x5AE700; parsers 0x5B04D0, 0x5B0398, 0x5B06D8) and checked
against the 18 stock key maps [E, S].

**Which file runs.** The game runs `exec("keymaps\\" @ $client::InputConfig)`: the key map is
whichever `.cs` in `keyMaps\` the options screen chose (the setting is `$client::InputConfig`).
`_newKeyMap.cs` is the starting point for a new one; the stock maps `exec("_defKeyboard.cs")`,
`"_defCamera.cs"` and `"_gameActions.cs"` for shared bindings. `console.cs` runs
`keyboardSetup.cs`, which names the keys with `defineKey`.

**Action maps.** `newActionMap(name)` starts a map and empties it if it already exists;
`editActionMap(name)` adds to an existing one. `.sae` is appended to the name. Maps the engine
uses: `Herc` (every vehicle the player drives; Hercs, tanks and flyers all load `Herc.sae`),
`cameraOrbit`, `camera`, `editCamera`, `spline`, and `gameActions` (keys that work everywhere).
`bindAction` before either command prints "must call 'editActionMap' or 'newActionMap' first".
`saveActionMap("file.cs", map1, map2…)` writes maps back out as script: `saveActionMap("temp\\claude_maps.cs", "herc.sae", "cameraOrbit.sae");` wrote one file holding both maps, each under its own `NewActionMap("name.sae");` line followed by its `bindAction`/`bindCommand` lines, and printed `False` (no return value) [R, retail 1.000 client, lab TribesHints (a)].

**Adding a line to a key map.** A `bindAction` line binds when the file runs it, so a line added to a player's key map
goes anywhere below the file's `newActionMap(herc);` (stock `_newKeyMap.cs` line 1); a file of its own, run after the
key map, opens with `editActionMap(herc);` so the map is added to, not emptied, and is run by an `exec` line in the
key map, as stock does: `keyMaps\Keyboard_Mouse.cs` runs `exec( "_defKeyboard.cs" );` (line 16, whose line 9 is
`newActionMap( Herc );`), then `exec( "_defJoystick.cs" );` (line 22, whose line 9 is `editActionMap( Herc );`), then
binds its own keys after `editActionMap( Herc );` (line 27). A key bound twice: the line run last
decided what a left press did in a run (stock `WingmanLight.cs`'s shift + `button0` lines bound after a key map's
plain `button0` line took the plain left press's fire away) [R, 1.000 server, 1.003r client]. On `mouse0`, `button0` is
the left button and `button1` the right: stock `_newKeyMap.cs` binds `button0` to `IDACTION_FIRE` and `button1` to
`IDACTION_TARGET_SELECTED`, and the Pilot Guide says the left button fires and "The right mouse button targets vehicles
or buildings".
**Which keys each stock key map binds, and which keys none binds** (per modifier, with file and line): the generated
table `stock-key-maps.md` [S].
A `bindCommand` line for a mod's key goes the same way [C]: SSVote's `votingkeymap.cs` is stock `Keyboard_Mouse.cs`
with four lines added after its `editActionMap( Herc );` and mouse lines (`bindCommand(keyboard0, make, control, "Y", TO,
"remoteEval(2048, SSVote::VoteYes);");`); ][)ull's Player Admin (2000) ships `_PlayerAdmin.cs`, three `bindCommand`
lines and no action-map line, for the keymaps folder, and its readme says to open "the keymap you use (found by
pressing f11 in-game)" and add `exec("_PlayerAdmin.cs");` "to the bottom of the file". Dynamix's own key binds to
script text are the nine `bind( keyboard, make, alt, ...)` camera lines of stock `autoexec.cs`, which runs before any
key map (`script-kinds.md` 4). Which map a `bind` or `bindCommand` with no action map opened goes into, and whether a
key map's `newActionMap()` later removes it, is not read and was not run.

**`bindAction(device, event, [modifiers…,] key, TO, IDACTION_X [, value] [, options…])`**

| Part | Accepted words |
|---|---|
| device | `keyboard`, `mouse`, `joystick`, `device`, optionally numbered (`keyboard0`, `joystick1`); no number = 0 |
| event | `make` (press), `break` (release); **axes take no event**: `bindAction(joystick, xaxis, TO, …)` |
| modifiers | `shift`, `control`, `alt` (either side) or `l_shift`, `r_shift`, `l_control`, `r_control`, `l_alt`, `r_alt` |
| key | a quoted character (`"a"`, `"0x0d"`) or a name from `keyboardSetup.cs`: `escape backspace tab enter space capslock up down left right home end prior next insert delete f1`–`f15 numpad0`–`numpad9 numpad+ numpad- numpad* numpad/ numpadenter numpadequals numlock scroll lshift rshift lcontrol rcontrol lalt ralt comma period quote sysreq win app` |
| button / axis | `button0`…, `xaxis yaxis zaxis rxaxis ryaxis rzaxis slider`, POV hats `pov xpov ypov upov dpov lpov rpov` (a trailing number is allowed: `xaxis0`) |
| after `TO` | the action tag (bare `IDACTION_…`, a number), then an optional number (the value sent), then any of `Flip`, `Center`, `Square`, `Cube`, `DeadZone <0–1>`, `Scale <0–1>`, `Value`, `None` (case does not matter; `DeadZone` and `Scale` are clamped to 0–1; default scale 1) |

A wrong device or event part prints "malformed 'Device section'"; a bad word after `TO` prints
"malformed 'TO section'" and the binding is dropped. The action tags are listed in
`action.strings.cs`; `actiontable.cs` gives each one its default button values and axis settings
(`icDefaultButtonAction`, `icDefaultAxialAction`) and says which actions each map type allows
(`icNewActionMapType`, `icActionAllowed`), which is what the options screen offers.

Stock patterns:

```
newActionMap(herc);
bindAction(keyboard0, make, "up", TO, IDACTION_SPEED, 1.0);
bindAction(keyboard0, break, "up", TO, IDACTION_SPEED, 0.0);    // make/break pair = hold to act
bindAction(mouse0, xaxis0, TO, IDACTION_LOOK_X, Flip, Scale, 0.5);
bindAction(joystick, yaxis, TO, IDACTION_PITCH, deadzone, 0.1, center, square);
```

| Other command | Use |
|---|---|
| `bindCommand(device, make\|break, [mods,] key, TO, "script text;")` | run script text on a key (same device and key words) |
| `bind(...)`, `unbind(device, make\|break, [mods,] key)` | the older form; remove a binding |
| `defineKey(KEY_NAME, "lower", "upper", "name")` | name a key; hex values must be quoted (`"0x1b"`); 1.004, not in retail 1.000 |
| `postAction(vehicle, IDACTION_X, value)` | send an action from script [C]: to a vehicle that exists, never the player; without the value it prints its usage and does nothing [R, 1.003r client] |
| `inputActivate(joystick0)` / `inputDeactivate(...)` | switch input devices on and off |

Bound text runs on the client; community scripts reach the server with `remoteEval` (section 2).

What some stock keys do [R, 1.003r client, 1.000 server, real keys]: F9 (`IDACTION_TOGGLE_HUD_CONFIG`,
`keyMaps\_gameActions.cs` line 57) opens the box "Hud Prefs" and frames every meter: `Cycle Colors`, `Shields`, `Timer
1:`-`3:`, `Internals:`, `Radar:`, `Target:`, `Status:`, `Weapon:`, `Aim Sys:`, `Mesgs:`; no `$pref::` for HUD size or
style is in the exe's name table [E]; no key the test client pressed (Page Down/Up, Down, Up, Home, Insert,
Delete, Tab, Space, Right, Enter, clicks) changed a line of it. F11 (`IDACTION_TOGGLE_PREF_CONFIG`, "Preference Config Dialog
on/off", stock `_gameActions.cs` line 58) opens the box "Sim Prefs" and a second F11 shuts it: INPUT CONFIGURATION, 2D AUDIO VOLUME,
3D AUDIO VOLUME, CD AUDIO VOLUME, GAMMA and the four detail sliders, the `$pref::` values of `defaultPrefs.cs`
(`script-kinds.md` section 4) by their labels; Page Down scrolls it; no line is about the HUD. PgUp (`IDACTION_SHIELD_FOCUS_ADJ, "0.2"`, `_defKeyboard.cs` line 91) moved the
shield meter's two numbers from 50 / 50 to 59 / 40, 69 / 30, 79 / 20; Delete (`IDACTION_SHIELD_ROTATION_ADJ, "0.125"`,
line 93) turned the focus line and both numbers 45 degrees left round the ring each time, the numbers unchanged (a
Shield Modulator fitted: the data skill). The meter by what is fitted (three Talons from one vehicle file, a test client
alone, PgUp then Delete): no shield generator, no meter at all (the weapon panel still lists `Shield Amplifier On`); a
generator (Standard Shield Generator 300) and no Modulator, the ring and `SHIELDS: 100%` only, no line, no numbers, and
PgUp and Delete changed nothing; the Modulator 840 added, the line and `50 / 50`, PgUp `59 / 40`, Delete the 45 degrees
[R, 1.000 server, 1.003r client; a generator or Modulator destroyed in play not run]. N (`IDACTION_NAVPOINT_NEXT`, line 81) labels a nav marker `nav point (148 m)`,
the bare words though the marker has an object name (a script-made marker; one placed in the `.mis` is labelled by its string tag, `Nav Alpha (57 m)`: `commands.md`), about 3 m under the server's `getDistance`; under 125 m a flat
green mark is drawn on the ground at it. Without N there was no label, with or without `setNavMarker` (`commands.md`).

## 5. GUI

| Command | Use |
|---|---|
| `GuiPushDialog(simCanvas, "file.dlg")` / `GuiPopDialog(simCanvas, 0)` | open and close a dialog |
| `Control::setText(ctrl, text)`, `Control::getText`, `Control::setValue`, `Control::getValue`, `Control::setVisible(ctrl, bool)`, `Control::setActive(ctrl, bool)`, `Control::performClick` | named controls |
| `TextList::clear(ctrl)`, `TextList::addLine(ctrl, text)` | list controls |
| `Popup::clear(ctrl)`, `Popup::addLine(ctrl, text, id)`, `Popup::setSelected(ctrl, id)`, `Popup::getSelected(ctrl)` | pop-up lists [E: registered when a pop-up control is added]; 1.004, not in retail 1.000 |
| `clientCursorOn()`, `clientCursorOff()`, `setCursor(simCanvas, "file.bmp")` | mouse cursor |
| `localMessageBox(text)`, `screenShot(simCanvas)`, `setFSResolution(simCanvas, "640x480")` | `setFSResolution` in play changes the drawn size at once and prints `False` (no return value); the HUD meters kept one size in game pixels at 640x480, 1024x768 and 1440x960 (shield meter 116x94, radar 241x137, reticle 64x64), only their places moved; the Options screen's FULL SCREEN RESOLUTION, OK, is saved to `defaultPrefs.cs` (`$pref::GWC::SIM_FS_WIDTH`, `$pref::GWC::SIM_FS_HEIGHT`) at the quit [R, 1.003r client, 1.000 server]. `screenShot` writes `Temp\sshot0000.bmp`, then the next number (24-bit, the drawn size) [R] |
| `isGfxDriver(simCanvas, Glide)`, `setFullscreenDevice(simCanvas, Glide)`, `isFullscreenMode(simCanvas)` | the display devices are named `Software`, `Glide` and `OpenGL`, the values `$pref::GWC::SIM_FS_DEVICE` takes. `isGfxDriver()` says whether the canvas has a device of that name, not which one is drawing: Starsiege Nova lists its "Detected Graphic Renderers" with it and picks the device to set (`if(isGfxDriver(simcanvas,OpenGL)) { $pref::GWC::SIM_FS_DEVICE = "OpenGL"; setFullscreenDevice( simCanvas, OpenGL ); } else if(isGfxDriver(simcanvas,Glide)) ...`, `Nova_start.cs`) [C]; on a client drawing with OpenGL, a Glide wrapper's `glide2x.dll` in the game folder, it read `True` for all three names [R, retail 1.000 client]. `setFullscreenDevice()` sets the device: stock `console.cs` calls `setFullscreenDevice( simCanvas, Glide );` where it starts up the GUI, at every start that is not a command-line server [S]. The pref alone, set by a script at the main menu before a join, left the game drawing with the device it had (the `defaultPrefs.cs` row of `script-kinds.md`, section 4) [R, retail 1.000 client]. `isFullscreenMode(simCanvas)` read `TRUE` in play, the game shown in a window by the DxWnd wrapper [R, the same run] |
| `loadObject(name, file)` then `addToSet(playGui, name)` | add a saved GUI piece to the play screen; remove with `deleteObject("playGui\\name")` |

**How a `Control::` command finds its control** [E, retail 1.000]: the first argument is read as a number first; a
non-zero number (`1234`, `"1234"`, also a name starting with digits such as `"2ndList"`, read as tag 2) is looked up
as a **tag**, anything else as a **name**, not case-sensitive. The search covers every control of every loaded GUI on
the client (also a dialog or screen not on show), as long as the control exists; with two of one name or tag the older
one wins. Not found: nothing is printed and every one of these commands returns `""`. Found: each setter returns
`True`, also when the control is of a class it cannot change; `getValue` gives `False` for a class with no value;
`getText` gives `""` for a non-text control; `performClick` sends one mouse-down, no mouse-up. A getter given two
arguments prints its usage line and returns `True` without changing anything [E]. Seen for `Control::getValue`
[R, 1.003r client, 1.000 server]: with two arguments it printed `Control::getValue(control);`, then returned
`True` for a control that exists (`PlayGui`, in play) and `""` for a name not found; with one, `PlayGui` gave `False`, a
name not found `""` with no line. In play `PlayGui` is found; `WaitRoomGui` (found in the wait room) and `simCanvas` are
not. The rest of this paragraph is not seen in a run.

Hooks the GUI calls [E]: when a button-type control is pressed (`ActiveCtrl::onAction` 0x5CF2D0)
the engine first evaluates the console command typed into the control in the GUI editor, then
calls `<controlName>::onAction()` (no arguments) if the control has a name and the function
exists, then passes the control's message id to its parent. A mission-editor pop-up calls
`<popupName>::onSelect(%text, %id)`, with `("", -1)` when nothing is selected (0x561368). GUI
roots are named `simCanvas`, `playGui` and `spectateGui`. Stock forms [S]:
`GuiLoadContentCtrl(simCanvas, "play.gui")` replaces the whole screen,
`GuiPushDialog(simCanvas, "newmission.gui")` opens a dialog on top,
`GuiSendRootMessage(simCanvas, 110004)` sends a message id to the root, `cursorOn(simCanvas)`.
Control names may be bare or quoted (`Control::setVisible(AddVolume, true)`,
`TextList::AddLine("NameList", text)`).

**Values the game keeps for a client script** (each `$` name the engine writes or reads, from the stock scripts that use it) [S]: `$Client::InMapView` is true while the map view is open and `$Client::InCommandMenu` while the command menu is: stock `training2.cs`'s `checkForMapUp(%arg)` compares `$Client::InMapView == %arg` once a second (a `schedule` of itself) to wait for the trainee to open or close the map, and after ten checks with no change calls `enterMap()` (or `exitMap()`) again, which repeats the instructor's prompt and schedules the check anew (the stock way to wait for this: no event for it is known), `training4.cs`'s `checkForCommandMenu(%arg)` the same for the menu (no callback for either is used by any stock script). `$Client::DropPointName` holds the full path of the drop point the player starts at: `CC1.cs` reads it in `onSPClientInit()` (through its `init()` and `initNavPoints()`, so it is set by then), compares it with `"MissionGroup\\DropPointGroup1\\001"` (the path with backslashes, doubled inside the quotes) and lights that nav marker (`setNavMarker($nav001, true, -1);`, where `$nav001 = myGetObjectId("MissionGroup\\NavPoints\\001");`, a wrapper of `getObjectId()` that `CC1.cs`, `CA1.cs` and `CA2.cs` each define for themselves; plain `getObjectId()` does the same). `$Client::TrainingMissionStatus` is set by the training scripts (`training_fns.cs`: `"IN_PROGRESS"`, `"ALL_COMPLETED"`, `"ONE_OR_MORE_FAILED"`); no script reads it, the engine does [E]. `$muteComputer = true;` at the top of campaign `HE1.cs` and in `ca0.cs`'s start-up mutes, by its name, the computer's voice; the HUD reads it [E]. `$Gui::ServerCreated` is set by `server.cs` (and `newmission.cs`): true when `serverDelegate` was made, false when no port could be had, in which case a hosted game runs `eval($Gui::OnErrScreen);` and sends the error message `110004` to the canvas, a dedicated one echoes "Could not obtain port number". `$Gui::ResumeNoFade = true;`, set by a client script, skips the fade from black once: at the next return to play from the wait room (Esc, YES, then JOIN GAME) the view was at full brightness at once, where a rejoin otherwise fades in over about 3 s, HUD included; the game then reads it back `False`, and the rejoin after that faded again. Opening the map view sets it `True` by itself; closing it with Esc showed no fade and read `False` after. The EXIT CONFIRMATION box answered NO, the F9 and F11 screens: no fade when they closed [R, 1.000 server, 1.003r client]. No script of the corpus names it. The game writes the `$Client::` values into `playerPrefs.cs` with the rest (`$Client::InMapView = "False";`).

**The frame hook and the game's counters.** The client calls the script function `Game::EndFrame()` at the end of every frame. Stock `show.cs` (run by `console.cs`) defines it three times, each inside another function, so that calling that function changes what is done every frame ("// redefine end frame script"): `show()` holds an empty one, and `show.cs` calls `show();` at once; `showFPS()` one that runs `echo($ConsoleWorld::FrameRate);`; `showGfxSW()` one that echoes the frame rate with `$GFXMetrics::EmittedPolys`, `$GFXMetrics::RenderedPolys` and `$GFXMetrics::textureSpaceUsed` [S]. PlagueDog's RearView Camera uses it the same way: while its rear-view window is on the play screen, its `game::endframe()` puts the `easycamera` over the player's vehicle at every frame (`SetPosition(easycamera, GetPosition($Client_Vehicle, X), GetPosition($Client_Vehicle, Y), GetPosition($Client_Vehicle, Z)+$RVHeight, ...);`), and when the window goes it defines the hook empty again, `function game::endframe(){}` [C]. A test client's own `Game::EndFrame()` ran for the 90 s of each run on a joined client and printed a line each second [R, retail 1.000 and 1.003r clients]. It is called once per frame drawn, on every screen: at the main menu (about 1,460 calls a second), in the wait room (about 1,100), in play (about 12.5, the frame rate there) and in the map view (about 1,440) [R, retail 1.000 client, lab ClientFrameHook (a)]; a dedicated server with nobody joined calls it too, at a steady 21.6 a second, whatever the `$ConsoleWorld::FrameRate` it reads (37k-61k fps) [R, retail 1.000 server, lab ClientFrameHook (b)]. `echo()` in it prints only to the console. It runs at every frame, so keep it short, and define it empty when its job is done. `$ConsoleWorld::FrameRate` holds text with its unit (`12.36 fps`), `$ConsoleWorld::msecsPerFrame` the time of a frame in milliseconds (`80.87`) [R, retail 1.000 client]. The polygon counters are the names in Dynamix's aliases in stock `loadshow.cs`, all commented out (`//alias( showTerrain, show, S:'$GridMetrics::VisibleSquares', V:'$GridMetrics::TransformedVertices', P:'$GridMetrics::RenderedPolys' );`; `console.cs` has `//exec ("loadShow.cs" );`) [S]. They are empty until a script sets `$Console::updateMetrics = true;`: with it `$GridMetrics::VisibleSquares` and `$GridMetrics::RenderedPolys` held the terrain squares and terrain polygons of a frame (21554 and 12016 on a flat map with 2.7 km of ground ahead, 7934 and 4302 zoomed in), `$GridMetrics::TransformedVertices` 0, `$GFXMetrics::EmittedPolys` 0 in most lines and 83 to 91 in the rest; the frame rate with the switch on was the same as without [R, retail 1.000 client, OpenGL]. Set back to `false`, the counters stop being written: the `$GridMetrics::` values kept their last values (they did not read empty), the `$GFXMetrics::EmittedPolys` read 0 [R, retail 1.000 client, lab ClientFrameHook (c); one run, nothing moving]. The same counts on the 1.003r client [R]. On a 1.003r client `$ITRMetrics::NumRenderedInteriors` and `$GFXMetrics::RenderedPolys` read empty, the switch not set [R]. What a client's frame rate follows: `script-kinds.md`, section 9 ("Sensorable"). **`$ConsoleWorld::Eval`**: stock `console.cs` runs `show.cs` (line 68) and then defines `showGfxSW()` again (line 194), so the `showGfxSW()` in effect is not `show.cs`'s frame hook but `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::EmittedPolys, ...);";`, script text in a variable (the same line in the October 1998 beta; the mission editor's "showGfx Software" entry calls it, `winmissioneditor.cs`) [S]. On a joined client in play the engine ran none of it: neither a test `echo()` put in the variable by script nor the text `showGfxSW()` sets printed a line in 10 s each, at about 11 fps [R, retail 1.000 client, one run; not run: with the console open, on a hosting client]. A script that wants a line every frame uses `Game::EndFrame()`.

## 6. Add-ons that extend the language

Many community scripts need **Memstar** (`mem.dll` plus a `Memstar` folder in the game folder),
which adds commands the stock game does not have:

- strings: `String::left`, `String::right`, `String::len`, `String::length`, `String::toLower`,
  `String::toUpper`, `String::trim`, `String::char`, `String::explode`, `chr(n)`;
- drawing on the HUD: `glSetFont`, `glDrawString`, `glRectangle`, `glColor4ub`, `glDrawTexture`,
  `glGetStringDimensions`, with `ScriptGL::playGui::onPreDraw()` / `onPostDraw()` hooks;
- `memstar::dumpaddons()`, used as the "is Memstar present" test.

Do not use these unless the user says the add-on is installed on every machine that runs the
script; say so when a script depends on it. When checking such a script, pass
`--allow "String::*" --allow "gl*" --allow "memstar::*"` to `cs_lint.py`.

## 7. Joining, spawning and the drop hook

- **A player and the vehicle are two objects.** The player is a separate object that acts as the pilot of a vehicle
  object, and a player joining a server and the player's vehicle appearing happen at different times. A command that
  works only on a vehicle (ECM on or off, component toggles, radar modes) never works when posted to the player: it
  works only on a vehicle that exists. So `postAction(vehicle, IDACTION_..., value)`
  (cloak `IDACTION_CAMOUFLAGE`, `IDACTION_ECM_TOGGLE`, `IDACTION_THERMAL_DIFFUSER_TOGGLE`, radar `IDACTION_SENSOR_MODE_TOGGLE`,
  shield focus...) goes to a vehicle that exists, never to the player, and a join is not a spawn: a client script that acts
  at a join (the engine calls `InitQuickChat()` on the client after `JOIN:`) must still wait for the vehicle. On the client
  the own vehicle is `getNextObject("squad", 0)` ({GotLag?}'s GLClient.cs, SQCGen) [C], tested before use with `if(isObject(getnextobject(squad,0)))` (Starsiege Nova's `Nova_Lib.cs`, before its `postAction(getnextobject(squad,0), IDACTION_ZOOM_ADJ, -1)`; TargetInfo the same) [C]. Every client script of the corpus that finds its own vehicle uses this one form, the group written bare (`Squad`) or quoted (`"squad"`): 20 files in ten packs (GLClient.cs, SQCGen, the quickchat.cs of RavensQchats and SentsQchats, RearView.cs, TargetInfo.cs, TargetInfoGL.cs, VirtualHud.cs, RocksSock.cs, Starsiege Nova) [C]. Most wrap it in a helper: `function ClientVeh() { return GetNextObject("squad",0); }` (GLClient.cs), `qcx::clientVid()` (SQCGen: "credit to GotLag"), `findMyVehicle()` (RavensQchats' quickchat.cs: "Thanks to {GotLag?} for the simplified version"). The same quickchat.cs keeps the older way beside it, `oldFindMyVehicle()`: `for(%i=8000;%i<10000;%i++)` until `playermanager::vehicleidtoplayernum(%i)` equals `nameToId()` [C]. The client's target is `getTargetId(getNextObject(squad, 0))` (RocksSock.cs: "Fulgore showed me this little trick.  It returns the vehicleID of whoever I have targeted.  The other 'correct' function-call only works on the server I guess."; TargetInfo.cs, VirtualHud.cs) [C]; TargetInfoGL.cs draws only `if((!IsObject(MissionGroup)) && (IsObject(Ghostgroup)) && (IsObject(GetNextObject(Squad,0))) && ...)` [C]. The single-player scripts walk the `PLAYERSQUAD` group instead: `while(%cm = getNextObject(getObjectId("PLAYERSQUAD"),%cm))` (stock `missionStdLib.cs`, campaign `ce4.cs`) [S]. The target's name on the client: `GetVehicleHudName(GetTargetID(GetNextObject(Squad,0)))!="Unknown"` (TargetInfoGL.cs), `gethudname(%close)` (RavensQchats' quickchat.cs) [C]. Its id there is the client's own, not the server's: the same vehicle was 8241 on the server and 8247 on the client, in both runs [R, 1.000 server, 1.003r client]; on the client `getPosition(<that id>, rot)` reads the vehicle's heading, within 0.0001 of the server's reading once a turn stopped [R, retail 1.000 server and client, lab ClientData]. `getVehicleName` returns `False`
  for an object that is not a vehicle [R, 1.003r]. `postAction` needs its value: without one it prints its usage and
  does nothing [R, 1.003r client]. Example: `examples/claude_spawn_setup.cs`.
- **A scripted `drop()` is not a player's drop** [R, 1.003r]. A client can join by script
  (`joinServer($client::ConnectTo, "", "Join.gui");`, the menu's own call) and then call the pair at the end of stock
  `newmission.cs`, `GuiLoadContentCtrl("simCanvas", "play.gui"); drop();`: the server makes the vehicle, but it never runs
  `onMissionStart` and the keys do not work. What counts as a drop-in is the wait room's JOIN GAME button, pressed by a
  player. No script of the corpus joins and drops from start-up; the rig that showed this was built for testing. **`$client::autoDrop`** (the game writes `$client::autoDrop = "true";` as the first line of the client's `playerPrefs.cs`) does not drop a player in by itself: set `true` or `false` before `joinServer`, a client that never pressed JOIN GAME stayed in the wait room, no vehicle, no `onMissionStart`, as with it unset; nor did it bring a new vehicle after the player's vehicle was destroyed (`"true"`, `true` and `1` alike: the camera stayed over the wreck). With **`false`**, JOIN GAME starts the mission (`onMissionStart` runs) but the player gets no vehicle: no `vehicle::onAdd`, `playerNumToVehicleId()` empty, a still view with no HUD; Space (`IDACTION_RESPAWN`) brought none in 90 s; ctrl+O (`IDACTION_ORBIT_CAMERA`, stock `_gameActions.cs` line 19) put an orbit camera on a vehicle in the world ("Control: Camera"), the arrow keys turned it [R, retail 1.000 server, 1.003r client]. So `false` joins a player as an onlooker (a reading, not tested further: how such a player then drops in was not found). Not run: on the host of a non-dedicated game, or with a server-side setting.
- **The client's drop hook** [R, a client's log]: joining and dropping in are separate. At a join the client runs
  `joinServer`/`connect`, then in the wait room `clientCursorOn()`, `playerPrefs.cs`, `InitQuickChat()` and
  `setHudTimer(...)` (these run at the join, before any vehicle: seen with a player waiting in the wait room); at the drop (the button that also starts the server's `onMissionStart` on the first drop)
  `Building map`, `clientCursorOff()`, then the engine calls `onCinematicStart()` on the client ("Unknown command" when undefined: a joined
  client has no missionStdLib.cs). A client script that defines `onCinematicStart()` runs at every drop, when the vehicle
  exists, and again each time the map view closes [R, 1.003r]; at a mission change with the client still joined it is not called: the client enters the vehicle bay (`loadPlayerPref()` runs again), and `onCinematicStart()` comes once at its next drop [R, retail 1.000 server, 1.003r client, lab CinematicHook]: make such a hook one-shot, as the example does; in a game hosted from that client, missionStdLib.cs's empty one replaces it at each mission load. Dynamix's comment on that empty one: "called immediately after the player enters the sim. This call is valid only for cinematics. Do not use for multiplayer or single player" [S, `missionStdLib.cs`]; so the makers meant the callback for cinematics; the drop hook above rests on what the runs showed. One community multiplayer map defines it, for a cinematic, run once behind a `$cinStart` flag (`MartianNight.cs`) [C].

## 8. `remoteEval`: what holds for every script that uses it

The mechanism is section 2 [R]. Any machine joined to the game can call any `remote…` function the other side defines:
the engine applies no name filter [E]. So check who is asking before acting (Rock's `remoteRocksRemote(%player, %code,
...)` checks `%player.admin` first [C]) and never pass text that came from a player into `eval`, `schedule`,
`fileWrite` or a file name.
