# SIEGE

SIEGE is a two-team game mode for Starsiege multiplayer, made by Temujin. The maps call it "a one-way WAR map". Red
defends a base with computer-driven vehicles, missile turrets and artillery. Blue has 30 minutes to destroy nine
structures of that base.

With this page you can run SIEGE on a server, change its settings and make your own map for it. **The mod's files are
not included:** "The files" says which downloads hold them.

Two versions are known, dated August 2001 and April 2005. Neither has a version number. All of it was read in the
mod's files. **It was not checked in a running game.**

## Before you start

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that maps share: here `siege.cs`, the whole game mode |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| callback | a function that the game calls when something happens, such as `onMissionStart()` |
| script class | a word set on an object in the `.mis`. It decides which function answers for it |
| trigger | an area that tells the script when a vehicle enters it |
| Herc | the walking war machine you drive |
| AI | a vehicle driven by the computer |
| pilot | the numbers that say how well an AI fights |
| Deus Irae | the structure with a beam in the middle of the Red base; the rules call it a beacon |
| pad | a place where a vehicle that is shut down is repaired or reloaded |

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

You can skip **Evidence and details** on a first read. New to the language? Start with [`BASICS.md`](../BASICS.md).

## What it does

1. Players join Red or Blue. There are no other teams.
2. The base wakes up when the first Blue vehicle drops in. **Until then the clock does not run.**
3. Five seconds later a message starts the 30 minutes.
4. Blue wins as soon as all nine structures are destroyed.
5. Red wins if one of them still stands when the time is up.
6. The winner is shown to everybody. Five seconds later the mission ends, and a dedicated server goes to its next map.

The time left is announced at 15, 5 and 1 minutes. No timer is shown on the screen.

<details>
<summary>Evidence and details</summary>

- All of "What it does" is [C], from `siege.cs`, unless a line says otherwise.
- `vehicle::onAdd()` does the waking: AI pilots and teams, turret teams, sensor animations, guard orders, then
  `beginTime()` 5 seconds later. `$start` makes it happen once a map.
- The clock is `beginTime()`, `Fifteen()`, `TwentyFive()`, `TwentyNine()`: 900 + 600 + 240 + 60 seconds. Then
  comes `RedWin()`.
- Blue's win is `checkForBlueWin()`, called by each structure's `onDestroyed()`. `$gamewon` lets only one side win.
- After a Blue win the screen fades and `endgame()` runs 5 seconds later. After a Red win there are 2 seconds more.
- `endgame()` calls `missionEndConditionMet()`. A dedicated server then loads the next map of its list
  [R, 1.004 and 1.000].

</details>

### The nine structures

| Structure | How many | What Red loses with it |
|---|---|---|
| power generator | 4 | each one shuts down the missile turret beside it |
| light Herc factory | 1 | the two light Hercs come back after 5 minutes, not 1 |
| tank factory | 1 | the same for the two tanks |
| heavy Herc factory | 1 | the same for the two heavy Hercs |
| Command Center | 1 | the artillery hits less exactly |
| Deus Irae | 1 | nothing more; its beam goes out |

**A structure counts whoever destroys it,** a Red player included. Nothing in the library restores one.

**The four shield generators are not among the nine.** They belong to the map's script. When the last one falls, the
map's four fields sink slowly, and a message says that the Deus Irae is unprotected.

<details>
<summary>Evidence and details</summary>

- Destroying a turret does not count: the turrets have no function of their own in the library.
- A destroyed generator gives its turret the order `shutdown, True`.
- The fields are four shapes, lowered by 0.25 every 0.1 seconds (`lowerfields()`). Whether they stop a shot or a
  vehicle is not in the scripts.

</details>

### Red's AI

Red has six AI vehicles: two heavy Hercs, two light Hercs and two tanks. Each patrols a path of its own.

- **A destroyed AI comes back** as a copy, 1 minute later. It is 5 minutes when its factory is gone.
- **The copies get better pilots** as Blue destroys more of the base.
- **When three, two or one structures are left,** the AI leave their paths to guard structures. The choice of
  structure has faults: see "Known problems".

