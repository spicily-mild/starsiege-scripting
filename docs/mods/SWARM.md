# Swarm

Swarm is a game of tag for Starsiege multiplayer. One player is IT and glows purple, and everyone else hunts them.
Whoever destroys IT becomes the next IT. The first player to reach 150 points wins.

The mode is a script that maps share, in two forms: `SwarmStdLib.cs`, and `movingSwarmStdLib.cs` with a centre that
moves. Neither names an author. The seven maps that come with them are by `NTDF-Vyper[Squad Leader]`. Much of the code
is older, from a Swarm map by Dynamix.

With this page you can run Swarm on a server, change its settings and make a map for it. No version number is known.
All of it was read in the files. **It was not checked in a running game.**

## Before you start

- Only the server needs the library.
- **The mod's files are not included here.** [The files](#the-files) names the download that holds them.
- As shipped, the library writes test messages into every player's chat, and the moving form has a fault that places its
  centre wrongly. Read [Known problems](#known-problems) before you run it.

### Words and contents

**Words used on this page**

| Word | Meaning |
|---|---|
| IT | the player everyone hunts |
| sack, snuff, choke | a sack is destroying IT; a snuff is a kill by IT; the player IT destroyed has choked |
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that maps share: here the whole game mode |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| callback | a function that the game calls when something happens, such as `player::onAdd()` when a player joins |
| player ID, vehicle ID | the numbers the game gives to a player and to their vehicle |
| trigger | an area that tells the script when a vehicle enters it |
| script class | a word set on an object in the `.mis`. It decides which function answers for it |
| nav marker | a point on the map to navigate by |
| drop point | the place where a vehicle enters the map |
| dedicated server | a server started on its own, with nobody playing on it |
| stock | as it came with the game |

**On this page**

1. [What it does](#what-it-does)
2. [The files](#the-files)
3. [Installing and running](#installing-and-running)
4. [Making a map for it](#making-a-map-for-it)
5. [Settings](#settings)
6. [How it hooks into the game](#how-it-hooks-into-the-game)
7. [Techniques worth knowing](#techniques-worth-knowing)
8. [Known problems](#known-problems)
9. [Credits and sources](#credits-and-sources)
10. [How we know](#how-we-know)

You can skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## What it does

### Who is IT

1. When nobody is IT, the next vehicle to enter the map makes its player IT.
2. Whoever destroys IT is the new IT.
3. If IT leaves the server or destroys themselves, the player with the highest score becomes IT.

IT is on the purple team, and all others are on blue. Hunters may destroy each other, but that scores nothing.

With only one player on the server, nothing is scored and that player stays IT.

<details>
<summary>Evidence and details</summary>

- All of "What it does" is [C], from `SwarmStdLib.cs`, unless a line names the moving form.
- `vehicle::onAdd()` sets the team of every vehicle to blue, whatever team its player chose.
- `setVehicleSpecialIdentity()` makes the purple glow.
- `getHighScorePlayerNum()` starts at 0 and accepts a score equal to the best so far. In a tie the later player in the
  list wins. A player with a score below 0 is never chosen.
- When IT destroys themselves, the search leaves nobody out, so IT can be chosen again.
- A player who becomes IT by entering the map is told so alone. When IT changes in another way, everyone is told.
- A player who leaves has their vehicle destroyed, and its last attacker counts as the destroyer
  [R, 1.003r and 1.000]. So IT gets a snuff when a hunter whom IT was the last to hit leaves the server.

</details>

### Points

The value of a kill depends on how many players are on the server:

| Players | Snuff (IT's kill) | Sack (IT is destroyed) | Choke (destroyed by IT) |
|---|---|---|---|
| 1 or 2 | 2 | 1 | 0 |
| 3 | 3 | 1 | 0 |
| 4 | 4 | 2 | -1 |
| 5 | 6 | 3 | -2 |
| 6 | 8 | 4 | -2 |
| 7 or more | 10 | 4 | -2 |

**A change in the number of players changes everyone's score.** The script counts kills, and multiplies them by the
values of the moment. Ten snuffs are worth 20 points with two players, and 100 points with seven.

**The rules screen gives -4 for a choke with seven or more players.** The code takes 2.

<details>
<summary>Evidence and details</summary>

- The values are set in `setKillValues()`: at the start of the mission, and when a player joins or leaves. After a leave
  they still count the player who left: see [Known problems](#in-both-forms).
- The score is worked out in `getPlayerScore()`.
- Dynamix's readme for its own Swarm map also gives -4, and the code of that map also takes 2 [S, pre-release].

</details>

### Winning

At 150 points a message box announces the winner to everyone. The mission ends 10 seconds later. The script looks for a
winner only when a kill is scored, not when a join changes the scores.

### Repair and reload pads

| Who | What a pad does |
|---|---|
| IT | repairs or reloads the vehicle at once, with no need to shut down. The pad then needs time |
| anyone | repairs or reloads while the vehicle is shut down on the pad |

The waiting time for IT is 35 seconds with one player, 30 with two, 25 with three, and 20 with four or more. All repair
pads share one timer, and all reload pads share another. A player who becomes IT by destroying IT finds both ready.

The moving form has one more kind of pad, `healammo`, which does both jobs.

<details>
<summary>Evidence and details</summary>

- The functions are `heal::trigger::onEnter()` and `heal::trigger::onContact()`, and the same two for `reload`.
- While shut down: a repair of 200 at each contact, and a reload of 100. `healammo` repairs 300. Stock gives 120 and
  10 [S, `missionStdLib.cs`].
- The moving form keeps `heal` and `reload` as well. Its one map uses only `healammo`.

</details>

### The boundary

IT must stay near the centre of the map. The script measures the distance every 10 seconds. For the hunters there is
no boundary.

| IT's distance from the centre | What happens |
|---|---|
| less than `$warningDistance` | nothing |
| from there to the boundary | a warning sound. The sixth check like this destroys IT |
| at the boundary or past it | IT is destroyed |

The boundary is `$warningDistance` plus `$warningBuffer`. A player destroyed this way loses all their snuffs and sacks,
but keeps their chokes.

If another player had hit the runaway before, the last one to do so gets the sack and becomes IT.

<details>
<summary>Evidence and details</summary>

- The function is `boundryCheck()` (its spelling). It destroys IT with `damageObject(%itVehicle, 50000 );`.
- A vehicle destroyed by `damageObject()` counts as the kill of its last attacker, and `vehicle::onDestroyed()` runs
  inside the command [R, 1.000]. So the points are given first, and the runaway's are erased afterwards.
- The sixth check sets the distance to 2000. If your own boundary lies farther out than that, it destroys nobody.
- With no attacker, the vehicle is its own destroyer. Then the player with the highest score becomes IT. If that is the
  runaway, nobody is IT until the next vehicle enters.
- With only one player on the server the runaway is destroyed too, and becomes IT again at the next drop.
- What the check measures while IT has no vehicle on the map is not known.

</details>

### Where players drop

The map has one drop point, and the script moves it. After each vehicle that enters, it looks for a random new place:

- within `$dropRadius` of the centre
- at least half of `$dropRadius` away from the vehicle that has just entered
- not within 120 metres of certain objects of the map

If a place fails a test, the script tries another 0.05 seconds later.

In `movingSwarmStdLib.cs` the centre itself moves too, each time a vehicle enters. The pad and a beam of light move with
it. See [Known problems](#the-moving-centre) for what really happens there.

<details>
<summary>Evidence and details</summary>

- The chain is `getDropCoord()`, `measureNewDist()`, `checkCenter()`, `checkSpawn()`, `CheckForObjects()`.
- `CheckForObjects()` tests only the object IDs 8195 to 8249. Objects with a higher ID are not looked at.
- The new place is 100 metres above the ground.

</details>

### The scoreboard

It shows Score, IT (`Yes` or `No`), Snuffs, Sacks and Ping. The library also names a Chokes column, but Ping takes its
place.

## The files

All files are in one download, `swarm scripts and maps.zip`. They are not included with this page. The zip has no readme
and no server file.

| File | What it is | Where it goes |
|---|---|---|
| `SwarmStdLib.cs` | the library, with a fixed centre | `multiplayer\`, on the server |
| `movingSwarmStdLib.cs` | the library with a moving centre | the same |
| seven maps, `SWARM ...` | a `.cs` and a `.mis` each | the same |

| Map | Library | Terrain it uses |
|---|---|---|
| `SWARM arena` | `SwarmStdLib.cs` | campaign, `CA1` |
| `SWARM Frozen Spires` | `SwarmStdLib.cs` | campaign, `HE3` |
| `SWARM Kick the Can` | `SwarmStdLib.cs` | campaign, `cin_HB3` |
| `SWARM Mai Lay Dan` | `SwarmStdLib.cs` | `DM_Heavens_Peak` |
| `SWARM Red Cauldron` | `SwarmStdLib.cs` | campaign, `HA0` |
| `SWARM Titan Monument` | `SwarmStdLib.cs` | `DM_Cold_Titan_Night` |
| `SWARM Titan Run` | `movingSwarmStdLib.cs` | campaign, `cin_HE` |

**Every map also loads `remotefunctions.cs`, and no copy of that file is known.** The library and the maps call no
function that would have to come from it. What it held is not known.

<details>
<summary>Evidence and details</summary>

The sha256 is a number that tells you whether you have the same file:

```
7a3b2990e1661eeae65ee428a66188858f62e8ba64035f27e97c7494a456bc8b  SwarmStdLib.cs
becee525776e68b8bd23287c8f8a95e455bad42db20c6e2a19d44662d60747a0  movingSwarmStdLib.cs
```

- Inside the zip all files are dated 11 October 2000. That may be the day of packing.
- "Where it goes" follows from what the files are; no readme says it.
- The only function the library calls that is neither its own nor a command of the game is `missionLog()`, from stock
  `missionStdLib.cs`.

</details>

### How it relates to Dynamix's Swarm

Dynamix made a Swarm map in 1998, `SWARM_Mai_Lay_Dan`, with the whole game inside its script. No Swarm map came with
the finished game. The community library is that code, moved into a file of its own and extended.

**It is not the library `SWARMstdlib.cs` from Dynamix's beta of January 1999.** That one is another design. Mind the
names: they differ only in capital letters.

<details>
<summary>Evidence and details</summary>

- Dynamix's map is on its Players Council discs of October and November 1998, and on its ATR 2 discs [S, pre-release].
  It holds the same functions under the same names, such as `itKilledSelf()` and `boundryCheck()`.
- What the community form adds: the moved drop point, the boundary warning, and the destruction of a runaway IT.
  Dynamix's map only takes the runaway's points and part, beyond 2000 metres.
- It changed the teams: in Dynamix's map IT is red and the others are yellow.
- It changed the points to win from 50 to 150, and the waiting time of the pads from 30-70 to 20-35 seconds.
- The beta library keeps IT's vehicle in `$it` and takes its point values from the map
  (`SWARM_A_Flaming_Tradition.cs`).

</details>

## Installing and running

There is no readme. These steps come from the scripts and from how the game loads any map.

1. Copy both libraries and the maps you want into `multiplayer\` of the server.
2. Write a server file, or copy a stock one such as `Server_WAR.cs`.
3. Put these lines in it, **in place of** the lines it has for the same settings. The `Stage` lines are the list of
   maps:

   ```
   $server::TeamPlay = true;
   $server::TeamDamage = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = true;
   $MissionCycling::Stage0 = "SWARM Kick the Can";
   $MissionCycling::Stage1 = "SWARM Red Cauldron";
   $server::Mission = $MissionCycling::Stage0;
   ```

4. Remove the [test messages](#test-messages-in-the-chat) from the library: you will want that small change.
5. Start the server with that file.

**Why the server file?** The library sets the same team values, but that part of it runs only when you host from the
Create Game screen. On a dedicated server it does not.

`$server::TeamDamage` matters because all hunters are on one team. On version 1.004, team damage is off unless you set
it.

**Five of the seven maps use campaign terrain** ([The files](#the-files) lists them). Such maps can need a changed
`repath.cs` on the server. For that, and for starting a server, see [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), section 7.

<details>
<summary>Evidence and details</summary>

- The team values are those of `setDefaultMissionOptions()` in the library [C]. Only the Create Game screen calls that
  function [E, retail 1.000 and 1.004].
- With team damage off, damage between team-mates is cut to 1 percent. The setting exists from 1.003 on, and its default
  is off in 1.004 [E, 1.003 and 1.004].
- The `Stage` lines have the form of Dynamix's `server_SWARM.cs` [S, pre-release]. Community server files list map
  names with spaces in the same way: `Server_TDM_ALL.cs` has `"Rock Crusher"` [C].
- The server file as a whole is an example made for this page. It is in no file of the mod.

</details>

### What players need

The library has no client script and sends no remote commands. The zip does not say whether players need the map files.
As a general rule, on a terrain that came with the game they do not. All seven maps use such a terrain.

<details>
<summary>Evidence and details</summary>

- The general rule, from the readmes of other community maps [C], is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), section 7.

</details>

### Personal data in the log

**The library writes no log file of its own.** But if `$missionLogFile` is set in `autoexec.cs`, the stock script adds
the final scores to that file at the end of each mission, with the name and address of every player.

The stock lines for "joined the game" and "left the game" are missing on a Swarm map.

<details>
<summary>Evidence and details</summary>

- The final scores come from `logStandardMissionEnd()` in stock `missionStdLib.cs` [S]. The address is what
  `getConnection()` returns.
- The library has its own `player::onAddLog()` and `player::onRemoveLog()`, but nothing calls them [C].

</details>

## Making a map for it

1. Copy the `.cs` and `.mis` of a map that comes close, such as `SWARM Kick the Can`. Use a name that starts with
   `SWARM`.
2. In the mission editor, place the objects listed below.
3. In the `.cs`, set `$missionName` **above** the line that loads the library.
4. Set your values **below** that line.
5. Leave out the line `exec("remotefunctions.cs");`.
6. Do not define the callbacks that the library defines: see
   [How it hooks into the game](#how-it-hooks-into-the-game).

The tool `tools/cs_gen.py` can write such a map script for you: [`CS_GEN.md`](../CS_GEN.md), section 14. It does not make the `.mis`.

### What the map's `.cs` must do

This is `SWARM Kick the Can.cs` (`NTDF-Vyper[Squad Leader]`), without its comments:

```
$missionName = "SWARM Kick the Can";

exec("remotefunctions.cs");
exec("swarmStdLib.cs");

$winScore		= 150;
$dropRadius 		= 400;
$warningDistance	= 550;
$warningBuffer		= 250;

$server::HudMapViewOffsetX = -1202.57;
$server::HudMapViewOffsetY =  5492.61;
```

- **Name first.** The library writes the rules screen at the moment it is loaded, and uses `$missionName` for it.
- **Values last.** The library sets every value itself when it is loaded. A value set above the `exec` is lost.
- **The last two lines** place the overhead map. Give them the X and Y of your map's centre.

<details>
<summary>Evidence and details</summary>

- `SWARM arena.cs` and `SWARM Titan Run.cs` set `$missionName` below the `exec`. On a dedicated server their rules
  screens show the name of the map before, or none.
- The file is stored as `SwarmStdLib.cs` and the maps write `swarmStdLib.cs`. On Windows that is the same name.
- Stock `loadMission()` reads the two overhead map values once, just after the map's script [S, `stdlib.cs`].

</details>

### What the `.mis` must hold

The script finds these objects by name, so write the names exactly:

| Object | Name and place | Notes |
|---|---|---|
| nav marker | `MissionGroup\CenterPoint` | the centre for the boundary and the drops |
| marker | `MissionGroup\marker1` | the script moves it to try out new places |
| drop point | `MissionGroup\DropPointGroup1\DropPoint` | the script moves it. All seven maps have only this one |
| trigger on a repair pad | script class `Heal` | as many as you like |
| trigger on a reload pad | script class `Reload` | as many as you like |

The pad is two objects: the building or shape that players see, and the trigger that does the work. Without the trigger
the pad is only decoration.

For `movingSwarmStdLib.cs` the map also needs these, directly in `MissionGroup`:

| Name | What it is in `SWARM Titan Run.mis` |
|---|---|
| `healammo` | a trigger with the script class `healammo` |
| `beam` | the shape `fx_orbeam.DTS` |
| `fx1` | the shape `fx_cypodT.DTS` |
| `fx2`, `fx3`, `fx4` | the shape `cin_cydrop.DTS` |

<details>
<summary>Evidence and details</summary>

- Checked against the `.mis` files of all seven maps: each has the three named objects of the first table.
- The working triggers are 32 to 50 metres wide, the `healammo` trigger 50, all with "Is Sphere" on. A trigger ends at
  its box all the same, so they reach 16 to 25 metres from their middle, plus the vehicle's own size [E, 1.004].
- In `SWARM arena.mis` the box is 30 x 30 x 10. There "Is Sphere" cuts the corners and edges off: by the same reading
  the pad works only within about 10 metres of its middle (worked out, not run).
- The library writes the name `beam` as `Beam`; the map has `beam`.
- `SWARM Titan Run.mis` has no `Heal` or `Reload` trigger.
- A trigger from the `.mis` that `setPosition()` moves works at its new place [R, 1.004 and 1.000].

</details>

## Settings

Set these in the map's `.cs`, below the `exec`:

| Global | Default | Meaning |
|---|---|---|
| `$winScore` | 150 | points needed to win |
| `$dropRadius` | 300 (moving form: 400) | how far from the centre players drop, in metres |
| `$warningDistance` | 750 | from here on IT is warned |
| `$warningBuffer` | 250 | this much farther out, IT is destroyed |
| `$movingSphereSpeed` | 100 | moving form only: the most the centre moves at each drop |

**Keep `$warningDistance` larger than `$dropRadius`.** Otherwise a player can drop where IT is already being warned. In
all seven maps it is at least 150 more.

Two groups of globals look like settings but are not for you to change:

- `$snuffValue`, `$sackValue` and `$chokeValue` are set again at every join and leave.
- `$CenterPoint` and the other object names must stay as they are. Part of the code has the names written out.

To change the points of a kill you must edit `setKillValues()` in the library.

<details>
<summary>Evidence and details</summary>

Values in the maps:

| Map | `$dropRadius` | `$warningDistance` | `$warningBuffer` |
|---|---|---|---|
| `SWARM arena` | 300 | 750 | 150 |
| `SWARM Frozen Spires` | 300 | 550 | 200 |
| `SWARM Kick the Can` | 400 | 550 | 250 |
| `SWARM Mai Lay Dan` | 400 | 550 | 250 |
| `SWARM Red Cauldron` | 300 | 550 | 250 |
| `SWARM Titan Monument` | 300 | 600 | 200 |
| `SWARM Titan Run` | not set | not set | not set |

- `$winScore` is 150 in all seven.
- `boundryCheck()` and `playerKilledIt()` use the text `"MissionGroup/CenterPoint"`, not `$CenterPoint`.

</details>

## How it hooks into the game

The library defines the game's callbacks itself. **If your map defines one of them again, yours replaces the library's
whole function.** A map's own `onMissionStart()`, for example, would switch off the boundary. The library has no empty
functions for a map to fill in.

| Do not define in a map | What the library does there |
|---|---|
| `onMissionStart()` | clears the scores, starts the boundary check |
| `player::onAdd()` | sets the kill values, starts the player's counts, shows the rules in the chat |
| `player::onRemove()` | chooses a new IT, deletes the player's counts |
| `vehicle::onAdd()` | sets the team, chooses IT when there is none, moves the drop point |
| `vehicle::onDestroyed()` | all scoring |
| `initScoreboard()`, `setRules()` | the scoreboard and the rules screen |
| `setDefaultMissionOptions()` | the teams, for the Create Game screen |
| `heal::trigger::` and `reload::trigger::` functions | the pads |

**If you need one of them,** copy the library's function into your map, below the `exec`, and add your lines at its end.
In `vehicle::onDestroyed()`, add them at the top instead: it often returns before its end.

Your own triggers are safe: give them a script class the library does not use.

**What is missing compared with a stock deathmatch map:** the usual death messages, and the lines about joins, leaves
and kills in the server's log. The chat announces only sacks, snuffs, a new IT and a runaway.

<details>
<summary>Evidence and details</summary>

- Defined too, in the moving form: the two `healammo::trigger::` functions.
- The library loads neither `DMstdLib.cs` nor `multiplayerStdLib.cs`, so nothing from them is there.
- A line at the end of `vehicle::onDestroyed()` would run only when a hunter has destroyed another hunter. In all other
  cases an earlier `return` ends the function.
- Any vehicle is put on the blue team, one driven by the computer included. No map has such vehicles.

</details>

### Functions a map can use

| Function | What it gives |
|---|---|
| `getItNum()` | the player ID of IT, or `false` when nobody is IT |
| `getPlayerScore(%playerNum)` | a player's score now |
| `getPlayerSnuffs(%playerNum)`, `getPlayerSacks(%playerNum)`, `getPlayerChokes(%playerNum)` | the counts |
| `getHighScorePlayerNum(%playerNum)` | the player ID with the best score, leaving out the one you name |

## Techniques worth knowing

This section is for people who write scripts.

### Count events, work out the score

The library stores how often a thing happened, never the points. `getPlayerScore()` multiplies when it is asked:

```
return (getPlayerSnuffs(%a) * $snuffValue + getPlayerSacks(%a) * $sackValue - getPlayerChokes(%a) * $chokeValue);
```

Nothing has to be corrected when a value changes. The price is that old kills change their worth too. (`SwarmStdLib.cs`;
the same line is in Dynamix's map.)

### A key made from the player ID

The counts are kept with `dataStore()` under one object, 0. The player ID is part of the key:

```
dataStore(0, strcat(%playerNum, "snuff"), 0 );
```

When a player leaves, `cleanUp()` removes the keys with `dataRelease()`. When a player joins, `initStats()` sets them to
0. So a later player with the same ID does not inherit them.

### Move a drop point to get random drops

Players enter at a drop point, and the script never moves a player. It moves the point, ready for the next one:

```
setPosition($NewDropPoint, $newDropX, $newDropY, $newDropZ);
```

A marker, `marker1`, is moved to each new place first. The distances are measured from it, since `getDistance()` needs
an object.

### Try again a moment later

A place that fails a test is not searched for in a loop. The function schedules a new try and returns:

```
schedule("getDropCoord();",0.05);
return;
```

The game goes on between two tries. If no place can pass, though, the tries never end.

## Known problems

All were read in the code or the `.mis` files. None is stated by an author. The suggested changes were not tried.

### Test messages in the chat

**Every player sees the line `checkCenter()` in the chat** each time a vehicle enters, once for each place tried.
`checkSpawn()` follows if the place is near enough to the centre. Both look like leftovers from testing.

To stop them, put `//` in front of these lines of the library:

```
say(0,0,"checkCenter()");
say(0,0,"checkSpawn()");
```

### The moving centre

These concern `movingSwarmStdLib.cs` only.

- **The centre goes to Y = 0.** The code has `moveY` where `$moveY` is clearly meant, in seven lines of
  `movingSphere()`. So the centre moves along X only. `SWARM Titan Run` starts at Y = 0, so it stays on that line. A
  map with its centre elsewhere would see it jump there at the first drop.
- **The `healammo` pad can stop working for IT.** It is made ready again only if the player who used it is still IT when
  the time is up. If not, it serves only vehicles that are shut down, until the mission is loaded again.
- **Players are told the wrong boundary.** The message says 800 metres. With the default values IT is warned at 750 and
  destroyed at 1000.
- **The overhead map does not follow the centre.** The new values are set, but the game has already read them.

<details>
<summary>Evidence and details</summary>

- `moveY` without `$` is a text, and a text that is not a number counts as 0. The lines are 1003 to 1009.
- The 100 steps in `movingSphere()` run in one go, with no pause, so the centre jumps rather than glides.
- When X reaches 4000 the direction is turned round, but then the centre stands still: `randomInt()` with the larger
  number first always gives that first number [R, 1.000 and 1.004].
- `$healAmmoTriggerReady` is set to `true` only in `resetHealAmmoTrigger()` and when the library is loaded. That
  function first asks whether the player is still IT.

</details>

### In both forms

- **Warnings add up.** The count of boundary warnings is not cleared when IT comes back, nor when IT changes. After five
  in all, the next check in the warning zone destroys IT without a further warning.
- **After a player leaves, the kill values are those for one player too many.** The game still counts the leaving player
  when the library sets the values. The next join or the next mission puts them right.
- **"POINT UPDATE" reaches only one player,** the last whose vehicle entered. When others join or leave, the rest
  are not told the new values.
- **The pads can stay closed for a new IT** if the IT before had just used them. It happens when the new IT got the part
  because nobody was IT, or because the old IT left the server. It lasts until IT changes again.
- **In a hosted game that is not a dedicated server,** each new mission adds another boundary check to those already
  running. IT is then checked more often, and warnings are counted faster.

<details>
<summary>Evidence and details</summary>

- That the leaving player is still counted inside `player::onRemove()`: [R, 1.003r].
- `$warnCount` is cleared in `initWarnCount()`. That runs from the Create Game screen, and when the sixth check destroys
  IT. A dedicated server therefore carries the count into the next mission.
- When IT leaves, the pads are made ready through `getItNum()`. At that moment both players are marked as IT, and it
  gives the first in the player list. If that is the leaving player, the pads stay as they were.
- `displayKillValues()` writes to `$spawningPlayer`, not to the player it is given.
- A dedicated server cancels all scheduled calls when it loads a mission. A hosted game does not [S, `stdlib.cs`].

</details>

### In the maps

- **`SWARM Titan Monument` has two dead pads.** Their triggers have the script classes `PurpleHeal` and `PurpleAmmo`,
  which the library does not know. Change them to `Heal` and `Reload` in the mission editor. The triggers of the
  other three pads have the right classes.
- **`SWARM arena` and `SWARM Titan Run`** show a wrong or empty map name on the rules screen of a dedicated server. Move
  the `$missionName` line above the `exec` lines.

## Credits and sources

| Who | What |
|---|---|
| `NTDF-Vyper[Squad Leader]` | the seven maps |
| not known | the two libraries; their heads give no name |
| Dynamix | the Swarm map of 1998 from which the library's code comes |

<details>
<summary>Files read for this page</summary>

- All files of `swarm scripts and maps.zip`: the two libraries, and the `.cs` and `.mis` of the seven maps.
- Dynamix's pre-release files: `SWARM_Mai_Lay_Dan.cs` (four versions), `server_SWARM.cs`, `SWARM_Readme.txt`, and
  from the beta of January 1999 `SWARMstdlib.cs` and `SWARM_A_Flaming_Tradition.cs`.
- Stock `missionStdLib.cs` and `stdlib.cs`.

</details>

## How we know

This page was read in the scripts and the `.mis` files; it was not checked in a running game. Line numbers are those of
the library named. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C], or no tag | the mod's own files, or another community file that the line names |
| [S] | a script that came with the game; "pre-release": from a disc before the game's release |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
