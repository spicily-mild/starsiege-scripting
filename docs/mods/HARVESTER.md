# Harvester

Harvester is a two-team game mode for Starsiege multiplayer, made by `][)ull`. Large portions and the original idea
are by Orogogus. Players mine ore, carry it to their team's dump and spend it on turrets, refineries, computer-driven
vehicles, base expansions and a nuclear strike.

With this page you can run Harvester on a server, change its settings and make your own map for it. **The mod's files
are not included:** "The files" says which downloads hold them.

Two versions are known, 26 and 1.000. **Version 1.000 is the later one**, and this page describes it unless it says
otherwise. All of it was read in the mod's files. **It was not checked in a running game.**

### Before you start

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission editor | the game's own tool for placing objects on a map and saving them in the `.mis` |
| library | a script that maps share: here `Harvest_StdLib.cs`, the whole game mode |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| object ID | the number the game gives to an object on the map. A vehicle's is its vehicle ID |
| script class | a word set on an object in the `.mis`. It decides which function answers for it |
| trigger | an area that tells the script when a vehicle enters or leaves it |
| callback | a function that the game calls when something happens, such as `onMissionStart()` |
| dot-operator variable | a value kept on an object, such as `%vehicle.oreCarried` |
| hook | an empty function of the library that a map may fill in |
| scan, spot | two things a player can do to an object; the game tells the script |
| pylon | an object that a player scans to order something |
| nav marker | a point on the map to navigate by |
| AI | a vehicle driven by the computer |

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

### How to read this page

You can skip **Evidence and details** on a first read: it holds function names, exact numbers and rare cases.