| Pilot | August 2001 | April 2005 |
|---|---|---|
| at the start | all six are "Red Defender" | light "Red Defender", tanks "Red Guardian", heavy "Red Knight" |
| a copy is "Red Defender" | with 0 to 2 structures destroyed | with 0 or 1 destroyed |
| a copy is "Red Guardian" | with 3 or 4 | with 2 or 3 |
| a copy is "Red Knight" | with 5 or more | with 4 or more |

<details>
<summary>Evidence and details</summary>

- The pilot ids are 29 (Defender), 30 (Guardian) and 31 (Knight). Skill, accuracy and aggressiveness: 0.85, 0.95 and
  about 1.0 in 2001; 0.85, 0.92 and 0.97 in 2005.
- A copy goes back to its patrol path, also when the others were already sent to guard the last structures.
- Guard priority from low to high: the generators, light, tank and heavy factory, Deus Irae. With three left, light
  Hercs take the lowest, tanks the middle, heavy Hercs the highest.
- Whether the factory stands is asked when the AI is destroyed, not when it comes back.

</details>

### Sensors and artillery

Twelve sensors stand in a ring around the base. A Blue vehicle that enters the area of one is shot at from orbit.

1. The player is told of the detection. Red is told which sensor saw which vehicle.
2. Three strikes follow the vehicle, each aimed near the place where it then is.
3. Each strike lands about 2 seconds after its warning.
4. After the third the vehicle can be detected again.

The time between two strikes is 6 to 8 seconds in the 2001 version, 2 to 4 seconds in that of 2005.

- **A destroyed sensor sees nothing more.** Sensors do not count for the win.
- **The artillery hits every player near the impact,** Red players too. AI vehicles take no damage from it.

<details>
<summary>Evidence and details</summary>

- `Sensor::trigger::onEnter()` answers only to entering. Staying inside does not start new strikes.
- For 2 seconds after a detection no sensor notices another vehicle (`$sensorbusy`).
- The impact is up to 100 off on x and on y, and up to 300 once the Command Center is destroyed (`StartBoom()`).
- The damage is 7500 at the centre and falls evenly to 0 at 200 (`$damage`, `$radius`). It is dealt by the stock
  `blast()`, which goes through the players' vehicles only and asks for no team; nobody gets the kill [S].

</details>

### What happens to a player who

| The player | What the script does |
|---|---|
| dies | nothing: they may drop in again. There is no limit |
| joins late | the welcome line. The clock goes on, and the score starts at 0 |
| leaves | nothing special |
| goes back to the vehicle bay | nothing: destroyed structures and the clock stay as they are |

**Team kills:** the first one destroys the offender's vehicle and shows a warning. The second one kicks the player.
Red's AI count as team mates. A player who hosts the game is not kicked.

### Score

A kill gives 3 points, a death takes 2. A Blue player gets 7 for each structure they destroy.

| Scoreboard | Columns |
|---|---|
| Players | Team, Score, Destroyed Buildings, Kills, Deaths |
| Teams | Destroyed Buildings, Remaining Buildings, Kills, Deaths |

A player's kill counts only when the two vehicles are on different teams. AI count as well. The Kills column of a
**team** counts every vehicle that the other team lost, whoever destroyed it. Points do not decide who wins.

### How it relates to stock WAR

The heads of four maps say that they are based on `WAR_martian_standoff`, the WAR map that came with the game. Much of
the library follows that map's script.

| | Stock `WAR_Martian_Standoff` | SIEGE |
|---|---|---|
| bases | one for each team, Red and Yellow | one, Red's |
| who attacks | both teams | Blue |
| win | destroy the other team's 6 structures | Blue: 9 structures. Red: hold for 30 minutes |
| AI | 3 Hercs a team | 6 vehicles, for Red only |
| an AI comes back | 1 minute; 2 without the headquarters | 1 minute; 5 without its factory |
| sensors, artillery, better pilots | none | yes |

## The files

The mod's files are not included with this document.

