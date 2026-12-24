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
  Leaving out `focusClient()` leaves the host unable to chat or use the function keys [C, `console_basics.txt`].
  A map's `.cs` needs no `focusServer()` around its allows: retail 1.000's stock scripts call `allowVehicle("all", true)`
  bare, in `setDefaultMissionItems()` (`multiplayerStdLib.cs`, `DM_City_on_the_Edge.cs`, `CTF_City_on_the_Edge.cs`); the
  1.004 patch left that function empty in `multiplayerStdLib.cs` and took it out of the two maps [S]. The community's
  `focusserver(); ...; focusclient();` lines are typed at a host's console (`console_basics.txt`: "After typing
  focusServer(); You must type focusClient();") or written for both uses (`enableFlyers.cs`, run "at the top of your
  map's script" or from the console) [C].
- Tests a script can make:

| Test | Meaning |
|---|---|
| `$CmdLineServer` | dedicated server (stock `console.cs` sets it for `-s`) [S] |
| `isObject(2048)` | true on a client (2048 is the server connection) [C]; not run on a server, where `getObjectId(0)` is 2048 too [R, 1.003r and 1.000], so it may not tell the two apart |
| `isObject(MissionGroup)` false, `isObject(Ghostgroup)` true | a pure client joined to someone else [C, `TargetInfoGL.cs`] |
| `getConnection(%player) == "LOOPBACK"` | that player is the host [C, Starsiege Nova's `Nova_NetLib.cs`, `BoPstdlib.cs`] |
| `$server::MissionFileName == ""` | no mission loaded yet [C, `qban.cs`: "no mission yet"] |

- **Client identity.** `getConnectedClient()` gives the client's own player ID; `getNextObject("Squad", 0)` its own
  vehicle (section 7). `playerManager::playerNumToVehicleId` does not work on a pure client. A joined client does not
  know the server's map (`$missionName` is its own) [R, 1.003r].
- **A joined client has no server world.** It has no `MissionGroup` (the table above), and `getObjectId()` of a path
  under it froze the client (`patterns.md`, section 8): a client script tests `isObject(MissionGroup)` (or the path)
  before it names one. **Fourteen commands look only in the server's world and do not test that there is one.** Do not
  call them on a joined client: beside that freeze [R], the code says that the script breaks off at the call, with no
  message, and the lines below it never run [E, 1.004; not run]. They are `getObjectId`, `getObjectName`, `getDistance`,
  `getGroupDistance`, `getTeam` of a vehicle, `isShutdown`, `isCloaked`, `isGroupDestroyed`, `getCurrentTargetID`,
  `getShieldDirStr`, `getVehicleNavMarkerId`, `getVehicleNavMarkerLocation`, `squawkEnabled`, `SquadVictoryYell`. What
  client scripts use instead [C]: `getTeam(%player)` with a player ID (Raven's quick chat), `getTargetId()` (section 7),
  and for a distance two `getPosition()` readings (Raven's `ravensFindDistance()`). Starsiege Nova replaces `getTeam()`
  with its own, "which actually works on the client side": `inspectObject(%id);` then `return $inspector::objectTeam;`
  [C, `Nova_LibExt.cs`].
- **A player's machine knows only what is near him** [E, 1.004; not run]: in a network game the vehicles inside a square
  around his own, 1,200 m along the map's x and y (up to 1,700 m across a corner), and the shots within about 1,000 m
  that are in front of him or coming his way. From farther off he gets only what every player must have (nav points),
  the nearest enemy player when no enemy is in reach, and what `forceScope()` holds (`commands.md` 2). An object that
  gets too far away is deleted on his machine and made anew when it comes back. So a client script tests an id it has
  kept with `isObject()`, and cannot find a vehicle that is far away. At most 1,024 objects are held for one player; one
  more is not shown, with no message.
- **A place read on a client is a little old.** While a vehicle drives, the server has it 1.5 to 6.9 m further along
  than the player's own machine does; standing still, both agree [R, 1.004; R, retail 1.000 server, 1.003r client]. A
  script that measures a distance or judges a race does it on the server.
- **A StaticShape is sent to every player at any distance,** unlike a vehicle [E, 1.004; not run]. It is still drawn
  only within 85 percent of the visible distance (`script-kinds.md` 9, "How far a player sees").
- **The quick-chat scripts find players from the client** with `playerManager::vehicleIdToPlayerNum()`, which does
  answer there: `qcx::pidVid()` loops `for(%vid=8000;%vid<11000;%vid++)` until it gives the player ID ("clientside
  playerNumToVehicleId doesn't work, loop instead", credited to Raven); a player who has left reads
  `getName(%pid) == "unknown"`; the script finds its own player ID by matching `getName()` with `$client::name` over
  `playerManager::getPlayerNum(%i)`, and notes the flaw itself: "what if someone else has your exact name?" [C,
  [OF]Pincushion's `SQCGen.cs` 4.0].
- What the client runs when [R, 1.003r client]: at a join (the wait room, every entry to the vehicle bay)
  `loadPlayerPref()` and `InitQuickChat()`; at each spawn, and again when the map view closes, the engine calls
  `onCinematicStart()`. Joining is not spawning: vehicle actions wait for the spawn.
- **The chat flood guard is the sender's own client** [E, retail 1.000; R, 1.000 server, 1.003r client]. Each chat
  sent by a chat hot key (and, by the reading, each typed one) counts against `$chat::numConsecutiveAllowed` (5
  chats), `$chat::consecutiveThreshold` (5 s) and `$chat::mutePenalty` (15 s). The next chat inside the time is not
  sent, and the chat shows `You will be muted for 15 secs for flooding the chat system`; a press during the mute does
  not lengthen it. The three variables read `""` until a script sets them, and the defaults are the exe's own; no
  stock script sets them. A client that sets `$chat::numConsecutiveAllowed = 100;` before the join is not muted. A
  script's `say()` does not pass through the guard (ten in one loop all reached the chat). A host answers a
  flood with `kick()`.
- Console commands typed on someone else's server affect only your own client; defining server
  callbacks there does nothing or crashes.

## 2. `remoteEval`

`remoteEval(target, Name, arg1, …)`, as the runs showed it [R, a 1.003r and a retail 1.000 server, a 1.003r client,
the same lines; in the wait room and after the drop alike]:

| Direction | Call | What runs on the other machine |
|---|---|---|
| client → server | `remoteEval(2048, Name, a, b)` | `remoteName(%senderPlayerNumber, a, b)` |
| server → client | `remoteEval(%player, Name, a, b)` | `remoteName(2048, a, b)` |

- **The receiving side runs `remote` + `Name`,** with the sender's id first, then the arguments; any `::` in `Name`
  is kept (`"RI::Thing"` ran `remoteRI::Thing`). A function named plain `Name` never runs, and with no `remoteName`
  the receiver's console prints `remoteName: Unknown command.` The handler runs after the sender's own script has
  returned, not inside the call; `remoteEval` returns `True` whether or not anything runs [R, 1.003r and 1.000].
- **Only `remote` + the word is ever looked up:** with a plain `MyPlain` alone on the receiver it printed
  `remoteMyPlain: Unknown command.`; the word `remoteMyFull` looked for `remoteremoteMyFull`; engine commands are not
  reached (`say`, `echo`: `remotesay: Unknown command.`) [R, 1.003r and 1.004]. The word may be written bare,
  quoted, in any case, in a variable, built with `@` or returned by a function: all six reached the server's
  `RemoteMyCase` [R, 1.003r and 1.004].
- **The limits** [E]: the sender's `remoteEval` accepts the name plus at most 30 arguments, 512 bytes in all counting
  one terminator each; over either limit the call is **silently dropped**. Each string is cut to 255 characters on
  the wire (the M.I.B. ClientScript readme tells its users to split a longer script over two arguments [C]).
- **A target of 0 or your own id does nothing:** on the server, `remoteEval(2048, ...)` and `remoteEval(0, ...)`
  printed `remoteEval: bad managerId.` and ran no handler; a player id with nobody connected printed nothing; every
  call returned `True` [R, 1.000, 1.003r and 1.004]. On a client, `remoteEval(0, ...)` and its own number print the
  same.
- **`remoteEval(target, "eval", "Fn", args)` comes back to the sender** (the quick chats, Rock's ping): the target's
  `remote` + `eval` is `remoteEval` itself, which sends `Fn` back. Rock's `remoteEval(%player, "eval", "PingReturn",
  %admin)` went to the client and came back to run the server's own `remotePingReturn`; the quick chats'
  `remoteeval(2048, "eval", "ping")` ran the client's own `remoteping` [R, 1.003r and 1.004]. So the server's
  `remoteEval(2049, "eval", "MyFnD", 9)` printed `remoteMyFnD: Unknown command.` on the server's own console [R,
  1.003r]. This round trip, timed with `getSimTime()`, is the community's ping measurement [C].
- The community's pairs work as written, each side holding its script: `Base_Command_to_Server.cs` /
  `Base_Command_to_Client.cs` (`RemoteCommandCheck` -> `RemoteRemoteCommandCheck` on the client, which answers with
  `CommandCheckPassed`), Rock's ping, the quick chats' ping, and Presto's `remoteEval(2048, say, 0, text)` once the
  server defines `remoteSay` [R, 1.003r and 1.004]. No script of the corpus defines that `remoteSay` [C].
- There is no "all clients" target. Loop over players to broadcast.
- Only the receiving side needs the function; the caller needs nothing installed.
- **A call is not lost on the way, and calls arrive in the order they were sent** [E, 1.004; not run]: the game sends
  one again until the other side has it. So a long text can be split over several calls.
- **Security.** Any client can call any server function whose name starts with `remote`, with arguments of its
  choosing [R, 1.003r and 1.000]; the engine applies no name filter [E]. So in every server-side `remote…` function:
  1. check `%sender` is a real player (`%sender > 2048`) and, for anything privileged, that it
     passed a password check or is on an admin list kept on the server (Rock's `remoteRocksRemote(%player, %code,
     ...)` checks `%player.admin` first [C]);
  2. never pass an argument into `eval`, `schedule`, `exec`, `export`, `fileWrite` or a file name
     unchecked: a crafted argument becomes code on the server;
  3. never define a `remoteEval`-reachable wrapper around `eval` itself;
  4. log failed attempts (`fileWrite`) and count them per player with `dataStore`.
  Client-side `remote…` functions should start with `if (%sender != 2048) return;`.

An admin command as a community library writes it, the BoP map pack's `BoPstdlib.cs` [C]: `remoteLogin(%player,
%password)` sets `%player.isAdmin = true` when `ADM::auth()` accepts the name and password, and `remoteKick(%player)`
kicks the sender's current target (quoted without the unauthorised-attempt announcement and log line, and without the
kick announcement to all; that log line names an unset `%name`, a slip in the original):

```
function remoteKick(%player)
{
  if ( %player.isAdmin != true ) {
    return;
  }
  %herc = playerManager::playerNumToVehicleId(%player);
  %targetHerc = getCurrentTargetID(%herc);
  if ( %targetHerc == 0 ) {
    say(%player,0,$REMOTE::RKickNoTarget);
    return;
  }
  %targetPlayer = playerManager::VehicleIdToPlayerNum(%targetHerc);
  if ( %targetPlayer == 0 ) {
    say(%player,0,$REMOTE::RKickIsNotPlayer);
    return;
  }
  if ( %targetPlayer.isAdmin == true ) {
    say(%player,0,$REMOTE::RKickIsAdmin);
    return;
  }
  kick(%targetPlayer,$REMOTE::RKickedText);
}
```

From the client, by the table above: `remoteEval(2048, Login, $myAdminPassword);` once, then `remoteEval(2048, Kick);`
from a key bind. The password goes over the wire once, not with every command.

## 3. The console

- **Enable it**: on the main menu click the small white mark under the decimal point of the
  version number (1.004), or put `console::enable(true);` in `autoexec.cs`. `~` toggles it.
- **Ctrl+E and Ctrl+F (`IDACTION_EASY_CAMERA`, `IDACTION_FLY_CAMERA`) do nothing on a stock client,** with the console
  enabled by `Console::enable(true);` in `autoexec.cs` or never enabled [R, 1.003r client, 1.000 server]. Not run: the
  console enabled by the main menu's mark. The engine writes three keyboard makes into `gameActions.sae` itself, each
  replacing what a key map bound there: Esc `IDACTION_EXIT_SIM`, Ctrl+E and Ctrl+F. It does so when the play screen
  changes, when the in-game preferences box runs a key map and when it closes, and when the map is pushed (other maps,
  `herc.sae`, are not written). The two camera actions act only when the engine's own console flag is set, which a
  hidden button of the GUI sets [E, retail 1.000 and 1.004]. Two stock keys marked "Debug only" ask the same flag:
  Shift+F9 draws vehicles and objects in the rough shape (`coll0` in the `.dts` file) that shots and bumps are tested
  against, Shift+F11 draws outlines [S, `_gameActions.cs`; E, 1.004; not run]. Retail key maps bind neither Ctrl+E nor
  Ctrl+F (their camera keys are Ctrl+C, Ctrl+O and Ctrl+V: `stock-key-maps.md`); the betas' `_gameActions.cs` and some
  community key maps do [S, pre-release; C]. A key map binds its own actions in `gameActions` to other keys. Not run: a
  client with no key map of its own.
- Input is one line: a whole `function name(%a) { … }` can be typed on one line and replaces the
  function at once. An empty body (`function vehicle::onAdd(%v) {}`) switches a handler off.
- `%locals` typed at the console live for that line only.
- Useful commands: `playerList();` (players and their IDs), `allowWeapon(display, true);` (weapon
  id list, under `focusServer`), `echo(...)`, `exec("file.cs")`, `me();` (mission editor, on a
  hosted game: a community guide's advice [C]; `ME();` is called in stock `stdlib.cs` and is not in the command table). Page Up/Down scrolls.
- `$Console::logMode = 1;` writes the console to `console.log` in the game folder (it appends across launches)
  [R, 1.004]. `$Console::printLevel`, `$Console::Prompt`, `$Console::History` shape the console;
  `$Console::LastLineTimeout` (milliseconds) is how long the newest console line stays on the screen. Stock
  `console.cs` sets `$Console::History = 150;`, `$Console::Prompt = "% ";` and `$Console::LastLineTimeout = 3000;` for
  a command-line server, and `$Console::LastLineTimeout = 0;` near the end of every start-up [S]. An `echo()` goes to
  the console and the log.
- Loose `.cs` files in the game folder override the copies in `scripts.vol` [R, 1.004]; extract a stock
  file to change it.
- A client's own script goes in `Starsiege\scripts\` (where stock retail keeps `autoexec.cs` and `master.cs` loose [S])
  or in the main `Starsiege\` folder (where stock keeps the `Server_*.cs` files): community readmes use both
  (RocksSock.cs, GameInspector.cs in `scripts\`; RearView.cs, CDMenu.cs in the main folder; TerrainExporter.cs: "Copy
  this script to Starsiege's scripts folder, or its main directory") [C]; run it with `exec("name.cs");` from
  `autoexec.cs` or the console.
- **One client per desktop:** `createSSMutex();` (stock `console.cs` calls it for every start that is not `-s`) makes
  a Windows mutex named `StarSiege`; when it exists already (another client is running) the game ends at once with
  exit code 1, before any window or further script line [E, retail 1.000; R, 1.003r and 1.004]. A dedicated server
  (`-s`) does not call it. With both `createSSMutex();` calls taken out of the second client's `console.cs`, a second
  client runs beside the first, and two such clients joined one server and both dropped in [R, 1.003r clients, retail
  1.000 server]; with a DxWnd wrapper in its folder the second client ends before any window, exit code 0 [R, 1.003r].

## 4. Key binding

Read in the exe's input code and checked against the 18 stock key maps [E, S].

**Which file runs.** The exe's options screen and in-game preferences box (F11) run the key map named in
`$client::InputConfig` (saved in `playerPrefs.cs`), as if by `exec(strcat("keymaps\\", $client::InputConfig));`; the
options screen chooses it among the `.cs` files of `keyMaps\` [E]. No script line does it, so an edited key map runs
again when it is chosen there [E]. The game also runs it by itself at the main menu, right after `playerPrefs.cs`, at
every start and on the way back from a server, but not at a join [R, 1.004, 1.003r and 1.000 clients; the way back,
1.003r]: an edited key map counts after a restart. `_newKeyMap.cs` is the starting point for a new one; the stock maps
`exec("_defKeyboard.cs")`, `"_defCamera.cs"` and `"_gameActions.cs"` for shared bindings. `console.cs` runs
`keyboardSetup.cs`, which names the keys with `defineKey`.

**Action maps.** `newActionMap(name)` starts a map and empties it if it already exists;
`editActionMap(name)` adds to an existing one. `.sae` is appended to the name. Maps the engine
uses: `Herc` (every vehicle the player drives; Hercs, tanks and flyers all load `Herc.sae`),
`cameraOrbit`, `camera`, `editCamera`, `spline`, and `gameActions` (keys that work everywhere).
`bindAction` before either command prints "must call 'editActionMap' or 'newActionMap' first".
`saveActionMap("file.cs", map1, map2…)` writes maps back out as script: `saveActionMap("temp\\my_maps.cs", "herc.sae",
"cameraOrbit.sae");` wrote one file holding both maps, each under its own `NewActionMap("name.sae");` line followed by
its `bindAction`/`bindCommand` lines, and printed `False` (no return value) [R, retail 1.000 client].

**Adding a line to a key map.**
- **A line binds when its file runs,** so a line added to a player's key map goes anywhere below the file's
  `newActionMap(herc);` (stock `_newKeyMap.cs` line 1).
- **A file of its own opens with `editActionMap(herc);`,** so the map is added to, not emptied, and is run by an
  `exec` line at the end of the key map, as stock does: `keyMaps\Keyboard_Mouse.cs` runs `exec( "_defKeyboard.cs" );`
  (line 16, whose line 9 is `newActionMap( Herc );`), then `exec( "_defJoystick.cs" );` (line 22, whose line 9 is
  `editActionMap( Herc );`), then binds the mouse after `editActionMap( Herc );` (line 27): the left button fires, the
  right one is `IDACTION_TARGET_SELECTED`, the middle one `IDACTION_TARGET_CLOSEST_ENEMY` (lines 31-34) [S], so a
  player on this map needs no line of his own for them.
- **A key bound twice: on the left mouse button the line run last decided what a press did** [R, 1.000 server, 1.003r
  client]. Not run: other keys. Stock `WingmanLight.cs`
  binds `bindAction( mouse0, make, shift, button0, TO, IDACTION_FIRE, -1.0 );` with its `break` at 0.0 (lines 29-30):
  bound after a key map's plain `make, button0` line, they took the plain left button's fire away, and a shift + left
  press fired nothing and stopped a running posted fire; with the plain lines bound again after them, shift + left
  fired like a plain press. So binding `WingmanLight.cs`'s lines after a key map takes the left button's fire away.
- **A shift binding on the keyboard is a binding of its own:** stock `keyMaps\_defKeyboard.cs` binds `n` to
  `IDACTION_NAVPOINT_NEXT` (line 81) and `shift, n` to `IDACTION_NAVPOINT_PREV` (line 82) [S]. Not run: whether a
  mouse button keeps the two apart.
- On `mouse0`, `button0` is the left button and `button1` the right: stock `_newKeyMap.cs` binds `button0` to
  `IDACTION_FIRE` and `button1` to `IDACTION_TARGET_SELECTED`, and the Pilot Guide says the left button fires and "The
  right mouse button targets vehicles or buildings".
- **Which keys each stock key map binds, and which keys none binds** (per modifier, with file and line): the
  generated table `stock-key-maps.md` [S].
- **A `bindCommand` line for a mod's key goes the same way** [C]: SSVote's `votingkeymap.cs` is stock
  `Keyboard_Mouse.cs` with four lines added after its `editActionMap( Herc );` and mouse lines (`bindCommand(keyboard0,
  make, control, "Y", TO, "remoteEval(2048, SSVote::VoteYes);");`); ][)ull's Player Admin (2000) ships
  `_PlayerAdmin.cs`, three `bindCommand` lines and no action-map line, for the keymaps folder, and its readme says to
  open "the keymap you use (found by pressing f11 in-game)" and add `exec("_PlayerAdmin.cs");` "to the bottom of the
  file". Dynamix's own key binds to script text are the nine `bind( keyboard, make, alt, ...)` camera lines of stock
  `autoexec.cs` (and, in 1.004, its alt-f5 `meModetoggle();` line), which runs before any key map (`script-kinds.md` 4).
- **A player changes a `bindCommand` key in its file, never on the key page of the options.** Opening that page with
  such a line in the key map can crash the game [R, 1.004]: it sorts its rows by the action's name, and a line of script
  has none [E, 1.004]. Editing such a key there can end the game too [E, 1.004; memstar's list of repairs names it, C;
  not run]. In play the key works. Tell players so in your readme.
- Stock key maps write a letter in lower case (`control, "c"`); SSVote writes `"Y"`. Not known: whether the case of a
  letter matters.
- Not known: which map a `bind` or `bindCommand` with no action map opened goes into, and whether a key map's
  `newActionMap()` later removes it.

**A chat line on a key.** In a file run at the end of the key map, as above, on a key no stock line binds with that
modifier (`stock-key-maps.md`, section 3: Ctrl+U is free); the `to` and channel are those of stock `quickchat.cs`,
whose header lists `"Everybody"`:

```
editActionMap(herc);
bindCommand(keyboard0, make, control, "u", TO, "say(\"Everybody\", 1, \"gg\");");
```

The stock way needs no bind: stock `_gameActions.cs` binds Ctrl+F1 to Ctrl+F9 to `IDACTION_QUICKCHAT` 1 to 9 (lines
29-37), and stock `quickchat.cs` defines `QuickChat1()` to `QuickChat9()` ("valid quick chat numbers are 1-9"), e.g.
`Say( "TargetTeam", 1, "You panic easily.", "M1_DM_youpanic.WAV" );` in `QuickChat5()` [S]. By the names, the action's
value n runs `QuickChat<n>()`; that link is not read in the exe. Key maps differ: `EarthSiege2.cs`, the one
stock map a player can choose that does not `exec` `_gameActions.cs`, has quick chats 1 to 9 on Ctrl and the number
pad's 1 to 9, and Ctrl+F5 is `IDACTION_TOGGLE_CHAT_DISPLAY` there (`stock-key-maps.md`) [S]. Plain F5 is the chat
display in `gameActions` and Scan Target in `herc`.

**`bindAction(device, event, [modifiers…,] key, TO, IDACTION_X [, value] [, options…])`**

| Part | Accepted words |
|---|---|
| device | `keyboard`, `mouse`, `joystick`, `device`, optionally numbered (`keyboard0`, `joystick1`); no number = 0 |
| event | `make` (press), `break` (release): Dynamix's `Docs\Input.txt`, “use the "make" to initiate the action, and "break" to turn it off” [S]. Stock selects the target under the reticle on the mouse button's release (`break`): a target is meant to stay selected, and nobody can hold a button to keep it, so it counts as selected on release and the fingers are free for the other keys. **Axes take no event**: `bindAction(joystick, xaxis, TO, …)` |
| modifiers | `shift`, `control`, `alt` (either side) or `l_shift`, `r_shift`, `l_control`, `r_control`, `l_alt`, `r_alt` |
| key | a quoted character (`"a"`, `"0x0d"`) or a name from `keyboardSetup.cs`: `escape backspace tab enter space capslock up down left right home end prior next insert delete f1`–`f15 numpad0`–`numpad9 numpad+ numpad- numpad* numpad/ numpadenter numpadequals numlock scroll lshift rshift lcontrol rcontrol lalt ralt comma period quote sysreq win app` |
| button / axis | `button0`…, `xaxis yaxis zaxis rxaxis ryaxis rzaxis slider`, POV hats `pov xpov ypov upov dpov lpov rpov` (a trailing number is allowed: `xaxis0`) |
| after `TO` | the action tag (bare `IDACTION_…`, a number), then an optional number (the value sent), then any of `Flip`, `Center`, `Square`, `Cube`, `DeadZone <0–1>`, `Scale <0–1>`, `Value`, `None` (case does not matter; `DeadZone` and `Scale` are clamped to 0–1; default scale 1) |

**A stick needs `Center`.** A stick's axis gives 0 to 1, and 0.5 when nobody touches it; `Center` turns that into -1 to
1 with 0 at rest [E, 1.004]. Every stick line of the stock key maps has it: `bindAction( joystick, xaxis, TO,
IDACTION_YAW, deadzone, 0.1, center, square );` (`Joystick.cs`) [S].

**Plug a controller in before the start.** The game lists the devices once, as `mouse0`, `keyboard0`, `joystick0`,
`joystick1`; `listInputDevices();` prints what it found [E, 1.004]. Windows shows it an Xbox pad as such a joystick,
with both triggers on one axis, `zaxis`: one moves it one way, the other back (as commonly reported; not run). Stock
`Joystick.cs` binds that axis to the zoom [S].

A wrong device or event part prints "malformed 'Device section'"; a bad word after `TO` prints
"malformed 'TO section'" and the binding is dropped. The action tags are listed in
`action.strings.cs`; `actiontable.cs` gives each one its default button values and axis settings
(`icDefaultButtonAction`, `icDefaultAxialAction`) and says which actions each map type allows
(`icNewActionMapType`, `icActionAllowed`), which is what the options screen offers.

**Two named actions do nothing:** `IDACTION_USE_PROJECTILE_CAM` ("Use Projectile Camera") and `IDACTION_AUTOTARGET`
("Autotarget on/off") have a name and a default row [S] but no code behind them [E, 1.004]. Some community key maps
bind the first (to `o`, Ctrl+P or F10) [C]: a dead key there is no fault of the map.

**A key for a fixed throttle** has a `make` line with a fraction and no `break` line:

```
bindAction( keyboard, make, 1, TO, IDACTION_STOP );
bindAction( keyboard, make, 2, TO, IDACTION_SPEED, 0.2 );     // 20 percent forward, and it stays there
```

Stock `MW.cs` and `HG.cs` bind 2 to 9 to 0.2 to 0.9 this way, 0 to full and 1 to the stop [S]. What the program then
does [E, 1.004; not run]:
- The throttle goes to 20 percent within about a third of a second and stays there when the key is let go. The reactor
  must be on.
- A Herc stands still when that share of its top speed is less than its lowest speed (`hercPos`, `minPosVel` against
  `maxForPosVel`: 3 of 25 m/s for the Apocalypse, so below 0.12).
- After one of these keys, letting go of the ordinary forward key no longer leaves the throttle where it has got to: it
  runs on to full until the stop key or another of these keys.

The same fraction posted from a script is another matter: `commands.md` 4, `postAction`.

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
| `bind(...)`, `unbind(device, make\|break, [mods,] key)` | the older form; remove a binding. To learn which number a joystick button has, bind each one to an `echo`: `bind(joystick0, make, button12, TO, "echo(button12);");` (PlagueDog's `Nova_GamepadLib.cs`) [C] |
| `defineKey(KEY_NAME, "lower", "upper", "name")` | name a key; hex values must be quoted (`"0x1b"`); since 1.003, not in retail 1.000 |
| `postAction(vehicle, IDACTION_X, value)` | send an action from script, to a vehicle that exists, never the player (`commands.md`, `postAction`) |
| `inputActivate(joystick0)` / `inputDeactivate(...)` | switch input devices on and off |

Bound text runs on the client; community scripts reach the server with `remoteEval` (section 2).

**What some stock keys open or change** [R, 1.003r client, 1.000 server, real keys]:
- F9 (`IDACTION_TOGGLE_HUD_CONFIG`, `keyMaps\_gameActions.cs` line 57) opens the HUD layout box, "Hud Prefs", which
  frames every HUD meter; no `$pref::` for HUD size or style is in the exe's name table [E].
- F11 (`IDACTION_TOGGLE_PREF_CONFIG`, line 58) opens and shuts the "Sim Prefs" box: input configuration, the 2D, 3D
  and CD audio volumes, gamma and the four detail sliders, which are the `$pref::` values of `defaultPrefs.cs`
  (`script-kinds.md` section 4); no line is about the HUD.
- PgUp (`IDACTION_SHIELD_FOCUS_ADJ, "0.2"`, `_defKeyboard.cs` line 91) shifts the shield meter's two numbers by
  about 10 each press (50 / 50, 59 / 40, 69 / 30); Delete (`IDACTION_SHIELD_ROTATION_ADJ, "0.125"`, line 93) turns the
  focus line and both numbers 45 degrees round the ring. Both act only with a Shield Modulator fitted; what the meter
  shows for each fit: `starsiege-data-scripts`, "The Shield Modulator (840)".
- N (`IDACTION_NAVPOINT_NEXT`, line 81) labels nav markers: `commands.md`, the `setNavMarker` row.
- Num Lock (`IDACTION_PAUSE`, line 45, under "Single Player only Controls") pauses a campaign mission, and so does
  opening the F11 box there; a multiplayer game cannot be paused (Pilot Guide) [S]. The key does nothing while a
  recording plays. Changing to another window is no pause: the player's vehicle stops, the enemies go on [E, 1.004; not
  run].

## 5. GUI

| Command | Use |
|---|---|
| `GuiPushDialog(simCanvas, "file.dlg")` / `GuiPopDialog(simCanvas, 0)` | open and close a dialog |
| `Control::setText(ctrl, text)`, `Control::getText`, `Control::setValue`, `Control::getValue`, `Control::setVisible(ctrl, bool)`, `Control::setActive(ctrl, bool)`, `Control::performClick` | named controls |
| `TextList::clear(ctrl)`, `TextList::addLine(ctrl, text)` | list controls |
| `Popup::clear(ctrl)`, `Popup::addLine(ctrl, text, id)`, `Popup::setSelected(ctrl, id)`, `Popup::getSelected(ctrl)` | pop-up lists [E: registered when a pop-up control is added]; since 1.003, not in retail 1.000 |
| `clientCursorOn()`, `clientCursorOff()`, `setCursor(simCanvas, "file.bmp")` | mouse cursor |
| `localMessageBox(text)`, `screenShot(simCanvas)`, `setFSResolution(simCanvas, "640x480")` | `setFSResolution` in play changes the drawn size at once and prints `False` (no return value); the HUD meters keep one size in game pixels (shield meter 116x94, radar 241x137, reticle 64x64 at 640x480, 1024x768 and 1440x960), only their places move. The Options screen's FULL SCREEN RESOLUTION, OK, is saved to `defaultPrefs.cs` (`$pref::GWC::SIM_FS_WIDTH`, `$pref::GWC::SIM_FS_HEIGHT`) at the quit [R, 1.003r client, 1.000 server]. `screenShot` writes `Temp\sshot0000.bmp`, then the next number (24-bit, the drawn size) [R, retail 1.000 client] |
| `isGfxDriver(simCanvas, Glide)`, `setFullscreenDevice(simCanvas, Glide)`, `isFullscreenMode(simCanvas)` | The display devices are named `Software`, `Glide` and `OpenGL`, the values `$pref::GWC::SIM_FS_DEVICE` takes. **`isGfxDriver()` says whether the canvas has a device of that name, not which one is drawing:** on a client drawing with OpenGL, a Glide wrapper's `glide2x.dll` in the game folder, it read `True` for all three names [R, retail 1.000 client]. Starsiege Nova lists its "Detected Graphic Renderers" with it and picks the device to set (`if(isGfxDriver(simcanvas,OpenGL)) { $pref::GWC::SIM_FS_DEVICE = "OpenGL"; setFullscreenDevice( simCanvas, OpenGL ); } else if(isGfxDriver(simcanvas,Glide)) ...`, `Nova_start.cs`) [C]. **`setFullscreenDevice()` sets the device:** stock `console.cs` calls `setFullscreenDevice( simCanvas, Glide );` where it starts up the GUI, at every start that is not a command-line server [S]; the pref alone, set by a script at the main menu before a join, left the game drawing with the device it had (the `defaultPrefs.cs` row of `script-kinds.md`, section 4) [R, retail 1.000 client]. `isFullscreenMode(simCanvas)` read `TRUE` in play, the game shown in a window by the DxWnd wrapper [R, the same run] |
| `loadObject(name, file)` then `addToSet(playGui, name)` | add a saved GUI piece to the play screen; remove with `deleteObject("playGui\\name")` |

**Windows' own boxes and a bar of buttons** (client) [S, C; E, retail 1.000; not run]. The game's window must exist first
(`setMainWindow(simCanvas);`), so a dedicated server has none.

| Command | Use |
|---|---|
| `confirmBox("Title", "Question?");` | asks yes, no or cancel |
| `editBox("Title", "Question:", "my::answer");` | the text typed goes into `$my::answer` (you give the name without its `$`); its present value is shown |
| `openFile("my::file", "GUI (*.gui)", "*.gui");`, `saveFileAs(...)` | the same with the name of a file |
| `newToolWindow(Bar, simCanvas);`, `addToolButton(Bar, Name, "x.bmp");`, `setButtonHelp(Bar, Name, "tip");`, `setToolCommand(Bar, Name, "script();");`, `setToolWinPos(Bar, %x, %y);`, `hideToolWin(Bar);` | a bar of buttons without a `.gui` file ({GotLag?}'s `GLToolbar.cs`, PlagueDog's `dtsviewer.cs`; stock `guitbsetup.cs`). The pictures come from an open volume, e.g. `newObject(guiToolbarVol, SimVolume, "guitoolbar.vol");` (`tb_edit.bmp` and others) |

The script waits for a box. The button pressed is then in `$dlgResult`, brackets included: `"[ok]"`, `"[cancel]"`,
`"[yes]"` or `"[no]"`: `if ($dlgResult == "[yes]")`. Starsiege Nova (PlagueDog) asks so after a crash whether to start
with the mods [C].

**The stock client on a Windows of today:**
- **No mouse pointer, no keys:** since Windows Vista the way the game listens to its window is refused. The community's
  packs repair it from outside, with DxWnd or Memstar's `mem.dll` [C; E, 1.004]. Keep one of the two.
- **OpenGL draws only full screen.** The window is drawn by the device in `$pref::GWC::SIM_WINDOWED_DEVICE`, for most
  players `Software`. So Alt+Enter, minimizing, or `setFullscreenMode(simCanvas, false);` changes the device too [E,
  1.004], and the software one can end the game: a 1.003r client drawing with it ended twice in an AI fight [R, 1.003r].
  Stay in full screen, or let DxWnd make the window. `listDevices();` prints the devices the game knows [E, 1.004].
- **Screen sizes:** under OpenGL the Options screen offers only the driver's 16-bit modes from 640x480 to 1600x1200 [E,
  1.004]. When Windows enlarges the desktop (125 %), it tells the game a smaller screen than there is. The cure named
  for it: in the properties of the exe, Compatibility, "Change high DPI settings", let the application do the scaling
  [C, the Nightfall 1.1 readme names the page; not run].
- **A wide screen shows less, not more.** The view is 69 degrees wide on every screen, so its height shrinks: 54 degrees
  on 4:3, 42 on 1920x1080, 32 on 3440x1440 [E, 1.004]. A filmed scene made on a 4:3 screen loses its top and bottom
  there.

**How a `Control::` command finds its control** [E, retail 1.000]: the first argument is read as a number first; a
non-zero number (`1234`, `"1234"`, also a name starting with digits such as `"2ndList"`, read as tag 2) is looked up as
a **tag**, anything else as a **name**, not case-sensitive. The search covers every control of every loaded GUI on the
client (also a dialog or screen not on show), as long as the control exists; with two of one name or tag the older one
wins. Not found: nothing is printed and every one of these commands returns `""`. Found: each setter returns `True`,
also when the control is of a class it cannot change; `getValue` gives `False` for a class with no value; `getText`
gives `""` for a non-text control; `performClick` sends one mouse-down, no mouse-up, so it does not press a button [E,
1.004]: call from your script what the button would call ("Hooks the GUI calls", below). A getter given two arguments
prints its usage line and returns `True` without changing anything [E]. Seen for `Control::getValue` [R, 1.003r client,
1.000 server]: with two arguments it printed `Control::getValue(control);`, then returned `True` for a control that
exists (`PlayGui`, in play) and `""` for a name not found; with one, `PlayGui` gave `False`, a name not found `""` with
no line. In play `PlayGui` is found; `WaitRoomGui` (found in the wait room) and `simCanvas` are not. The rest of this
paragraph is not seen in a run.

Hooks the GUI calls [E]: when a button-type control is pressed the engine first evaluates the console command typed into
the control in the GUI editor, then calls `<controlName>::onAction()` (no arguments) if the control has a name and the
function exists, then passes the control's message id to its parent. A mission-editor pop-up calls
`<popupName>::onSelect(%text, %id)`, with `("", -1)` when nothing is selected. When the menu screen changes, the client
calls `<old screen>::onClose()` and `<new screen>::onOpen()` if a script defines them; a screen is called after its
file, `MainMenuGui` for `MainMenu.gui` [E, 1.004; not run]. Keep them short: the new screen is drawn only when they have
ended. No stock script has one; Starsiege Nova hangs functions of its own on the same moments
(`mainmenuGUI::onOpen::modLoaderFunc()`) [C]. GUI roots are named `simCanvas`, `playGui` and `spectateGui`. Stock forms
[S]: `GuiLoadContentCtrl(simCanvas, "play.gui")` replaces the whole screen, `GuiPushDialog(simCanvas, "newmission.gui")`
opens a dialog on top, `GuiSendRootMessage(simCanvas, 110004)` sends a message id to the root, `cursorOn(simCanvas)`.
Control names may be bare or quoted (`Control::setVisible(AddVolume, true)`, `TextList::AddLine("NameList", text)`).

**When you change a stock `.gui` file, keep every control that has a tag number;** hide the ones you do not want. The
game looks for them by number, often without a test, and can end when one is missing [E, 1.004; not run].

**Values the game keeps for a client script.** Each is a `$` name the engine writes or reads; the game writes the
`$Client::` values into `playerPrefs.cs` with the rest (`$Client::InMapView = "False";`). No event or callback for the
map view or the command menu is used by any stock script: the stock way to wait for one is a check of the value
once a second.

| Variable | What it holds or does | Source |
|---|---|---|
| `$Client::InMapView` | true while the map view is open. Test it plainly, `if ($Client::InMapView)` or `if (!$Client::InMapView)`: until the player has opened the map once it is unset, and an unset value is not `== false`. `training2.cs`'s `checkForMapUp(%arg)` compares `$Client::InMapView == %arg`, called as `schedule("checkForMapUp(true);", 4);`, once a second (a `schedule` of itself), and after ten checks with no change calls `enterMap()` (or `exitMap()`) again, which repeats the instructor's prompt and schedules the check anew. The prompt goes through `training_fns.cs`'s `msay()`: `script-kinds.md`, section 1, "Training missions" | [S] |
| `$Client::InCommandMenu` | true while the command menu is open; `training4.cs`'s `checkForCommandMenu(%arg)` waits for it the same way | [S] |
| `$Client::Weapon<n>InGroup<g>`, `$Client::WeaponGroup<g>Mode`, `$Client::Camera` | whether weapon n is in group g; the group's mode, where stock `training4.cs` takes 1 as linked; the camera in use, `"player"` or `"orbitCamera"`. `training4.cs` reads all three with a check that repeats. Not run: on a joined client | [S; the names are in the exe: E] |
| `$Client::DropPointName` | the `name` text of the `DropPoint` block the player picked in the briefing, as the script wrote it (`script-kinds.md`, section 1, "The brief blocks"), set by the time `onSPClientInit()` runs: `CC1.cs` compares it there with `"MissionGroup\\DropPointGroup1\\001"`, then with `...\\002` and `...\\003` (backslashes, doubled inside the quotes), and lights the nav marker of that number (`setNavMarker($nav001, true, -1);`, `$nav001` from `getObjectId("MissionGroup\\NavPoints\\001")` through a wrapper) | [S; E, retail 1.000] |
| `$Client::TrainingMissionStatus` | set by the training scripts (`training_fns.cs`: `"IN_PROGRESS"`, `"ALL_COMPLETED"`, `"ONE_OR_MORE_FAILED"`); no script reads it, the engine does | [S, E] |
| `$muteComputer` | `true` mutes, by its name, the computer's voice; set at the top of campaign `HE1.cs` and in `ca0.cs`'s start-up; the HUD reads it | [S, E] |
| `$Gui::ServerCreated` | set by `server.cs` (and `newmission.cs`): true when `serverDelegate` was made, false when no port could be had; then a hosted game runs `eval($Gui::OnErrScreen);` and sends the error message `110004` to the canvas, and a dedicated one echoes "Could not obtain port number" | [S] |
| `$Gui::ResumeNoFade` | `true`, set by a client script, skips the fade from black once: at the next return to play from the wait room the view is at full brightness at once, where a rejoin otherwise fades in over about 3 s, HUD included; the game then sets it back to `False`. Opening the map view sets it `True` by itself, so closing the map view shows no fade. No script of the corpus names it | [R, 1.000 server, 1.003r client] |

**The frame hook: the client calls the script function `Game::EndFrame()` once per frame drawn,** on every screen
(main menu, wait room, play, map view); on the menus and the map view that is over 1,000 times a second. A dedicated
server with nobody joined calls it too, about 21.6 times a second [R, retail 1.000 client and server]. A client's own
`Game::EndFrame()` runs on a joined client in play [R, retail 1.000 and 1.003r clients].
- **Keep it short, and define it empty when its job is done** (`function Game::EndFrame() {}`). `echo()` in it prints
  only to the console.
- **Stock redefines it to change what is done every frame:** stock `show.cs` (run by `console.cs`) defines it inside
  other functions ("// redefine end frame script"): `show()` holds an empty one and runs at once; `showFPS()` echoes
  `$ConsoleWorld::FrameRate`; `showGfxSW()` the frame rate with the polygon counters [S]. PlagueDog's RearView Camera
  does the same: while its rear-view window is on the play screen, its `game::endframe()` puts the `easycamera` over
  the player's vehicle every frame, and when the window goes it defines the hook empty again,
  `function game::endframe(){}` [C].
- To print a line once a second from it, compare `getSimTime()` with the time of the last line (a proposal, in no
  script of the corpus). A client's line to its own chat is a `say()` to its own player ID (`getConnectedClient()`;
  SQCGen's `qcx::sayself()`) [C]; a line on the HUD is `setHudLabel()` (`commands.md` 1) [C]; free drawing there needs
  Memstar (section 6).

The counters a client script can read [R, retail 1.000 client, OpenGL, unless named]:

| Variable | What it holds |
|---|---|
| `$ConsoleWorld::FrameRate` | the frame rate as text with its unit (`12.36 fps`) |
| `$ConsoleWorld::msecsPerFrame` | the time of a frame in milliseconds (`80.87`) |
| `$Console::updateMetrics` | `true` makes the engine write the counters below, with no change to the frame rate; empty until it is set. Set back to `false`, they stop being written: the `$GridMetrics::` values keep their last values, `$GFXMetrics::EmittedPolys` reads 0 |
| `$GridMetrics::VisibleSquares`, `$GridMetrics::RenderedPolys` | the terrain squares and terrain polygons of a frame; the same on a 1.003r client |
| `$GridMetrics::TransformedVertices` | 0 |
| `$GFXMetrics::EmittedPolys` | 0 in most frames, a small number in the rest |
| `$GFXMetrics::RenderedPolys`, `$ITRMetrics::NumRenderedInteriors` | empty on a 1.003r client with the switch not set [R, 1.003r] |
| `$ConsoleWorld::Eval` | **not run by the engine on a joined client in play:** neither a script's `echo()` put in it nor the text stock sets printed a line [R, retail 1.000 client; not run: with the console open, on a hosting client]. Stock `console.cs` runs `show.cs` (line 68) and then defines `showGfxSW()` again (line 189), so the one in effect sets `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::EmittedPolys, ...);";` (the mission editor's "showGfx Software" entry calls it, `winmissioneditor.cs`) [S]. A script that wants a line every frame uses `Game::EndFrame()` |

The counters' names are those of Dynamix's aliases in stock `loadshow.cs`, all commented out
(`//alias( showTerrain, show, S:'$GridMetrics::VisibleSquares', V:'$GridMetrics::TransformedVertices',
P:'$GridMetrics::RenderedPolys' );`; `console.cs` has `//exec ("loadShow.cs" );`) [S]. What a client's frame rate
follows: `script-kinds.md`, section 4.1 (SCENERY DETAIL) and section 9 ("Sensorable").

## 6. Add-ons that extend the language

Many community scripts need **Memstar** (`mem.dll` plus a `Memstar` folder in the game folder),
which adds commands the stock game does not have:

- strings: `String::left`, `String::right`, `String::len`, `String::length`, `String::toLower`,
  `String::toUpper`, `String::trim`, `String::char`, `String::explode`, `chr(n)`;
- drawing on the HUD: `glSetFont`, `glDrawString`, `glRectangle`, `glColor4ub`, `glDrawTexture`,
  `glGetStringDimensions`, with `ScriptGL::playGui::onPreDraw()` / `onPostDraw()` hooks;
- `memstar::dumpaddons()`, used as the "is Memstar present" test.

The game loads a file named `mem.dll` in its folder by itself at every start [E, 1.004]. To test a script on the stock
game, take that file out of the folder first.

**A script written for Starsiege Nova** (PlagueDog; seen up to beta 0.6) names things the stock game does not have [C]:

- the head lines `$mod::modName`, `$mod::version`, `$mod::description` and `$mod::author`, read by Nova's mod loader;
- functions of Nova's own script libraries: `Nova::...`, `repath::append()`, `_(%value, %default)`;
- `addReplacementDirectory()`, `setVehicleDir()`, `client::sendKeyInput()` and `initXinputCursor()`, which Nova's
  scripts call and none defines: they are no commands of the stock game (`command-index.md`), so Nova adds them.
- `$server::sendWeaponData`, `$server::sendMountData`, `$server::sendVehicleData`: set true, a server with Nova sends its
  own weapons, components or vehicles to a joining client that has Nova too (`Nova_Databases.cs`, `Nova_NetLib.cs`; not
  run). In the published file the loop for a weapon's `weaponShot` lines, `for(%ii=0;%ii>=32;%ii++)`, never runs. On the
  stock game a new id goes into every player's files (`starsiege-data-scripts`).

Do not use any of these unless the user says the add-on is installed on every machine that runs the
script; say so when a script depends on it. When checking such a script, pass
`--allow "String::*" --allow "gl*" --allow "memstar::*"` to `cs_lint.py`, and for Nova `--allow "Nova::*"` with the
other names above.

## 7. Joining, spawning and the drop hook

- **A player and the vehicle are two objects.** The player is a separate object that acts as the pilot of a vehicle
  object, and a player joining a server and the player's vehicle appearing happen at different times. A command that
  works only on a vehicle (ECM on or off, component toggles, radar modes) works only on a vehicle that exists, never
  on the player: `postAction(vehicle, IDACTION_..., value)` (cloak `IDACTION_CAMOUFLAGE`, `IDACTION_ECM_TOGGLE`,
  `IDACTION_THERMAL_DIFFUSER_TOGGLE`, radar `IDACTION_SENSOR_MODE_TOGGLE`, shield focus...) goes to a vehicle. A join
  is not a spawn: a client script that acts at a join (the engine calls `InitQuickChat()` on the client after `JOIN:`)
  must still wait for the vehicle. Example: `examples/ss_spawn_setup.cs`.
- **On the client the own vehicle is `getNextObject("squad", 0)`; test it with `isObject()` first:**
  `if(isObject(getnextobject(squad,0)))` (Starsiege Nova's `Nova_Lib.cs`, before its `postAction(getnextobject(squad,0),
  IDACTION_ZOOM_ADJ, -1)`) [C]. Every client script of the corpus that finds its own vehicle uses this one form, the
  group written bare (`Squad`) or quoted (`"squad"`): {GotLag?}'s GLClient.cs, SQCGen, the quick chats, RearView.cs,
  TargetInfo.cs, VirtualHud.cs, RocksSock.cs, Starsiege Nova [C]; most wrap it in a helper (`function ClientVeh() {
  return GetNextObject("squad",0); }`, GLClient.cs) [C]. The single-player scripts walk the `PLAYERSQUAD` group
  instead: `while(%cm = getNextObject(getObjectId("PLAYERSQUAD"),%cm))` (stock `missionStdLib.cs`, campaign `ce4.cs`)
  [S].
- **In the vehicle bay that object already exists, at 0 0 0:** wait for the spawn [R, stock 1.004 client]. Either act
  in the drop hook (below; `examples/ss_spawn_setup.cs`), or wait until the position is not 0 0 0, e.g. `if
  (getPosition(%v, x) != 0 || getPosition(%v, y) != 0)` (that test is a proposal, in no script of the corpus).
- **The client's target is `getTargetId(getNextObject(squad, 0))`** (RocksSock.cs: "Fulgore showed me this little
  trick.  It returns the vehicleID of whoever I have targeted.  The other 'correct' function-call only works on the
  server I guess."; TargetInfo.cs, VirtualHud.cs) [C]. Its name on the client:
  `GetVehicleHudName(GetTargetID(GetNextObject(Squad,0)))!="Unknown"` (TargetInfoGL.cs), `gethudname(%close)`
  (RavensQchats' quickchat.cs) [C]. `getVehicleName()` answers on a pure client too, with the vehicle type's name (`Emancipator`, `Paladin`).
- **A vehicle's id on the client is not its id on the server** (the same vehicle was 8241 on the server and 8247 on
  the client) [R, 1.000 server, 1.003r client]. On the client, `getPosition(<the client's id>, rot)` reads the
  vehicle's heading, within 0.0001 of the server's once a turn has stopped [R, retail 1.000 server and client]. A
  destroyed own vehicle stays an object on the client (`commands.md`, section 5, `schedule`'s third argument). Not
  known: what else a wreck reads on a client.
- **A scripted `drop()` is not a player's drop** [R, 1.003r]. A client can join by script
  (`joinServer($client::ConnectTo, "", "Join.gui");`, the menu's own call) and then call the pair at the end of stock
  `newmission.cs`, `GuiLoadContentCtrl("simCanvas", "play.gui"); drop();`: the server makes the vehicle, but it never
  runs `onMissionStart` and the keys do not work. What counts as a drop-in is the wait room's JOIN GAME button,
  pressed by a player. No script of the corpus joins and drops from start-up.
- **A client script that joins at the start-up adds the folder `multiplayer` first.** On a client only the Multiplayer
  screen does it otherwise, and without it the join ends with `Could not load Volume: <map>.ted.vol` [R, a 1.004-based
  build with that code unchanged]. The two lines are those of stock `console.cs` for a dedicated server [S]:

  ```
  $basePath = $basePath @ ";multiplayer";
  $consoleWorld::defaultSearchPath = $basePath;
  ```
- **A script's own `joinServer()` can end with `Invalid packet.`** after the map has loaded, while the main menu's
  multiplayer part is not loaded. `$CmdLineJoin = true;` before the call, as `+connect` does it, cured that [R, a newer
  build made from 1.004, client and server, under Wine]. On a 1.003r client the menu's own form,
  `joinServer($client::ConnectTo, "", "Join.gui");`, joined from a start-up script [R]. Not run on stock 1.004.
- **Sending a joined player to another server** [C; not run]: the server calls `remoteEval()` on a client function that
  runs `schedule("disconnect();", 0.1);` and `schedule("connect('IP:" @ %ip @ ":" @ %port @ "');", 0.2);`
  (Starsiege Nova's `modloader::sendClientTo()`, PlagueDog). Only clients that have the script obey. Test
  `$Client::InMapView` first, which Nova does not: `disconnect()` with the map view open crashes a client [R, 1.004]
  (`commands.md`).
- **Has the whole map arrived? `$Gui::AllStaticsGhosted`** on the client is false while the map's objects are being sent
  and true when all are there (PlagueDog's comment) [C]; the name is the engine's own [E, 1.004]. Starsiege Nova looks
  at it every 0.1 s in the wait room to enable a button, and clears away its downloaded vehicle files only while it is
  still false (`Nova_NetLib.cs`) [C; not run].
- **`$client::autoDrop` does not drop a player in** [R, retail 1.000 server, 1.003r client]. The game writes it as the
  first line of the client's `playerPrefs.cs` (`$client::autoDrop = "true";`). Set `true` (or `"true"`, `1`) or unset,
  before `joinServer`, a client that does not press JOIN GAME stays in the wait room, with no vehicle and no
  `onMissionStart`; nor does it bring a new vehicle after the player's is destroyed. **With `false`, JOIN GAME starts
  the mission (`onMissionStart` runs) but gives the player no vehicle:** no `vehicle::onAdd`, `playerNumToVehicleId()`
  empty, a still view with no HUD; Space (`IDACTION_RESPAWN`) brings none, and Ctrl+O (`IDACTION_ORBIT_CAMERA`) puts
  an orbit camera on a vehicle in the world. Not known: how such a player then drops in. Not run: on the host of a
  non-dedicated game, or with a server-side setting.
- **The client's drop hook is `onCinematicStart()`** [R, 1.003r]. Joining and dropping in are separate. At a join the
  client runs `joinServer`/`connect`, then in the wait room `clientCursorOn()`, `playerPrefs.cs`, `InitQuickChat()` and
  `setHudTimer(...)`, before any vehicle. At the drop (the button that also starts the server's `onMissionStart` on the
  first drop) it runs `Building map`, `clientCursorOff()`, then the engine calls `onCinematicStart()` on the client
  ("Unknown command" when undefined: a joined client has no missionStdLib.cs). A client script that defines
  `onCinematicStart()` runs at every drop, when the vehicle exists, and again each time the map view closes [R, 1.003r].
  At a mission change with the client still joined it is not called: the client enters the vehicle bay
  (`loadPlayerPref()` runs again), and `onCinematicStart()` comes once at its next drop [R, retail 1.000 server, 1.003r
  client]. So make such a hook one-shot, as the example does. In a game hosted from that client, missionStdLib.cs's
  empty one replaces it at each mission load. Dynamix's comment on that empty one: "called immediately after the player
  enters the sim. This call is valid only for cinematics. Do not use for multiplayer or single player" [S,
  `missionStdLib.cs`]: the makers meant it for cinematics, and the drop hook rests on what the runs showed. One
  community multiplayer map defines it, for a cinematic, run once behind a `$cinStart` flag (`MartianNight.cs`) [C].
  That scene starts only on the machine that hosts: a joined client does not have the map's function [R, 1.003r], and a
  dedicated server never calls it. A scene for a dedicated server starts from a server callback and uses the object
  cameras, which take every player's view (`commands.md` 10, "The cameras").

## 8. `remoteEval`: what holds for every script that uses it

The mechanism and the rules for every server-side `remote…` function (who may call it, what never to pass on) are in
section 2, "Security".