New to the language? Start with [`BASICS.md`](../BASICS.md), then [`READING_SCRIPTS.md`](../READING_SCRIPTS.md). The full reference is
[`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).

## What it does

A round goes like this:

1. Players join Red or Blue. There are no other teams.
2. A player shuts their vehicle down in an ore patch, and it fills with ore.
3. They shut down again in their own team's supply dump. The ore goes to the team.
4. They scan a pylon at their base to order something, and the team pays for it in ore.
5. A team that loses all its target buildings has lost.

### Winning

Each team has target buildings. When the last one of a team is destroyed, the other team is announced as the winner,
and the mission ends 3 seconds later. The library has no other win rule.

**The first mission after a server start ends too early**, at the first target destroyed: see "Known problems".

<details>
<summary>Evidence and details</summary>

- All of "What it does" is [C], from `Harvest_StdLib.cs` 1.000.
- Target buildings have the script class `target`. When one is destroyed, `target::structure::onDestroyed()` lowers
  `$TargetsLeft` for its team. At 0 the other team is announced as the winner, and `MissionEndConditionMet()` runs 3
  seconds later.

</details>

### Ore

| Where | What a vehicle that is shut down does |
|---|---|
| ore patch | gains 2 units a second, until it is full |
| your own team's dump | unloads 4 units a second |
| the other team's dump | takes 4 units a second out of that team's ore |

- **How much a vehicle carries** depends on its name: 20 to 55 units. A vehicle that the library does not list carries
  10.
- **Refineries multiply what you deliver.** The team receives 4 times its refinery multiplier each second.
- **Ore patches move.** Each is put in a random place at the start of the mission. An empty one comes back at a new
  random place after 45 seconds.
- **Wrecks are worth ore.** A destroyed vehicle leaves a piece of scrap. Shooting the scrap from within 300 meters
  loads its ore.

<details>
<summary>Evidence and details</summary>

- Ore patches are triggers. The script moves them at the start of the mission and fills them with rocks.
- The capacity comes from a table by vehicle name.
- A vehicle destroyed outside an ore patch leaves scrap worth its value divided by 1000, plus the ore it carried. The
  value is that of chassis, components and weapons, from tables in the library.
- Shooting the scrap loads its ore up to the shooter's capacity.

</details>

### Building

1. Set a nav marker where the thing should stand. It must be within the radius of one of your team's bases.
2. Scan the pylon or display vehicle of your own team.
3. The cost is reserved at once. The thing appears at the marker 10 seconds later.

The silo, the nuke, `repair` and `Cancel` need no nav marker.

| Scanned object (script class) | What it makes | Ore |
|---|---|---|
| `TurretBuilderL` | light turret | 20 |
| `TurretBuilderH` | heavy turret | 30 |
| `RefineryBuilder` | refinery: adds 1 to the team's multiplier, which starts at 1 and stops at 4 | 40 |
| `expansionBuilder` | a new base centre: building is allowed around it too | 80 |
| `SiloBuilder` | the team's one nuclear silo, at a place set by the map | 100 |
| `nukeBuilder` | a nuke, ready about 3 minutes later | 200 |
| `AiBuilder` | an AI vehicle; the object's name says which | 50 to 300 |
| `repair` | repairs and reloads your vehicle and its AI guards | 45 |
| `Cancel` | drops your next order to finish; a second scan takes that back | none |

**`Cancel` does not give the ore back**, and it does nothing to a base expansion or an AI: see "Known problems".

<details>
<summary>Evidence and details</summary>

- The light turret has turret id 7, the heavy one turret id 17.
- Production of a nuke starts 3 seconds after the scan and takes 180 seconds.
- `repair` works at once, and wherever the guards are.

</details>

### AI guards

A new AI guards the vehicle of the player who ordered it. Scanning changes its orders:

| You scan | What happens |
|---|---|
| your guard | it guards your nav marker |
| the same guard again | it guards your vehicle again |
| a team-mate's guard | you take it over |
| an enemy vehicle | your guards are ordered to attack it; the order does not last (see "Known problems") |

Guards mine and unload as players do. They are reloaded every 10 seconds. **The library sets no limit on the number of
AI.**

<details>
<summary>Evidence and details</summary>

- Every 10 seconds `guardUpdater()` repeats the guard order and reloads the AI.
- Guards in an ore patch or in their own dump are ordered to shut down. That is how they mine and unload.

</details>

### The nuke

1. The team builds a silo, then orders the nuke.
2. When the nuke is ready, a player spots an enemy: that marks the enemy as the target.
3. A Draco (a flyer) is created and flies to the place where the target was.
4. It drops a bomb there. The damage has a radius of 350.

If the spotter loses the target, any player of the team has 15 seconds to spot one. After that the Draco is removed.

| The silo is lost | Result |
|---|---|
| while the nuke is being built | production stops, and the unused part of the ore is paid back |
| with the nuke ready | the nuke is gone; one time in four it goes off at the silo |
| to a nuke | neither of these happens |

<details>
<summary>Evidence and details</summary>

- Spotting is `vehicle::onSpot()`. The message to the team says to use LTADS.
- The Draco has vehicle id 131. It flies to a waypoint that the script puts at the target's position. The bomb is
  `damageArea()` with radius 350.
- The library has code to move the waypoint with the target, but it does not run (see "Known problems").
- The nuke never goes off at the silo when the Draco is already out.

</details>

### Team kills and the scoreboard

**A player who destroys something of their own team loses their vehicle** and gets a message. This counts for a
vehicle (AI included), a refinery and the silo. The server can also kick a player for it: see `$BootTKers` under
"Settings".

| Scoreboard | Columns |
|---|---|
| Players | Team, Squad, Ore (carried), Kills, Deaths |
| Teams | Ore (not yet reserved), Players, Kills, Deaths, Nuke status |

## The files

The mod's files are not included with this document. Any of the M.I.B. packs in this table holds all of version 1.000:

| File | What it is | Found in |
|---|---|---|
| `Harvest_StdLib.cs` | the library, 1.000 | `harvester_maps.zip`, `Harvester.zip`, `MIB_MapPack5.zip`, `mib_mappack6.zip`, `MIB_MapPackv6-1.zip` |
| `Harv_Desolate.cs`, `.mis` | small map; the library's head names it as the template | the same zips |
| `Harv_Desert_of_Ice.cs`, `.mis` | large map: two bases a side, teleporters, movable structures | the same zips |
| `Server_Harvester.cs` | dedicated server file | the same zips, except `harvester_maps.zip` |

Version 26 is in `HarvNuke.zip`:

| File | What it is |
|---|---|
| `Harvest_StdLib_26.cs` | the library, version 26 |
| `Harv_Generic_18.cs`, `Harv_Desert_of_Ice-1.5.cs`, with `.mis` | the maps for version 26 |
| `Server_Harvester.cs` | its server file: the same settings with the two maps for 26, without `$echoGuard` |

The maps use terrain that comes with the game.

<details>
<summary>Evidence and details</summary>

- The terrain of `Harv_Desolate` and `Harv_Generic_18` is `DM_City_on_the_Edge.ted.vol`. Both `Harv_Desert_of_Ice`
  maps use `campaign\Cybrid (Advanced)\CC1.ted.vol`.
- The two copies of 1.000 differ in one word of a comment ("original", "origanal").

sha256 of the libraries (a number that tells you whether you have the same file):

```
e986d04c011f486c3001e523c4778cec75c168070ed38c18fe7f33beb9611967  Harvest_StdLib.cs     1.000
d8226de3527eae0f15e95c492e1cc218c6f9d97a82ea544072e10b9a48a7f95e  Harvest_StdLib.cs     1.000, the copy in Harvester.zip
114cb8c619af42ec0b14aeacb817fb5a9675950a3523cba1e48ba18980e17b8a  Harvest_StdLib_26.cs  26
```

</details>

### How the two versions relate

The numbering started again: 1.000 follows 26. What changed for a user:

| | 26 | 1.000 |
|---|---|---|
| Winning | no objective | target buildings, `$Targets[...]` |
| Repairs | repair trucks (`RepairBuilder`, 75 ore), but they repair nothing | repair pylons (`repair`, 45 ore) |
| The Draco's bomb | dropped above the target, wherever it then is | dropped at the waypoint |
| A destroyed scrap piece or rock | not replaced | replaced |
| Map hooks | six | also `HarvTurretOnDestroyed()` and `HarvVehicleOnMessage()` |
| Other files | execs `ScanComponents.cs`, which is not in `HarvNuke.zip` | none |

**A map for 26 is not a map for 1.000 as it stands:** it lacks the targets and the repair pylons.

<details>
<summary>Evidence and details</summary>

- The heads of the two libraries say "ver 26 -- 11-11-00" and "ver 1.000 -- 2-23-1".
- Inside the zips the library files are dated 23 November 2000 (26) and 23 February 2001 (1.000). The template map's
  date goes from 10-29-00 to 2-23-1.
- The code agrees: 1.000 repairs mistakes that 26 still has.
- The rules text of 26 calls it "an advanced version of TDM".
- In 26 the bomb is dropped above the target, wherever the target is when the Draco reaches the waypoint.
- Scrap and rocks are not replaced in 26 because the test reads a variable that is never set.
- `ScanComponents.cs` only brings a `vehicle::onScan()` that version 26 replaces further down in its own file, and
  helper functions that nothing in version 26 calls.

</details>

## Installing and running

1. Put the library, the map scripts and the `.mis` files into `multiplayer\`.
2. Put `Server_Harvester.cs` into the game folder, like any other server file.
3. Open `Server_Harvester.cs` and look at the settings at its top (below).
4. Start the server with that file. How to start a dedicated server is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

`Harvester.zip` has a shortcut that starts the server through a restarting tool, `infiniteSpawn`:

```
infiniteSpawn starsiege -s server_Harvester.cs
```

These are the mod's own settings in `Server_Harvester.cs` (`][)ull`):

```
$HarvLog = true; // Log join/leave
$BootTKers = true;
$Warnings = 3; // How many warnings before booting a TK?
$echoGuard = true; // Echo A.I. orders to console
```

"TK" is a team-killer. What each one does is under "Settings".

<details>
<summary>Evidence and details</summary>

- No readme of its own is known. The M.I.B. map packs include the mod, and the readme of `MIB_MapPackv6-1.zip` places
  one of its other files "in the multiplayer folder along with all the maps" [C]. Step 1 follows from
  that.
- The shortcut in `Harvester.zip` is `Harvester.lnk`.
- `Server_Harvester.cs` first execs `serverLocation`, the stock file that sets `$location` [S], and builds the host
  name from it.
- It sets the team-kill options, a team game for Red and Blue, no time or kill limit, all vehicles and components
  allowed, and a cycle of the two maps.

</details>

### The join log

**The mod writes down who joins your server.** On every join, leave and team-kill kick it adds the player's name and
address, the time and the date to the file `HarvestPlayersLog.cs`. Anyone who runs the mod should know that the file
exists. It is written unless `$HarvLog` is false: `$HarvLog = false;` in `Server_Harvester.cs` turns it off.

The address is what `getConnection()` returns.

### What players need

The library has no client script and no key map, and it makes no `remoteEval()` call (a way to run a function on
another machine).

The mod's files do not say whether a player needs the map files. As a general rule, on a terrain that
came with the game they do not. The rules text shown in the game gives a web site for downloading them.

## Making a map for it

1. Copy `Harv_Desolate.cs` and `Harv_Desolate.mis`. The library's head advises using this map as the template.
2. Correct the three mistakes of that map: see "In `Harv_Desolate`, the template" under "Known problems".
3. Place your objects with the mission editor, from the table in the next part.
4. Fill in `setHarvestVariables()` in the `.cs`.
5. Set `$missionName`, and put your own functions **below** the line `exec("Harvest_StdLib.cs");`.

### What the `.mis` must hold

| Object | Class or name | Notes |
|---|---|---|
| A nav marker at the centre of each base | any name | given to the library as `$BlueMarker[n]`, `$RedMarker[n]` |
| Ore patch triggers | script class `OrePatch` | the script moves them, so any place will do |
| Supply dump triggers | script class `supplyDump` | the name says whose it is (next part) |
| The pylons of the table under "Building" | the script class given there | each with its team set |
| Display vehicles | script class `AiBuilder` | the name says which vehicle (next part) |
| Target buildings | script class `target` | team Red or Blue, as many as `$Targets[...]` says |
| The nuke pylon, one a team | script class `nukeBuilder` | shown when the silo is built, hidden when it is lost; nothing hides it at the start |
| Bomb, explosion and shock wave shapes, one each a team | any name | the bomb must have its team set |
| A group of two waypoints for each team | `Waypoint1`, `Waypoint2` | the first is moved to the target; at the second the Draco is removed |

### Names of dumps and display vehicles

**Supply dumps.** The first five letters count: `RDump` is Red's, `BDump` is Blue's, and anything else is for
both teams.

**Display vehicles.** The first six letters are the type, such as `C-Exec`: a letter, a hyphen and four
letters. A type that is not in the library's list has no price and no vehicle id. All 30 types are in
`setHarvAiVar()`, near the end of the library.

| Letter | Group |
|---|---|
| `C` | Cybrid |
| `P` | Platinum Guard |
| `T` | Terran |
| `K` | Knights |
| `R` | rebel |

**The base expansion pylon is `expansionBuilder`.** The library's head says `BaseExtender`, but no function handles
that name.

**With the mission editor on, no rocks appear** and the ore patches stay where you put them. That is on purpose: the
rocks would be saved into your `.mis`.

<details>
<summary>Evidence and details</summary>

- The script classes above are those the code handles. The head does not mention `SiloBuilder`, `nukeBuilder`,
  `Cancel`, `repair` or `target`.
- The scan of the nuke pylon does not ask whether a silo stands.
- The bomb needs its team because the code asks `getTeam(%bomb)`.
- `setHarvAiVar()` holds the vehicle ids and prices of the 30 types.
- With the mission editor on (`$me::enableMissionEditor`) the library does not move the patches or make the rocks, so
  that they are not saved into the `.mis` (the author's comment says so). It does not make its `remove` group either.

</details>

### What the map's `.cs` must do

The order in the file matters:

1. Exec any other script the map needs.
2. Define `setHarvestVariables()`. The library calls it when the mission starts, and it has no copy of its own.
3. Exec the library.
4. Set `$missionName` and define your hooks.

From `Harv_Desolate.cs` (`][)ull`), shortened where marked:

```
function setHarvestVariables()
{

$Planet = "Mars"; 
// ...
$orePatches = 2;  //Number of ore patches (triggers with the script class 'OrePatch')

$OreZones = 1; //Number of rectangles in which ore can be spawned (x/y min/max)
$Xlow[1] = -690; //Range in which the ore patch can be spawned (randomly moved to) -- Start with one, go up to $OreZones
$Xhigh[1] = 1000; 
$Ylow[1] = -255;
$Yhigh[1] = 770;
// ...
$orePatch[1] = getObjectId("MissionGroup\\oreTriggers\\OreTrigger1");     // The trigger
$orePatch[1].size = 100;                    // Should correspond to the size of the trigger ...
$orePatch[1].maxOre = 700;                 // Value of ore that can be extracted from it
$orePatch[1].maxRocks = 7;                 // Number of rocks to put in it
// ...
}
// ...
exec("Harvest_StdLib.cs");

