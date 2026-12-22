# Defend and Destroy

Defend and Destroy is a team game mode for Starsiege multiplayer. Each team has a set of targets: buildings, turrets,
or a dropship. The map ends when one team has lost all of its targets. `ACrisp [oAo]` wrote it and packed it with two
maps.

The pack also holds two libraries that other maps can use alone:

- one makes **bases that change hands** when a vehicle drives in;
- one gives **each team its own faction**, such as Knights against Cybrids.

With this page you can run the two maps, make your own map, or use one of the helper libraries. **The mod's files are
not included:** [The files](#the-files) says which download holds them.

The pack's files are dated February and March 2002. Everything here was read in them. **It was not checked in a
running game.**

## Before you start

- To run the two maps you copy files. No scripting is needed.
- To make a map you need the game's mission editor and a plain text editor such as Notepad.
- **Every player needs the maps too,** because each map has its own terrain.

### Words used on this page

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission editor | the game's own tool for placing objects on a map |
| library | a script that maps share |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| critical item, target | an object that counts for the end of the map |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| trigger | an area that tells the script when a vehicle enters it |
| path | where an object stands in the map's tree, such as `MissionGroup\baseOne\blueFlag` |
| callback | a function that the game calls when something happens, such as `onMissionStart()` |
| player ID, vehicle ID | the numbers of a player and of the vehicle they drive. They are two different numbers |
| dot-operator variable | a value kept on a player or an object, such as `%player.baseCaptures` |
| faction | the makers of a vehicle: Imperial, Knight, Rebel, Cybrid or Metagen |
| AI | a vehicle driven by the computer |
| stock | as it came with the game |

### On this page

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making a map for it](#making-a-map-for-it)
- [Bases that change hands](#bases-that-change-hands)
- [A faction for each team](#a-faction-for-each-team)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

### Targets and the end of the map

1. Each team has the same number of targets.
2. When a target is destroyed, the other teams read who did it. The team that lost it reads that too, without the
   name.
3. When one team has lost all its targets, the map ends 2 seconds later.

**No message names a winner.** The scoreboard shows how many targets each team has left.

It does not matter who destroys a target. If a player destroys a target of their own team, it still counts as lost,
and the other teams still get the points.

<details>
<summary>Evidence and details</summary>

- The library has two functions for each colour, such as `blueCritical::turret::onDestroyed()` and
  `blueCritical::structure::onDestroyed()` (`DDStdlib.cs`, lines 216-358) [C].
- Each adds 1 to that team's count, such as `$blueCriticalsLost`. When the count equals `$totalCriticals` it calls
  `winCondition()`.
- `winCondition()` (lines 361-366) cancels all scheduled calls and then calls `missionEndConditionMet()` after 2
  seconds. On a dedicated server that call moves to the next map of the cycle; a hosted game starts the map again [C].
- With three or four teams the map also ends when the first of them has lost everything.

</details>

### Capturing a base

Both maps have a base in the middle. A vehicle takes it by driving to the flag. **The base changes hands at once:**
the vehicle does not have to stop or wait.

The team keeps the base until a vehicle of another team drives in. The turrets change team with the base. In
`DD_Burning_Ice` its buildings and nav point do too.

[`CAPTURE_AND_HOLD.md`](CAPTURE_AND_HOLD.md) describes another library with a like purpose: there a vehicle must power down on a pad, and a
held base pays again and again.

### The score

| What happens | Team score | Player's score |
|---|---|---|
| a target is destroyed | `$criticalPoints` for every other team | nothing (see [Known problems](#in-every-map)) |
| a base is held | `$capturablePoints`, only while the team holds it | |
| a player takes a base | | +1 |
| a player destroys a vehicle | | +1 |
| a player is destroyed | | -1 |

| Table | Columns |
|---|---|
| Players | Team, Squad, Score, Kills, Deaths, Base Captures, Critical Items Destroyed |
| Teams | Score, Critical Items Remaining, Captured Bases, Players |

<details>
<summary>Evidence and details</summary>

- `getPlayerScore()` is at line 115, `getTeamScore()` at line 135, `initScoreBoard()` at line 71 of `DDStdlib.cs` [C].
- Kills and deaths come from the game's own `getKills()` and `getDeaths()`: no file of the pack defines them.
- A team's score adds up the lost targets of all other teams. It does not look at who destroyed them.

</details>

### The two maps

| | `DD_Burning_Ice` | `DD_Fort_Brid` |
|---|---|---|
| Teams | Blue: Knights. Purple: Cybrids | Yellow: Imperials. Red: Rebels |
| Targets for each team | 10 | 3 |
| What they are | headquarters or Nexus, tracking station, 2 power stations, 6 turrets | 1 dropship, 2 turrets |
| Points for a target | 5 | 2 |
| Base in the middle | "Supply Base": 2 turrets | "Fort Brid": 6 turrets |
| Points for holding it | 5 | 1 |
| Uses the base library | yes | no, it has its own code |

In Fort Brid the fusion reactor is dangerous. When it is destroyed, it damages everything near it and the fort's
turrets shut down.

<details>
<summary>Evidence and details</summary>

- The targets were counted in the `.mis` files. In `DD_Burning_Ice.mis` 10 objects have the script class
  `blueCritical` and 10 have `purpleCritical`. In `DD_Fort_Brid.mis` 2 turrets have `yellowCritical` and 2 have
  `redCritical`.
- The two dropships are not in the `.mis`. The script makes them in `createDropships()`.
- The reactor: `fortBrid::structure::onDestroyed()` calls `damageArea(..., 100, 5000)` and
  `order("MissionGroup/FortBrid/defenses", shutdown, true)`.
- `DD_Burning_Ice.cs` also makes two vehicles for show, near Blue's second base. They are not targets.

</details>

## The files

The mod's files are not included with this document. `StarsiegeDDMapPack.zip` holds all of them:

| File | What it is | Where it goes |
|---|---|---|
| `DDStdlib.cs` | the mode, version 1.02 | `multiplayer\` |
| `baseCaptureStdlib.cs` | bases that change hands, version 1.00 | `multiplayer\` |
| `teamSetupStdlib.cs` | a faction for each team, version 1.10 | `multiplayer\` |
| `DD_Burning_Ice`: `.cs`, `.mis`, `.ted.vol` | a map with its terrain | `multiplayer\` |
| `DD_Fort_Brid`: `.cs`, `.mis`, `.ted.vol` | a map with its terrain | `multiplayer\` |

There is no readme and no server file. No other version of the three libraries is known, and no other map that uses
them.

<details>
<summary>Evidence and details</summary>

- The dates in the zip run from 13 February to 3 March 2002. The scripts themselves carry no date.
- The version numbers are in the head of each library. What changed between versions is not known.

sha256 (a number that tells you whether you have the same file):

```
f720bac9ac5a95cab643a5b51f81137a9f8843d56c45c592524fa2fe10cec7f8  DDStdlib.cs           1.02
ae0270988d08b9aa0d1ed6f407e15b429914fec5bcb9cdcf961fa121af95b476  baseCaptureStdlib.cs  1.00
a564cd7bb2959588c5a363ea117fee9452bc36492350b601bbfadaee730573eb  teamSetupStdlib.cs    1.10
7a22d358a27ca4ae105c9aa7b52c43bb050877810a89a1899b296ce0889502b9  DD_Burning_Ice.cs
d3809eec738ca55713875b253ac3190fe1b50ee963d0ed1992c5362dd2abb4a2  DD_Fort_Brid.cs
45ab8300577b33ee65b9609825082ffd79e784b049018b840ce3f98e2a04b582  StarsiegeDDMapPack.zip
```

</details>

## Installing and running

1. Unpack all nine files of the zip into the game's `multiplayer` folder.
2. Give the zip to your players. They do the same.
3. In the game's menu, create a game, choose one of the two maps, and start it.

**A player whose `.ted.vol` file differs from the server's cannot join.** So send the zip as it is.

The pack writes no log, so it stores no names or addresses.

<details>
<summary>Evidence and details</summary>

- There is no readme. The steps follow from the way the maps load their files, and from where stock maps stand.
- `DD_Burning_Ice.mis` names `DD_Burning_Ice.ted.vol`, and `DD_Fort_Brid.mis` names `DD_Fort_Brid.ted.vol`. Neither is
  a terrain of the game.
- What a player sees with a wrong terrain file: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join" [R, retail
  1.000 server].

</details>

### On a dedicated server

You must write the team switches into your server file yourself. The server reads them once, when it starts. For
`DD_Burning_Ice` they are:

```
$server::TeamPlay = TRUE;
$server::AllowTeamBlue = TRUE;
$server::AllowTeamPurple = TRUE;
$server::AllowTeamRed = FALSE;
$server::AllowTeamYellow = FALSE;
```

For `DD_Fort_Brid` allow Yellow and Red instead.

**Do not put both maps into one cycle.** They are for different teams. The second map would also start with points and
rules left over from the first: see [Known problems](#when-two-maps-run-after-each-other).

How to write a server file is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

<details>
<summary>Evidence and details</summary>

- These five lines are not from the pack. They repeat the teams of the map's own `setDefaultMissionOptions()`, which
  only the Create Game screen calls [E, retail 1.000 and 1.004].
- That a dedicated server reads the team switches once [E, retail 1.000 and 1.004].

</details>

## Making a map for it

Copying a map is the shortest way. `DD_Burning_Ice` is the better one to copy, because it uses all three libraries.

1. Copy `DD_Burning_Ice.cs` and `DD_Burning_Ice.mis`. Give both copies the same new name, such as `DD_My_Map`.
2. Leave `DD_Burning_Ice.ted.vol` alone. Your copy of the `.mis` still uses it, so your players still need it.
3. In the mission editor, place each team's targets. Give each one its team and its script class: see the next section.
4. Count the targets. Each team must have the same number.
5. In the `.cs`, change the block at the top: see [The top of the script](#the-top-of-the-script).
6. Set the teams of your map in `setDefaultMissionOptions()`.
7. Change `createActors()`, or remove it together with its call in `onMissionStart()`.
8. Set up the base in the middle: see [Bases that change hands](#bases-that-change-hands). To leave it out, remove
   `$capturable1`, `giveBase1ToThisTeam()` and the `exec` of `baseCaptureStdlib.cs`.

### What the .mis must hold

| Object | What to set |
|---|---|
| a target of Yellow | team Yellow, script class `yellowCritical` |
| a target of Blue | team Blue, script class `blueCritical` |
| a target of Red | team Red, script class `redCritical` |
| a target of Purple | team Purple, script class `purpleCritical` |
| drop points | `DropPointGroup1` Yellow, `DropPointGroup2` Blue, `DropPointGroup3` Red, `DropPointGroup4` Purple |

**Set both on every target.** The script class makes it count. The team is not set by any script.

**A target can be a turret or a building.** Vehicles need a few lines of their own: see
[A vehicle as a target](#a-vehicle-as-a-target).

**The number of targets must equal `$totalCriticals` for every team.** With fewer targets a team can never lose. With
more, the map ends while some are still standing.

<details>
<summary>Evidence and details</summary>

- In both `.mis` files every object with a `...Critical` script class also has the team of that colour.
- The healing pads work through triggers with stock script classes such as `blueHeal`, `blueAmmo`, `blueZen` and
  `zenAll`. `multiplayerStdLib.cs` answers for them [S].

</details>

### The top of the script

This is from `DD_Burning_Ice.cs` (ACrisp [oAo]). The story and two of the objectives are cut here:

```
$missionName = "DD_Burning_Ice";

$criticalPoints = 5;
$capturablePoints = 5;
$killPoints     = 1;
$deathPoints    = 1;
$totalCriticals = 10;

$blueCriticalsLost = 0;
$purpleCriticalsLost = 0;

$noFactions = FALSE;

$objective1 = "Headquarters.";
$objective2 = "Tracking Station.";
...
$capturable1 = "Supply Base";

$briefingTxt = "In the Ural Mountains Knights and Cybrids battle for survival. ...";

$yellowtech = "none";
$redtech = "none";
$bluetech = "Knight";
$purpletech = "Cybrid";

$base1Owner = "";

exec("multiplayerStdLib.cs");
exec("teamSetupStdlib.cs");
exec("DDStdlib.cs");
exec("baseCaptureStdlib.cs");
```

`multiplayerStdLib.cs` is a stock library. It runs the repair and ammunition pads.

**Your map must also show the rules.** The library does not do it by itself. Both maps do it like this
(`DD_Burning_Ice.cs`):

```
function onMissionLoad()
{
   cdAudioCycle("SS3", "Gnash", "Cloudburst"); 
   setRules();
}
```

### Clear what another map left behind

Globals stay when the next map loads. So a map should set every global that the library reads, also those of teams it
does not have. The two maps do not do this.

Put these lines at the very top of your script, above your own values. This is a suggestion, in neither map:

```
$yellowCriticalsLost = 0;
$blueCriticalsLost = 0;
$redCriticalsLost = 0;
$purpleCriticalsLost = 0;
$base1Owner = "";
$base2Owner = "";
$base3Owner = "";
$objective1 = "";
$objective2 = "";
$objective3 = "";
$objective4 = "";
$objective5 = "";
$objective6 = "";
$capturable1 = "";
$capturable2 = "";
$capturable3 = "";
```

### A vehicle as a target

The library hears only turrets and buildings. In `DD_Fort_Brid.cs` each team's dropship is a vehicle, so the map
counts it itself. It keeps the vehicle ID when it makes the dropship:

```
   $yellowDrop = %herc;
```

Then its own `vehicle::onDestroyed()` compares and counts:

```
   if (%this == $yellowDrop)
    {
        ...
         $yellowCriticalsLost++;
         if ($yellowCriticalsLost == $totalCriticals)
          {
            winCondition();
          }
    }
```

A dropship counts in `$totalCriticals` like any other target. **If you copy this function, players are no longer
punished for destroying a teammate:** see [How it hooks into the game](#how-it-hooks-into-the-game).

## Bases that change hands

`baseCaptureStdlib.cs` needs nothing from the rest of the pack, so any team map can load it. No known map does that
yet. Its head calls it "ideal for Defend and Destroy, Capture and Hold, and Capture the Flag missions". Up to five
bases are possible.

**What it does for you:** a vehicle drives into the trigger, and the library notes which team holds the base, tells all
teams and shows the right flag. **What you write:** one function for each base that gives its objects to the new team.

### What the base needs in the .mis

Make a group in `MissionGroup` for each base. The library uses these names, so you cannot choose others:

| Base | Group | Script class of the trigger |
|---|---|---|
| 1 | `baseOne` | `baseOneTrigger` |
| 2 | `baseTwo` | `baseTwoTrigger` |
| 3 | `baseThree` | `baseThreeTrigger` |
| 4 | `baseFour` | `baseFourTrigger` |
| 5 | `baseFive` | `baseFiveTrigger` |

In the group, put the flags at one place, on top of each other:

- `neutralFlag`
- `yellowFlag`, `blueFlag`, `redFlag`, `purpleFlag`: at least those of your teams

**Only the neutral flag may be visible at the start.** The library hides and shows flags only when a base is taken. In
both maps the coloured flags are already saved as hidden in the `.mis`. If you copy a base from there, you need do
nothing.

If your coloured flags show from the start, hide them in the script. Add a line for each flag to your
`onMissionLoad()`. This is a suggestion, in neither map:

```
   setShapeVisibility(getObjectId("MissionGroup\\baseOne\\blueFlag"), false);
   setShapeVisibility(getObjectId("MissionGroup\\baseOne\\purpleFlag"), false);
```

Give the base's turrets and buildings no team in the editor. Then nobody holds the base at the start.

Place the trigger around the flags. A small one is enough: in `DD_Burning_Ice` it is 5 m wide.

<details>
<summary>Evidence and details</summary>

- The trigger of `DD_Burning_Ice` is `MissionGroup\baseOne\baseOneTrigger`, a box of 5 by 5 by 10. The trigger's
  script class decides; the script does not look at its path.
- That base has only `neutralFlag`, `blueFlag` and `purpleFlag`. The library still asks for all five.
- Its flags are the shapes `team1.dts` (neutral), `team2.dts` (Blue) and `team4.dts` (Purple).
- **How the flags are hidden:** each shape in a `.mis` has an on/off value that is off for the coloured flags and for
  the water splash of `DD_Fort_Brid`, and on for every other shape of the two maps. The splashes of the stock
  `CTF_City_on_the_Edge.mis` have it off too, and its script shows them later [S]. So it is read here as "visible".
  What the mission editor calls it is not known.
- Stock `CTFstdLib.cs` hides its flags with `setShapeVisibility(..., false)` [S].
- The turrets of the middle base have no team in either `.mis`.

</details>

### What the script needs

1. Give the base a name: `$capturable1 = "Supply Base";`
2. Say that nobody holds it yet: `$base1Owner = "";`
3. Load the library: `exec("baseCaptureStdlib.cs");`
4. Write `giveBase1ToThisTeam()`. This is the one of `DD_Burning_Ice.cs`:

```
function giveBase1ToThisTeam(%team)
{
   setTeam(getObjectId("MissionGroup\\baseOne\\navBase1"), %team);
   setTeam(getObjectId("MissionGroup\\baseOne\\tracking1"), %team);
   ...
   setTeam(getObjectId("MissionGroup\\baseOne\\defenses\\turret1"), %team);
   setTeam(getObjectId("MissionGroup\\baseOne\\defenses\\turret2"), %team);
}
```

In quotes, each `\` of a path is written twice. For base 2 use `$capturable2`, `$base2Owner` and
`giveBase2ToThisTeam()`, and so on.

**What you can read in your own script**

| Value | Meaning |
|---|---|
| `$base1Owner` to `$base5Owner` | the team that holds the base, such as `*IDSTR_TEAM_BLUE`; empty: nobody |
| `%player.baseCaptures` | how many bases this player has taken |

The library gives no points. `DDStdlib.cs` does that, for the first three bases only.

<details>
<summary>Evidence and details</summary>

- The library defines five functions and nothing else: `baseOneTrigger::Trigger::onEnter()` to
  `baseFiveTrigger::Trigger::onEnter()` [C].
- `giveBase1ToThisTeam()` is called after the messages and the flags. Without it the game would print `Unknown
  command` and the objects would keep their team.
- An AI vehicle that drives in takes the base too: the script checks its team, not whether a player drives it.
- `%player.baseCaptures` is set to 0 by `DDStdlib.cs` when a player joins, not when a map starts. So it goes on
  through the next maps.

</details>

## A faction for each team

`teamSetupStdlib.cs` needs nothing from the rest of the pack either. It is for team games. It looks at each player's
vehicle as it drops in:

- the vehicle's faction belongs to **another team**: the player is moved to that team and dropped again at its drop
  points;
- the faction belongs to **no team**: the vehicle is destroyed, and the player reads that it "does not conform to the
  tech parameters of this mission".

AI vehicles are not checked. The library needs nothing in the `.mis` except drop points for each team.

### What the script needs

Set all four teams **and** `$noFactions`, then load the library. From `DD_Fort_Brid.cs` (ACrisp [oAo]):

```
$noFactions = FALSE;
...
$yellowtech = "Imperial";
$redtech = "Rebel";
$bluetech = "none";
$purpletech = "none";
```

| Value | Vehicles |
|---|---|
| `"Imperial"` | the eight plain human ones: Talon, Minotaur, Basilisk, Apocalypse, Gorgon, Paladin, Myrmidon, Disrupter |
| `"Knight"` | the same with `Knight's` in front; the Knight's Disruptor is missing |
| `"Rebel"` | Emancipator, Outrider Emancipator, Avenger, Dreadlock, Olympian, Harabec's Predator |
| `"Cybrid"` | Seeker, Goad, Shepherd, Adjudicator, Executioner, Bolo, Recluse, both Platinum Guard Hercs |
| `"Metagen"` | the five Metagen Hercs |
| `"Human"` | Imperial, Knight and Rebel together; read the warning below |
| `"none"` | the team is not in the game |

**Four rules**

- Write the words exactly like this, with the same capitals.
- **Give each faction to one team only.** If two teams have the same one, each drop moves the player to the other
  of the two.
- With `$noFactions = TRUE;` nothing is checked.
- **Avoid `"Human"`.** With it, only human vehicles are sorted. A player in a Cybrid stays on whatever team they
  chose, and no vehicle is refused.

<details>
<summary>Evidence and details</summary>

- All of it is in `grabVehicleTech()` (lines 38-81) and `vehicle::onAdd()` (lines 83-161) of `teamSetupStdlib.cs` [C].
- `vehicle::onAdd()` moves with `setTeam()` and `reDrop()`, and destroys with `damageObject(%this, 50000)`.
- **`"Human"`.** The function asks for `"Human"` in the order Yellow, Blue, Red, Purple. The first team that has it
  takes all human vehicles, and the part for the other factions is skipped. Neither map uses it.
- **One faction, two teams.** The function takes the first team that has the vehicle's faction and is not the player's
  own team. With Knights on Yellow and Blue, a Yellow player goes to Blue and a Blue player to Yellow.
- A vehicle that is not in the list has no faction, so it is destroyed. Of the vehicles that the stock
  `defaultVehicles.cs` allows, that is only the Knight's Disruptor. Others, such as the Outrider Apocalypse, matter
  only if your server allows them.

</details>

### What its head promises but the file does not have

The head describes more than the file holds. **These do not exist in version 1.10:**

- `setFactions()`: set the four globals instead;
- limits for Tharsis Cache weapons, for Predators and for Platinum Guard Hercs;
- the "mixed tech" option.

<details>
<summary>Evidence and details</summary>

The head lists `setFactions()`, `inventoryTharsisTech()`, `restoreTharsisTech()`, `inventorySpecialVehicles()` and
`restoreSpecialVehicles()`. The file defines only `grabVehicleTech()` and `vehicle::onAdd()`. No other file of the
pack has them.

</details>

## Settings

All settings are in the map's `.cs`, above the `exec` lines. The libraries have no defaults: **what you do not set is
empty, or left over from the last map.**

### For the mode

| Global | Burning Ice / Fort Brid | Meaning |
|---|---|---|
| `$totalCriticals` | `10` / `3` | targets of each team |
| `$criticalPoints` | `5` / `2` | team points for a destroyed target |
| `$capturablePoints` | `5` / `1` | team points for a base, while it is held |
| `$yellowCriticalsLost`, and the same with `blue`, `red`, `purple` | `0` for the map's teams | the library's counts |
| `$killPoints`, `$deathPoints` | `1` / `1` | only shown in the rules text; the score always uses 1 |

### For the rules text

| Global | Meaning |
|---|---|
| `$missionName` | the map's name |
| `$briefingTxt` | the story |
| `$objective1` to `$objective6` | names of the targets, one line each |
| `$capturable1` to `$capturable3` | names of the bases; the text shows no more than three |

### For the helper libraries

| Global | Library | Meaning |
|---|---|---|
| `$capturable1` to `$capturable5` | `baseCaptureStdlib.cs` | the base's name in the messages |
| `$base1Owner` to `$base5Owner` | `baseCaptureStdlib.cs` | set to `""` at the start |
| `$noFactions` | `teamSetupStdlib.cs` | `FALSE`: check the vehicles. `TRUE`: do not |
| `$yellowtech`, `$bluetech`, `$redtech`, `$purpletech` | `teamSetupStdlib.cs` | the team's faction, or `"none"` |

If you use the mode without `teamSetupStdlib.cs`, set `$noFactions = TRUE;`. Then the rules text leaves the factions
out.

`DD_Fort_Brid.cs` also sets `$buildingLostPoints` and `$fortBridBuildings`. They have no effect on the game.

## How it hooks into the game

The game keeps only one function of each name: the one loaded last. **If your map defines one of these again, the
library's stops working.**

| Function | Library | What it does |
|---|---|---|
| `player::onAdd()` | `DDStdlib.cs` | welcome line; sets the player's two counts to 0 |
| `setRules()` | `DDStdlib.cs` | the rules text |
| `initScoreBoard()`, `getPlayerScore()`, `getTeamScore()` | `DDStdlib.cs` | the scoreboard |
| `yellowCritical::turret::onDestroyed()` and seven more | `DDStdlib.cs` | the targets |
| `vehicle::onAdd()` | `teamSetupStdlib.cs` | the factions |
| `baseOneTrigger::Trigger::onEnter()` and four more | `baseCaptureStdlib.cs` | the bases |

The three libraries do not replace each other's functions, so their order does not matter.

**`teamSetupStdlib.cs` does not go together with every other library.** The stock `CTFstdLib.cs` for Capture the Flag
has a `vehicle::onAdd()` of its own, which looks after the flags. `CnHStdLib.cs` of Capture and Hold has one too. Only
the one loaded last works, so your map would need one function that does both jobs.

### Death messages and team kills

The two maps differ here, because only one has its own `vehicle::onDestroyed()`:

| | `DD_Burning_Ice` | `DD_Fort_Brid` |
|---|---|---|
| message when a vehicle is destroyed | no | yes |
| a player who destroys a teammate is punished | yes | no |

The punishment is the game's own: the first time the player's vehicle is destroyed, the second time they are kicked.

To have both, write your own `vehicle::onDestroyed()`: take the one of `DD_Fort_Brid.cs` and add the stock check from
`multiplayerStdLib.cs` to it.

<details>
<summary>Evidence and details</summary>

- Burning Ice uses the stock `vehicle::onDestroyed()` of `multiplayerStdLib.cs`. It only calls `antiTeamKill()` when
  both vehicles are of one team [S]. The player who hosts the game is never kicked.
- That check is about vehicles. A player who destroys a target of their own team is not punished on either map.

</details>

### Functions a map can use

| Function | What it does |
|---|---|
| `setRules()` | shows the rules text; the map must call it |
| `winCondition()` | ends the map after 2 seconds |
| `placeObject(%object, %x, %y, %rot)` | puts an object 2 m above the ground at that place |
| `grabVehicleTech(%vehicle)` | returns the faction of a vehicle, such as `"Knight"` |

The pack has no commands for players and no script for their side.

## Techniques worth knowing

This section is for people who write scripts.

### One script class for many objects

All ten targets of a team share one script class. So two functions hear them all: one for the turrets, one for the
buildings. No list of objects is needed, only a count (`DDStdlib.cs`, `blueCritical::turret::onDestroyed()`):

```
   $blueCriticalsLost++;
   if ($blueCriticalsLost == $totalCriticals)
    {
      winCondition();
    }
```

The mapmaker adds a target in the mission editor and raises one number.

### A library that calls the map

`baseCaptureStdlib.cs` cannot know what stands in a base. So it calls a function that the map must write:

```
      giveBase1ToThisTeam(*IDSTR_TEAM_BLUE);
```

The library holds what is the same on every map; the map holds what is its own.

### Five flags in one place

A flag's shape is not changed when a base is taken. All flags already stand at the same place, and the script shows
one and hides the others (`baseCaptureStdlib.cs`):

```
      setShapeVisibility(getObjectId("MissionGroup\\baseOne\\neutralFlag"), false);
      setShapeVisibility(getObjectId("MissionGroup\\baseOne\\blueFlag"), true);
```

`DD_Fort_Brid.cs` does the same with a splash of water that appears when the water tower is destroyed.

### Putting an object on the ground

`placeObject()` in `DDStdlib.cs` asks for the height of the ground first. Its comment says "function by the legendary
Dolf Kooz":

```
  %z = getTerrainHeight(%x, %y);
  setPosition (%object, %x, %y, %z + 2, %rot);
```

## Known problems

These were read in the code. The author names none.

### In every map

- **"Critical Items Destroyed" stays at 0.** No line raises a player's count, so destroying targets also gives a
  player no points.
- **A player in a Knight's Disruptor is destroyed on every map with factions.** This is a spelling slip. The library's
  list has it as `Knight's Disrupter`; the game writes `Knight's Disruptor`, so the tank fits no faction. The plain
  Disrupter is let in. To mend it, correct the name in `grabVehicleTech()`.
- **`$killPoints` and `$deathPoints` change only the text.** Leave both at 1, or the rules say something untrue.
- **Bases 4 and 5 give no team points** and are not in the rules text. The messages and flags work the same for all
  five.

<details>
<summary>Evidence and details</summary>

- `.criticalsOffed` is set to 0 in `player::onAdd()` (`DDStdlib.cs`, line 67) and read in
  `getPlayerCriticalsDestroyed()`. No line of the pack raises it.
- The names: `"Knight's Disrupter"` in `teamSetupStdlib.cs`, line 57; `"Knight's Disruptor"` in the game's
  `Sim.Strings.cs` of version 1.004 [S]. The plain `Disrupter` is spelled alike in both. The library has a line that sorts the
  Knights' one under `"Knight"`, which would have no use if the tank was to be kept out by its name.
- `getCapturedBases()` (`DDStdlib.cs`, lines 185-204) counts `$base1Owner` to `$base3Owner` only.

</details>

### When two maps run after each other

Each map sets only the counts of its own two teams, but the library adds up all four. After `DD_Burning_Ice`, on the
same server:

- both teams of `DD_Fort_Brid` start with points for the targets that Blue and Purple lost before;
- its rules text still lists "Power Stations." and "Turrets." of the other map.

The other way round, the points are left over in the same way. To mend it, add the lines from
[Clear what another map left behind](#clear-what-another-map-left-behind) to both maps.

### In `DD_Burning_Ice`

**Two vehicles stay behind each time the map is played.** The script makes them for show and never removes them. They
pile up on a server that runs for a long time. To mend it, add this line in `createActors()`, below the `setTeam()`
line:

```
     addToSet("MissionGroup", %herc);
```

The game deletes everything in `MissionGroup` when the next map loads.

<details>
<summary>Evidence and details</summary>

- That vehicles made by a script outlast the map [R, 1.004 and 1.003r].
- `DD_Fort_Brid.cs` puts its dropships into groups of `MissionGroup` with `addToSet()`, so they are removed.
- The line is a suggestion. It is not in the map.

</details>

## Credits and sources

| Who | What |
|---|---|
| `ACrisp [oAo]` | the three libraries and both maps |
| Dolf Kooz | `placeObject()`, named in `DDStdlib.cs` |

`setRules()` is "modified from the setRules() function found in CTFStdlib.cs", a library that came with the game.

<details>
<summary>Evidence and details</summary>

Read for this document:

- all nine files of `StarsiegeDDMapPack.zip`; of the two `.ted.vol` files only the names inside
- stock `stdlib.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs`, `Sim.Strings.cs` and
  `defaultVehicles.cs` of version 1.004

`DDStdlib.cs` writes the author as `ACrisp[oAo]`; the other files write `ACrisp [oAo]`.

</details>

## How we know

This page was read in the mod's scripts and `.mis` files. Nothing was checked in a running game. The tags in the
folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script; here the mod's own. No tag means the same |
| [S] | a script that came with the game |
| [R, 1.004] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md). 1.003r is the
community's 1.003 build of 2021.
