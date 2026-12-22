# King of the Hill

King of the Hill is a multiplayer game mode for Starsiege 1.004, made by RedPhoenix (`{[RS]}~RedPhoenix~` in the
readme). One player drives to the throne and becomes King. Everybody else tries to destroy the King and take the
throne. It can be played as a deathmatch or in teams.

**With this page you can** run the mod's one map on a server, change its points, and make a map of your own for it. It
also lists the mistakes in the code and how to repair them.

One version is known, 1.6. What this page says was read in the mod's files. **It was not checked in a running game.**

## Before you start

- **The mod's files are not included.** They are in `king_of_the_hill.zip`.
- **Correct your copy of the library before you use it.** Six things in it do not do what they should. The repairs
  are short: see [Known problems](#known-problems).
- **Dynamix made a King of the Hill too,** in test versions of the game. It is another script with the same file name:
  see [Dynamix's own King of the Hill](#dynamixs-own-king-of-the-hill).

### Words and contents

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission editor | the game's own tool for placing objects on a map |
| library | a script that maps share; here `KOTHstdLib.cs` |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| trigger | an area that tells the script when a vehicle enters it |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| callback | a function that the game calls when something happens, such as `player::onAdd()` |
| string tag | a name for a text, such as `IDMULT_KOTH_DM_WELCOME`. The texts are in `*.strings.cs` files |
| player ID, vehicle ID | the numbers of a player and of their vehicle in a script |
| AI | a vehicle driven by the computer |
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
- [Dynamix's own King of the Hill](#dynamixs-own-king-of-the-hill)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## What it does

### The King

1. The throne is a small area around a flag. The first vehicle to enter it makes its player King.
2. Everyone is told, and the King's vehicle gets a purple glow.
3. While there is a King, entering the throne does nothing for anybody else.
4. The reign ends when the King is destroyed, leaves the game, or stays too far away.

**The throne is taken by driving in.** A vehicle that already stands there when the King falls gets nothing. It must
leave the area and enter again.

**The King is healed and reloaded with every kill** they make.

### Staying near the throne

The map sets two distances from the flag. In `KOTH_Tundra` they are 150 and 200 meters. The script checks the King
every 2 seconds:

| The King is | What happens |
|---|---|
| more than 150 meters away | one warning |
| more than 200 meters away | a countdown from 5, one step at each check |
| back within 150 meters | the countdown is cancelled |
| between 150 and 200 meters | the countdown pauses |

At the last step the King loses the crown, but is not harmed. The text says "secs", but a step takes 2 seconds: about
8 seconds pass from the first message to the last.

<details>
<summary>Evidence and details</summary>

- All of "What it does" is [C], except where a line has another tag. The crowning is
  `KingMe::trigger::onEnter()` in `KOTH_Tundra.cs`; the rest is in `KOTHstdLib.cs`.
- `$activeKing` is 1 while there is a King. `onEnter` is called once, when a vehicle comes in; nothing repeats the
  test for a vehicle that stays.
- The distance check is `CheckBoundary()` (line 369). The countdown is `$count`. It goes from 5 to 0 in five checks,
  and the fifth both prints "1 secs!" and ends the reign.
- The warning at 150 comes once in a reign, unless the King was past 200 and came back.
- The King's kill calls `healObject(%vehicleId, 50000)` and `reloadObject(%vehicleId, 100)` (lines 321 and 322).
- `player::onRemove()` ends the reign of a King who leaves the game.

</details>

### Points

This is what the code gives a player with the default settings:

| Event | Points |
|---|---|
| you become King | +1 |
| you destroy an ordinary player | +3 |
| you destroy the King | +3 |
| you destroy someone while you are King | +7 |
| you are destroyed, or destroy yourself | -2 |
| the King destroys you | -4 |

**The last one looks like a mistake** in the code: see [Known problems](#known-problems).

**No score ends the game.** The library has no winner and no point limit. A game goes on until the server's own limit,
such as the time limit.

<details>
<summary>Evidence and details</summary>

- The score is `getPlayerPoint()` (line 460).
- A kill by the King counts as an ordinary kill (`$killPoints`, 3) and as a King's kill (`$kingWonBattle`, 4).
- Destroying the King counts `$kingExecuted` (3) and no ordinary kill.
- A player who leaves the game with an undamaged vehicle is named as their own destroyer [R, 1.000]. By the code, the
  script then announces a suicide.

</details>

### Deathmatch and teams

- **In a deathmatch** every player's vehicle is put on the Red team. Everybody is still everybody's enemy.
- **In a team game** the team gets points too, and team-mates are to protect their King.
- **Destroying a team-mate is not punished.** It scores like any other kill, also when the team-mate is the King.

`KOTH_Tundra` is made for Red and Blue.

### The scoreboard

| Table | Columns |
|---|---|
| players | Squad, Score, King Kills, Executions, Crowns, Is King, Kills, Deaths |
| teams | Score, Players, Executions, King Kills, Kills, Deaths, Crowns |

"Executions" counts how often you destroyed the King. "King Kills" counts what you destroyed while you were King.

## The files

| File | What it is | Where the readme puts it |
|---|---|---|
| `KOTHstdLib.cs` | the library | `multiplayer\` |
| `KOTH_Tundra.cs` | the script of the mod's map | `multiplayer\` |
| `KOTH_Tundra.mis` | the objects of that map | `multiplayer\` |
| `multiplayer.strings.cs` | the stock file with 20 new texts for this mode | the main Starsiege folder |
| `Read Me!.doc` | the readme | not stated |

The map uses the terrain of `DM_City_on_the_Edge`, which comes with the game.

<details>
<summary>Evidence and details</summary>

- The readme says "Version 1.6" and "For use with Starsiege version 1.004" [C]. No older version is known.
- Inside the zip the library is dated 15 September 2003, the map and the strings file 30 and 31 May 2003.
- The strings file keeps every tag of stock 1.004's `multiplayer.strings.cs`. It changes three texts, those for a dead
  King, a King at the edge and a King too far away.

sha256 (a number that tells you whether you have the same file):

```
63a0501fc4fba51e7450e22d786f9c6e61feec73550d4783c0605f7e9d2bc8a0  KOTHstdLib.cs
f2e7fb8816da247295e8b4e54591f618d2e908172cfb8865f269cdc0ff59e8a2  KOTH_Tundra.cs
57d35107d2b955a8b2dfae80682e9ba1860abd9a1e8e6785bcddd17e22fe5d7a  KOTH_Tundra.mis
cf4c7a461a26b42113bbd246b4e9082a2bef4dafc60342367b57e8dc10dcc882  multiplayer.strings.cs
```

</details>

## Installing and running

1. Put `multiplayer.strings.cs` into the main Starsiege folder.
2. Put `KOTH_Tundra.cs`, `KOTH_Tundra.mis` and `KOTHstdLib.cs` into the `multiplayer` folder.
3. Make the repairs under [Known problems](#known-problems) in `KOTHstdLib.cs`.
4. Start the game again: it reads its texts at the start.
5. Host a game with the map `KOTH_Tundra`, or name it in the file of a dedicated server.

**Only one `multiplayer.strings.cs` can be in the main folder.** If another mod brought its own, copy the block "King
of the Hill DM Style Info Tags" and the TDM block below it into that file.

**What players need** is not stated in the readme. The terrain comes with the game, so a player does not need the
map's files. The new texts are another matter: a player without them may not see the rules in the Game Info panel.

<details>
<summary>Evidence and details</summary>

- Steps 1 and 2 are the readme's [C]. The game loads a loose file instead of the one in its volumes, and stock
  `console.cs` loads `multiplayer.strings.cs` once, at the start [S].
- Players need no `.mis` and no `.cs` for a map on stock terrain: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot
  join".
- Not known: what a player without the mod's strings file sees in the Game Info panel. The rules are sent with tags in
  them, such as `<tIDMULT_KOTH_DM_OBJECTIVES>`. The chat messages are sent as finished text.

</details>

### On a dedicated server

The mod brings no server file. Copy one that came with the game, and set the map and the mode in it. This example,
made for this page, is for a team game:

```
$MissionCycling::Stage0 = "KOTH_Tundra";
$server::Mission = $MissionCycling::Stage0;

$server::TeamPlay = true;
$server::AllowTeamRed = true;
$server::AllowTeamBlue = true;
$server::AllowTeamYellow = false;
$server::AllowTeamPurple = false;
```

For a deathmatch, set `$server::TeamPlay = false;`. The choice must be in the server file. The map's
`setDefaultMissionOptions()` counts only for a game made on the Create Game screen.

How to start the server is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

### What is logged

The mod writes no log of its own. **If your server file names a log in `$missionLogFile`,** the stock scripts still
add the final scores at the end of each mission. They write every player's name and connection address with them. No
line is written for the mission's start, for joining, leaving or kills.

## Making a map for it

**Start from a copy of `KOTH_Tundra.mis` and `KOTH_Tundra.cs`.** Part of the game mode, the crowning, is in the map's
script and not in the library.

### What the `.mis` must hold

| Object | What to set |
|---|---|
| the throne: a trigger | script class `KingMe` |
| the flag, at the same place | in the group `Triggers`, with the name `xKingFlag` |
| start places for a team game | `DropPointGroup3` for Red, `DropPointGroup2` for Blue |
| start places for a deathmatch | `DropPointGroup` |

- **All distances are measured from the flag.** It can be any object, if the script has its path.
- **`KOTH_Tundra` has no `DropPointGroup`,** although its script allows a deathmatch. The game then uses all start
  places of the map, so players start in both bases. Add the group to your map if you want other places.
- **A nav marker at the throne helps.** The rules text tells players to "head to Nav King's Area", but `KOTH_Tundra`
  has only `NavBlue` and `NavRed`.

<details>
<summary>Evidence and details</summary>

- Read with the class names and paths of `KOTH_Tundra.mis` [C]. The throne's box reaches 5 meters to each side of its
  middle; the flag (`xMarsFlag_Rebel.dts`) stands less than 2 meters from it.
- The map's four pads are triggers with the stock script classes `RedHeal`, `RedAmmo`, `BlueHeal` and `BlueAmmo`.
  Their code is in stock `multiplayerStdLib.cs` [S]. It does not ask for the team.
- With team play off, vehicles start at the plain `MissionGroup\DropPointGroup`. If it is missing or empty, the game
  takes every drop point of the map [E, 1.004]. `KOTH_Tundra` has six for Red and six for Blue.

</details>

### What the `.cs` must hold

The top of `KOTH_Tundra.cs` (RedPhoenix), without its comment lines:

```
$missionName = "KOTH_Tundra";

$objPerimeter = "MissionGroup\\Triggers\\xKingFlag";

$dist1 = 200; // Max distance
$dist2 = 150; // Prewarn Distance

exec("multiplayerStdLib.cs");
exec("KOTHstdLib.cs");
```

Then come `setDefaultMissionOptions()` and `KingMe::trigger::onEnter()`. This is the core of the second:

```
$activeKing = 1; // Simple, 1 for yes, 0 for none!
setVehicleSpecialIdentity(%vehicleId, true, *IDSTR_TEAM_PURPLE);
schedule("CheckBoundary(" @ %vehicleId @ ");", 2); // Start dist check every 2 secs.
%playerNum = playerManager::vehicleIdToPlayerNum(%vehicleId);
dataStore(%playerNum, "isKing", "Yes"); // Remember he is the new king
```

### The steps

1. Copy the two files and give both your map's name, such as `KOTH_MyMap`. Keep `KOTH_` in front.
2. Set `$missionName` to that name.
3. In the mission editor, move the trigger and the flag together to your throne.
4. If you rename or move the flag to another group, correct the path in `$objPerimeter`.
5. Set `$dist1`, and `$dist2` smaller than `$dist1`.
6. Leave the two `exec` lines in this order.
7. Leave `KingMe::trigger::onEnter()` whole.
8. Set the teams in `setDefaultMissionOptions()`.
9. Put your own points below the `exec` lines: see [Settings](#settings).

**Do not put AI vehicles or turrets on the map as it stands.** The script takes every kill and every visitor for a
player: see [Known problems](#known-problems).

## Settings

| Global | Default | Meaning | Where to set it |
|---|---|---|---|
| `$objPerimeter` | none | path of the flag | the map, needed |
| `$dist1` | none (Tundra: 200) | distance at which the countdown starts | the map, needed |
| `$dist2` | none (Tundra: 150) | distance of the warning and of the safe zone | the map, needed |
| `$kingCrowns` | 1 | points for becoming King | below the `exec` |
| `$kingExecuted` | 3 | points for destroying the King | below the `exec` |
| `$kingWonBattle` | 4 | extra points for a kill as King | below the `exec` |
| `$killPoints` | 3 | points for a kill | below the `exec` |
| `$deathPoints` | 2 | points lost for a death | below the `exec` |

**The library sets the last five itself each time it is loaded.** A value above the `exec` is lost. The library also
builds the rules text while it loads, so build it again after a change. An example, made for this page:

```
exec("multiplayerStdLib.cs");
exec("KOTHstdLib.cs");

$kingCrowns = 5;
setRules();
```

**The number of steps in the countdown is not a setting.** The 5 is written in several places of the library.

### The pads

The heal and ammo pads are the stock ones. Their values come from stock `multiplayerStdLib.cs`:

| Global | Default | Meaning |
|---|---|---|
| `$padWaitTime` | 40 | seconds until an ammo pad is ready again |
| `$redHealRate`, `$blueHealRate` | 200 | how much a heal pad heals at a time |
| `$redAmmoRate`, `$blueAmmoRate` | 25 | how many percent of the ammo a pad gives at a time |

Put your own values below the `exec` lines too, and above `setRules();`. Stock maps set them in `onMissionStart()`.
That place is taken here: see the next section.

## How it hooks into the game

The library defines these callbacks. They take the place of the stock ones:

| Callback | What the library does in it |
|---|---|
| `onMissionStart()` | sets every player's counts to 0 |
| `player::onAdd()` | sets the new player's counts to 0, and welcomes them |
| `player::onRemove()` | frees the throne if the King leaves |
| `vehicle::onAdd()` | puts players' vehicles on Red in a deathmatch |
| `vehicle::onDestroyed()` | counts kills and deaths, ends a reign |

It also defines `setRules()`, `initScoreBoard()` and `CheckBoundary()`.

**If your map defines one of these below the `exec`, yours replaces the library's whole function.** A comment in
`KOTH_Tundra.cs` warns of it: "Anything called upon in that file you cannot reproduce it on any of these map.cs
files!!!".

If you need more in one of them, copy the library's function into your map, below the `exec`, and add your lines at
its end.

`onMissionLoad()` is free. `KOTH_Tundra.cs` uses it for its music. The stock one writes the mission's start to the log.
If you want that line, call `logStandardMissionStart();` in yours.

### What of the stock game is lost

- **The team-kill punishment.** Stock `multiplayerStdLib.cs` calls `antiTeamKill()` from `vehicle::onDestroyed()`.
- **The log lines** for joining and kills. They are in stock `DMstdLib.cs`, which this mode does not load.
- **The pads' tidying up.** In the stock scripts `player::onRemove()` frees the pad that a leaving player was using.

A comment in stock `multiplayerStdLib.cs` says of the last: "any script that overrides this function should
specifically include this code". The death messages stay, because the library calls `getFancyDeathMessage()` itself.

### Functions a map can use

| Function | What it gives |
|---|---|
| `getKing()` | the King's player ID, or the word `false` |
| `getCrowns(%player)` | how often this player became King |
| `getKingKills(%player)` | their kills as King |
| `getKingExecutions(%player)` | how often they destroyed the King |
| `getPlayerKills(%player)`, `getPlayerDeaths(%player)` | ordinary kills and deaths |
| `getPlayerPoint(%player)` | their score |
| `getTeamSquadPoints(%team)` | a team's score, from the team number that the scoreboard gives |

There are no remote commands, key binds or client scripts.

<details>
<summary>Evidence and details</summary>

- The map loads `multiplayerStdLib.cs` first and `KOTHstdLib.cs` second, so the library's definitions are in effect.
  It does not load `DMstdLib.cs`.
- `player::onAdd()` replaces nothing on this chain: the stock one is in `DMstdLib.cs`.
- `CheckBoundary()` takes the name of a stock function, `checkBoundary()` in `missionStdLib.cs`, which has six
  parameters. Names are not case-sensitive, so a map for this mode cannot use the stock one.
- Stock `onMissionEnd()` stays. It writes the final scores [S].

</details>

## Techniques worth knowing

### A check that stops itself

The distance check calls itself again after 2 seconds, and stops when there is no King (`KOTHstdLib.cs`, RedPhoenix):

```
if(getKing() == "false")
{
	return 0;
}
schedule("CheckBoundary(" @ %vehicleId @ ");", 2);
```

The test comes before the `schedule()`. So the check needs no switch of its own: when nobody is King, it is over.

**The test has a gap.** It asks whether anybody is King, not whether this vehicle is still the King's. See
[Known problems](#in-the-library), number 5.

### A countdown in the same check

There is no second timer for the countdown. Each check lowers a number, and coming back sets it to 5 again. Whatever
interrupts the countdown only has to reset that one number.

### Values kept under names

Every count of a player is stored with a name and read back with the same name. The first piece is from
`KOTH_Tundra.cs`, the second from `KOTHstdLib.cs` (both RedPhoenix):

```
dataStore(%playerNum, "crowned", getCrowns(%playerNum) + 1); // & that he has been crowned + 1
```
```
function getCrowns(%playerNum)
{
	return dataRetrieve(%playerNum, "crowned");
}
```

The small function has a second use: a scoreboard column names it. The board then calls it for each player.

## Known problems

All were read in the code. None is stated by the author.

### In the library

1. **The team table shows no number of players.** A `%` is missing in the function that counts them. That is a syntax
   error, so the game never defines the function.
2. **The rules text does not explain the points.** The library asks for texts under names that no file defines.
3. **The King's warnings go to everybody,** and so does the countdown with its alarm sound. The library looks
   up the player in the wrong way.
4. **The team score is wrong.** Deaths add points to it, and destroying a King takes points away.
5. **A quick new King gets the old King's check too.** This happens when a King dies and the next is crowned within 2
   seconds. The check of the old vehicle then goes on, and it changes the same countdown.
6. **Being destroyed by the King counts as two deaths.** The team's deaths are counted twice too.

### The repairs

These changes to `KOTHstdLib.cs` are a suggestion, made for this page. The corrected file has no syntax error left. It
was not run in the game. Do number 6 last, because it moves the lines below it.

1. Line 650: write `%tName` for `tName`.
2. In `setRules()`: write `IDMULT_KOTH_DM_SCORING_` for each `IDMULT_KOTH_SCORING_`, and `$deathPoints` for
   `$normalDeath`.
3. Line 375: write `playerManager::vehicleIdToPlayerNum` for `playerManager::getPlayerNum`.
4. Line 592: replace it with `return (%kill + %crown + %kingWins + %kingDied) - %death;`
5. Line 416: replace it with `if(playerManager::playerNumToVehicleId(getKing()) != %vehicleId)`
6. Delete lines 328 to 335, then line 324.

<details>
<summary>Evidence and details</summary>

- **1.** Line 650 is `tName = getTeamNameFromTeamId(%bits);` in `getNumPlayersTeam()`. It is the last function of the
  file, so nothing else is lost. Stock `multiplayerStdLib.cs` has the same function under the name
  `getNumberOfPlayersOnTeam()` [S].
- **2.** The strings file defines `IDMULT_KOTH_DM_SCORING_1` to `_9`; the library writes `IDMULT_KOTH_SCORING_1` to
  `_9`. `$normalDeath` is set nowhere, so the number of points lost is blank. What the game shows for an unknown tag
  is not known.
- **3.** `playerManager::getPlayerNum()` wants a place in the player list, counted from 0 [S]. For a number past the
  last player, such as a vehicle ID, it gives 0 [R, 1.004 and 1.000]. `Say(0, ...)` speaks to everyone [S].
- **4.** Line 592 is `return (%kill + %crown + %kingWins) + (%death - %kingDied);`. `%kingDied` counts the Kings that
  the team destroyed, times `$kingExecuted`.
- **5.** The scheduled check still runs once after the King's death. If `getKing()` finds a new King by then, line 420
  schedules it again for the old vehicle. A destroyed vehicle stays an object [R, 1.004 and 1.000]. Near the
  throne, the old check cancels the new King's countdown. Far away, it can end the reign with
  `$activeKing = 0` while the new King keeps the mark.
- **6.** When the King destroys someone, the block for ordinary kills runs (lines 218 to 248), and the block for the
  King's kills runs after it (lines 317 to 346). Both raise the deaths. Both also announce the kill.

</details>

### With AI vehicles or turrets

The script never asks whether a vehicle belongs to a player. `KOTH_Tundra` has no AI, so it does not show there. On a
map with AI:

- **An AI vehicle that enters the throne closes it.** No player is King, and nobody can become King until an AI vehicle
  is destroyed.
- **An AI vehicle destroyed while there is no King** is announced as the death of the King.
- **A player destroyed by an AI or a turret while there is no King** is announced as killed by the King. Without repair
  6 they also get two deaths.

To keep AI off the throne, add a line to `KingMe::trigger::onEnter()`, below the one that sets `%player`. This is a
suggestion and was not run:

```
if(%player == 0)
	return;
```

It cures only the first of the three.

<details>
<summary>Evidence and details</summary>

- `playerManager::vehicleIdToPlayerNum()` gives 0 for an AI vehicle or a turret [R, 1.004 and 1.000].
- Without a King, `getKing()` returns the text `false`. Compared with a number, such a text counts as 0 [R, 1.004,
  1.003r and 1.000]. So the 0 of an AI is taken for the King's player ID.

</details>

### In the map

- `KOTH_Tundra` has no nav marker at the throne and no `DropPointGroup` for a deathmatch: see
  [What the `.mis` must hold](#what-the-mis-must-hold).
- The flag at the throne moves when somebody becomes King. The code sets it back when the King is destroyed, but not
  when the King goes too far away.

## Dynamix's own King of the Hill

Dynamix built the mode too, before the game was released. **A map for one does not work with the other's library.**
The scripts look for different objects on the map. The libraries share the file name `KOTHstdLib.cs`, so
keep only one of them in a folder.

| Where | What it holds |
|---|---|
| ATR 2 (a test release) and Players Council discs, October and November 1998 | the map `KOTH_Death_Valley`, with the whole mode in its script |
| Players Council disc, August 1998 | the rules sheet `KOTH_Readme.txt`, and server files for deathmatch and teams |
| Players Council disc, 11 December 1998 | a first `KOTHstdLib.cs` |
| Beta disc 1, 11 January 1999 | a newer `KOTHstdLib.cs` and the map script `KOTH_Obedience.cs` |

The finished game has no King of the Hill map or library. **Its `multiplayer.strings.cs` still has Dynamix's King
messages,** such as "The King is dead, the throne is empty!". RedPhoenix's library uses them.

### How the two differ

| | Dynamix, January 1999 | RedPhoenix, 1.6 |
|---|---|---|
| Modes | deathmatch | deathmatch or teams |
| Becoming King | touch the throne; script class `throne` | enter the trigger; script class `KingMe` |
| Points for time as King | yes | no |
| Points for kills | only the King's, and the one who destroys the King | every kill |
| End of the game | at a score, `$gameEnd` | the library sets none |
| King too far away | is destroyed when a timer runs out | loses the crown only |
| Guards | turrets and AI guardians, if the map has them | none |

RedPhoenix's files do not name Dynamix or its library. Apart from the messages and a few function names, no common
code was found.

<details>
<summary>Evidence and details</summary>

- Both libraries have `getKingKills()`, but it means the opposite: in Dynamix's it counts the Kings a player
  destroyed, in RedPhoenix's the kills made as King.
- `KOTH_Obedience.cs` sets `$kingDistance = 400;`, `$kingTimer = 30;`, `$taxPoints = 1;` every `$taxRate = 30;`
  seconds and `$gameEnd = 30;` [S, a test version].
- `KOTH_Death_Valley` and the December library can be played in teams as well. They have four turrets, named by colour,
  that serve the King. They take the crown at 300 meters, and give 10 points for being King at the end.

sha256 of Dynamix's two libraries:

```
086ea91288439214e0f0c93b6f94e578614afdd609c7032f39b2802bcc48eac1  December 1998
b9d5b4f756d83db0c12ec475ab7555b5144a37a4e2cad84be70b03516fad62f2  January 1999
```

</details>

## Credits and sources

King of the Hill 1.6 was made by RedPhoenix, who is named in the library, the map and the readme. The files name
nobody else.

<details>
<summary>Files read for this page</summary>

- All files of `king_of_the_hill.zip`.
- Dynamix's two `KOTHstdLib.cs`, `KOTH_Obedience.cs`, `KOTH_Death_Valley.cs` and `KOTH_Readme.txt`.
- Stock 1.004's `multiplayerStdLib.cs`, `missionStdLib.cs`, `DMstdLib.cs`, `console.cs` and `multiplayer.strings.cs`.

</details>

## How we know

Everything here was read in the scripts and in the `.mis` file. Line numbers are those of `KOTHstdLib.cs`. The tags in
the text mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here the mod's own files |
| [S] | a script by Dynamix |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |
| none | the mod's own files too |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