$missionName = "Desolate-" @ $HarvStdLibVer; // Only thing you put after executing the StdLib ...
```

**`$Planet` must match the planet of your map.** The author warns that the game will crash if it does not. If you are
not sure, the author says to leave it undefined: you get trees in place of rocks. After another Harvester map
`$Planet` still holds that map's value; an empty string, `$Planet = "";`, gives the trees then too.

<details>
<summary>Evidence and details</summary>

- The library calls `setHarvestVariables()` in `onMissionStart()`. No default exists.
- Other scripts come first (the template's comment: "Execute any other scripts first") so that the library's callbacks
  replace that script's.

</details>

### Hooks go after the `exec`

A hook is a function such as `HarvOnMissionStart()`, for your own additions. **Write it below the line that loads the
library.** A hook above that line is lost. The template's comment says the opposite, and its own empty hooks stand
above the line: move the ones you fill in.

`Harv_Desert_of_Ice.cs` (`][)ull`) does it right here:

```
exec("Harvest_StdLib.cs");
$missionName = "Desert_of_Ice -" @ $HarvStdLibVer;

function HarvVehicleOnAdd(%vehicle)
{%vehicle.egg = -1;}

function HarvOnMissionStart()
{ burn(false); }
```

<details>
<summary>Evidence and details</summary>

- The template's comment has the hooks "defined *before* calling the library". But the library ends with an empty
  definition of every hook. The definition loaded last is the one in effect, so a hook written above the `exec` is
  replaced by the empty one.
- `Harv_Desert_of_Ice.cs` shows both. Its `HarvVehicleOnDestroyed()` and `HarvTurretOnDestroyed()` stand above the
  `exec` and are lost. The two quoted here stand below it and are in effect.

</details>

## Settings

### In the server file

These go into `Server_Harvester.cs`:

| Global | When you do not set it | Meaning |
|---|---|---|
| `$HarvLog` | `true` | write the join log |
| `$BootTKers` | off | kick a player at `$Warnings` team kills |
| `$Warnings` | 3, when `$BootTKers` is true | the team kill at which the player is kicked |
| `$echoGuard` | off | print every AI guard update in the console |

**Team damage is always on.** The library sets `$server::TeamDamage = true` each time it is loaded, whatever the
server file says.

<details>
<summary>Evidence and details</summary>

- An unset `$HarvLog` is set to `true` at the first mission start.
- `$BootTKers` is `true` in `Server_Harvester.cs`.
- `$Warnings` is emptied when `$BootTKers` is not true.
- `$echoGuard` is `true` in the copies of `Server_Harvester.cs` for 1.000.

</details>

### In a map

These go inside `setHarvestVariables()`. `[n]` is a number that counts from 1. `[team]` is `*IDSTR_TEAM_RED` or
`*IDSTR_TEAM_BLUE`. "None" means that the library has no value to fall back on, so set it in your map.

**Set every global that your map depends on.** Globals keep their values when the map changes, and a fallback applies
only while the global is empty. A map can therefore inherit the numbers of the map before.

#### Ore settings

| Global | Default | Meaning |
|---|---|---|
| `$Planet` | trees (`xTree2`) for an unknown name | rock shape (names below) |
| `$Frosty` | off | `true` makes snowmen, whatever `$Planet` says |
| `$orePatches` | none | number of patches |
| `$orePatch[n]` | none | the trigger's object ID |
| `$orePatch[n].size` | none | side of the square the rocks are spread over |
| `$orePatch[n].maxOre` | none | units of ore |
| `$orePatch[n].maxRocks` | none | number of rocks |
| `$OreZones` | none | number of rectangles in which patches may appear |
| `$Xlow[n]`, `$Xhigh[n]`, `$Ylow[n]`, `$Yhigh[n]` | none | the edges of a rectangle; a larger one is chosen more often |

Names for `$Planet`: Mars, Europa, Snow, Moon, Mercury, Titan, Venus, Pluto, and Frosty (snowmen). It must match
the map's planet: see "What the map's `.cs` must do".

#### Bases and targets

| Global | Default | Meaning |
|---|---|---|
| `$BlueMarkers`, `$RedMarkers` | none | number of bases |
| `$BlueMarker[n]`, `$RedMarker[n]` | none | the nav marker's object ID |
| `$BlueRadius[n]`, `$RedRadius[n]` | 700 | how far from that marker building is allowed |
| `$NewBaseRadius` | 300 | the same, around a base expansion |
| `$Targets[team]` | none | number of target buildings of that team |

#### Nuke settings

| Global | Default | Meaning |
|---|---|---|
| `$SiloDTS[team]` | none | shape of the silo |
| `$SiloX[team]`, `$SiloY[team]`, `$SiloZ[team]` | none | place of the silo |
| `$SiloZRot[team]`, `$SiloXRot[team]` | 0 | its rotation |
| `$Silo[team]` | none | object ID of the team's `nukeBuilder` pylon |
| `$Bomb[team]`, `$Explosion[team]`, `$Shockwave[team]` | none | object IDs of the three shapes |
| `$Waypoints[team]` | none | object ID of the group of waypoints |
| `$Waypoint[team]`, `$Waypoint2[team]` | none | object IDs of its two markers |
| `$DracoX[team]`, `$DracoY[team]`, `$DracoZ[team]` | none | where the Draco starts |

#### Shown in the rules

`$MapVersion` and `$MapBy` are text for the rules screen. Set them at the top level of the map's script, outside any
function.

### Prices of AI vehicles

Change a price in the hook `HarvOnMissionStart()`, below the `exec`. This example is made for this page and was not
run:

```
exec("Harvest_StdLib.cs");

