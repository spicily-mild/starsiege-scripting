# Occupation

Occupation is a team game mode for Starsiege multiplayer: Red against Blue, with one fort in the middle. The fort
holds one vehicle at a time. Its turrets fight for the team of whoever is inside. The rules text of the maps says
that Temujin made them.

With this page you can run the three known maps on a server, change their points and make another map of the kind.
**The maps are not included:** [The files](#the-files) says which downloads hold them.

There is no library. The whole mode is written inside each map's script. This page describes the scripts of August
2001 unless it says otherwise. All of it was read in the files. **It was not checked in a running game.**

## Before you start

- To make a map you need the game's mission editor, which places the objects, and a text editor.
- **Before you build on a map, make the repairs** under [Known problems](#known-problems). They are short.
- Two related modes: in [`KING_OF_THE_HILL.md`](KING_OF_THE_HILL.md) one player holds a throne, in [`CAPTURE_AND_HOLD.md`](CAPTURE_AND_HOLD.md) a team holds bases.

### Words and contents

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| fort, occupier | the building in the middle, and the player whose vehicle holds it |
| trigger | an area that tells the script when a vehicle enters, stays in or leaves it |
| contact rate | a setting of a trigger: the seconds between two reports about a vehicle that stays inside |
| script class | a word set on an object in the editor. It decides which function answers for it |
| short name | the name that the game shows for an object, set in the editor |
| global | a variable that starts with `$`. Every script can see it |
| stock | as it came with the game |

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

## What it does

### Taking and losing the fort

1. A vehicle enters the empty fort. Everyone reads `<player> has occupied the Delta Construct!`, with the name
   of that map's fort.
2. The fort's five turrets join that player's team and are switched on.
3. The fort closes: the bridges tilt away, or the building rises.
4. Any other vehicle that enters is thrown out again. **This includes the occupier's own team.**
5. Two seconds after the occupier leaves or is destroyed, everyone reads that the fort is unoccupied, and it opens.
6. Two seconds after that, the turrets become neutral and are switched off.

The rules text in the game calls the turrets indestructible: "Therefore, destroy the Occupier of the Construct!"

<details>
<summary>Evidence and details</summary>

- The functions are `Fortify::trigger::OnEnter()`, `OnLeave()`, `neutralizefort()`, `giveTurretsToThisGuy()` and
  `makeTurretsNeutral()` [C].
- During the two seconds after a leave or a death the fort still counts as held. Whoever enters then is thrown out,
  and destroying the vehicle that has just left still counts as destroying the occupier.
- The turrets are neutral in the `.mis`, but no script line switches them off before the fort has been held once.

</details>

### Points

| What happens | Player | Team |
|---|---|---|
| holding the fort, at each report of the trigger (every 30 seconds) | +2 | +2 |
| destroying the occupier | +7 | +7 |
| destroying any other enemy vehicle | +3 | +3 |
| a kill by one of the fort's turrets | nobody | +3 |
| being destroyed | -2 | -2 |

**No score ends the game.** The maps set no limit of their own, so the server's time and kill limits decide.

The scoreboard has three columns of its own. "Occ. Kills" counts destroyed occupiers, "Occ. Points" the points for
holding, and "Turret Kills" (teams only) the kills by the fort. In the teams' table "Kills" leaves out the occupiers.

<details>
<summary>Evidence and details</summary>

- The sums are in `getPlayerScore()` and `getTeamScore()`, the columns in `initScoreBoard()` [C].
- Whether the first report comes at the moment of entering or 30 seconds later is not known.
- The comment beside `$occKillPoints` says that the 7 points are added to `$killPoints`. The code does not do so:
  `getAdjKills()` takes occupier kills out of the ordinary kills. The rules text says 7 too.
- The script does not ask for the team of whoever destroys the occupier, so a team mate gets the 7 points too. The
  game itself takes a kill off for a team mate's vehicle [E, 1.004]. By this script's sums that leaves the player
  1 point up. The stock punishment for a team kill follows.
- A turret's kill is known by its short name: `getHUDName(%destroyer) == "Delta Construct"`.

</details>

### What happens to a player who ...

There are no rounds. The game goes on until the server changes the map.

| The player ... | What the scripts do |
|---|---|
| is destroyed in the fort | the fort is empty 2 seconds later |
| joins late | nothing special: they start with no points and can enter the fort if it is empty |
| leaves the server | their vehicle is destroyed, so the fort is empty 2 seconds later. The team keeps the points for holding |
| goes back to the vehicle bay | the same: the old vehicle is destroyed |
| presses Esc and stays in the wait room | their vehicle stays in the fort, and so does the hold on it |
| changes team | their points for holding go with them. For occupier kills see [Known problems](#known-problems) |

<details>
<summary>Evidence and details</summary>

- A leave destroys the vehicle, and `vehicle::onDestroyed()` runs [R, 1.003r and 1.000]. Going back to the vehicle
  bay does the same [E, 1.004].
- After Esc the vehicle stays in the world [R, 1.000 server, 1.003r client]. Nothing in the maps ends the hold then.
- An occupier who leaves or goes to the vehicle bay may count as destroyed by the last enemy who hit them [E, 1.004].
- The change of team is handled in `vehicle::onAdd()`, at the next drop.

</details>

### The three maps

| Map | The fort closes by | What else is on the map |
|---|---|---|
| `OCC_Alpha_Construct` | rising 50 meters and turning, with the occupier on it | a Zen pad and a jump at each base; two gates that repair and reload at once |
| `OCC_Delta_Construct` | tilting four bridges up | flames and posts that move a vehicle elsewhere; repair, ammo and Zen pads |
| `OCC_Omega_Construct` | standing four bridges on end and sinking them | four beams that do heavy damage; repair, ammo and Zen pads |

A Zen pad repairs and reloads a vehicle that is powered down on it.

**In Delta, scanning moves you.** Four posts stand on the fort. A vehicle that scans one glides out past the raised
bridge on that side in one second. So the occupier can leave while the bridges are up.

## The files

The maps are not included with this document. `Tems_OCC.zip` holds all six files:

| File | What it is | Where it goes |
|---|---|---|
| `OCC_Alpha_Construct.cs` and `.mis` | a map on the stock terrain of `CTF_Balance_of_Power` | `multiplayer\` |
| `OCC_Delta_Construct.cs` and `.mis` | a map on the stock terrain of `DM_Bloody_Brunch` | `multiplayer\` |
| `OCC_Omega_Construct.cs` and `.mis` | a map on the stock terrain of `CTF_Circular_Logic` | `multiplayer\` |

There is no readme, server file or client script. **The heads of the scripts name other people and other files.** They
are left from the stock maps that the scripts were made from.

The scripts carry no version number. An older set is in `occ_maps.zip`. **Take the later one, from `Tems_OCC.zip`.**
Its scripts set the players' points back at a map's start. Its repair pads work faster, and its ammo pads are ready
again sooner.

<details>
<summary>Evidence and details</summary>

- The heads give the names of the three stock maps and "Chupie Doll & Youth in Asia" ("Cupie Doll" in Omega) [C]. The
  rules text of each map says "This map was made by Temujin."
- The map collection `sshmaps.zip` has the same six files.
- sha256 (a number that tells you whether you have the same file):

```
09468761616ab98cf6539db5d117f4ec698a375c1b77aa98eb83e52efc219726  OCC_Alpha_Construct.cs
585f1839b042bd357058fe4b13ddd58db020965af5396f1c62034c73e0aa959b  OCC_Delta_Construct.cs
1138dac67e089f4bc01a2a66865fe5028467a7d2e7df2d9151491aa51001c6e1  OCC_Omega_Construct.cs
de0f22be8e22ac929cae552e764c2e4f3862fcbb92d67a190e4e6072decfa1d7  OCC_Alpha_Construct.mis
5cb5043f695c83bc97ff6d9e9303613f81619aac2e8f549dc9102bf829ce70c9  OCC_Delta_Construct.mis
683f21a605fff18e4f6f8f5e35c5c0567834596b9d0717a36c4bcf22e14ac458  OCC_Omega_Construct.mis
```

- Both sets call `initGlobalVars()` in `onMissionStart()`. Only the later one defines it. In the older set the call
  finds nothing, or a function that an earlier map left behind.
- Dates in the zips: the older set December 2000 to February 2001, the later scripts 4 August 2001. Alpha's `.mis` is
  the same in both.
- The older scripts set `$padWaitTime` to 30 and leave the repair rate at the stock 200.

</details>

## Installing and running

1. Put the `.cs` and the `.mis` of each map into the `multiplayer` folder of the game.
2. Host a game with one of the maps, or name it in the file of a dedicated server.
3. **Make it a team game with Red and Blue.** Without teams the mode has no sides, and the board has no fort columns.

For a dedicated server, copy a server file that came with the game and set these lines in it. The example was made
for this page:

```
$MissionCycling::Stage0 = "OCC_Alpha_Construct";
$server::Mission = $MissionCycling::Stage0;

$server::TeamPlay = true;
$server::AllowTeamRed = true;
$server::AllowTeamBlue = true;
$server::AllowTeamYellow = false;
$server::AllowTeamPurple = false;
```

How to start the server is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

**Players do not need the map files.** The terrain comes with the game, so only the server needs them. More is in
[`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".

**The maps write no log of their own.** If your server file names a log in `$missionLogFile`, the stock scripts write
a line for each kill. It has both players' names and connection addresses.

<details>
<summary>Evidence and details</summary>

- The maps set the team options in `setDefaultMissionOptions()`. That function counts only for a game made on the
  Create Game screen [E, 1.000 and 1.004]. It sets `$server::TeamPlay = false` and allows team play only.
- The kill line comes from `vehicle::onDestroyedLog()`, which the maps call [S]. Joining is not logged, because the
  maps replace the stock `player::onAdd()`.

</details>

## Making a map for it

**Start from a copy of `OCC_Alpha_Construct`.** Its fort is one building, moved by a short loop. The other two have
long lists of positions for four bridges. Keep the terrain, or take another stock one: then players still need no
files.

### What the `.mis` must hold

| Object | Name and settings | Notes |
|---|---|---|
| a group | `Construct`, directly in `MissionGroup` | the script finds the turrets by this path |
| five turrets in that group | `T1` to `T5`, no team | the script gives them a team |
| the turrets' short name | the same on all five, such as `Alpha Construct` | the script knows a turret's kill by it |
| the fort building | `Base`, in the same group | only if the script moves it |
| a trigger over the fort's inside | script class `Fortify`, contact rate 30 | the points come at each report |
| drop points for two teams | `DropPointGroup2` and `DropPointGroup3` | group 2 is at Blue's base, 3 at Red's, in all three maps |
| pads | triggers with a stock script class, such as `BlueZen` and `RedZen` | optional |

**The contact rate is the clock of the mode.** With another number in that field, the 2 points come at another pace.
The rules text would still say 30 seconds.

<details>
<summary>Evidence and details</summary>

- In Omega the group is called `CenterStructures`, in the `.mis` and in every path of the script.
- The size of the `Fortify` trigger, in meters: Alpha 48 by 48 and 120 high (the occupier rises inside it), Delta 87
  by 87 and 10 high, Omega 61 each way. Its contact rate is 30 in all three.
- To list the objects of a map file, use `tools/mis_tree.py`. It shows the place, box and script class of a trigger,
  but not its contact rate.

</details>

### The steps

**First copy the map's ground file (`.ted.vol`) to a safe place outside the game folder.** The mission editor can write
it anew when it saves, and then you cannot join other players on that ground. Put your copy back after you have saved.

1. Copy `OCC_Alpha_Construct.cs` and `.mis` under your map's name. Both files need the same name.
2. In the mission editor, move or build the fort, the turrets, the bases and the drop points as in the table above.
3. Put the `Fortify` trigger over the inside of the fort. Let it react to players and vehicles, not to projectiles.
4. Give the five turrets a short name of your own.
5. Write down the middle of your fort, X and Y.
6. In the `.cs`, change `$missionName` to the name of your map.
7. Replace `-8350` and `150` with your fort's X and Y in `rejectvehicle()` and `moveBase()`. In `raiseBase()` write
   `%diffX = %startX - (X);` and `%diffY = %startY - (Y);`. **The first of them has a plus in the copy.**
8. Replace the heights with those of your fort: `90` and `85` in `raiseBase()`, `140` in `lowerBase()`. The loop
   raises the fort from 90 to 140 and holds the vehicle 85 meters above it. For another rise than 50 meters change
   the `2.5` in both functions too: it is the rise divided by 20.
9. Replace `Alpha Construct` in the messages and in `vehicle::onDestroyed()`. There it must equal the short name.
10. Set `$server::HudMapViewOffsetX` and `$server::HudMapViewOffsetY` to the middle of your map. They move the map
    view.
11. Rewrite the rules in `setRules()`. Alpha's still say "Delta Construct".
12. Remove `BlueLeap`, `RedLeap` and `FastHeal`, with their triggers, or change their places.
13. Make the [repairs](#three-repairs).

**If your fort does not move,** take out two lines: `schedule("raiseBase("@%object@");", 0.25);` in
`Fortify::trigger::OnEnter()`, and `lowerBase();` in `neutralizefort()`.

## Settings

All settings stand near the top of each map's `.cs`. They have the same values in all three maps. **Keep them below
the two `exec` lines.** Above them, the stock libraries would set most of them back.

| Global | Value | Meaning |
|---|---|---|
| `$killPoints` | 3 | points for an ordinary kill |
| `$deathPoints` | 2 | points lost when destroyed |
| `$occPoints` | 2 | points at each report from the fort, every 30 seconds |
| `$occKillPoints` | 7 | points for destroying the occupier, in place of `$killPoints` |
| `$redHealRate`, `$blueHealRate` and the other two colours | 750 | repair at the plain repair pads (Delta and Omega have them). Stock: 200 |
| `$padWaitTime` | 15 | seconds until an ammo pad is ready again. Stock: 40 |
| `$zenWaitTime` | 60 | seconds until a Zen pad is ready again. Stock: 70 |

**Two numbers are not settings:** the 3 points for a turret's kill stand in `vehicle::onDestroyed()`, and the 30
seconds in the trigger.

## How it hooks into the game

**A map of this kind defines these functions itself.** They replace those of the stock `DMstdLib.cs`, because the
map's script is loaded last. Put your own additions inside them. Do not write a second function of the same name.

| Function | What the map does in it |
|---|---|
| `player::onAdd()` | says the welcome text |
| `vehicle::onAdd()` | moves a player's points at a change of team |
| `vehicle::onDestroyed()` | empties the fort, counts occupier and turret kills, then does the stock work |
| `onMissionStart()`, `onMissionLoad()` | sets all totals to 0 and starts the planet's sounds; sets the music |
| `initScoreBoard()`, `getPlayerScore()`, `getTeamScore()` | the scoreboard |
| `setRules()` | the rules text |

**What of the stock game is lost:** the stock welcome text and the log line for joining. Death messages, the kill
line in the log and the punishment for team kills are kept, because the maps copied those lines.

## Techniques worth knowing

### A trigger as a clock

The points for holding need no timer. The trigger's contact rate is 30 seconds, so the game itself calls the function
at that pace. From `Fortify::trigger::OnContact()` in `OCC_Alpha_Construct.cs` (Temujin):

```
	if( %object != $fortowner ) return 0; // shouldn't happen, but just in case
	%player.occPoints = %player.occPoints + $occPoints;
```

### Putting a vehicle back out on its own side

The new place is in the same direction from the middle, but farther out. From `rejectvehicle()` in
`OCC_Alpha_Construct.cs` (Temujin), shortened where marked:

```
      %chx = -8350 - getPosition(%object,x);
      // ... the same for y
	%x = -8350 - 2 * %chx;
	// ...
      %z = getPosition(%object,z) + 5;
```

The `2` means twice as far from the middle. Delta has `3`. **Look at the ground there:** the new height is the old one
plus 5 meters, whatever stands at the new place.

## Known problems

All were read in the code of the three maps. The author states none of them.

**What a player meets:**

- **An occupier who leaves and comes back within 2 seconds loses the fort while standing in it.** The fort opens, the
  turrets go off, and the points stop. They must drive out and in again to take it.
- **A player who takes the fort within 2 seconds after it was called unoccupied loses its turrets.** The turrets go
  neutral and off while the new occupier is inside.
- Occupier kills do not follow a player who changes to Red. Blue's total keeps them, and counts them twice if the
  player comes back to Blue.

**What a map maker meets:**

- The script does not check that what entered the fort is a player's vehicle. In your own map, keep the `Fortify`
  trigger from reacting to projectiles.

<details>
<summary>Evidence and details</summary>

- **Coming back within 2 seconds.** `OnLeave()` plans `neutralizefort()` for 2 seconds later. That function asks only
  whether `$fortowner` is empty, not whether the occupier is back inside. `OnContact()` then returns early, because
  the vehicle is no longer `$fortowner`. The next vehicle that enters becomes the occupier, and the first is not
  thrown out.
- **The turrets of the next occupier.** `neutralizefort()` empties `$fortowner` and plans `makeTurretsNeutral()` for
  2 seconds later. That function does not look at `$fortowner` at all.
- **Occupier kills.** In the branch for Red, `vehicle::onAdd()` writes `$red_occKills` and `$blue_occKills`. All
  other lines read `$redoccKills` and `$blueoccKills`.
- **Projectiles.** The `Fortify` trigger of Omega has one more collision kind ticked in its `.mis` than those of
  Alpha and Delta. By comparison with the pads it is probably the one for projectiles. Whether a shot can take the
  empty fort in Omega is not known.

</details>

### Three repairs

These are suggestions made for this page. **They are in none of the maps and were not run.**

**1. The occupier who comes back.** Give each entry a number, and let the planned call end when the number has
changed.

1. In `Fortify::trigger::OnEnter()`, add the line `$fortVisit++;` above `$fortowner = %object;`.
2. In `OnLeave()` and in `vehicle::onDestroyed()`, replace the call with the first line below.
3. Change the start of `neutralizefort()` to the lines after it.

```
schedule("neutralizefort(" @ $fortVisit @ ");", 2);

function neutralizefort(%visit)
{
	if(%visit != $fortVisit) return 0;
```

**2. The turrets of the next occupier.** Make `if($fortowner != "") return 0;` the first line inside
`makeTurretsNeutral()`.

**3. The kills of a player who changes to Red.** In `vehicle::onAdd()`, write `$redoccKills` for `$red_occKills`, and
`$blueoccKills` for `$blue_occKills`.

## Credits and sources

The three maps are by Temujin, by their own rules text. The mode has no other known author. The heads name "Chupie
Doll & Youth in Asia", as the stock maps do that the scripts started from.

Read for this page: all files of `Tems_OCC.zip` and `occ_maps.zip`, and the stock `DMstdLib.cs`,
`multiplayerStdLib.cs`, `missionStdLib.cs` and `CTFstdLib.cs`.

## How we know

The maps were read, not run. Facts about the game itself come from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md), with its tags. The tags
in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script; here the maps' own files. No tag means the same |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

1.003r is the community's 1.003 build of 2021.
