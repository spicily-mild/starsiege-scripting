# Overrun Convoy

Overrun Convoy is a cooperative game mode for Starsiege multiplayer: the human players escort a convoy of
computer-driven vehicles across the map while other computer-driven vehicles attack it. It was made by Dolf Kooz, who
took part of the code from Overrun.

You can do two things with it:

- **Play it on a server.** You need the mod's files and a few settings:
  [Installing and running](#installing-and-running).
- **Build a map for it.** You need a mission file and a script of about 25 lines:
  [Making a map for it](#making-a-map-for-it).

One version of the library is known, **1.0.1**, from April 2000. Everything below was read in the mod's scripts and
maps. **It was not checked in a running game.**

### Before you start

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script of ready-made functions that maps load. This mod's is `ovcStdlib.cs` |
| `exec("file.cs");` | loads another script |
| stock | made by Dynamix and part of the game as sold |
| dedicated server | a server started on its own, with nobody playing on it |
| AI | a vehicle driven by the computer |
| convoy | five AI on the yellow team. The first one is the lead |
| attacker | an AI on the red team that the library drops near the convoy |
| to drop | to arrive on the map |
| Zen pad | a pad on the ground. In this mod, one is the start pad |
| trigger | a zone that runs script when a vehicle enters or leaves it |
| nav point | a named point on the map |
| path | a group of markers that an AI drives along |
| wreck | a destroyed vehicle that has not been removed yet |
| callback | a function the game calls when something happens, such as `onMissionLoad()` |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the game's numbers for one player and for one vehicle on the map |

### What is where

**On this page**

- [What it does](#what-it-does)
- [How it differs from Overrun](#how-it-differs-from-overrun)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making a map for it](#making-a-map-for-it)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read: it holds exact numbers, function names and sources.

## What it does

One game goes like this:

1. All players are on the yellow team.
2. A player drives onto the start pad. A countdown of 15 seconds begins, then one of 5 seconds.
3. Five convoy vehicles appear, one after the other, near the start nav point.
4. Fifty seconds later the convoy leaves, and the first attackers drop.
5. The convoy drives to the end nav point on one of four paths, picked at random.

| The game ends when | Message |
|---|---|
| a living convoy vehicle is within 200 meters of the end nav point | "You Won" |
| every convoy vehicle is destroyed | "You Lost" |

The mission ends 8 seconds after the message. **One convoy vehicle that arrives is enough to win.**

If every vehicle leaves the start pad during the countdown, the start is meant to be aborted. That does not always
work: see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

All of "What it does" is [C], from `ovcStdlib.cs` 1.0.1. Line numbers on this page are those of this file.

| Time after the countdowns | What the script does | Where |
|---|---|---|
| 0 s | makes the lead | `dropConvoy()`, 889-937 |
| 3, 7, 13 and 15 s | makes the four others | the same |
| 40 s | greets the yellow team, picks the path | `startTheAction()` |
| 50 s | sends the lead along the path; counts the attackers for the first time | `startConvoy()`, `checkAICount()` |
| 80 s | first report of the distance left, then one every 45 s | `reportConvoyDistance()` |
| 120 s | first new orders to the attackers, then every 30 s | `newAIOrder()` |

- The start trigger answers under the name `starter`: `starter::trigger::onEnter()` and `onLeave()`, 631-661.
- When the count reaches 0, the pad and its trigger are moved 100 meters down (680-688). They are not deleted.
- The win is checked every 10 seconds, in `checkConvoyArrive()`; the loss each time a vehicle is destroyed, in
  `checkForAIWin()`.
- On a win, `humansWin()` also shuts the convoy down and destroys the attackers.

</details>

### The convoy

The lead is an Omni Crawler. Which vehicles follow it depends on the map's `$OVconvoyTech`:

| `$OVconvoyTech` | Second and third vehicle | Two guards |
|---|---|---|
| 1 (Cybrid) | Cybrid Jammer, Cybrid Protector | random Cybrid vehicles |
| 2 (human) | Terran Utility Truck, Terran Starfield | random human vehicles |
| 3 (mixed) | Terran Starfield, Cybrid Jammer | random vehicles of either side |

- The convoy changes between medium and low speed at random times.
- Every 10 seconds each living convoy vehicle is repaired a little.
- **If the lead is destroyed, the others leave the path** and go to the end nav point.

<details>
<summary>Evidence and details</summary>

- Vehicle type numbers: Omni Crawler 94, Utility Truck 71, Starfield 73, Jammer 96, Protector 95.
- The order for the others when the lead dies is in `vehicle::onDestroyed()`, 247-255. The author's comment there:
  "having trouble with formations, if the lead is killed, the drones just stop".
- The repair is `healObject(%veh, 20)` in `checkConvoyArrive()`, 1271.
- Speed: `changeConvoySpeed()`, 1402-1425. Medium lasts 20 to 50 seconds (the first time 20 to 40), low 10 to 30.
- A guard is made by `getRandomAI($OVconvoyTech)`: see "The attackers" below.
- All convoy vehicles fly `Pilot convoyPilot`, id 26.

</details>

### The attackers

The number of attackers follows the number of players on the server: **2 for each player, and 3 more.** They arrive one
every 5 seconds. The library counts again only when a computer-driven vehicle is destroyed, and then drops new ones if
too few are left. A player who joins raises the number at the next count.

**Often more attackers come than that,** when some are destroyed early: see [Known problems](#known-problems).

- They drop 1200 to 1500 meters from the convoy, in any direction.
- Three times out of four an attacker is sent against the convoy, otherwise against a random living player.
- Every 30 seconds each attacker gets a new target.
- An attacker left more than 1800 meters behind is dropped again near the convoy.
- Players are told distance and direction of most drops, seen from the convoy.

<details>
<summary>Evidence and details</summary>

- The number is `(%playerCount * $AItoHumanRatio) + $extraAI`, in `checkAICount()`, 1107-1124. After the first loss
  the count is wrong in two ways: see "Known problems".
- The vehicle comes from `getRandomAI()`: a random type number from 1 to 28, without the flyers 9, 18 and 19. It is
  drawn again until the side fits. After eleven draws the last one is taken whatever its side. Side 3 takes any.
- `getRandomAI()` is defined twice, at 1146 and 1181. The second is in effect. The first, which would use more vehicle
  types, is never run.
- Target: `getTarget()`, 1024-1039. For the convoy it calls `getConvoyTarget()`, which starts at the first vehicle of
  the convoy group and takes it if it is alive.
- An attacker also gets a new target when the game sends it a message, such as the loss of its target
  (`vehicle::onMessage()`).
- "Left behind" means that its present target and its new one are both farther than `$AILostRange` (1800).
- Each attacker gets one of four pilots at random, ids 27 to 30, all named "Pirate".
- The report comes 2 to 6 seconds after the drop. The first drop after the server was started has none, as `$OVradar`
  is still empty then. Nothing empties it again.

</details>

### Rules for players

- **You are always yellow.** The vehicle of a player on another team is set to yellow and dropped again.
- **You may drop again as often as you like.** The code sets no limit on lives.
- **Once the convoy has left, you arrive next to it:** 70 to 200 meters from a convoy vehicle. Before that you arrive at
  the map's drop points.
- **The convoy is on your team.** Destroying one of its vehicles is a team kill. The first team kill costs you your
  vehicle, with a warning. The next one gets you kicked.

The scoreboard has a Kills column that counts the attackers a player destroyed. **The other numbers on the scoreboard do
not work:** see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

- Yellow, and the placing beside the convoy: `vehicle::onAdd()`, 264-290.
- Team kills: `vehicle::onDestroyed()` calls the stock `antiTeamKill()`. That function spares the hosting player from
  the kick [S, `multiplayerStdLib.cs`].
- Kills: `%player.numKills`, raised when the destroyed vehicle is of another team. It is set to 0 for the players
  present at the start of a mission (`initGlobalVars()`).

</details>

## How it differs from Overrun

Overrun is the mode this one grew from. It has its own page, [OVERRUN.md](OVERRUN.md).

| | Overrun 3.5 | Overrun Convoy 1.0.1 |
|---|---|---|
| Library | `OVStdLib.cs` | `ovcStdlib.cs`. It does not need the other |
| The players' team | purple | yellow |
| What you protect | buildings around a base | a moving convoy |
| Can you win? | no, you can only hold out | yes, when the convoy arrives |
| Lives | one | no limit |
| Joining during a game | your vehicle is destroyed | you arrive beside the convoy |
| Attackers | waves that grow | a steady number that follows the player count |
| What they go for | the nearest target | a random choice: convoy or player |
| Drop directions | set by the map | always all around |
| Stuck attackers | destroy themselves | are given new orders, and dropped again when far off |
| A team killer | is kicked at once | is warned first |
| Score | points by vehicle type | kills only |
| Log file | written by the library | none of its own |

**A map for one is not a map for the other.** They need different objects and call different functions.

## The files

The mod's files are **not included** with this document. They were given out in one zip, `OverRunConvoy.zip`:

| File | What it is | Where it goes |
|---|---|---|
| `ovcStdlib.cs` | the library, 1.0.1 | the server's `multiplayer` folder |
| `Server_overrun_Convoy.cs` | a dedicated server's settings | the game folder, beside the exe |
| seven maps, each a `.cs` and a `.mis` | the maps of the next table | the `multiplayer` folder |

| Map | Author, as its file says | Attackers | Convoy |
|---|---|---|---|
| `ovconvoy` | Dolf Kooz | mixed | human |
| `OVC_Avalanche` | Chupie Doll & Youth in Asia | Cybrid | human |
| `ovc_City_on_the_Edge` | Chupie Doll & Youth in Asia | Cybrid | human |
| `OVC_Fog` | Chupie Doll & Youth in Asia | Cybrid | human |
| `OVC_Terran_Conquest` | Chupie Doll & Youth in Asia | Cybrid | human |
| `OVC_siberia` | Chupie Doll & Youth in Asia | human | Cybrid |
| `OVC_Cybrid_Setback` | {TARGET} | human | Cybrid |

The maps use terrain that comes with the game. Three of them use a campaign terrain: `OVC_Fog`, `OVC_siberia` and
`OVC_Cybrid_Setback`.

<details>
<summary>Evidence and details</summary>

sha256 (a number that tells you whether you have the same file):

```
31b694bf5bdd22e476332bf32af6d16c40dcb6973c086cddd4a4ab4a68b00c1b  ovcStdlib.cs
2f9584c039205f605720ca90f55e5bbdd3f1d59f34f80c61dcf8fe19fa189dff  Server_overrun_Convoy.cs
7f1fb7147027360e6958b8ee7e5db3951a8c45df6d82be88b1b29d4b66b17f05  OverRunConvoy.zip
```

- The library names its version in its first line, `$libVersion = "1.0.1";`, but no author and no date. Dolf Kooz
  announced it in a forum thread on 04-30-2000.
- Dates inside the zip: the library Apr 30, 2000, the maps Mar 30 to Apr 24, 2000.
- Its history names one step, 1.0.1: "different AI levels", "Heal convoy", and reports on the convoy. No copy of an
  earlier version was seen.
- Several heads carry the file name of the stock map that was changed, such as `DM_Avalanche.cs` in `OVC_Avalanche.cs`.
  The authors named there may be those of the stock map.
- Terrain volumes: `cd1` (`OVC_Fog`), `CC2` (`OVC_siberia`), `hd2` (`OVC_Cybrid_Setback`), `CTF_Circular_Logic`
  (`ovconvoy`), and the stock deathmatch terrain of the same name for the other three.
- From start to end nav point the maps measure 4.5 to 8.3 km in a straight line.

</details>

## Installing and running

1. Put `ovcStdlib.cs` and the maps (`.cs` and `.mis`) in the server's `multiplayer` folder.
2. Put `Server_overrun_Convoy.cs` in the game folder.
3. Open that file in a text editor. Set the host name, the password and the player limit.
4. Start the dedicated server with `Starsiege.exe -s Server_overrun_Convoy.cs`.

[`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) says more about dedicated servers. These are lines of the file as it comes:

```
$server::Hostname =     "{SDS} Map Test";
$server::MaxPlayers =                             8;
$server::TeamPlay =                                true;
$server::AllowTeamYellow =                          TRUE  ;
$server::AllowTeamBlue =                             TRUE  ;
$MissionCycling::Stage0 =        "ovconvoy";
$server::Mission =         $MissionCycling::Stage0;
```

**Leave the team lines as they are.** The game needs team play, with yellow allowed.

**Think of the number of AI before you raise the player limit.** With 8 players the library asks for 19 attackers,
besides the convoy, and more can come: see [Known problems](#known-problems).

**Players need no script.** All the code runs on the server. The mod's files do not say whether a player needs the
`.mis`.

<details>
<summary>Evidence and details</summary>

- The zip has no readme. Steps 1 and 2 follow from the kind of each file, and from Overrun, whose maps say
  "It requires multiplayer/OVStdLib.cs."
- A dedicated server reads the team switches once, at its start [E], so there the values of the server file count, not
  those the library sets.
- The file sets no kill limit and no time limit, allows red and purple to nobody, and lists all seven maps.
- Its `setAllowedItems()` allows a list of vehicles, and forbids the missiles, the mines, the Plasma and the SMART gun.
- It first runs the stock `serverLocation` script.

</details>

### Hosting without a dedicated server

You can also host a map from inside the game. The library sets the team options itself when the map script is run: team
play, with yellow and blue open.

### The log

**The library writes no log.** The stock mission log still works if you have switched it on, by giving
`$missionLogFile` a file name. It then holds each kill, with the players' names and network addresses.

<details>
<summary>Evidence and details</summary>

- The library keeps the stock call `vehicle::onDestroyedLog()`, which writes names and `getConnection()` for both
  players through `missionLog()` [S, `missionStdLib.cs`].
- It drops the stock log line for a joining player: its `player::onAdd()` does not call `player::onAddLog()`.

</details>

## Making a map for it

You can write the script by hand, as below, or let the tool `tools/cs_gen.py` write it ([`CS_GEN.md`](../CS_GEN.md), section 15,
`overrun_convoy_map`). The author's own steps, from a forum post of May 2000:

1. "Pick your map (MIS file)"
2. "Pick your start and end points"
3. "Create four paths between the start and end navs."
4. "Add the starter pad and trigger"
5. "Add extra buildings and/or turrets"

Of step 3 the author says that the paths "can follow pretty much the same path, or totally different ones".

### What the mission file must hold

| Object | What it is for |
|---|---|
| Zen pad `MissionGroup/StarterPad` | the start pad |
| trigger `MissionGroup/Starter`, script class `starter` | starts the countdown. It lies on the pad |
| nav point `MissionGroup/startNavPoint` | the convoy appears within 100 meters of it, east-west and north-south |
| nav point `MissionGroup/endNavPoint` | where the convoy must arrive |
| path groups `MissionGroup/TankPath1` to `TankPath4` | the four routes. Let each end at the end nav point |
| drop point group `MissionGroup/DropPointGroup1` | where yellow players arrive. Put its drop points near the pad |

**Name the drop point group `DropPointGroup1`.** The library's instructions say `DropPointGroup2`, but that is the blue
team's group, and the players of this mode are yellow. A map without the first group works as long as *all* its drop
points lie near the pad: the game then uses any of them.

**Do not name a group of your own `Convoy` or `AI`** at the top of the mission. The library deletes
`MissionGroup/Convoy` and `MissionGroup/AI` at every start and makes them new.

<details>
<summary>Evidence and details</summary>

- The list is from the library's head, 14-36, checked against the seven `.mis` files.
- With team play on, yellow drops at group 1 and blue at group 2. If a team's group is missing or empty, the game takes
  any drop point of the map [E, 1.004]. The library itself reads no drop point group.
- A player who joins as blue drops once as blue. Then `vehicle::onAdd()` makes the vehicle yellow and drops it again.
- The shipped maps do not agree on the groups:

| Maps | Drop point groups in the `.mis` |
|---|---|
| `ovconvoy` | 1 and 2 |
| `OVC_Cybrid_Setback`, `OVC_siberia` | 1 |
| `OVC_Terran_Conquest` | 1, 3, 4 and the plain `DropPointGroup` |
| `OVC_Avalanche`, `ovc_City_on_the_Edge` | 2 only |
| `OVC_Fog` | none by those names; its group is called `dropPoints` |

- The last three hold no other drop points than those of the one group, and these lie around the pad.
- `ovconvoy` has four of its nine blue drop points 2 km from the pad.
- The start trigger's box is 40 or 45 meters long each way, with "Is Sphere" on. A trigger ends at its box all the
  same, so it reaches 20 to 23 meters from its middle, plus the vehicle's own size [E, 1.004].
- In `OVC_Avalanche` and `OVC_siberia` the start trigger has no script class; there its name, `starter`, picks the handler.
- The pad lies 190 to 510 meters from the start nav point, and the first marker of a path 110 to 1250 meters from it.
- All seven maps hold empty `Convoy` and `AI` groups. A map does not need them: the library makes them.

</details>

### What the script must do

In this order:

1. Set `$missionName`: it opens the rules text.
2. Set `$numRocks`. Write 0 if you want no rocks.
3. Load the libraries, `ovcStdlib.cs` last.
4. Define `onMissionStart()`. It calls `OCVonMissionStart()`.
5. Define `onMissionLoad()`. It sets `$OVattackerTech` and `$OVconvoyTech`, and *then* calls `OVConMissionLoad()`.

**Mind the spelling:** the first name begins with `OCV`, the second with `OVC`.

A whole map script, `OVC_Avalanche.cs` (Chupie Doll & Youth in Asia). Its head and some blank lines are left out:

```
$missionName = "DM_Avalanche";

  $rock1 = "xSnowRock1.dts";
  $rock2 = "xSnowRock2.dts";
  $rock3 = "xSnowRock3.dts";

  $numRocks = 3;

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("ovcStdlib.cs");

function onMissionStart()
{
	iceSounds();  OCVonMissionStart();	
}

function onMissionLoad(){
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");

// AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.
   $OVattackerTech = 1;
   $OVconvoyTech = 2;

   OVConMissionLoad();
}
```

With rocks, the library puts nine around the start nav point, each a random one of your list.

<details>
<summary>Evidence and details</summary>

- `$missionName` is read in `OVConMissionLoad()`. The stock `DMstdLib.cs` reads it while it loads [S], so set it above
  the `exec` lines.
- Rocks: `makeRocks()` and `placeRocks()`, 1444-1473, up to 300 meters from the start nav point each way. The author
  calls it "fun stuff".
- `$numRocks`, `$OVattackerTech` and `$OVconvoyTech` have no default. A map that leaves one out gets what the map before
  it set.
- `OVC_Terran_Conquest.cs` sets `$numRocks` below the `exec` lines. That works too: it is read in `onMissionLoad()`.
- `ovconvoy.cs` does not load `DMstdLib.cs`. The library calls nothing from it.

</details>

### Adding to a map

You can add functions of your own below the `exec` lines. **Use only callbacks that the library does not define**
([How it hooks into the game](#how-it-hooks-into-the-game)). **For AI of your own, do not use pilot ids 26 to 30:** the
library has them.

Three things the library does to vehicles and scripts that are not its own:

- An AI of yours on any team but yellow is sent against the convoy or a player as soon as the game sends it a message.
- The wreck of any AI is deleted after 5 seconds.
- When the game is won or lost, *every* pending `schedule()` is cleared, yours too.

<details>
<summary>Evidence and details</summary>

The three things are in `vehicle::onMessage()`, 292-303; `vehicle::onDestroyed()`, 257; and `flushConsoleScheduler()` in
`checkForAIWin()` and `humansWin()`.

Two of the maps keep handlers of the stock map they were made from:

- `ovc_City_on_the_Edge.cs`: `structure::onDestroyed()`, a splash when a water tower falls.
- `OVC_Terran_Conquest.cs`: `Buddha::structure::onAttacked()`, and `Door1::trigger::onEnter()` and `onLeave()`.

</details>

## Settings

### Set by the map

| Global | Where in the map | Meaning |
|---|---|---|
| `$OVattackerTech` | in `onMissionLoad()`, before `OVConMissionLoad()` | the attackers: 1 Cybrid, 2 human, 3 mixed |
| `$OVconvoyTech` | the same | the convoy: 1 Cybrid, 2 human, 3 mixed |
| `$numRocks` | at the top | how many rock shapes the map lists; 0 = no rocks |
| `$rock1`, `$rock2` ... | at the top | the shape files, such as `"xSnowRock1.dts"` |

**Set the first three in every map.** They have no default.

### Set by the library at every load

A value given in the server file, or in the map before the `exec`, is overwritten. A line *after*
`exec("ovcStdlib.cs");` counts, for that map only:

```
exec("ovcStdlib.cs");

$AItoHumanRatio = 1;    // 1 attacker for each player instead of 2
```

This example was written for this page and was not run. None of the seven maps has such a line.

| Global | Value | Meaning |
|---|---|---|
| `$AItoHumanRatio` | 2 | attackers for each player |
| `$extraAI` | 3 | attackers on top of that |
| `$OVsecToStart` | 15 | first countdown, seconds |
| `$OVsecToOverrun` | 5 | second countdown, seconds |
| `$OVminRange`, `$OVmaxRange` | 1200, 1500 | distance of an attacker's drop from the convoy, meters |
| `$PLayerminRange`, `$PlayermaxRange` | 70, 200 | the same for a player who drops after the convoy has left |
| `$AILostRange` | 1800 | an attacker farther off than this is dropped again |
| `$AIOrderTime` | 30 | seconds between new orders to the attackers |
| `$OVendPointScheduleTime` | 10 | seconds between two checks of the convoy's arrival |
| `$maxConvoyPaths` | 4 | how many paths the map has |
| `$StartNavText`, `$endNav`, `$OVCtriggerText`, `$OVCzenPadText`, `$transportPath1` to `4` | paths in the `.mis` | the names of the objects |

**Keep each smallest range well below its largest.** The library draws places until one lies between the two. If none
can, it never stops.

**`$OVendPointRadius` does nothing.** The library sets it to 200 but checks against a fixed 200 meters.

<details>
<summary>Evidence and details</summary>

- The author's words for the object names and `$extraAI`: "probably don't need to modify", "move to the main CS script
  if they need to be modified" (60-61).
- The endless draw: `while (1)` in `OVDropAttacker()`, 789-807.
- The fixed distance: `if ( %dist < 200 )`, 1278.
- Left over from Overrun and read by nothing here: `$OVdX`, `$OVdY`, `$OVdzSum`, `$OVdzN`, `$OVrange`, `$OVdropRadius`.
- The library also sets `$server::TeamPlay` and the team switches (97-111).

</details>

## How it hooks into the game

A map loads `multiplayerStdLib.cs`, `DMstdLib.cs` and then `ovcStdlib.cs`. Where two define the same function, the
convoy library's is in effect, because the last definition loaded wins. A function in the map below the `exec` lines
replaces the library's in turn. [`READING_SCRIPTS.md`](../READING_SCRIPTS.md) explains how to follow this.

**A map must call** `OCVonMissionStart()` and `OVConMissionLoad()`.

### Functions a map must not define again

Define one of these only if you copy the library's code into yours.

- `player::onAdd()`
- `vehicle::onAdd()`, `vehicle::onDestroyed()`, `vehicle::onMessage()`
- `starter::trigger::onEnter()`, `starter::trigger::onLeave()`
- `initScoreBoard()`, `getKills()`, `getTeamKills()`
- its own functions, among them `abs()`, `getTarget()`, `placeObject()`, `checkPosition()` and `startConvoy()`

**These short names can clash with your own.** The library gives most of its functions no prefix.

<details>
<summary>Evidence and details</summary>

- `vehicle::onDestroyed()` keeps what the stock one does: the log call, the death message and the team-kill check. It
  adds the counts, the removal of an AI's wreck after 5 seconds, the count of the attackers and the loss check.
- `initScoreBoard()` replaces the stock columns, Score and Deaths among them.
- Stock functions that stay in effect: `player::onRemove()`, `vehicle::onAttacked()` and the heal, ammo and Zen pads of
  `multiplayerStdLib.cs` [S].
- There are no remote commands (`remote...` functions).

</details>

### Functions a map can use

| Function | Does |
|---|---|
| `VehicleType(id)` | gives the class for a vehicle type number: `"Herc"`, `"Tank"`, `"Flyer"` or `"Unknown"` |
| `VehicleTech(id)` | gives the side: 1 Cybrid, 2 human, 0 neither |
| `getRandomAI(tech)` | makes a random vehicle of that side and returns its vehicle ID |
| `pickPlayer()` | returns the vehicle ID of a random living player, or 0 |
| `placeObject(object, x, y, rot)` | puts an object 2 meters above the ground |
| `checkPosition(vehicle)` | moves a vehicle that stands on a building (below) |
| `abs(n)` | the number without its minus sign |

**`VehicleTech()` is not Overrun's function of that name.** Overrun's returns `"C"` or `"H"`.

## Techniques worth knowing

This section is for readers who already write scripts. All pieces are from `ovcStdlib.cs` (Dolf Kooz).

### 1. Move a new vehicle off a roof

A vehicle dropped at a random place can land on a building or on another vehicle. Some seconds after the drop,
`checkPosition()` compares its height with the ground. If it is more than 10 meters up, it is moved aside and checked
again:

```
   if ( %z-10 > %zTerrain )
    {
     %x = %x + RandomInt (-150, 150);
     %y = %y + RandomInt (-150, 150);

     setPosition (%this, %x, %y, %z);
     schedule ("checkPosition (" @ %this @ ");", 4);
    }
```

It does not notice a vehicle *inside* a building.

### 2. Win by distance, not by a trigger

`checkConvoyArrive()` walks through the convoy group, measures each living vehicle's distance to the end nav point, and
schedules itself again only while the convoy is still on its way:

```
  if ( %closeEnough == false ) 
    {
     schedule ("checkConvoyArrive();", $OVendPointScheduleTime );
    }
   else
    {
     humansWin();
    }
```

The author's comment warns that a small radius can be missed between two checks. Here 200 meters are checked every 10
seconds.

### 3. Pick one of several numbered globals

The number is pasted into the text, so the scheduled line names the right global:

```
   %i = RandomInt (1, $maxConvoyPaths );
  schedule ("$actualTransportPath = $transportPath" @ %i @ ";", 1);
```

(Comments are left out here.) This is from `chooseTransportPath()`.

### 4. Give AI new orders again and again

An AI whose target is gone, or whose target left the game, can stand still. `newAIOrder()` walks through the attackers
every 30 seconds and gives each a new target. The library's comment on `$AIOrderTime` gives the reason: "if they are
attacking a player, and the player leaves the game, they won't just stop".

## Known problems

### Stated by the author

- **AI can end up inside buildings.** Dolf Kooz: "I found they can still get placed inside of buildings."

### Visible in the code: servers and players

- **The distance report can hang the server.** It happens when the report falls into the 5 seconds in which the first
  convoy vehicle, usually the lead, is a wreck. The report then runs in a loop without end. A mended loop is below.
- **On a second convoy map, leaving the start pad may not stop the countdown.** The library never sets its count of
  vehicles on the pad back to 0.
- **Leaving the pad in the last second is too late.** "Convoy Start aborted." is shown, and the game starts anyway.
- **The scoreboard does not count the convoy.** "Convoy Destroyed" and "Convoy Remaining" read numbers that nothing
  sets.
- **"Total Kills" stays at 0 for the yellow team.** Destroyed attackers are counted for the other team.
- **Too many attackers can come.** The library does not count those that are still on their way. An attacker destroyed
  while others are due makes it order the missing ones a second time. With many players this can add up.
- **Later there is one attacker fewer** than the settings say, because the library counts one too many.
- **Do not mix it with other modes in one map cycle.** Its `getKills()` and `getTeamKills()` stay in effect on later
  maps. A stock deathmatch map after it then shows kills that are not counted.

<details>
<summary>Evidence and details</summary>

- **The hang.** `reportConvoyDistance()`, 1239-1250, looks for the first living convoy vehicle, but takes the next one
  nowhere. A wreck is deleted 5 seconds after its destruction (257); the report comes every 45 seconds.
- **The pad.** `$OVstarters` is raised in `onEnter` and lowered in `onLeave`, but not once the game is under way, and no
  line sets it to 0. Overrun's library has that line.
- **The last second.** `decrementCountdown()` looks at `$OVmode` only when it schedules itself again, not when the count
  reaches 0.
- **The scoreboard.** `$convoyVehiclesDestroyed` and `$NUMBER_OF_CONVOY` are set by an older map of the same author,
  `convoy.cs`, from which the scoreboard code comes. The two functions also read `%player`, which is not among their
  arguments.
- **Total Kills.** `vehicle::onDestroyed()` raises `$yellowKills` only for a destroyed blue vehicle, but the attackers
  are red and every player is made yellow.
- **Mixed cycles.** `getKills` and `getTeamKills` are commands of the game, and a script function of the same name hides
  the command on every later map [R]. The stock scoreboard calls both by name [S, `DMstdLib.cs`], but nothing on a stock
  map raises `%player.numKills`. The shipped server file lists convoy maps only.
- **Too many.** `checkAICount()` schedules one `NewAI()` every 5 seconds for the whole shortfall, but `countAI()` sees
  only vehicles already in the group. With 8 players the first 19 take 90 seconds to arrive. Each AI destroyed in that
  time starts another count, 7 seconds later. Nothing caps the total.
- **One fewer.** `countAI()` starts at 1 and adds 1 for every vehicle found. It is right only when there is none.

</details>

### A mended distance report

To mend the hang, take the next vehicle at the end of each round, as `checkConvoyArrive()` does. In
`reportConvoyDistance()` the loop then reads:

```
   while (  %veh != 0 )
     {
       if ( isGroupDestroyed ( %veh ) != true )
        {
          %obj1 = getObjectId( %veh ); 
          %obj2 = getObjectId( $endNav );

          %dist = getDistance( %obj1, %obj2 );
          break;
        }
       %veh = getNextObject ("MissionGroup/Convoy" , %veh);
     }
```

Only the line before the last bracket is new. **This is a proposal written for this page. It was not run.**

### Visible in the code: maps

- **The title in the rules is not the map's file name.** `OVC_Avalanche` and `OVC_siberia` both call themselves
  "DM_Avalanche".

### Visible in the code: for scripters

- **The lead is lifted 20 meters at every change of speed,** whether it is stuck or not.
- **The attackers' new orders do not stop near the end** as they are meant to.
- **In a hosted game, a mission that you end early leaves its timers running** into the next map.

<details>
<summary>Evidence and details</summary>

- **The lift.** `changeConvoySpeed()` stores the lead's position and calls `checkLeadStuck()` at once. That function
  compares the stored position with the present one, finds them equal and raises the lead (1418-1424, 1476-1489).
- **The orders.** `convoyNearEndNav()` measures only convoy vehicles for which `isGroupDestroyed()` is true, the wrecks
  (1388).
- **The timers.** The library clears them with `flushConsoleScheduler()` when the game is won or lost. A hosted game
  keeps pending timers over a map change; a dedicated server drops them [S; R].
- **Titles.** The others: `ovconvoy` "OV_Convoy", `ovc_City_on_the_Edge` "DM_City_On_The_Edge", `OVC_Fog` "OCV_Fog",
  `OVC_Terran_Conquest` "OCV_Battlefield_Earth", `OVC_Cybrid_Setback` "Cybrid Setback".

</details>

## Credits and sources

**The library:** Dolf Kooz ("dolf" in the file, "dkooz" on the forum), of the Shadow Dragons Squad.

**Taken from Overrun:** the start pad, the countdown, the drops and the vehicle tables. The file says "from pinchsions
ovstdlib, shamelessly stolen". Overrun is by Orogogus, [OF] Pincushion and SDS Dolf Kooz.

**The maps:** Dolf Kooz, Chupie Doll & Youth in Asia, {TARGET}, as listed under [The files](#the-files).

<details>
<summary>Evidence and details</summary>

- Read for this document: every file of `OverRunConvoy.zip`; `convoy.cs` (Dolf Kooz) from `convoy.zip`; the thread "Over
  Run Convoy update" of the tJY Community Forums, 04-30 to 05-16-2000, opened by dkooz.
- In the thread the author says: "the concept of the library and a good portion of the code in the library came from the
  over run maps by Pin."
- `convoy.cs`, dated Dec 21, 1999 in its zip, is an earlier map: yellow players protect a convoy against blue players.
- The scoring code goes back to the stock map `WAR_Martian_Standoff`; the comment says "swiped from martian war
  standoff".
- Compared with: `OVStdLib.cs` 3.5, and the page [OVERRUN.md](OVERRUN.md).
- Stock scripts: `multiplayerStdLib.cs`, `DMstdLib.cs`, `missionStdLib.cs`.

</details>

## How we know

Everything here was read in the scripts and the `.mis` files. It is not a report of play. A few statements in the folded
blocks carry a tag:

| Tag | Known from |
|---|---|
| none, or [C] | the mod's own files, or other community files |
| [S] | the scripts that came with the game |
| [R] | behaviour of the game seen in a run |
| [E] | reading the game's program |

What is marked [R] and [E] is taken from the general scripting documents, not from a run of Overrun Convoy.