function HarvOnMissionStart()
{
   $HarvAiCost["C-Seek"] = 100;
}
```

The other prices are numbers inside the library's functions.

<details>
<summary>Evidence and details</summary>

- `setHarvAiVar()` fills `$HarvAiCost[type]`, `$HarvAiId[type]` and `$HarvAiType[type]` at every mission start, before
  the library calls `HarvOnMissionStart()`. A price set earlier is therefore overwritten.
- The template's comment on that hook names it as the place to change a price.

</details>

## How it hooks into the game

The library defines the game's callbacks itself. **If your map defines the same callback again below the `exec`, yours
replaces the library's whole function**, and what the library did there is lost. Use a hook instead:

| Hook | Called at the end of |
|---|---|
| `HarvOnMissionLoad()` | `onMissionLoad()` |
| `HarvOnMissionStart()` | `onMissionStart()` |
| `HarvPlayerOnAdd(%player)` | `player::onAdd()` |
| `HarvPlayerOnRemove(%player)` | `player::onRemove()` |
| `HarvVehicleOnAdd(%vehicle)` | `vehicle::onAdd()` |
| `HarvVehicleOnDestroyed(%destroyed, %destroyer)` | `vehicle::onDestroyed()` |
| `HarvVehicleOnMessage(%a, %b, %c, %d, %e, %f, %g, %h)` | `vehicle::onMessage()` |
| `HarvTurretOnDestroyed(%turret, %veh)` | never called: see "Known problems" |

There is no hook for a scan, a spot, a destroyed structure or the mission's end. For a structure of your own, give it
a script class and handle that. `Harv_Desert_of_Ice.cs` does so with `RedGen::structure::onScan()`. Such a function
does not touch the library's.

**The stock pads, such as the healing one, are not there.** The library execs no other file, so it does not load
`multiplayerStdLib.cs`, which holds them.

<details>
<summary>Evidence and details</summary>

The callbacks that the library defines:

- `setDefaultMissionOptions()`, `initScoreBoard()`, `onMissionLoad()`, `onMissionStart()`, `onMissionEnd()`
- `player::onAdd()`, `player::onRemove()`
- `vehicle::onAdd()`, `vehicle::onDestroyed()`, `vehicle::onMessage()`, `vehicle::onScan()`, `vehicle::onSpot()`
- `structure::onAttacked()`, `structure::onDestroyed()`, `structure::onScan()`, `turret::onDestroyed()`
- by name or script class: `orePatch::`, `supplyDump::`, `target::`, `Draco::`, and the pylons' classes

The stock pads are `Zen::work()` and the others. `Harv_Desert_of_Ice.cs` carries its own copy of the ones it uses.

</details>

### Functions and variables a map can use

| Function | What it does |
|---|---|
| `teamTransmissions(%text, %team, %wav, %plays)` | writes to one team |
| `teamHUDTimer(%time, %dir, %head, %which, %team)` | sets a team's timer |
| `cancelTeamHUDTimer(%which, %team)` | clears a team's timer |

On a vehicle ID the library keeps the dot-operator variables `.oreCarried`, `.oreCapacity`, `.harvestRate`,
`.dumpRate`, `.guards` and `.Guard[n]` (its AI guards). `$Unallocated[team]` is the ore a team can spend.

### In the server console

| Command | What it does |
|---|---|
| `FindPlayers();` | lists players, their guards and positions |
| `showOre();` | prints both teams' ore |
| `InstantMoney(%value);` | gives both teams ore |

The author's comment on `InstantMoney()` is "Debugging, to be removed before finalization".

## Techniques worth knowing

Useful in any script, not only here. All pieces are from `Harvest_StdLib.cs` 1.000 (`][)ull`).

### One group for everything a script makes

`onMissionStart()` creates a group, and `onMissionEnd()` deletes it with all it holds. So rocks, turrets and AI do not
pile up over many missions.

```
 %remove = newObject("remove", SimGroup);
 ...
 addToSet("MissionGroup", %remove);
