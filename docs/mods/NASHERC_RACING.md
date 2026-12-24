# NASHERC Racing

NASHERC Racing is a community mod that adds a race mode to Starsiege multiplayer: up to 10 players race 5 laps round a
closed track with a pit road, in armed vehicles. Com. Sentinal [M.I.B.] scripted it. With it you can run a race
server, build a track of your own, or learn from how its script is made.

The mod's files are **not included** with this document. It was written from the mod's scripts and readmes, not from play.

**Words used on this page**

| Word | Meaning |
|---|---|
| map, track | a race course: a `.mis` file (objects) and a `.cs` file (script) |
| library | a script that many maps share; here `NASHERCstdLib.cs` |
| `exec()` | runs another script |
| stock | made by Dynamix and shipped with the game |
| drop in | to arrive on the map in a vehicle, after joining |
| trigger | an area on the map that runs a function when a vehicle enters it |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the game's numbers for a player and for a vehicle; they differ |
| dot-operator variable | a value kept on an ID, such as `%player.points` |
| dedicated server | a server that runs on its own, nobody playing on it |
| config | a dedicated server's settings script |

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making a map for it](#making-a-map-for-it)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

<details>
<summary>Evidence and details</summary>

- The head of the library reads "NASHERC Racing Standard Library (version 2.0)". Each track is a `RACE_*` map with a
  short script.
- The library was shipped between 2001 and 2003 in the NASHERC Racing Fan Pack and in M.I.B. Map Packs 6 and 6.1.
- Before the library, each race map carried the whole race code itself (M.I.B. Map Pack 5, early 2001).
- Line numbers on this page are those of `NASHERCstdLib.cs` 2.0.

</details>

## What it does

### The race, step by step

1. **The countdown.** It starts when a vehicle enters the game while at least 2 players are connected. It lasts 180
   seconds. Two walls hold the vehicles in: one in front of the drop points, where vehicles arrive, and one behind.
2. **The start.** The front wall moves away and everybody sees "GREEN FLAG! GO GO GO!". The back wall follows 7
   seconds later.
3. **The laps.** The first crossing of the finish line starts lap 1.
4. **The end.** The first player to complete lap 5 wins. Everybody gets a message box, and the map ends 10 seconds
   later.

**No fighting before the start.** A vehicle that is hit is healed at once, and the attacker is told "You cannot attack
a player until after the race begins!".

### What counts as a lap

A vehicle must enter three triggers in this order:

1. `checkpoint1`
2. `checkpoint2`
3. `finishline`

`checkpoint2` is ignored until `checkpoint1` has been passed. If only one of the two has been passed, `finishline`
counts nothing.

The first crossing of the finish line only starts lap 1. Each later crossing that counts tells the player their lap
time. The first player to start a lap is announced to everybody as the leader.

### Dying, joining late, leaving

- **You die in the race.** You may drop in again. Your new vehicle is moved to checkpoint 1 or checkpoint 2, whichever
  you passed last on this lap. If you passed neither, it stays at its drop point.
- **You join during a race.** You have to wait for the next race. Any vehicle you bring in is destroyed, with a
  message that says so.
- **A racer leaves and one is left.** That one is named the winner.
- **No racer is left.** A message says that the race will restart.
- **A player leaves during the countdown and only one is left.** A message says the same.

In the last three cases the script ends the map 5 seconds later. It does not start the same race again itself.

### The pits

The triggers `pitroad` and `exitpitroad` tell everybody about the stop and how long it took. The repair and reload
come from stock pads on the pit road. A pad is a trigger that repairs or reloads a vehicle. **These pads work only on
a vehicle that is shut down.**

<details>
<summary>Evidence and details</summary>

- Countdown: `vehicle::onAdd()`, line 245. There is a HUD timer, and messages at 120, 60, 30, 15 and 10 seconds and
  then every second.
- Healing before the start: `vehicle::onAttacked()`, line 400.
- Start: `startRace()`, line 691. It sets `$racing`.
- Joining late: the player is marked `late`, and `vehicle::onAdd()` destroys the vehicle. The next map clears the mark
  (`onMissionLoad()`).
- Pits: the pads are `ZenAll` on nearly every track. That they need a shut-down vehicle is in `multiplayerStdLib.cs`
  [S].
- End: the winner's lap calls `missionEndConditionMet()`. Nobody else can complete the fifth lap: `$winner == false`
  is in the condition, line 610.
- Players leaving: `player::onRemove()`, line 344.

</details>

### The scoreboard

| Column | Function | Value |
|---|---|---|
| Squad | `getSquad()` | game command |
| Laps Completed | `getPlayerScore()` | `%player.points`, one per lap |
| Laps Led | `getLapsLed()` | `%player.lapsled`: laps the player was the first to complete |
| Fastest Lap | `getFastestLap()` | text such as `Lap 2 - 1 minute, 32 seconds`. It can be wrong: see [Known problems](#known-problems) |
| Point Standings | `getStandings()` | see below |
| Kills, Deaths | `getKills()`, `getDeaths()` | game commands |
| Vehicle | `getVehicle()` | the name of the vehicle last dropped in |

**Point standings** run on from race to race. They add up:

- 1 point for each kill
- 1 point for each lap led
- 4 points for having led at least one lap
- 1 point for each lap completed
- 10 points for the win
- the standings of the races before (`%player.record`)

They are saved when somebody wins. A race that ends without a winner at the line adds nothing. **They last only as
long as the player stays connected.**

<details>
<summary>Evidence and details</summary>

- The scoreboard has the deathmatch columns, line 754.
- `getStandings()` is at line 744.
- `player::onAdd()` sets the standings to 0.

</details>

### The series

A series is one of the race's classes. It decides what may be driven and fitted. A map names its series in `$Series`
and gives the short form in `$SeriesAbbreviation`.

In the table, the id is the number of the vehicle type, not a vehicle ID. "Mixed tech" means that human vehicles may use
Cybrid components, and Cybrid vehicles human ones.

| `$Series` | `$SeriesAbbreviation` | Vehicles allowed (id) | Mixed tech | Mass limit |
|---|---|---|---|---|
| `"Winston Cup"` | `"WC"` | Knight's Talon (13), Seeker (20), Goad (21), Emancipator (30) | no | none |
| `"Busch"` | `"BSH"` | Knight's Apocalypse (10) | yes | 40 |
| `"Seeker"` | `"SK"` | Seeker (20) | yes | none |
| `"Craftsman Tank"` | `"TK"` | Knight Disrupter (17), Bolo (25), Predator (41) | yes | 45 |
| `"Goad/Talon"` | `"GT"` | Knight's Talon (13), Goad (21) | no | none |
| any other text | your own | all | yes | none |

Each series also has its own list of weapons and components. With any other text as the series, 18 weapons are barred.

**On a dedicated server the map's `$Series` changes only text.** The server's config sets the limits there: see
[Installing and running](#installing-and-running).

<details>
<summary>Evidence and details</summary>

- Each track exists once per series. Clockwork exists only for the Winston Cup.
- The rules are in `setDefaultMissionOptions()`, line 101, and `setDefaultMissionItems()`, line 816. The weapon and
  component lists are in the second.
- The library calls the "any other text" case "Unrestricted except for unfair weapons".

</details>

## The files

| File | What it is | Where it goes |
|---|---|---|
| `NASHERCstdLib.cs` | the library: the whole race | `Starsiege\multiplayer`, beside the maps |
| `RACE_<series>_<track>.cs` and `.mis` | a track, one pair for each series | `Starsiege\multiplayer` |
| `Server_NASHERC_BSH.cs`, `_GT`, `_SK`, `_TK`, `_WC` | dedicated server configs, one for each series | the Starsiege main folder |
| `*_NAS_*.bmp` | vehicle skins (Fan Pack) | `Starsiege\skins` |
| `*_NAS_*.veh` | vehicle setups for each series (Fan Pack) | the readme does not say |
| `Nasherc_*.bmp` | six logos (Fan Pack) | anywhere: "store the following files someplace safe" |

### The packs

| Pack | Race maps | What to know |
|---|---|---|
| `NASHERC_Fanpack.zip` | 100 (20 tracks) | also has skins, vehicle setups and logos |
| `NASHERC_Tracks.zip` | 100 (20 tracks) | tracks, library and configs only |
| `MIB_MapPackv6-1.zip` | 101 | adds the track Clockwork |
| `mib_mappack6.zip` | 100 (20 tracks) | four of its five Sewer scripts are wrong: see [Known problems](#known-problems) |
| `MIB_MapPack5.zip` | 60 (12 tracks) | older: no library, each script holds the whole race |

**Do not mix Map Pack 5 with the later packs on one server.** Its maps have the same file names as later ones, so the
file copied last is the one that runs.

### The tracks

These are the tracks on the library, as named in `RACE_<series>_<track>`:

| Track creator | Tracks |
|---|---|
| Com. Sentinal [M.I.B.] | Bristol, California, Charlotte, Daytona, Deep_Space, Martinsville, Sears_Point, Texas |
| Gen. Deathrow [M.I.B.] | Atlanta, LA, Manhattan, New_York |
| Gen. Raven [M.I.B.] | Phoenix, Rockingham, Talladega |
| Gen. Stormtrooper [M.I.B.] | Sewer, Sidewinder, Clockwork |
| Col. Stormtrooper MIB | Crater |
| Emanc\*s Fart [M.I.B.] | FartWay |
| {RR}_Gen. Spawne32-HC- | RR_Spawne32 |

<details>
<summary>Evidence and details</summary>

**The library file.** The one described here has 43,187 bytes. It is byte for byte the same in every pack looked at:

`a94b613f78ddd1fa3097a6652abb7ac4134b2053dec352ae1c00b2f904624cdd` (sha256)

**Dates of the packs.** Those of files are the dates inside the zips.

- `MIB_MapPack5.zip`: readme of 2001-03-01.
- `mib_mappack6.zip`: library file dated 2001-09-06, readme 2001-09-09.
- `NASHERC_Fanpack.zip`: the readme of 2001-06-10 names 16 tracks; the files run to 2002-08-11.
- `MIB_MapPackv6-1.zip`: readme of 2003-04-07. Its extra track `RACE_WC_Clockwork` is not in the cycle of
  `Server_NASHERC_WC.cs`.

**Track creators.** The names are as in the file.

- The head of Gen. Stormtrooper's files draws the S as `_\`.
- `$missionCreator` gives two names differently: Emancipator\*s Fart [M.I.B.] and {RR}Spawne32.

**How many scripts.** 116 different race map scripts run the library.

- 96 are in `mib_mappack6.zip` (its five Sewer files are one and the same).
- 20 more are in the later packs: Clockwork, new versions of Deep_Space, FartWay and Rockingham (five each), and Sewer
  for the four other series.

</details>

## Installing and running

### Set up a server

1. Get one of the packs that has the library, such as `NASHERC_Fanpack.zip`.
2. Move the five `Server_NASHERC_*.cs` files into the Starsiege main folder.
3. Move the remaining `.cs` and `.mis` files into `Starsiege\multiplayer`.
4. Run **one series at a time**, with that series' config.

Each config lists its series' maps and sets 10 players, with no time or frag limit.

**The config enforces the series on a dedicated server.** A map's `$Series` changes only text there. To change what is
allowed, change the config.

**A game hosted from the Create Game screen, inside the game, is different.** There the map's `$Series` sets the
limits.

### Set up a player

The library has no functions that run on a player's machine. It sends players only messages, the game info text, a
sound, timers and a camera view.

The Fan Pack's skins are a separate step:

1. Move the skin files into `Starsiege\skins`.
2. Run `remapart.exe` in the Starsiege main folder.
3. Start (or restart) Starsiege.

<details>
<summary>Evidence and details</summary>

- The steps are from the Fan Pack's `NASHERC_Readme.txt`. For the server: move the five configs "into your Starsiege
  MAIN directory", then "move all of the remaining .cs and .mis files into your Starsiege\multiplayer folder. (These
  are the maps and scripts)". The setup files are not named in these steps.
- For the skins: "into your Starsiege\skins folder", then "Run remapart.exe in your Starsiege main directory" and
  "Start (or restart) Starsiege".
- The five configs also set `$server::TeamPlay` false, `$server::DropInProgress` true, and the series' mass limit and
  mixed-tech rule. The maps are `$MissionCycling::Stage0` to `Stage19`.
- Each config defines `setAllowedItems()` with the same allow list as the library's. Stock 1.004's `loadMission()`
  calls `setAllowedItems()` before each map [S, `stdlib.cs`].
- The library's `setDefaultMissionOptions()` and `setDefaultMissionItems()` are called only by the Create Game screen,
  never by a dedicated server [E, retail 1.000 and 1.004].
- For the 1.000 case see [`CS_GEN.md`](../CS_GEN.md), sections 4 and 19.

</details>

## Making a map for it

You need two files with the same name:

1. **The `.mis`**, made in the mission editor. It holds the track, the walls and the triggers.
2. **The `.cs`**, a short script. You can copy one from a race map, or have `tools/cs_gen.py` write it: see
   [`CS_GEN.md`](../CS_GEN.md), section 19.

The race maps are named `RACE_<series>_<track>`, and both files go into `Starsiege\multiplayer`.

The author's own instructions stand in the library and again in every map script.

### What the `.mis` must hold

These are the author's instructions. First build a closed track with a pit road that is not a short cut. Then place the
objects in the table. The script class is a name you give an object in the editor. Write it as shown: the library's
functions answer to it.

| Object | Script class | Place |
|---|---|---|
| trigger | `finishline` | the start/finish line |
| trigger | `checkpoint1` | a third of the way round |
| trigger | `checkpoint2` | two thirds of the way round |
| trigger | `pitroad` | the beginning of the pit road |
| trigger | `exitpitroad` | the end of the pit road |
| 2-3 pad triggers | `ZenAll` | on the pit road |
| `MissionGroup\StartGates\StartGate` | `StartGate` | right before the finish line |
| `MissionGroup\StartGates\BackWall` | `BackWall` | 100-150 metres behind `StartGate` |
| 10 deathmatch drop points | | between the two walls |

- **Turn "Is Sphere" off on all the triggers,** as the author asks. They warn that with it on, laps are counted wrongly.
- **The walls are bridges, rotated until they stand as walls.** Sink `StartGate` so that a Herc (a walking
  vehicle) sees over it. Leave `BackWall` high.
- **Keep the names `StartGate` and `BackWall`, and their folder `StartGates`.** The library finds the walls by them.

<details>
<summary>Evidence and details</summary>

- The instructions are in the library's lines 51-99.
- `onMissionStart()` finds the walls by path.
- Com. Sentinal on the triggers: `VERY IMPORTANT: Make sure that all of the triggers in the map have "Is Sphere"
  disabled. IF they DO NOT have it disabled, then errors in lap scoring WILL occur.`
- In `RACE_WC_Atlanta.mis` and `RACE_WC_Daytona.mis` the five race triggers are boxes; the `ZenAll` pads are
  40 x 40 x 40 with "Is Sphere" on. In a cube that changes nothing: the pad ends at its box [E, 1.004].
- In `RACE_WC_Talladega.mis` `pitroad` and `exitpitroad` have "Is Sphere" on too. Their box is 20 x 70 x 40. By the same
  reading the ends are cut off: they work only within about 20 meters of the middle (worked out, not run).
  The lap triggers have "Is Sphere" off in every Winston Cup map of the Fan Pack.
- A third wall, `MissionGroup\StartGates\ExtraWall`, is optional: "this is used only if you need an extra wall to move
  at the start of the race" (line 695). Six tracks have one (`RACE_WC_Daytona.mis` is one of them). It is not in the
  instructions.
- LA's pads are the stock `BlueZen` and `RedZen` instead of `ZenAll` (`RACE_WC_LA.mis`). See `$zenWaitTime` under
  [Settings](#settings).

</details>

### What the `.cs` must hold

Write three parts, in this order:

1. the three `exec()` lines, in the order shown
2. the track's values
3. the hooks you want to fill in: functions that the library calls and leaves empty for your map

**A value written above the `exec()` lines is lost.** The library sets all these values itself when it runs, to those
of the track Daytona.

From `RACE_WC_Atlanta.cs` by Gen. Deathrow [M.I.B.], comments left out:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("NASHERCstdLib.cs");

$missionName = "Atlanta Motor Speedway"; //Track Name

$Series = "Winston Cup";  //Series name
$SeriesAbbreviation = "WC";  //Series Abbreviation

$missionCreator = "Gen. Deathrow [M.I.B.]";
$downloadMessage = "You can download this & other missions made by " @ $missionCreator @ " in the \"MIB Map Packs\" on the MIB Website at www.starsiegemeninblack.cjb.net.";

$checkpoint1x = 968.682; //Checkpoint #1 x coordinate
$checkpoint1y = 142.599;  //Checkpoint #1 y coordinate
$checkpoint1z = 96.2706;  //Checkpoint #1 z coordinate
$checkpoint1rot = 0;  //Checkpoint #1 rotation coordinate (degrees)

$checkpoint2x = 1153.12;  //Checkpoint #2 x coordinate
$checkpoint2y = 1989.74;  //Checkpoint #2 y coordinate
$checkpoint2z = 102.711;  //Checkpoint #2 z coordinate
$checkpoint2rot = 180;  //Checkpoint #2 rotation coordinate (degrees)

function NashercOnMissionStart()
{
   temperateSounds();
}

function NashercOnMissionLoad()
{
   cdAudioCycle("CloudBurst", "NewTech", "Mechsoul");
}
```

The coordinates are those of the checkpoint triggers, or a spot close by. A racer who died is put there. The rotation
is the way the new vehicle faces.

## Settings

Set these in the map's `.cs`, after the `exec()` lines.

| Global | Default in the library | Meaning |
|---|---|---|
| `$missionName` | `"Daytona International Speedway"` | the track's name in the game info and the welcome |
| `$Series` | `"Winston Cup"` | the series, written exactly as in [the table above](#the-series) |
| `$SeriesAbbreviation` | `"WC"` | text in the game info and the welcome |
| `$missionCreator` | `"Com. Sentinal [M.I.B.]"` | the name used in `$downloadMessage` |
| `$downloadMessage` | built from `$missionCreator` | a line in the game info and the welcome |
| `$checkpoint1x`, `y`, `z`, `rot` | Daytona's | where a racer is put back after checkpoint 1; `rot` in degrees |
| `$checkpoint2x`, `y`, `z`, `rot` | Daytona's | the same after checkpoint 2 |

**Write `$downloadMessage` again after `$missionCreator`,** as the Atlanta script does. The library builds it when it
runs, so without that line it names Com. Sentinal.

**Not settings:** the number of laps (5), the countdown (180 seconds) and the 2 players needed are fixed in the code.

### If you use the stock coloured pads

Stock `ZenAll` pads use fixed rates and no wait. The stock coloured pads do have a wait, and the library sets it to 0,
so they never run dry. If you want the wait, set it again after the `exec()` lines:

| Global | Pads that read it | Stock value | In the library |
|---|---|---|---|
| `$zenWaitTime` | `YellowZen`, `BlueZen`, `RedZen`, `PurpleZen` | 70 seconds | 0 |
| `$padWaitTime` | the coloured ammo pads | 40 | 0 |

<details>
<summary>Evidence and details</summary>

- The library sets `$healRate` (100), `$ammoRate` (3), `$padWaitTime` (0) and `$zenWaitTime` (0) in lines 157-160. The
  race code reads none of them.
- The pads' rates and waits are in `multiplayerStdLib.cs` [S].

</details>

## How it hooks into the game

### Names your map must leave alone

The last definition of a function to be loaded is the one that counts. `NASHERCstdLib.cs` is executed after the stock
libraries, so its functions replace theirs. **Do not define any of these names in your map.** Your version would
replace the library's, and that part of the race would be gone.

- **Mission:** `onMissionStart()`, `onMissionLoad()`, `onMissionEnd()`
- **Players:** `player::onAdd()`, `player::onRemove()`
- **Vehicles:** `vehicle::onAdd()`, `vehicle::onAttacked()`, `vehicle::onDestroyed()`
- **Scoreboard:** `initScoreBoard()`, `getPlayerScore()`, `getLapsLed()`, `getFastestLap()`, `getStandings()`,
  `getVehicle()`
- **Rules:** `setDefaultMissionOptions()`, `setDefaultMissionItems()`
- **The race:** `countdown()`, `startRace()`, `resetPlayerDelay()`
- **Triggers:** the `trigger::OnEnter()` functions of `finishline`, `checkpoint1`, `checkpoint2`, `pitroad` and
  `exitpitroad`

Use the hooks below instead.

<details>
<summary>Evidence and details</summary>

- The stock functions replaced are from `stdlib.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs` and `DMstdLib.cs`.
- `getLapsLed()`, `getFastestLap()`, `getStandings()`, `getVehicle()`, `countdown()`, `startRace()`,
  `resetPlayerDelay()` and the trigger functions are the library's own.
- Of the stock libraries the race still uses `timeDifference()` and the pads.
- What the replaced stock functions did besides is gone: the log lines for joins, kills and the final scores
  (`missionStdLib.cs`, `DMstdLib.cs`), and the stock death messages. The library has death messages of its own.
- The library's `onMissionEnd()` calls only `flushConsoleScheduler()`, which cancels every pending `schedule()` [S].
  Stock 1.004's `loadMission()` does the same on a dedicated server.

</details>

### The hooks

The library calls 16 functions that it leaves blank for your map. Define the ones you need, after the `exec()` lines.
This example, written for this page, sends everybody a message when a player wins:

```
function NashercOnFinishRace()
{
   say("Everybody", 1, "The race is over!");
}
```

**The map and the race**

| Hook | Called |
|---|---|
| `NashercOnMissionLoad()` | at the end of `onMissionLoad()`; the maps start their music here |
| `NashercOnMissionStart()` | at the end of `onMissionStart()`; the maps start their sounds here |
| `NashercOnStartCountdown()` | the countdown starts |
| `NashercOnStartRace()` | the race starts |
| `NashercOnFinishRace()` | a player wins |

**Players and vehicles**

| Hook | Called |
|---|---|
| `NashercPlayerOnAdd(%player)` | a player joins |
| `NashercPlayerOnRemove(%player)` | a player leaves. It may name the wrong player: see [Known problems](#known-problems) |
| `NashercVehicleOnAdd(%vehicleId)` | after the library has handled a new vehicle |
| `NashercVehicleOnAttacked(%attacked, %attacker)` | a vehicle is hit |
| `NashercVehicleOnDestroyed(%destroyed, %destroyer)` | a vehicle is destroyed |

**Triggers**

| Hook | Called |
|---|---|
| `NashercCheckpoint1OnArrived(%trigger, %vehicleId)` | every time a vehicle enters `checkpoint1`, counted or not |
| `NashercCheckpoint2OnArrived(%trigger, %vehicleId)` | the same for `checkpoint2` |
| `NashercFinishLineOnArrived(%trigger, %vehicleId)` | the same for `finishline` |
| `NashercPitRoadOnEnter(%trigger, %vehicleId)` | a vehicle enters the `pitroad` trigger |
| `NashercPitRoadOnLeave(%trigger, %vehicleId)` | a vehicle enters the `exitpitroad` trigger |

**Allowed items**

| Hook | Called |
|---|---|
| `NashercSetExtraAllowedItems()` | at the end of `setDefaultMissionItems()`, so for the Create Game screen only |

### Values you can read, and triggers of your own

A map script can read these:

| Value | Kept on | Meaning |
|---|---|---|
| `$countdown`, `$racing` | globals | the countdown has started; the race has started |
| `.points` | the player ID | laps completed |
| `.check1`, `.check2` | the player ID | checkpoints passed on this lap |
| `.lapsled` | the player ID | laps led |
| `.late` | the player ID | joined while a race was running |
| `.lock` | the player ID | on the pit road |

A map may also add triggers of its own, under other class names.

<details>
<summary>Evidence and details</summary>

- `NashercSetExtraAllowedItems()` is not in the maps' own list of hooks. The FartWay maps use it to bar sensors (see
  [Known problems](#known-problems)).
- Maps with triggers of their own: teleports in `RACE_WC_Manhattan.cs`, a fall off the track in
  `RACE_WC_Sidewinder.cs`.
- Remote commands: none.
- **A race with other rules.** Gen. Raven's `RACE_<series>_Phoenix.cs` shows how far a map can go. It does redefine
  `vehicle::onAdd()`, both checkpoint functions and the `finishline` function. Each is a changed copy of the
  library's. The race has five checkpoints, whose places are drawn at random for each race.

</details>

## Techniques worth knowing

These ideas are useful in scripts of any kind. All the code is from `NASHERCstdLib.cs` by Com. Sentinal.

### Blank hooks in the library

The library calls `NashercVehicleOnAdd()` at the end of its own `vehicle::onAdd()`, and defines it empty:

```
function NashercVehicleOnAdd(%vehicleId)
{
   //Blank function
}
```

So a map can add to an event without copying the library's function.

The blank versions also clean up. Ordinary functions stay defined when the map changes. Every race map runs the
library again, so the blank versions clear the hooks that the last race map left behind.

### Checkpoints as flags on the player

A flag here is a value that says whether something has happened. Two dot-operator variables on the player ID stop a
short cut from counting:

```
   if(%player.check1 == 1)
   {
      %player.check2 = 1;
      say(%player, %player, "Checkpoint 2!");
   }
```

The finish line asks for both and sets both back to 0. They are on the player and not on the vehicle, so they outlive
the vehicle. The same two flags tell `vehicle::onAdd()` where to put a player who died.

### A gate that opens

No animation is needed. The wall is an object of the map, and `startRace()` puts it out of the way:

```
   setPosition($startgate, 900, 900, -500);
```

The back wall goes 7 seconds later, with `schedule()`. Its text has the wall's id pasted in with `@`:

```
   schedule("setPosition(" @ $backwall @ ", 900, 900, -500);", 7);
```

### A timer that is right for a player who arrives late

The library keeps the time at which the countdown started. Each new vehicle's player gets the seconds that remain:

```
      $timeLeft = 180 - (getCurrentTime() -  $countdownStartTime);
      if($ThirtySecondsLeft == false)
      {
         setHudTimer($timeLeft, -1, "Race begins in:", 1, %player);
```

These lines are the start of a longer block, so do not copy them alone.

### A championship across maps

A value on the player ID is still there on the next map, while the player stays connected:

1. When a race is won, each player's total is stored: `%playerNumber.temp = getStandings(%playerNumber);`
2. The next map's `onMissionLoad()` takes it over: `%player.record = %player.temp;`

No file is written.

<details>
<summary>Evidence and details</summary>

Where the code stands in the library:

- the checkpoint flags: `checkpoint2::trigger::OnEnter()`, line 481
- the gate: `startRace()`, lines 694-696
- the timer: `vehicle::onAdd()`, lines 298-301
- the championship: lines 636 and 201

</details>

## Known problems

The first two are stated by the authors. The others are visible in the code.

### For players and servers

- **A respawning bug, already fixed.** The readmes do not say what it was.
- **Triggers with "Is Sphere" on break the lap count.** See [What the `.mis` must hold](#what-the-mis-must-hold).
- **"Fastest Lap" can show the wrong lap.** `1 minute, 32 seconds` counts as faster than `1 minute, 5 seconds`. The
  lap times told to the player are not affected.
- **A player who is connected but never drops in counts as a racer.** While they stay, the last driver on the track is
  not named the winner.
- **Sewer in `mib_mappack6.zip` is the Winston Cup version in all five series.** The three later packs have the right
  five.
- **`RACE_TK_Phoenix.cs` names its series wrongly.** From the Create Game screen it gets the unrestricted list and no
  mass limit.
- **FartWay's sensor ban is lost in the later packs.** A syntax error drops it. The rest of the map script stands.
- **The same file names stand for two generations of maps.** A server that mixes Map Pack 5 with later packs runs
  whichever file was copied last.
- **Copy the start of a race from a later map,** not from Map Pack 5. The older scripts give the countdown timer a
  vehicle ID where the command takes a player ID.
- **The version number differs.** One readme says 2.1, but the library file is the same 2.0.

### For map scripts

- **`NashercPlayerOnRemove(%player)` may get the wrong player** when a racer leaves during a race. It can receive the
  last player of the list, not the one who left.
- **If you need the true fastest lap,** keep `getCurrentTime()` yourself, in `NashercFinishLineOnArrived()`.

<details>
<summary>Evidence and details</summary>

- **Respawning bug.** The readmes of Map Packs 5, 6 and 6.1 all say of the race maps "Update - The respawning bug has
  been fixed." The Fan Pack readme says version 2.0 "eliminates all known issues and bugs".
- **Fastest Lap.** Line 554 and its like compare lap times with `<`. The values are text from `timeDifference()`, such
  as `1 minute, 32 seconds` [S, `multiplayerStdLib.cs`]. Text that is not a number is compared as text [R], so
  `1 minute, 32 seconds` comes before `1 minute, 5 seconds`.
- **Player who never drops in.** Anyone who joined before the start has `late` false, whether they have a vehicle or
  not.
- **`NashercPlayerOnRemove(%player)`.** `player::onRemove()` uses `%player` again as its loop variable (line 355).
- **Sewer.** The five `RACE_<series>_Sewer.cs` of `mib_mappack6.zip` are one and the same file, with
  `$Series = "Winston Cup"`.
- **`RACE_TK_Phoenix.cs`** sets `$Series = "Tank"`, which is not a series name of the library.
- **FartWay.** In the five `RACE_<series>_FartWay.cs` of the Fan Pack, `NASHERC_Tracks.zip` and Map Pack 6.1 the word
  `function` is missing before `NashercSetExtraAllowedItems()` (line 204). That is a syntax error, and the game drops
  that statement and all that follows it in the file [R]. It is the last block, so the rest of the map script stands.
  The five files in `mib_mappack6.zip` have the word.
- **Two generations.** Map Pack 5 has 60 self-contained scripts with the same names as later maps on the library.
  For a player who comes during the countdown, the older `RACE_BSH_RR_Spawne32.cs` calls
  `setHudTimer($timeLeft, -1, "Race begins in:", 1, %vehicleId);`. In the last 30 seconds it sends "Get ready to race!"
  to `playerManager::vehicleIdToPlayerNum(%object)`, and `%object` is not set in that function. `RACE_TK_Phoenix.cs`
  has `%player` in both places. What a player saw is not known.
- **Version number.** The readme of Map Pack 6.1 lists `NASHERCstdLib.cs` as "version 2.1", that of Map Pack 6 as
  "version 2.0". The file is the same in both, and its head says 2.0.

</details>

## Credits and sources

- **Com. Sentinal [M.I.B.]:** NASHERC Racing, the library and eight tracks. The Fan Pack readme is "Dedicated to the
  memory of Dale Earnhardt."
- **Track creators:** Gen. Deathrow [M.I.B.], Gen. Raven [M.I.B.], Gen. Stormtrooper [M.I.B.], Col. Stormtrooper MIB,
  Emanc\*s Fart [M.I.B.], {RR}_Gen. Spawne32-HC-.

<details>
<summary>Files read</summary>

- from `NASHERC_Fanpack.zip`: `NASHERCstdLib.cs`, `NASHERC_Readme.txt`, the `Server_NASHERC_*.cs` configs,
  `RACE_WC_*.cs` (Atlanta, California, Crater, Daytona, Deep_Space, FartWay, Manhattan, Phoenix, Rockingham,
  RR_Spawne32, Sewer, Sidewinder), `RACE_TK_Phoenix.cs`, the twenty `RACE_WC_*.mis` (triggers, walls and drop points)
- from `MIB_MapPackv6-1.zip`: `MIB_MapPackv6-1_Readme.rtf`, `RACE_WC_Clockwork.cs`
- from `MIB_MapPack5.zip`: `MIB_MapPack5_Readme.txt`, `RACE_WC_Daytona.cs` (the self-contained form),
  `Server_NASHERC_WC.cs`
- from `mib_mappack6.zip`: `MIB_MapPack6_Readme.rtf`, the five `RACE_*_Sewer.cs` and the five `RACE_*_FartWay.cs`
- stock 1.004: `stdlib.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`

</details>

## How we know

Everything here was read in the scripts and readmes. It is not a report of play. Tags in the folded parts say how a
fact is known:

| Tag | Known from |
|---|---|
| none, or [C] | the mod's own files |
| [S] | a stock Dynamix script |
| [R] | behaviour of the game seen in a run |
| [E] | a reading of the game's program |

Facts marked [R] and [E] are taken from the general scripting documents: see [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
