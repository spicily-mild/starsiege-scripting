# HercBoost and BoostX

These are two small flight mods for Starsiege. **HercBoost**, by Com. Sentinal [M.I.B.], lets any vehicle rise, hover
and fly forward at the press of a key. **BoostX**, by {TE} |Emperor| Logan, gives flyers keys to take off and to land.

Each mod has two parts: a script for the server, and a set of keys for each player. With this page you can put either
one on your server, set up the keys, and offer flight in a map of your own.

**The mods' files are not included.** [The files](#the-files) says which downloads hold them. Everything here was read
in those files. It was not checked in a running game.

## Before you start

**Words used on this page**

| Word | Meaning |
|---|---|
| Herc | the walking war machine you drive |
| flyer | a vehicle built to fly, such as the Banshee |
| server | the game that runs the mission: a dedicated server, or the player who hosts |
| console | where you type commands. The server has one, and so does each player's game |
| library | a script that maps load: here `BoostStdLib.cs` or `BoostXstdlib.cs` |
| `exec` | the command that loads a script |
| key map | a file that says what each key does. You choose it in the options menu |
| remote function | a function on the server that a player's game may start |
| player ID, vehicle ID | the numbers of a player and of the vehicle they drive |
| callback | a function that the game calls for you, such as `vehicle::onAdd()` for a new vehicle |
| dot-operator variable | a value kept on an ID, such as `%vehicleId.boost` |
| marker | a point on the map, placed in the mission editor |
| stock | as it came with the game |

**On this page**