```
```
deleteObject("MissionGroup\\remove");
flushConsoleScheduler();
```

### A time stamp that ends an old loop

`guardUpdater()` schedules itself again every 10 seconds. Each new guard order writes a new `%vehicle.time`. A call
that was scheduled for an earlier order carries the old stamp and returns:

```
if(%vehicle.time != %time) 
 { return; }
```

### Two counters for one stock

`$Unallocated[%team]` falls when an order is given. `$Ore[%team]` falls when it is carried out. Ten orders in the same
second cannot spend the same ore twice, and a failed order adds its cost back to `$Unallocated`.

### Random places weighted by area

`setUpOreArea()` gives each rectangle a share of 100 slots, `$Position[1]` to `$Position[100]`, by its area. Choosing
a slot then chooses a rectangle fairly:

```
 %rand = randomInt(1, 100);    // Choose one of the available zones (% by area)
 %which = $Position[%rand];
```

**The shares are rounded.** If they add up to less than 100, the last slots are empty. Check the sums with your own
rectangles: the library prints them in the console.

### A table in place of an `if` chain

Version 26 finds a vehicle's ore capacity in three chained functions full of `else if`. Version 1.000 does it with one
global per name, and one line that looks it up:

```
$Capacity["Basilisk"] = 35;
```
```
%vehCapacity = $Capacity[%vehicleName];
```

## Known problems

All were read in the code or the `.mis` files. None is stated by the author.

### In the library, 1.000

**What a player or a server owner meets:**

- The first mission after a server start ends at the first target destroyed.
- A cancelled order is not paid back. A base expansion or an AI cannot be cancelled at all.
- A base expansion ordered with no nav marker set loses its 80 ore.
- The plain Apocalypse carries only 10 units; the Knights' one carries 50.
- Destroying your own team's target is not punished. The target still counts as lost.
- The Draco does not follow its target. The damage is around the place where the target was at launch.
- An attack order to the guards ends within 10 seconds. Scanning an enemy structure sends no guards at all.
- A player who drops in while a nuke is being built sees the wrong time.
- The warning before a kick is not shown. The kick itself works.

**What a map maker meets:**

- Hooks above the `exec` are lost: see "Making a map for it".
- `HarvTurretOnDestroyed()` is never called.
- `$AdditionalRules` is never shown. Text can go into `$MapBy` instead.
- A repair pylon of no team refuses everyone.
- The silo is not deleted with the other things that were built when the mission ends.

**Two repairs a map can make.** This is a suggestion, made for this page and not run; neither map does the first. Set
the targets at the top level of the map's script as well, and give the Apocalypse its number after the `exec`:

```
$Targets[*IDSTR_TEAM_RED] = 5;
$Targets[*IDSTR_TEAM_BLUE] = 5;