| File | What it is | Where it goes |
|---|---|---|
| `siege.cs` | the library | `multiplayer\` |
| `SIEGE_<name>.cs`, `.mis` | a map | `multiplayer\` |
| `Server_SIEGE.cs` | dedicated server file, 2005 only | the game folder |

| Version | Download | Maps |
|---|---|---|
| August 2001 | `tems_siege_maps.zip`, `Tems_SIEGE.zip`, `sshmaps.zip` | Battle Star, Blister Point, Crimson Base, Jade Valley |
| April 2005 | `tem_s maps- tems_siege.zip` | the same four, and Desert Sietch and Jupiter Rising |

**Take one download and use all of its files.** Both versions of the library have the same name, `siege.cs`.

### What changed in 2005

- The AI start with better pilots, and copies improve earlier.
- All six AI are reloaded at each destroyed structure and at each time message.
- The strikes of the artillery follow each other faster.
- The two better pilots notice an enemy from farther away: `activateDist` is 850, not 750 and 650.
- Each time a Blue vehicle drops in, a pod falls on the place where it stands. Why is not said in the file.

The scripts of the four older maps are the same in both.

<details>
<summary>Evidence and details</summary>

- The dates are those of the files inside the zips. Who made the changes of 2005 is not stated: the head still names
  only Temujin.
- The pod is `spawnMeteor()`, called in `vehicle::onAdd()`. It drops an empty pod (`dropPod()`) from 500 above the
  ground.
- In the 2005 `.mis` of `SIEGE_Blister_Point` the Deus Irae stands 3 lower. The other three older maps have the same
  objects at the same places.
- `DM_Siege.cs` and `DM_Empty_Siege.cs`, credited to Chupie Doll & Youth in Asia, are other maps. They have nothing to
  do with this library.

sha256 (a number that tells you whether you have the same file):

```
d679b86fbc6b3a10cc3b6d96ac14184bb5c57412e498867231a2802ef4bba7cf  siege.cs  33605 bytes, 2001
407b1060975f6667ef7cf9b6cbecd2749c830053f6bb1afb6f2092eb150cfe34  siege.cs  34395 bytes, 2005
a3ca15ab5da9a7d5034232fd3b499758872f7ba6fa5035e57370cce81fed78da  Server_SIEGE.cs
```

</details>

## Installing and running

No readme is known. These steps follow from the `exec` lines of the maps and from the server file.

1. Put `siege.cs` and the maps' `.cs` and `.mis` files into `multiplayer\`.
2. Put `Server_SIEGE.cs` into the game folder. The 2001 download has none: change the stock
   `Server_WAR.cs` so that it allows Red and Blue.
3. Open the server file. Change `$server::Hostname`: it holds the name of somebody's old server.
4. Check that it says `$server::TeamPlay = TRUE;` and allows the teams Red and Blue only.
5. List only the maps you have under `$MissionCycling::`.
6. Start the server with that file. [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) says how.

**The time limit must be well over 30 minutes.** The game's own limit can start earlier than SIEGE's clock. If it runs
out first, the map ends with no winner. `Server_SIEGE.cs` sets `$server::TimeLimit` to 1440 minutes, a day.

**Set the teams in the server file.** A dedicated server does not take them from the map.

<details>
<summary>Evidence and details</summary>

- In a game hosted from the menu, SIEGE's timers would run on into the next map if the time limit ended this one
  [S; R, retail 1.000]. `endgame()` stops them.
- `$server::TimeLimit` is in minutes and counts from the first drop-in of any team [R, retail 1.000]. SIEGE counts
  from the first Blue one.
- The file also sets no limit by kills, 14 players, and a team combat value limit of 100000.
- The team switches are read once, when the server is created [E, retail 1.000 and 1.004; R, 1.003r].

</details>

### What players need

Players do not need the map files: all six maps use terrain that comes with the game.

Blister Point, Crimson Base, Desert Sietch and Jade Valley use terrain of the campaign. [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md),
section 7, says what the server may need for that.

The mod has no client script and no log of its own. If your server keeps the game's mission log (`$missionLogFile` is
set), each kill is written there, with the players' names and their connection. That can be an IP address.

## Making a map for it

1. Copy the `.cs` and `.mis` of a map that is there. `SIEGE_Jupiter_Rising` has every object the library asks for.
2. Change `$missionName`, and the two `$server::HudMapViewOffset` lines to the middle of your base.
3. Move the objects in the mission editor. **Keep their names and their groups:** the library finds them by name.
4. Set `$Herc1X` to `$Herc6Y`: the places where destroyed AI come back.
5. In `lowerfields()`, set the height and the turn of your fields as they are in your `.mis`.
6. Check your names against the table below. A wrong name gives no error that a player sees.

### What the `.mis` must hold

All of this stands under `MissionGroup`.

| Group | Objects | What they are |
|---|---|---|
| `Hercs` | `h1` to `h6` | the AI: 1 and 2 heavy Hercs, 3 and 4 light Hercs, 5 and 6 tanks |
| `Herc1path` to `Herc6path` | markers | the patrol path of each AI |
| `RED\Turrets` | `1` to `4` | the missile turrets |
| `RED\Turrets` | `G1` to `G4` | the generators; `G1` belongs to turret `1` |
| `RED` | `LightFact`, `TankFact`, `HeavyFact`, `CommCenter`, `DI` | the other five structures |
| `RED` | `Beam` | the beam of the Deus Irae |
| `RED` | `Boom1` to `Boom3` | explosion shapes for the artillery |
| `RED` | `ShieldGen` (four times), `Field1` to `Field4` | used by the map's own script |
| `RED\Sensors` | `EYE030`, `EYE060` and so on to `EYE360` | the twelve sensors |
| `Triggers` | the same twelve names | the sensors' areas, script class `Sensor` |
| `NavPoints` | `RED` | the marker for Blue to navigate by |
| `DropPointGroup2`, `DropPointGroup3` | drop points | where Blue (2) and Red (3) drop in |

**A sensor and its trigger must have the same name.** That is how the script switches off the right area.

**The messages give `G1` to `G4` places:** southwest, southeast, northeast, northwest.

Pads are the stock ones: triggers with the script class `RedHeal`, `RedAmmo`, `RedZen` or `BlueZen`. The colour is only
a name. A pad serves any team.

<details>
<summary>Evidence and details</summary>

- Checked in all ten `.mis` files of the two downloads. `SIEGE_Desert_Sietch` lacks two of the names: see "Known
  problems".
- The names of the sensors are compass directions, 30 degrees apart. A sensor's trigger is 775 long and 200 wide, in
  `SIEGE_Desert_Sietch` 750 by 200.
- The maps have 12 drop points for Blue, and 8 or 12 for Red.
- Drop groups by team: `DropPointGroup3` is Red's [S; C], `DropPointGroup2` Blue's [E, 1.004].
- The stock pad functions ask for no team [S].

</details>

### What the map's `.cs` must do

The order matters. Above the three `exec` lines stand only the map's name and the two map view lines. Everything else
of the map goes below them.
From `SIEGE_Jupiter_Rising.cs` (Temujin), shortened:

```
$missionName = "SIEGE_Jupiter_Rising";
$server::HudMapViewOffsetX = 6100;
$server::HudMapViewOffsetY = 2600;

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("siege.cs");