1. [Which one do you want?](#which-one-do-you-want)
2. [What it does](#what-it-does)
3. [The files](#the-files)
4. [Installing and running](#installing-and-running)
5. [Using it in a map](#using-it-in-a-map)
6. [Settings](#settings)
7. [How it hooks into the game](#how-it-hooks-into-the-game)
8. [Techniques worth knowing](#techniques-worth-knowing)
9. [Known problems](#known-problems)
10. [Credits and sources](#credits-and-sources)
11. [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## Which one do you want?

| | HercBoost | BoostX |
|---|---|---|
| Made for | every vehicle | flyers only |
| What the keys do | rise, hover, fly forward, fall | take off, land, fly to a marker |
| How it moves the vehicle | the script sets a new position many times a second | mostly by orders, as for a computer pilot |
| Used by maps | yes, [several](#maps-that-load-it) | none known |

**Use one at a time.** They share function names, and both use Ctrl+A and Ctrl+D.

## What it does

### HercBoost

| Key | What happens | How long |
|---|---|---|
| Ctrl+S | the vehicle rises 5 meters, ten times a second | until Ctrl+D, Ctrl+W or Ctrl+A |
| Ctrl+D | it hovers: the script lifts it a little, ten times a second | until Ctrl+W or Ctrl+A |
| Ctrl+W | it moves 10 meters the way it faces, four times a second | while you hold the key |
| Ctrl+A | the script stops moving it, and it falls | |

- **You steer by turning,** if the vehicle can turn in the air. One map says that only tanks can. Forward flight reads
  the direction anew at each step.
- **Letting go of Ctrl+W means falling,** unless you press Ctrl+D.
- **There is no fuel and no highest point.** The script checks neither.
- **It does not look for obstacles.** It sets the next position whatever stands there.

These are the keys of version 2.1. In the beta, Ctrl+W moves the vehicle one step for each press. It also ends the
rise or the hover.

<details>
<summary>Evidence and details</summary>

- `BoostStdLib.cs` 2.1, lines 56-99 [C]. At full pace the steps come to 50 meters a second up, 40 meters a second
  forward, and 2 meters a second of lift while hovering. Forward flight also lifts 0.2 meters at each step.
- These are the numbers in the script. How fast a vehicle really moves, with its own fall between the steps, was not
  measured.
- `DM_Death_From_Above.cs` tells its players "Steer Left (Tanks Only)" and "Steer Right (Tanks Only)" for the arrow
  keys [C]: by its author's account, only tanks can turn in the air.
- Ctrl+S during a hover does not end the hover: `remoteBoostSwitch()` leaves `.hover` as it is, so both go on, 20 steps
  a second together.
- The key map binds Ctrl+W twice: `make` (pressed) sends `forwardswitch`, `break` (released) sends `cancelswitch`.

</details>

### BoostX

| Key | What the readme calls it | What the script does |
|---|---|---|
| Ctrl+Q | Ignition | gives the flyer the order that makes it take off |
| Ctrl+E | Land | lowers it 2 meters ten times a second, and orders it to shut down |
| Ctrl+A | Land on an existing marker | orders it to go to `marker1` |
| Ctrl+D | Land on a secondary marker | orders it to go to `marker2` |

- **Ctrl+A and Ctrl+D send the flyer to the marker, and it should land there by itself.** In the game's code a flyer
  that is sent to one marker on the ground comes down on it and stays. Nobody has tested it with this mod.
- **If the marker stands in the air,** the flyer hovers there. Ctrl+E is for coming down anywhere else.
- **The two marker keys need a map with these markers.** See [Markers for BoostX](#markers-for-boostx).
- **Landing goes on until you press another BoostX key,** also when the flyer is on the ground.
- **Land drops the flyer.** From its first step it orders the flyer to shut down, at any height. See
  [Known problems](#boostx-2).
- **BoostX's key map puts pitch and roll on the arrow keys:** up and down for the nose, left and right to roll.

<details>
<summary>Evidence and details</summary>

- `BoostXstdlib.cs`, lines 76-105 [C]. Ignition is one line: `order(%vehicleId, guard, 0);`.
- That this order starts a flyer is what `enableFlyers.cs` says of the same line: "Let flyers take-off on spawn" [C].
- BoostX gives the order to every vehicle when it enters the map too, before any key is pressed (line 17).
- **What that order does to a player's flyer.** With the same line in `vehicle::onAdd()`, a player's Banshee took off and
  flew on, also after the player set the speed to 0 [R, 1.000 server with a 1.003r client]. The throttle does nothing,
  because the server keeps the autopilot on for every flyer. Pitch and roll work once keys are bound to them [E, 1.004].
- Letting go of Ctrl+Q sends `cancelswitch` (`flyer.cs`, line 112). That clears BoostX's variables. It does not take
  the order back.
- The head of `BoostXstdlib.cs` speaks of a landing key "control + x". The key map and the readme have Ctrl+E.
- Ctrl+A is one line: `order(%vehicleId, guard, $marker);` [C]. That this order on one marker is a landing is how stock
  `hc1.cs` lands its transports [S] and what the code says [E, 1.004]; seen with computer flyers in a rebuilt 1.004
  [R, not stock].

</details>

## The files

HercBoost is in `HercBoostv21.zip` and in the M.I.B. map packs. BoostX is in `boostx.zip`.

| File | What it is | Where it goes |
|---|---|---|
| `BoostStdLib.cs` | HercBoost's library | the server's `multiplayer` folder |
| `HercBoost_Keymap.cs` | HercBoost's key map | each player's `Keymaps` folder |
| `BoostXstdlib.cs` | BoostX's library | the server's main Starsiege folder |
| `flyer.cs` | BoostX's key map | each player's `keymaps` folder, over the `flyer.cs` there |

**Make a copy of your own `flyer.cs` first,** if you have one. BoostX's file replaces it.

### The versions of HercBoost

**Take 2.1.** Its library fixes an error of 2.0, and it is much newer than the beta.

| Version | What differs for you |
|---|---|
| beta | forward: one step for each press, in one of only four directions |
| 2.0 | forward flight in every direction, for as long as the key is held |
| 2.1 | as 2.0, but no longer flies backward when the vehicle faces due south |

All versions use the same file name and the same names for the keys' commands. So a map written for the beta loads 2.1
without a change.

**Take the key map of 2.0 or 2.1 as well.** The one that came with the beta does not stop when you let go of Ctrl+W.

<details>
<summary>Evidence and details</summary>

**The libraries**

| Version | Dated | Found in |
|---|---|---|
| beta | 2000-05-04 | `dm_maps3.zip`, `MIB_MapPack5.zip` |
| 2.0 | not known; its key map: 2001-03-25 | the installer of the xj9 mod |
| 2.1 | 2001-06-29 | `HercBoostv21.zip`, `mib_mappack6.zip`, `MIB_MapPackv6-1.zip` |

The dates are those in the zip files. The M.I.B. news page announced 2.1 on 06/29/01.

```
2c3c337eec1b1b75165a0ef2fff4ddd0513a52b31b7bcb28492eb3b393f8ac78  BoostStdLib.cs    beta
b798fcc03701935b0cbcbcb163cb3c8d3449df873a1bae1abe6e5e4fe3d6473b  BoostStdLib.cs    2.0
7ea9b04da662bd31034e1f802f3546ef6921165885dca5205e89b3ada0014c6b  BoostStdLib.cs    2.1
31e0e6e94df21e91a6fed3dc2bddb6afd0d809087c05009b6e3416eb283d3f60  BoostXstdlib.cs   2.1
ea7b8805e274b79811cf490f4fa4fda22080b3638d511c62ee092b4c2d033187  flyer.cs          BoostX
```

- **2.0 and 2.1 differ in two lines:** the version in the head, and `$sin270`, which is 1 in 2.0 and -1 in 2.1. The
  script looks up the sine of 270 degrees when a vehicle faces south, within half a degree.
- **The beta** names no author. It moves a vehicle straight north, south, east or west,
  whichever is nearest to its heading. It has two more remote functions,
  `remoteLeftTurnSwitch()` and `remoteRightTurnSwitch()`. No key map read for this page sends them, and a comment in
  the file says "cant do rotation".
- **The key maps.** The files headed 2.0 and 2.1 differ only in that head; `HercBoostv21.zip` holds the one headed 2.0.
  The older `HercBoost Keymap.cs` of `MIB_MapPack5.zip` has the same four keys, without the `break` line for Ctrl+W.
- **BoostX** has one known version, headed 2.1. The script is dated 2003-06-13 and its readme 2003-07-18 in
  `boostx.zip`. DusterSteve's Flyer Pack (`dustersteves_flyer_pack.zip`) holds the same two scripts.
- **A third key map**, `HercBoost_Flyer_Keymap.cs`, comes in `advanced_flyers.zip`. It has the HercBoost keys and five
  more for that pack's own script.

</details>

## Installing and running

Both mods need the library on the server. Each player who wants to fly needs the key map. A player without it can still
join and play.

### HercBoost on the server

These are the steps of its readme:

1. Put `BoostStdLib.cs` in the `multiplayer` folder.
2. Start a game with the console enabled.
3. Once you are in the game, type this in the server's console:

```
exec("BoostStdLib.cs");
```

If the map loads the library itself, step 1 is enough.

**Do not type it during a capture the flag game.** It breaks the count of the teams on that map. Load it
[from the map](#using-it-in-a-map) instead.

### HercBoost for each player

1. Put `HercBoost_Keymap.cs` in the `Keymaps` folder.
2. In the game, press F11 to open the options menu.
3. Choose `HercBoost_Keymap.cs` from the list of key maps.

**This replaces all your keys, not only four of them.** To keep your own, see the next part.

### Keep your own key map

1. Make a copy of your key map file and open it in a text editor.
2. Find the line `newActionMap( herc );`.
3. Add these lines below it, before the next `newActionMap` line. They are from `HercBoost_Keymap.cs`:

```
bindCommand(keyboard0, make, control, "a", TO, "remoteEval(2048, cancelswitch);");
bindCommand(keyboard0, make, control, "s", TO, "remoteEval(2048, boostswitch);");
bindCommand(keyboard0, make, control, "d", TO, "remoteEval(2048, hoverswitch);");
bindCommand(keyboard0, make, control, "w", TO, "remoteEval(2048, forwardswitch);");
bindCommand(keyboard0, break, control, "w", TO, "remoteEval(2048, cancelswitch);");
```

4. Choose the key map again in the options menu.

**Look for these keys in your file first.** If it already has a line with Ctrl+A, Ctrl+S, Ctrl+D or Ctrl+W, change one of
the two.

You may use other keys. Only the last word inside `remoteEval()` matters to the server.

### BoostX

1. On the server, put `BoostXstdlib.cs` in the main Starsiege folder.
2. In the game, type `exec(boostxstdlib);` in the server's console.
3. Each player puts `flyer.cs` in the `keymaps` folder and chooses it in the options menu.

The mod does not make flyers available. The server or the map must allow them.

**A player's flyer can end the server** at the moment the player joins with it. That is a fault of the game, not of
BoostX. [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md), section 2.5, "A player in a Flyer", tells what a flyer needs.

### Switching it off again

**Flight stays on after a map change.** The game keeps the remote functions, so players can go on flying on the maps
that follow. To end it, restart the server.

<details>
<summary>Evidence and details</summary>

- The steps are from `HercBoostv21_Readme.txt` and from BoostX's `readme.txt` [C]. BoostX's does not say how to choose
  the key map; F11 is from HercBoost's.
- Adding lines to a key map of your own is not in HercBoost's readme. The copy of BoostX's readme in DusterSteve's Flyer
  Pack prints that mod's five lines, without saying what they are for.
- **Why flight stays on.** Stock `loadMission()` deletes the callbacks whose names begin with `vehicle::` and a few
  other kinds. Functions such as `remoteBoostSwitch()` are not among them [S, `stdlib.cs`]. A later map that has remote
  functions of the same names replaces them.
- **Capture the flag.** `vehicle::onAdd()` of stock `CTFstdLib.cs` adds the new vehicle to its team's count and puts
  the flag back up [S]. The library's own `vehicle::onAdd()` replaces it and does neither.
- **The flyer that ends the server** was seen with an armed Banshee, in some runs and not in others [R, 1.000 server with
  a 1.003r client].
- Neither mod writes a log or stores anything about players.

</details>

## Using it in a map

**One line is enough to offer HercBoost:** load the library with `exec`. The `.mis` file needs nothing for it. This is
the top of `DM_Mars_Mess.cs` by Maj. Stormtrooper [M.I.B.]:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("BoostStdLib.cs");
```

The order matters. Loaded last, the library replaces the `vehicle::onAdd()` of `DMstdLib.cs`.

**A suggestion: load `BoostStdLib.cs` first, above the stock libraries.** Then the stock `vehicle::onAdd()` stays in
effect. HercBoost does not depend on its own. This is safer for capture the flag. No map read for this page does it.

### Tell the players

A player cannot see that a map offers flight. Say so in the game info, with the keys. `DM_Death_From_Above.cs` by Gen.
Raven [M.I.B.] does it in `onMissionLoad()`. This is a part of its text:

```
If you have the HercBoost Keymap, you can steer in mid-air & fly indefinitely.
```

The list of keys follows. The same map helps players without the key map: when they scan another vehicle or a
structure, the script makes them jump and hover for a few seconds.

### If your map has its own `vehicle::onAdd()`

Write it below the `exec` lines. Then yours is the one in effect. `H&S_Death_From_Above.cs`, by the same author, does
this to hide each vehicle from radar:

```
function vehicle::onAdd(%vehicleId)
{
   %vehicleId.turndelay = false;
   setVehicleRadarVisible(%vehicleId, false);
}
```

The first line is kept from the beta's function. Version 2.1 does not need it.

### Markers for BoostX

1. In the mission editor, place a marker where flyers should go. The readme asks for a path marker.
2. Name it `marker1`. Put it directly in `MissionGroup`, not in a group inside it.
3. For a second place, do the same with the name `marker2`.
4. Load the library in the map's script: `exec("BoostXstdlib.cs");`.

Step 4 follows from the code. The readme only gives the console command, and no map that loads BoostX is known.

### Maps that load it

| Script | Author | Note |
|---|---|---|
| `DM_Death_From_Above.cs` | Gen. Raven [M.I.B.] | names the keys in its game info |
| `H&S_Death_From_Above.cs` | Gen. Raven [M.I.B.] | Hide & Seek on the same map |
| `DM_Mars_Mess.cs` | Maj. Stormtrooper [M.I.B.] | does not tell players about the keys |
| `DM_AC_TRAINING_A.cs` | =HSE=MAJESTIC | does not tell players about the keys |

**Two libraries load it too:** `FireStormStdLib.cs` by HitMan and `D3StdLib.cs` (Dolphin III). Do not load these just
for flight. They also give every player commands that destroy other players' vehicles, with no check of who asks.

### Maps that use only its keys

Many maps never load the library but answer the same four keys in their own way. A player needs only the key map.

| Map | The keys there |
|---|---|
| Command & Destroy maps, Gen. Raven [M.I.B.] | choose and buy: [COMMAND_AND_DESTROY.md](COMMAND_AND_DESTROY.md) |
| `SS_Sorcery.cs`, Com. Sentinal [M.I.B.] | choose and cast spells |
| `SS_Chess.cs`, Com. Sentinal [M.I.B.] | move the cursor |
| `RC_Rampage.cs`, Gen. Raven [M.I.B.] | drive the remote-controlled car or plane |

<details>
<summary>Evidence and details</summary>

- **Why the order is free.** Each remote function sets the variables that its movement tests. `vehicle::onAdd()` only
  gives them their first values [C], and one never set is not `== true` [R, 1.003r and 1.000].
- `DM_AC_TRAINING_A.cs` shows that the library works out without its `vehicle::onAdd()`: it loads `BoPstdlib.cs` last,
  whose function of that name replaces it. It also loads `TrigonometryStdLib.cs` after HercBoost. That file has the
  same `sin()`, `cos()` and `round()`, by the same author. Use its version 2.1 too: the author's news of 06/29/01 says
  that both files had errors in `sin()` before.
- The maps' comment "Beta version...doesn't work too well." stands beside the `exec` line in both Death From Above
  scripts. Which version a server really loads depends on the `BoostStdLib.cs` in its folder: map pack 5 brought the
  beta, map pack 6 brought 2.1 with the same map scripts.
- The `.mis` files of all four maps hold drop points, terrain and buildings, and no object for the library.
- **On stock terrain only the server needs the map files:** [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md),
  "When a player cannot join".
- `xj9.cs`, in the key map folder of the xj9 mod, loads the library and then `enableFlyers.cs`.
- `SP_Dragonfly.cs` (/ {HM} Sabre -^-) and `ItemStdLib.cs` answer some of the four keys in their own way too.
- Two different files are called `D3StdLib.cs`. The one headed "Dolphin III (FX Included) - Version 1.0" loads
  HercBoost; the one in `Dolphin III - Beta 1.rar` does not.
- `FireStormStdLib.cs` also sets `$telnetport` and a fixed `$telnetpassword`, which anyone with the file can read.

</details>

## Settings

There are no settings. The numbers stand in the functions. To change one, edit your copy of `BoostStdLib.cs` 2.1 on the
server; players need nothing new.

| Line in 2.1 | Value | Meaning |
|---|---|---|
| 63 | `+ 5` | meters up at each step of the boost |
| 65 | `0.1` | seconds between two steps of the boost |
| 76 | `+ 0.2` | meters up at each step of the hover |
| 78 | `0.1` | seconds between two steps of the hover |
| 87 | `%hypotenuse = 10` | meters forward at each step |
| 95 | `+ 0.2` | meters up at each step forward |
| 97 | `0.25` | seconds between two steps forward |

In `BoostXstdlib.cs` you can change the two marker names (lines 78 and 84) and the 2 meters of each landing step (line
95).

**Shorter times mean more work for the server.** See [what it costs](#what-it-costs-the-server).

## How it hooks into the game

### What a player may make the server do

A key sends one word to the server with `remoteEval(2048, ...)`; 2048 is the server. The server then runs the function
of that name with `remote` in front.

| Sent by the player | Function on the server | Mod |
|---|---|---|
| `boostswitch` | `remoteBoostSwitch(%player)` | HercBoost |
| `hoverswitch` | `remoteHoverSwitch(%player)` | HercBoost |
| `forwardswitch` | `remoteForwardSwitch(%player)` | HercBoost |
| `ignitionswitch` | `remoteIgnitionSwitch(%player)` | BoostX |
| `landswitch` | `remoteLandSwitch(%player)` | BoostX |
| `landpadswitch`, `landpad2switch` | `remoteLandpadSwitch(%player)`, `remoteLandpad2Switch(%player)` | BoostX |
| `cancelswitch` | `remoteCancelswitch(%player)` | both |

- **A player can move only their own vehicle.** The server itself fills in `%player`, and the functions take nothing
  else from the player.
- **Every player may use them.** There is no password and no list of admins.
- **The key map is not a lock.** A player can also type `remoteEval(2048, boostswitch);` in their console.

### What a map must know

- **Both libraries replace `vehicle::onAdd()`.** The one loaded last is in effect. What the stock one did is lost: in
  deathmatch, setting the vehicle to the Red team; in capture the flag, the count of the team.
- **Do not reuse their function names** in a map that loads them. The short ones are easy to hit by accident.

| Library | Names it uses, besides the remote functions |
|---|---|
| HercBoost 2.1 | `boost`, `hover`, `forward`, `sin`, `cos`, `round`, `adjustAngle`, `RadToDeg` |
| BoostX | `land`, `landpad`, `landpad2`, `ignition`, and the global `$marker` |

HercBoost also fills the globals `$sin0` to `$sin360` and `$cos0` to `$cos360`. Death messages, scores and logs are not
touched.

### What it costs the server

**HercBoost makes the server work for as long as somebody flies.** Nothing runs for a player who does not press the
keys. A hover goes on after the vehicle has come down, until Ctrl+A.

| One flying player | Steps a second |
|---|---|
| boost or hover | 10 |
| forward | 4 |

Each step reads the position, sets a new one and plans the next step. So ten hovering players make 100 steps a second.
What that means for the speed of a server was not measured. BoostX repeats steps only while a flyer lands: 10 a second.

<details>
<summary>Evidence and details</summary>

- The lists are from `BoostStdLib.cs` 2.1 and `BoostXstdlib.cs` [C]; the stock functions from `DMstdLib.cs` and
  `CTFstdLib.cs` [S]. In team deathmatch the stock function does nothing.
- `remoteEval()` runs `remote<Name>(<sender's ID>, ...)` on the server [R, 1.003r and 1.000].
- One step of boost or hover is three `getPosition()`, one `setPosition()` and one `schedule()`. A step forward has a
  fourth `getPosition()`, for the heading, and calls `cos()` and `sin()`.
- The functions do not test whether the player has a vehicle. What a key press from the wait room starts is not known.

</details>

## Techniques worth knowing

This section is for people who write scripts.

### A movement that repeats itself

`boost()` moves the vehicle one step, then asks the game to call it again a moment later. A dot-operator variable tells
it when to stop:

```
function boost(%vehicleId)
{
   if(%vehicleId.cancel == true) return;
   else if(%vehicleId.boost == true)
   {
      %x = getposition(%vehicleId, x);
      %y = getposition(%vehicleId, y);
      %z = getposition(%vehicleId, z) + 5;
      setPosition(%vehicleId, %x, %y, %z);
      schedule("boost(" @ %vehicleId @ ");", 0.1);
   }
}
```

The vehicle ID is pasted into the text with `@`. A `%` variable no longer exists when the text is run.
(`BoostStdLib.cs` 2.1)

### A key that works while it is held

A key can send one command when it goes down and another when it comes up. `make` is down, `break` is up:

```
bindCommand(keyboard0, make, control, "w", TO, "remoteEval(2048, forwardswitch);");
bindCommand(keyboard0, break, control, "w", TO, "remoteEval(2048, cancelswitch);");
```

(`HercBoost_Keymap.cs`)

### Moving the way the vehicle faces

Turn the heading into degrees, add 90, and use cosine for x and sine for y:

```
%rot = getPosition(%vehicleId, rot);
%angle = RadToDeg(%rot);
//Not sure exactly why I need to add 90 degrees, but it works
%xOffset = cos(%angle + 90) * %hypotenuse;
%yOffset = sin(%angle + 90) * %hypotenuse;
```

The comment is the author's. The reason for the 90 degrees: heading 0 is north, the y direction, and angle 0 of a
cosine is the x direction. (`BoostStdLib.cs` 2.1)

### A table in place of a missing command

The language has no sine. The script writes all values down, one for each whole degree, and looks them up:

```
$sin30 = 0.5;

function sin(%angle)
{
   %angle = round(adjustAngle(%angle));
   return $sin[%angle];
}
```

`$sin[30]` and `$sin30` are the same variable. `adjustAngle()` first brings the angle between 0 and 360.
(`BoostStdLib.cs` 2.1)

## Known problems

All of these were read in the code, except where the author is named.

### HercBoost

- **Pressing a key again makes the vehicle faster.** Each press of Ctrl+S or Ctrl+D starts one more movement while the
  first goes on. Two presses move the vehicle twice as often, and cost the server twice the work. Ctrl+A stops them all.
- **It does not stop when the vehicle is destroyed.** The script never tests for that, so it goes on moving the wreck.
- **It knows nothing of the map's rules.** Nothing in the script keeps a player inside walls or on a race track, or stops
  a flag carrier from flying.
- **The beta "doesn't work too well"**, in the words of Gen. Raven beside the `exec` line.

A suggestion for the first problem, in no script read for this page. Add the middle line to `remoteBoostSwitch()`:

```
   %vehicleId.forward = false;
   if(%vehicleId.boost == true) return;
   %vehicleId.boost = true;
```

`remoteHoverSwitch()` needs the same with `.hover`, just above `%vehicleId.hover = true;`. Put it no higher: the lines
above it end the rise. A stop and a new press within a tenth of a second can still start two.

### BoostX

- **It is not only for flyers, whatever the head of the file says.** Every vehicle that enters the map gets the take-off
  order: Hercs and tanks, and vehicles of computer pilots too. Use it only on maps where everyone flies.
- **It never takes its orders back.** An order to a player's vehicle steers it while the order lasts. The script has no
  key that ends one.
- **Land switches the flyer off in the air.** The order to shut down comes with the first step, at any height. Dynamix's
  own comment on this order says that such a flyer "SMACKS INTO THE GROUND".
- **Landing does not look at the ground.** The script goes on lowering the flyer and ordering it to shut down. Pressing
  Ctrl+E again starts a second lowering beside the first.
- **Without the markers, Ctrl+A and Ctrl+D have no place to go to.** The script does not check that they exist.

<details>
<summary>Evidence and details</summary>

- **Two movements at once.** `remoteBoostSwitch()` calls `boost()` without asking whether one is running (lines 18-25).
  Both see `.boost` as true. The same can happen in forward flight, if the key is pressed again within a quarter of a
  second of its release.
- **The wreck.** After a death the player's vehicle ID goes on giving the wreck [R, 1.004 and 1.000], and a wreck keeps
  its dot-operator variables [R, 1.004, 1.003r and 1.000]. So the movement ends when a key stops it or when the wreck
  is deleted. A new vehicle starts with none.
- **A hosted game** keeps its scheduled calls through a map change; a dedicated server drops them [S; R, 1.004 and
  1.000].
- **Orders to a player's vehicle.** An order such as `Guard` drives a joined player's Herc while it lasts
  [R, 1.004], and `order(%v, Clear);` hands it back [E, 1.004]. For a flyer, `Clear` was not run.
- **`Guard` in `vehicle::onAdd()`** is line 17 of `BoostXstdlib.cs`. It runs for every vehicle that is added, one with a
  computer pilot too.
- **Shutting down in the air:** the comment is in stock `HA3.cs`, above a line that is switched off [S]. In the
  game's code nothing brakes the fall [E, 1.004]. Two computer flyers dropped from 100 m were damaged and not destroyed
  [R, a rebuilt 1.004, not stock]. What the fall does to a player's flyer was not run.
- Whether letting go of Ctrl before W still sends the stop is not known. If a vehicle flies on, Ctrl+A stops it.

</details>

## Credits and sources

| Who | What |
|---|---|
| Com. Sentinal [M.I.B.] | HercBoost 2.0 and 2.1 |
| {TE} &#124;Emperor&#124; Logan | BoostX |
| Blackhawk | the note in `dm_maps3.zip` that names the beta's two maps |

The beta names nobody. Its comments show two people at work: one explains to the other how the forward movement was
rewritten.

<details>
<summary>Files read for this page</summary>

- `BoostStdLib.cs`: beta, 2.0 and 2.1. `HercBoost_Keymap.cs` headed 2.0 and 2.1, `HercBoost Keymap.cs`,
  `HercBoost_Flyer_Keymap.cs`.
- `BoostXstdlib.cs` and `flyer.cs`.
- `HercBoostv21_Readme.txt`, `Boost Readme.txt`, both copies of BoostX's `readme.txt`, and the parts of
  `MIB_MapPackv6-1_Readme.rtf` about the key map.
- The four maps that load the library, with their `.mis` files.
- Parts of `FireStormStdLib.cs`, `D3StdLib.cs`, `BoPstdlib.cs`, `TrigonometryStdLib.cs`, `enableFlyers.cs`, `xj9.cs`,
  `SS_Sorcery.cs`, `SS_Chess.cs`, `RC_Rampage.cs`, `SP_Dragonfly.cs` and `ItemStdLib.cs`.
- Stock `DMstdLib.cs`, `CTFstdLib.cs` and `stdlib.cs`.
- Saved pages of the M.I.B. site: the news of 06/29/01 and the download page.

</details>

## How we know

This page was read in the mods' scripts and readmes; it was not checked in a running game. Line numbers are those of
`BoostStdLib.cs` 2.1 and `BoostXstdlib.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly the two mods' own |
| [S] | a script that came with the game |
| [R, 1.004] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