exec("Harvest_StdLib.cs");
$Capacity["Apocalypse"] = 50;
```

Write the number of target buildings that your own map has.

<details>
<summary>Evidence and details: the cause of each, and the smaller ones</summary>

Line numbers are those of `Harvest_StdLib.cs` 1.000.

- **The first mission after a server start ends at the first target.** `onMissionStart()` copies `$Targets` into
  `$TargetsLeft` (line 109) before it calls `setHarvestVariables()`, which sets `$Targets` (line 148). With `$Targets`
  still empty, the first target lost takes the count to -1, and the test is `<= 0`. Later missions use the numbers of
  the map before. The rules text has the same fault: `onMissionLoad()` builds it before any `onMissionStart()`.
  Setting `$Targets[...]` at the top level as well would avoid both.
- **A cancelled order is not paid back.** `StuffBuilder()` and `BuildSilo()` drop the order without returning the
  reserved ore to `$Unallocated`. `baseExpander()` and `AIbuilder()` never look at the cancel mark, although the
  message for a base expansion says that it can be cancelled.
- **A base expansion ordered with no nav marker set** loses its 80 reserved ore because the refund adds `%cost`, which
  that function does not have.
- **The plain Apocalypse is missing from `$Capacity`**, so it carries 10 units. In version 26 both carried 50.
- **`$AdditionalRules` is never shown**: the test in `onMissionLoad()` reads `$AditionalRules`.
- **Scanning an enemy structure does not send the guards.** `structure::onScan()` reads `%scanner`, but its parameter
  is called `%vehicle`.
- **Destroying your own team's target is not punished**: `target::structure::onDestroyed()` never sets `%player`.
- **`HarvTurretOnDestroyed()` is never called.** `vehicle::onMessage()` asks for `$isType[...] == "Turret"`. Turrets
  built in the game are marked `"turret"`, and a text comparison is case-sensitive; turrets of the `.mis` are not
  marked.
- **The Draco does not follow its target.** All three `schedule()` lines for `updatePosition()` paste the team's name
  in without quotes, so the scheduled text ends in `Blue Team);`, which is a syntax error: the function never runs.
  The waypoint stays where the target was when the Draco was launched, also after a new target is spotted. The bomb's
  damage is around that place; the explosion is shown at the target. The library's other scheduled calls put the
  quotes in, for example `schedule("buildNuke(\""@%team@"\");",3);`.
- **An attack order to the guards does not last.** `vehicle::onScan()` writes the new time stamp on the scanned enemy
  (`%scanned.time`), not on the guard, so the guard's own `guardUpdater()` loop goes on and orders it back to guarding
  within 10 seconds.
- **Guards take every dump for their own.** `guardUpdater()` reads the dump's name from `%trigger`, which it does not
  have. In the enemy's dump a guard with no ore is not shut down, so it steals nothing, and one that has filled up is
  not started again.
- **A wreck inside an ore patch adds only the ore it carried**, not its salvage value: `vehicle::onDestroyed()` reads
  `%vehicle.cost` where it means `%destroyed.cost`.
- **After a patch has moved, one rock is left behind.** `respawnOrePatch()` stores the rocks one place too high
  (`rock[%j+1]`), so the last one is never deleted when the patch runs out.
- **A guard at a nav marker drifts.** `guardUpdater()` adds up to 30 to `%y` and passes the changed value to its next
  call, so the shifts add up; `%x` is worked out from the original each time.
- **The silo is not in the `remove` group**, unlike everything else that is built, so `onMissionEnd()` does not delete
  it.
- **The timer of a player who drops while a nuke is being built is wrong**: `vehicle::onAdd()` sets it to 180 plus the
  time gone, not 180 minus it.
- **The warning before a kick is not shown**: the test in `Tker()` reads `$BookTKers`. The kick itself works from
  `$BootTKers`.
- **A repair pylon of no team refuses everyone**: the test names the tag `IDSTR_TEAM_NUTRAL`; the stock tag is
  `IDSTR_TEAM_NEUTRAL` [S].

</details>

### In `Harv_Desolate`, the template

Correct these in your copy:

1. **Blue cannot win.** The five buildings in `MissionGroup/RedTargets` have no script class; the Blue ones have
   `target`. Destroying them does not lower Red's count. Give each of the five the script class `target`.
2. **Red's second waypoint has the wrong name.** It is `Waypoin2` in the `.mis`, and the script asks for `Waypoint2`.
   So the script has no id for the place where Red's Draco is to be removed.
3. **Red's Draco starts in the wrong place.** `$DracoY[*IDSTR_TEAM_RED]` is -967.2, but Red's landing pad stands at Y
   +967.17: the sign is wrong.

The last two are in `Harv_Generic_18` too.

### In version 26

Repair trucks get no orders and repair nothing.

<details>
<summary>Evidence and details</summary>

The builder calls `trukUpdater()`, which does not exist (the function is `truckUpdater()`), and
`Truck::vehicle::onArrived()` heals `%target`, which it never sets.

</details>

## Credits and sources

| Who | What |
|---|---|
| `][)ull` | Harvester (the head of version 26 has `][)ull WR`) |
| Orogogus | large portions and the original idea |
| Sentinal [M.I.B.] | the nuke script, adapted from Sentinal's map `DM_Nuclear_Fallout`, and the suggested prices |
| Mike The Goad | the scoreboard, and the movable structures of `Harv_Desert_of_Ice.cs` |
| Johnrich, Dolf Kooz, the Editing & Scripting Forum | other major contributors, named in the library with Sentinal |

<details>
<summary>Evidence and details</summary>

- Version 26 credits its repair truck part to "Jonrich".
- The M.I.B. readme credits the maps and the script to "Dull" and the nuclear modification to Com. Sentinal [M.I.B.].

Read for this document:

- `Harvest_StdLib.cs` (both copies of 1.000), `Harvest_StdLib_26.cs`
- `Harv_Desolate`, `Harv_Desert_of_Ice`, `Harv_Generic_18` and `Harv_Desert_of_Ice-1.5` (`.cs` and `.mis`)
- `Server_Harvester.cs` (both copies), `ScanComponents.cs`, `Harvester.lnk`, `MIB_MapPackv6-1_Readme.rtf`
- stock `missionStdLib.cs`, `serverLocation.cs` and `Gui.Strings.cs`

</details>

## How we know

Everything here was read in the scripts and the `.mis` files. Nothing was checked in a running game.

| Tag | Known from |
|---|---|
| [C] | community scripts and documents: here the mod's own files, and the M.I.B. readme |
| [S] | a script shipped with the game |
| none | the mod's own files too |
