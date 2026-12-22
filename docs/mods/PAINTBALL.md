# Paintball

Paintball (PB) is a deathmatch in which one hit destroys a vehicle. MaNiaK created it. The library that this page
describes, `PBstdLib.cs`, and its six maps are by :e: PyRo.

With this page you can run Paintball on a server, turn a deathmatch map into a Paintball map, and see how little
script a new game mode can take.

One version is known. It has no version number and no date of its own; the zip dates its scripts 2002. **The mod's
files are not included with this page,** and Paintball itself was not checked in a running game.

## Before you start

- You need the zip `PB pyros map.zip`. [The files](#the-files) says what is in it.
- Use version 1.004 of the game if you want the bans. Version 1.000 applies none.
- **On a dedicated server the bans are missing on the first map.** One added line mends both:
  [Making the bans work from the first map](#making-the-bans-work-from-the-first-map).

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that maps share: here `PBstdLib.cs`, the whole game mode |
| `exec` | the command that loads another script |
| stock | as it came with the game |
| deathmatch, team deathmatch | everyone for themselves; or teams against each other |
| dedicated server | a server started on its own, with nobody playing on it |
| hosted game | a game started from the Create Game screen |
| server file | the script with a dedicated server's settings: here `Server_PB.cs` |
| callback | a function that the game calls for you, such as `vehicle::onAttacked()` when a vehicle is hit |
| global | a variable that starts with `$`. Every script can see it |
| vehicle ID | the game's number for a vehicle |
| drop point | a place in the `.mis` where vehicles arrive |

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

**A vehicle that is hit is destroyed.** The script does not ask which weapon hit it, how hard, or whose it was.
Buildings are not changed: they take damage as usual.

Everything else is the stock deathmatch:

- **Score:** 3 points for a kill, 2 points lost for a death.
- **Scoreboard:** squad, score, kills and deaths; with teams also the team.
- **Teams:** none, unless the server or the Create Game screen chooses team play. Then the library offers Red and
  Blue.

The rules text of the library asks three more things of the players. The script does not enforce them by itself:

1. "No seeking weapons of any kind this includes mines."
2. "Try to keep it fair."
3. "Try to keep from doing Kamakazi kills"

<details>
<summary>Evidence and details</summary>

- The one-hit rule is `vehicle::onAttacked()` in `PBstdLib.cs`, line 39 [C]. It takes 50000 points of health from the
  vehicle.
- Points, scoreboard and death messages come from `DMstdLib.cs`, which the library loads [S].
- **Who gets the kill.** When a script destroys a vehicle, the game names its last attacker as the destroyer [R,
  1.000]. That was seen with `damageObject()`. With `healObject()`, which Paintball uses, it was not tried after a
  player's hit.
- **What counts as a hit.** Each projectile that hits a vehicle calls `vehicle::onAttacked()` [R, 1.003r]. That was
  seen with a Laser too [R, 1.000]. A collision also calls it; fire, heat, electric and internal damage do not [E,
  1.004]. Whether the ELF counts was not tried; the library bans it.

</details>

### What players may use

The library has its own list. It is what keeps seeking weapons and mines out. When it is in force:

| Kind | Allowed |
|---|---|
| Human vehicles | Talon and Minotaur (Terran and Knight's), Emancipator, Pirate Emancipator |
| Cybrid vehicles | Seeker, Goad, Shepherd, and the Metagen forms of these three |
| Weapons | Laser, Heavy Laser, Comp Laser, Twin Laser, EMP, Blaster, Heavy Blaster |
| Engines, reactors | all that it lists |
| Other components | the two basic computers, Extra Battery, Reactor Capacitor, UAP |

**No shield, no sensor and no special armor is allowed.** Tanks are not allowed either.

When the list is in force depends on how the game was started: see
[When the bans start](#when-the-bans-start).

<details>
<summary>Evidence and details</summary>

- The list is `setAllowedItems()`, from line 46 of `PBstdLib.cs` to its end [C]. The names are the ones in its
  comments.
- Vehicle ids allowed: 2, 4, 11, 13, 20, 21, 22, 30, 35, 36, 37, 52.
- Weapon ids allowed: 101 to 105, 107, 108.
- Vehicles and weapons are first all turned off with `all`. Components are not: each is allowed or banned by its own
  line, 49 allowed and 62 banned.
- The list has the same form as the one in stock `Server_TDM.cs` [S].

</details>

## The files

All of them are in `PB pyros map.zip`:

| File | What it is |
|---|---|
| `PBstdLib.cs` | the library: the game mode |
| `Server_PB.cs` | a server file for a dedicated server |
| `PB Readme.txt` | the readme, by :e: PyRo |
| `PB_Indoor_Arena` | map; the only one in the server file |
| `PB_City_on_the_Edge` | map; its `.mis` is the stock `DM_City_on_the_Edge.mis` under a new name |
| `PB_Guardian_Walkway` | map |
| `PB_Hot_Stuff` | map |
| `PB_Land_Down_Under` | map |
| `PB_MaNiaK_City` | map; the only one that asks for team play |

Each map is a `.cs` and a `.mis`. All six use the terrain of the stock map `DM_City_on_the_Edge`, so they need no
terrain file of their own.

<details>
<summary>Evidence and details</summary>

To see whether you have the same files, compare their sha256 checksums:

```
1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504  PBstdLib.cs
2572bd4910acbbf69a4ad9ec5f4c6595fd151f29babd25c1ec395fd4f10df38c  Server_PB.cs
```

- In the zip, the library, the map scripts and the readme are dated 13 August 2002. `Server_PB.cs` is dated 9 March
  2002, and five of the `.mis` files February to April 2002. `PB_City_on_the_Edge.mis` keeps the date of the stock
  map, 23 August 1999.
- `PB_City_on_the_Edge.mis` and the stock `.mis` are the same byte for byte.
- The script of the fourth map is spelled `PB_Land_Down_under.cs`, its `.mis` `PB_Land_Down_Under.mis`.

</details>

## Installing and running

### Put the files in place

1. Copy `PBstdLib.cs` and the map files into the game's `multiplayer` folder. The readme gives
   `C:\Dynamix\Starsiege\multiplayer`.
2. For a dedicated server, put `Server_PB.cs` into the game folder, beside the stock `Server_*.cs` files.

The files do not say what a player who joins needs. The mod has no client script and no key map.

### On a dedicated server

1. Open `Server_PB.cs` in a text editor. Set the name, `$server::Hostname`, and the player limit,
   `$server::MaxPlayers`.
2. Add the maps you want. The file lists only one:

   ```
   $MissionCycling::Stage0 =                          "PB_Indoor_Arena";
   ```

   Add a second below it, such as `$MissionCycling::Stage1 = "PB_Hot_Stuff";`.
3. Set `$server::TimeLimit` or `$server::FragLimit`. Both are 0 in the file. 0 kills means no limit, and with
   0 minutes a map lasts a whole day. **So set one of them, or the first map runs all day.**
4. Start the server:

   ```
   Starsiege.exe -s Server_PB.cs
   ```

5. Do you want the bans on the first map too? Then make
   [this change](#making-the-bans-work-from-the-first-map).

How to run a server in general is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), section 7.

### In a hosted game

Pick a `PB_` map in the Create Game screen. `PB_MaNiaK_City` asks for team play there, the other five for deathmatch.

<details>
<summary>Evidence and details</summary>

- **0 minutes is a day:** the game takes a time limit of 0, or none, as 1440 minutes [E, 1.004; not run].
- Step 1 is from `PB Readme.txt`: "just drag to your SS Multiplayer directory" [C]. It does not mention the server
  file. Step 2 follows where the game keeps its own server files [S].
- The comments in `Server_PB.cs` say that maps cycle "in a game with either the frag or time limits set" [C].
- **The log.** The mod writes no log of its own. If `$missionLogFile` is set, the stock scripts write names and
  addresses to it: when a player joins or leaves, and when a vehicle is destroyed [S]. In five of the maps the welcome
  function drops the line for joining; the other lines stay.

</details>

### When the bans start

| How the game runs | The library's list is in force |
|---|---|
| dedicated server, 1.004 | from the second map on |
| hosted game, 1.004 | probably from the first map on |
| any game, 1.000 | never, and the server file's list is not either |

**Until then, `Server_PB.cs` decides on a dedicated 1.004 server.** Its own list bans missiles, Arachnitrons and three
other weapons. It allows shields, tanks, all other weapons, and also proximity mines, which rule 1 forbids.

**`Server_PB.cs` as it comes runs a whole day without the library's list:** it names one map, and it sets no limit.

**The list also stays on for later maps.** If the server goes on to an ordinary deathmatch map, the Paintball bans
apply there too, until the server is restarted.

<details>
<summary>Evidence and details</summary>

- In 1.004, `loadMission()` first calls `setAllowedItems()` and then loads the map script [S, `stdlib.cs`]. So on the
  first map the function is still the one from `Server_PB.cs`. The map then loads the library, whose function replaces
  it.
- Functions stay when the map changes; only `vehicle::`, `structure::`, `turret::` and `trigger::` functions are
  deleted [S]. So the library's list is called at every later map, until another file defines `setAllowedItems()`.
- **Hosted game.** The Create Game screen runs the map script once when the map is picked [E, 1.000 and 1.004], so the
  library's function is there before the first map loads. This was not tried.
- **1.000.** Its `loadMission()` does not call `setAllowedItems()` [S], so neither list is applied. For 1.003 it is not
  known.
- **The list in `Server_PB.cs`** loads `defaultVehicles.cs`, allows all weapons and components, and bans the weapon
  ids 3, 124 to 133, 142, 147 and 150 [C].
- **A ban does not take an item off a vehicle that already carries it** [R, 1.000]. Whether the vehicle depot refuses
  a banned item was not tried.

</details>

## Making a map for it

**Any deathmatch map can become a Paintball map with one more `exec` line.** The library needs no special object in
the `.mis`.

### The steps

1. Copy the `.cs` and the `.mis` of a deathmatch map. Give both the same new name, such as `PB_My_Map`. All six maps
   begin with `PB_`.
2. In the `.cs`, set `$missionName` to that name.
3. Load the library **below** `exec("DMstdLib.cs");`.
4. If the map has a `vehicle::onAttacked()` of its own, take it out. Below the `exec` line it would replace the
   one-hit rule.
5. Add your own `onMissionLoad()` below the `exec` lines. Without it, the info text names :e: PyRo as the creator of
   your map.
6. Check the drop points: see [What the `.mis` must hold](#what-the-mis-must-hold).

The start of `PB_Indoor_Arena.cs` (:e: PyRo) shows steps 2 and 3:

```
$missionName = "PB_Indoor_Arena";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("PBstdLib.cs");
```

**Do not copy the `exec` line from the readme.** A quote is missing there: `exec("PBstdLib.cs);`. With that line, the
game cannot read the rest of your script.

`tools/cs_gen.py` can write such a script for you: see [`CS_GEN.md`](../CS_GEN.md), section 17.

### The info text

A map's own `onMissionLoad()` replaces the library's whole function, music and text included. So write both. This is
from `PB_Indoor_Arena.cs` (:e: PyRo), with the end of the text cut:

```
function onMissionLoad(){
   cdAudioCycle("Purge", "Terror", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  Paintball\n\n<F2>MISSION:<F0>  Indoor Arena\n\n ...");
}
```

- `cdAudioCycle()` names the music tracks.
- `setGameInfo()` sets the text of the game info screen.

The other five maps leave `setGameInfo()` out. Their players see the stock deathmatch text, without the Paintball
rules.

### Making the bans work from the first map

This is a suggestion; no map of the mod has it. Add this line to your map, below `exec("PBstdLib.cs");`:

```
setAllowedItems();
```

It applies the library's list at once, on 1.000 as well. The list still stays on for later maps.

**Do you run only Paintball maps?** Then you can change the server file instead, for 1.004: replace the function
`setAllowedItems()` in `Server_PB.cs` with the one from the library. You need not change the maps.

<details>
<summary>Evidence and details</summary>

- **Order.** The definition loaded last is the one in effect. The library loads `multiplayerStdLib.cs` and
  `DMstdLib.cs` itself, so the first two `exec` lines of the example are not needed for it. The maps have them all the
  same.
- Because `DMstdLib.cs` is loaded again, `$killPoints` and `$deathPoints` set above `exec("PBstdLib.cs");` are reset
  to 3 and 2 [S].
- **The missing quote** is a syntax error. Nothing from a file's first syntax error on is defined: see
  [`READING_SCRIPTS.md`](../READING_SCRIPTS.md).
- **The suggestion** rests on this: on 1.004 a map's own top-level calls run after the server's list [S].
- `PB_Indoor_Arena.cs` also repeats the library's `vehicle::onAttacked()`. The copy changes nothing.

</details>

### What the `.mis` must hold

Only what a deathmatch map needs. The library asks for no object by name.

- **Drop points for deathmatch** go into the group `MissionGroup/DropPointGroup`.
- **For team play,** Blue uses `DropPointGroup2` and Red `DropPointGroup3`. `PB_MaNiaK_City` has all three groups.
- **Keep nothing else in these groups.** `PB_Indoor_Arena` breaks this rule: see [Known problems](#known-problems).
- **Repair, ammo and Zen pads** are optional. `PB_Indoor_Arena` and `PB_Land_Down_Under` have none that work.

<details>
<summary>Evidence and details</summary>

- Read from the six `.mis` files [C]. The pads of the other four are triggers with the script classes `RedHeal`,
  `RedAmmo`, `RedZen`, `BlueHeal`, `BlueAmmo` and `BlueZen`, whose code is in `multiplayerStdLib.cs` [S].
- `PB_Land_Down_Under.mis` has two pad shapes, `herc_pad1`, but no trigger, so they do nothing.
- Which group is used follows `$server::TeamPlay`. When a group is missing, the game uses every drop point of the map
  [E, 1.004]. `PB_Land_Down_Under.mis` has only `DropPointGroup1`.
- **Water towers.** Five of the scripts have a `structure::onDestroyed()` that shows a splash when a water tower is
  destroyed. Only `PB_City_on_the_Edge.mis` has the towers. In the other four the code does nothing.

</details>

## Settings

**The library has no settings of its own.** There is no switch for the one-hit rule and none for the bans: you change
them in the script.

These stock settings matter for Paintball:

| Global | In `Server_PB.cs` | In the library | Meaning |
|---|---|---|---|
| `$server::TeamPlay` | `false` | `false` | team play or deathmatch |
| `$server::AllowTeamRed` | `TRUE` | `true` | players may join Red |
| `$server::AllowTeamBlue` | `FALSE` | `true` | players may join Blue |
| `$server::FragLimit` | 0 | not set | kills before the next map; 0: no limit |
| `$server::TimeLimit` | 0 | not set | minutes before the next map; 0: a whole day |
| `$server::MaxPlayers` | 10 | not set | number of players |

- **On a dedicated server, only the server file counts** for teams. The library's values are for the Create Game
  screen.
- **For team play on a dedicated server,** set `$server::TeamPlay` and `$server::AllowTeamBlue` to `TRUE` in
  `Server_PB.cs`. As it comes, the file allows Red only.
- **`PB_MaNiaK_City` does not switch a dedicated server to team play,** although its script sets it to `true`.

<details>
<summary>Evidence and details</summary>

- The library sets its values in `setDefaultMissionOptions()`. Only the Create Game screen calls that function, and a
  server's team mode is fixed when the server is created [E, 1.000 and 1.004].
- The library also turns the teams Yellow and Purple off [C].

</details>

## How it hooks into the game

The library defines five functions:

| Function | What it does | If your map defines its own below the `exec` |
|---|---|---|
| `vehicle::onAttacked()` | the one-hit rule | **the one-hit rule is gone** |
| `setAllowedItems()` | the bans | your list is used from the next map on |
| `onMissionLoad()` | music and info text | no harm; write both yourself |
| `onMissionStart()` | the Mars background sounds, `marsSounds();` | no harm; use the sounds of your planet |
| `setDefaultMissionOptions()` | teams for the Create Game screen | no harm |

It has no hooks for maps, no remote commands and no functions for a map to call.

**What the stock game loses:**

- **The penalty for hitting team mates.** The stock library keeps it in `vehicle::onAttacked()`. It is off unless a
  server turns it on.
- **The line "Mission Started" in the server's log,** as with many stock maps.

**What stays:** death messages, scoring, the pads, and the stock punishment for a team kill.

**If your map has a `player::onAdd()`,** it replaces the stock welcome and the log line for the join. Five of the maps
do this to show a welcome of their own. To keep the log line, make `player::onAddLog(%this);` the first line of the
function.

<details>
<summary>Evidence and details</summary>

- The stock penalty is in `multiplayerStdLib.cs` and works only with `$enableTeamHittingPenalty` [S].
- "Mission Started" is written by `logStandardMissionStart()`, which the stock `onMissionLoad()` calls [S,
  `missionStdLib.cs`].
- The death messages and `antiTeamKill()` are in the `vehicle::onDestroyed()` of `DMstdLib.cs`, which the library
  leaves alone [S].
- `player::onAddLog()` is what `DMstdLib.cs` calls [S].

</details>

## Techniques worth knowing

### One callback can be a game mode

The whole rule is this, from `PBstdLib.cs` (:e: PyRo):

```
function vehicle::onAttacked(%attacked, %attacker)
{
   healObject(%attacked, -50000);
}
```

The game calls the function at each hit, with two vehicle IDs: who was hit, and who did it. `healObject()` with a
negative number takes health away.

### A library can stand on another library

`PBstdLib.cs` begins by loading the stock ones:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
```

Then it writes only the functions that differ. The scoreboard, the pads and the messages come for free. For a mode of
your own, you can do the same.

### Ban everything, then allow a few

This is how the list treats weapons, from `PBstdLib.cs` with the spaces cut:

```
allowWeapon( all, FALSE );
allowWeapon( 101, TRUE );      //Laser
```

A weapon that the author forgot is then banned, not allowed. Components have no such first line in this library, so a
component missing from the list keeps the state it had.

## Known problems

The author names no problems. All of these were read in the files.

### In play

- **Bumping into something can destroy you.** The game reports collisions as hits too, and the script does not tell
  them apart. In a collision between two vehicles, the one that rams can be the one that is destroyed.
- **Your own team can destroy you.** The script does not ask who fired. If the game credits the shooter with the kill,
  team play punishes them for a team kill: destroyed the first time, kicked the second.
- **A landing may count as a hit** as well.

<details>
<summary>Evidence and details</summary>

None of these was tried in Paintball. They follow from what was seen of `vehicle::onAttacked()` elsewhere:

- Walking into a building called it three times, with the rammer's own vehicle as attacker [R, 1.000 server].
- When an AI Herc ran into a player's standing Herc, the AI was the one attacked, and the player's vehicle the
  attacker [R, 1.003r].
- A Herc placed 20 m up took one call about a second later, with itself as attacker [R, 1.003r]. A tank placed 1000 m
  up took none [R, 1.003r and 1.000]. The cause is not known.
- The punishment is `antiTeamKill()` in `multiplayerStdLib.cs`. It spares the hosting player from the kick [S].
- Whether the shooter is credited was not tried with `healObject()`: see [What it does](#what-it-does).

</details>

### In the bans

- **They are missing on a dedicated server's first map, and stay on for later maps.** See
  [When the bans start](#when-the-bans-start).
- **The library's comment promises more:** "you just make your server and they are banned".

### In the maps and the texts

- **`PB_Indoor_Arena` has four buildings in its drop point group.** By a reading of the game's program, this can put a
  joining vehicle in a wrong place or even end the server. It was not tried. To be safe, move the four `hbigluna11`
  objects out of `DropPointGroup` in the mission editor.
- **The library's info text shows the word `$missionname`,** not the name of the map, because it stands inside the
  quotes. It is seen only on a map with no `onMissionLoad()` of its own.
- **The readme's `exec` line has a missing quote.** See [The steps](#the-steps).

<details>
<summary>Evidence and details</summary>

- The four buildings are `MissionGroup/DropPointGroup/hbigluna11` in `PB_Indoor_Arena.mis` [C]. The game asks every
  member of the group for its place, and a building gives none [E, 1.000, not run].

</details>

## Credits and sources

- **MaNiaK** created Paintball, says the readme.
- **:e: PyRo** wrote the library, the maps and the readme. The objects of `PB_City_on_the_Edge` are the stock map's.

The readme allows sharing the maps: "You can distribute them all you want but please dont remove the Creator or
Webaddy thanks." The web address in the files is `www.pyromaniak.com`. Whether it still exists was not checked.

<details>
<summary>Files read for this page</summary>

- All files of `PB pyros map.zip`: `PBstdLib.cs`, `Server_PB.cs`, `PB Readme.txt`, and the `.cs` and `.mis` of the six
  maps.
- Stock `DMstdLib.cs`, `multiplayerStdLib.cs`, `missionStdLib.cs`, `stdlib.cs`, `console.cs`, `defaultVehicles.cs` and
  `Server_TDM.cs`, and `DM_City_on_the_Edge.mis`.

`Server_PB.cs` names no author.

</details>

## How we know

This page was read in the mod's scripts, readme and `.mis` files, and in the stock scripts. Paintball itself was not
run. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here the mod's own files |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game, with other maps than Paintball's |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md), [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) and the records of
the same test runs. 1.003r is the community's 1.003 build of 2021.