$shieldgens = 4;

// Herc X/Y coordinates must be defined for where they respawn.
// HeavyHercs == 1 & 2, LightHercs == 3 & 4, Tanks == 5 & 6
$Herc1X = 6285;
$Herc1Y = 2850;
// ...
function onMissionStart()
{
	meteorSounds();
	europaSounds();

      initGlobalVars();

      flushConsoleScheduler();
}
```

| The map's script | Why |
|---|---|
| calls `initGlobalVars()` in `onMissionStart()` | sets each player's kills and structures back to 0 |
| defines `ShieldGen::structure::onDestroyed()` and `lowerfields()` | the shield generators are not in the library |
| defines `player::onAdd()` | the welcome line |
| defines `setDefaultMissionOptions()` | the teams, for a game hosted from the Create Game screen |
| defines `onMissionEnd()` | deletes the map's objects and the map's own functions |

You can leave the shield generators out: the library does not ask for them.

## Settings

All of these are set at the top of `siege.cs`. **To change one for a map, write it in the map's `.cs` below
`exec("siege.cs");`.** A line above the `exec` is overwritten.

| Global | Default | Meaning |
|---|---|---|
| `$respawnDelay` | 60 | seconds until an AI comes back |
| `$respawnDelayNoHq` | 300 | the same, when its factory is destroyed. The messages always say 5 minutes |
| `$BUILDINGS_TO_DESTROY` | 9 | structures Blue must destroy |
| `$buildingPoints` | 7 | points for a structure |
| `$killPoints`, `$deathPoints` | 3, 2 | points for a kill, points lost for a death |
| `$radius`, `$damage` | 200, 7500 | reach and damage of an artillery strike |
| `$padWaitTime`, `$zenWaitTime` | 15, 60 | seconds until a used pad is ready again |
| `$redHealRate` and the other three colours | 750 | repair by the healing pads |
| `$AMMOVAL` | 100 | ammunition given to the AI at a reload; 2005 only |

The map sets these itself:

| Global | Default | Meaning |
|---|---|---|
| `$Herc1X`, `$Herc1Y` to `$Herc6X`, `$Herc6Y` | none | where each AI comes back |
| `$shieldgens` | none | number of shield generators; 4 in all six maps |

**The 30 minutes are not a setting.** They are fixed numbers in `beginTime()`, `Fifteen()`, `TwentyFive()` and
`TwentyNine()`, and the texts name the minutes too. The rules text also has "30 minutes" and "9 structures" written
out.

<details>
<summary>Evidence and details</summary>

- The rules text is built in `onMissionLoad()`, after the map's script has run. It shows the map's own values for the
  points and `$padWaitTime`.
- The library sets no ammunition rate and no rates for the combined pads (`Zen`). These stay as
  `multiplayerStdLib.cs` sets them.

</details>

## How it hooks into the game

The library defines these functions of the game. **Do not define them again in your map.** Your function would replace
the library's whole one.

| Function | What would be lost |
|---|---|
| `onMissionLoad()` | the AI's numbers, the rules text, the music |
| `vehicle::onAdd()` | the start of the siege |
| `vehicle::onDestroyed()` | kills, the return of the AI, death messages, the team kill rule |
| `initScoreBoard()`, `getPlayerScore()`, `getKills()`, `getTeamKills()` | the scoreboard |
| `<name>::structure::onDestroyed()` for the nine structures and the sensors | the win count, the sensors |
| `Sensor::trigger::onEnter()` | the artillery |

If you must add something, copy the library's function into your map and add your lines at its end.

**Free for the map:** `onMissionStart()`, `onMissionEnd()`, `player::onAdd()`, and the functions of objects with names
of your own.

Death messages stay as in stock. If your server keeps a mission log, the kills are in it, but not the start of the
mission, the joins or the final scores.

<details>
<summary>Evidence and details</summary>

- The chain is `multiplayerStdLib.cs`, `DMstdLib.cs`, `siege.cs`, the map. What is defined last is in effect.
- `siege.cs` replaces the `onMissionLoad()` of `missionStdLib.cs`, and `vehicle::onAdd()`, `vehicle::onDestroyed()`,
  `initScoreBoard()` and `getPlayerScore()` of `DMstdLib.cs`.
- The stock log lines left out are `logStandardMissionStart();` (the library's `onMissionLoad()`),
  `player::onAddLog(%this);` and `logStandardMissionEnd();` (the maps' `player::onAdd()` and `onMissionEnd()`) [S].
- `getKills()` and `getTeamKills()` are commands of the game; the library's functions take their place. `getDeaths()`
  and `getTeamDeaths()` stay the game's.
- There is no `remoteEval()` call, so no remote command.

</details>

## Techniques worth knowing

All pieces are from `siege.cs` (Temujin).

### A clock that starts with the first attacker

The start hangs on the arrival of a vehicle, and a global makes it happen once. Defenders who are early gain no time:

```
if($start == 0) {
   activate_AI();
   ...
   schedule( "beginTime();", 5 );
   $start = 1;
}
```

Each message then schedules the next one, so there is only one timer to follow.

### Switch a trigger off by moving it

A sensor's trigger is found by the name it shares with the sensor, and moved out of reach. One function serves twelve
sensors:

```
%sensor = getObjectName(%this);
...
%target = getObjectId( "MissionGroup\\Triggers\\" @ %sensor @ "");
...
setPosition(%target, %x, %y, -1000);
```

## Known problems

All were read in the code or the `.mis` files. None is stated by the author.

### The Deus Irae on Blister Point

**On `SIEGE_Blister_Point` the script repairs the Deus Irae at each hit once all shield generators are gone.** The comment
above the function says the opposite: it should be repaired while they stand. So destroying them makes Blue's task
harder. All copies of the map have it. From `SIEGE_Blister_Point.cs` (Temujin):

```
function DI::structure::onAttacked(%attacked,%attacker)
{
   if($shieldgens < 1) {
	healObject(%attacked, 10000);
   }
}
```

To do what the comment says, write `> 0` in place of `< 1`. This change was made for this page and was not run.

### Near the end the AI guard the wrong structures

When three, two or one structures are left, the AI should guard those. Two slips spoil it:

- **The structure that has just fallen still counts as standing** when the orders are given. So some of the AI can be
  sent to a wreck, and a structure that stands can be left out.
- **The Command Center never counts,** because its name is written wrongly there.

An example: a generator and the Deus Irae are left, and Blue destroys the Deus Irae. All six AI are then ordered to the
destroyed Deus Irae, and none to the generator.

<details>
<summary>Evidence and details</summary>

- Each of the nine `onDestroyed()` functions calls `checkForBlueWin()` first and sets its own global, such as
  `$DIDestroyed = true;`, after it. The orders are given inside that call.
- The Command Center's global is `$CommCenterDestroyed`. The functions `guard_3_way()`, `guard_2_way()` and
  `guard_1_way()` ask for `$CommCenDestroyed`, which nothing sets, and for an object `CommCen`, which no map has.
- A global never set is not equal to `false` [R, 1.003r and 1.000], so the block is skipped.
- To mend both, move `checkForBlueWin();` below the line that sets the global in all nine functions, and write the full
  names in the three `guard` functions. This change was made for this page and was not run.

</details>

### On Desert Sietch and Jupiter Rising

- **Desert Sietch: one sensor cannot be switched off.** Its trigger is named `EY120`, not `EYE120`. The artillery
  goes on after the sensor is destroyed.
- **Desert Sietch: the marker for Blue is not found.** The group is named `navMarkers`, not `NavPoints`.
- **Desert Sietch: the welcome line and the rules spell the name "SIEGE_Desert_Seitch".** It is so in `$missionName`.
- **Both: two messages name the wrong turret.** `G1` stands in the northeast there and `G3` in the southwest.

To mend the first two, rename the objects in the mission editor. For the third, correct `$missionName`. For the
messages, swap the names of `G1` and `G3`, and those of turrets `1` and `3` with them.

### The artillery uses one explosion shape

Only the first of the three shapes is ever moved, because `StartBoom()` does not take the number it is given. Two
strikes at the same moment share the shape, so one of them can go off at the other's place.

## Credits and sources

| Who | What |
|---|---|
| Temujin | the library and the six maps |
| author not known | `Server_SIEGE.cs`; its host name is "EG: MDK's SIEGE!" |

Read for this page: both copies of `siege.cs`, `Server_SIEGE.cs`, the six maps (`.cs` and `.mis`, both versions), and
the stock `multiplayerStdLib.cs`, `DMstdLib.cs` and `WAR_Martian_Standoff.cs`.

## How we know

Everything here was read in the scripts and the `.mis` files. Nothing was checked in a running game.

| Tag | Known from |
|---|---|
| [C] | community scripts and documents: here the mod's own files |
| [S] | a script shipped with the game |
| [R, version] | a run of that version of the game |
| [E, version] | reading that version of the game's program. This is the weakest: doubt it first |
| none | the mod's own files too |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
